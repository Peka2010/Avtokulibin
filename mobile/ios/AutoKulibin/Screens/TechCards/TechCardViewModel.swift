//
//  TechCardViewModel.swift
//  AutoKulibin
//
//  ViewModel for the TechCards flow screens.
//  Handles API calls for history, detail, download, regenerate.
//

import Foundation
import SwiftUI

// MARK: - TechCardListViewModel

@MainActor
final class TechCardListViewModel: ObservableObject {

    @Published var techcards: [TechCardResponse] = []
    @Published var isLoading: Bool = false
    @Published var errorMessage: String? = nil
    @Published var selectedCarId: String? = nil

    private let apiClient: APIClient

    init(apiClient: APIClient) {
        self.apiClient = apiClient
    }

    func loadHistory(carId: String? = nil) async {
        isLoading = true
        errorMessage = nil
        selectedCarId = carId

        var endpoint = "/api/v1/techcards/history?limit=20"
        if let carId = carId {
            endpoint += "&car_id=\(carId)"
        }

        do {
            let response: TechCardHistoryResponse = try await apiClient.request(
                endpoint, method: "GET"
            )
            techcards = response.techcards
        } catch {
            errorMessage = "Не удалось загрузить список техкарт"
        }

        isLoading = false
    }
}

// MARK: - TechCardDetailViewModel

@MainActor
final class TechCardDetailViewModel: ObservableObject {

    @Published var techcard: TechCardResponse? = nil
    @Published var isLoading: Bool = false
    @Published var errorMessage: String? = nil
    @Published var isDownloading: Bool = false
    @Published var isRegenerating: Bool = false

    private let apiClient: APIClient

    init(apiClient: APIClient) {
        self.apiClient = apiClient
    }

    func loadDetail(techcardId: String) async {
        isLoading = true
        errorMessage = nil

        do {
            let detail: TechCardResponse = try await apiClient.request(
                "/api/v1/techcards/\(techcardId)", method: "GET"
            )
            techcard = detail
        } catch {
            errorMessage = "Не удалось загрузить техкарту"
        }

        isLoading = false
    }

    func regenerate(techcardId: String) async {
        isRegenerating = true
        errorMessage = nil

        guard let tc = techcard else { return }

        do {
            let request = TechCardRegenerateRequest(diagnosisId: tc.diagnosisId)
            _ = try await apiClient.request(
                "/api/v1/techcards/\(techcardId)/regenerate", method: "POST", body: request
            )
            await loadDetail(techcardId: techcardId)
        } catch {
            errorMessage = "Не удалось перевыпустить техкарту"
        }

        isRegenerating = false
    }
}
