# Template: iOS Platform Screen Spec Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** iOS (SwiftUI)
> **Governing Rule:** RULE-6 in GIGACODE.md

---

## Feature: {feature-name} — iOS Platform

| Field | Value |
|-------|-------|
| **Base Spec** | `spec.md` |
| **Platform** | iOS (SwiftUI) |
| **Implementation Status** | ⏳ Pending |
| **File Location** | `src/mobile/ios/AutoKulibin/Views/` |
| **SwiftUI Version** | iOS 16+ |
| **Navigation Pattern** | NavigationStack (iOS 16+) / NavigationView (legacy) |
| **Icon System** | SF Symbols (Image(systemName: "...")) |

---

## Screen Implementation

### {Screen Title} ({Screen ID})

#### SwiftUI View

```swift
import SwiftUI

struct {ScreenCamelCase}View: View {
    @StateObject private var viewModel: {Feature}ViewModel
    @Environment(\.dismiss) private var dismiss
    
    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 16) {
                    // Fields and components here
                }
                .padding()
            }
            .navigationTitle("{Screen Title}")
            .toolbar {
                ToolbarItem(placement: .navigation) {
                    Button(action: { dismiss() }) {
                        Image(systemName: "chevron.left")
                    }
                }
                ToolbarItem(placement: .navigationBarTrailing) {
                    SupportButton {
                        // Open support menu
                    }
                }
            }
        }
    }
}
```

#### ViewModel

```swift
import Combine

class {Feature}ViewModel: ObservableObject {
    @Published var state: ViewState = .loading
    @Published var errorMessage: String?
    @Published var data: {DataType}?
    
    private let apiClient: {Feature}API
    private var cancellables = Set<AnyCancellable>()
    
    enum ViewState {
        case loading
        case empty
        case content
        case error(String)
    }
    
    func {actionName}(params: {ParamType}) async {
        do {
            let result = try await apiClient.{methodName}(params)
            self.data = result
            self.state = .content
        } catch {
            self.errorMessage = error.localizedDescription
            self.state = .error(error.localizedDescription)
        }
    }
}
```

#### Component Mapping

| Shared Spec Element | iOS SwiftUI Component | SF Symbol |
|---------------------|----------------------|-----------|
| Primary button | `Button { ... }` .buttonStyle(.primary) | — |
| Input field | `TextField("placeholder", text: $binding)` | — |
| Error banner | `Text(error)` .foregroundColor(.red) | `exclamationmark.circle` |
| Loading | `ProgressView()` | `spinner` |
| Empty state | `VStack { Text("No data") Image(systemName: "folder") }` | `folder` / `tray` |
| Back button | `Button(action: { dismiss() })` | `chevron.left` |
| Support button | `Button(action: { openSupport() })` | `gearshape` |

#### Navigation

| Action | Navigation Code |
|--------|----------------|
| Navigate to {screen} | `NavigationLink(destination: {TargetScreen}View()) { ... }` |
| Navigate with condition | `NavigationLink(destination: ..., isActive: $shouldNavigate) { EmptyView() }` |
| Pop to root | `dismiss()` or `dismiss(to: root)` |
| Modal presentation | `.sheet(isPresented: $showSupport) { SupportMenuView() }` |

#### Accessibility

| Element | Accessibility | Code |
|---------|---------------|------|
| Screen | — | `.accessibilityIdentifier("{screen-id}")` |
| Primary button | Label + hint | `.accessibilityLabel("Primary action") .accessibilityHint("Description")` |
| Input field | Label + value | `.accessibilityLabel("Field name") .accessibilityValue(binding.wrappedValue)` |
| Error message | Alert | `.accessibilityAddTraits(.updatesWhenValueChanges)` |
| Loading state | Status | `.accessibilityLabel("Loading") .accessibilityAddTraits(.isLoading)` |

#### Design Tokens (iOS)

| Token | SwiftUI Value | Source |
|-------|---------------|--------|
| Primary | `Color(#1E40AF)` | `design-tokens.json` |
| Success | `Color(#22C55E)` | `design-tokens.json` |
| Error | `Color(#EF4444)` | `design-tokens.json` |
| Text primary | `Color.primary` | SwiftUI |
| Text secondary | `Color.secondary` | SwiftUI |
| Radius S2 | `8` | `design-tokens.json` |
| Radius S4 | `16` | `design-tokens.json` |
| Spacing M4 | `16` (SwiftUI unit) | `design-tokens.json` |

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
| `AutoKulibinTests/{Feature}ViewTests.swift` | TBD | ⏳ |
| `AutoKulibinTests/{Feature}ViewModelTests.swift` | TBD | ⏳ |
