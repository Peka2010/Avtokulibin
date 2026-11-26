---
spec: garage-ios
version: "1.0.0"
status: approved
owner: iOS Agent
approved_by: Product Owner
approved_date: "2026-11-13"
last_updated: "2026-11-13"
platform: ios
base_spec: "../spec.md"
implementation_status: pending
file_location: "src/mobile/ios/AutoKulibin/Views/"
swiftui_version: "iOS 16+"
navigation_pattern: "NavigationStack"
icon_system: "SF Symbols"
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "iOS platform spec created (pending implementation)"
---

# Garage Screens — iOS Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** iOS (SwiftUI)

---

## Screen Implementation

### Garage Overview (2.1) — iOS Platform

#### SwiftUI View

```swift
import SwiftUI

struct GarageView: View {
    @StateObject private var viewModel: GarageViewModel
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            List {
                // Search section
                Section {
                    HStack {
                        Image(systemName: "magnifyingglass")
                        TextField("Поиск автомобиля...", text: $viewModel.searchQuery)
                            .textFieldStyle(.plain)
                    }
                    .padding(8)
                    .background(Color.gray.opacity(0.1))
                    .cornerRadius(8)
                }

                // Car list
                Section("Результаты") {
                    if viewModel.cars.isEmpty {
                        EmptyStateView(
                            icon: "car.fill",
                            title: "У вас пока нет автомобилей",
                            subtitle: "Добавьте первый автомобиль"
                        ) {
                            viewModel.showAddCar = true
                        }
                    } else {
                        ForEach(viewModel.cars) { car in
                            NavigationLink(destination: CarDetailView(car: car)) {
                                CarCardView(car: car)
                            }
                        }
                        .onDelete(perform: deleteCars)
                    }
                }
            }
            .listStyle(.plain)
            .navigationTitle("Мои автомобили")
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button(action: { viewModel.showAddCar = true }) {
                        Image(systemName: "plus")
                    }
                }
                ToolbarItem(placement: .topBarTrailing) {
                    SupportButton {
                        viewModel.openSupport()
                    }
                }
            }
            .searchable(text: $viewModel.searchQuery, prompt: "Поиск автомобиля...")
            .sheet(isPresented: $viewModel.showAddCar) {
                AddCarView()
            }
        }
    }

    private func deleteCars(at offsets: IndexSet) {
        // Show confirmation, then delete
    }
}

// Car card component
struct CarCardView: View {
    let car: Car
    @Environment(\.colorScheme) private var colorScheme

    var body: some View {
        HStack(alignment: .top, spacing: 12) {
            Image(systemName: "car.fill")
                .font(.title2)
                .foregroundColor(.blue)

            VStack(alignment: .leading, spacing: 4) {
                Text("\(car.make) \(car.model)")
                    .font(.headline)
                Text("\(car.year) · \(car.engine ?? "")")
                    .font(.subheadline)
                    .foregroundColor(.secondary)
                if let plate = car.licensePlate {
                    Text("Гос: \(plate)")
                        .font(.caption)
                        .foregroundColor(.secondary)
                }
                HStack(spacing: 4) {
                    if car.isPrimary {
                        Label("Основная", systemImage: "checkmark.circle.fill")
                            .font(.caption)
                            .foregroundColor(.blue)
                    }
                    if car.diagnosisCount > 0 {
                        Label("\(car.diagnosisCount) диагностики", systemImage: "wrench.and.screwdriver")
                            .font(.caption)
                            .foregroundColor(.secondary)
                    }
                }
            }
        }
        .padding(.vertical, 4)
    }
}
```

#### ViewModel

```swift
import Combine

class GarageViewModel: ObservableObject {
    @Published var state: ViewState = .loading
    @Published var errorMessage: String?
    @Published var cars: [Car] = []
    @Published var searchQuery: String = ""
    @Published var detectedSearchType: SearchType = .mixed
    @Published var showAddCar: Bool = false

    private let carsAPI: CarsAPI
    private var cancellables = Set<AnyCancellable>()

    enum ViewState {
        case loading
        case empty
        case content
        case error(String)
    }

    enum SearchType {
        case brand, model, plate, year, mixed
    }

    init(carsAPI: CarsAPI) {
        self.carsAPI = carsAPI
    }

    func loadCars() async {
        do {
            let data = try await carsAPI.getCarList(query: searchQuery, type: detectedSearchType)
            self.cars = data.cars
            self.state = cars.isEmpty ? .empty : .content
        } catch {
            self.errorMessage = error.localizedDescription
            self.state = .error(error.localizedDescription)
        }
    }

    func deleteCar(_ car: Car) async {
        do {
            try await carsAPI.deleteCar(car.id, newPrimaryId: nil)
            // Refresh list
        } catch {
            self.errorMessage = error.localizedDescription
        }
    }

    func setSearchType(for query: String) {
        // Smart detection: brand, model, plate, year
        if query.matches(regex: "^[0-9А-Я]{1,10}$") {
            detectedSearchType = .plate
        } else if let year = Int(query), (1900...2030) ~= year {
            detectedSearchType = .year
        } else if let brand = Brand.allCases.first(where: { $0.rawValue.lowercased() == query.lowercased() }) {
            detectedSearchType = .brand
        } else {
            detectedSearchType = .model
        }
    }
}
```

### Add Car (2.2) — iOS Platform (Placeholder)

```swift
struct AddCarView: View {
    @StateObject private var viewModel: AddCarViewModel
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            Form {
                // Catalog search
                Section("Каталог поиска") {
                    TextField("Поиск: Toyota Camry 2020", text: $viewModel.searchQuery)
                }

                // Manual entry
                Section("Ввести вручную") {
                    Picker("Марка", selection: $viewModel.selectedMake) {
                        Text("Выберите марку").tag(Make?)
                        ForEach(Make.allCases, id: \.self) { make in
                            Text(make.rawValue).tag(Make?(make))
                        }
                    }

                    Picker("Модель", selection: $viewModel.selectedModel) {
                        Text("Выберите модель").tag(Model?)
                        ForEach(viewModel.models, id: \.self) { model in
                            Text(model.rawValue).tag(Model?(model))
                        }
                    }

                    Picker("Год", selection: $viewModel.selectedYear) {
                        Text("Выберите год").tag(Int?)
                        ForEach(1900...Calendar.current.component(.year, from: Date()), id: \.self) { year in
                            Text("\(year)").tag(Int?(year))
                        }
                    }

                    TextField("VIN (optional)", text: $viewModel.vin)
                        .textInputAutocapitalization(.always)
                        .keyboardType(.alphabet)
                }
            }
            .navigationTitle("Добавьте автомобиль")
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Button("Отмена") { dismiss() }
                }
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button("✓ Done") { viewModel.submit() }
                        .disabled(!viewModel.canSubmit)
                }
            }
        }
    }
}
```

#### Component Mapping

| Shared Spec Element | iOS SwiftUI Component | SF Symbol |
|---------------------|----------------------|-----------|
| Car card | Custom `CarCardView` with `HStack` | `car.fill` |
| Search field | `TextField` + `.searchable()` | `magnifyingglass` |
| Add button | `Button` with `Image(systemName: "plus")` | `plus` |
| Empty state | `EmptyStateView` | `car.fill` / `tray` |
| Picker (manual entry) | `Picker` | `chevron.down` |
| Progress spinner | `ProgressView()` | `spinner` |
| Error alert | `.alert()` | `exclamationmark.circle` |
| Delete confirmation | `.confirmAction()` on list | `trash` |
| Support button | `Button(action: { openSupport() })` | `gearshape` |

#### Navigation

| Action | Navigation Code |
|--------|----------------|
| Garage → Add Car | `.sheet(isPresented: $showAddCar) { AddCarView() }` |
| Car card → Details | `NavigationLink(destination: CarDetailView(car: car))` |
| Car Details → Diagnosis | `NavigationLink(destination: DiagnosisSelectCarView())` |
| Car Details → Delete | `.confirmsDialog(isPresented: $showDeleteAlert)` |
| Pop to root | `dismiss()` |
| Modal presentation | `.sheet(isPresented: $showSupport) { SupportMenuView() }` |

---

## Implementation Checklist

- [ ] SwiftUI View with NavigationStack
- [ ] ViewModel with ObservableObject pattern
- [ ] API client integration (URLSession + Codable)
- [ ] All 4 states: loading, empty, content, error
- [ ] SF Symbols for all icons
- [ ] Accessibility labels + hints
- [ ] Design tokens (colors, spacing, radius)
- [ ] Support button [⚙️] with SF Symbol `gearshape`
- [ ] Safe area handling
- [ ] Dark mode support (ColorScheme)

---

## Test Coverage

| Test File | Tests | Status |
|-----------|-------|:------:|
| `AutoKulibinTests/GarageViewTests.swift` | TBD | ⏳ |
| `AutoKulibinTests/GarageViewModelTests.swift` | TBD | ⏳ |
