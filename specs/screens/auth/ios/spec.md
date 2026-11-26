---
spec: auth-ios
version: "1.0.0"
status: approved
owner: iOS Agent
approved_by: Product Owner
approved_date: "2026-11-13"
last_updated: "2026-11-13"
platform: ios
base_spec: "../spec.md"
implementation_status: pending
file_location: "src/mobile/ios/AutoKulibin/Views/"
swiftui_version: "iOS 16+"
navigation_pattern: "NavigationStack"
icon_system: "SF Symbols"
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "iOS platform spec created (pending implementation)"
---

# Auth Screens — iOS Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** iOS (SwiftUI)

---

## Screen Implementation

### Phone Number Entry (1.1) — iOS Platform

#### SwiftUI View

```swift
import SwiftUI

struct PhoneEntryView: View {
    @StateObject private var viewModel: PhoneEntryViewModel
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 24) {
                    // Logo
                    VStack(spacing: 8) {
                        Image(systemName: "car.fill")
                            .font(.system(size: 64))
                            .foregroundColor(.blue)
                        Text("AutoKulibin")
                            .font(.title)
                            .fontWeight(.bold)
                    }

                    Text("Введите номер телефона")
                        .font(.headline)

                    Text("Для входа или регистрации")
                        .font(.subheadline)
                        .foregroundColor(.secondary)

                    // Phone input group
                    HStack(spacing: 0) {
                        // Country prefix
                        VStack(spacing: 4) {
                            Image("ru-flag")
                                .resizable()
                                .frame(width: 24, height: 16)
                            Text("+7")
                                .font(.subheadline)
                                .fontWeight(.semibold)
                        }
                        .frame(width: 60, height: 52)
                        .background(Color.gray.opacity(0.1))
                        .cornerRadius(8, corners: [.topLeft, .bottomLeft])

                        // Phone number input
                        TextField("Введите номер", text: $viewModel.phoneNumber)
                            .keyboardType(.numberPad)
                            .textInputAutocapitalization(.never)
                            .autocorrectionDisabled(true)
                            .frame(height: 52)
                            .padding(.horizontal, 16)
                            .background(Color.gray.opacity(0.1))
                            .cornerRadius(8, corners: [.topRight, .bottomRight])
                    }
                    .overlay(
                        RoundedRectangle(cornerRadius: 8)
                            .stroke(viewModel.isInvalid ? Color.red : Color.gray.opacity(0.3), lineWidth: 1)
                    )

                    Text("Введите номер в формате E.164\nНапример: +7 999 123-45-67")
                        .font(.caption)
                        .foregroundColor(.secondary)
                        .multilineTextAlignment(.center)

                    // Submit button
                    Button(action: { viewModel.submit() }) {
                        if viewModel.isSubmitting {
                            ProgressView()
                                .progressViewStyle(.circular)
                        } else {
                            Text("Отправить код")
                        }
                    }
                    .buttonStyle(.borderedProminent)
                    .controlSize(.large)
                    .disabled(!viewModel.isValid || viewModel.isSubmitting || viewModel.isRateLimited)

                    if viewModel.rateLimited {
                        Text("Отправить повторно через \(viewModel.retryAfter)")
                            .font(.caption)
                            .foregroundColor(.secondary)
                    }

                    Text("Нажимая \"Отправить\", вы соглашаетесь с условиями использования")
                        .font(.caption)
                        .foregroundColor(.secondary)
                        .multilineTextAlignment(.center)
                        .padding(.top)

                    SupportButton {
                        viewModel.openSupport()
                    }
                }
                .padding()
            }
            .navigationTitle("")
            .navigationBarHidden(true)
            .alert("Error", isPresented: $viewModel.showError) {
                Button("OK") { }
            } message: {
                Text(viewModel.errorMessage ?? "Unknown error")
            }
        }
    }
}
```

### SMS Code Entry (1.2) — iOS Platform

```swift
import SwiftUI

struct SMSCodeEntryView: View {
    @StateObject private var viewModel: SMSCodeEntryViewModel
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 24) {
                    Text("Введите код из SMS")
                        .font(.title2)
                        .fontWeight(.semibold)

                    // Masked phone
                    Text(viewModel.maskedPhone)
                        .font(.subheadline)
                        .foregroundColor(.secondary)

                    // 6-digit code inputs
                    HStack(spacing: 8) {
                        ForEach(0..<6, id: \.self) { index in
                            CodeDigitField(
                                text: $viewModel.digits[index],
                                index: index,
                                isFilled: viewModel.digits[index] != nil,
                                isError: viewModel.isError && index == viewModel.errorIndex
                            )
                            .onChange(of: viewModel.digits[index]) { _, newValue in
                                if let char = newValue, !char.isNumber {
                                    viewModel.digits[index] = nil
                                }
                                viewModel.handleDigitInput(index, char: char)
                            }
                        }
                    }

                    // Paste hint
                    if viewModel.isPasted {
                        HStack {
                            Image(systemName: "doc.on.clipboard")
                            Text("Code pasted from clipboard")
                        }
                        .font(.caption)
                        .foregroundColor(.blue)
                    }

                    // Resend button
                    Button(action: { viewModel.resendCode() }) {
                        if viewModel.resending {
                            ProgressView()
                                .progressViewStyle(.circular)
                                .scaleEffect(0.8)
                        } else {
                            Text("Отправить код повторно через \(viewModel.resendCooldown)")
                                .font(.subheadline)
                        }
                    }
                    .disabled(!viewModel.canResend || viewModel.resending)
                    .foregroundColor(.blue)

                    // Verify button
                    Button(action: { viewModel.verify() }) {
                        if viewModel.isSubmitting {
                            ProgressView()
                                .progressViewStyle(.circular)
                        } else {
                            Text("Подтвердить")
                        }
                    }
                    .buttonStyle(.borderedProminent)
                    .controlSize(.large)
                    .disabled(!viewModel.isComplete || viewModel.isSubmitting)

                    // Attempt counter
                    let barsFilled = 6 - viewModel.remainingAttempts
                    HStack {
                        Text("попыток осталось: ")
                        Text(String(repeating: "█", count: max(0, 6 - viewModel.remainingAttempts)))
                        Text(String(repeating: "░", count: min(6, viewModel.remainingAttempts)))
                    }
                    .font(.subheadline)
                    .foregroundColor(.secondary)

                    Text("Не пришёл код? Позвоните нам")
                        .font(.subheadline)
                        .foregroundColor(.secondary)
                        .onTapGesture {
                            viewModel.openSupportWithPreFilledContext()
                        }

                    SupportButton {
                        viewModel.openSupport()
                    }
                }
                .padding()
            }
            .navigationTitle("")
            .navigationBarHidden(true)
            .alert("Too many attempts", isPresented: $viewModel.isBlocked) {
                Button("OK") { }
            } message: {
                Text("Слишком много попыток. Повтор через 15 мин")
            }
        }
    }
}

// Helper: Single digit field
struct CodeDigitField: View {
    @Binding var text: Character?
    let index: Int
    let isFilled: Bool
    let isError: Bool

    var body: some View {
        ZStack {
            if let char = text {
                Text(String(char))
                    .font(.system(size: 24, weight: .semibold))
            }
        }
        .frame(width: 44, height: 48)
        .background(isFilled ? Color.blue.opacity(0.1) : Color.clear)
        .border(isError ? Color.red : Color.gray.opacity(0.3), width: 2)
        .cornerRadius(8)
    }
}
```

#### ViewModel

```swift
import Combine

class PhoneEntryViewModel: ObservableObject {
    @Published var phoneNumber: String = ""
    @Published var isSubmitting: Bool = false
    @Published var isRateLimited: Bool = false
    @Published var retryAfter: String = ""
    @Published var isValid: Bool { phoneNumber.count == 10 }
    @Published var isInvalid: Bool = false
    @Published var showError: Bool = false
    @Published var errorMessage: String = ""

    private var rateLimitTimer: Timer?
    private let authClient: AuthAPI

    init(authClient: AuthAPI) {
        self.authClient = authClient
    }

    func submit() {
        guard isValid else {
            isInvalid = true
            return
        }
        guard !isRateLimited else { return }

        isSubmitting = true
        Task {
            do {
                let phone = "+7\(phoneNumber)"
                _ = try await authClient.sendSms(phone: phone)
                isSubmitting = false
                // Navigate to SMS code entry
            } catch {
                errorMessage = error.localizedDescription
                showError = true
                isSubmitting = false
            }
        }
    }
}

class SMSCodeEntryViewModel: ObservableObject {
    @Published var digits: [Character?] = Array(repeating: nil, count: 6)
    @Published var isSubmitting: Bool = false
    @Published var resending: Bool = false
    @Published var resendCooldown: String = "00:30"
    @Published var canResend: Bool = false
    @Published var remainingAttempts: Int = 5
    @Published var isError: Bool = false
    @Published var errorIndex: Int = 0
    @Published var isPasted: Bool = false
    @Published var isBlocked: Bool = false
    @Published var maskedPhone: String = ""

    private var resendTimer: Timer?
    private let authClient: AuthAPI

    init(authClient: AuthAPI, maskedPhone: String) {
        self.authClient = authClient
        self.maskedPhone = maskedPhone
    }

    var isComplete: Bool {
        digits.allSatisfy { $0 != nil }
    }

    var code: String {
        digits.compactMap { $0 }.joined()
    }

    func handleDigitInput(_ index: Int, char: Character?) {
        if let char = char, char.isNumber {
            if index < 5 {
                // Auto-advance to next field
            }
            // Auto-submit if all 6 filled
            if isComplete {
                Task {
                    await verify()
                }
            }
        }
    }

    func verify() {
        guard isComplete, remainingAttempts > 0 else { return }
        isSubmitting = true
        Task {
            do {
                _ = try await authClient.verifyCode(phone: "+7", code: code)
                // Save tokens, navigate to Garage
                isSubmitting = false
            } catch {
                isError = true
                errorIndex = 0
                remainingAttempts -= 1
                isSubmitting = false
                // Shake animation
            }
        }
    }

    func resendCode() {
        resending = true
        Task {
            do {
                _ = try await authClient.sendSms(phone: "+7")
                resending = false
                startResendCooldown()
            } catch {
                resending = false
            }
        }
    }

    private func startResendCooldown() {
        var seconds = 30
        resendTimer = Timer.scheduledTimer(withTimeInterval: 1, repeats: true) { [weak self] _ in
            guard let self else { return }
            seconds -= 1
            if seconds <= 0 {
                canResend = true
                resendTimer?.invalidate()
            } else {
                resendCooldown = String(format: "00:%02d", seconds)
            }
        }
    }
}
```

#### Component Mapping

| Shared Spec Element | iOS SwiftUI Component | SF Symbol |
|---------------------|----------------------|-----------|
| Logo | `Image(systemName: "car.fill")` | `car.fill` |
| Country prefix | `Text("+7")` with flag image | — |
| Phone input | `TextField` with `.numberPad` | — |
| Code digit field | Custom `CodeDigitField` | — |
| Submit button | `Button` .borderedProminent | — |
| Resend button | `Button` .foregroundColor(.blue) | `arrow.clockwise` |
| Loading state | `ProgressView()` | `spinner` |
| Error state | `.alert()` | `exclamationmark.circle` |
| Support button | `Button(action: { openSupport() })` | `gearshape` |

#### Navigation

| Action | Navigation Code |
|--------|----------------|
| Phone → SMS | `dismiss()`, present `SMSCodeEntryView` via sheet or NavigationLink |
| SMS → Garage | `dismiss()`, navigate to `GarageView` |
| Back from Phone | `dismiss()` |
| Modal presentation | `.sheet(isPresented: $showSupport) { SupportMenuView() }` |

---

## Implementation Checklist

- [ ] SwiftUI View with NavigationStack
- [ ] ViewModel with ObservableObject pattern
- [ ] API client integration (URLSession + Codable)
- [ ] All 4 states: loading, empty, content, error
- [ ] SF Symbols for all icons
- [ ] Accessibility labels + hints
- [ ] Design tokens (colors, spacing, radius)
- [ ] Support button [⚙️] with SF Symbol `gearshape`
- [ ] Safe area handling
- [ ] Dark mode support (ColorScheme)

---

## Test Coverage

| Test File | Tests | Status |
|-----------|-------|:------:|
| `AutoKulibinTests/PhoneEntryViewTests.swift` | TBD | ⏳ |
| `AutoKulibinTests/SMSCodeEntryViewTests.swift` | TBD | ⏳ |
| `AutoKulibinTests/PhoneEntryViewModelTests.swift` | TBD | ⏳ |
| `AutoKulibinTests/SMSCodeEntryViewModelTests.swift` | TBD | ⏳ |
