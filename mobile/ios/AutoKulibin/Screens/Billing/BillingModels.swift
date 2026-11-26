//
//  BillingModels.swift
//  AutoKulibin
//
//  Typed models matching the backend billing/payment API contract.
//  Covers Payment Flow (MS-14) + Payment Result (MS-15).
//

import Foundation

// MARK: - PaymentMethod

enum PaymentMethod: String, Codable, Sendable, CaseIterable {
    case sbp
    case card
    case wallet

    var displayName: String {
        switch self {
        case .sbp: return "СБП"
        case .card: return "Банковская карта"
        case .wallet: return "Электронный кошелёк"
        }
    }

    var icon: String {
        switch self {
        case .sbp: return "sparkle"
        case .card: return "creditcard"
        case .wallet: return "dollarsign.circle"
        }
    }
}

// MARK: - PaymentStatus

enum PaymentStatus: String, Codable, Sendable {
    case pending, processing, completed, failed, refunded
}

// MARK: - PaymentRequest

struct PaymentRequest: Codable, Sendable {
    let amountSnapshot: Double
    let paymentMethod: String
    let diagnosisId: String?
    let techcardId: String?
}

// MARK: - PaymentResponse

struct PaymentResponse: Codable, Sendable {
    let paymentId: String
    let amountSnapshot: Double
    let currency: String
    let paymentMethod: String
    let status: PaymentStatus
    let idempotencyKey: String

    static func == (lhs: PaymentResponse, rhs: PaymentResponse) -> Bool {
        return lhs.paymentId == rhs.paymentId
    }
}

// MARK: - PaymentIntentResponse (with checkout_url)

struct PaymentIntentResponse: Codable, Sendable {
    let paymentId: String
    let checkoutUrl: String
    let amount: Double
    let currency: String
    let status: PaymentStatus
    let expiresAt: String?
}

// MARK: - PaymentDetail

struct PaymentDetail: Codable, Sendable {
    let paymentId: String
    let userId: String?
    let amountSnapshot: Double
    let currency: String
    let paymentMethod: String
    let status: PaymentStatus
    let idempotencyKey: String
    let diagnosisId: String?
    let techcardId: String?
    let createdAt: String
    let updatedAt: String?
}

// MARK: - PaymentHistoryResponse

struct PaymentHistoryResponse: Codable, Sendable {
    let payments: [PaymentResponse]
    let total: Int
    let cursor: String?
    let hasMore: Bool
}

// MARK: - Date Helpers

extension PaymentResponse {
    var formattedAmount: String {
        return String(format: "%.0f ₽", amountSnapshot)
    }

    var statusLabel: String {
        switch status {
        case .pending: return "Ожидание"
        case .processing: return "Обработка"
        case .completed: return "Оплачено"
        case .failed: return "Ошибка"
        case .refunded: return "Возврат"
        }
    }

    var statusColor: Color {
        switch status {
        case .completed: return .akSuccess
        case .failed: return .akDanger
        case .pending, .processing: return .akWarning
        case .refunded: return .akTextSecondary
        }
    }

    var statusIcon: String {
        switch status {
        case .completed: return "checkmark.circle.fill"
        case .failed: return "xmark.circle.fill"
        case .pending, .processing: return "clock.fill"
        case .refunded: return "arrow.uturn.backward.circle.fill"
        }
    }
}

// MARK: - Payment Error

enum PaymentError: LocalizedError {
    case invalidAmount
    case apiFailed(String)
    case checkoutFailed
    case paymentNotFound

    var errorDescription: String? {
        switch self {
        case .invalidAmount: return "Некорректная сумма"
        case let .apiFailed(msg): return msg
        case .checkoutFailed: return "Не удалось открыть форму оплаты"
        case .paymentNotFound: return "Платёж не найден"
        }
    }
}
