---
spec: parts-ios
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

# Parts Screens — iOS Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** iOS (SwiftUI)

---

## Screen Implementation

### Parts List (4.1) — iOS Platform

```swift
import SwiftUI

struct PartsListView: View {
    @StateObject private var viewModel: PartsListViewModel
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            List {
                // Filters section
                if viewModel.hasActiveFilters {
                    Section {
                        ScrollView(.horizontal, showsIndicators: false) {
                            HStack(spacing: 8) {
                                ForEach(viewModel.activeFilters, id: \.self) { filter in
                                    FilterChipView(filter: filter)
                                }
                            }
                        }
                    }
                }

                // Results count
                Section {
                    Text("\(viewModel.parts.count) results")
                        .font(.caption)
                        .foregroundColor(.secondary)
                }

                // Parts list
                Section {
                    ForEach(viewModel.parts) { part in
                        NavigationLink(destination: PartDetailView(part: part)) {
                            PartCardView(part: part)
                        }
                    }
                }
            }
            .listStyle(.plain)
            .navigationTitle("Parts Selection")
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Menu {
                        Button("Share") { viewModel.shareParts() }
                        Button("Save") { viewModel.saveParts() }
                    } label: {
                        Image(systemName: "square.and.arrow.up")
                    }
                }
                ToolbarItem(placement: .topBarTrailing) {
                    SupportButton {
                        viewModel.openSupport()
                    }
                }
            }
        }
    }
}

// Part card component
struct PartCardView: View {
    let part: Part
    @Environment(\.colorScheme) private var colorScheme

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack {
                Image(systemName: "wrench")
                    .foregroundColor(.orange)
                VStack(alignment: .leading) {
                    Text(part.name)
                        .font(.headline)
                    Text("Art: \(part.article)")
                        .font(.caption)
                        .foregroundColor(.secondary)
                }
            }

            // Compatibility bar
            VStack(alignment: .leading, spacing: 4) {
                Text("Compatibility: \(Int(part.compatibility * 100))%")
                    .font(.caption)
                ProgressView(value: part.compatibility)
                    .tint(part.compatibility >= 0.8 ? .green : part.compatibility >= 0.6 ? .yellow : .red)
            }

            HStack {
                Text("from \(part.priceFormatted)")
                    .font(.headline)
                    .foregroundColor(.green)

                Spacer()

                HStack(spacing: 12) {
                    Button("Compare") { /* action */ }
                        .font(.caption)
                    Button("Details") { /* action */ }
                        .font(.caption)
                        .foregroundColor(.blue)
                }
            }
        }
        .padding(.vertical, 4)
    }
}

// Filter chip
struct FilterChipView: View {
    let filter: String

    var body: some View {
        HStack(spacing: 4) {
            Text(filter)
            Image(systemName: "xmark")
        }
        .font(.caption)
        .padding(.horizontal, 8)
        .padding(.vertical, 4)
        .background(Color.blue.opacity(0.1))
        .foregroundColor(.blue)
        .cornerRadius(16)
    }
}
```

### Part Details + Analogs (4.2) — iOS Platform

```swift
struct PartDetailView: View {
    @StateObject private var viewModel: PartDetailViewModel
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 16) {
                    // Part image
                    if let imageUrl = viewModel.part.images.first {
                        AsyncImage(url: URL(string: imageUrl)) { image in
                            image.resizable()
                        } placeholder: {
                            ProgressView()
                        }
                        .frame(height: 200)
                        .aspectRatio(16/9, contentMode: .fit)
                        .cornerRadius(8)
                    }

                    // Part info
                    VStack(alignment: .leading, spacing: 12) {
                        Text(viewModel.part.name)
                            .font(.title2)
                            .fontWeight(.bold)

                        Text("Art: \(viewModel.part.article)")
                            .font(.subheadline)
                            .foregroundColor(.secondary)

                        DetailRow(label: "Manufacturer", value: "\(viewModel.part.manufacturer) (\(viewModel.part.country))")
                        DetailRow(label: "Compatibility", value: "\(Int(viewModel.part.compatibility * 100))%") {
                            ProgressView(value: viewModel.part.compatibility)
                                .tint(viewModel.part.compatibility >= 0.8 ? .green : .yellow)
                        }
                        DetailRow(label: "Price", value: viewModel.part.priceFormatted)
                        DetailRow(label: "In Stock", value: viewModel.part.inStock ? "✅ Yes" : "❌ No")
                        DetailRow(label: "Rating", value: "⭐\(viewModel.part.rating)")
                    }

                    Divider()

                    // Analogs section
                    if !viewModel.analogs.isEmpty {
                        Section {
                            Text("ANALOGS (\(viewModel.analogs.count) items)")
                                .font(.headline)
                                .padding(.bottom, 8)

                            ForEach(viewModel.analogs) { analog in
                                AnalogCardView(analog: analog, isSelected: viewModel.selectedAnalog == analog) {
                                    viewModel.selectAnalog(analog)
                                }
                            }
                        }
                    }

                    // Add to collection button
                    Button(action: { viewModel.addToCollection() }) {
                        if viewModel.isAdding {
                            ProgressView()
                                .progressViewStyle(.circular)
                        } else {
                            Text("Add to Collection")
                        }
                    }
                    .buttonStyle(.borderedProminent)
                    .controlSize(.large)
                    .disabled(viewModel.isAdding)
                }
                .padding()
            }
            .navigationTitle("Part Details")
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    Button(action: { dismiss() }) {
                        Image(systemName: "chevron.left")
                    }
                }
                ToolbarItem(placement: .topBarTrailing) {
                    SupportButton {
                        viewModel.openSupport()
                    }
                }
            }
            .alert("Error", isPresented: $viewModel.showError) {
                Button("OK") { }
            } message: {
                Text(viewModel.errorMessage ?? "Unknown error")
            }
        }
    }
}

// Analog card
struct AnalogCardView: View {
    let analog: Analog
    let isSelected: Bool
    let onSelect: () -> Void

    var body: some View {
        Button(action: onSelect) {
            HStack {
                Image(systemName: isSelected ? "checkmark.circle.fill" : "circle")
                    .foregroundColor(isSelected ? .green : .gray)

                VStack(alignment: .leading) {
                    Text("\(analog.article) · \(analog.priceFormatted)")
                        .font(.headline)
                    Text("Compatibility: \(Int(analog.compatibility * 100))%")
                        .font(.caption)
                        .foregroundColor(.secondary)
                }

                Spacer()
            }
            .padding(.vertical, 8)
        }
        .background(isSelected ? Color.green.opacity(0.1) : Color.clear)
        .cornerRadius(8)
    }
}
```

### Collection View / Cart (4.3) — iOS Platform

```swift
struct CollectionView: View {
    @StateObject private var viewModel: CollectionViewModel
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 16) {
                    // Car context
                    if let car = viewModel.car {
                        CarContextCard(car: car)
                    }

                    // Total
                    Text("Total: \(viewModel.totalPriceFormatted)")
                        .font(.title)
                        .fontWeight(.bold)
                        .frame(maxWidth: .infinity)
                        .padding()
                        .background(Color.gray.opacity(0.05))
                        .cornerRadius(8)

                    // Items list
                    if viewModel.items.isEmpty {
                        EmptyStateView(
                            icon: "cart",
                            title: "No parts selected",
                            subtitle: "Start selection to add parts"
                        ) {
                            viewModel.startSelection()
                        }
                    } else {
                        ForEach(viewModel.items) { item in
                            CollectionItemRow(item: item) { newItemId, newQty in
                                viewModel.updateQty(itemID: newItemId, qty: newQty)
                            }
                        }
                    }

                    // Footer total
                    Text("Total: \(viewModel.totalPriceFormatted)")
                        .font(.headline)
                        .frame(maxWidth: .infinity)
                        .padding()
                        .background(Color.gray.opacity(0.05))
                        .cornerRadius(8)

                    // Save button
                    Button(action: { viewModel.saveCollection() }) {
                        Text("💾 Save as Collection")
                    }
                    .buttonStyle(.borderedProminent)
                    .controlSize(.large)

                    // Continue selection
                    Button(action: { viewModel.continueSelection() }) {
                        Text("🔄 Continue Parts Selection")
                    }
                    .buttonStyle(.bordered)
                    .controlSize(.large)
                }
                .padding()
            }
            .navigationTitle("Parts Collection")
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    Button(action: { dismiss() }) {
                        Image(systemName: "chevron.left")
                    }
                }
                ToolbarItem(placement: .topBarTrailing) {
                    Menu {
                        Button("Share") { /* share */ }
                    } label: {
                        Image(systemName: "square.and.arrow.up")
                    }
                }
                ToolbarItem(placement: .topBarTrailing) {
                    SupportButton {
                        viewModel.openSupport()
                    }
                }
            }
            .task {
                await viewModel.loadCartItems()
            }
        }
    }
}

// Collection item row
struct CollectionItemRow: View {
    let item: CartItem
    let onQtyUpdate: (String, Int) -> Void

    var body: some View {
        HStack(spacing: 12) {
            Image(systemName: "wrench")
                .foregroundColor(.orange)
                .font(.title2)

            VStack(alignment: .leading, spacing: 4) {
                Text(item.name)
                    .font(.headline)
                Text("Art: \(item.article) · \(item.priceFormatted)")
                    .font(.subheadline)
                    .foregroundColor(.secondary)
                ProgressView(value: item.compatibility)
                    .tint(item.compatibility >= 0.8 ? .green : .yellow)
                    .scaleEffect(x: 1, y: 0.5, anchor: .leading)
            }

            Spacer()

            HStack(spacing: 8) {
                SupportButton(isSmall: true) {
                    /* card support */
                }
                Button(action: { onQtyUpdate(item.id, max(1, item.qty - 1)) }) {
                    Text("−")
                        .font(.title2)
                        .fontWeight(.bold)
                        .frame(width: 32, height: 32)
                        .background(Color.gray.opacity(0.1))
                        .clipShape(Circle())
                }
                .disabled(item.updatingQty)
                Text("\(item.qty)")
                    .font(.headline)
                    .frame(width: 24)
                Button(action: { onQtyUpdate(item.id, item.qty + 1) }) {
                    Text("+")
                        .font(.title2)
                        .fontWeight(.bold)
                        .frame(width: 32, height: 32)
                        .background(Color.gray.opacity(0.1))
                        .clipShape(Circle())
                }
                .disabled(item.updatingQty)
            }
        }
        .padding()
        .background(Color.gray.opacity(0.05))
        .cornerRadius(8)
    }
}
```

### Save Collection (4.4) — iOS Platform

```swift
struct SaveCollectionView: View {
    @StateObject private var viewModel: SaveCollectionViewModel
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            Form {
                // Collection name
                Section {
                    TextField("Collection name", text: $viewModel.name)
                        .onChange(of: viewModel.name) { _, _ in
                            viewModel.validateName()
                        }
                    if viewModel.hasNameError {
                        Text(viewModel.nameError)
                            .font(.caption)
                            .foregroundColor(.red)
                    }
                } header: {
                    Text("Collection name")
                } footer: {
                    Text("Auto-proposed name shown above")
                }

                // Car selection
                Section {
                    HStack {
                        Text(viewModel.selectedCarName)
                        Spacer()
                        Button("Change") { viewModel.showCarPicker = true }
                    }
                } header: {
                    Text("Car")
                }

                // Contents (readonly)
                Section("Collection contents") {
                    ForEach(viewModel.items) { item in
                        HStack {
                            Image(systemName: "checkmark.circle.fill")
                                .foregroundColor(.green)
                            Text("\(item.name) (x\(item.qty))")
                            Spacer()
                            Text(item.priceFormatted)
                            Text("· \(item.lineTotalFormatted)")
                                .foregroundColor(.secondary)
                        }
                    }
                }

                // Total
                Section {
                    HStack {
                        Text("Total:")
                        Spacer()
                        Text(viewModel.totalPriceFormatted)
                            .fontWeight(.bold)
                    }
                }
            }
            .navigationTitle("Save Collection")
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Button("Cancel") { dismiss() }
                }
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button("Save Collection") {
                        if viewModel.isValid {
                            viewModel.save()
                        }
                    }
                    .disabled(!viewModel.isValid)
                }
            }
            .sheet(isPresented: $viewModel.showCarPicker) {
                // Car picker sheet
            }
        }
    }
}
```

#### ViewModel

```swift
import Combine

class PartsListViewModel: ObservableObject {
    @Published var state: ViewState = .loading
    @Published var parts: [Part] = []
    @Published var activeFilters: [String] = []
    @Published var hasActiveFilters: Bool = false

    private let partsAPI: PartsAPI
    private var cancellables = Set<AnyCancellable>()

    enum ViewState {
        case loading, empty, content, error(String)
    }

    init(partsAPI: PartsAPI) {
        self.partsAPI = partsAPI
    }

    func loadParts(diagnosisId: String) async {
        do {
            let data = try await partsAPI.searchParts(diagnosisId: diagnosisId, filters: [:])
            self.parts = data.parts
            self.state = parts.isEmpty ? .empty : .content
        } catch {
            self.state = .error(error.localizedDescription)
        }
    }
}

class CollectionViewModel: ObservableObject {
    @Published var state: ViewState = .loading
    @Published var items: [CartItem] = []
    @Published var car: Car?
    @Published var totalPrice: Decimal = 0

    private let cartsAPI: CartsAPI
    private let collectionsAPI: CollectionsAPI
    private var cancellables = Set<AnyCancellable>()

    enum ViewState {
        case loading, empty, content, saving, error(String)
    }

    init(cartsAPI: CartsAPI, collectionsAPI: CollectionsAPI) {
        self.cartsAPI = cartsAPI
        self.collectionsAPI = collectionsAPI
    }

    func loadCartItems() async {
        do {
            let data = try await cartsAPI.getCartItems()
            self.items = data.items
            self.totalPrice = data.totalPrice
            self.state = items.isEmpty ? .empty : .content
        } catch {
            self.state = .error(error.localizedDescription)
        }
    }

    func saveCollection() {
        state = .saving
        Task {
            do {
                _ = try await collectionsAPI.createCollection(
                    name: generateAutoName(),
                    carId: car?.id ?? "",
                    items: items.map { $0.toCollectionItem() }
                )
                // Navigate to collections overview
            } catch {
                state = .error(error.localizedDescription)
            }
        }
    }

    private func generateAutoName() -> String {
        let formatter = DateFormatter()
        formatter.dateFormat = "dd.MM"
        let dateStr = formatter.string(from: Date())
        let carName = car?.displayName ?? "Unknown"
        return "[\(dateStr)] Brakes — \(carName)"
    }
}
```

#### Component Mapping

| Shared Spec Element | iOS SwiftUI Component | SF Symbol |
|---------------------|----------------------|-----------|
| Part card | Custom `PartCardView` with `ProgressView` | `wrench` |
| Compatibility bar | `ProgressView(value:)` | — |
| Filter chips | Custom `FilterChipView` | `xmark` |
| Part image | `AsyncImage` | — |
| Analog card | Custom `AnalogCardView` | `checkmark.circle.fill` |
| Collection item | Custom `CollectionItemRow` | `wrench` |
| Quantity buttons | `Button` in `Circle()` | — |
| Empty state | `EmptyStateView` | `cart` |
| Save modal | `.sheet()` with form | — |
| Support button | `Button(action: { openSupport() })` | `gearshape` |

#### Navigation

| Action | Navigation Code |
|--------|----------------|
| Diagnosis → Parts | `NavigationLink(destination: PartsListView())` |
| Parts → Details | `NavigationLink(destination: PartDetailView(part: part))` |
| Parts → Collection | After adding items → `CollectionView` |
| Collection → Save | `.sheet(isPresented: $showSave) { SaveCollectionView() }` |
| Save → Collections | After save success → dismiss to `CollectionsListView` |
| Continue selection | `dismiss()` → back to PartsList |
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
| `AutoKulibinTests/PartsListViewTests.swift` | TBD | ⏳ |
| `AutoKulibinTests/PartDetailViewTests.swift` | TBD | ⏳ |
| `AutoKulibinTests/CollectionViewTests.swift` | TBD | ⏳ |
| `AutoKulibinTests/SaveCollectionViewTests.swift` | TBD | ⏳ |
