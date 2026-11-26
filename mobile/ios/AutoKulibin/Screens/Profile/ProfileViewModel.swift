//
//  ProfileViewModel.swift
//  AutoKulibin
//
//  ViewModel for the Profile screen.
//  Handles API calls for profile loading, updating.
//

import Foundation
import SwiftUI

// MARK: - ProfileViewModel

@MainActor
final class ProfileViewModel: ObservableObject {

    @Published var profile: UserProfile? = nil
    @Published var isLoading: Bool = false
    @Published var errorMessage: String? = nil
    @Published var displayName: String = ""
    @Published var isLoggingOut: Bool = false

    private let apiClient: APIClient
    private var onLogout: (() -> Void)?

    init(apiClient: APIClient, onLogout: @escaping () -> Void = {}) {
        self.apiClient = apiClient
        self.onLogout = onLogout
    }

    func loadProfile() async {
        isLoading = true
        errorMessage = nil

        do {
            let profile: UserProfile = try await apiClient.request(
                "/api/v1/auth/me", method: "GET"
            )
            self.profile = profile
            displayName = profile.displayName ?? ""
        } catch {
            errorMessage = "Не удалось загрузить профиль"
        }

        isLoading = false
    }

    func updateDisplayName(_ name: String) async -> Bool {
        guard let profile = profile else { return false }
        // In production: PUT /users/me with display_name
        // For now, just update locally (stub)
        displayName = name
        return true
    }

    func logout() async {
        isLoggingOut = true

        do {
            // POST /auth/logout
            _ = try await apiClient.request(
                "/api/v1/auth/logout", method: "POST"
            )
        } catch {
            // Even if logout API fails, clear local state
            print("Logout API error: \(error)")
        }

        // Clear local state
        await mainActor {
            self.isLoggingOut = false
        }

        // Trigger logout callback
        onLogout?()
    }
}
