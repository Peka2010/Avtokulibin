//
//  PaymentResultView.swift
//  AutoKulibin
//
//  MS-15: Payment Success/Fail result screen.
//  Features: shows payment status, amount, payment method,
//  details list.
//  API: GET /billing/payments/{id}
//

import SwiftUI

// MARK: - PaymentResultView

struct PaymentResultView: View {
    @StateObject private var viewModel = BillingViewModel(apiClient: .shared)
    @Environment(\.dismiss) private var dismiss

    let paymentId: String
    let wasSuccessful: Bool

    var body: some View {
        NavigationView {
            ScrollView {
                VStack(spacing: AKSpacing.lg) {
                    // ── Status Icon + Title ──
                    statusIconSection

                    // ── Amount ──
                    if let detail = viewModel.paymentDetail {
                        Text(String(format: "%.0f ₽", detail.amountSnapshot))
                            .font(.system(size: 36, weight: .bold, design: .default))
                            .foregroundColor(.akTextPrimary)
                    } else if wasSuccessful {
                        Text("Оплачено")
                            .font(.system(size: 28, weight: .semibold))
                            .foregroundColor(.akTextPrimary)
                    }

                    // ── Details ──
                    if let detail = viewModel.paymentDetail {
                        paymentDetailsView(detail)
                    }

                    // ── Action Button ──
                    Button(action: { dismiss() }) {
                        Text("Готово")
                            .font(.akBodyMedium)
                            .fontWeight(.semibold)
                            .foregroundColor(.white)
                            .frame(maxWidth: .infinity)
                            .padding(.vertical, AKSpacing.md)
                            .background(Color.akPrimary)
                            .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
                    }
                }
                .padding(.horizontal, AKSpacing.md)
                .padding(.vertical, AKSpacing.lg)
            }
            .navigationTitle("Результат оплаты")
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Закрыть") { dismiss() }
                }
            }
            .task {
                await viewModel.loadPaymentDetail(paymentId: paymentId)
            }
        }
    }

    // MARK: - Status Icon Section

    private var statusIconSection: some View {
        VStack(spacing: AKSpacing.md) {
            Image(systemName: wasSuccessful ? "checkmark.circle.fill" : "xmark.circle.fill")
                .font(.system(size: 48))
                .foregroundColor(wasSuccessful ? .akSuccess : .akDanger)

            Text(wasSuccessful ? "Оплата прошла успешно" : "Оплата не выполнена")
                .font(.akHeadingSmall)
                .fontWeight(.semibold)
                .foregroundColor(.akTextPrimary)

            if !wasSuccessful, let error = viewModel.errorMessage {
                Text(error)
                    .font(.akBodySmall)
                    .foregroundColor(.akTextSecondary)
                    .multilineTextAlignment(.center)
            }
        }
    }

    // MARK: - Payment Details View

    @ViewBuilder
    private func paymentDetailsView(_ detail: PaymentDetail) -> some View {
        VStack(alignment: .leading, spacing: AKSpacing.md) {
            DetailRow(label: "ID платежа", value: detail.paymentId.prefix(12))
            DetailRow(label: "Способ оплаты", value: paymentMethodLabel(detail.paymentMethod))
            DetailRow(label: "Статус", value: statusLabel(detail.status))
            DetailRow(label: "Дата", value: formattedDate(detail.createdAt))
        }
        .padding(.md)
        .background(Color.akBackgroundPrimary)
        .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
        .shadow(color: Color.black.opacity(0.05), radius: 4, x: 0, y: 2)
    }

    // MARK: - Helpers

    private func paymentMethodLabel(_ method: String) -> String {
        switch method {
        case "SBP": return "СБП"
        case "CARD": return "Банковская карта"
        case "WALLET": return "Электронный кошелёк"
        default: return method
        }
    }

    private func statusLabel(_ status: PaymentStatus) -> String {
        switch status {
        case .completed: return "Оплачено"
        case .pending: return "Ожидание"
        case .processing: return "Обработка"
        case .failed: return "Ошибка"
        case .refunded: return "Возврат"
        }
    }

    private func formattedDate(_ iso: String) -> String {
        let formatter = ISO8601DateFormatter()
        guard let date = formatter.date(from: iso) else { return "" }
        let df = DateFormatter()
        df.dateStyle = .medium
        df.timeStyle = .short
        return df.string(from: date)
    }
}

// MARK: - Detail Row

struct DetailRow: View {
    let label: String
    let value: String

    var body: some View {
        HStack {
            Text(label)
                .font(.akCaption)
                .foregroundColor(.akTextSecondary)
            Spacer()
            Text(value)
                .font(.akBodySmall)
                .fontWeight(.medium)
                .foregroundColor(.akTextPrimary)
        }
    }
}

// MARK: - Preview

#Preview {
    PaymentResultView(paymentId: "pay-001", wasSuccessful: true)
}
