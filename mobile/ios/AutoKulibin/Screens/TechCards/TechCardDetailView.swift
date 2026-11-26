//
//  TechCardDetailView.swift
//  AutoKulibin
//
//  MS-13: Tech Card Detail + Download screen.
//  Features: full tech card info, download button, regenerate expired,
//  parts list, status tracking.
//  API: GET /techcards/{id}, GET /{id}/download, POST /{id}/regenerate
//

import SwiftUI

// MARK: - TechCardDetailView

struct TechCardDetailView: View {
    let techcardId: String
    @StateObject private var viewModel = TechCardDetailViewModel(apiClient: .shared)
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationView {
            ScrollView {
                VStack(spacing: AKSpacing.lg) {
                    if viewModel.isLoading {
                        SkeletonDetailCard()
                    } else if let tc = viewModel.techcard {
                        // ── Tech Card Header ──
                        techCardHeader(tc)

                        // ── Diagnosis Summary ──
                        if let summary = tc.diagnosisSummary, !summary.isEmpty {
                            VStack(alignment: .leading, spacing: AKSpacing.sm) {
                                Text("Описание проблемы")
                                    .font(.akCaption)
                                    .fontWeight(.semibold)
                                    .foregroundColor(.akTextSecondary)
                                Text(summary)
                                    .font(.akBodyMedium)
                                    .foregroundColor(.akTextPrimary)
                            }
                        }

                        // ── Parts List ──
                        if !tc.partsList.isEmpty {
                            VStack(alignment: .leading, spacing: AKSpacing.sm) {
                                Text("Необходимые запчасти (\(tc.partsList.count))")
                                    .font(.akCaption)
                                    .fontWeight(.semibold)
                                    .foregroundColor(.akTextSecondary)

                                ForEach(Array(tc.partsList.enumerated()), id: \.offset) { _, part in
                                    HStack {
                                        VStack(alignment: .leading) {
                                            Text(part.partName)
                                                .font(.akBodySmall)
                                                .foregroundColor(.akTextPrimary)
                                            Text(part.article)
                                                .font(.akCaption)
                                                .foregroundColor(.akTextSecondary)
                                        }
                                        Spacer()
                                        Text(String(format: "%.0f ₽", part.price))
                                            .font(.akBodySmall)
                                            .fontWeight(.semibold)
                                            .foregroundColor(.akTextPrimary)
                                    }
                                }
                            }
                        }

                        // ── Actions ──
                        actionsSection(tc)
                    } else if let error = viewModel.errorMessage {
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
            .navigationTitle("Техкарта")
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Закрыть") { dismiss() }
                }
            }
            .task {
                await viewModel.loadDetail(techcardId: techcardId)
            }
        }
    }

    // MARK: - Tech Card Header

    @ViewBuilder
    private func techCardHeader(_ tc: TechCardResponse) -> some View {
        VStack(alignment: .leading, spacing: AKSpacing.md) {
            HStack {
                VStack(alignment: .leading, spacing: AKSpacing.xs) {
                    Text("\(tc.carMake) \(tc.carModel) \(tc.carYear)")
                        .font(.akHeadingSmall)
                        .fontWeight(.semibold)
                        .foregroundColor(.akTextPrimary)

                    Text("ID: \(tc.techcardId.prefix(8))")
                        .font(.akCaption)
                        .foregroundColor(.akTextSecondary)
                }

                Spacer()

                // Status badge
                HStack(spacing: AKSpacing.xs) {
                    Image(systemName: tc.statusIcon)
                        .font(.system(size: 10))
                    Text(tc.statusLabel)
                        .font(.akCaption)
                        .fontWeight(.semibold)
                }
                .foregroundColor(tc.statusColor)
                .padding(.horizontal, AKSpacing.md)
                .padding(.vertical, AKSpacing.xs)
                .background(tc.statusColor.opacity(0.12))
                .clipShape(Capsule())
            }

            // Date + URL expiry
            HStack(spacing: AKSpacing.md) {
                Text("Создана: \(tc.formattedDate)")
                    .font(.akCaption)
                    .foregroundColor(.akTextSecondary)

                if let expires = tc.docxUrlExpiresAt {
                    Text("• Истекает: \(expires)")
                        .font(.akCaption)
                        .foregroundColor(.akTextSecondary)
                }
            }
        }
        .padding(.md)
        .background(Color.akBackgroundPrimary)
        .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
        .shadow(color: Color.black.opacity(0.05), radius: 4, x: 0, y: 2)
    }

    // MARK: - Actions Section

    @ViewBuilder
    private func actionsSection(_ tc: TechCardResponse) -> some View {
        VStack(spacing: AKSpacing.sm) {
            switch tc.status {
            case .ready:
                Button(action: downloadDocx) {
                    Label("Скачать DOCX", systemImage: "square.and.arrow.down")
                        .font(.akBodyMedium)
                        .fontWeight(.semibold)
                        .foregroundColor(.white)
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, AKSpacing.md)
                        .background(Color.akPrimary)
                        .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
                }

            case .expired:
                Button(action: regenerate) {
                    Label(viewModel.isRegenerating ? "Перевыпуск…" : "Перевыпустить техкарту",
                          systemImage: viewModel.isRegenerating ? "spinner" : "arrow.clockwise")
                        .font(.akBodyMedium)
                        .fontWeight(.semibold)
                        .foregroundColor(.white)
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, AKSpacing.md)
                        .background(viewModel.isRegenerating ? Color.akTextSecondary : Color.akPrimary)
                        .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
                        .disabled(viewModel.isRegenerating)
                }

            case .downloaded:
                Button(action: downloadDocx) {
                    Label("Повторно скачать", systemImage: "arrow.clockwise")
                        .font(.akBodyMedium)
                        .fontWeight(.semibold)
                        .foregroundColor(.akPrimary)
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, AKSpacing.md)
                        .background(Color.akPrimaryLight)
                        .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
                }

            default:
                Text("Статус: \(tc.statusLabel)")
                    .font(.akBodySmall)
                    .foregroundColor(.akTextSecondary)
                    .frame(maxWidth: .infinity)
                    .padding(.vertical, AKSpacing.md)
                    .background(Color.akBackgroundSecondary)
                    .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
            }
        }
    }

    // MARK: - Actions

    private func downloadDocx() {
        // In production: open docxUrl in WKWebView or download
        // For mock: show alert
        // The docxUrl is a presigned MinIO URL
    }

    private func regenerate() {
        viewModel.regenerate(techcardId: techcardId)
    }
}

// MARK: - Skeleton Detail

struct SkeletonDetailCard: View {
    var body: some View {
        VStack(alignment: .leading, spacing: AKSpacing.md) {
            // Header
            HStack {
                VStack(alignment: .leading) {
                    RoundedRectangle(cornerRadius: 4)
                        .fill(Color.akBackgroundSecondary)
                        .frame(width: 120, height: 20)
                    RoundedRectangle(cornerRadius: 4)
                        .fill(Color.akBackgroundSecondary)
                        .frame(width: 80, height: 14)
                }
                Spacer()
                RoundedRectangle(cornerRadius: 12)
                    .fill(Color.akBackgroundSecondary)
                    .frame(width: 70, height: 24)
            }

            // Date
            RoundedRectangle(cornerRadius: 4)
                .fill(Color.akBackgroundSecondary)
                .frame(width: .infinity, height: 14)

            Divider()

            // Summary
            RoundedRectangle(cornerRadius: 4)
                .fill(Color.akBackgroundSecondary)
                .frame(width: .infinity, height: 60)

            Divider()

            // Parts
            RoundedRectangle(cornerRadius: 4)
                .fill(Color.akBackgroundSecondary)
                .frame(width: 100, height: 14)
            ForEach(0..<3, id: \.self) { _ in
                HStack {
                    VStack(alignment: .leading) {
                        RoundedRectangle(cornerRadius: 4)
                            .fill(Color.akBackgroundSecondary)
                            .frame(width: 140, height: 16)
                        RoundedRectangle(cornerRadius: 4)
                            .fill(Color.akBackgroundSecondary)
                            .frame(width: 60, height: 12)
                    }
                    Spacer()
                    RoundedRectangle(cornerRadius: 4)
                        .fill(Color.akBackgroundSecondary)
                        .frame(width: 50, height: 16)
                }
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
    TechCardDetailView(techcardId: "test-id")
}
