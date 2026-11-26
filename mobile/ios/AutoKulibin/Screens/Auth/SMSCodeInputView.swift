//
//  SMSCodeInputView.swift
//  AutoKulibin
//
//  MS-02: SMS Code Input screen.
//  Features: 6-digit input boxes, auto-advance, AutoFill detection,
//  resend countdown, max 5 attempts → 15min block.
//  API: POST /auth/sms/verify
//

import SwiftUI

// MARK: - SMSCodeInputView

struct SMSCodeInputView: View {
    @StateObject private var viewModel: SMSCodeInputViewModel
    
    /// Phone number that was used to request the SMS
    let phone: String
    /// Navigation callback: called when verification succeeds
    var onVerifySuccess: (() -> Void)?
    
    init(phone: String, onVerifySuccess: (() -> Void)? = nil) {
        self.phone = phone
        self.onVerifySuccess = onVerifySuccess
        _viewModel = StateObject(wrappedValue: SMSCodeInputViewModel(phone: phone))
    }
    
    var body: some View {
        VStack(spacing: AKSpacing.lg) {
            // ── Title ──
            VStack(spacing: AKSpacing.sm) {
                Text("Введите код из SMS")
                    .font(.akHeadingMedium)
                    .foregroundColor(.akTextPrimary)
                
                Text(formatPhoneMask(phone))
                    .font(.akBodyMedium)
                    .foregroundColor(.akTextSecondary)
            }
            .padding(.top, AKSpacing.twoXl)
            
            // ── 6-digit input boxes ──
            HStack(spacing: AKSpacing.sm) {
                ForEach(0..<6, id: \.self) { index in
                    CodeDigitBox(
                        text: viewModel.digits[index],
                        isActive: index == viewModel.focusedDigit,
                        isComplete: !viewModel.digits[index].isEmpty,
                        isError: viewModel.hasError && index == viewModel.focusedDigit
                    )
                    .onTapGesture {
                        viewModel.focusedDigit = index
                    }
                }
            }
            
            // ── Error message ──
            if let errorMessage = viewModel.errorMessage {
                Text(errorMessage)
                    .font(.akBodySmall)
                    .foregroundColor(.akDanger)
                    .multilineTextAlignment(.center)
            }
            
            // ── Attempt counter / countdown ──
            VStack(spacing: AKSpacing.xs) {
                if let countdown = viewModel.countdownSeconds, countdown > 0 {
                    Text("Отправить повторно через \(formatCountdown(countdown))")
                        .font(.akBodySmall)
                        .foregroundColor(.akTextSecondary)
                }
                
                if viewModel.attemptsUsed > 0 {
                    Text("Осталось попыток: \(5 - viewModel.attemptsUsed)")
                        .font(.akBodySmall)
                        .foregroundColor(.akTextSecondary)
                }
                
                // Blocked state
                if viewModel.isBlocked {
                    Text("Аккаунт заблокирован на 15 минут")
                        .font(.akBodySmall)
                        .foregroundColor(.akDanger)
                }
            }
            
            Divider()
            
            // ── Manual input toggle (for accessibility) ──
            Button(action: {}) {
                Text("Ввод кода вручную")
                    .font(.akBodyMedium)
                    .foregroundColor(.akPrimary)
            }
            .padding(.bottom, AKSpacing.lg)
            
            Spacer()
            
            // ── Verify Button ──
            VStack {
                Button(action: viewModel.verify) {
                    HStack {
                        if viewModel.isLoading {
                            ProgressView()
                                .progressViewStyle(.circular)
                                .tint(.white)
                        }
                        Text("Войти")
                            .font(.akButtonText)
                    }
                    .foregroundColor(.white)
                    .frame(maxWidth: .infinity)
                    .padding(.vertical, AKSpacing.md)
                    .background(viewModel.canVerify ? Color.akPrimary : Color.akPrimary.opacity(0.4))
                    .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
                }
                .disabled(!viewModel.canVerify || viewModel.isLoading)
                .padding(.bottom, AKSpacing.lg)
            }
        }
        .padding(.horizontal, AKSpacing.lg)
        // Listen for SMS AutoFill
        .onReceive(viewModel.$autoFillCode) { code in
            if let code = code, code.count >= 6 {
                viewModel.setDigits(String(code.prefix(6)))
            }
        }
    }
    
    // MARK: - Helpers
    
    private func formatPhoneMask(_ phone: String) -> String {
        let digits = phone.filter { $0.isNumber }
        guard digits.count >= 11 else { return phone }
        let masked = String(digits.prefix(3)) + "****" + String(digits.suffix(4))
        return "+\(masked)"
    }
    
    private func formatCountdown(_ seconds: Int) -> String {
        let minutes = seconds / 60
        let secs = seconds % 60
        return "\(minutes):\(String(format: "%02d", secs))"
    }
}

// MARK: - CodeDigitBox

/// A single digit input box with active/complete/error states
struct CodeDigitBox: View {
    let text: String
    let isActive: Bool
    let isComplete: Bool
    let isError: Bool
    
    var body: some View {
        Text(text)
            .font(.system(size: 28, weight: .medium, design: .monospaced))
            .frame(width: 44, height: 56)
            .background(digitBackgroundColor)
            .foregroundColor(digitTextColor)
            .overlay(
                RoundedRectangle(cornerRadius: AKRadius.sm)
                    .stroke(digitBorderColor, lineWidth: 2)
            )
    }
    
    private var digitBackgroundColor: Color {
        isError ? Color.akDanger.opacity(0.1) : isActive ? Color.akPrimaryLight : Color.akBackgroundPrimary
    }
    
    private var digitTextColor: Color {
        isError ? .akDanger : isActive ? .akPrimary : .akTextPrimary
    }
    
    private var digitBorderColor: Color {
        isError ? .akDanger : isActive ? .akPrimary : Color.akBackgroundSecondary
    }
}

// MARK: - SMSCodeInputViewModel

@MainActor
class SMSCodeInputViewModel: ObservableObject {
    // ── State ──
    @Published var digits: [String] = ["", "", "", "", "", ""]
    @Published var isLoading: Bool = false
    @Published var errorMessage: String? = nil
    @Published var countdownSeconds: Int? = nil
    @Published var attemptsUsed: Int = 0
    @Published var focusedDigit: Int = 0
    @Published var autoFillCode: String? = nil
    @Published var isBlocked: Bool = false
    
    let phone: String
    
    init(phone: String) {
        self.phone = phone
    }
    
    // MARK: - Computed
    
    /// All 6 digits concatenated
    var code: String {
        return digits.joined()
    }
    
    /// Can the verify button be pressed?
    var canVerify: Bool {
        return code.count == 6 && !isLoading && !isBlocked && (countdownSeconds == nil || countdownSeconds! <= 0)
    }
    
    /// Is there any validation error?
    var hasError: Bool {
        return errorMessage != nil
    }
    
    // MARK: - Actions
    
    /// Set all 6 digits at once (for AutoFill / paste)
    func setDigits(_ code: String) {
        let chars = Array(code.prefix(6))
        for i in 0..<6 {
            digits[i] = i < chars.count ? String(chars[i]) : ""
        }
    }
    
    /// Handle text input in the focused digit box
    func handleDigitInput(_ text: String, at index: Int) {
        let lastChar = text.last?.description ?? ""
        if lastChar.count == 1 && lastChar.first?.isNumber == true {
            digits[index] = lastChar
            if index < 5 {
                focusedDigit = index + 1
            }
            // Auto-submit when all 6 digits filled
            if index == 5 && code.count == 6 {
                Task { await verify() }
            }
        } else if text.isEmpty {
            digits[index] = ""
        }
    }
    
    /// Handle backspace: move to previous digit
    func handleBackspace(at index: Int) {
        if digits[index].isEmpty && index > 0 {
            focusedDigit = index - 1
        }
    }
    
    /// Verify SMS code via API
    func verify() {
        guard code.count == 6 && code.allSatisfy({ $0.isNumber }) else {
            errorMessage = "Введите 6-значный код"
            return
        }
        
        if attemptsUsed >= 5 {
            isBlocked = true
            startBlockedCountdown()
            return
        }
        
        isLoading = true
        errorMessage = nil
        
        Task {
            do {
                _ = try await APIClient.shared.request(
                    "/api/v1/auth/sms/verify",
                    method: "POST",
                    body: SmsVerifyRequest(phone: phone, code: code)
                )
                
                // Success
                isLoading = false
                viewModel?.showSuccess = true
                // Navigate via callback
            } catch {
                isLoading = false
                attemptsUsed += 1
                
                if attemptsUsed >= 5 {
                    isBlocked = true
                    startBlockedCountdown()
                    errorMessage = "Слишком много попыток. Блокировка на 15 минут"
                } else {
                    errorMessage = "Неверный код. Осталось попыток: \(5 - attemptsUsed)"
                    // Shake animation on digits
                    startShake()
                }
            }
        }
    }
    
    /// Start countdown for blocked state (15 minutes)
    private func startBlockedCountdown() {
        countdownSeconds = 900 // 15 minutes
        startCountdown()
    }
    
    /// Start resend countdown (default 5 minutes)
    private func startCountdown() {
        Timer.scheduledTimer(withTimeInterval: 1, repeats: true) { [weak self] timer in
            guard let self = self, let seconds = self.countdownSeconds, seconds > 0 else {
                if let self = self { self.countdownSeconds = nil }
                return
            }
            self.countdownSeconds = seconds - 1
        }
    }
    
    /// Trigger shake animation on error
    private func startShake() {
        // In production, use withAnimation(.spring(response: 0.3))
        // to animate a .rotationEffect modifier on the digit boxes
    }
}
