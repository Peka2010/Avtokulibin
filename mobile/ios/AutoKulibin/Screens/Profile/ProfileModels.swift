//
//  ProfileModels.swift
//  AutoKulibin
//
//  Models for the Profile screen, based on auth API.
//

import Foundation

// MARK: - UserProfile

struct UserProfile: Codable, Sendable {
    let userId: String
    let phoneMasked: String
    let displayName: String?
    let avatarUrl: String?
    let isLocked: Bool
    let isSuspended: Bool
    let createdAt: String
    let updatedAt: String
}

// MARK: - Profile Error

enum ProfileError: LocalizedError {
    case loadFailed
    case updateFailed
    case notAuthenticated

    var errorDescription: String? {
        switch self {
        case .loadFailed: return "Не удалось загрузить профиль"
        case .updateFailed: return "Не удалось обновить профиль"
        case .notAuthenticated: return "Не авторизован"
        }
    }
}
