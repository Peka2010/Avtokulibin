//
//  PartsSearchView.swift
//  AutoKulibin
//
//  MS-09: Parts Search / Catalog screen.
//  Features: search bar, brand filter chips, results list with compatibility scores,
//  pull-to-refresh, empty state, skeleton loading.
//  API: GET /parts/catalog, GET /parts/search?car_id=&query=
//

import SwiftUI

// MARK: - PartsSearchView

struct PartsSearchView: View {
    @StateObject private var viewModel = PartsViewModel(apiClient: .shared)
    /// Optional pre-set car ID for targeted search
    var carId: String?
    /// Navigate to part detail
    var onPartSelected: ((String) -> Void)?
    /// Navigate to collections
    var onCollections: (() -> Void)?

    var body: some View {
        NavigationView {
            VStack(spacing: 0) {
                // ── Search Bar + Filters ──
                searchBarSection

                // ── Results ──
                if viewModel.searchState == .loading && viewModel.parts.isEmpty {
                    // ── Skeleton Loading ──
                    LazyVStack(spacing: AKSpacing.md) {
                        ForEach(0..<3, id: \.self) { _ in
                            SkeletonPartCard()
                        }
                    }
                    .padding(.horizontal, AKSpacing.md)
                    .padding(.top, AKSpacing.md)
                } else if viewModel.searchState == .error || (viewModel.searchState == .loaded && viewModel.parts.isEmpty) {
                    // ── Error / Empty State ──
                    EmptyStateView(
                        icon: viewModel.searchError != nil ? "exclamationmark.triangle.fill" : "magnifyingglass",
                        title: viewModel.searchError ?? "Запчасти не найдены",
                        subtitle: viewModel.searchError ?? "Попробуйте изменить параметры поиска"
                    )
                } else {
                    // ── Results List ──
                    ScrollView {
                        LazyVStack(spacing: AKSpacing.md) {
                            ForEach(viewModel.parts) { part in
                                PartCardView(part: part) {
                                    onPartSelected?(part.id)
                                }
                            }
                        }
                        .padding(.horizontal, AKSpacing.md)
                        .padding(.top, AKSpacing.md)

                        // ── Load More Indicator ──
                        if viewModel.hasMore {
                            ProgressView()
                                .padding(.vertical, AKSpacing.lg)
                        }
                    }
                    .refreshable {
                        await viewModel.loadCatalog()
                    }
                }
            }
            .navigationTitle("Запчасти")
            .toolbar {
                ToolbarItem(placement: .primaryAction) {
                    Button(action: { onCollections?() }) {
                        Image(systemName: "square.and.folder")
                            .foregroundColor(.akTextPrimary)
                    }
                }
            }
            .task {
                if let carId = carId {
                    // Pre-set car selected — switch to search mode
                    viewModel.selectedCarId = carId
                } else {
                    // Default: load catalog
                    await viewModel.loadCatalog()
                }
            }
        }
    }

    // MARK: - Search Bar Section

    private var searchBarSection: some View {
        VStack(spacing: AKSpacing.sm) {
            HStack(spacing: AKSpacing.sm) {
                // Search field
                HStack {
                    Image(systemName: "magnifyingglass")
                        .foregroundColor(.akTextSecondary)

                    TextField("Марка, артикул или название", text: $viewModel.searchQuery)
                        .textFieldStyle(.plain)

                    if !viewModel.searchQuery.isEmpty {
                        Button(action: { viewModel.searchQuery = "" }) {
                            Image(systemName: "xmark.circle.fill")
                                .foregroundColor(.akTextSecondary)
                        }
                    }
                }
                .padding(.horizontal, AKSpacing.md)
                .padding(.vertical, AKSpacing.sm)
                .background(Color.akBackgroundSecondary)
                .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))

                // Search button
                Button(action: {
                    if let carId = viewModel.selectedCarId {
                        viewModel.searchParts(carId: carId, query: viewModel.searchQuery)
                    }
                }) {
                    Image(systemName: "arrow.up.circle.fill")
                        .font(.system(size: 24))
                        .foregroundColor(.akPrimary)
                }
            }

            // ── Filter Chips ──
            ScrollView(.horizontal, showsIndicators: false) {
                HStack(spacing: AKSpacing.sm) {
                    FilterChip(title: "Все", isSelected: viewModel.selectedBrand == nil) {
                        viewModel.selectedBrand = nil
                    }
                    FilterChip(title: "Brembo", isSelected: viewModel.selectedBrand == "Brembo") {
                        viewModel.selectedBrand = viewModel.selectedBrand == "Brembo" ? nil : "Brembo"
                    }
                    FilterChip(title: "TRW", isSelected: viewModel.selectedBrand == "TRW") {
                        viewModel.selectedBrand = viewModel.selectedBrand == "TRW" ? nil : "TRW"
                    }
                    FilterChip(title: "ATE", isSelected: viewModel.selectedBrand == "ATE") {
                        viewModel.selectedBrand = viewModel.selectedBrand == "ATE" ? nil : "ATE"
                    }
                }
            }
        }
        .padding(.horizontal, AKSpacing.md)
        .padding(.vertical, AKSpacing.sm)
        .background(Color.akBackgroundPrimary)
    }
}

// MARK: - Part Card View

struct PartCardView: View {
    let part: PartItem
    let onTap: () -> Void

    var body: some View {
        Button(action: onTap) {
            VStack(alignment: .leading, spacing: AKSpacing.sm) {
                // Brand + Article row
                HStack {
                    Text(part.manufacturer ?? part.brand)
                        .font(.akCaption)
                        .fontWeight(.semibold)
                        .foregroundColor(.akPrimary)

                    Spacer()

                    Text(part.article)
                        .font(.akCaption)
                        .foregroundColor(.akTextSecondary)
                }

                // Name
                Text(part.name)
                    .font(.akBodyMedium)
                    .foregroundColor(.akTextPrimary)
                    .lineLimit(2)

                // Compatibility + Price row
                HStack {
                    // Compatibility badge
                    HStack(spacing: AKSpacing.xs) {
                        Image(systemName: "checkmark.circle.fill")
                            .font(.system(size: 10))
                        Text(part.compatibilityLabel)
                            .font(.akCaption)
                    }
                    .foregroundColor(part.compatibilityColor)

                    Spacer()

                    // Price
                    Text(part.displayPrice)
                        .font(.akHeadingSmall)
                        .fontWeight(.semibold)
                        .foregroundColor(.akTextPrimary)

                    if part.hasDiscount {
                        Text(part.priceMax, format: .currency(code: "RUB"))
                            .font(.akCaption)
                            .strikethrough()
                            .foregroundColor(.akTextSecondary)
                    }
                }
            }
            .padding(.md)
            .background(Color.akBackgroundPrimary)
            .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
            .shadow(color: Color.black.opacity(0.06), radius: 4, x: 0, y: 2)
        }
        .buttonStyle(.plain)
    }
}

// MARK: - Skeleton Part Card

struct SkeletonPartCard: View {
    var body: some View {
        VStack(alignment: .leading, spacing: AKSpacing.sm) {
            HStack {
                RoundedRectangle(cornerRadius: 4)
                    .fill(Color.akBackgroundSecondary)
                    .frame(width: 60, height: 14)

                Spacer()

                RoundedRectangle(cornerRadius: 4)
                    .fill(Color.akBackgroundSecondary)
                    .frame(width: 80, height: 14)
            }

            RoundedRectangle(cornerRadius: 4)
                .fill(Color.akBackgroundSecondary)
                .frame(width: .infinity, height: 18)

            HStack {
                RoundedRectangle(cornerRadius: 4)
                    .fill(Color.akBackgroundSecondary)
                    .frame(width: 80, height: 12)

                Spacer()

                RoundedRectangle(cornerRadius: 4)
                    .fill(Color.akBackgroundSecondary)
                    .frame(width: 60, height: 16)
            }
        }
        .padding(.md)
        .background(Color.akBackgroundPrimary)
        .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
        .animation(.easeInOut, value: true)
    }
}

// MARK: - Filter Chip

struct FilterChip: View {
    let title: String
    let isSelected: Bool
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            Text(title)
                .font(.akCaption)
                .fontWeight(isSelected ? .semibold : .regular)
                .foregroundColor(isSelected ? .white : .akTextPrimary)
                .padding(.horizontal, AKSpacing.md)
                .padding(.vertical, AKSpacing.xs)
                .background(isSelected ? Color.akPrimary : Color.akBackgroundSecondary)
                .clipShape(Capsule())
        }
        .buttonStyle(.plain)
    }
}

// MARK: - Preview

#Preview {
    PartsSearchView()
}
