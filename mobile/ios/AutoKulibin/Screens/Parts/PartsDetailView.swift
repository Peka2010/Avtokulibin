//
//  PartsDetailView.swift
//  AutoKulibin
//
//  MS-10: Part Detail + Analogs screen.
//  Features: part info display, compatibility, analogs list,
//  loading states, error handling.
//  API: GET /parts/{id}, GET /parts/{id}/analogs
//

import SwiftUI

// MARK: - PartsDetailView

struct PartsDetailView: View {
    let partId: String
    @StateObject private var viewModel = PartsViewModel(apiClient: .shared)
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationView {
            ScrollView {
                VStack(spacing: AKSpacing.lg) {
                    // ── Loading ──
                    if viewModel.isLoadingDetail {
                        VStack(spacing: AKSpacing.md) {
                            SkeletonDetailCard()
                            Text("Загрузка аналогов…")
                                .font(.akBodySmall)
                                .foregroundColor(.akTextSecondary)
                        }
                        .padding(.md)
                    } else if let detail = viewModel.selectedPart {
                        // ── Part Detail ──
                        PartDetailCard(detail: detail)

                        // ── Analogs Section ──
                        if !viewModel.analogs.isEmpty {
                            analogsSection
                        } else if viewModel.isLoadingAnalogs {
                            ProgressView("Загрузка аналогов…")
                                .padding(.vertical, AKSpacing.md)
                        }
                    } else if let error = viewModel.detailError {
                        EmptyStateView(
                            icon: "exclamationmark.triangle.fill",
                            title: "Ошибка",
                            subtitle: error
                        )
                    }
                }
                .padding(.horizontal, AKSpacing.md)
                .padding(.top, AKSpacing.sm)
            }
            .navigationTitle("Детали запчасти")
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Закрыть") { dismiss() }
                }
            }
            .task {
                await viewModel.loadPartDetail(partId: partId)
            }
        }
    }

    // MARK: - Analogs Section

    private var analogsSection: some View {
        VStack(alignment: .leading, spacing: AKSpacing.sm) {
            Text("Аналоги")
                .font(.akHeadingSmall)
                .fontWeight(.semibold)
                .foregroundColor(.akTextPrimary)

            LazyVStack(spacing: AKSpacing.md) {
                ForEach(viewModel.analogs) { analog in
                    AnalogCard(analog: analog)
                }
            }
        }
        .padding(.md)
        .background(Color.akBackgroundPrimary)
        .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
        .shadow(color: Color.black.opacity(0.05), radius: 4, x: 0, y: 2)
    }
}

// MARK: - Part Detail Card

struct PartDetailCard: View {
    let detail: PartDetail

    var body: some View {
        VStack(alignment: .leading, spacing: AKSpacing.md) {
            // Header: Brand + Name
            VStack(alignment: .leading, spacing: AKSpacing.xs) {
                Text(detail.brand)
                    .font(.akCaption)
                    .fontWeight(.semibold)
                    .foregroundColor(.akPrimary)

                Text(detail.name)
                    .font(.akHeadingSmall)
                    .foregroundColor(.akTextPrimary)
                    .multilineTextAlignment(.leading)
            }

            Divider()

            // Article
            HStack {
                Text("Артикул:")
                    .font(.akCaption)
                    .foregroundColor(.akTextSecondary)

                Spacer()

                Text(detail.article)
                    .font(.akCaption)
                    .fontWeight(.medium)
                    .foregroundColor(.akTextPrimary)
            }

            // Description
            if let desc = detail.description {
                Text(desc)
                    .font(.akBodySmall)
                    .foregroundColor(.akTextSecondary)
                    .multilineTextAlignment(.leading)
            }

            Divider()

            // Price + Availability row
            HStack {
                VStack(alignment: .leading, spacing: AKSpacing.xs) {
                    Text("Цена")
                        .font(.akCaption)
                        .foregroundColor(.akTextSecondary)

                    HStack(spacing: AKSpacing.sm) {
                        Text(String(format: "%.0f ₽", detail.price))
                            .font(.akHeadingMedium)
                            .fontWeight(.bold)

                        if let original = detail.originalPrice, original > detail.price {
                            Text(String(format: "%.0f ₽", original))
                                .font(.akCaption)
                                .strikethrough()
                                .foregroundColor(.akTextSecondary)
                        }
                    }
                }

                Spacer()

                // Availability badge
                availabilityBadge
            }
        }
        .padding(.md)
        .background(Color.akBackgroundPrimary)
        .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
        .shadow(color: Color.black.opacity(0.05), radius: 4, x: 0, y: 2)
    }

    private var availabilityBadge: some View {
        HStack(spacing: AKSpacing.xs) {
            Image(systemName: detail.availability.icon)
                .font(.system(size: 12))
            Text(detail.availability.displayName)
                .font(.akCaption)
                .fontWeight(.semibold)
        }
        .foregroundColor(detail.availability.color)
        .padding(.horizontal, AKSpacing.md)
        .padding(.vertical, AKSpacing.xs)
        .background(detail.availability.color.opacity(0.12))
        .clipShape(Capsule())
    }
}

// MARK: - Analog Card

struct AnalogCard: View {
    let analog: PartItem

    var body: some View {
        VStack(alignment: .leading, spacing: AKSpacing.xs) {
            HStack {
                Text(analog.manufacturer ?? analog.article)
                    .font(.akCaption)
                    .fontWeight(.semibold)
                    .foregroundColor(.akPrimary)

                Spacer()

                Text(analog.displayPrice)
                    .font(.akBodySmall)
                    .fontWeight(.semibold)
                    .foregroundColor(.akTextPrimary)
            }

            Text(analog.name)
                .font(.akBodySmall)
                .foregroundColor(.akTextSecondary)
                .lineLimit(1)

            // Compatibility score for analog
            HStack {
                ProgressView(value: analog.compatibility * 100)
                    .progressViewStyle(LinearProgressViewStyle(tint: analog.compatibilityColor))
                    .frame(maxWidth: .infinity)
            }
            .frame(height: 4)
        }
        .padding(.sm)
        .background(Color.akBackgroundSecondary)
        .clipShape(RoundedRectangle(cornerRadius: AKRadius.sm))
    }
}

// MARK: - Skeleton Detail Card

struct SkeletonDetailCard: View {
    var body: some View {
        VStack(alignment: .leading, spacing: AKSpacing.md) {
            // Brand
            RoundedRectangle(cornerRadius: 4)
                .fill(Color.akBackgroundSecondary)
                .frame(width: 80, height: 14)

            // Name
            RoundedRectangle(cornerRadius: 4)
                .fill(Color.akBackgroundSecondary)
                .frame(width: .infinity, height: 20)

            // Article
            HStack {
                RoundedRectangle(cornerRadius: 4)
                    .fill(Color.akBackgroundSecondary)
                    .frame(width: 50, height: 14)
                Spacer()
                RoundedRectangle(cornerRadius: 4)
                    .fill(Color.akBackgroundSecondary)
                    .frame(width: 60, height: 14)
            }

            // Description
            RoundedRectangle(cornerRadius: 4)
                .fill(Color.akBackgroundSecondary)
                .frame(width: .infinity, height: 40)

            Divider()

            // Price + Availability
            HStack {
                VStack(alignment: .leading) {
                    RoundedRectangle(cornerRadius: 4)
                        .fill(Color.akBackgroundSecondary)
                        .frame(width: 40, height: 12)
                    RoundedRectangle(cornerRadius: 4)
                        .fill(Color.akBackgroundSecondary)
                        .frame(width: 80, height: 22)
                }
                Spacer()
                RoundedRectangle(cornerRadius: 12)
                    .fill(Color.akBackgroundSecondary)
                    .frame(width: 80, height: 24)
            }
        }
        .padding(.md)
        .background(Color.akBackgroundPrimary)
        .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
        .animation(.easeInOut, value: true)
    }
}

// MARK: - Preview

#Preview {
    PartsDetailView(partId: "test-id")
}
