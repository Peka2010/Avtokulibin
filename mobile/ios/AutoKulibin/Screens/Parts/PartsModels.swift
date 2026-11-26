//
//  PartsModels.swift
//  AutoKulibin
//
//  Typed models matching the backend parts API contract.
//  Covers Parts Search (MS-09), Part Detail + Analogs (MS-10).
//

import Foundation

// MARK: - Availability

enum Availability: String, Codable, Sendable {
    case inStock = "IN_STOCK"
    case low = "LOW"
    case outOfStock = "OUT_OF_STOCK"
}

// MARK: - PartItem (API Contract v1.2.1)

struct PartItem: Identifiable, Codable, Sendable, Equatable {
    let id: String
    let name: String
    let article: String
    let isOriginal: Bool
    let manufacturer: String?
    let priceMin: Double
    let priceMax: Double
    let priceRange: String?
    let compatibility: Double
    let onlineStores: [String]
}

// MARK: - PartDetail

struct PartDetail: Codable, Sendable {
    let partId: String
    let brand: String
    let article: String
    let name: String
    let description: String?
    let price: Double
    let originalPrice: Double?
    let availability: Availability
    let compatibilityScore: Double
    let createdAt: String
    let updatedAt: String
}

// MARK: - PartSearchRequest

struct PartSearchRequest: Codable, Sendable {
    let keyword: String?
    let brand: String?
    let carIds: [String]
}

// MARK: - PartSearchResponse

struct PartSearchResponse: Codable, Sendable {
    let parts: [PartItem]
    let total: Int
    let page: Int
    let pageSize: Int
}

// MARK: - PartCatalogResponse

struct PartCatalogResponse: Codable, Sendable {
    let items: [PartItem]
    let total: Int
    let page: Int
    let pageSize: Int
}

// MARK: - PartAnalogResponse

struct PartAnalogResponse: Codable, Sendable {
    let partId: String
    let analogs: [PartItem]
}

// MARK: - Availability Extension

extension Availability {
    var displayName: String {
        switch self {
        case .inStock: return "В наличии"
        case .low: return "Мало"
        case .outOfStock: return "Нет в наличии"
        }
    }

    var icon: String {
        switch self {
        case .inStock: return "checkmark.circle.fill"
        case .low: return "exclamationmark.circle.fill"
        case .outOfStock: return "xcircle.fill"
        }
    }

    var color: Color {
        switch self {
        case .inStock: return .akSuccess
        case .low: return .akWarning
        case .outOfStock: return .akDanger
        }
    }
}

// MARK: - Compatibility Extension

extension PartItem {
    var compatibilityLabel: String {
        let percentage = Int(compatibility * 100)
        return "\(percentage)% совпадение"
    }

    var compatibilityColor: Color {
        switch compatibility {
        case 0.8...1.0: return .akSuccess
        case 0.5...0.8: return .akWarning
        default: return .akTextSecondary
        }
    }
}

// MARK: - Price Extension

extension PartItem {
    var displayPrice: String {
        if let range = priceRange {
            return range
        }
        return String(format: "%.0f ₽", priceMin)
    }

    var hasDiscount: Bool {
        return priceMax > priceMin
    }
}

// MARK: - Parts Error

enum PartsError: LocalizedError {
    case noResults
    case apiFailed(String)
    case partNotFound

    var errorDescription: String? {
        switch self {
        case .noResults: return "Ничего не найдено"
        case let .apiFailed(msg): return msg
        case .partNotFound: return "Запчасть не найдена"
        }
    }
}
