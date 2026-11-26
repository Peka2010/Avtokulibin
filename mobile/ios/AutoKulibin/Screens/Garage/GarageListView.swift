//
//  GarageListView.swift
//  AutoKulibin
//
//  MS-03: My Cars List screen.
//  Features: car cards with photo/placeholder, pull-to-refresh,
//  swipe-to-delete, empty state, add FAB.
//  API: GET /cars (list), DELETE /cars/{id}
//

import SwiftUI

// MARK: - GarageListView

struct GarageListView: View {
    @StateObject private var viewModel = GarageListViewModel()
    /// Navigate to add car screen
    var onAddCar: (() -> Void)?
    /// Navigate to diagnosis for a selected car
    var onDiagnose: ((String) -> Void)?
    
    var body: some View {
        NavigationView {
            VStack {
                if viewModel.isLoading && viewModel.cars.isEmpty {
                    // ── Loading skeleton ──
                    VStack(spacing: AKSpacing.md) {
                        ForEach(0..<3, id: \.self) { _ in
                            SkeletonCard()
                        }
                    }
                } else if viewModel.cars.isEmpty {
                    // ── Empty state ──
                    EmptyStateView(
                        icon: "car.fill",
                        title: "Ваших авто пока нет",
                        subtitle: "Добавьте автомобиль,\nчтобы начать диагностику"
                    )
                } else {
                    // ── Car list ──
                    List {
                        ForEach(viewModel.cars) { car in
                            CarCardView(car: car) {
                                // Action: diagnose
                                onDiagnose?(car.id)
                            }
                            .onDelete(perform: { indexSet in
                                if let index = indexSet.first {
                                    viewModel.deleteCar(viewModel.cars[index])
                                }
                            })
                        }
                    }
                    .listStyle(.plain)
                }
            }
            .navigationTitle("Мои автомобили")
            .toolbar {
                // ── Add FAB as toolbar item ──
                ToolbarItem(placement: .primaryAction) {
                    Button(action: { onAddCar?() }) {
                        Image(systemName: "plus")
                            .font(.akButtonText)
                            .foregroundColor(.white)
                            .frame(width: 36, height: 36)
                            .background(Color.akPrimary)
                            .clipShape(Circle())
                    }
                }
            }
            .refreshable {
                await viewModel.loadCars()
            }
            .task {
                await viewModel.loadCars()
            }
        }
    }
}

// MARK: - CarCardView

struct CarCardView: View {
    let car: CarItem
    let onDiagnose: () -> Void
    
    var body: some View {
        VStack(spacing: AKSpacing.sm) {
            // Car info header
            HStack(alignment: .top) {
                // Car icon / placeholder
                Image(systemName: car.iconName)
                    .font(.system(size: 24))
                    .foregroundColor(.akPrimary)
                    .frame(width: 48, height: 48)
                    .background(Color.akPrimaryLight)
                    .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
                
                VStack(alignment: .leading, spacing: AKSpacing.xs) {
                    Text("\(car.make) \(car.model)")
                        .font(.akHeadingSmall)
                        .foregroundColor(.akTextPrimary)
                    
                    Text("\(car.year)")
                        .font(.akBodySmall)
                        .foregroundColor(.akTextSecondary)
                    
                    if let vin = car.vin, !vin.isEmpty {
                        Text(vin.prefix(5) + "..." + vin.suffix(4))
                            .font(.akBodySmall)
                            .foregroundColor(.akTextSecondary)
                    }
                }
                
                Spacer()
            }
            
            Divider()
            
            // Action buttons
            HStack(spacing: AKSpacing.sm) {
                Button(action: onDiagnose) {
                    Text("Диагностика")
                        .font(.akBodySmall)
                        .foregroundColor(.akPrimary)
                        .padding(.horizontal, AKSpacing.md)
                        .padding(.vertical, AKSpacing.xs)
                        .background(Color.akPrimaryLight)
                        .clipShape(RoundedRectangle(cornerRadius: AKRadius.sm))
                }
                
                Spacer()
            }
        }
        .padding(.md)
        .background(Color.akBackgroundPrimary)
        .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
        .shadow(color: Color.black.opacity(0.05), radius: 4, x: 0, y: 2)
    }
}

// MARK: - Skeleton Loading Card

struct SkeletonCard: View {
    var body: some View {
        VStack(spacing: AKSpacing.sm) {
            HStack {
                RoundedRectangle(cornerRadius: AKRadius.md)
                    .fill(Color.akBackgroundSecondary)
                    .frame(width: 48, height: 48)
                
                VStack(alignment: .leading, spacing: AKSpacing.xs) {
                    RoundedRectangle(cornerRadius: 4)
                        .fill(Color.akBackgroundSecondary)
                        .frame(width: 120, height: 20)
                    
                    RoundedRectangle(cornerRadius: 4)
                        .fill(Color.akBackgroundSecondary)
                        .frame(width: 60, height: 16)
                }
                
                Spacer()
            }
            
            Divider()
            
            RoundedRectangle(cornerRadius: AKRadius.sm)
                .fill(Color.akBackgroundSecondary)
                .frame(width: 100, height: 30)
        }
        .padding(.md)
        .background(Color.akBackgroundPrimary)
        .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
        .animation(.easeInOut, value: true)
    }
}

// MARK: - Empty State View

struct EmptyStateView: View {
    let icon: String
    let title: String
    let subtitle: String
    
    var body: some View {
        VStack(spacing: AKSpacing.md) {
            Image(systemName: icon)
                .font(.system(size: 48))
                .foregroundColor(.akTextSecondary.opacity(0.5))
            
            Text(title)
                .font(.akHeadingMedium)
                .foregroundColor(.akTextPrimary)
            
            Text(subtitle)
                .font(.akBodyMedium)
                .foregroundColor(.akTextSecondary)
                .multilineTextAlignment(.center)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
    }
}

// MARK: - GarageListViewModel

@MainActor
class GarageListViewModel: ObservableObject {
    @Published var cars: [CarItem] = []
    @Published var isLoading: Bool = false
    @Published var errorMessage: String? = nil
    
    /// Load cars from API
    func loadCars() async {
        isLoading = true
        do {
            let response: CarListResponse = try await APIClient.shared.request(
                "/api/v1/cars",
                method: "GET"
            )
            cars = response.items
        } catch {
            errorMessage = "Не удалось загрузить список авто"
        }
        isLoading = false
    }
    
    /// Delete a car via API
    func deleteCar(_ car: CarItem) {
        Task {
            do {
                try await APIClient.shared.request(
                    "/api/v1/cars/\(car.id)",
                    method: "DELETE"
                )
                cars.removeAll { $0.id == car.id }
            } catch {
                errorMessage = "Не удалось удалить автомобиль"
            }
        }
    }
}

// MARK: - Data Models

struct CarItem: Identifiable, Equatable {
    let id: String
    let make: String
    let model: String
    let year: Int
    let vin: String?
    let bodyType: String?
    let engine: String?
    let createdAt: String
    
    var iconName: String {
        switch bodyType?.lowercased() {
        case "suv", "crossover": return "square.on.square"
        case "sedan": return "car.fill"
        case "hatchback": return "car.fill"
        case "wagon": return "wagon.concept.fill"
        case "coupe": return "car.fill"
        default: return "car.fill"
        }
    }
    
    static func == (lhs: CarItem, rhs: CarItem) -> Bool {
        return lhs.id == rhs.id
    }
}

// MARK: - API Models

struct CarListResponse: Decodable {
    let items: [CarItem]
    let total: Int
    let page: Int
    let pageSize: Int
}
