//
//  DiagnosisStreamingView.swift
//  AutoKulibin
//
//  MS-07: Diagnosis Streaming — real-time SSE streaming UI.
//  Shows progress stages, clarifying questions, and final result.
//

import SwiftUI

// MARK: - DiagnosisStreamingView

struct DiagnosisStreamingView: View {
    @StateObject private var viewModel = DiagnosisViewModel(
        apiClient: APIClient.shared,
        sseClient: SSEClient.shared
    )
    @Environment(\.dismiss) private var dismiss

    /// The car being diagnosed.
    let car: CarItem
    /// Pre-filled symptom query.
    let initialQuery: String
    /// Called when streaming completes with a result.
    var onResult: ((DiagnosisResult) -> Void)?

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: AKSpacing.lg) {
                    // Progress bar
                    progressSection

                    // Current stage
                    if let stage = viewModel.streamStage {
                        stageLabel(stage)
                    }

                    // Streaming chunks timeline
                    if !viewModel.streamChunks.isEmpty {
                        streamingTimeline
                    }

                    // Final result
                    if let result = viewModel.result {
                        streamingResult(result)
                    }

                    // Streaming error
                    if let error = viewModel.streamError {
                        errorBanner(error)
                    }

                    if viewModel.isStreaming {
                        ProgressView("AI анализирует...")
                            .padding(.vertical, AKSpacing.lg)
                    }

                    Spacer()
                        .frame(height: AKSpacing.xl)
                }
                .padding(.horizontal, AKSpacing.md)
                .padding(.vertical, AKSpacing.lg)
            }
            .navigationTitle("Диагностика")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                if !viewModel.isStreaming {
                    ToolbarItem(placement: .cancellationAction) {
                        Button("Закрыть") { dismiss() }
                    }
                }
            }
            .task {
                // Start streaming when view appears
                viewModel.selectedCarId = car.id
                viewModel.selectedCarName = carDisplayName()
                viewModel.symptomQuery = initialQuery
                await viewModel.startStreamingDiagnosis()

                if let result = viewModel.result, !viewModel.isStreaming {
                    onResult?(result)
                }
            }
        }
    }

    // MARK: - Progress Section

    @ViewBuilder
    private var progressSection: some View {
        VStack(spacing: AKSpacing.sm) {
            // Circular progress indicator
            ZStack {
                Circle()
                    .stroke(Color.akBackgroundSecondary, lineWidth: 8)
                    .frame(width: 80, height: 80)
                Circle()
                    .trim(from: 0, to: viewModel.streamProgress)
                    .stroke(
                        LinearGradient(
                            colors: [.akPrimary, .akConfidenceHigh],
                            startPoint: .leading,
                            endPoint: .trailing
                        ),
                        style: StrokeStyle(lineWidth: 8, lineCap: .round)
                    )
                    .frame(width: 80, height: 80)
                    .rotationEffect(.degrees(-90))
                Text("\(Int(viewModel.streamProgress * 100))%")
                    .font(.system(size: 18, weight: .bold))
                    .foregroundColor(.akTextPrimary)
            }

            Text("Прогресс анализа")
                .font(.akBodySmall)
                .foregroundColor(.akTextSecondary)
        }
    }

    // MARK: - Stage Label

    @ViewBuilder
    private func stageLabel(_ stage: String) -> some View {
        HStack(spacing: AKSpacing.sm) {
            if viewModel.isStreaming {
                ProgressView()
                    .scaleEffect(0.8)
            }
            Text(stage)
                .font(.akBodyMedium)
                .fontWeight(.medium)
                .foregroundColor(.akTextPrimary)
        }
        .padding(.horizontal, AKSpacing.md)
        .padding(.vertical, AKSpacing.sm)
        .background(Color.akPrimary.opacity(0.08))
        .clipShape(RoundedRectangle(cornerRadius: AKRadius.lg))
    }

    // MARK: - Streaming Timeline

    @ViewBuilder
    private var streamingTimeline: some View {
        VStack(spacing: AKSpacing.md) {
            ForEach(Array(viewModel.streamChunks.enumerated()), id: \.offset) { index, chunk in
                TimelineChunk(chunk: chunk, isLast: index == viewModel.streamChunks.count - 1)
            }
        }
    }

    // MARK: - Final Result

    @ViewBuilder
    private func streamingResult(_ result: DiagnosisResult) -> some View {
        VStack(spacing: AKSpacing.md) {
            // Confidence badge
            confidenceBadge(result.confidenceLevel, result.confidence)

            // STC Warning
            if let stcMessage = result.stcWarningMessage {
                stcWarningBanner(stcMessage)
            }

            // Causes
            ForEach(result.causes, id: \.description) { cause in
                causeCard(cause)
            }

            // Confirm button (only for non-confirmed)
            if !result.isConfirmed {
                confirmButton(diagnosisId: result.id)
            }

            Divider()
                .padding(.vertical, AKSpacing.sm)
        }
    }

    // MARK: - Error Banner

    @ViewBuilder
    private func errorBanner(_ error: String) -> some View {
        HStack(spacing: AKSpacing.sm) {
            Image(systemName: "xmark.circle")
                .foregroundColor(.akDanger)
            Text(error)
                .font(.akBodySmall)
                .foregroundColor(.akDanger)
            Spacer()
        }
        .padding(.md)
        .background(Color.akDanger.opacity(0.08))
        .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
    }

    // MARK: - Confidence Badge

    @ViewBuilder
    private func confidenceBadge(_ level: ConfidenceLevel, _ confidence: Double) -> some View {
        HStack(spacing: AKSpacing.sm) {
            Image(systemName: confidenceBadgeIcon(level))
                .foregroundColor(confidenceColor(level))
            Text("Уверенность: \(level.displayText)")
                .font(.akBodyMedium)
                .foregroundColor(.akTextPrimary)
            Spacer()
            Text(String(format: "%.0f%%", confidence * 100))
                .font(.akBodySmall)
                .fontWeight(.semibold)
                .foregroundColor(confidenceColor(level))
        }
        .padding(.horizontal, AKSpacing.md)
        .padding(.vertical, AKSpacing.sm)
        .background(confidenceColor(level).opacity(0.1))
        .clipShape(RoundedRectangle(cornerRadius: AKRadius.lg))
    }

    // MARK: - STC Warning

    @ViewBuilder
    private func stcWarningBanner(_ message: String) -> some View {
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
                Text("\(Int(cause.probability * 100))%")
                    .font(.akBodySmall)
                    .fontWeight(.semibold)
                    .foregroundColor(.akPrimary)
            }

            if let action = cause.recommendedAction {
                Text("Рекомендация: \(action)")
                    .font(.akBodySmall)
                    .foregroundColor(.akTextSecondary)
            }
        }
        .padding(.horizontal, AKSpacing.md)
        .padding(.vertical, AKSpacing.md)
        .background(Color.akBackgroundSecondary)
        .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
    }

    // MARK: - Confirm Button

    @ViewBuilder
    private func confirmButton(diagnosisId: String) -> some View {
        Button(action: {
            Task { await viewModel.confirmDiagnosis(diagnosisId: diagnosisId) }
        }) {
            HStack {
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

    // MARK: - Helpers

    private func confidenceColor(_ level: ConfidenceLevel) -> Color {
        switch level {
        case .high: return .akConfidenceHigh
        case .medium: return .akConfidenceMedium
        case .low: return .akConfidenceLow
        }
    }

    private func confidenceBadgeIcon(_ level: ConfidenceLevel) -> String {
        switch level {
        case .high: return "checkmark.circle.fill"
        case .medium: return "exclamationmark.circle.fill"
        case .low: return "xmark.circle.fill"
        }
    }

    private func carDisplayName() -> String {
        var name = car.make
        if !car.model.isEmpty { name += " \(car.model)" }
        if !car.year.isEmpty { name += " \(car.year)" }
        return name
    }
}

// MARK: - TimelineChunk

struct TimelineChunk: View, Identifiable {
    let id = UUID()
    let chunk: SSEChunk

    var body: some View {
        HStack(alignment: .top, spacing: AKSpacing.md) {
            // Timeline dot
            Circle()
                .fill(chunkColor())
                .frame(width: 12, height: 12)
                .overlay(
                    Circle()
                        .stroke(chunkColor().opacity(0.3), lineWidth: 4)
                )

            // Content
            VStack(alignment: .leading, spacing: AKSpacing.xs) {
                if let stage = chunk.stage {
                    Text(stage)
                        .font(.akBodySmall)
                        .fontWeight(.medium)
                        .foregroundColor(.akTextPrimary)
                }
                if let question = chunk.question {
                    clarifyingQuestion(question, options: chunk.options ?? [])
                }
            }

            Spacer()

            // Progress indicator
            if let progress = chunk.progress {
                Text("\(Int(progress * 100))%")
                    .font(.caption2)
                    .foregroundColor(.akTextSecondary)
            }
        }
    }

    private func chunkColor() -> Color {
        switch chunk.type {
        case .analyzing: return .akPrimary
        case .clarifying: return .akWarning
        case .answer: return .akConfidenceMedium
        case .complete: return .akConfidenceHigh
        }
    }

    @ViewBuilder
    private func clarifyingQuestion(_ question: String, options: [String]) -> some View {
        VStack(alignment: .leading, spacing: AKSpacing.sm) {
            HStack(spacing: AKSpacing.xs) {
                Image(systemName: "questionmark.circle.fill")
                    .font(.caption)
                    .foregroundColor(.akWarning)
                Text(question)
                    .font(.akBodySmall)
                    .foregroundColor(.akTextPrimary)
            }

            if !options.isEmpty {
                HStack(spacing: AKSpacing.sm) {
                    ForEach(options, id: \.self) { option in
                        Text(option)
                            .font(.caption)
                            .padding(.horizontal, AKSpacing.sm)
                            .padding(.vertical, 4)
                            .background(Color.akWarning.opacity(0.15))
                            .foregroundColor(.akWarning)
                            .clipShape(Capsule())
                    }
                }
            }
        }
    }
}

// MARK: - Preview

struct DiagnosisStreamingView_Previews: PreviewProvider {
    static var previews: some View {
        DiagnosisStreamingView(
            car: CarItem(id: "test", make: "Toyota", model: "Camry", year: "2020", vin: nil),
            initialQuery: "Стучит подвеска на кочках, свистит ремень при запуске"
        )
    }
}
