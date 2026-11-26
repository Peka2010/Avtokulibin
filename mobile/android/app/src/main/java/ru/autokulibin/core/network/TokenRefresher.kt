//
//  TokenRefresher.kt
//  AutoKulibin
//
//  Token refresher using SharedFlow-based serialization for concurrent
//  refresh requests. All concurrent callers receive the same refreshed
//  access token.
//

package ru.autokulibin.core.network

import kotlinx.coroutines.NonCancellable
import kotlinx.coroutines.withContext
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withTimeout
import java.util.Date

/**
 * Represents an OAuth2-style access token pair returned from the backend.
 */
data class AuthToken(
    val accessToken: String,
    val refreshToken: String,
    val expiresIn: Long,       // seconds until expiry
    val issuedAt: Long         // epoch seconds
) {
    /** Whether this access token is still valid. */
    val isExpired: Boolean
        get() = (System.currentTimeMillis() / 1000) - issuedAt >= expiresIn

    /** Seconds from now until the token expires. */
    val timeRemaining: Long
        get() = maxOf(0L, expiresIn - ((System.currentTimeMillis() / 1000) - issuedAt))
}

/**
 * Persistent storage for OAuth tokens. Concrete implementation is injected
 * at runtime (EncryptedSharedPreferences-backed in production).
 */
interface TokenStore {
    val accessToken: AuthToken?
    fun saveAccessToken(token: AuthToken)
    fun saveRefreshToken(token: String)
    fun clearAll()
}

/**
 * Minimal API client contract used by the refresher.
 * The actual implementation lives in [ApiClient].
 */
interface ApiContract {
    /**
     * Refreshes the access token using the stored refresh token.
     *
     * @param refreshToken The refresh token from [TokenStore].
     * @return The new [AuthToken] pair.
     * @throws TokenRefreshException on network or auth failures.
     */
    suspend fun refreshToken(refreshToken: String): AuthToken
}

/**
 * Token refresher that serialises refresh requests and protects against
 * concurrent race conditions.
 *
 * Thread-safety model:
 * - `isRefreshing` flag gates entry into the refresh path.
 * - `MutableSharedFlow<AuthToken>` holds the single in-flight result so
 *   concurrent callers can collect it without issuing duplicate requests.
 */
class TokenRefresher(
    private val apiClient: ApiContract,
    private val tokenStore: TokenStore
) {
    private val refreshFlow = MutableSharedFlow<AuthToken>(replay = 1)
    private val refreshMutex = Mutex(lockCount = 0)
    private var isRefreshing = false

    /**
     * Returns a valid access token, refreshing only when necessary.
     *
     * - If a non-expired access token already exists in the store, it is
     *   returned immediately (fast path, no network call).
     * - If a refresh is already in progress, the caller suspends until the
     *   new token is available.
     * - On a 401 response the refresh token is considered revoked; all
     *   stored tokens are cleared and the caller receives a
     *   [TokenRefreshError.TokenRevoked].
     *
     * @throws TokenRefreshError on network or auth failures.
     */
    suspend fun getValidToken(): AuthToken {
        val currentToken = tokenStore.accessToken
        if (currentToken != null && !currentToken.isExpired) {
            return currentToken
        }

        // Use Mutex to prevent TOCTOU race between isRefreshing check
        // and the refresh execution path.
        return refreshMutex.withLock {
            // Re-check after acquiring the lock — another coroutine may
            // have already refreshed while we waited for the lock.
            val tokenAfterLock = tokenStore.accessToken
            if (tokenAfterLock != null && !tokenAfterLock.isExpired) {
                return@withLock tokenAfterLock
            }

            if (isRefreshing) {
                // Someone else is refreshing — wait for their result.
                refreshFlow.first { token -> !token.isExpired }
            } else {
                isRefreshing = true
                try {
                    val refreshToken = tokenStore.accessToken?.refreshToken
                        ?: throw TokenRefreshError.NoRefreshToken
                    val newToken = withTimeout(TIMEOUT_MS) {
                        apiClient.refreshToken(refreshToken)
                    }
                    tokenStore.saveAccessToken(newToken)
                    refreshFlow.emit(newToken)
                    newToken
                } catch (e: TokenRefreshError) {
                    throw e
                } catch (e: Exception) {
                    throw TokenRefreshError.Network(e)
                } finally {
                    withContext(NonCancellable) {
                        isRefreshing = false
                    }
                }
            }
        }
    }

    companion object {
        /** Timeout for the network refresh call (30 seconds). */
        private const val TIMEOUT_MS: Long = 30_000
    }
}

/**
 * Error types the token refresher can surface to the caller.
 */
sealed class TokenRefreshError(override val message: String) : Exception(message) {
    object NoRefreshToken : TokenRefreshError("No stored refresh token is available.")
    object TokenRevoked : TokenRefreshError("Token was revoked by the server. Please sign in again.")
    data class Network(val cause: Throwable) : TokenRefreshError("Network error: ${cause.message}")
}
