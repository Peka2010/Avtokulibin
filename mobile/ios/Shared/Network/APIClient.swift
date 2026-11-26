//
//  APIClient.swift
//  AutoKulibin
//
//  Production HTTP client with automatic token refresh on 401.
//  Uses ``TokenRefresher`` to prevent race conditions.
//

import Foundation

// MARK: - APIClient

/// Foundation-backed HTTP client that automatically refreshes the access
/// token when a 401 is received.
///
/// The client is a `Sendable` struct (copy-on-write semantics) so it
/// can be shared across tasks safely.
struct APIClient: APIContract, Sendable {
    // ------------------------------------------------------------------
    // Configuration
    // ------------------------------------------------------------------

    private let baseURL: String
    private let tokenRefresher: TokenRefresher
    private let session: URLSession

    // ------------------------------------------------------------------
    // Initialisation
    // ------------------------------------------------------------------

    /// Creates a client ready to make authenticated requests.
    ///
    /// - Parameters:
    ///   - baseURL: The API base URL (e.g. `"https://api.autokulibin.ru"`).
    ///   - tokenRefresher: Shared refresher instance for automatic 401 handling.
    ///   - session: Custom ``URLSession`` (uses shared default if `nil`).
    init(
        baseURL: String = "https://api.autokulibin.ru",
        tokenRefresher: TokenRefresher,
        session: URLSession? = nil
    ) {
        self.baseURL = baseURL
        self.tokenRefresher = tokenRefresher
        self.session = session ?? .shared
    }

    // MARK: - APIContract conformance

    func refreshWithRefreshToken(_ refreshToken: String) async throws -> AuthToken {
        var request = makeRequest(
            url: URL(string: "\(baseURL)/auth/refresh")!,
            method: "POST"
        )

        // The refresh token is sent as a query parameter for this specific
        // endpoint. In production this might be in an http-only cookie.
        request.setValue(refreshToken, forHTTPHeaderField: "X-Refresh-Token")

        let (data, response) = try await session.data(for: request)

        guard let httpResponse = response as? HTTPURLResponse else {
            throw HTTPError(statusCode: 0, message: "Invalid response")
        }

        switch httpResponse.statusCode {
        case 200...299:
            let decoded = try JSONDecoder.default.decode(
                AuthToken.self, from: data
            )
            return decoded
        default:
            throw HTTPError(
                statusCode: httpResponse.statusCode,
                message: "Token refresh failed with status \(httpResponse.statusCode)"
            )
        }
    }

    // MARK: - Public request helper

    /// Executes an authenticated HTTP request and decodes the response.
    ///
    /// If the server returns a 401, the client transparently refreshes
    /// the token and retries the request exactly once.
    ///
    /// - Parameters:
    ///   - endpoint: Path component (e.g. `"/diagnosis"`).
    ///   - method: HTTP method (`GET`, `POST`, etc.).
    ///   - body: Optional JSON-serialisable request body.
    ///   - decoder: ``JSONDecoder`` for the response type.
    /// - Returns: The decoded response of type `T`.
    /// - Throws: ``HTTPError`` or any decoding / networking error.
    func request<T: Decodable>(
        _ endpoint: String,
        method: String = "GET",
        body: Encodable? = nil,
        headers: [String: String] = [:],
        decoder: JSONDecoder = .default
    ) async throws -> T {
        // Ensure we have a valid access token.
        let token = try await tokenRefresher.refreshIfNeeded()

        var request = makeRequest(
            url: URL(string: "\(baseURL)\(endpoint)")!,
            method: method,
            body: body
        )
        request.setValue("Bearer \(token.accessToken)", forHTTPHeaderField: "Authorization")
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")

        for (key, value) in headers {
            request.setValue(value, forHTTPHeaderField: key)
        }

        // Execute request — retry once on 401.
        return try await executeWithRetry(request, decoder: decoder)
    }

    // MARK: - Private helpers

    /// Executes a request and retries once if a 401 triggers a token
    /// refresh.
    private func executeWithRetry<T: Decodable>(
        _ request: URLRequest,
        decoder: JSONDecoder
    ) async throws -> T {
        let (data, response) = try await session.data(for: request)

        guard let httpResponse = response as? HTTPURLResponse else {
            throw HTTPError(statusCode: 0, message: "Invalid response")
        }

        // Retry on 401 — the token refresher will serialise the refresh.
        if httpResponse.statusCode == 401 {
            // Force a full refresh cycle; this also clears stale tokens.
            _ = try await tokenRefresher.refreshIfNeeded()

            // Build a new request with the freshly obtained token.
            let freshToken = try await tokenRefresher.refreshIfNeeded()
            var retryRequest = request
            retryRequest.setValue("Bearer \(freshToken.accessToken)", forHTTPHeaderField: "Authorization")

            let (retryData, retryResponse) = try await session.data(for: retryRequest)

            guard let retryHTTP = retryResponse as? HTTPURLResponse else {
                throw HTTPError(statusCode: 0, message: "Invalid retry response")
            }

            guard (200...299).contains(retryHTTP.statusCode) else {
                throw HTTPError(
                    statusCode: retryHTTP.statusCode,
                    message: "Retry failed with status \(retryHTTP.statusCode)"
                )
            }

            return try decoder.decode(T.self, from: retryData)
        }

        // Non-401 — return the original response.
        guard (200...299).contains(httpResponse.statusCode) else {
            throw HTTPError(
                statusCode: httpResponse.statusCode,
                message: "Request failed with status \(httpResponse.statusCode)"
            )
        }

        return try decoder.decode(T.self, from: data)
    }

    /// Builds a ``URLRequest`` with optional JSON body.
    private func makeRequest(
        url: URL,
        method: String,
        body: Encodable? = nil
    ) -> URLRequest {
        var request = URLRequest(url: url)
        request.httpMethod = method
        request.timeoutInterval = 30

        if let body = body {
            request.httpBody = try? JSONEncoder.default.encode(body)
        }

        return request
    }
}

// MARK: - JSONEncoder / JSONDecoder helpers

private extension JSONEncoder {
    static let `default`: JSONEncoder = {
        let encoder = JSONEncoder()
        encoder.dateEncodingStrategy = .iso8601
        encoder.keyEncodingStrategy = .convertToSnakeCase
        return encoder
    }()
}

private extension JSONDecoder {
    static let `default`: JSONDecoder = {
        let decoder = JSONDecoder()
        decoder.dateDecodingStrategy = .iso8601
        decoder.keyDecodingStrategy = .convertFromSnakeCase
        return decoder
    }()
}

// MARK: - Shared Instances

/// Shared APIClient instance used throughout the app.
/// Initialized lazily with a shared TokenRefresher.
extension APIClient {
    static let shared: APIClient = {
        let tokenStore = KeychainTokenStore()
        let tokenRefresher = TokenRefresher(
            apiClient: APIClient(),
            tokenStore: tokenStore
        )
        return APIClient(tokenRefresher: tokenRefresher)
    }()
}
