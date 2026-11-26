---
spec: collections-ios
version: "1.0.0"
status: approved
owner: iOS Agent
approved_by: Product Owner
approved_date: "2026-11-13"
last_updated: "2026-11-13"
platform: ios
base_spec: "../spec.md"
implementation_status: pending
file_location: "src/mobile/ios/AutoKulibin/Views/Collections/"
swiftui_version: "iOS 16+"
navigation_pattern: "NavigationStack"
icon_system: "SF Symbols"
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "iOS platform spec created (pending implementation)"
---

# Collections Screens — iOS Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** iOS (SwiftUI)

---

## Screen Implementation

### Collections List (5.1) — iOS Platform

#### SwiftUI View

```swift
import SwiftUI

struct CollectionsListView: View {
    @StateObject private var viewModel: CollectionsListViewModel
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            List {
                if viewModel.collections.isEmpty {
                    Section {
                        VStack(spacing: 16) {
                            Text("У вас пока нет подборок.")
                            Button("Создать новую подборку") {
                                viewModel.navigateToCreate()
                            }
                            .buttonStyle(.borderedProminent)
                        }
                        .frame(maxWidth: .infinity)
                        .padding()
                    }
                } else {
                    ForEach(viewModel.collections) { collection in
                        CollectionRowView(collection: collection)
                            .onTapGesture {
                                viewModel.openCollection(collection)
                            }
                            .swipeActions(edge: .trailing) {
                                Button(role: .destructive) {
                                    viewModel.deleteCollection(collection.id)
                                } label: {
                                    Label("Delete", systemImage: "trash")
                                }
                            }
                    }
                }
            }
            .listStyle(.plain)
            .navigationTitle("Мои подборки")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button(action: { viewModel.navigateToCreate() }) {
                        Text("New")
                            .fontWeight(.semibold)
                    }
                }
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button(action: { viewModel.openSupport() }) {
                        Image(systemName: "gearshape")
                    }
                }
            }
            .refreshable {
                await viewModel.loadCollections()
            }
            .alert("Подборка удалена", isPresented: $viewModel.showUndoAlert) {
                Button("Undo") {
                    viewModel.undoDelete()
                }
                Button("OK", role: .cancel) { }
            } message: {
                Text("Undo available for 5 seconds")
            }
        }
    }
}

struct CollectionRowView: View {
    let collection: CollectionItem

    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(collection.name)
                .font(.headline)
            Text("\(collection.itemsCount) запчастей · \(collection.timeAgo)")
                .font(.subheadline)
                .foregroundColor(.secondary)
        }
        .padding(.vertical, 4)
    }
}
```

#### ViewModel

```swift
class CollectionsListViewModel: ObservableObject {
    @Published var collections: [CollectionItem] = []
    @Published var showUndoAlert: Bool = false
    @Published var deletedCollectionId: String?
    @Published var undoTimer: Timer?
    @Published var undoSeconds: Int = 5

    private let collectionsApi: CollectionsAPI

    init(collectionsApi: CollectionsAPI) {
        self.collectionsApi = collectionsApi
        loadCollections()
    }

    func loadCollections() {
        Task {
            do {
                let response = try await collectionsApi.getCollections()
                self.collections = response.collections
            } catch {
                // Handle error
            }
        }
    }

    func openCollection(_ collection: CollectionItem) {
        // Navigate to CollectionDetailView
    }

    func navigateToCreate() {
        // Navigate to CreateCollectionView
    }

    func deleteCollection(_ id: String) {
        Task {
            do {
                _ = try await collectionsApi.deleteCollection(id)
                collections.removeAll { $0.id == id }
                deletedCollectionId = id
                showUndoAlert = true
                startUndoTimer()
            } catch {
                // Show error alert
            }
        }
    }

    func undoDelete() {
        guard let id = deletedCollectionId else { return }
        Task {
            do {
                _ = try await collectionsApi.restoreCollection(id)
                loadCollections()
            } catch {
                // Show error
            }
            stopUndoTimer()
        }
    }

    private func startUndoTimer() {
        undoSeconds = 5
        undoTimer = Timer.scheduledTimer(withTimeInterval: 1, repeats: true) { [weak self] _ in
            guard let self else { return }
            undoSeconds -= 1
            if undoSeconds <= 0 {
                stopUndoTimer()
                showUndoAlert = false
            }
        }
    }

    private func stopUndoTimer() {
        undoTimer?.invalidate()
        undoTimer = nil
    }

    func openSupport() {
        // Open support menu
    }
}

struct CollectionItem: Identifiable {
    let id: String
    let name: String
    let itemsCount: Int
    let totalPrice: Double
    let createdAt: Date
    let carName: String
    let isFromDiagnosis: Bool

    var timeAgo: String {
        let formatter = RelativeDateTimeFormatter()
        formatter.unitsStyle = .short
        return formatter.string(for: createdAt)
    }
}
```

---

### Create Collection (5.2) — iOS Platform

#### SwiftUI View

```swift
import SwiftUI

struct CreateCollectionView: View {
    @StateObject private var viewModel: CreateCollectionViewModel
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            Form {
                // Name
                Section("Название:") {
                    TextField("Тормоза — Camry 2020", text: $viewModel.name)
                        .onChange(of: viewModel.name) { _, newValue in
                            viewModel.validateName()
                        }
                }

                // Car
                Section("Автомобиль:") {
                    HStack {
                        Text(viewModel.selectedCarName)
                        Spacer()
                        Button("Изменить") {
                            viewModel.showCarPicker = true
                        }
                    }
                }

                // Parts from diagnosis
                Section("Запчасти из диагностики:") {
                    ForEach(viewModel.diagnosisParts) { part in
                        Toggle(isOn: Binding(
                            get: { viewModel.selectedPartIds.contains(part.id) },
                            set: { isSelected in
                                if isSelected {
                                    viewModel.selectedPartIds.insert(part.id)
                                } else {
                                    viewModel.selectedPartIds.remove(part.id)
                                }
                            }
                        )) {
                            Text(part.name)
                        }
                    }
                }

                // Add parts manually
                Section {
                    Button("Добавить запчасти вручную") {
                        viewModel.navigateToParts()
                    }
                }
            }
            .navigationTitle("Новая подборка")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Button("← Back") {
                        dismiss()
                    }
                }
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button(action: { viewModel.saveCollection() }) {
                        Text("Сохранить")
                            .fontWeight(.semibold)
                            .opacity(viewModel.isValid ? 1.0 : 0.5)
                    }
                    .disabled(!viewModel.isValid || viewModel.isSaving)
                }
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button(action: { viewModel.openSupport() }) {
                        Image(systemName: "gearshape")
                    }
                }
            }
            .sheet(isPresented: $viewModel.showCarPicker) {
                // Car picker sheet
            }
            .alert("Ошибка", isPresented: $viewModel.showError) {
                Button("OK") { }
            } message: {
                Text(viewModel.errorMessage)
            }
            .alert("Дубликат названия", isPresented: $viewModel.showDuplicateAlert) {
                Button("OK") { }
            } message: {
                Text("Подборка с таким именем уже существует")
            }
        }
    }
}
```

#### ViewModel

```swift
class CreateCollectionViewModel: ObservableObject {
    @Published var name: String = ""
    @Published var selectedCarName: String = "Toyota Camry 2020"
    @Published var selectedCarId: String = ""
    @Published var diagnosisParts: [PartItem] = []
    @Published var selectedPartIds: Set<String> = []
    @Published var isSaving: Bool = false
    @Published var showError: Bool = false
    @Published var errorMessage: String = ""
    @Published var showDuplicateAlert: Bool = false
    @Published var showCarPicker: Bool = false

    private let collectionsApi: CollectionsAPI
    private var nameValidationTimer: Timer?

    var isValid: Bool {
        !name.isEmpty && name.count >= 3 && !selectedCarId.isEmpty && !selectedPartIds.isEmpty
    }

    init(collectionsApi: CollectionsAPI) {
        self.collectionsApi = collectionsApi
        // Auto-suggest name
        self.name = "[\(Self.dateFormat(Date()))] Тормоза — Camry 2020"
    }

    static func dateFormat(_ date: Date) -> String {
        let formatter = DateFormatter()
        formatter.dateFormat = "dd.MM"
        return formatter.string(from: date)
    }

    func validateName() {
        Task {
            do {
                let result = try await collectionsApi.checkDuplicateName(name)
                if result.exists {
                    showDuplicateAlert = true
                }
            } catch {
                // Ignore
            }
        }
    }

    func saveCollection() {
        guard isValid else { return }
        isSaving = true

        let items = diagnosisParts.filter { part in
            selectedPartIds.contains(part.id)
        }.map { part in
            CollectionItemRequest(partId: part.id, qty: 1)
        }

        Task {
            do {
                _ = try await collectionsApi.createCollection(name, selectedCarId, items)
                isSaving = false
                dismiss()
                // Navigate to collections list
            } catch {
                errorMessage = error.localizedDescription
                showError = true
                isSaving = false
            }
        }
    }

    func navigateToParts() {
        // Navigate to parts search
    }

    func openSupport() {
        // Open support menu
    }
}

struct PartItem: Identifiable {
    let id: String
    let name: String
}

struct CollectionItemRequest: Encodable {
    let partId: String
    let qty: Int
}
```

---

### Collection Details (5.4 / S-41) — iOS Platform

#### SwiftUI View

```swift
import SwiftUI

struct CollectionDetailView: View {
    @StateObject private var viewModel: CollectionDetailViewModel
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 16) {
                    // Title (editable in edit mode)
                    if viewModel.isEditing {
                        TextField("Название", text: $viewModel.editName)
                            .font(.title2)
                            .fontWeight(.bold)
                        HStack {
                            Button("Сохранить") {
                                viewModel.saveName()
                            }
                            .fontWeight(.semibold)
                            Spacer()
                            Button("Отмена") {
                                viewModel.cancelEdit()
                            }
                            .foregroundColor(.secondary)
                        }
                    } else {
                        Text(viewModel.collection.name)
                            .font(.title2)
                            .fontWeight(.bold)
                    }

                    // Meta
                    Text("Создана: \(viewModel.collection.createdAtFormatted) · \(viewModel.collection.itemsCount) запчастей")
                        .font(.subheadline)
                        .foregroundColor(.secondary)
                    Text("Автомобиль: \(viewModel.collection.carName)")
                        .font(.subheadline)

                    // Total
                    HStack {
                        Text("Итого:")
                            .fontWeight(.semibold)
                        Spacer()
                        Text(viewModel.collection.totalPriceFormatted)
                            .fontWeight(.bold)
                    }
                    .padding()
                    .background(Color(.systemGray6))
                    .cornerRadius(8)

                    // Items
                    ForEach(viewModel.items) { item in
                        CollectionItemCard(item: item)
                    }

                    Spacer()
                }
                .padding()
            }
            .navigationTitle("")
            .navigationBarHidden(true)
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Button("← Back") { dismiss() }
                }
                ToolbarItem(placement: .navigationBarTrailing) {
                    if !viewModel.isEditing {
                        Button("Edit") { viewModel.startEditing() }
                    }
                }
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button(action: { viewModel.openSupport() }) {
                        Image(systemName: "gearshape")
                    }
                }
            }
        }
    }
}

struct CollectionItemCard: View {
    let item: CollectionItemDetail

    var body: some View {
        HStack(spacing: 12) {
            VStack(alignment: .leading, spacing: 4) {
                Text("🚗 \(item.name)")
                    .font(.headline)
                Text("Арт: \(item.article) · \(item.priceFormatted) · x\(item.qty)")
                    .font(.subheadline)
                    .foregroundColor(.secondary)
                // Compatibility bar
                ZStack(alignment: .leading) {
                    Rectangle()
                        .fill(Color.gray.opacity(0.2))
                        .frame(height: 6)
                        .cornerRadius(3)
                    Rectangle()
                        .fill(Color.blue)
                        .frame(width: CGFloat(item.compatibility) * 200, height: 6)
                        .cornerRadius(3)
                }
                Text("Совместимость: \(Int(item.compatibility * 100))%")
                    .font(.caption)
                    .foregroundColor(.secondary)
            }
            Spacer()
            Button("Убрать") {
                viewModel.removeItem(item.id)
            }
            .foregroundColor(.red)
            .font(.subheadline)
        }
        .padding()
        .background(Color(.systemBackground))
        .cornerRadius(8)
        .shadow(radius: 1)
    }
}
```

#### ViewModel

```swift
class CollectionDetailViewModel: ObservableObject {
    @Published var collection: CollectionDetail
    @Published var items: [CollectionItemDetail] = []
    @Published var isEditing: Bool = false
    @Published var editName: String = ""
    @Published var showError: Bool = false
    @Published var errorMessage: String = ""

    private let collectionsApi: CollectionsAPI

    init(collectionsApi: CollectionsAPI, collectionId: String) {
        self.collectionsApi = collectionsApi
        self.collection = CollectionDetail(id: collectionId, name: "", carName: "", totalPrice: 0, createdAt: Date())
        loadCollection()
    }

    func loadCollection() {
        Task {
            do {
                let result = try await collectionsApi.getCollection(collection.id)
                self.collection = result.collection
                self.items = result.items
                self.editName = result.collection.name
            } catch {
                errorMessage = error.localizedDescription
                showError = true
            }
        }
    }

    func startEditing() {
        isEditing = true
        editName = collection.name
    }

    func cancelEdit() {
        isEditing = false
    }

    func saveName() {
        guard !editName.isEmpty && editName.count >= 3 else { return }
        Task {
            do {
                _ = try await collectionsApi.renameCollection(collection.id, editName)
                collection.name = editName
                isEditing = false
            } catch {
                errorMessage = error.localizedDescription
                showError = true
            }
        }
    }

    func removeItem(_ itemId: String) {
        Task {
            do {
                _ = try await collectionsApi.removeItem(collection.id, itemId)
                items.removeAll { $0.id == itemId }
            } catch {
                errorMessage = error.localizedDescription
                showError = true
            }
        }
    }

    func openSupport() {
        // Open support menu
    }
}

struct CollectionDetail {
    let id: String
    var name: String
    let carName: String
    let totalPrice: Double
    let createdAt: Date
    var itemsCount: Int { 0 } // computed from items

    var createdAtFormatted: String {
        let formatter = DateFormatter()
        formatter.dateFormat = "d MMM yyyy"
        formatter.locale = Locale(identifier: "ru_RU")
        return formatter.string(from: createdAt)
    }
}

struct CollectionItemDetail: Identifiable {
    let id: String
    let name: String
    let article: String
    let price: Double
    let qty: Int
    let compatibility: Double // 0-1

    var priceFormatted: String {
        Int(price).formatted(.currency(code: "RUB"))
    }
}
```

---

### Delete Collection (5.5 / S-44) — iOS Platform

Handled via `swipeActions` in `CollectionsListView` (see Collections List section above). The delete toast is implemented as an alert with 5-second undo timer in `CollectionsListViewModel`.

---

## Component Mapping

| Shared Spec Element | iOS SwiftUI Component | SF Symbol |
|---------------------|----------------------|-----------|
| Collection card | `CollectionRowView` | — |
| Create form | `Form` with sections | — |
| Parts checkbox | `Toggle` | — |
| Delete icon | `Label("Delete", systemImage: "trash")` | `trash` |
| Support button | `Button(action: { openSupport() })` | `gearshape` |
| Loading | `ProgressView()` | `spinner` |
| Empty state | `VStack` with text + button | `folder` |
| Edit icon | `Text("Edit")` | — |
| Restore icon | `Button("Undo")` | `arrow.uturn.backward` |

---

## Navigation

| Action | Navigation Code |
|--------|----------------|
| List → Create | `NavigationLink` to `CreateCollectionView` |
| List → Details | `NavigationLink` to `CollectionDetailView` |
| Create → List | `dismiss()` → list auto-refreshes |
| Details → Parts | `NavigationLink` to parts search |
| Support | `.sheet { SupportMenuView() }` |

---

## Design Tokens (iOS)

| Token | SwiftUI Value | Source |
|-------|---------------|--------|
| Primary | `Color.blue` | `Color(#1E40AF)` |
| Success | `Color.green` | `Color(#22C55E)` |
| Warning | `Color.orange` | `Color(#EAB308)` |
| Error | `Color.red` | `Color(#EF4444)` |
| Text primary | `Color.primary` | System |
| Text secondary | `Color.secondary` | System |
| Radius S2 | `8` | `cornerRadius(8)` |
| Radius S4 | `16` | `cornerRadius(16)` |

---

## Implementation Checklist

- [ ] CollectionsListView with List and swipe actions
- [ ] CreateCollectionView with Form and validation
- [ ] CollectionDetailView with inline editing
- [ ] Delete toast with 5-second undo timer
- [ ] ViewModel with ObservableObject pattern
- [ ] API client integration (URLSession + Codable)
- [ ] All states: loading, empty, content, error
- [ ] SF Symbols for all icons
- [ ] Accessibility labels + hints
- [ ] Design tokens (colors, spacing, radius)
- [ ] Support button [⚙️] with SF Symbol `gearshape`
- [ ] Safe area handling
- [ ] Dark mode support (ColorScheme)
- [ ] Pull-to-refresh on list

---

## Test Coverage

| Test File | Tests | Status |
|-----------|-------|:------:|
| `AutoKulibinTests/CollectionsListViewModelTests.swift` | Load, delete, restore | ⏳ |
| `AutoKulibinTests/CreateCollectionViewModelTests.swift` | Create, validate | ⏳ |
| `AutoKulibinTests/CollectionDetailViewModelTests.swift` | Edit, remove item | ⏳ |
| `AutoKulibinTests/CollectionsListViewTests.swift` | Compose UI tests | ⏳ |
