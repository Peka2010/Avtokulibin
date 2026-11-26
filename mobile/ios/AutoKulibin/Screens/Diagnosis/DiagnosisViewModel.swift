//
//  DiagnosisViewModel.swift
//  AutoKulibin
//
//  Shared ViewModel for the diagnosis flow screens.
//  Handles API calls for diagnosis creation, history, and SSE streaming.

import Foundation
import SwiftUI

// MARK: - DiagnosisViewModel

@MainActor
final class DiagnosisViewModel: ObservableObject {

    // MARK: - Car Selection (MS-05)

    @Published var cars: [CarItem] = []
    @Published var selectedCarId: String? = nil
    @Published var selectedCarName: String = ""
    /// The car selected for diagnosis — used for navigation destination.
    @Published var selectedCar: CarItem? = nil
    @Published var isLoadingCars = false
    @Published var carError: String? = nil

    // MARK: - Symptom Input (MS-06)

    @Published var symptomQuery: String = ""
    @Published var commonSymptoms: [String] = [
        "Стук", "Свист", "Вибрация", "Перегрев",
        "Течь", "Троит двигатель", "Проблемы с тормозами",
        "Руль бьёт", "Проблемы с АКБ"
    ]
    @Published var symptomError: String? = nil

    // MARK: - Streaming (MS-07)

    @Published var streamChunks: [SSEChunk] = []
    @Published var streamProgress: Double = 0.0
    @Published var streamStage: String? = nil
    @Published var isStreaming = false
    @Published var streamError: String? = nil

    // MARK: - Result (MS-08)

    @Published var result: DiagnosisResult? = nil
    @Published var isConfirming = false
    @Published var confirmError: String? = nil

    // MARK: - History (MS-17)

    @Published var historyItems: [DiagnosisHistoryItem] = []
    @Published var historyPage = 1
    @Published var totalHistoryItems = 0
    @Published var isLoadingHistory = false
    @Published var historyCarFilter: String? = nil
    @Published var hasMoreHistory = false
    @Published var historyError: String? = nil

    private let apiClient: APIClient
    private let sseClient: SSEClient

    init(apiClient: APIClient, sseClient: SSEClient) {
        self.apiClient = apiClient
        self.sseClient = sseClient
    }

    // MARK: - Car Selection

    func loadCars() async {
        isLoadingCars = true
        carError = nil
        do {
            let response: CarListResponse = try await apiClient.request(
                "/api/v1/cars", method: "GET"
            )
            cars = response.items
        } catch {
            carError = errorMessage(from: error)
        }
        isLoadingCars = false
    }

    func selectCar(_ car: CarItem) {
        selectedCarId = car.id
        selectedCarName = carDisplayName(car)
        selectedCar = car  // Trigger navigation to diagnosis input
    }

    // MARK: - Symptom Input

    func hasValidQuery() -> Bool {
        symptomQuery.trimmingCharacters(in: .whitespaces).count >= 10
    }

    func symptomChips() -> [(text: String, isSelected: Bool)] {
        commonSymptoms.map { symptom in
            let searchText = symptom.lowercased()
            let queryLower = symptomQuery.lowercased()
            return (symptom, queryLower.contains(searchText))
        }
    }

    // MARK: - Diagnosis Creation (non-streaming)

    func createDiagnosis() async throws -> DiagnosisResult {
        guard let carId = selectedCarId else {
            throw DiagnosisError.noCarSelected
        }
        let trimmedQuery = symptomQuery.trimmingCharacters(in: .whitespaces)
        guard trimmedQuery.count >= 10 else {
            throw DiagnosisError.queryTooShort
        }

        let request = DiagnoseRequest(carId: carId, query: trimmedQuery)

        do {
            let result = try await apiClient.request(
                "/api/v1/diagnose", method: "POST", body: request
            )
            self.result = result
            return result
        } catch {
            throw DiagnosisError.apiFailed(errorMessage(from: error))
        }
    }

    // MARK: - SSE Streaming Diagnosis

    func startStreamingDiagnosis() async {
        guard let carId = selectedCarId else {
            streamError = "Выберите автомобиль"
            return
        }
        let trimmedQuery = symptomQuery.trimmingCharacters(in: .whitespaces)
        guard trimmedQuery.count >= 10 else {
            streamError = "Описание должно быть не менее 10 символов"
            return
        }

        isStreaming = true
        streamChunks.removeAll()
        streamProgress = 0.0
        streamError = nil
        result = nil

        let request = DiagnoseRequest(carId: carId, query: trimmedQuery)

        do {
            let chunks = try await sseClient.streamChunks(for: request)
            streamChunks = chunks

            if let lastChunk = chunks.last {
                streamProgress = lastChunk.progress ?? 1.0
                streamStage = lastChunk.stage
                result = lastChunk.diagnosis
            }
        } catch {
            streamError = errorMessage(from: error)
        }

        isStreaming = false
    }

    // MARK: - Confirm Diagnosis

    func confirmDiagnosis(diagnosisId: String) async {
        isConfirming = true
        confirmError = nil
        do {
            _ = try await apiClient.request(
                "/api/v1/diagnose/\(diagnosisId)/confirm", method: "POST"
            )
            await mainActor {
                self.result?.isConfirmed = true
                self.result?.status = .confirmed
            }
        } catch {
            confirmError = errorMessage(from: error)
        }
        isConfirming = false
    }

    // MARK: - Diagnosis History

    func loadHistory(carId: String? = nil, page: Int = 1) async {
        isLoadingHistory = true
        historyError = nil
        historyCarFilter = carId
        historyPage = page

        let pageSize = 20
        var endpoint = "/api/v1/diagnose/history?page=\(page)&page_size=\(pageSize)"
        if let carId = carId {
            endpoint += "&car_id=\(carId)"
        }

        do {
            let response: DiagnosisHistoryResponse = try await apiClient.request(
                endpoint, method: "GET"
            )
            if page == 1 {
                historyItems = response.items
            } else {
                historyItems.append(contentsOf: response.items)
            }
            totalHistoryItems = response.total
            hasMoreHistory = historyItems.count < response.total
        } catch {
            historyError = errorMessage(from: error)
        }
        isLoadingHistory = false
    }

    // MARK: - Helpers

    private func carDisplayName(_ car: CarItem) -> String {
        var name = car.make
        if !car.model.isEmpty { name += " \(car.model)" }
        if !car.year.isEmpty { name += " \(car.year)" }
        return name
    }

    private func errorMessage(from error: Error) -> String {
        if let httpError = error as? HTTPError {
            return "Ошибка \(httpError.statusCode}: \(httpError.message)"
        }
        return error.localizedDescription
    }
}

// MARK: - Supporting Types

struct CarItem: Identifiable, Codable, Sendable {
    let id: String
    let make: String
    let model: String
    let year: String
    let vin: String?
}

struct CarListResponse: Codable, Sendable {
    let items: [CarItem]
    let total: Int
    let page: Int
    let pageSize: Int
}

enum DiagnosisError: LocalizedError {
    case noCarSelected
    case queryTooShort
    case apiFailed(String)

    var errorDescription: String? {
        switch self {
        case .noCarSelected: return "Выберите автомобиль"
        case .queryTooShort: return "Описание должно быть не менее 10 символов"
        case let .apiFailed(msg): return msg
        }
    }
}
