//
//  TechCardModels.swift
//  AutoKulibin
//
//  Typed models matching the backend techcards API contract.
//  Covers TechCard List (MS-12) + Detail/Download (MS-13).
//

import Foundation

// MARK: - TechCardStatus

enum TechCardStatus: String, Codable, Sendable {
    case pending, generating, ready, downloaded, expired, failed, archived
}

// MARK: - TechCardPart

struct TechCardPart: Codable, Sendable {
    let partName: String
    let article: String
    let price: Double
}

// MARK: - TechCardResponse

struct TechCardResponse: Codable, Sendable {
    let techcardId: String
    let carMake: String
    let carModel: String
    let carYear: String
    let diagnosisId: String
    let diagnosisSummary: String?
    let status: TechCardStatus
    let isConfirmed: Bool
    let docxUrl: String?
    let docxUrlExpiresAt: String?
    let partsList: [TechCardPart]
    let generatedAt: String?
    let downloadedAt: String?
    let createdAt: String
    let updatedAt: String

    var statusLabel: String {
        switch status {
        case .pending: return "Ожидание"
        case .generating: return "Генерация…"
        case .ready: return "Готова"
        case .downloaded: return "Скачана"
        case .expired: return "Истёк срок"
        case .failed: return "Ошибка"
        case .archived: return "Архив"
        }
    }

    var statusColor: Color {
        switch status {
        case .ready, .downloaded: return .akSuccess
        case .pending, .generating: return .akWarning
        case .expired, .failed: return .akDanger
        case .archived: return .akTextSecondary
        }
    }

    var statusIcon: String {
        switch status {
        case .ready: return "doc.fill"
        case .downloaded: return "square.and.arrow.down.fill"
        case .expired: return "clock.fill"
        case .failed: return "xmark.circle.fill"
        case .generating: return "sparkles"
        case .pending: return "ellipsis.circle.fill"
        case .archived: return "archivebox.fill"
        }
    }

    var formattedDate: String {
        guard let date = dateFromISO8601(generatedAt ?? createdAt) else { return "" }
        let formatter = DateFormatter()
        formatter.dateStyle = .medium
        formatter.timeStyle = .short
        return formatter.string(from: date)
    }
}

// MARK: - TechCardHistoryResponse

struct TechCardHistoryResponse: Codable, Sendable {
    let techcards: [TechCardResponse]
    let total: Int
    let cursor: String?
    let hasMore: Bool
}

// MARK: - TechCardRegenerateRequest

struct TechCardRegenerateRequest: Codable, Sendable {
    let diagnosisId: String
}

// MARK: - TechCardStatusResponse

struct TechCardStatusResponse: Codable, Sendable {
    let techcardId: String
    let status: TechCardStatus
    let progress: Double
    let stage: String?
    let isConfirmed: Bool
    let generatedAt: String?
    let expiresAt: String?
    let message: String?
}

// MARK: - Date Helpers

private extension TechCardResponse {
    func dateFromISO8601(_ string: String) -> Date? {
        let formatter = ISO8601DateFormatter()
        return formatter.date(from: string)
    }
}

// MARK: - TechCard Error

enum TechCardError: LocalizedError {
    case notFound
    case apiFailed(String)
    case downloadFailed
    case regenerateFailed

    var errorDescription: String? {
        switch self {
        case .notFound: return "Техкарта не найдена"
        case let .apiFailed(msg): return msg
        case .downloadFailed: return "Не удалось скачать"
        case .regenerateFailed: return "Не удалось перевыпустить"
        }
    }
}
