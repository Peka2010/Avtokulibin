//
//  DiagnosisStartView.swift
//  AutoKulibin
//
//  MS-05: Diagnosis Start — car selection screen.
//  Shows list of user's cars with a "Диагностика" button on each card.
//  Tapped car becomes selected, user navigates to DiagnosisInputView.
//

import SwiftUI

// MARK: - DiagnosisStartView

struct DiagnosisStartView: View {
    @StateObject private var viewModel = DiagnosisViewModel(
        apiClient: APIClient.shared,
        sseClient: SSEClient.shared
    )
    @Environment(\.dismiss) private var dismiss
    @Environment(\.presentationMode) private var presentationMode

    var body: some View {
        NavigationStack {
            Group {
                if viewModel.isLoadingCars {
                    carListView
                } else if viewModel.carError != nil {
                    errorView
                } else if viewModel.cars.isEmpty {
                    emptyView
                } else {
                    carListView
                }
            }
            .navigationTitle("Выберите автомобиль")
            .navigationBarTitleDisplayMode(.large)
            .navigationDestination(item: $viewModel.selectedCar) { car in
                // Navigate to diagnosis input with the selected car
                DiagnosisInputViewWithCar(car: car, useStreaming: true)
            }
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Отмена") { presentationMode.wrappedValue.dismiss() }
                }
            }
            .task { viewModel.loadCars() }
        }
    }

    // MARK: - Car List

    @ViewBuilder
    private var carListView: some View {
        List(viewModel.cars) { car in
            CarSelectionCard(
                car: car,
                isSelected: viewModel.selectedCarId == car.id,
                onSelect: {
                    viewModel.selectCar(car)
                    onCarSelected?()
                }
            )
        }
        .listStyle(.plain)
    }

    // MARK: - Empty State

    @ViewBuilder
    private var emptyView: some View {
        VStack(spacing: AKSpacing.lg) {
            Image(systemName: "car.fill")
                .font(.system(size: 56))
                .foregroundColor(.akTextSecondary)
            Text("У вас пока нет автомобилей")
                .font(.akHeadingSmall)
                .foregroundColor(.akTextPrimary)
            Text("Добавьте автомобиль из раздела «Мои авто»")
                .font(.akBodyMedium)
                .foregroundColor(.akTextSecondary)
                .multilineTextAlignment(.center)
        }
        .frame(maxWidth: .infinity)
        .padding(.top, AKSpacing.twoXl)
    }

    // MARK: - Error State

    @ViewBuilder
    private var errorView: some View {
        VStack(spacing: AKSpacing.md) {
            Image(systemName: "exclamationmark.triangle")
                .font(.system(size: 40))
                .foregroundColor(.akDanger)
            Text("Не удалось загрузить автомобили")
                .font(.akHeadingSmall)
                .foregroundColor(.akTextPrimary)
            if let error = viewModel.carError {
                Text(error)
                    .font(.akBodySmall)
                    .foregroundColor(.akTextSecondary)
                    .multilineTextAlignment(.center)
            }
            Button("Повторить") { viewModel.loadCars() }
                .buttonStyle(.akPrimary)
        }
    }
}

// MARK: - CarSelectionCard

struct CarSelectionCard: View {
    let car: CarItem
    let isSelected: Bool
    let onSelect: () -> Void

    var body: some View {
        Button(action: onSelect) {
            HStack(spacing: AKSpacing.md) {
                // Car icon
                ZStack {
                    Circle()
                        .fill(isSelected ? Color.akPrimary.opacity(0.15) : Color.akBackgroundSecondary)
                        .frame(width: 56, height: 56)
                    Image(systemName: "car.fill")
                        .font(.title2)
                        .foregroundColor(isSelected ? .akPrimary : .akTextSecondary)
                }

                // Car info
                VStack(alignment: .leading, spacing: AKSpacing.xs) {
                    Text(carDisplayName())
                        .font(.akBodyLarge)
                        .foregroundColor(.akTextPrimary)
                        .lineLimit(1)
                    if let vin = car.vin {
                        Text("VIN: \(vin.prefix(8))***")
                            .font(.akBodySmall)
                            .foregroundColor(.akTextSecondary)
                    }
                }

                Spacer()

                // Selection indicator
                if isSelected {
                    Image(systemName: "checkmark.circle.fill")
                        .foregroundColor(.akPrimary)
                } else {
                    Image(systemName: "chevron.right")
                        .foregroundColor(.akTextSecondary)
                }
            }
            .padding(.horizontal, AKSpacing.md)
            .padding(.vertical, AKSpacing.sm)
        }
        .buttonStyle(.plain)
    }

    private func carDisplayName() -> String {
        var name = car.make
        if !car.model.isEmpty { name += " \(car.model)" }
        if !car.year.isEmpty { name += " \(car.year)" }
        return name
    }
}

// MARK: - Preview

struct DiagnosisStartView_Previews: PreviewProvider {
    static var previews: some View {
        DiagnosisStartView()
    }
}
