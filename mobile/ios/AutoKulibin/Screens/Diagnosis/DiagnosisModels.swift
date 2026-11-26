//
//  DiagnosisModels.swift
//  AutoKulibin
//
//  Typed models matching the backend diagnosis API contract.
//

import Foundation

// MARK: - DiagnosisStatus

enum DiagnosisStatus: String, Codable, Sendable {
    case pending, analyzing, complete, confirmed, clarified, failed, archived
}

// MARK: - ConfidenceLevel

enum ConfidenceLevel: String, Codable, Sendable {
    case high, medium, low
}

// MARK: - DiagnosisCause

struct DiagnosisCause: Codable, Sendable {
    let description: String
    let probability: Double
    let recommendedAction: String?
    let partsCount: Int?
}

// MARK: - DiagnoseRequest

struct DiagnoseRequest: Codable, Sendable {
    let carId: String
    let query: String
}

// MARK: - DiagnosisResult

struct DiagnosisResult: Codable, Sendable {
    let id: String
    let carId: String
    let userId: String
    let query: String
    let causes: [DiagnosisCause]
    let confidence: Double
    let confidenceLevel: ConfidenceLevel
    let stcWarningMessage: String?
    let isConfirmed: Bool
    let status: DiagnosisStatus
    let needsStc: Bool
    let partsNeeded: Bool
    let followUpQuestions: [String]
    let suggestedPartsQuery: String?
    let createdAt: String
}

// MARK: - DiagnosisHistoryItem

struct DiagnosisHistoryItem: Codable, Sendable {
    let id: String
    let carId: String
    let query: String
    let causes: [DiagnosisCause]
    let confidence: Double
    let status: DiagnosisStatus
    let isConfirmed: Bool
    let createdAt: String
}

// MARK: - DiagnosisHistoryResponse

struct DiagnosisHistoryResponse: Codable, Sendable {
    let items: [DiagnosisHistoryItem]
    let total: Int
    let page: Int
    let pageSize: Int
}

// MARK: - SSE Event Models

enum SSEChunkType: String, Codable, Sendable {
    case analyzing, clarifying, answer, complete
}

enum SSEChunkStatus: String, Codable, Sendable {
    case analyzing, clarifying, complete
}

struct SSEChunk: Sendable {
    let type: SSEChunkType
    let status: SSEChunkStatus
    let progress: Double?
    let stage: String?
    let question: String?
    let options: [String]?
    let diagnosis: DiagnosisResult?

    enum SSEError: Error {
        case invalidJSON
    }
}
