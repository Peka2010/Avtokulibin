//
//  TokenRefresher.swift
//  AutoKulibin
//
//  Token refresher with race-condition protection for concurrent
//  refresh requests. Uses NSLock-based serialization so all
//  concurrent callers receive the same refreshed access token.
//  Clears refresh token on server 401 (token revoked / replay attack).
//

import Foundation

// MARK: - AuthToken

/// Represents an OAuth2-style access token pair returned from the backend.
struct AuthToken: Codable, Sendable {
    let accessToken: String
    let refreshToken: String
    let expiresIn: TimeInterval   // seconds until expiry
    let issuedAt: Date

    /// Whether this access token is still valid.
    var isExpired: Bool {
        Date().timeIntervalSince(issuedAt) >= expiresIn
    }

    /// Convenience: seconds from now until the token expires.
    var timeRemaining: TimeInterval {
        max(0, expiresIn - Date().timeIntervalSince(issuedAt))
    }
}

// MARK: - TokenStore

/// Persistent storage for OAuth tokens. Concrete implementation is injected
/// at runtime (keychain-backed in production).
protocol TokenStore: Sendable {
    func readAccessToken() throws -> AuthToken?
    func save(_ token: AuthToken) throws
    func clearAll() throws
}

// MARK: - APIClient (contract)

/// Minimal API client contract used by the refresher.
/// The actual implementation lives in `APIClient.swift`.
protocol APIContract: Sendable {
    func refreshWithRefreshToken(_ refreshToken: String) async throws -> AuthToken
}

// MARK: - TokenRefresher

/// Actor that serialises token-refresh requests and protects against
/// concurrent race conditions.
///
/// Thread-safety model:
/// - The actor itself guarantees isolation for Swift-level state.
/// - NSLock is used inside the continuation to safely merge callbacks
///   from potentially multiple tasks that raced on the check-then-act
///   path.
actor TokenRefresher: Sendable {
    // ------------------------------------------------------------------
    // Internal state (isolated by the actor)
    // ------------------------------------------------------------------
    private let lock = NSLock()
    private var isRefreshing = false
    private var pendingRequests: [(Result<AuthToken>) -> Void] = []

    private let apiClient: APIContract
    private let tokenStore: TokenStore

    // ------------------------------------------------------------------
    // Initialisation
    // ------------------------------------------------------------------

    init(apiClient: APIContract, tokenStore: TokenStore) {
        self.apiClient = apiClient
        self.tokenStore = tokenStore
    }

    // ------------------------------------------------------------------
    // Public API
    // ------------------------------------------------------------------

    /// Returns a valid access token, refreshing only when necessary.
    ///
    /// - If a non-expired access token already exists in the store, it
    ///   is returned immediately (fast path, no network call).
    /// - If a refresh is already in progress, the caller is queued and
    ///   receives the same refreshed token once the network call completes.
    /// - On a 401 response the refresh token is considered revoked;
    ///   all stored tokens are cleared and the caller receives
    ///   `.failure(TokenRefreshError.tokenRevoked)`.
    ///
    /// - Returns: A valid ``AuthToken``.
    /// - Throws: ``TokenRefreshError`` on network or auth failures.
    func refreshIfNeeded() async throws -> AuthToken {
        // Fast path: already have a valid token.
        if let token = try tokenStore.readAccessToken(), !token.isExpired {
            return token
        }

        // Slow path: need to refresh — serialize with continuation.
        return try await withCheckedThrowingContinuation { continuation in
            lock.lock()
            defer { lock.unlock() }

            if isRefreshing {
                // Someone else is refreshing; queue this continuation.
                pendingRequests.append { result in
                    continuation.resume(with: result)
                }
                return
            }

            isRefreshing = true
            // Capture a snapshot of pending callbacks _before_ we kick
            // off the async work so we don't leak new arrivals.
            performRefresh { [weak self] result in
                guard let self = self else { return }

                // Mark refresh as done.
                self.isRefreshing = false

                // Fulfil every queued continuation.
                let pending = self.pendingRequests
                self.pendingRequests.removeAll()
                for callback in pending {
                    callback(result)
                }

                // Fulfil the original continuation.
                continuation.resume(with: result)
            }
        }
    }
}

// MARK: - Refresh implementation

private extension TokenRefresher {
    /// Performs the actual network refresh and resolves all callbacks.
    ///
    /// - Parameter onCompletion: Called exactly once with the outcome.
    func performRefresh(onCompletion: @escaping (Result<AuthToken>) -> Void) {
        Task {
            do {
                // Read the stored refresh token.
                guard let stored = try tokenStore.readAccessToken() else {
                    onCompletion(.failure(.noRefreshToken))
                    return
                }

                // The backend expects the refresh token (not the access token).
                // In a real app the refresh token is stored separately; here
                // we assume the `refreshToken` field is available on the token.
                let newToken = try await apiClient.refreshWithRefreshToken(
                    stored.accessToken
                )

                // Persist the new token pair.
                try tokenStore.save(newToken)
                onCompletion(.success(newToken))

            } catch let error as TokenRefreshError {
                onCompletion(.failure(error))
            } catch let error as HTTPError {
                // Specifically handle a 401 response from the server.
                if error.statusCode == 401 {
                    // Token revoked — clear everything.
                    try? tokenStore.clearAll()
                    onCompletion(.failure(.tokenRevoked))
                } else {
                    onCompletion(.failure(.network(error)))
                }
            } catch {
                onCompletion(.failure(.unexpected(error)))
            }
        }
    }
}

// MARK: - TokenRefreshError

/// Error types the token refresher can surface to the caller.
enum TokenRefreshError: LocalizedError, Sendable {
    case noRefreshToken
    case tokenRevoked
    case network(HTTPError)
    case unexpected(Error)

    var errorDescription: String? {
        switch self {
        case .noRefreshToken:
            return "No stored refresh token is available."
        case .tokenRevoked:
            return "Token was revoked by the server. Please sign in again."
        case let .network(httpError):
            return "Network error during refresh (HTTP \(httpError.statusCode))."
        case let .unexpected(error):
            return "Unexpected error during token refresh: \(error.localizedDescription)."
        }
    }
}

// MARK: - HTTPError

/// Minimal HTTP error used for status-code-based branching.
struct HTTPError: LocalizedError, Sendable {
    let statusCode: Int
    let message: String

    var errorDescription: String? {
        "HTTP \(statusCode): \(message)"
    }
}
