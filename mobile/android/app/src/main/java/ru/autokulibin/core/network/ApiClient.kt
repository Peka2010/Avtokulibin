//
//  ApiClient.kt
//  AutoKulibin
//
//  Production HTTP client with automatic token refresh on 401.
//  Uses [TokenRefresher] to prevent race conditions.
//

package ru.autokulibin.core.network

import kotlinx.coroutines.withTimeout
import okhttp3.*
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.RequestBody.Companion.toRequestBody
import okio.BufferedSource
import java.io.IOException
import java.util.concurrent.TimeUnit

/**
 * Retrofit-style HTTP client built on OkHttp. Automatically refreshes
 * the access token when a 401 is received.
 *
 * The client is a `data class` with `@Singleton` scope in production
 * (injected via Hilt/Koin).
 */
class ApiClient(
    private val baseUrl: String,
    private val tokenRefresher: TokenRefresher
) {
    // ------------------------------------------------------------------
    // Internal OkHttp client
    // ------------------------------------------------------------------

    private val okHttpClient: OkHttpClient = OkHttpClient.Builder()
        .connectTimeout(TIMEOUT_SECONDS, TimeUnit.SECONDS)
        .readTimeout(TIMEOUT_SECONDS, TimeUnit.SECONDS)
        .writeTimeout(TIMEOUT_SECONDS, TimeUnit.SECONDS)
        .build()

    private val mediaTypeJson = "application/json; charset=utf-8".toMediaType()

    // ------------------------------------------------------------------
    // Public request helper
    // ------------------------------------------------------------------

    /**
     * Executes an authenticated HTTP request and deserialises the response.
     *
     * If the server returns a 401, the client transparently refreshes the
     * token via [TokenRefresher] and retries the request exactly once.
     *
     * @param endpoint Path component (e.g. `"/diagnosis"`).
     * @param method HTTP method (`GET`, `POST`, etc.).
     * @param body Optional JSON-serialisable request body.
     * @return The response body as a string.
     * @throws IOException on network failure.
     * @throws TokenRefreshError on auth failures.
     */
    @Throws(IOException::class, TokenRefreshError::class)
    suspend fun <T : Any> request(
        endpoint: String,
        method: String = "GET",
        body: Any? = null,
        headers: Map<String, String> = emptyMap(),
        deserializer: (String) -> T = { throw UnsupportedOperationException("No deserializer") }
    ): T {
        val token = tokenRefresher.getValidToken()

        val jsonBody = body?.let {
            // In production, use a GSON/Moshi converter.
            it.toString().toRequestBody(mediaTypeJson)
        }

        val requestBuilder = Request.Builder()
            .url("$baseUrl$endpoint")
            .method(method, jsonBody)
            .header("Authorization", "Bearer $token")
            .header("Content-Type", "application/json")

        for ((key, value) in headers) {
            requestBuilder.header(key, value)
        }

        return executeWithRetry(requestBuilder.build(), deserializer)
    }

    // ------------------------------------------------------------------
    // Private helpers
    // ------------------------------------------------------------------

    /**
     * Executes a request and retries once if a 401 triggers a token refresh.
     */
    @Throws(IOException::class, TokenRefreshError::class)
    private suspend fun <T : Any> executeWithRetry(
        request: Request,
        deserializer: (String) -> T
    ): T {
        val response = withTimeout(TIMEOUT_MS) {
            okHttpClient.newCall(request).execute()
        }

        // Retry on 401 — the token refresher will serialise the refresh.
        if (response.code == HTTP_UNAUTHORIZED) {
            // Force a full refresh cycle.
            tokenRefresher.getValidToken()

            // Build a new request with the freshly obtained token.
            val newToken = tokenRefresher.getValidToken()
            val retryRequest = request.newBuilder()
                .header("Authorization", "Bearer $newToken")
                .build()

            val retryResponse = withTimeout(TIMEOUT_MS) {
                okHttpClient.newCall(retryRequest).execute()
            }

            if (!retryResponse.isSuccessful) {
                val retryCode = retryResponse.code
                response.close()
                retryResponse.close()
                // Retry also failed with 401 — token is truly revoked.
                if (retryCode == HTTP_UNAUTHORIZED) {
                    throw TokenRefreshError.TokenRevoked
                }
                throw IOException("Retry failed with status $retryCode")
            }

            val body = retryResponse.body?.string() ?: ""
            retryResponse.close()
            return deserializer(body)
        }

        if (!response.isSuccessful) {
            val statusCode = response.code
            response.close()
            // Map 401 to TokenRevoked (not IOException) so the caller
            // knows the refresh token is invalid and the user must re-auth.
            if (statusCode == HTTP_UNAUTHORIZED) {
                throw TokenRefreshError.TokenRevoked
            }
            throw IOException("Request failed with status $statusCode")
        }

        val body = response.body?.string() ?: ""
        response.close()
        return deserializer(body)
    }

    companion object {
        private const val TIMEOUT_SECONDS = 30L
        private const val TIMEOUT_MS = 30_000L
        private const val HTTP_UNAUTHORIZED = 401
    }
}
