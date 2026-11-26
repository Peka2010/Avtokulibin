//
//  DiagnosisInputView.swift
//  AutoKulibin
//
//  MS-06: Diagnosis Input — symptom description with chip suggestions.
//  User types a problem description (min 10 chars) and submits.
//  Shows common symptom chips for quick selection.
//

import SwiftUI

// MARK: - DiagnosisInputView

struct DiagnosisInputView: View {
    @StateObject private var viewModel = DiagnosisViewModel(
        apiClient: APIClient.shared,
        sseClient: SSEClient.shared
    )
    @Environment(\.dismiss) private var dismiss

    /// Called when the user submits the diagnosis request.
    var onSubmit: ((DiagnosisResult) -> Void)?
    /// Streaming mode: opens SSE streaming UI instead of direct result.
    var useStreaming: Bool

    /// Pre-selected car from garage (passed from DiagnosisStartView).
    var preselectedCar: CarItem?

    init(useStreaming: Bool = true, onSubmit: ((DiagnosisResult) -> Void)? = nil) {
        self.useStreaming = useStreaming
        self.onSubmit = onSubmit
        _viewModel = StateObject(wrappedValue: DiagnosisViewModel(
            apiClient: APIClient.shared,
            sseClient: SSEClient.shared
        ))
    }

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: AKSpacing.lg) {
                    // Selected car info
                    if let car = preselectedCar {
                        selectedCarCard(car)
                    } else if viewModel.selectedCarId != nil {
                        selectedCarCardDisplay(name: viewModel.selectedCarName)
                    }

                    // Symptom description
                    VStack(alignment: .leading, spacing: AKSpacing.sm) {
                        Text("Опишите проблему")
                            .font(.akHeadingSmall)
                            .foregroundColor(.akTextPrimary)

                        Text("Расскажите подробнее о симптомах или неисправности")
                            .font(.akBodySmall)
                            .foregroundColor(.akTextSecondary)

                        TextEditor(text: $viewModel.symptomQuery)
                            .font(.akBodyMedium)
                            .padding(AKSpacing.md)
                            .frame(minHeight: 140)
                            .background(Color.akBackgroundSecondary)
                            .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
                            .overlay(
                                RoundedRectangle(cornerRadius: AKRadius.md)
                                    .stroke(
                                        queryBorder(),
                                        lineWidth: hasCharError ? 2 : 0
                                    )
                            )

                        // Character count
                        HStack {
                            let count = viewModel.symptomQuery.count
                            Text("\(count)/10 мин.")
                                .font(.akBodySmall)
                                .foregroundColor(
                                    count >= 10 ? .akSuccess : .akTextSecondary
                                )
                            Spacer()
                        }

                        // Validation error
                        if let error = viewModel.symptomError {
                            Text(error)
                                .font(.akBodySmall)
                                .foregroundColor(.akDanger)
                        }
                    }

                    // Symptom chips
                    symptomChipsSection

                    // Submit button
                    submitButton
                }
                .padding(.horizontal, AKSpacing.md)
                .padding(.vertical, AKSpacing.lg)
            }
            .navigationTitle("Новая диагностика")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Отмена") { dismiss() }
                }
            }
            .onAppear {
                if let car = preselectedCar {
                    viewModel.selectCar(car)
                }
            }
        }
    }

    // MARK: - Selected Car Card

    @ViewBuilder
    private func selectedCarCard(_ car: CarItem) -> some View {
        HStack(spacing: AKSpacing.md) {
            Image(systemName: "car.fill")
                .font(.title2)
                .foregroundColor(.akPrimary)
                .frame(width: 40, height: 40)
                .background(Color.akPrimary.opacity(0.1))
                .clipShape(Circle())
            VStack(alignment: .leading, spacing: 2) {
                Text(carDisplayName(car))
                    .font(.akBodyMedium)
                    .foregroundColor(.akTextPrimary)
                Text("Выбран")
                    .font(.akBodySmall)
                    .foregroundColor(.akPrimary)
            }
            Spacer()
        }
        .padding(.horizontal, AKSpacing.md)
        .padding(.vertical, AKSpacing.sm)
        .background(Color.akBackgroundSecondary)
        .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
    }

    @ViewBuilder
    private func selectedCarCardDisplay(name: String) -> some View {
        HStack(spacing: AKSpacing.md) {
            Image(systemName: "car.fill")
                .font(.title2)
                .foregroundColor(.akPrimary)
                .frame(width: 40, height: 40)
                .background(Color.akPrimary.opacity(0.1))
                .clipShape(Circle())
            Text(name)
                .font(.akBodyMedium)
                .foregroundColor(.akTextPrimary)
            Spacer()
        }
        .padding(.horizontal, AKSpacing.md)
        .padding(.vertical, AKSpacing.sm)
        .background(Color.akBackgroundSecondary)
        .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
    }

    // MARK: - Symptom Chips

    @ViewBuilder
    private var symptomChipsSection: some View {
        VStack(alignment: .leading, spacing: AKSpacing.sm) {
            Text("Частые симптомы")
                .font(.akHeadingSmall)
                .foregroundColor(.akTextPrimary)
            ScrollView(.horizontal, showsIndicators: false) {
                HStack(spacing: AKSpacing.sm) {
                    ForEach(viewModel.commonSymptoms, id: \.self) { symptom in
                        SymptomChip(
                            text: symptom,
                            isSelected: viewModel.symptomQuery.lowercased().contains(symptom.lowercased()),
                            onTap: {
                                appendSymptom(symptom)
                            }
                        )
                    }
                }
            }
        }
    }

    // MARK: - Submit Button

    @ViewBuilder
    private var submitButton: some View {
        Button(action: submit) {
            HStack {
                if viewModel.hasValidQuery() {
                    Image(systemName: "magnifyingglass")
                }
                Text(useStreaming ? "Начать диагностику" : "Получить результат")
                    .fontWeight(.medium)
            }
            .frame(maxWidth: .infinity)
            .foregroundColor(.white)
            .padding(.vertical, AKSpacing.lg)
            .background(viewModel.hasValidQuery() ? Color.akPrimary : Color.akTextSecondary.opacity(0.3))
            .clipShape(RoundedRectangle(cornerRadius: AKRadius.lg))
        }
        .disabled(!viewModel.hasValidQuery())
    }

    // MARK: - Helpers

    private func queryBorder() -> Color {
        if viewModel.symptomQuery.count < 10 && !viewModel.symptomQuery.isEmpty {
            return .akDanger
        }
        return .clear
    }

    private func hasCharError: Bool {
        !viewModel.symptomQuery.isEmpty && viewModel.symptomQuery.count < 10
    }

    private func appendSymptom(_ symptom: String) {
        let prefix = viewModel.symptomQuery.isEmpty ? "" : ", "
        viewModel.symptomQuery += prefix + symptom
    }

    private func carDisplayName(_ car: CarItem) -> String {
        var name = car.make
        if !car.model.isEmpty { name += " \(car.model)" }
        if !car.year.isEmpty { name += " \(car.year)" }
        return name
    }

    // MARK: - Submit

    private func submit() {
        Task {
            if useStreaming {
                await viewModel.startStreamingDiagnosis()
                if let result = viewModel.result {
                    onSubmit?(result)
                }
            } else {
                do {
                    let result = try await viewModel.createDiagnosis()
                    onSubmit?(result)
                } catch {
                    viewModel.symptomError = error.localizedDescription
                }
            }
        }
    }
}

// MARK: - SymptomChip

struct SymptomChip: View {
    let text: String
    let isSelected: Bool
    let onTap: () -> Void

    var body: some View {
        Button(action: onTap) {
            Text(text)
                .font(.akBodySmall)
                .padding(.horizontal, AKSpacing.md)
                .padding(.vertical, AKSpacing.xs)
                .background(
                    isSelected ? Color.akPrimary : Color.akBackgroundSecondary
                )
                .foregroundColor(isSelected ? .white : .akTextPrimary)
                .clipShape(Capsule())
        }
        .buttonStyle(.plain)
    }
}

// MARK: - Preview

struct DiagnosisInputView_Previews: PreviewProvider {
    static var previews: some View {
        DiagnosisInputView(useStreaming: true)
    }
}
