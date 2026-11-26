//
//  ProfileView.swift
//  AutoKulibin
//
//  MS-16: Profile / Settings screen.
//  Features: user info display, edit name, logout,
//  app version, privacy policy links.
//  API: GET /auth/me
//

import SwiftUI

// MARK: - ProfileView

struct ProfileView: View {
    @StateObject private var viewModel: ProfileViewModel
    var onLogout: (() -> Void)?

    init(onLogout: (() -> Void)? = nil) {
        _viewModel = StateObject(wrappedValue: ProfileViewModel(
            apiClient: .shared,
            onLogout: {
                onLogout?()
            }
        ))
    }

    @State private var editingName: Bool = false
    @State private var tempName: String = ""

    var body: some View {
        NavigationView {
            ScrollView {
                VStack(spacing: AKSpacing.lg) {
                    // ── Profile Header ──
                    profileHeader

                    // ── Account Section ──
                    accountSection

                    // ── App Info ──
                    appInfoSection

                    // ── Logout ──
                    logoutSection
                }
                .padding(.horizontal, AKSpacing.md)
                .padding(.top, AKSpacing.sm)
            }
            .navigationTitle("Профиль")
            .task {
                await viewModel.loadProfile()
            }
        }
    }

    // MARK: - Profile Header

    private var profileHeader: some View {
        VStack(spacing: AKSpacing.md) {
            // Avatar
            Circle()
                .fill(Color.akPrimaryLight)
                .frame(width: 72, height: 72)
                .overlay(
                    Text(viewModel.displayName.isEmpty ? viewModel.profile?.phoneMasked.prefix(2) ?? "А" : String(viewModel.displayName.prefix(1)).uppercased())
                        .font(.system(size: 28, weight: .semibold))
                        .foregroundColor(.akPrimary)
                )

            // Name
            if let name = viewModel.displayName, !name.isEmpty {
                Text(name)
                    .font(.akHeadingSmall)
                    .fontWeight(.semibold)
                    .foregroundColor(.akTextPrimary)
            }

            // Phone
            if let phone = viewModel.profile?.phoneMasked {
                Text(phone)
                    .font(.akBodySmall)
                    .foregroundColor(.akTextSecondary)
            }
        }
        .padding(.lg)
        .background(Color.akBackgroundPrimary)
        .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
        .shadow(color: Color.black.opacity(0.05), radius: 4, x: 0, y: 2)
    }

    // MARK: - Account Section

    private var accountSection: some View {
        VStack(alignment: .leading, spacing: AKSpacing.sm) {
            Text("Аккаунт")
                .font(.akCaption)
                .fontWeight(.semibold)
                .foregroundColor(.akTextSecondary)
                .padding(.horizontal, AKSpacing.md)

            VStack(spacing: 0) {
                // Name row
                HStack {
                    Image(systemName: "person.circle")
                        .foregroundColor(.akTextSecondary)
                    Text("Имя")
                        .foregroundColor(.akTextSecondary)
                    Spacer()
                    if editingName {
                        TextField("Введите имя", text: $viewModel.displayName)
                            .textFieldStyle(.plain)
                            .onAppear { tempName = viewModel.displayName }
                            .onDisappear {
                                if tempName != viewModel.displayName {
                                    viewModel.displayName = tempName
                                }
                            }
                            .keyboardType(.default)
                            .autocapitalization(.words)
                    } else {
                        Text(viewModel.displayName.isEmpty ? "Не указано" : viewModel.displayName)
                            .foregroundColor(.akTextPrimary)
                    }
                }
                .padding(.vertical, AKSpacing.md)
                .padding(.horizontal, AKSpacing.md)
                .background(Color.akBackgroundPrimary)

                Divider()

                // Phone row (non-editable)
                HStack {
                    Image(systemName: "phone")
                        .foregroundColor(.akTextSecondary)
                    Text("Телефон")
                        .foregroundColor(.akTextSecondary)
                    Spacer()
                    Text(viewModel.profile?.phoneMasked ?? "—")
                        .foregroundColor(.akTextPrimary)
                }
                .padding(.vertical, AKSpacing.md)
                .padding(.horizontal, AKSpacing.md)
                .background(Color.akBackgroundPrimary)
            }
            .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
            .shadow(color: Color.black.opacity(0.05), radius: 4, x: 0, y: 2)
        }
    }

    // MARK: - App Info Section

    private var appInfoSection: some View {
        VStack(alignment: .leading, spacing: AKSpacing.sm) {
            Text("Приложение")
                .font(.akCaption)
                .fontWeight(.semibold)
                .foregroundColor(.akTextSecondary)
                .padding(.horizontal, AKSpacing.md)

            VStack(spacing: 0) {
                InfoRow(icon: "doc.plaintext", label: "Условия использования", value: "")
                Divider()
                InfoRow(icon: "lock.fill", label: "Политика конфиденциальности", value: "")
                Divider()
                HStack {
                    Image(systemName: "info.circle")
                        .foregroundColor(.akTextSecondary)
                    Text("Версия")
                        .foregroundColor(.akTextSecondary)
                    Spacer()
                    Text("1.0.0")
                        .foregroundColor(.akTextSecondary)
                }
                .padding(.vertical, AKSpacing.md)
                .padding(.horizontal, AKSpacing.md)
                .background(Color.akBackgroundPrimary)
            }
            .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
            .shadow(color: Color.black.opacity(0.05), radius: 4, x: 0, y: 2)
        }
    }

    // MARK: - Logout Section

    private var logoutSection: some View {
        Button(action: { viewModel.logout() }) {
            HStack {
                Spacer()
                Label("Выйти", systemImage: "rectangle.portrait.and.arrow.right")
                    .font(.akBodyMedium)
                    .foregroundColor(.akDanger)
                Spacer()
            }
            .padding(.vertical, AKSpacing.md)
            .background(Color.white.opacity(0.01))
        }
        .buttonStyle(.plain)
        .disabled(viewModel.isLoggingOut)
    }
}

// MARK: - Info Row

struct InfoRow: View {
    let icon: String
    let label: String
    let value: String

    var body: some View {
        HStack {
            Image(systemName: icon)
                .foregroundColor(.akTextSecondary)
            Text(label)
                .foregroundColor(.akTextSecondary)
            Spacer()
            if !value.isEmpty {
                Text(value)
                    .foregroundColor(.akTextSecondary)
            }
        }
        .padding(.vertical, AKSpacing.md)
        .padding(.horizontal, AKSpacing.md)
        .background(Color.akBackgroundPrimary)
    }
}

// MARK: - Preview

#Preview {
    ProfileView()
}
