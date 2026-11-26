//
//  DiagnosisInputViewWithCar.swift
//  AutoKulibin
//
//  Helper wrapper for DiagnosisInputView with a pre-selected car.
//  Used when navigating from Garage or DiagnosisStartView.
//

import SwiftUI

// MARK: - DiagnosisInputViewWithCar

struct DiagnosisInputViewWithCar: View {
    @StateObject private var viewModel = DiagnosisViewModel(
        apiClient: APIClient.shared,
        sseClient: SSEClient.shared
    )
    @Environment(\.dismiss) private var dismiss

    let car: CarItem
    let useStreaming: Bool
    var onSubmit: ((DiagnosisResult) -> Void)?

    init(car: CarItem, useStreaming: Bool = true, onSubmit: ((DiagnosisResult) -> Void)? = nil) {
        self.car = car
        self.useStreaming = useStreaming
        self.onSubmit = onSubmit
        _viewModel = StateObject(wrappedValue: DiagnosisViewModel(
            apiClient: APIClient.shared,
            sseClient: SSEClient.shared
        ))
    }

    var body: some View {
        DiagnosisInputView(
            useStreaming: useStreaming,
            onSubmit: onSubmit
        )
        .onAppear {
            viewModel.selectCar(car)
        }
    }
}
