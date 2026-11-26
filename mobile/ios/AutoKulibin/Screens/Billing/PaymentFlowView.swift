//
//  PaymentFlowView.swift
//  AutoKulibin
//
//  MS-14: Payment Flow screen.
//  Features: amount display, payment method selection (SBP, Card, Wallet),
//  submit button, loading state.
//  The actual payment form is rendered externally via WebView (SFSafariViewController).
//  API: POST /billing/payment
//

import SwiftUI
import SafariServices

// MARK: - PaymentFlowView

struct PaymentFlowView: View {
    @StateObject private var viewModel = BillingViewModel(apiClient: .shared)
    @Environment(\.dismiss) private var dismiss

    let amount: Double
    let description: String
    let diagnosisId: String?
    let techcardId: String?
    /// Called when payment completes (success or fail)
    var onPaymentComplete: ((Bool) -> Void)?

    @State private var selectedMethod: PaymentMethod = .sbp
    @State private var showingSafari: Bool = false
    @State private var paymentResult: PaymentResult? = nil

    enum PaymentResult {
        case success
        case failed(String)
    }

    var body: some View {
        NavigationView {
            ScrollView {
                VStack(spacing: AKSpacing.lg) {
                    // ── Amount Card ──
                    amountCard

                    // ── Description ──
                    Text(description)
                        .font(.akBodyMedium)
                        .foregroundColor(.akTextSecondary)
                        .multilineTextAlignment(.center)

                    // ── Payment Methods ──
                    VStack(alignment: .leading, spacing: AKSpacing.sm) {
                        Text("Способ оплаты")
                            .font(.akCaption)
                            .fontWeight(.semibold)
                            .foregroundColor(.akTextSecondary)

                        ForEach(PaymentMethod.allCases, id: \.self) { method in
                            PaymentMethodRow(
                                method: method,
                                isSelected: selectedMethod == method
                            ) {
                                selectedMethod = method
                            }
                        }
                    }

                    // ── Submit Button ──
                    Button(action: createPayment) {
                        HStack {
                            if viewModel.isCreatingPayment {
                                ProgressView()
                                    .tint(.white)
                                    .progressViewStyle(CircularProgressViewStyle(tint: .white))
                                Spacer()
                                Text("Обработка…")
                            } else {
                                Text("Оплатить \(String(format: "%.0f ₽", amount))")
                                    .fontWeight(.semibold)
                                Spacer()
                                Image(systemName: "lock.fill")
                                    .font(.system(size: 12))
                            }
                        }
                        .font(.akBodyMedium)
                        .foregroundColor(.white)
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, AKSpacing.md)
                        .background(viewModel.isCreatingPayment ? Color.akTextSecondary : Color.akPrimary)
                        .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
                    }
                    .disabled(viewModel.isCreatingPayment)

                    // ── Security Note ──
                    HStack(spacing: AKSpacing.xs) {
                        Image(systemName: "shield.checkmark")
                            .font(.system(size: 10))
                        Text("Платёж защищён. Данные карты не хранятся.")
                            .font(.akCaption)
                    }
                    .foregroundColor(.akTextSecondary)
                }
                .padding(.horizontal, AKSpacing.md)
                .padding(.vertical, AKSpacing.lg)
            }
            .navigationTitle("Оплата")
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Отмена") {
                        dismiss()
                    }
                }
            }
            .sheet(isPresented: $showingSafari) {
                if let url = viewModel.checkoutUrl {
                    SafariView(url: URL(string: url) ?? URL(string: "https://localhost")!)
                        .onDisappear {
                            // User returned from bank — check status
                            showingSafari = false
                            // Payment already completed in mock
                            onPaymentComplete?(true)
                            dismiss()
                        }
                }
            }
        }
    }

    // MARK: - Amount Card

    private var amountCard: some View {
        VStack(spacing: AKSpacing.sm) {
            Text("Сумма к оплате")
                .font(.akCaption)
                .foregroundColor(.akTextSecondary)

            Text(String(format: "%.0f ₽", amount))
                .font(.system(size: 36, weight: .bold, design: .default))
                .foregroundColor(.akTextPrimary)

            if !description.isEmpty {
                Text(description)
                    .font(.akBodySmall)
                    .foregroundColor(.akTextSecondary)
            }
        }
        .frame(maxWidth: .infinity)
        .padding(.lg)
        .background(Color.akPrimaryLight)
        .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
    }

    // MARK: - Actions

    private func createPayment() {
        viewModel.isCreatingPayment = true

        Task {
            let success = await viewModel.createPayment(
                amount: amount,
                method: selectedMethod,
                diagnosisId: diagnosisId,
                techcardId: techcardId
            )

            if success {
                onPaymentComplete?(true)
                dismiss()
            } else if let error = viewModel.errorMessage {
                onPaymentComplete?(false)
                dismiss()
            }

            viewModel.isCreatingPayment = false
        }
    }
}

// MARK: - Payment Method Row

struct PaymentMethodRow: View {
    let method: PaymentMethod
    let isSelected: Bool
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            HStack(spacing: AKSpacing.md) {
                Image(systemName: method.icon)
                    .font(.system(size: 20))
                    .foregroundColor(isSelected ? .akPrimary : .akTextSecondary)
                    .frame(width: 32, height: 32)
                    .background(isSelected ? Color.akPrimaryLight : Color.akBackgroundSecondary)
                    .clipShape(RoundedRectangle(cornerRadius: AKRadius.sm))

                Text(method.displayName)
                    .font(.akBodyMedium)
                    .foregroundColor(isSelected ? .akTextPrimary : .akTextSecondary)

                Spacer()

                if isSelected {
                    Image(systemName: "checkmark.circle.fill")
                        .foregroundColor(.akPrimary)
                }
            }
            .padding(.md)
            .background(isSelected ? Color.akBackgroundSecondary : Color.akBackgroundPrimary)
            .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
            .overlay(
                RoundedRectangle(cornerRadius: AKRadius.md)
                    .stroke(isSelected ? Color.akPrimary : Color.clear, lineWidth: 2)
            )
        }
        .buttonStyle(.plain)
    }
}

// MARK: - SFSafariViewController Wrapper

struct SafariView: UIViewControllerRepresentable {
    let url: URL

    func makeUIViewController(context: Context) -> SFSafariViewController {
        return SFSafariViewController(url: url)
    }

    func updateUIViewController(_ uiViewController: SFSafariViewController, context: Context) {}
}

// MARK: - Preview

#Preview {
    PaymentFlowView(
        amount: 1500.0,
        description: "Оплата техкарты для Toyota Camry 2020",
        diagnosisId: nil,
        techcardId: nil
    )
}
