---
spec: diagnosis-ios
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

# Diagnosis Screens — iOS Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** iOS (SwiftUI)

---

## Screen Implementation

### Select Car for Diagnosis (3.1) — iOS Platform

```swift
struct DiagnosisSelectCarView: View {
    @StateObject private var viewModel: DiagnosisSelectCarViewModel
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            List(viewModel.cars) { car in
                CarSelectionRow(car: car, isSelected: viewModel.selectedCarId == car.id) {
                    viewModel.selectCar(car)
                }
            }
            .listStyle(.plain)
            .navigationTitle("Выберите автомобиль")
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button(action: { viewModel.showAddCar = true }) {
                        Text("Добавить")
                            .foregroundColor(.blue)
                    }
                }
                ToolbarItem(placement: .topBarTrailing) {
                    SupportButton {
                        viewModel.openSupport()
                    }
                }
            }
            .sheet(isPresented: $viewModel.showAddCar) {
                AddCarView()
            }
        }
    }
}

struct CarSelectionRow: View {
    let car: Car
    let isSelected: Bool
    let onSelect: () -> Void

    var body: some View {
        Button(action: onSelect) {
            HStack {
                Image(systemName: "car.fill")
                    .font(.title2)
                    .foregroundColor(isSelected ? .blue : .gray)

                VStack(alignment: .leading, spacing: 4) {
                    Text("\(car.make) \(car.model)")
                        .font(.headline)
                    Text("\(car.year) · \(car.engine ?? "")")
                        .font(.subheadline)
                        .foregroundColor(.secondary)
                    if car.isPrimary {
                        Text("Основная")
                            .font(.caption)
                            .foregroundColor(.blue)
                    }
                }

                Spacer()

                if isSelected {
                    Image(systemName: "checkmark.circle.fill")
                        .foregroundColor(.blue)
                }
            }
            .padding(.vertical, 4)
        }
    }
}
```

### Symptom Input (3.2) — iOS Platform

```swift
struct SymptomInputView: View {
    @StateObject private var viewModel: SymptomInputViewModel
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            Form {
                // Car context
                Section {
                    HStack {
                        Image(systemName: "car.fill")
                        Text("\(viewModel.car.make) \(viewModel.car.model) \(viewModel.car.year)")
                            .font(.subheadline)
                    }
                }

                // Problem description
                Section {
                    TextEditor(text: $viewModel.queryText)
                        .frame(minHeight: 120)
                        .onChange(of: viewModel.queryText) { _, newText in
                            viewModel.updateCharCounter(newText.count)
                        }
                    HStack {
                        Spacer()
                        Text("\(viewModel.queryText.count)/2000")
                            .font(.caption)
                            .foregroundColor(viewModel.charWarning ? .orange : .secondary)
                    }
                } header: {
                    Text("Что происходит с автомобилем?")
                } footer: {
                    Text("Чем подробнее — тем точнее диагностика")
                }

                // Symptom tags
                Section("Симптомы") {
                    TagsFieldView(
                        tags: $viewModel.symptomTags,
                        placeholder: "Добавить симптом...",
                        tagType: .symptom
                    )
                }

                // Location tags
                Section("Локация") {
                    TagsFieldView(
                        tags: $viewModel.locationTags,
                        placeholder: "Добавить локацию...",
                        tagType: .location
                    )
                }
            }
            .navigationTitle("Опишите проблему")
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    Button("Отмена") { dismiss() }
                }
                ToolbarItem(placement: .topBarTrailing) {
                    SupportButton {
                        viewModel.openSupport()
                    }
                }
            }
            .sheet(isPresented: $viewModel.showSupport) {
                SupportMenuView(context: viewModel.supportContext)
            }
        }
    }
}

// Reusable tag field
struct TagsFieldView: View {
    @Binding var tags: [String]
    let placeholder: String
    let tagType: TagType

    @State private var inputText: String = ""

    var body: some View {
        VStack(spacing: 8) {
            ScrollView(.horizontal, showsIndicators: false) {
                HStack(spacing: 8) {
                    ForEach(tags, id: \.self) { tag in
                        TagChipView(tag: tag, type: tagType) {
                            tags.removeAll { $0 == tag }
                        }
                    }
                }
                .padding(.vertical, 4)
            }

            TextField(placeholder, text: $inputText)
                .onSubmit {
                    if !inputText.trimmingCharacters(in: .whitespaces).isEmpty {
                        tags.append(inputText.trimmingCharacters(in: .whitespaces))
                        inputText = ""
                    }
                }
        }
    }
}

struct TagChipView: View {
    let tag: String
    let type: TagType
    let onRemove: () -> Void

    var body: some View {
        HStack(spacing: 4) {
            Text(tag)
            Image(systemName: "xmark.circle.fill")
                .foregroundColor(.red)
                .onTapGesture { onRemove() }
        }
        .font(.subheadline)
        .padding(.horizontal, 8)
        .padding(.vertical, 4)
        .background(type == .symptom ? Color.blue.opacity(0.1) : Color.green.opacity(0.1))
        .cornerRadius(16)
    }
}
```

### Diagnosis Process (3.3) — iOS Platform

```swift
struct DiagnosisProcessView: View {
    @StateObject private var viewModel: DiagnosisProcessViewModel
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            VStack {
                // Progress bar (always visible)
                DiagnosisProgressBar(phase: viewModel.currentPhase, progress: viewModel.progress)

                // Dynamic content area
                ScrollView {
                    switch viewModel.currentPhase {
                    case .analyzing:
                        StreamingTextView(text: viewModel.streamingText)
                    case .clarifying:
                        ChatView(
                            messages: viewModel.chatMessages,
                            inputText: $viewModel.answerText,
                            isSending: viewModel.isSending,
                            onSend: { viewModel.sendAnswer() }
                        )
                    case .synthesizing:
                        SynthesizingProgressView(
                            partsProgress: viewModel.partsProgress,
                            compatProgress: viewModel.compatProgress
                        )
                    case .ready:
                        ReadyView {
                            viewModel.showResult()
                        }
                    }
                }

                // Footer (only in clarifying phase)
                if viewModel.currentPhase == .clarifying {
                    ChatInputFooter(
                        text: $viewModel.answerText,
                        isSending: viewModel.isSending,
                        onSend: { viewModel.sendAnswer() }
                    )
                }
            }
            .navigationTitle("")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    Button(action: { dismiss() }) {
                        Image(systemName: "chevron.left")
                    }
                }
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Problem") {
                        viewModel.showProblemSheet = true
                    }
                }
                ToolbarItem(placement: .topBarTrailing) {
                    SupportButton {
                        viewModel.openSupport()
                    }
                }
            }
            .sheet(isPresented: $viewModel.showProblemSheet) {
                ProblemSheetView(problem: viewModel.problemText)
            }
        }
    }
}

// Progress bar
struct DiagnosisProgressBar: View {
    let phase: DiagnosisPhase
    let progress: Double

    var body: some View {
        VStack(spacing: 4) {
            ProgressView(value: progress)
                .tint(.blue)
            Text(phase.label)
                .font(.caption)
                .foregroundColor(.secondary)
        }
        .padding()
        .background(Color.gray.opacity(0.05))
    }
}

// Chat view
struct ChatView: View {
    let messages: [ChatMessage]
    @Binding var inputText: String
    let isSending: Bool
    let onSend: () -> Void

    var body: some View {
        VStack(spacing: 12) {
            ForEach(messages) { msg in
                MessageBubble(message: msg)
            }
            if isSending {
                ProgressView()
                    .progressViewStyle(.circular)
            }
        }
        .padding()
    }
}

struct MessageBubble: View {
    let message: ChatMessage

    var body: some View {
        HStack {
            if message.sender == .ai {
                Image(systemName: message.sender == .ai ? "wand.and.stars" : "person.fill")
                VStack(alignment: .leading) {
                    Text(message.text)
                        .font(.body)
                        .foregroundColor(message.sender == .ai ? .primary : .white)
                }
                Spacer()
            } else {
                Spacer()
                VStack(alignment: .trailing) {
                    Text(message.text)
                        .font(.body)
                        .foregroundColor(.white)
                }
                Image(systemName: "person.fill")
            }
        }
        .padding(.vertical, 8)
        .background(message.sender == .ai ? Color.gray.opacity(0.1) : Color.blue)
        .cornerRadius(12)
        .padding(.horizontal)
    }
}
```

#### ViewModel

```swift
import Foundation
import Combine

class DiagnosisProcessViewModel: ObservableObject {
    @Published var currentPhase: DiagnosisPhase = .analyzing
    @Published var progress: Double = 0
    @Published var streamingText: String = ""
    @Published var chatMessages: [ChatMessage] = []
    @Published var answerText: String = ""
    @Published var isSending: Bool = false
    @Published var partsProgress: Double = 0
    @Published var compatProgress: Double = 0
    @Published var showProblemSheet: Bool = false
    @Published var showSupport: Bool = false

    private let diagnosisId: String
    private let diagnosisAPI: DiagnosisAPI
    private var cancellables = Set<AnyCancellable>()
    var car: Car
    var problemText: String

    enum DiagnosisPhase {
        case analyzing, clarifying, synthesizing, ready
        var label: String {
            switch self {
            case .analyzing: return "Analyzing symptoms..."
            case .clarifying: return "Clarifying details..."
            case .synthesizing: return "Generating diagnosis..."
            case .ready: return "✅ Diagnosis ready"
            }
        }
    }

    init(diagnosisId: String, car: Car, problemText: String, diagnosisAPI: DiagnosisAPI) {
        self.diagnosisId = diagnosisId
        self.car = car
        self.problemText = problemText
        self.diagnosisAPI = diagnosisAPI
    }

    func sendAnswer() {
        guard !answerText.trimmingCharacters(in: .whitespaces).isEmpty, !isSending else { return }
        isSending = true
        let userMsg = ChatMessage(sender: .user, text: answerText, timestamp: Date())
        chatMessages.append(userMsg)
        let text = answerText
        answerText = ""

        Task {
            do {
                let response = try await diagnosisAPI.sendClarification(
                    diagnosisId, answerText: text
                )
                // Update phase based on response
                isSending = false
            } catch {
                isSending = false
            }
        }
    }

    func showResult() {
        currentPhase = .ready
        // Navigate to result
    }
}

struct ChatMessage: Identifiable {
    let id = UUID()
    let sender: Sender
    let text: String
    let timestamp: Date

    enum Sender: Codable {
        case ai, user
    }
}
```

#### Component Mapping

| Shared Spec Element | iOS SwiftUI Component | SF Symbol |
|---------------------|----------------------|-----------|
| Car selection row | Custom `CarSelectionRow` | `car.fill` / `checkmark.circle.fill` |
| Tags input | `TagsFieldView` (custom) | `xmark.circle.fill` |
| Streaming text | `TextEditor` + ProgressView | `sparkles` |
| Chat bubbles | Custom `MessageBubble` | `wand.and.stars` (AI) / `person.fill` (user) |
| Progress bar | `ProgressView(value:)` | `spinner` |
| Ready state | Custom `ReadyView` | `checkmark.circle.fill` |
| Problem sheet | `.sheet()` with `ProblemSheetView` | — |
| Support button | `Button(action: { openSupport() })` | `gearshape` |

#### Navigation

| Action | Navigation Code |
|--------|----------------|
| Diagnosis select → Symptom input | `NavigationLink(destination: SymptomInputView())` |
| Symptom input → Process | After POST /diagnose, present `DiagnosisProcessView` |
| Process → Result | `viewModel.showResult()` → `NavigationLink(destination: DiagnosisResultView())` |
| Result → Parts | After confirm → `CollectionsListView` |
| Pop to root | `dismiss()` |
| Modal presentation | `.sheet(isPresented: $showProblemSheet) { ProblemSheetView() }` |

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
| `AutoKulibinTests/DiagnosisSelectCarViewTests.swift` | TBD | ⏳ |
| `AutoKulibinTests/SymptomInputViewTests.swift` | TBD | ⏳ |
| `AutoKulibinTests/DiagnosisProcessViewTests.swift` | TBD | ⏳ |
| `AutoKulibinTests/DiagnosisResultViewTests.swift` | TBD | ⏳ |
