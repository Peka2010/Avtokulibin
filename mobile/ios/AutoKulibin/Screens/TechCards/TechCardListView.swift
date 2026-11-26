//
//  TechCardListView.swift
//  AutoKulibin
//
//  MS-12: Tech Cards List screen.
//  Features: list of tech cards with status badges, car info,
//  pull-to-refresh, empty state.
//  API: GET /techcards/history
//

import SwiftUI

// MARK: - TechCardListView

struct TechCardListView: View {
    @StateObject private var viewModel = TechCardListViewModel(apiClient: .shared)
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationView {
            Group {
                if viewModel.isLoading && viewModel.techcards.isEmpty {
                    // ── Skeleton Loading ──
                    LazyVStack(spacing: AKSpacing.md) {
                        ForEach(0..<3, id: \.self) { _ in
                            SkeletonTechCardRow()
                        }
                    }
                    .padding(.horizontal, AKSpacing.md)
                    .padding(.top, AKSpacing.md)
                } else if viewModel.techcards.isEmpty {
                    // ── Empty State ──
                    EmptyStateView(
                        icon: "doc.text",
                        title: "Техкарт пока нет",
                        subtitle: "Техкарты создаются\nавтоматически после\nподтверждения диагностики"
                    )
                } else {
                    // ── Tech Cards List ──
                    List {
                        ForEach(viewModel.techcards) { tc in
                            TechCardRowView(tc: tc)
                        }
                    }
                    .listStyle(.plain)
                }
            }
            .navigationTitle("Техкарты")
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Закрыть") { dismiss() }
                }
            }
            .refreshable {
                await viewModel.loadHistory()
            }
            .task {
                await viewModel.loadHistory()
            }
        }
    }
}

// MARK: - Tech Card Row

struct TechCardRowView: View {
    let tc: TechCardResponse

    var body: some View {
        HStack(spacing: AKSpacing.md) {
            // Status icon
            Image(systemName: tc.statusIcon)
                .font(.system(size: 22))
                .foregroundColor(tc.statusColor)
                .frame(width: 40, height: 40)
                .background(tc.statusColor.opacity(0.12))
                .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))

            // Car + diagnosis info
            VStack(alignment: .leading, spacing: AKSpacing.xs) {
                Text("\(tc.carMake) \(tc.carModel) \(tc.carYear)")
                    .font(.akBodyMedium)
                    .fontWeight(.semibold)
                    .foregroundColor(.akTextPrimary)

                if let summary = tc.diagnosisSummary, !summary.isEmpty {
                    Text(summary)
                        .font(.akCaption)
                        .foregroundColor(.akTextSecondary)
                        .lineLimit(1)
                }

                Text(tc.formattedDate)
                    .font(.akCaption)
                    .foregroundColor(.akTextSecondary)
            }

            Spacer()

            // Status badge
            VStack(alignment: .trailing, spacing: AKSpacing.xs) {
                Text(tc.statusLabel)
                    .font(.akCaption)
                    .fontWeight(.semibold)
                    .foregroundColor(tc.statusColor)

                if let expires = tc.docxUrlExpiresAt, let date = DateFromISO8601(expires) {
                    let formatter = DateFormatter()
                    formatter.timeStyle = .none
                    formatter.dateStyle = .short
                    Text(formatter.string(from: date))
                        .font(.akCaption)
                        .foregroundColor(.akTextSecondary)
                }
            }
        }
        .padding(.vertical, AKSpacing.sm)
    }
}

// MARK: - Skeleton Row

struct SkeletonTechCardRow: View {
    var body: some View {
        HStack(spacing: AKSpacing.md) {
            // Icon placeholder
            RoundedRectangle(cornerRadius: AKRadius.md)
                .fill(Color.akBackgroundSecondary)
                .frame(width: 40, height: 40)

            // Text placeholders
            VStack(alignment: .leading, spacing: AKSpacing.xs) {
                RoundedRectangle(cornerRadius: 4)
                    .fill(Color.akBackgroundSecondary)
                    .frame(width: 120, height: 18)
                RoundedRectangle(cornerRadius: 4)
                    .fill(Color.akBackgroundSecondary)
                    .frame(width: 180, height: 12)
                RoundedRectangle(cornerRadius: 4)
                    .fill(Color.akBackgroundSecondary)
                    .frame(width: 60, height: 12)
            }

            Spacer()

            // Status placeholder
            RoundedRectangle(cornerRadius: 12)
                .fill(Color.akBackgroundSecondary)
                .frame(width: 70, height: 20)
        }
        .padding(.vertical, AKSpacing.sm)
    }
}

// MARK: - Date Helper

private struct DateFromISO8601 {
    static func date(from string: String) -> Date? {
        let formatter = ISO8601DateFormatter()
        return formatter.date(from: string)
    }
}

// MARK: - Preview

#Preview {
    TechCardListView()
}
