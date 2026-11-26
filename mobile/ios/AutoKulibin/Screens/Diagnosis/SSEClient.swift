//
//  SSEClient.swift
//  AutoKulibin
//
//  Server-Sent Events (SSE) client for diagnosis streaming.
//  Connects to POST /api/v1/diagnose/stream and parses event chunks.

import Foundation

// MARK: - SSEClient

/// Lightweight SSE client that reads from an HTTP stream and publishes
/// chunks to subscribers via an async throwing sequence.
final class SSEClient: Sendable {

    private let baseURL: String
    private let tokenRefresher: TokenRefresher
    private let session: URLSession

    /// Creates an SSE client ready to stream diagnosis results.
    ///
    /// - Parameters:
    ///   - baseURL: API base URL.
    ///   - tokenRefresher: Shared token refresher.
    ///   - session: Custom URLSession (uses shared default if nil).
    init(
        baseURL: String = "https://api.autokulibin.ru",
        tokenRefresher: TokenRefresher,
        session: URLSession? = nil
    ) {
        self.baseURL = baseURL
        self.tokenRefresher = tokenRefresher
        self.session = session ?? .shared
    }

    // MARK: - Stream

    /// Streams SSE chunks for a diagnosis request.
    ///
    /// Connects to the SSE endpoint and reads the full event stream.
    /// Returns all parsed ``SSEChunk`` values.
    ///
    /// - Parameter request: The diagnosis request body.
    /// - Returns: Array of SSE chunks.
    func streamChunks(
        for request: DiagnoseRequest
    ) async throws -> [SSEChunk] {
        let token = try await tokenRefresher.refreshIfNeeded()

        var urlRequest = URLRequest(
            url: URL(string: "\(baseURL)/api/v1/diagnose/stream")!
        )
        urlRequest.httpMethod = "POST"
        urlRequest.setValue("Bearer \(token.accessToken)", forHTTPHeaderField: "Authorization")
        urlRequest.setValue("application/json", forHTTPHeaderField: "Content-Type")
        urlRequest.setValue("no-cache", forHTTPHeaderField: "Cache-Control")
        urlRequest.httpBody = try JSONEncoder.default.encode(request)

        // Use continuation with URLSession to read the SSE stream.
        let (data, response) = try await withCheckedThrowingContinuation { continuation in
            let task = session.dataTask(with: urlRequest) { data, response, error in
                if let error = error {
                    return continuation.resume(throwing: error)
                }
                guard let data = data else {
                    return continuation.resume(throwing: SSEError.networkError(statusCode: 0, message: "No data"))
                }
                continuation.resume(returning: (data, response))
            }
            task.resume()
        }

        guard let httpResponse = response as? HTTPURLResponse,
              (200...299).contains(httpResponse.statusCode)
        else {
            throw SSEError.networkError(statusCode: 0, message: "SSE connection failed")
        }

        let text = String(decoding: data, as: UTF8.self)
        return parseSSEEvents(text)
    }

    // MARK: - Parsing

    /// Parses an SSE text stream into a list of ``SSEChunk`` values.
    ///
    /// Each event is separated by a double newline (`\n\n`). Within an
    /// event, lines starting with `data:` carry the JSON payload.
    func parseSSEEvents(_ text: String) -> [SSEChunk] {
        let events = text.components(separatedBy: "\n\n")
        var chunks: [SSEChunk] = []

        for event in events where event.hasPrefix("data:") {
            let jsonText = event
                .dropFirst(5)           // skip "data:"
                .trimmingCharacters(in: .whitespacesAndNewlines)
            guard let data = jsonText.data(using: .utf8),
                  let payload = try? JSONDecoder.default.decode(SSEPayload.self, from: data)
            else { continue }

            let diagnosis: DiagnosisResult?
            if let diagDict = payload.diagnosis as? [String: Any],
               let diagData = try? JSONSerialization.data(withJSONObject: diagDict),
               let diag = try? JSONDecoder.default.decode(DiagnosisResult.self, from: diagData) {
                diagnosis = diag
            } else {
                diagnosis = nil
            }

            chunks.append(SSEChunk(
                type: SSEChunkType(rawValue: payload.type) ?? .analyzing,
                status: SSEChunkStatus(rawValue: payload.status) ?? .analyzing,
                progress: payload.progress,
                stage: payload.stage,
                question: payload.question,
                options: payload.options,
                diagnosis: diagnosis
            ))
        }

        return chunks
    }
}

// MARK: - Internal Payload

/// Raw SSE event payload (matches backend `_sse_event` structure).
private struct SSEPayload: Codable {
    let type: String
    let status: String
    let progress: Double?
    let stage: String?
    let question: String?
    let options: [String]?
    let diagnosis: [String: Any]?

    enum CodingKeys: String, CodingKey {
        case type, status, progress, stage, question, options, diagnosis
    }

    init(from decoder: Decoder) throws {
        let container = try decoder.container(keyedBy: CodingKeys.self)
        type = try container.decode(String.self, forKey: .type)
        status = try container.decode(String.self, forKey: .status)
        progress = try container.decodeIfPresent(Double.self, forKey: .progress)
        stage = try container.decodeIfPresent(String.self, forKey: .stage)
        question = try container.decodeIfPresent(String.self, forKey: .question)
        options = try container.decodeIfPresent([String].self, forKey: .options)

        // diagnosis may be a nested dict — decode as generic
        if let diagData = try? container.decode(Data.self, forKey: .diagnosis),
           let dict = try? JSONDecoder.default.decode([String: Any].self, from: diagData) {
            diagnosis = dict
        } else {
            diagnosis = nil
        }
    }
}

// MARK: - Errors

enum SSEError: Error, LocalizedError {
    case networkError(statusCode: Int, message: String)
    case invalidChunk

    var errorDescription: String? {
        switch self {
        case let .networkError(_, msg): return msg
        case .invalidChunk: return "Invalid SSE chunk"
        }
    }
}

// MARK: - Shared Instance

extension SSEClient {
    /// Shared SSE client instance used throughout the app.
    static let shared: SSEClient = {
        let tokenStore = KeychainTokenStore()
        let tokenRefresher = TokenRefresher(
            apiClient: APIClient(),
            tokenStore: tokenStore
        )
        return SSEClient(tokenRefresher: tokenRefresher)
    }()
}
