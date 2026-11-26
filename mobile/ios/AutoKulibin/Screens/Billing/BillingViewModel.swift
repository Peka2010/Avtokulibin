//
//  BillingViewModel.swift
//  AutoKulibin
//
//  ViewModel for the Billing/Payment flow screens.
//  Handles API calls for payment creation, status polling.
//

import Foundation
import SwiftUI

// MARK: - BillingViewModel

@MainActor
final class BillingViewModel: ObservableObject {

    @Published var isLoading: Bool = false
    @Published var isCreatingPayment: Bool = false
    @Published var errorMessage: String? = nil
    @Published var paymentDetail: PaymentDetail? = nil
    @Published var checkoutUrl: String? = nil

    private let apiClient: APIClient

    init(apiClient: APIClient) {
        self.apiClient = apiClient
    }

    // MARK: - Create Payment

    func createPayment(amount: Double, method: PaymentMethod, diagnosisId: String? = nil, techcardId: String? = nil) async -> Bool {
        isCreatingPayment = true
        errorMessage = nil

        guard amount > 0 else {
            errorMessage = "Некорректная сумма"
            isCreatingPayment = false
            return false
        }

        // Generate idempotency key
        let idempotencyKey = UUID().uuidString

        let request = PaymentRequest(
            amountSnapshot: amount,
            paymentMethod: method.rawValue,
            diagnosisId: diagnosisId,
            techcardId: techcardId
        )

        do {
            // POST /billing/payment with idempotency key header
            let response: PaymentResponse = try await apiClient.request(
                "/api/v1/billing/payment",
                method: "POST",
                body: request,
                headers: ["X-Idempotency-Key": idempotencyKey]
            )

            // In production: checkout_url would be returned from backend
            // For now, status is immediately "completed" in mock
            // The app should show the result screen
            return response.status == .completed
        } catch {
            errorMessage = "Не удалось создать платёж"
            isCreatingPayment = false
            return false
        }
    }

    // MARK: - Get Payment Detail (for MS-15)

    func loadPaymentDetail(paymentId: String) async {
        isLoading = true
        errorMessage = nil

        do {
            let detail: PaymentDetail = try await apiClient.request(
                "/api/v1/billing/payments/\(paymentId)", method: "GET"
            )
            paymentDetail = detail
        } catch {
            errorMessage = "Не удалось загрузить данные платежа"
        }

        isLoading = false
    }

    // MARK: - Poll Payment Status

    func pollPaymentStatus(paymentId: String, completion: @escaping (PaymentDetail?) -> Void) {
        Task {
            for _ in 0..<10 {
                do {
                    let detail: PaymentDetail = try await apiClient.request(
                        "/api/v1/billing/payments/\(paymentId)", method: "GET"
                    )
                    completion(detail)
                    return
                } catch {
                    // Retry after delay
                    try? await Task.sleep(nanoseconds: 2_000_000_000) // 2 seconds
                }
            }
            completion(nil)
        }
    }
}
