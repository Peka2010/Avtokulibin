//
//  PartsViewModel.swift
//  AutoKulibin
//
//  ViewModel for the Parts flow screens.
//  Handles API calls for search, catalog, detail, and analogs.
//

import Foundation
import SwiftUI

// MARK: - PartsSearchState

enum PartsSearchState {
    case idle
    case loading
    case loaded
    case error(String)
}

// MARK: - PartsViewModel

@MainActor
final class PartsViewModel: ObservableObject {

    // MARK: - Search / Catalog (MS-09)

    @Published var searchState: PartsSearchState = .idle
    @Published var parts: [PartItem] = []
    @Published var currentPage: Int = 1
    @Published var hasMore: Bool = false
    @Published var searchQuery: String = ""
    @Published var selectedCarId: String? = nil
    @Published var totalResults: Int = 0
    @Published var searchError: String? = nil

    // Filters
    @Published var selectedBrand: String? = nil
    @Published var budgetMin: Double? = nil
    @Published var budgetMax: Double? = nil

    // MARK: - Detail (MS-10)

    @Published var selectedPart: PartDetail? = nil
    @Published var selectedPartId: String? = nil
    @Published var isLoadingDetail: Bool = false
    @Published var detailError: String? = nil

    // MARK: - Analogs (MS-10)

    @Published var analogs: [PartItem] = []
    @Published var isLoadingAnalogs: Bool = false
    @Published var analogsError: String? = nil

    // MARK: - Collections (MS-11)

    @Published var isCreatingCollection: Bool = false
    @Published var collectionCreateError: String? = nil

    private let apiClient: APIClient

    init(apiClient: APIClient) {
        self.apiClient = apiClient
    }

    // MARK: - Catalog

    func loadCatalog(brand: String? = nil, cursor: String? = nil) async {
        searchState = .loading
        searchError = nil

        var endpoint = "/api/v1/parts/catalog?limit=20"
        if let brand = brand {
            endpoint += "&brand=\(brand.addingPercentEncoding(withAllowedCharacters: .alphanumerics) ?? "")"
        }
        if let cursor = cursor {
            endpoint += "&cursor=\(cursor.addingPercentEncoding(withAllowedCharacters: .alphanumerics) ?? "")"
        }

        do {
            let response: PartCatalogResponse = try await apiClient.request(
                endpoint, method: "GET"
            )
            parts = response.items
            hasMore = response.page < response.total || response.items.count == response.pageSize
            searchState = parts.isEmpty ? .idle : .loaded
        } catch {
            searchError = "Не удалось загрузить каталог"
            searchState = .error(searchError ?? "")
        }
    }

    // MARK: - Search

    func searchParts(carId: String, query: String) async {
        selectedCarId = carId
        searchQuery = query
        currentPage = 1
        searchState = .loading
        searchError = nil

        guard query.trimmingCharacters(in: .whitespaces).count >= 2 else {
            searchError = "Поисковый запрос слишком короткий"
            searchState = .error(searchError ?? "")
            return
        }

        let trimmedQuery = query.trimmingCharacters(in: .whitespaces)

        var endpoint = "/api/v1/parts/search?car_id=\(carId)&query=\(trimmedQuery.addingPercentEncoding(withAllowedCharacters: .alphanumerics) ?? "")&page=1&page_size=20"

        if let brand = selectedBrand {
            endpoint += "&brand=\(brand)"
        }
        if let min = budgetMin {
            endpoint += "&budget_min=\(min)"
        }
        if let max = budgetMax {
            endpoint += "&budget_max=\(max)"
        }

        do {
            let response: PartSearchResponse = try await apiClient.request(
                endpoint, method: "GET"
            )
            parts = response.items
            totalResults = response.total
            hasMore = response.page < response.total
            searchState = parts.isEmpty ? .idle : .loaded
        } catch {
            searchError = "Не удалось найти запчасти"
            searchState = .error(searchError ?? "")
        }
    }

    func loadMoreCatalog() async {
        guard hasMore, searchState != .loading else { return }
        let nextPage = currentPage + 1
        let lastPart = parts.last
        await loadCatalog(brand: selectedBrand, cursor: lastPart?.id)
        currentPage = nextPage
    }

    // MARK: - Part Detail

    func loadPartDetail(partId: String) async {
        selectedPartId = partId
        isLoadingDetail = true
        detailError = nil

        do {
            let detail: PartDetail = try await apiClient.request(
                "/api/v1/parts/\(partId)", method: "GET"
            )
            selectedPart = detail
            await loadAnalogs(for: partId)
        } catch {
            detailError = "Не удалось загрузить деталь"
        }

        isLoadingDetail = false
    }

    // MARK: - Analogs

    func loadAnalogs(for partId: String) async {
        isLoadingAnalogs = true
        analogsError = nil

        do {
            let response: PartAnalogResponse = try await apiClient.request(
                "/api/v1/parts/\(partId)/analogs?limit=10", method: "GET"
            )
            analogs = response.analogs
        } catch {
            analogsError = "Не удалось загрузить аналоги"
        }

        isLoadingAnalogs = false
    }

    // MARK: - Collections (Stub)

    func createCollection(name: String) async {
        isCreatingCollection = true
        collectionCreateError = nil
        // Stub — collections not yet implemented on backend
        await mainActor {
            self.isCreatingCollection = false
            self.collectionCreateError = "Коллекции будут доступны в следующей версии"
        }
    }

    // MARK: - Helpers

    func availabilityColor(_ availability: Availability) -> Color {
        switch availability {
        case .inStock: return .green
        case .low: return .orange
        case .outOfStock: return .red
        }
    }
}
