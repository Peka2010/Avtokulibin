//
//  AddCarView.swift
//  AutoKulibin
//
//  MS-04: Add/Edit Car screen.
//  Features: dual input — catalog search (make→model→year) + manual form
//  with validation (make, model, year required; VIN optional 17 chars).
//  API: POST /cars
//

import SwiftUI

// MARK: - AddCarView

struct AddCarView: View {
    @StateObject private var viewModel = AddCarViewModel()
    
    /// Mode: .add (default) or .edit(car)
    enum Mode {
        case add
        case edit(CarItem)
    }
    
    let mode: Mode
    /// Called when car is saved successfully
    var onSave: (() -> Void)?
    
    init(mode: Mode = .add, onSave: (() -> Void)? = nil) {
        self.mode = mode
        self.onSave = onSave
    }
    
    var body: some View {
        NavigationView {
            ScrollView {
                VStack(spacing: AKSpacing.lg) {
                    // ── Mode header ──
                    Text(mode == .edit ? "Редактировать автомобиль" : "Добавить автомобиль")
                        .font(.akHeadingMedium)
                        .foregroundColor(.akTextPrimary)
                        .padding(.top, AKSpacing.md)
                    
                    // ── Input mode toggle ──
                    Picker("Тип ввода", selection: $viewModel.inputMode) {
                        Text("Каталог").tag(InputMode.catalog)
                        Text("Ручной ввод").tag(InputMode.manual)
                    }
                    .pickerStyle(.segmented)
                    .padding(.horizontal, AKSpacing.lg)
                    
                    // ── Catalog search flow ──
                    if viewModel.inputMode == .catalog {
                        catalogSection
                    }
                    
                    // ── Manual form ──
                    manualFormSection
                    
                    // ── Submit button ──
                    VStack {
                        Button(action: viewModel.saveCar) {
                            HStack {
                                if viewModel.isLoading {
                                    ProgressView()
                                        .progressViewStyle(.circular)
                                        .tint(.white)
                                }
                                Text(mode == .edit ? "Сохранить" : "Добавить автомобиль")
                                    .font(.akButtonText)
                            }
                            .foregroundColor(.white)
                            .frame(maxWidth: .infinity)
                            .padding(.vertical, AKSpacing.md)
                            .background(viewModel.canSubmit ? Color.akPrimary : Color.akPrimary.opacity(0.4))
                            .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
                        }
                        .disabled(!viewModel.canSubmit || viewModel.isLoading)
                        .padding(.horizontal, AKSpacing.lg)
                        .padding(.bottom, AKSpacing.lg)
                    }
                }
            }
            .navigationTitle(mode == .edit ? "Редактировать" : "Добавить авто")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancel) {
                    Button("Отмена") {
                        // Dismiss
                    }
                }
            }
            .onChange(of: viewModel.formattedMake) { _ in
                viewModel.filterCatalogMakes()
            }
            .onChange(of: viewModel.formattedModel) { _ in
                viewModel.filterCatalogModels()
            }
        }
    }
    
    // MARK: - Catalog Section
    
    private var catalogSection: some View {
        VStack(spacing: AKSpacing.md) {
            // Make search
            VStack(alignment: .leading, spacing: AKSpacing.xs) {
                Text("Марка")
                    .font(.akBodySmall)
                    .foregroundColor(.akTextSecondary)
                
                TextField("Поиск: Toyota", text: $viewModel.formattedMake)
                    .font(.akBodyLarge)
                    .padding(.horizontal, AKSpacing.md)
                    .padding(.vertical, AKSpacing.md)
                    .background(Color.akBackgroundSecondary)
                    .clipShape(RoundedRectangle(cornerRadius: AKRadius.sm))
            }
            
            // Selected make
            if let selectedMake = viewModel.selectedMake {
                VStack(alignment: .leading, spacing: AKSpacing.xs) {
                    Text("Выбрана марка")
                        .font(.akBodySmall)
                        .foregroundColor(.akTextSecondary)
                    
                    HStack {
                        Text(selectedMake.make)
                            .font(.akBodyLarge)
                            .foregroundColor(.akTextPrimary)
                        Spacer()
                        Text("\(selectedMake.models.count) моделей")
                            .font(.akBodySmall)
                            .foregroundColor(.akTextSecondary)
                    }
                    .padding(.horizontal, AKSpacing.md)
                    .padding(.vertical, AKSpacing.md)
                    .background(Color.akPrimaryLight)
                    .clipShape(RoundedRectangle(cornerRadius: AKRadius.sm))
                }
            }
            
            // Model search
            VStack(alignment: .leading, spacing: AKSpacing.xs) {
                Text("Модель")
                    .font(.akBodySmall)
                    .foregroundColor(.akTextSecondary)
                
                TextField("Поиск: Camry", text: $viewModel.formattedModel)
                    .font(.akBodyLarge)
                    .padding(.horizontal, AKSpacing.md)
                    .padding(.vertical, AKSpacing.md)
                    .background(Color.akBackgroundSecondary)
                    .clipShape(RoundedRectangle(cornerRadius: AKRadius.sm))
            }
            
            // Selected model
            if let selectedModel = viewModel.selectedModel {
                VStack(alignment: .leading, spacing: AKSpacing.xs) {
                    Text("Выбрана модель")
                        .font(.akBodySmall)
                        .foregroundColor(.akTextSecondary)
                    
                    Text("\(selectedModel.make) \(selectedModel.model)")
                        .font(.akBodyLarge)
                        .foregroundColor(.akTextPrimary)
                        .padding(.horizontal, AKSpacing.md)
                        .padding(.vertical, AKSpacing.md)
                        .background(Color.akPrimaryLight)
                        .clipShape(RoundedRectangle(cornerRadius: AKRadius.sm))
                }
            }
            
            // Year selection
            VStack(alignment: .leading, spacing: AKSpacing.xs) {
                Text("Год выпуска")
                    .font(.akBodySmall)
                    .foregroundColor(.akTextSecondary)
                
                if let year = viewModel.selectedYear {
                    Text("\(year)")
                        .font(.akBodyLarge)
                        .foregroundColor(.akTextPrimary)
                        .padding(.horizontal, AKSpacing.md)
                        .padding(.vertical, AKSpacing.md)
                        .frame(maxWidth: .infinity, alignment: .leading)
                        .background(Color.akPrimaryLight)
                        .clipShape(RoundedRectangle(cornerRadius: AKRadius.sm))
                } else {
                    // Year picker (scrollable range)
                    ScrollView(.horizontal, showsIndicators: false) {
                        HStack(spacing: AKSpacing.sm) {
                            let currentYear = Calendar.current.component(.year, from: Date())
                            for year in (currentYear - 30)...(currentYear + 1) {
                                Button(action: { viewModel.selectedYear = year }) {
                                    Text("\(year)")
                                        .font(.akBodyMedium)
                                        .foregroundColor(viewModel.selectedYear == year ? .white : .akTextPrimary)
                                        .padding(.horizontal, AKSpacing.md)
                                        .padding(.vertical, AKSpacing.sm)
                                        .background(viewModel.selectedYear == year ? Color.akPrimary : Color.akBackgroundSecondary)
                                        .clipShape(RoundedRectangle(cornerRadius: AKRadius.sm))
                                }
                            }
                        }
                    }
                }
            }
        }
        .padding(.horizontal, AKSpacing.lg)
    }
    
    // MARK: - Manual Form Section
    
    private var manualFormSection: some View {
        VStack(spacing: AKSpacing.md) {
            // Make (required)
            VStack(alignment: .leading, spacing: AKSpacing.xs) {
                Text("Марка *")
                    .font(.akBodySmall)
                    .foregroundColor(.akTextSecondary)
                
                TextField("Toyota", text: $viewModel.make)
                    .font(.akBodyLarge)
                    .padding(.horizontal, AKSpacing.md)
                    .padding(.vertical, AKSpacing.md)
                    .background(Color.akBackgroundSecondary)
                    .clipShape(RoundedRectangle(cornerRadius: AKRadius.sm))
            }
            
            // Model (required)
            VStack(alignment: .leading, spacing: AKSpacing.xs) {
                Text("Модель *")
                    .font(.akBodySmall)
                    .foregroundColor(.akTextSecondary)
                
                TextField("Camry", text: $viewModel.model)
                    .font(.akBodyLarge)
                    .padding(.horizontal, AKSpacing.md)
                    .padding(.vertical, AKSpacing.md)
                    .background(Color.akBackgroundSecondary)
                    .clipShape(RoundedRectangle(cornerRadius: AKRadius.sm))
            }
            
            // Year (required)
            VStack(alignment: .leading, spacing: AKSpacing.xs) {
                Text("Год выпуска *")
                    .font(.akBodySmall)
                    .foregroundColor(.akTextSecondary)
                
                TextField("2019", text: $viewModel.yearText)
                    .font(.akBodyLarge)
                    .keyboardType(.numberPad)
                    .padding(.horizontal, AKSpacing.md)
                    .padding(.vertical, AKSpacing.md)
                    .background(Color.akBackgroundSecondary)
                    .clipShape(RoundedRectangle(cornerRadius: AKRadius.sm))
            }
            
            // VIN (optional)
            VStack(alignment: .leading, spacing: AKSpacing.xs) {
                HStack {
                    Text("VIN")
                        .font(.akBodySmall)
                        .foregroundColor(.akTextSecondary)
                    Text("(необязательно)")
                        .font(.akBodySmall)
                        .foregroundColor(.akTextSecondary.opacity(0.7))
                }
                
                TextField("JT2...X47", text: $viewModel.vin)
                    .font(.akBodyLarge)
                    .textInputAutocapitalization(.characters)
                    .padding(.horizontal, AKSpacing.md)
                    .padding(.vertical, AKSpacing.md)
                    .background(Color.akBackgroundSecondary)
                    .clipShape(RoundedRectangle(cornerRadius: AKRadius.sm))
                
                if !viewModel.vin.isEmpty && viewModel.vin.count != 17 {
                    Text("VIN должен содержать 17 символов")
                        .font(.akBodySmall)
                        .foregroundColor(.akDanger)
                }
            }
        }
        .padding(.horizontal, AKSpacing.lg)
    }
}

// MARK: - Input Mode Enum

extension AddCarView {
    enum InputMode: String, CaseIterable {
        case catalog = "Каталог"
        case manual = "Ручной ввод"
    }
}

// MARK: - AddCarViewModel

@MainActor
class AddCarViewModel: ObservableObject {
    // ── Input mode ──
    @Published var inputMode: AddCarView.InputMode = .catalog
    
    // ── Manual form fields ──
    @Published var make: String = ""
    @Published var model: String = ""
    @Published var yearText: String = ""
    @Published var vin: String = ""
    
    // ── Catalog search fields ──
    @Published var formattedMake: String = ""
    @Published var formattedModel: String = ""
    @Published var selectedMake: CarCatalogEntry? = nil
    @Published var selectedModel: CarCatalogEntry? = nil
    @Published var selectedYear: Int? = nil
    
    // ── State ──
    @Published var isLoading: Bool = false
    
    /// Catalog entries (mock data for now)
    @Published var catalogMakes: [CarCatalogEntry] = []
    @Published var catalogModels: [CarCatalogEntry] = []
    
    var canSubmit: Bool {
        let manualValid = !make.isEmpty && !model.isEmpty && !yearText.isEmpty && isValidYear
        let catalogValid = selectedMake != nil && selectedModel != nil && selectedYear != nil
        return (inputMode == .catalog ? catalogValid : manualValid)
    }
    
    private var isValidYear: Bool {
        guard let year = Int(yearText), year >= 1950, year <= 2030 else {
            return false
        }
        return true
    }
    
    // MARK: - Catalog filtering
    
    func filterCatalogMakes() {
        let query = formattedMake.lowercased()
        if query.isEmpty {
            catalogMakes = []
            return
        }
        // Mock catalog data — replace with API call
        let allMakes = [
            CarCatalogEntry(make: "Toyota", model: "Camry", year: 2019, bodyTypes: ["sedan"]),
            CarCatalogEntry(make: "Toyota", model: "RAV4", year: 2021, bodyTypes: ["suv"]),
            CarCatalogEntry(make: "Honda", model: "CR-V", year: 2020, bodyTypes: ["suv"]),
            CarCatalogEntry(make: "Honda", model: "Civic", year: 2019, bodyTypes: ["sedan"]),
            CarCatalogEntry(make: "Hyundai", model: "Solaris", year: 2018, bodyTypes: ["sedan"]),
            CarCatalogEntry(make: "Kia", model: "Rio", year: 2021, bodyTypes: ["sedan"]),
        ]
        catalogMakes = allMakes.filter { $0.make.lowercased().contains(query) }
    }
    
    func filterCatalogModels() {
        let query = formattedModel.lowercased()
        if query.isEmpty {
            catalogModels = []
            return
        }
        catalogModels = catalogMakes.filter { $0.model.lowercased().contains(query) }
    }
    
    // MARK: - Actions
    
    func saveCar() {
        guard canSubmit else { return }
        
        isLoading = true
        
        // Determine the actual values based on input mode
        var finalMake: String
        var finalModel: String
        var finalYear: Int
        
        if inputMode == .catalog {
            guard let make = selectedMake?.make,
                  let model = selectedModel?.model,
                  let year = selectedYear else {
                isLoading = false
                return
            }
            finalMake = make
            finalModel = model
            finalYear = year
        } else {
            finalMake = make
            finalModel = model
            guard let year = Int(yearText), year >= 1950, year <= 2030 else {
                isLoading = false
                return
            }
            finalYear = year
        }
        
        Task {
            do {
                let request = CarCreateRequest(
                    make: finalMake,
                    model: finalModel,
                    year: finalYear,
                    vin: vin.isEmpty ? nil : vin.uppercased()
                )
                
                _ = try await APIClient.shared.request(
                    "/api/v1/cars",
                    method: "POST",
                    body: request
                )
                
                isLoading = false
                onSave?()
            } catch {
                isLoading = false
                // Show error
            }
        }
    }
}

// MARK: - Catalog Data Models

struct CarCatalogEntry: Identifiable {
    let id = UUID()
    let make: String
    let model: String
    let year: Int
    let bodyTypes: [String]
}
