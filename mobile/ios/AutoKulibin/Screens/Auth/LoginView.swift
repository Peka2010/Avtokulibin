//
//  LoginView.swift
//  AutoKulibin
//
//  MS-01: Login screen — SMS request entry point.
//  Features: E.164 phone validation, rate-limit countdown, brand logo.
//  API: POST /auth/sms/request
//

import SwiftUI

// MARK: - LoginView

struct LoginView: View {
    @StateObject private var viewModel = LoginViewModel()
    
    // Navigation callback: called when login succeeds
    var onLoginSuccess: (() -> Void)?
    
    var body: some View {
        VStack(spacing: AKSpacing.lg) {
            // ── Logo + Brand ──
            VStack(spacing: AKSpacing.sm) {
                Image(systemName: "car.fill")
                    .font(.system(size: 64))
                    .foregroundColor(.akPrimary)
                    .frame(width: 80, height: 80)
                    .background(Color.akPrimaryLight)
                    .clipShape(Circle())
                
                Text("АвтоКулибин")
                    .font(.akHeadingLarge)
                    .foregroundColor(.akTextPrimary)
                
                Text("AI-диагностика авто")
                    .font(.akBodyMedium)
                    .foregroundColor(.akTextSecondary)
            }
            .padding(.top, AKSpacing.twoXl)
            
            Divider()
            
            // ── Phone Input ──
            VStack(spacing: AKSpacing.sm) {
                Text("Введите номер телефона")
                    .font(.akHeadingSmall)
                    .foregroundColor(.akTextPrimary)
                
                TextField("+7 (___) ___-__-__", text: $viewModel.formattedPhone)
                    .font(.akBodyLarge)
                    .keyboardType(.phonePad)
                    .textInputAutocapitalization(.never)
                    .autocorrection(.disabled)
                    .padding(.horizontal, AKSpacing.md)
                    .padding(.vertical, AKSpacing.md)
                    .background(Color.akBackgroundSecondary)
                    .clipShape(RoundedRectangle(cornerRadius: AKRadius.sm))
                    .overlay(
                        RoundedRectangle(cornerRadius: AKRadius.sm)
                            .stroke(
                                viewModel.validationBorderColor,
                                lineWidth: viewModel.isValid ? 2 : 0.5
                            )
                    )
                
                // Validation error
                if let error = viewModel.validationError {
                    Text(error)
                        .font(.akBodySmall)
                        .foregroundColor(.akDanger)
                        .frame(maxWidth: .infinity, alignment: .leading)
                }
                
                // Rate-limit countdown
                if let countdown = viewModel.countdownSeconds, countdown > 0 {
                    Text("Отправить повторно через \(formatCountdown(countdown))")
                        .font(.akBodySmall)
                        .foregroundColor(.akTextSecondary)
                }
            }
            .padding(.horizontal, AKSpacing.lg)
            
            Spacer()
            
            // ── Submit Button ──
            VStack(spacing: AKSpacing.md) {
                Button(action: viewModel.requestSMS) {
                    HStack {
                        if viewModel.isLoading {
                            ProgressView()
                                .progressViewStyle(.circular)
                                .tint(.white)
                        }
                        Text("Отправить код")
                            .font(.akButtonText)
                    }
                    .foregroundColor(.white)
                    .frame(maxWidth: .infinity)
                    .padding(.vertical, AKSpacing.md)
                    .background(viewModel.canSubmit ? Color.akPrimary : Color.akPrimary.opacity(0.4))
                    .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
                }
                .disabled(!viewModel.canSubmit || viewModel.isLoading)
                
                // Legal text
                Text(
                    """
                    Нажимая кнопку, вы принимаете
                    условия политики конфиденциальности
                    """
                )
                .font(.akBodySmall)
                .foregroundColor(.akTextSecondary)
                .multilineTextAlignment(.center)
                .padding(.bottom, AKSpacing.lg)
            }
        }
        .padding(.horizontal, AKSpacing.lg)
        .overlay(
            content: {
                if let errorMessage = viewModel.errorMessage {
                    AlertView(message: errorMessage)
                }
            },
            alignment: .bottom
        )
        .onReceive(viewModel.$showSuccess) { success in
            if success {
                onLoginSuccess?()
            }
        }
    }
    
    // MARK: - Helpers
    
    private func formatCountdown(_ seconds: Int) -> String {
        let minutes = seconds / 60
        let secs = seconds % 60
        return "\(minutes):\(String(format: "%02d", secs))"
    }
}

// MARK: - Alert Overlay (simple inline error banner)

struct AlertView: View {
    let message: String
    
    var body: some View {
        VStack {
            Spacer()
            HStack {
                Image(systemName: "exclamationmark.triangle.fill")
                    .foregroundColor(.akDanger)
                Text(message)
                    .font(.akBodySmall)
                    .foregroundColor(.akTextPrimary)
                    .lineLimit(2)
                Spacer()
            }
            .padding(.md)
            .background(Color.akBackgroundPrimary)
            .shadow(radius: 8)
            .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
            .padding(.horizontal, AKSpacing.lg)
            .padding(.bottom, AKSpacing.lg)
        }
    }
}

// MARK: - LoginViewModel

@MainActor
class LoginViewModel: ObservableObject {
    // ── State ──
    @Published var formattedPhone: String = ""
    @Published var isLoading: Bool = false
    @Published var errorMessage: String? = nil
    @Published var countdownSeconds: Int? = nil
    @Published var showSuccess: Bool = false
    
    // MARK: - Validation
    
    /// Raw E.164 phone (digits only, starting with +7 or +8)
    private var rawPhone: String {
        // Strip everything except digits
        return formattedPhone.components(separatedBy: CharacterSet.decimalDigits.inverted).joined()
    }
    
    /// Full E.164 number: converts +8 to +7, validates 11 digits
    var e164Phone: String? {
        var digits = rawPhone
        // Convert +8 to +7
        if digits.hasPrefix("8") && digits.count == 11 {
            digits = "7" + digits.dropFirst()
        }
        // Must start with 7 and be 11 digits
        guard digits.hasPrefix("7") && digits.count == 11 else { return nil }
        return "+\(digits)"
    }
    
    /// Whether the phone input is valid for submission
    var isValid: Bool {
        return e164Phone != nil
    }
    
    /// Validation error message (nil when valid)
    var validationError: String? {
        let digits = rawPhone
        if digits.isEmpty { return nil }
        if !digits.hasPrefix("7") && !digits.hasPrefix("8") {
            return "Введите номер в формате +7 (999) 123-45-67"
        }
        if digits.count > 11 {
            return "Номер должен содержать 11 цифр"
        }
        if digits.count >= 11 && !digits.hasPrefix("7") && !digits.hasPrefix("8") {
            return "Введите номер в формате +7 (999) 123-45-67"
        }
        if digits.count > 0 && digits.count < 11 && isValid {
            return nil
        }
        if digits.count > 0 && digits.count < 11 && !isValid {
            return "Введите номер в формате +7 (999) 123-45-67"
        }
        return nil
    }
    
    /// Can the submit button be pressed?
    var canSubmit: Bool {
        return isValid && !formattedPhone.isEmpty && !isLoading && (countdownSeconds == nil || countdownSeconds! <= 0)
    }
    
    /// Border color for the text field
    var validationBorderColor: Color {
        if let error = validationError, !rawPhone.isEmpty {
            return .akDanger
        }
        if isValid && !rawPhone.isEmpty {
            return .akSuccess
        }
        return .akTextSecondary
    }
    
    // MARK: - Actions
    
    /// Format the phone number with spaces and parentheses as the user types
    func formatPhoneNumber(_ text: String) {
        let digits = text.components(separatedBy: CharacterSet.decimalDigits.inverted).joined()
        var formatted = ""
        
        for (index, char) in digits.enumerated() {
            if index == 0 {
                formatted += "+7 "
            } else if index == 1 {
                formatted += "("
            } else if index == 4 {
                formatted += ") "
            } else if index == 7 {
                formatted += "-"
            } else if index == 9 {
                formatted += "-"
            }
            formatted.append(char)
        }
        
        formattedPhone = formatted
    }
    
    /// Request SMS code via API
    func requestSMS() {
        guard let phone = e164Phone else {
            errorMessage = "Введите номер в формате +7 (999) 123-45-67"
            return
        }
        
        isLoading = true
        errorMessage = nil
        
        Task {
            do {
                let response: SmsResponse = try await APIClient.shared.request(
                    "/api/v1/auth/sms/request",
                    method: "POST",
                    body: SmsRequest(phone: phone)
                )
                
                // Show rate-limit countdown if applicable
                if response.rateLimited {
                    countdownSeconds = response.retryAfter
                    startCountdown()
                } else {
                    // Success: navigate to SMS code screen
                    showSuccess = true
                }
                
                isLoading = false
            } catch {
                isLoading = false
                errorMessage = parseErrorMessage(error)
            }
        }
    }
    
    /// Start a countdown timer for rate limiting
    private func startCountdown() {
        Timer.scheduledTimer(withTimeInterval: 1, repeats: true) { [weak self] timer in
            guard let self = self, let seconds = self.countdownSeconds, seconds > 0 else {
                if let self = self { self.countdownSeconds = nil }
                return
            }
            self.countdownSeconds = seconds - 1
        }
    }
    
    /// Parse API/network errors into user-friendly messages
    private func parseErrorMessage(_ error: Error) -> String {
        if let apiError = error as? APIError {
            switch apiError {
            case .rateLimited:
                return "Отправить повторно через 2:30"
            case .smsFailed:
                return "Не удалось отправить SMS. Попробуйте позже"
            case .serverError:
                return "Сервер недоступен. Проверьте соединение"
            default:
                return apiError.userMessage
            }
        }
        return "Не удалось отправить SMS. Попробуйте позже"
    }
}

// MARK: - API Models

/// Request body for SMS code request
struct SmsRequest: Encodable {
    let phone: String
}

/// Response from SMS code request endpoint
struct SmsResponse: Decodable {
    let message: String
    let codeExpiresInSeconds: Int?
    let rateLimited: Bool
    let retryAfter: Int
}
