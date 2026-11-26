---
spec: profile-ios
version: "1.0.0"
status: approved
owner: iOS Agent
approved_by: Product Owner
approved_date: "2026-11-13"
last_updated: "2026-11-13"
platform: ios
base_spec: "../spec.md"
implementation_status: pending
file_location: "src/mobile/ios/AutoKulibin/Views/Profile/"
swiftui_version: "iOS 16+"
navigation_pattern: "NavigationStack"
icon_system: "SF Symbols"
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "iOS platform spec created (pending implementation)"
---

# Profile Screens — iOS Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** iOS (SwiftUI)

---

## Screen Implementation

### View Profile (9.1) — iOS Platform

#### SwiftUI View

```swift
import SwiftUI

struct ProfileView: View {
    @StateObject private var viewModel: ProfileViewModel
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 16) {
                    // Profile card
                    VStack(spacing: 8) {
                        // Avatar
                        Image(systemName: "person.circle.fill")
                            .font(.system(size: 64))
                            .foregroundColor(.gray)

                        Text(viewModel.maskedPhone)
                            .font(.subheadline)
                            .foregroundColor(.secondary)

                        Text(viewModel.name)
                            .font(.title2)
                            .fontWeight(.bold)
                    }
                    .padding()
                    .frame(maxWidth: .infinity)
                    .background(Color(.systemGray6))
                    .cornerRadius(16)

                    // Sections
                    ProfileSection(title: "👤 Личные данные") {
                        ProfileRow(label: "Имя", value: viewModel.name, onTap: { viewModel.goToEdit() })
                        ProfileRow(label: "Email", value: viewModel.email, onTap: { viewModel.goToEdit() })
                        ProfileRow(label: "Телефон", value: viewModel.maskedPhone)
                    }

                    ProfileSection(title: "🔐 Безопасность") {
                        Toggle("Биометрия", isOn: .constant(true))
                            .disabled(true)
                        ProfileRow(label: "Сменить пароль", value: "→")
                        ProfileRow(label: "Активные сессии", value: "\(viewModel.sessionCount) активных")
                    }

                    ProfileSection(title: "⚙️ Приложения") {
                        Toggle("Уведомления", isOn: $viewModel.notificationsEnabled)
                    }

                    ProfileSection(title: "") {
                        ProfileRow(label: "📖 Условия использования", value: "→")
                        ProfileRow(label: "🔒 Политика конфиденциальности", value: "→")
                        Text("Версия приложения: \(viewModel.appVersion)")
                            .font(.caption)
                            .foregroundColor(.secondary)
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .padding(.vertical, 8)
                    }

                    // Logout
                    Button(role: .destructive) {
                        viewModel.showLogoutAlert = true
                    } label: {
                        HStack {
                            Image(systemName: "rectangle.portrait.and.arrow.right")
                            Text("Выйти из аккаунта")
                        }
                        .frame(maxWidth: .infinity)
                    }
                    .buttonStyle(.bordered)
                    .controlSize(.large)
                    .padding(.horizontal)

                    Spacer()
                }
                .padding()
            }
            .navigationTitle("Профиль")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Button("← Back") { dismiss() }
                }
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button("Edit") { viewModel.goToEdit() }
                }
            }
            .alert("Выйти из аккаунта?", isPresented: $viewModel.showLogoutAlert) {
                Button("Отмена", role: .cancel) { }
                Button("Выйти", role: .destructive) {
                    viewModel.logout()
                }
            } message: {
                Text("Все сессии будут удалены.")
            }
        }
    }
}

// Reusable profile row
struct ProfileRow: View {
    let label: String
    let value: String
    let onTap: (() -> Void)?

    var body: some View {
        HStack {
            Text(label)
            Spacer()
            Text(value)
                .foregroundColor(.secondary)
        }
        .contentShape(Rectangle())
        .onTapGesture {
            onTap?()
        }
    }
}

// Reusable section
struct ProfileSection<Content: View>: View {
    let title: String
    @ViewBuilder let content: () -> Content

    var body: some View {
        if !title.isEmpty {
            Section(header: Text(title).font(.headline)) {
                content()
            }
        } else {
            VStack(spacing: 0) {
                content()
            }
            .padding(.vertical, 4)
        }
    }
}
```

#### ViewModel

```swift
class ProfileViewModel: ObservableObject {
    @Published var name: String = ""
    @Published var email: String = ""
    @Published var maskedPhone: String = ""
    @Published var appVersion: String = "1.0.0 (42)"
    @Published var sessionCount: Int = 1
    @Published var notificationsEnabled: Bool = true
    @Published var showLogoutAlert: Bool = false

    private let authApi: AuthAPI

    init(authApi: AuthAPI) {
        self.authApi = authApi
        loadProfile()
    }

    func loadProfile() {
        Task {
            do {
                let profile = try await authApi.getProfile()
                self.name = profile.name ?? ""
                self.email = profile.email ?? ""
                self.maskedPhone = Self.maskPhone(profile.phone)
                self.sessionCount = profile.sessionCount
            } catch {
                // Handle error
            }
        }
    }

    func goToEdit() {
        // Navigate to EditProfileView
    }

    func logout() {
        Task {
            do {
                try await authApi.logout()
                // Clear tokens, navigate to login
            } catch {
                // Show error
            }
        }
    }

    static func maskPhone(_ phone: String) -> String {
        // +7 (*** *)-**-45-67
        guard phone.count > 4 else { return phone }
        let last4 = phone.suffix(4)
        return "+7 (***)-**-\(last4)"
    }
}
```

---

### Edit Profile (9.2) — iOS Platform

#### SwiftUI View

```swift
import SwiftUI

struct EditProfileView: View {
    @StateObject private var viewModel: EditProfileViewModel
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            Form {
                // Avatar
                Section {
                    HStack {
                        Image(systemName: "person.circle.fill")
                            .font(.system(size: 48))
                            .foregroundColor(.gray)
                        Spacer()
                        Button("Изменить фото") {
                            viewModel.showAvatarPicker = true
                        }
                    }
                }

                // Name
                Section("Имя") {
                    TextField("Ivan Petrov", text: $viewModel.name)
                        .onChange(of: viewModel.name) { _, newValue in
                            viewModel.validateName(newValue)
                        }
                    if !viewModel.nameError.isEmpty {
                        Text(viewModel.nameError)
                            .font(.caption)
                            .foregroundColor(.red)
                    }
                }

                // Email
                Section("Email") {
                    TextField("ivan@example.com", text: $viewModel.email)
                        .keyboardType(.emailAddress)
                        .textInputAutocapitalization(.never)
                        .onChange(of: viewModel.email) { _, newValue in
                            viewModel.validateEmail(newValue)
                        }
                    if !viewModel.emailError.isEmpty {
                        Text(viewModel.emailError)
                            .font(.caption)
                            .foregroundColor(.red)
                    }
                }

                // Phone (readonly)
                Section("Телефон (нельзя изменить)") {
                    Text(viewModel.maskedPhone)
                        .foregroundColor(.secondary)
                    Text("Телефон привязан к SMS-аутентификации")
                        .font(.caption)
                        .foregroundColor(.secondary)
                }
            }
            .navigationTitle("Редактирование профиля")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Button("← Back") { dismiss() }
                }
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button("Сохранить") {
                        viewModel.saveProfile()
                    }
                    .fontWeight(.semibold)
                    .disabled(!viewModel.isValid || viewModel.isSaving)
                }
            }
            .alert("Ошибка", isPresented: $viewModel.showError) {
                Button("OK") { }
            } message: {
                Text(viewModel.errorMessage)
            }
            .sheet(isPresented: $viewModel.showAvatarPicker) {
                // Avatar picker
            }
        }
    }
}
```

#### ViewModel

```swift
class EditProfileViewModel: ObservableObject {
    @Published var name: String = ""
    @Published var email: String = ""
    @Published var maskedPhone: String = ""
    @Published var nameError: String = ""
    @Published var emailError: String = ""
    @Published var isSaving: Bool = false
    @Published var showError: Bool = false
    @Published var errorMessage: String = ""
    @Published var showAvatarPicker: Bool = false

    private let authApi: AuthAPI

    var isValid: Bool {
        !name.isEmpty && name.count <= 100 &&
        Self.isValidEmail(email)
    }

    init(authApi: AuthAPI, profile: ProfileData) {
        self.authApi = authApi
        self.name = profile.name ?? ""
        self.email = profile.email ?? ""
        self.maskedPhone = profile.maskedPhone
    }

    static func isValidEmail(_ email: String) -> Bool {
        let regex = "^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$"
        return email.range(of: regex, options: .regularExpression) != nil
    }

    func validateName(_ newName: String) {
        if newName.isEmpty {
            nameError = "Имя не может быть пустым"
        } else if newName.count > 100 {
            nameError = "Имя слишком длинное (макс. 100)"
        } else {
            nameError = ""
        }
    }

    func validateEmail(_ newEmail: String) {
        if !Self.isValidEmail(newEmail) {
            emailError = "Неверный формат email"
        } else {
            emailError = ""
        }
    }

    func saveProfile() {
        guard isValid else { return }
        isSaving = true

        Task {
            do {
                try await authApi.updateProfile(name: name, email: email)
                isSaving = false
                dismiss()
            } catch {
                errorMessage = error.localizedDescription
                showError = true
                isSaving = false
            }
        }
    }
}

struct ProfileData {
    let name: String?
    let email: String?
    let phone: String
    let maskedPhone: String
}
```

---

### Logout Confirmation (9.3) — iOS Platform

Handled via `.alert` in `ProfileView` (see Profile View section above). The alert presents the confirmation dialog with two actions: "Отмена" and "Выйти".

---

## Component Mapping

| Shared Spec Element | iOS SwiftUI Component | SF Symbol |
|---------------------|----------------------|-----------|
| Avatar | `Image(systemName: "person.circle.fill")` | `person.circle.fill` |
| Personal info icon | `Text("👤 Личные данные")` | — |
| Security icon | `Text("🔐 Безопасность")` | — |
| App settings icon | `Text("⚙️ Приложения")` | `gearshape` |
| Logout icon | `Image(systemName: "rectangle.portrait.and.arrow.right")` | `rectangle.portrait.and.arrow.right` |
| Toggle | `Toggle(isOn: $value)` | — |
| Edit button | `Text("Edit")` | `pencil` |
| Save button | `Text("Сохранить")` | `checkmark` |
| Support button | `Button(action: { openSupport() })` | `gearshape` |
| Loading | `ProgressView()` | `spinner` |
| Error state | `.alert()` | `exclamationmark.circle` |

---

## Navigation

| Action | Navigation Code |
|--------|----------------|
| Profile → Edit | `NavigationLink` to `EditProfileView` |
| Edit → Profile | `dismiss()` |
| Logout | `authApi.logout()` → `dismiss()` → navigate to login |
| Support | `.sheet { SupportMenuView() }` |

---

## Design Tokens (iOS)

| Token | SwiftUI Value | Source |
|-------|---------------|--------|
| Primary | `Color.blue` | `Color(#1E40AF)` |
| Success | `Color.green` | `Color(#22C55E)` |
| Warning | `Color.orange` | `Color(#EAB308)` |
| Error | `Color.red` | `Color(#EF4444)` |
| Text primary | `Color.primary` | System |
| Text secondary | `Color.secondary` | System |
| Radius S2 | `8` | `cornerRadius(8)` |
| Radius S4 | `16` | `cornerRadius(16)` |

---

## Implementation Checklist

- [ ] ProfileView with ScrollView and sections
- [ ] EditProfileView with Form and validation
- [ ] Logout alert with confirmation
- [ ] ViewModel with ObservableObject pattern
- [ ] API client integration (URLSession + Codable)
- [ ] All states: loading, empty, content, error
- [ ] SF Symbols for all icons
- [ ] Accessibility labels + hints
- [ ] Design tokens (colors, spacing, radius)
- [ ] Support button [⚙️] with SF Symbol `gearshape`
- [ ] Safe area handling
- [ ] Dark mode support (ColorScheme)
- [ ] Phone number readonly in edit mode

---

## Test Coverage

| Test File | Tests | Status |
|-----------|-------|:------:|
| `AutoKulibinTests/ProfileViewModelTests.swift` | Load profile | ⏳ |
| `AutoKulibinTests/EditProfileViewModelTests.swift` | Validate, save | ⏳ |
| `AutoKulibinTests/ProfileViewTests.swift` | Sections display | ⏳ |
| `AutoKulibinTests/LogoutTests.swift` | Logout flow | ⏳ |
