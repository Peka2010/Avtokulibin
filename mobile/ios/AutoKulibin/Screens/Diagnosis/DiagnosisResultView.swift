//
//  DiagnosisResultView.swift
//  AutoKulibin
//
//  MS-08: Diagnosis Result — displays diagnosis results with
//  causes, confidence levels, STC warnings, and confirm action.
//

import SwiftUI

// MARK: - DiagnosisResultView

struct DiagnosisResultView: View {
    @StateObject private var viewModel = DiagnosisViewModel(
        apiClient: APIClient.shared,
        sseClient: SSEClient.shared
    )
    @Environment(\.dismiss) private var dismiss

    /// The diagnosis result to display (from streaming or direct API).
    let result: DiagnosisResult
    /// Optional callback when user confirms.
    var onConfirm: (() -> Void)?

    init(result: DiagnosisResult, onConfirm: (() -> Void)? = nil) {
        self.result = result
        self.onConfirm = onConfirm
        _viewModel = StateObject(wrappedValue: DiagnosisViewModel(
            apiClient: APIClient.shared,
            sseClient: SSEClient.shared
        ))
    }

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: AKSpacing.lg) {
                    // Status banner
                    statusBanner

                    // Confidence section
                    confidenceSection

                    // STC warning
                    if let stcMessage = result.stcWarningMessage {
                        stcWarning(stcMessage)
                    }

                    // Parts needed
                    if result.partsNeeded {
                        partsNeededSection
                    }

                    // Follow-up questions
                    if !result.followUpQuestions.isEmpty {
                        followUpSection
                    }

                    // Suggested parts query
                    if let partsQuery = result.suggestedPartsQuery {
                        suggestedPartsQuery(partsQuery)
                    }

                    // Divider
                    Divider()

                    // Causes
                    VStack(alignment: .leading, spacing: AKSpacing.md) {
                        Text("Возможные причины")
                            .font(.akHeadingSmall)
                            .foregroundColor(.akTextPrimary)

                        ForEach(result.causes, id: \.description) { cause in
                            causeCard(cause)
                        }
                    }

                    // Confirm button
                    if !result.isConfirmed {
                        confirmButton
                    } else {
                        confirmedBanner
                    }

                    Spacer()
                        .frame(height: AKSpacing.xl)
                }
                .padding(.horizontal, AKSpacing.md)
                .padding(.vertical, AKSpacing.lg)
            }
            .navigationTitle("Результат диагностики")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Закрыть") { dismiss() }
                }
            }
        }
    }

    // MARK: - Status Banner

    @ViewBuilder
    private var statusBanner: some View {
        HStack(spacing: AKSpacing.sm) {
            Image(systemName: statusIcon)
                .foregroundColor(statusColor)
            Text(statusText)
                .font(.akBodyMedium)
                .fontWeight(.semibold)
                .foregroundColor(.akTextPrimary)
            Spacer()
            Text(createdAtRelative)
                .font(.caption)
                .foregroundColor(.akTextSecondary)
        }
        .padding(.horizontal, AKSpacing.md)
        .padding(.vertical, AKSpacing.sm)
        .background(statusColor.opacity(0.08))
        .clipShape(RoundedRectangle(cornerRadius: AKRadius.lg))
    }

    private var statusIcon: String {
        switch result.status {
        case .complete, .confirmed: return "checkmark.circle.fill"
        case .pending: return "clock.fill"
        case .analyzing: return "spinner"
        case .failed: return "xmark.circle.fill"
        case .clarified: return "questionmark.circle.fill"
        case .archived: return "archivebox.fill"
        }
    }

    private var statusColor: Color {
        switch result.status {
        case .complete, .confirmed: return .akConfidenceHigh
        case .failed: return .akDanger
        case .pending, .analyzing: return .akPrimary
        case .clarified, .archived: return .akTextSecondary
        }
    }

    private var statusText: String {
        switch result.status {
        case .complete: return "Диагностика завершена"
        case .confirmed: return "Диагностика подтверждена"
        case .pending: return "Ожидание анализа"
        case .analyzing: return "Анализ..."
        case .failed: return "Ошибка диагностики"
        case .clarified: return "Требует уточнения"
        case .archived: return "Архивирована"
        }
    }

    private var createdAtRelative: String {
        let formatter = RelativeDateTimeFormatter()
        formatter.unitsStyle = .short
        if let date = iso8601Date(result.createdAt) {
            return formatter.localizedString(for: date, relativeTo: Date())
        }
        return result.createdAt
    }

    // MARK: - Confidence Section

    @ViewBuilder
    private var confidenceSection: some View {
        HStack(spacing: AKSpacing.md) {
            // Confidence circle
            ZStack {
                Circle()
                    .stroke(confidenceColor.opacity(0.2), lineWidth: 4)
                    .frame(width: 64, height: 64)
                Circle()
                    .trim(from: 0, to: result.confidence)
                    .stroke(confidenceColor, style: StrokeStyle(lineWidth: 4, lineCap: .round))
                    .frame(width: 64, height: 64)
                    .rotationEffect(.degrees(-90))
                Text(String(format: "%.0f%%", result.confidence * 100))
                    .font(.system(size: 14, weight: .bold))
                    .foregroundColor(confidenceColor)
            }

            VStack(alignment: .leading, spacing: 2) {
                Text("Уверенность")
                    .font(.akBodySmall)
                    .foregroundColor(.akTextSecondary)
                Text(result.confidenceLevel.displayText)
                    .font(.akBodyLarge)
                    .fontWeight(.semibold)
                    .foregroundColor(.akTextPrimary)
            }

            Spacer()
        }
        .padding(.md)
        .background(Color.akBackgroundSecondary)
        .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
    }

    // MARK: - STC Warning

    @ViewBuilder
    private func stcWarning(_ message: String) -> some View {
        HStack(spacing: AKSpacing.sm) {
            Image(systemName: "exclamationmark.triangle.fill")
                .foregroundColor(.akWarning)
            Text(message)
                .font(.akBodySmall)
                .foregroundColor(.akTextPrimary)
            Spacer()
        }
        .padding(.horizontal, AKSpacing.md)
        .padding(.vertical, AKSpacing.sm)
        .background(Color.akWarning.opacity(0.1))
        .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
    }

    // MARK: - Parts Needed

    @ViewBuilder
    private var partsNeededSection: some View {
        HStack(spacing: AKSpacing.sm) {
            Image(systemName: "wrench.and.screwdriver.fill")
                .foregroundColor(.akPrimary)
            Text("Требуется подбор запчастей")
                .font(.akBodyMedium)
                .fontWeight(.medium)
                .foregroundColor(.akTextPrimary)
            Spacer()
            Image(systemName: "chevron.right")
                .font(.caption)
                .foregroundColor(.akTextSecondary)
        }
        .padding(.horizontal, AKSpacing.md)
        .padding(.vertical, AKSpacing.sm)
        .background(Color.akPrimary.opacity(0.08))
        .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
    }

    // MARK: - Follow-up Questions

    @ViewBuilder
    private func followUpSection(_ items: [String]) -> some View {
        VStack(alignment: .leading, spacing: AKSpacing.sm) {
            Text("Уточняющие вопросы")
                .font(.akHeadingSmall)
                .foregroundColor(.akTextPrimary)
            ForEach(items, id: \.self) { question in
                HStack(alignment: .top, spacing: AKSpacing.sm) {
                    Image(systemName: "questionmark.circle")
                        .font(.caption)
                        .foregroundColor(.akPrimary)
                        .padding(.top, 2)
                    Text(question)
                        .font(.akBodySmall)
                        .foregroundColor(.akTextPrimary)
                }
            }
        }
        .padding(.md)
        .background(Color.akBackgroundSecondary)
        .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
    }

    // MARK: - Suggested Parts Query

    @ViewBuilder
    private func suggestedPartsQuery(_ query: String) -> some View {
        HStack(spacing: AKSpacing.sm) {
            Image(systemName: "magnifyingglass")
                .foregroundColor(.akPrimary)
            Text(query)
                .font(.akBodySmall)
                .foregroundColor(.akTextPrimary)
                .lineLimit(2)
            Spacer()
        }
        .padding(.md)
        .background(Color.akBackgroundSecondary)
        .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
    }

    // MARK: - Cause Card

    @ViewBuilder
    private func causeCard(_ cause: DiagnosisCause) -> some View {
        VStack(alignment: .leading, spacing: AKSpacing.sm) {
            HStack {
                Text(cause.description)
                    .font(.akBodyMedium)
                    .fontWeight(.medium)
                    .foregroundColor(.akTextPrimary)
                Spacer()
                probabilityBar(cause.probability)
            }

            if let action = cause.recommendedAction {
                Text(action)
                    .font(.akBodySmall)
                    .foregroundColor(.akTextSecondary)
                    .lineLimit(3)
            }
        }
        .padding(.md)
        .background(Color.akBackgroundSecondary)
        .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
    }

    private func probabilityBar(_ probability: Double) -> some View {
        VStack(alignment: .trailing, spacing: 4) {
            Text(String(format: "%.0f%%", probability * 100))
                .font(.caption2)
                .fontWeight(.semibold)
                .foregroundColor(confidenceColor)
            GeometryReader { geo in
                RoundedRectangle(cornerRadius: 2)
                    .fill(confidenceColor)
                    .frame(width: geo.size.width * probability, height: 4)
            }
            .frame(height: 4)
        }
        .frame(width: 70)
    }

    // MARK: - Confirm Button

    @ViewBuilder
    private var confirmButton: some View {
        Button(action: confirm) {
            HStack {
                if viewModel.isConfirming {
                    ProgressView()
                        .tint(.white)
                }
                Image(systemName: "checkmark.circle.fill")
                Text("Подтвердить диагностику")
                    .fontWeight(.medium)
            }
            .frame(maxWidth: .infinity)
            .foregroundColor(.white)
            .padding(.vertical, AKSpacing.lg)
            .background(Color.akPrimary)
            .clipShape(RoundedRectangle(cornerRadius: AKRadius.lg))
        }
        .disabled(viewModel.isConfirming)
    }

    // MARK: - Confirmed Banner

    @ViewBuilder
    private var confirmedBanner: some View {
        HStack(spacing: AKSpacing.sm) {
            Image(systemName: "checkmark.circle.fill")
                .foregroundColor(.akConfidenceHigh)
            Text("Диагностика подтверждена")
                .font(.akBodyMedium)
                .fontWeight(.medium)
                .foregroundColor(.akConfidenceHigh)
            Spacer()
        }
        .padding(.md)
        .background(Color.akConfidenceHigh.opacity(0.1))
        .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
    }

    // MARK: - Helpers

    private var confidenceColor: Color {
        switch result.confidenceLevel {
        case .high: return .akConfidenceHigh
        case .medium: return .akConfidenceMedium
        case .low: return .akConfidenceLow
        }
    }

    private func confirm() {
        Task {
            await viewModel.confirmDiagnosis(diagnosisId: result.id)
            onConfirm?()
        }
    }

    private func iso8601Date(_ string: String) -> Date? {
        let parser = ISO8601DateFormatter()
        return parser.date(from: string)
    }
}

// MARK: - ConfidenceLevel Extension

extension ConfidenceLevel {
    var displayText: String {
        switch self {
        case .high: return "Высокая"
        case .medium: return "Средняя"
        case .low: return "Низкая"
        }
    }
}

// MARK: - Preview

struct DiagnosisResultView_Previews: PreviewProvider {
    static var previews: some View {
        DiagnosisResultView(result: sampleDiagnosis)
    }

    private static var sampleDiagnosis: DiagnosisResult {
        DiagnosisResult(
            id: "diag-1",
            carId: "car-1",
            userId: "user-1",
            query: "Стучит подвеска на кочках, свистит ремень при запуске",
            causes: [
                DiagnosisCause(
                    description: "Проверить амортизаторы и опорные подшипники",
                    probability: 0.72,
                    recommendedAction: "Заменить парами, проверить пыльники",
                    partsCount: 4
                ),
                DiagnosisCause(
                    description: "Проверить ремень генератора и натяжитель",
                    probability: 0.59,
                    recommendedAction: "Заменить при износе",
                    partsCount: 2
                )
            ],
            confidence: 0.72,
            confidenceLevel: .medium,
            stcWarningMessage: "Низкая уверенность диагностики. Рекомендуем обратиться к специалисту.",
            isConfirmed: false,
            status: .complete,
            needsStc: true,
            partsNeeded: true,
            followUpQuestions: ["Заметили ли стук при повороте руля?"],
            suggestedPartsQuery: "амортизаторы Toyota Camry 2020",
            createdAt: ISO8601DateFormatter().string(from: Date().addingTimeInterval(-3600))
        )
    }
}
