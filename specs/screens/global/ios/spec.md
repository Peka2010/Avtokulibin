---
spec: global-ios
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

# Global Screens — iOS Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** iOS (SwiftUI)

---

## Screen Implementation

### Dashboard / Home (0.1) — iOS Platform

#### SwiftUI View

```swift
import SwiftUI

struct DashboardView: View {
    @StateObject private var viewModel: DashboardViewModel
    @Environment(\.dismiss) private var dismiss
    @Environment(\.colorScheme) private var colorScheme

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 16) {
                    // Primary car card
                    if let car = viewModel.primaryCar {
                        CarCardView(car: car) {
                            // Navigate to car details
                        }
                    } else {
                        EmptyStateView(
                            icon: "car.fill",
                            title: "No primary car",
                            subtitle: "Add a car to get started"
                        ) {
                            viewModel.navigateToAddCar()
                        }
                    }

                    Divider()

                    // Quick actions
                    QuickActionsView { action in
                        switch action {
                        case .diagnosis:
                            viewModel.navigateToDiagnosis()
                        case .collections:
                            viewModel.navigateToCollections()
                        case .techcards:
                            viewModel.navigateToTechCards()
                        }
                    }

                    Divider()

                    // Recent diagnoses
                    VStack(alignment: .leading, spacing: 8) {
                        Text("Recent Diagnoses:")
                            .font(.headline)
                        ForEach(viewModel.lastDiagnoses.prefix(2)) { diagnosis in
                            DiagnosisListItem(diagnosis: diagnosis) {
                                viewModel.navigateToDiagnosisResult(diagnosis)
                            }
                        }
                    }
                    .padding(.horizontal)
                }
                .padding(.vertical)
            }
            .navigationTitle("АвтоКулибин")
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    SupportButton {
                        viewModel.openSupport()
                    }
                }
            }
        }
    }
}
```

#### ViewModel

```swift
import Foundation
import Combine

class DashboardViewModel: ObservableObject {
    @Published var state: ViewState = .loading
    @Published var errorMessage: String?
    @Published var primaryCar: Car?
    @Published var lastDiagnoses: [Diagnosis] = []
    @Published var quickActions: [QuickAction] = [
        .init(icon: "wrench.and.screwdriver", title: "Start Diagnosis", action: .diagnosis),
        .init(icon: "shippingbox", title: "Collections", action: .collections),
        .init(icon: "doc.text", title: "TechCards", action: .techcards)
    ]

    private let apiClient: GlobalAPI
    private var cancellables = Set<AnyCancellable>()

    enum ViewState {
        case loading
        case empty
        case content
        case error(String)
    }

    init(apiClient: GlobalAPI) {
        self.apiClient = apiClient
    }

    func loadDashboard() async {
        do {
            let data = try await apiClient.getDashboard()
            self.primaryCar = data.primaryCar
            self.lastDiagnoses = data.lastDiagnoses
            self.state = .content
        } catch {
            self.errorMessage = error.localizedDescription
            self.state = .error(error.localizedDescription)
        }
    }

    func navigateToDiagnosis() { /* Navigate to diagnosis screen */ }
    func navigateToCollections() { /* Navigate to collections */ }
    func navigateToTechCards() { /* Navigate to tech cards */ }
    func navigateToAddCar() { /* Navigate to add car */ }
    func navigateToDiagnosisResult(_ diagnosis: Diagnosis) { /* Navigate to result */ }
    func openSupport() { /* Open support menu */ }
}
```

#### Component Mapping

| Shared Spec Element | iOS SwiftUI Component | SF Symbol |
|---------------------|----------------------|-----------|
| Primary button | `Button { ... }` .buttonStyle(.borderedProminent) | — |
| Car card | Custom `CarCardView` | `car.fill` |
| Quick action | `Button` with icon + title | `wrench.and.screwdriver`, `shippingbox`, `doc.text` |
| Diagnosis list item | `NavigationLink` + `HStack` | `circle.fill` (green/red) |
| Support button | `Button(action: { openSupport() })` | `gearshape` |
| Loading state | `ProgressView()` | `spinner` |
| Empty state | `VStack { Text("No data") Image(systemName: "car.fill") }` | `car.fill` / `tray` |
| Back button | `Button(action: { dismiss() })` | `chevron.left` |

#### Navigation

| Action | Navigation Code |
|--------|----------------|
| Navigate to Diagnosis | `NavigationLink(destination: DiagnosisSelectCarView()) { ... }` |
| Navigate to Collections | `NavigationLink(destination: CollectionsListView()) { ... }` |
| Navigate to Garage | `NavigationLink(destination: GarageView()) { ... }` |
| Navigate to TechCards | `NavigationLink(destination: TechCardHistoryView()) { ... }` |
| Navigate to Profile | `NavigationLink(destination: ProfileView()) { ... }` |
| Pop to root | `dismiss()` or `dismiss(to: root)` |
| Modal presentation | `.sheet(isPresented: $showSupport) { SupportMenuView() }` |

#### Design Tokens (iOS)

| Token | SwiftUI Value | Source |
|-------|---------------|--------|
| Primary | `Color(#1E40AF)` | `design-tokens.json` |
| Success | `Color(#22C55E)` | `design-tokens.json` |
| Warning | `Color(#EAB308)` | `design-tokens.json` |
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
| `AutoKulibinTests/DashboardViewTests.swift` | TBD | ⏳ |
| `AutoKulibinTests/DashboardViewModelTests.swift` | TBD | ⏳ |
