---
spec: techcards-ios
version: "1.0.0"
status: approved
owner: iOS Agent
approved_by: Product Owner
approved_date: "2026-11-13"
last_updated: "2026-11-13"
platform: ios
base_spec: "../spec.md"
implementation_status: pending
file_location: "src/mobile/ios/AutoKulibin/Views/TechCards/"
swiftui_version: "iOS 16+"
navigation_pattern: "NavigationStack"
icon_system: "SF Symbols"
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "iOS platform spec created (pending implementation)"
---

# TechCards Screens — iOS Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** iOS (SwiftUI)

---

## Screen Implementation

### Generate TechCard (6.1) — iOS Platform

#### SwiftUI View

```swift
import SwiftUI

struct GenerateTechCardView: View {
    @StateObject private var viewModel: GenerateTechCardViewModel
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            List {
                Section {
                    Text(viewModel.diagnosisLabel)
                        .font(.subheadline)
                        .foregroundColor(.secondary)
                    Text(viewModel.carName)
                        .font(.subheadline)
                        .foregroundColor(.secondary)
                }

                Section("Выберите подборку:") {
                    ForEach(viewModel.collections) { collection in
                        CollectionSelectRow(
                            collection: collection,
                            isSelected: viewModel.selectedCollectionId == collection.id
                        )
                        .contentShape(Rectangle())
                        .onTapGesture {
                            viewModel.selectCollection(collection)
                        }
                    }
                }
            }
            .listStyle(.plain)
            .navigationTitle("Формирование техкарты")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Button("← Back") { dismiss() }
                }
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button(action: { viewModel.openSupport() }) {
                        Image(systemName: "gearshape")
                    }
                }
            }
            .alert("Ошибка", isPresented: $viewModel.showError) {
                Button("OK") { }
            } message: {
                Text(viewModel.errorMessage)
            }
        }
    }
}

struct CollectionSelectRow: View {
    let collection: CollectionItem
    let isSelected: Bool

    var body: some View {
        HStack {
            VStack(alignment: .leading, spacing: 4) {
                Text(collection.name)
                    .font(.headline)
                Text("\(collection.itemsCount) запчастей · \(collection.totalPriceFormatted)")
                    .font(.subheadline)
                    .foregroundColor(.secondary)
            }
            Spacer()
            Image(systemName: isSelected ? "checkmark.circle.fill" : "circle")
                .foregroundColor(isSelected ? .blue : .gray)
        }
        .padding(.vertical, 4)
    }
}
```

#### ViewModel

```swift
class GenerateTechCardViewModel: ObservableObject {
    @Published var collections: [CollectionItem] = []
    @Published var selectedCollectionId: String?
    @Published var diagnosisLabel: String = "Диагностика: Износ тормозных колодок"
    @Published var carName: String = "Toyota Camry 2020"
    @Published var showError: Bool = false
    @Published var errorMessage: String = ""

    private let techcardsApi: TechcardsAPI

    init(techcardsApi: TechcardsAPI, diagnosisId: String, carId: String) {
        self.techcardsApi = techcardsApi
        self.selectedCollectionId = nil
        loadCollections()
    }

    func selectCollection(_ collection: CollectionItem) {
        selectedCollectionId = collection.id
    }

    func generate() {
        guard let collectionId = selectedCollectionId else { return }

        Task {
            do {
                let result = try await techcardsApi.generateTechcard(
                    diagnosisId: UUID(uuidString: "diag-id")!,
                    carId: UUID(uuidString: "car-id")!,
                    parts: []
                )
                // Navigate to TechCardDetailView
            } catch {
                errorMessage = error.localizedDescription
                showError = true
            }
        }
    }

    func openSupport() {
        // Open support menu
    }

    private func loadCollections() {
        // Load available collections
    }
}
```

---

### View TechCard (6.2) — iOS Platform

#### SwiftUI View

```swift
import SwiftUI

struct TechCardDetailView: View {
    @StateObject private var viewModel: TechCardDetailViewModel
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 16) {
                    // Header info
                    Text(viewModel.techcard.carName)
                        .font(.title3)
                        .fontWeight(.bold)
                    Text(viewModel.techcard.diagnosisSummary)
                        .font(.subheadline)
                        .foregroundColor(.secondary)
                    Text("Сгенерирована: \(viewModel.techcard.generatedAtFormatted)")
                        .font(.caption)
                        .foregroundColor(.secondary)

                    Divider()

                    // Works section
                    VStack(alignment: .leading, spacing: 8) {
                        Text("📋 Выполняемые работы:")
                            .font(.headline)
                        ForEach(viewModel.techcard.works) { work in
                            HStack(alignment: .top, spacing: 8) {
                                Text("\(work.step).")
                                    .fontWeight(.semibold)
                                Text(work.description)
                            }
                            .font(.body)
                        }
                    }
                    .padding()
                    .background(Color(.systemGray6))
                    .cornerRadius(8)

                    // Parts section
                    VStack(alignment: .leading, spacing: 8) {
                        Text("📦 Необходимые запчасти:")
                            .font(.headline)
                        ForEach(viewModel.techcard.parts) { part in
                            VStack(alignment: .leading, spacing: 2) {
                                Text("— \(part.name)")
                                    .fontWeight(.medium)
                                Text("Арт: \(part.article) · \(part.priceFormatted) · x\(part.qty)")
                                    .font(.caption)
                                    .foregroundColor(.secondary)
                            }
                        }
                    }
                    .padding()
                    .background(Color(.systemGray6))
                    .cornerRadius(8)

                    // Total
                    HStack {
                        Text("Итого запчастей:")
                            .fontWeight(.semibold)
                        Spacer()
                        Text(viewModel.techcard.totalPartsCostFormatted)
                            .fontWeight(.bold)
                    }
                    .padding()
                    .background(Color(.systemGray6))
                    .cornerRadius(8)

                    // Actions
                    VStack(spacing: 12) {
                        Button(action: { viewModel.downloadDocx() }) {
                            Text("⬇ Скачать DOCX")
                                .fontWeight(.bold)
                        }
                        .buttonStyle(.borderedProminent)
                        .controlSize(.large)

                        if viewModel.hasVersions {
                            // Version history
                            VStack(alignment: .leading, spacing: 8) {
                                Text("─ История версий ─")
                                    .font(.subheadline)
                                    .foregroundColor(.secondary)
                                ForEach(viewModel.versions) { version in
                                    HStack {
                                        Image(systemName: version.isActive ? "dot.radiowaves.left.right" : "doc")
                                            .foregroundColor(version.isActive ? .blue : .gray)
                                        Text("\(version.id) \"\(version.name)\"")
                                        Spacer()
                                        Text(version.dateLabel)
                                            .foregroundColor(.secondary)
                                            .font(.caption)
                                    }
                                }
                            }
                            .padding()
                            .background(Color(.systemGray6))
                            .cornerRadius(8)

                            Button(action: { viewModel.showRegenerateAlert = true }) {
                                Text("🔄 Сгенерировать заново (v\(viewModel.currentVersion + 1))")
                            }
                            .buttonStyle(.bordered)
                            .controlSize(.large)
                        }

                        HStack(spacing: 12) {
                            Button("Пересмотреть") {
                                viewModel.showReviewSheet = true
                            }
                            .buttonStyle(.bordered)
                            .controlSize(.large)

                            Button("Удалить", role: .destructive) {
                                viewModel.showDeleteAlert = true
                            }
                            .buttonStyle(.borderedProminent)
                        }
                    }
                    .padding(.horizontal)
                }
                .padding()
            }
            .navigationTitle("Техкарта #\(viewModel.techcard.idSuffix)")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Button("← Back") { dismiss() }
                }
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button(action: { viewModel.share() }) {
                        Image(systemName: "square.and.arrow.up")
                    }
                }
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button(action: { viewModel.export() }) {
                        Image(systemName: "square.and.arrow.down")
                    }
                }
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button(action: { viewModel.openSupport() }) {
                        Image(systemName: "gearshape")
                    }
                }
            }
            .alert("Пересмотр", isPresented: $viewModel.showReviewSheet) {
                Button("Добавить запчасти") { }
                Button("Изменить работы") { }
                Button("Добавить замечания") { }
                Button("Отмена", role: .cancel) { }
            } message: {
                Text("Что уточнить?")
            }
            .alert("Повторная генерация", isPresented: $viewModel.showRegenerateAlert) {
                Button("Сгенерировать") {
                    viewModel.regenerate()
                }
                Button("Отмена", role: .cancel) { }
            } message: {
                Text("Сгенерировать новую техкарту?\n\n\(viewModel.regenerationPreview)")
            }
            .alert("Удалить техкарту?", isPresented: $viewModel.showDeleteAlert) {
                Button("Удалить", role: .destructive) {
                    viewModel.delete()
                }
                Button("Отмена", role: .cancel) { }
            }
        }
    }
}
```

#### ViewModel

```swift
class TechCardDetailViewModel: ObservableObject {
    @Published var techcard: TechCardDetail
    @Published var versions: [TechCardVersion] = []
    @Published var hasVersions: Bool { versions.count > 1 }
    @Published var currentVersion: Int = 0
    @Published var showReviewSheet: Bool = false
    @Published var showRegenerateAlert: Bool = false
    @Published var showDeleteAlert: Bool = false
    @Published var regenerationPreview: String = ""

    private let techcardsApi: TechcardsAPI

    init(techcardsApi: TechcardsAPI, techcardId: String) {
        self.techcardsApi = techcardsApi
        self.techcard = TechCardDetail(idSuffix: "TK-001", carName: "", diagnosisSummary: "", works: [], parts: [], generatedAt: Date(), totalPartsCost: 0)
        loadTechCard()
    }

    func loadTechCard() {
        Task {
            do {
                let result = try await techcardsApi.getTechcard(techcardId: UUID(uuidString: "id")!)
                self.techcard = result.techcard
            } catch {
                // Handle error
            }
        }
    }

    func downloadDocx() {
        Task {
            do {
                let url = try await techcardsApi.downloadDocx(techcardId: UUID(uuidString: "id")!)
                // Present share sheet
            } catch {
                // Show error
            }
        }
    }

    func regenerate() {
        showRegenerateAlert = false
        Task {
            do {
                let result = try await techcardsApi.regenerateTechcard(
                    diagnosisId: UUID(uuidString: "diag-id")!,
                    carId: UUID(uuidString: "car-id")!,
                    parts: []
                )
                // Reload techcard
            } catch {
                // Show error
            }
        }
    }

    func delete() {
        showDeleteAlert = false
        Task {
            do {
                try await techcardsApi.deleteTechcard(techcardId: UUID(uuidString: "id")!)
                dismiss()
            } catch {
                // Show error
            }
        }
    }

    func share() {
        // Native share sheet
    }

    func export() {
        // Export options
    }

    func openSupport() {
        // Open support menu
    }
}

struct TechCardDetail: Identifiable {
    let idSuffix: String
    var carName: String
    var diagnosisSummary: String
    let works: [TechWork]
    let parts: [TechPart]
    let generatedAt: Date
    let totalPartsCost: Double

    var generatedAtFormatted: String {
        let formatter = DateFormatter()
        formatter.dateFormat = "d MMM yyyy"
        formatter.locale = Locale(identifier: "ru_RU")
        return formatter.string(from: generatedAt)
    }

    var totalPartsCostFormatted: String {
        Int(totalPartsCost).formatted(.currency(code: "RUB"))
    }
}

struct TechWork: Identifiable {
    let id = UUID()
    let step: Int
    let description: String
}

struct TechPart: Identifiable {
    let id = UUID()
    let name: String
    let article: String
    let price: Double
    let qty: Int

    var priceFormatted: String {
        Int(price).formatted(.currency(code: "RUB"))
    }
}

struct TechCardVersion: Identifiable {
    let id = UUID()
    let versionId: String
    let name: String
    let dateLabel: String
    let isActive: Bool
}
```

---

### TechCard History (8.2) — iOS Platform

#### SwiftUI View

```swift
import SwiftUI

struct TechCardHistoryView: View {
    @StateObject private var viewModel: TechCardHistoryViewModel
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            List {
                if viewModel.techcards.isEmpty {
                    Section {
                        Text("Пока нет техкарт.")
                            .frame(maxWidth: .infinity)
                            .padding()
                    }
                } else {
                    ForEach(viewModel.techcards) { card in
                        TechCardRow(card: card)
                            .onTapGesture {
                                viewModel.openTechcard(card.id)
                            }
                    }
                }
            }
            .listStyle(.plain)
            .navigationTitle("История техкарт")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Button("← Back") { dismiss() }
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

struct TechCardRow: View {
    let card: TechCardHistoryItem

    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(card.carName)
                .font(.headline)
            Text(card.diagnosisSummary)
                .font(.subheadline)
            Text(card.generatedAtFormatted)
                .font(.caption)
                .foregroundColor(.secondary)
        }
        .padding(.vertical, 4)
    }
}
```

#### ViewModel

```swift
class TechCardHistoryViewModel: ObservableObject {
    @Published var techcards: [TechCardHistoryItem] = []
    @Published var showError: Bool = false
    @Published var errorMessage: String = ""

    private let techcardsApi: TechcardsAPI

    init(techcardsApi: TechcardsAPI) {
        self.techcardsApi = techcardsApi
        loadHistory()
    }

    func loadHistory() {
        Task {
            do {
                let result = try await techcardsApi.getTechcardHistory()
                self.techcards = result.techcards
            } catch {
                errorMessage = error.localizedDescription
                showError = true
            }
        }
    }

    func openTechcard(_ id: String) {
        // Navigate to TechCardDetailView
    }

    func openSupport() {
        // Open support menu
    }
}

struct TechCardHistoryItem: Identifiable {
    let id: String
    let carName: String
    let diagnosisSummary: String
    let generatedAt: Date
    let isExpired: Bool
    let isDownloaded: Bool

    var generatedAtFormatted: String {
        let formatter = RelativeDateTimeFormatter()
        formatter.unitsStyle = .named
        return formatter.string(from: generatedAt)
    }
}
```

---

## Component Mapping

| Shared Spec Element | iOS SwiftUI Component | SF Symbol |
|---------------------|----------------------|-----------|
| Works list | `ForEach` with `HStack` | `list.bullet` |
| Parts list | `ForEach` with `VStack` | `cart` |
| Download button | `Button` .borderedProminent | `square.and.arrow.down` |
| Share button | `Button` | `square.and.arrow.up` |
| Review modal | `.sheet` with options | `pencil` |
| Regenerate alert | `.alert` with preview | `arrow.clockwise` |
| Delete alert | `.alert(role: .destructive)` | `trash` |
| Support button | `Button(action: { openSupport() })` | `gearshape` |
| Loading | `ProgressView()` | `spinner` |
| Empty state | `Text` in List | `doc` |
| Version history | `ForEach` with version items | `dot.radiowaves.left.right` |

---

## Navigation

| Action | Navigation Code |
|--------|----------------|
| Generate → View | `dismiss()`, present `TechCardDetailView` via NavigationLink |
| View → Review | `.sheet { ReviewView() }` |
| View → Delete | `.alert` confirm → dismiss |
| View → Download | `.sheet` with share URL |
| History → View | `NavigationLink` to `TechCardDetailView` |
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

- [ ] GenerateTechCardView with List and selection
- [ ] TechCardDetailView with full card content
- [ ] TechCardHistoryView with List
- [ ] Review sheet, regenerate alert, delete alert
- [ ] ViewModel with ObservableObject pattern
- [ ] API client integration (URLSession + Codable)
- [ ] All states: loading, empty, content, error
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
| `AutoKulibinTests/GenerateTechCardViewModelTests.swift` | Select, generate | ⏳ |
| `AutoKulibinTests/TechCardDetailViewModelTests.swift` | Download, regenerate, delete | ⏳ |
| `AutoKulibinTests/TechCardHistoryViewModelTests.swift` | Load history | ⏳ |
| `AutoKulibinTests/TechCardDetailViewTests.swift` | Card display | ⏳ |
