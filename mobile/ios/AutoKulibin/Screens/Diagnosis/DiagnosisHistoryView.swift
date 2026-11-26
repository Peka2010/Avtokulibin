//
//  DiagnosisHistoryView.swift
//  AutoKulibin
//
//  MS-17: Diagnosis History — paginated list of past diagnoses
//  with optional car filter.
//

import SwiftUI

// MARK: - DiagnosisHistoryView

struct DiagnosisHistoryView: View {
    @StateObject private var viewModel = DiagnosisViewModel(
        apiClient: APIClient.shared,
        sseClient: SSEClient.shared
    )
    @Environment(\.dismiss) private var dismiss

    /// Optional pre-filter by car.
    let carFilter: CarItem?

    /// Callback when user selects a history item.
    var onSelect: ((DiagnosisHistoryItem) -> Void)?

    var body: some View {
        NavigationStack {
            Group {
                if viewModel.isLoadingHistory && viewModel.historyItems.isEmpty {
                    historyListView
                } else if viewModel.historyItems.isEmpty {
                    emptyHistoryView
                } else {
                    historyListView
                }
            }
            .navigationTitle("История диагностики")
            .navigationBarTitleDisplayMode(.large)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Закрыть") { dismiss() }
                }
            }
            .task {
                viewModel.loadHistory(carId: carFilter?.id)
            }
            .refreshable {
                viewModel.loadHistory(carId: carFilter?.id, page: 1)
            }
        }
    }

    // MARK: - History List

    @ViewBuilder
    private var historyListView: some View {
        List {
            // Car filter banner
            if let car = carFilter {
                filterBanner(car: car)
            }

            ForEach(viewModel.historyItems) { item in
                historyCard(item)
                    .onTapGesture {
                        onSelect?(item)
                    }
            }

            // Load more indicator
            if viewModel.isLoadingHistory {
                loadMoreIndicator
            }

            if !viewModel.hasMoreHistory && !viewModel.historyItems.isEmpty {
                noMoreItems
            }
        }
        .listStyle(.plain)
        .onScrollViewGeometryChanges { changes in
            // Infinite scroll: load more when near bottom
            let offsetY = changes.bounds[.safeAreaLeading]?.origin.y ?? 0
            let contentHeight = changes.size.height
            if offsetY > contentHeight * 0.7 && viewModel.hasMoreHistory && !viewModel.isLoadingHistory {
                viewModel.loadHistory(carId: viewModel.historyCarFilter, page: viewModel.historyPage + 1)
            }
        }
    }

    // MARK: - Empty State

    @ViewBuilder
    private var emptyHistoryView: some View {
        VStack(spacing: AKSpacing.lg) {
            Image(systemName: "clock.arrow.circlepath")
                .font(.system(size: 56))
                .foregroundColor(.akTextSecondary)
            Text("История пуста")
                .font(.akHeadingSmall)
                .foregroundColor(.akTextPrimary)
            Text("Здесь появится история ваших диагностик")
                .font(.akBodyMedium)
                .foregroundColor(.akTextSecondary)
                .multilineTextAlignment(.center)
        }
        .frame(maxWidth: .infinity)
        .padding(.top, AKSpacing.twoXl)
    }

    // MARK: - Filter Banner

    @ViewBuilder
    private func filterBanner(car: CarItem) -> some View {
        HStack(spacing: AKSpacing.sm) {
            Image(systemName: "car.fill")
                .font(.caption)
                .foregroundColor(.akPrimary)
            Text("Фильтр: \(car.make) \(car.model) \(car.year)")
                .font(.caption)
                .foregroundColor(.akTextPrimary)
            Spacer()
        }
        .padding(.horizontal, AKSpacing.md)
        .padding(.vertical, AKSpacing.xs)
        .background(Color.akPrimary.opacity(0.06))
        .listRowSeparator(.hidden, edges: .bottom)
    }

    // MARK: - History Card

    @ViewBuilder
    private func historyCard(_ item: DiagnosisHistoryItem) -> some View {
        VStack(alignment: .leading, spacing: AKSpacing.sm) {
            // Query preview
            Text(item.query.prefix(80) + (item.query.count > 80 ? "…" : ""))
                .font(.akBodyMedium)
                .foregroundColor(.akTextPrimary)
                .lineLimit(2)

            // Meta row
            HStack(spacing: AKSpacing.md) {
                // Confidence
                HStack(spacing: AKSpacing.xs) {
                    Circle()
                        .fill(confidenceColor(for: item.confidence))
                        .frame(width: 8, height: 8)
                    Text(String(format: "%.0f%%", item.confidence * 100))
                        .font(.caption)
                        .foregroundColor(.akTextSecondary)
                }

                // Status badge
                statusBadge(item.status)

                Spacer()

                // Timestamp
                Text(relativeDate(item.createdAt))
                    .font(.caption2)
                    .foregroundColor(.akTextSecondary)
            }

            // Confirm indicator
            if item.isConfirmed {
                HStack(spacing: AKSpacing.xs) {
                    Image(systemName: "checkmark.circle.fill")
                        .font(.caption)
                    Text("Подтверждено")
                        .font(.caption)
                }
                .foregroundColor(.akConfidenceHigh)
            }
        }
        .padding(.horizontal, AKSpacing.md)
        .padding(.vertical, AKSpacing.sm)
        .background(Color.akBackgroundSecondary)
        .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
    }

    // MARK: - Status Badge

    @ViewBuilder
    private func statusBadge(_ status: DiagnosisStatus) -> some View {
        Text(status.displayText)
            .font(.caption2)
            .fontWeight(.medium)
            .padding(.horizontal, AKSpacing.sm)
            .padding(.vertical, 2)
            .background(statusColor(for: status).opacity(0.1))
            .foregroundColor(statusColor(for: status))
            .clipShape(Capsule())
    }

    // MARK: - Load More

    @ViewBuilder
    private var loadMoreIndicator: some View {
        HStack {
            ProgressView()
                .scaleEffect(0.8)
            Text("Загрузка...")
                .font(.caption2)
                .foregroundColor(.akTextSecondary)
            Spacer()
        }
        .padding(.vertical, AKSpacing.sm)
        .listRowSeparator(.hidden, edges: .bottom)
    }

    @ViewBuilder
    private var noMoreItems: some View {
        Text("Показаны все результаты")
            .font(.caption2)
            .foregroundColor(.akTextSecondary)
            .padding(.vertical, AKSpacing.sm)
            .listRowSeparator(.hidden, edges: .bottom)
    }

    // MARK: - Helpers

    private func confidenceColor(for confidence: Double) -> Color {
        if confidence >= 0.8 { return .akConfidenceHigh }
        if confidence >= 0.6 { return .akConfidenceMedium }
        return .akConfidenceLow
    }

    private func statusColor(for status: DiagnosisStatus) -> Color {
        switch status {
        case .complete, .confirmed: return .akConfidenceHigh
        case .failed: return .akDanger
        case .pending, .analyzing: return .akPrimary
        case .clarified: return .akWarning
        case .archived: return .akTextSecondary
        }
    }

    private func relativeDate(_ isoString: String) -> String {
        let formatter = RelativeDateTimeFormatter()
        formatter.unitsStyle = .short
        let parser = ISO8601DateFormatter()
        if let date = parser.date(from: isoString) {
            return formatter.localizedString(for: date, relativeTo: Date())
        }
        return isoString
    }
}

// MARK: - Status Display Extension

extension DiagnosisStatus {
    var displayText: String {
        switch self {
        case .pending: return "Ожидание"
        case .analyzing: return "Анализ"
        case .complete: return "Готово"
        case .confirmed: return "Подтверждено"
        case .clarified: return "Уточняется"
        case .failed: return "Ошибка"
        case .archived: return "Архив"
        }
    }
}

// MARK: - Preview

struct DiagnosisHistoryView_Previews: PreviewProvider {
    static var previews: some View {
        DiagnosisHistoryView()
    }
}
