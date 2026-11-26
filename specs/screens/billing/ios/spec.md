---
spec: billing-ios
version: "1.0.0"
status: approved
owner: iOS Agent
approved_by: Product Owner
approved_date: "2026-11-13"
last_updated: "2026-11-13"
platform: ios
base_spec: "../spec.md"
implementation_status: pending
file_location: "src/mobile/ios/AutoKulibin/Views/Billing/"
swiftui_version: "iOS 16+"
navigation_pattern: "NavigationStack"
icon_system: "SF Symbols"
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "iOS platform spec created (pending implementation)"
---

# Billing Screens — iOS Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** iOS (SwiftUI)

---

## Screen Implementation

### Payment Method Selection (7.1) — iOS Platform

#### SwiftUI View

```swift
import SwiftUI

struct PaymentMethodView: View {
    @StateObject private var viewModel: PaymentMethodViewModel
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 24) {
                    // Diagnosis label
                    Text(viewModel.diagnosisLabel)
                        .font(.subheadline)
                        .foregroundColor(.secondary)
                        .padding(.bottom, 8)

                    // Order summary
                    VStack(alignment: .leading, spacing: 8) {
                        HStack {
                            Text("Запчасти:")
                            Spacer()
                            Text(viewModel.partsCostFormatted)
                        }
                        HStack {
                            Text("Работы:")
                            Spacer()
                            Text(viewModel.worksCostFormatted)
                        }
                        Divider()
                        HStack {
                            Text("Итого:")
                                .fontWeight(.semibold)
                            Spacer()
                            Text(viewModel.totalFormatted)
                                .fontWeight(.bold)
                                .foregroundColor(.primary)
                        }
                    }
                    .padding()
                    .background(Color(.systemGray6))
                    .cornerRadius(8)

                    // Payment method section
                    Text("Способ оплаты:")
                        .font(.headline)

                    // Payment method cards
                    VStack(spacing: 8) {
                        ForEach(viewModel.paymentMethods) { method in
                            PaymentMethodRow(
                                method: method,
                                isSelected: viewModel.selectedMethod == method.type
                            )
                            .contentShape(Rectangle())
                            .onTapGesture {
                                viewModel.selectMethod(method.type)
                            }
                        }
                    }

                    // Pay button
                    Button(action: { viewModel.processPayment() }) {
                        if viewModel.isProcessing {
                            ProgressView()
                                .progressViewStyle(.circular)
                        } else {
                            Text("Оплатить \(viewModel.totalFormatted)")
                                .fontWeight(.bold)
                        }
                    }
                    .buttonStyle(.borderedProminent)
                    .controlSize(.large)
                    .disabled(viewModel.isProcessing)
                    .padding(.top, 8)

                    // Security note
                    Text("🔒 Данные защищены шифрованием")
                        .font(.caption)
                        .foregroundColor(.secondary)
                        .padding(.top)

                    SupportButton {
                        viewModel.openSupport()
                    }
                }
                .padding()
            }
            .navigationTitle("Оплата")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button(action: { viewModel.openSupport() }) {
                        Image(systemName: "gearshape")
                    }
                }
            }
            .alert("Ошибка оплаты", isPresented: $viewModel.showError) {
                Button("OK") { }
            } message: {
                Text(viewModel.errorMessage ?? "Неизвестная ошибка")
            }
        }
    }
}

// Payment method row component
struct PaymentMethodRow: View {
    let method: PaymentMethod
    let isSelected: Bool

    var body: some View {
        HStack(spacing: 12) {
            // Radio indicator
            Circle()
                .stroke(isSelected ? Color.blue : Color.gray.opacity(0.3), lineWidth: 2)
                .frame(width: 20, height: 20)
                .overlay(
                    Circle()
                        .fill(isSelected ? Color.blue : Color.clear)
                        .frame(width: 12, height: 12)
                )

            // Icon and info
            Image(systemName: method.icon)
                .font(.title2)
                .frame(width: 32)

            VStack(alignment: .leading, spacing: 2) {
                Text(method.name)
                    .font(.body)
                Text(method.detail)
                    .font(.caption)
                    .foregroundColor(.secondary)
            }

            Spacer()
        }
        .padding()
        .background(isSelected ? Color.blue.opacity(0.1) : Color(.systemBackground))
        .cornerRadius(8)
        .overlay(
            RoundedRectangle(cornerRadius: 8)
                .stroke(isSelected ? Color.blue : Color.gray.opacity(0.2), lineWidth: 1)
        )
    }
}
```

#### ViewModel

```swift
import Foundation

enum PaymentMethodType: String, CaseIterable {
    case card = "card"
    case sbp = "sbp"
    case applePay = "apple_pay"

    var name: String {
        switch self {
        case .card: return "💳 Банковская карта"
        case .sbp: return "📱 СБП"
        case .applePay: return "🍎 Apple Pay"
        }
    }

    var detail: String {
        switch self {
        case .card: return "****4567 (Основная)"
        case .sbp: return "Быстрый перевод"
        case .applePay: return "Biometric confirmation"
        }
    }

    var icon: String {
        switch self {
        case .card: return "creditcard"
        case .sbp: return "mobile"
        case .applePay: return "apple.logo"
        }
    }

    static var `default`: Self { .sbp }
}

struct PaymentMethod: Identifiable {
    let id: String
    let type: PaymentMethodType
    let last4: String?
    let isDefault: Bool
}

class PaymentMethodViewModel: ObservableObject {
    @Published var partsCost: Double = 5300
    @Published var worksCost: Double = 2000
    @Published var paymentMethods: [PaymentMethod] = []
    @Published var selectedMethod: PaymentMethodType = .sbp
    @Published var isProcessing: Bool = false
    @Published var showError: Bool = false
    @Published var errorMessage: String = ""
    @Published var diagnosisLabel: String = "Диагностика: Износ тормозных колодок"

    private let billingApi: BillingAPI

    var total: Double { partsCost + worksCost }

    var totalFormatted: String {
        Int(total).formatted(.currency(code: "RUB"))
    }

    var partsCostFormatted: String {
        Int(partsCost).formatted(.currency(code: "RUB"))
    }

    var worksCostFormatted: String {
        Int(worksCost).formatted(.currency(code: "RUB"))
    }

    init(billingApi: BillingAPI) {
        self.billingApi = billingApi
        loadPaymentMethods()
    }

    func loadPaymentMethods() {
        Task {
            do {
                let methods = try await billingApi.getPaymentMethods()
                self.paymentMethods = methods.map {
                    PaymentMethod(
                        id: $0.id,
                        type: .card,
                        last4: $0.last4,
                        isDefault: $0.isDefault
                    )
                }
            } catch {
                errorMessage = error.localizedDescription
                showError = true
            }
        }
    }

    func selectMethod(_ type: PaymentMethodType) {
        selectedMethod = type
    }

    func processPayment() {
        guard total > 0 else { return }

        isProcessing = true
        let idempotencyKey = "bk_\(UUID().uuidString)"

        Task {
            do {
                let result = try await billingApi.pay(
                    amount: total,
                    paymentMethod: selectedMethod.rawValue,
                    idempotencyKey: idempotencyKey
                )
                isProcessing = false
                // Navigate to success screen with result
            } catch {
                errorMessage = error.localizedDescription
                showError = true
                isProcessing = false
            }
        }
    }

    func openSupport() {
        // Open support menu
    }
}
```

---

### Payment Result (7.2) — iOS Platform

#### SwiftUI View

```swift
import SwiftUI

struct PaymentResultView: View {
    @Environment(\.dismiss) private var dismiss
    let paymentResult: PaymentResult

    var isSucceeded: Bool { paymentResult.status == .success }

    var body: some View {
        NavigationStack {
            VStack(spacing: 24) {
                // Status icon
                Image(systemName: isSucceeded ? "checkmark.circle.fill" : "xmark.circle.fill")
                    .font(.system(size: 64))
                    .foregroundColor(isSucceeded ? .green : .red)
                    .padding(.top, 32)

                Text(isSucceeded ? "Оплата прошла" : "Оплата не прошла")
                    .font(.title)
                    .fontWeight(.bold)

                // Details
                VStack(alignment: .leading, spacing: 8) {
                    DetailRow(label: "Сумма:", value: paymentResult.amountFormatted)
                    DetailRow(label: "Способ:", value: paymentResult.methodFormatted)
                    if isSucceeded {
                        DetailRow(label: "Дата:", value: paymentResult.dateFormatted)
                        Text("Чек отправлен на email")
                            .font(.caption)
                            .foregroundColor(.secondary)
                            .padding(.top, 4)
                    } else {
                        if let reason = paymentResult.errorReason {
                            DetailRow(label: "Причина:", value: reason)
                                .foregroundColor(.red)
                        }
                    }
                }
                .padding()
                .background(Color(.systemGray6))
                .cornerRadius(8)

                // Actions
                if isSucceeded {
                    VStack(spacing: 12) {
                        Button(action: { dismiss() }) {
                            Text("Перейти к техкарте")
                                .fontWeight(.bold)
                        }
                        .buttonStyle(.borderedProminent)
                        .controlSize(.large)

                        Button(action: { /* go to parts */ }) {
                            Text("🏪 Вернуться в каталог")
                        }
                        .buttonStyle(.bordered)
                        .controlSize(.large)

                        Button("На главную", role: .cancel) {
                            dismiss()
                        }
                        .font(.subheadline)
                    }
                    .padding(.horizontal)
                } else {
                    VStack(spacing: 12) {
                        Button(action: { /* retry payment */ }) {
                            Text("🔄 Попробовать снова")
                                .fontWeight(.bold)
                        }
                        .buttonStyle(.borderedProminent)
                        .controlSize(.large)

                        Button(action: { /* go to parts */ }) {
                            Text("🏪 Вернуться в каталог")
                        }
                        .buttonStyle(.bordered)
                        .controlSize(.large)

                        Button("Отмена", role: .cancel) {
                            dismiss()
                        }
                        .font(.subheadline)
                    }
                    .padding(.horizontal)
                }

                Spacer()
            }
            .navigationTitle("")
            .navigationBarHidden(true)
        }
    }
}

struct DetailRow: View {
    let label: String
    let value: String

    var body: some View {
        HStack(alignment: .top, spacing: 8) {
            Text(label)
                .fontWeight(.medium)
            Spacer()
            Text(value)
                .foregroundColor(.secondary)
        }
    }
}
```

#### ViewModel

```swift
struct PaymentResult: Identifiable {
    let id: String
    let status: PaymentStatus
    let amount: Double
    let method: String
    let date: Date
    let errorReason: String?
    let cardLast4: String?

    var amountFormatted: String {
        Int(amount).formatted(.currency(code: "RUB"))
    }

    var methodFormatted: String {
        if let last4 = cardLast4 {
            return "💳 Карта ****\(last4)"
        }
        return method
    }

    var dateFormatted: String {
        let formatter = DateFormatter()
        formatter.dateFormat = "d MMM yyyy, HH:mm"
        formatter.locale = Locale(identifier: "ru_RU")
        return formatter.string(from: date)
    }
}

enum PaymentStatus {
    case success
    case failed
}
```

---

### Payment History (7.3) — iOS Platform

#### SwiftUI View

```swift
import SwiftUI

struct PaymentHistoryView: View {
    @StateObject private var viewModel: PaymentHistoryViewModel
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            List {
                ForEach(viewModel.dateGroups, id: \.dateLabel) { group in
                    Section(header: Text(group.dateLabel)) {
                        ForEach(group.payments) { payment in
                            PaymentCardView(payment: payment)
                                .onTapGesture {
                                    if payment.status == .failed {
                                        viewModel.retryPayment(payment.id)
                                    }
                                }
                        }
                    }
                }

                if viewModel.payments.isEmpty {
                    Section {
                        VStack(spacing: 16) {
                            Text("Пока нет платежей.")
                            Button("Начать оплату") {
                                viewModel.navigateToPayment()
                            }
                            .buttonStyle(.borderedProminent)
                        }
                        .frame(maxWidth: .infinity)
                        .padding()
                    }
                }
            }
            .listStyle(.plain)
            .navigationTitle("История платежей")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarTrailing) {
                    Menu {
                        Button(action: { viewModel.applyFilters() }) {
                            Label("Фильтры", systemImage: "line.3.horizontal.decrease.circle")
                        }
                    } label: {
                        Image(systemName: "line.3.horizontal.decrease.circle")
                    }
                }
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button(action: { viewModel.openSupport() }) {
                        Image(systemName: "gearshape")
                    }
                }
            }
            .refreshable {
                await viewModel.loadPayments()
            }
        }
    }
}

// Payment card for List
struct PaymentCardView: View {
    let payment: PaymentItem

    var statusIcon: String {
        switch payment.status {
        case .success: return "checkmark.circle.fill"
        case .failed: return "xmark.circle.fill"
        case .pending: return "clock.fill"
        }
    }

    var statusColor: Color {
        switch payment.status {
        case .success: return .green
        case .failed: return .red
        case .pending: return .orange
        }
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack {
                Image(systemName: statusIcon)
                    .foregroundColor(statusColor)
                Text(payment.statusText)
                    .fontWeight(.medium)
                Spacer()
            }

            Text(payment.description)
                .font(.subheadline)

            HStack(spacing: 12) {
                Text(payment.amountFormatted)
                    .fontWeight(.semibold)
                Text(payment.methodFormatted)
                    .foregroundColor(.secondary)
                    .font(.caption)
                Text(payment.timeFormatted)
                    .foregroundColor(.secondary)
                    .font(.caption)
            }

            if let error = payment.errorReason {
                Text(error)
                    .font(.caption)
                    .foregroundColor(.red)
            }

            // Actions
            HStack(spacing: 12) {
                if payment.status == .success {
                    Button("Скачать чек") {
                        viewModel.downloadReceipt(payment.id)
                    }
                    .font(.subheadline)
                }
                if payment.status == .failed {
                    Button("Попробовать снова") {
                        viewModel.retryPayment(payment.id)
                    }
                    .font(.subheadline)
                    .foregroundColor(.blue)
                }
            }
        }
        .padding(.vertical, 4)
    }
}
```

#### ViewModel

```swift
class PaymentHistoryViewModel: ObservableObject {
    @Published var payments: [PaymentItem] = []
    @Published var dateGroups: [DateGroup] = []
    @Published var isLoading: Bool = false
    @Published var showError: Bool = false
    @Published var errorMessage: String = ""

    private let billingApi: BillingAPI

    init(billingApi: BillingAPI) {
        self.billingApi = billingApi
        loadPayments()
    }

    func loadPayments() {
        isLoading = true
        Task {
            do {
                let response = try await billingApi.getPaymentHistory()
                self.payments = response.payments
                self.dateGroups = groupByDate(response.payments)
            } catch {
                errorMessage = error.localizedDescription
                showError = true
            }
            isLoading = false
        }
    }

    func retryPayment(_ paymentId: String) {
        Task {
            do {
                _ = try await billingApi.retryPayment(paymentId)
                loadPayments()
            } catch {
                errorMessage = error.localizedDescription
                showError = true
            }
        }
    }

    func downloadReceipt(_ paymentId: String) {
        Task {
            do {
                let url = try await billingApi.downloadReceipt(paymentId)
                // Present share sheet with URL
            } catch {
                errorMessage = error.localizedDescription
                showError = true
            }
        }
    }

    private func groupByDate(_ payments: [PaymentItem]) -> [DateGroup] {
        // Group payments by date label: "Today", "Yesterday", "MMM dd"
        // Implementation uses Date components for grouping
        []
    }

    func applyFilters() {
        // Open filter panel
    }

    func openSupport() {
        // Open support menu
    }

    func navigateToPayment() {
        // Navigate to payment method screen
    }
}

struct PaymentItem: Identifiable {
    let id: String
    let status: PaymentStatus
    let amount: Double
    let method: String
    let date: Date
    let description: String
    let errorReason: String?
    let cardLast4: String?
}

struct DateGroup: Identifiable {
    let id: String
    let dateLabel: String
    let payments: [PaymentItem]
}
```

---

## Component Mapping

| Shared Spec Element | iOS SwiftUI Component | SF Symbol |
|---------------------|----------------------|-----------|
| Order summary | `VStack` with `HStack` rows | — |
| Payment method card | Custom `PaymentMethodRow` | `creditcard`, `mobile`, `apple.logo` |
| Success icon | `Image(systemName: "checkmark.circle.fill")` | `checkmark.circle.fill` |
| Error icon | `Image(systemName: "xmark.circle.fill")` | `xmark.circle.fill` |
| Pending icon | `Image(systemName: "clock.fill")` | `clock.fill` |
| Pay button | `Button` .borderedProminent | — |
| Retry button | `Button` .borderedProminent | `arrow.clockwise` |
| Receipt icon | `Image(systemName: "doc.plaintext")` | `doc.plaintext` |
| Support button | `Button(action: { openSupport() })` | `gearshape` |
| Loading | `ProgressView()` | `spinner` |
| Empty state | `VStack` with "Нет платежей" | `creditcard` |
| Filter icon | `Menu` with filter item | `line.3.horizontal.decrease.circle` |

---

## Navigation

| Action | Navigation Code |
|--------|----------------|
| Payment → Success | `dismiss()`, present `PaymentResultView(paymentResult: .success)` via sheet |
| Payment → Error | `dismiss()`, present `PaymentResultView(paymentResult: .failed)` via sheet |
| Result → TechCard | `dismiss()`, navigate to `TechCardView` |
| Result → Parts | `dismiss()`, navigate to `PartsListView` |
| Result → Dashboard | `dismiss()` |
| History → Payment | `dismiss()`, navigate to `PaymentMethodView` |
| Support | `.sheet(isPresented: $showSupport) { SupportMenuView() }` |

---

## Design Tokens (iOS)

| Token | SwiftUI Value | Source |
|-------|---------------|--------|
| Primary | `Color.blue` | `Color(.systemBlue)` |
| Success | `Color.green` | `Color(#22C55E)` |
| Warning | `Color.orange` | `Color(#EAB308)` |
| Error | `Color.red` | `Color(#EF4444)` |
| Text primary | `Color.primary` | System |
| Text secondary | `Color.secondary` | System |
| Radius S2 | `8` | `cornerRadius(8)` |
| Radius S4 | `16` | `cornerRadius(16)` |
| Spacing M4 | `16` | `spacing` |
| Spacing M8 | `32` | `spacing` |

---

## Implementation Checklist

- [ ] PaymentMethodView with NavigationStack
- [ ] PaymentResultView with success/error states
- [ ] PaymentHistoryView with date grouping
- [ ] ViewModel with ObservableObject pattern
- [ ] API client integration (URLSession + Codable)
- [ ] All 4 states: loading, empty, content, error
- [ ] SF Symbols for all icons
- [ ] Accessibility labels + hints
- [ ] Design tokens (colors, spacing, radius)
- [ ] Support button [⚙️] with SF Symbol `gearshape`
- [ ] Safe area handling
- [ ] Dark mode support (ColorScheme)
- [ ] Pull-to-refresh for payment history

---

## Test Coverage

| Test File | Tests | Status |
|-----------|-------|:------:|
| `AutoKulibinTests/PaymentMethodViewTests.swift` | Payment method selection | ⏳ |
| `AutoKulibinTests/PaymentResultViewTests.swift` | Success/error states | ⏳ |
| `AutoKulibinTests/PaymentHistoryViewTests.swift` | Date grouping, empty state | ⏳ |
| `AutoKulibinTests/PaymentMethodViewModelTests.swift` | Payment processing | ⏳ |
| `AutoKulibinTests/PaymentHistoryViewModelTests.swift` | Load, retry, download | ⏳ |
