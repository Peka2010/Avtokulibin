---
spec: billing-android
version: "1.0.0"
status: approved
owner: Android Agent
approved_by: Product Owner
approved_date: "2026-11-13"
last_updated: "2026-11-13"
platform: android
base_spec: "../spec.md"
implementation_status: pending
file_location: "src/mobile/android/app/src/main/java/com/autokulibin/ui/screen/billing/"
compose_version: "Material3"
navigation_pattern: "NavController"
icon_system: "Material Icons"
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "Android platform spec created (pending implementation)"
---

# Billing Screens — Android Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** Android (Jetpack Compose + Kotlin)

---

## Screen Implementation

### Payment Method Selection (7.1) — Android Platform

#### Composable Screen

```kotlin
@Composable
fun PaymentMethodScreen(
    onNavigateToResult: (PaymentResult) -> Unit,
    onNavigateBack: () -> Unit,
    onOpenSupport: () -> Unit,
    viewModel: PaymentMethodViewModel = hiltViewModel()
) {
    val state by viewModel.state.collectAsState()

    Scaffold(
        topBar = {
            TopAppBar(
                navigationIcon = {
                    IconButton(onClick = onNavigateBack) {
                        Icon(Icons.Filled.ArrowBack, contentDescription = "Back")
                    }
                },
                actions = {
                    IconButton(onClick = onOpenSupport) {
                        Icon(Icons.Filled.Settings, contentDescription = "Support")
                    }
                }
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(24.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            // Diagnosis label
            Text(
                text = viewModel.diagnosisLabel,
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )

            // Order summary
            Card(
                modifier = Modifier.fillMaxWidth(),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
            ) {
                Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    SummaryRow(label = "Запчасти:", value = viewModel.partsCostFormatted)
                    SummaryRow(label = "Работы:", value = viewModel.worksCostFormatted)
                    Divider(modifier = Modifier.padding(vertical = 4.dp))
                    SummaryRow(label = "Итого:", value = viewModel.totalFormatted, isTotal = true)
                }
            }

            // Payment method selection
            Text("Способ оплаты:", style = MaterialTheme.typography.titleMedium)

            RadioButtonRow(
                selected = viewModel.selectedMethod == PaymentMethodType.CARD,
                onClick = { viewModel.selectMethod(PaymentMethodType.CARD) },
                icon = Icons.Filled.Payment,
                label = "Банковская карта",
                secondaryLabel = "****4567 (Основная)"
            )

            RadioButtonRow(
                selected = viewModel.selectedMethod == PaymentMethodType.SBP,
                onClick = { viewModel.selectMethod(PaymentMethodType.SBP) },
                icon = Icons.Filled.PhoneAndroid,
                label = "СБП",
                secondaryLabel = "Быстрый перевод"
            )

            RadioButtonRow(
                selected = viewModel.selectedMethod == PaymentMethodType.APPLE_PAY,
                onClick = { viewModel.selectMethod(PaymentMethodType.APPLE_PAY) },
                icon = Icons.Filled.Apps,
                label = "Apple Pay",
                secondaryLabel = "Biometric confirmation"
            )

            // Pay button
            Button(
                onClick = { viewModel.processPayment() },
                enabled = !viewModel.isProcessing,
                modifier = Modifier.fillMaxWidth(),
                colors = ButtonDefaults.buttonColors(
                    disabledContainerColor = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.38f)
                )
            ) {
                if (viewModel.isProcessing) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(24.dp),
                        strokeWidth = 2.dp
                    )
                } else {
                    Text("Оплатить ${viewModel.totalFormatted}")
                }
            }

            Text(
                text = "🔒 Данные защищены шифрованием",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.align(Alignment.CenterHorizontally)
            )

            if (state is ScreenState.Error) {
                Text(
                    text = (state as ScreenState.Error).message,
                    color = MaterialTheme.colorScheme.error
                )
            }
        }
    }
}

@Composable
fun RadioButtonRow(
    selected: Boolean,
    onClick: () -> Unit,
    icon: ImageVector,
    label: String,
    secondaryLabel: String
) {
    Surface(
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onClick),
        tonalElevation = if (selected) 2.dp else 0.dp,
        colors = SurfaceDefaults.colors(
            containerColor = if (selected)
                MaterialTheme.colorScheme.primaryContainer.copy(alpha = 0.3f)
            else MaterialTheme.colorScheme.surface
        ),
        shape = RoundedCornerShape(8.dp),
        border = BorderStroke(
            width = 1.dp,
            color = if (selected) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.outline.copy(alpha = 0.2f)
        )
    ) {
        Row(
            modifier = Modifier.padding(16.dp),
            horizontalArrangement = Arrangement.spacedBy(12.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            RadioButton(
                selected = selected,
                onClick = onClick
            )
            Icon(
                imageVector = icon,
                contentDescription = null,
                modifier = Modifier.size(24.dp),
                tint = MaterialTheme.colorScheme.onSurface
            )
            Column(modifier = Modifier.weight(1f)) {
                Text(label, style = MaterialTheme.typography.bodyLarge)
                Text(secondaryLabel, style = MaterialTheme.typography.bodySmall)
            }
        }
    }
}

@Composable
fun SummaryRow(label: String, value: String, isTotal: Boolean = false) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.SpaceBetween
    ) {
        Text(
            text = label,
            style = if (isTotal) MaterialTheme.typography.titleMedium else MaterialTheme.typography.bodyMedium,
            fontWeight = if (isTotal) FontWeight.Bold else FontWeight.Normal
        )
        Text(
            text = value,
            style = if (isTotal) MaterialTheme.typography.titleMedium else MaterialTheme.typography.bodyMedium,
            fontWeight = if (isTotal) FontWeight.Bold else FontWeight.Normal
        )
    }
}
```

#### ViewModel

```kotlin
@HiltViewModel
class PaymentMethodViewModel @Inject constructor(
    private val billingApi: BillingApi
) : ViewModel() {

    private val _partsCost = MutableStateFlow(5300.0)
    private val _worksCost = MutableStateFlow(2000.0)
    private val _selectedMethod = MutableStateFlow(PaymentMethodType.SBP)
    private val _state = MutableStateFlow<ScreenState>(ScreenState.Loading)
    private val _isProcessing = mutableStateOf(false)
    private val _diagnosisLabel = mutableStateOf("Диагностика: Износ тормозных колодок")

    val state: StateFlow<ScreenState> = _state
    val partsCost: StateFlow<Double> = _partsCost
    val worksCost: StateFlow<Double> = _worksCost
    val selectedMethod: StateFlow<PaymentMethodType> = _selectedMethod
    val diagnosisLabel: String get() = _diagnosisLabel.value

    val isProcessing: Boolean get() = _isProcessing.value

    val total: Double
        get() = _partsCost.value + _worksCost.value

    val totalFormatted: String
        get() = String.format(Locale("ru", "RU"), " %,.0f ₽", total).replace(' ', ' ')

    val partsCostFormatted: String
        get() = String.format(Locale("ru", "RU"), " %,.0f ₽", _partsCost.value).replace(' ', ' ')

    val worksCostFormatted: String
        get() = String.format(Locale("ru", "RU"), " %,.0f ₽", _worksCost.value).replace(' ', ' ')

    fun selectMethod(method: PaymentMethodType) {
        _selectedMethod.value = method
    }

    fun processPayment() {
        if (_isProcessing.value) return
        if (total <= 0) return

        _isProcessing.value = true
        val idempotencyKey = "bk_${UUID.randomUUID()}"

        viewModelScope.launch {
            try {
                val result = billingApi.pay(
                    amount = total,
                    paymentMethod = selectedMethod.value,
                    idempotencyKey = idempotencyKey
                )
                _state.value = ScreenState.Success
                _isProcessing.value = false
                // Navigate to result screen
            } catch (e: Exception) {
                _state.value = ScreenState.Error(e.message ?: "Unknown error")
                _isProcessing.value = false
            }
        }
    }
}

enum class PaymentMethodType {
    CARD, SBP, APPLE_PAY
}
```

---

### Payment Result (7.2) — Android Platform

#### Composable Screen

```kotlin
@Composable
fun PaymentResultScreen(
    paymentResult: PaymentResult,
    onNavigateToTechCard: () -> Unit,
    onNavigateToParts: () -> Unit,
    onNavigateHome: () -> Unit,
    onRetry: () -> Unit,
    onOpenSupport: () -> Unit,
    viewModel: PaymentResultViewModel = hiltViewModel()
) {
    Scaffold(
        topBar = {
            TopAppBar(
                navigationIcon = {
                    IconButton(onClick = onNavigateHome) {
                        Icon(Icons.Filled.ArrowBack, contentDescription = "Back")
                    }
                }
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(24.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(24.dp)
        ) {
            // Status icon
            Icon(
                imageVector = if (paymentResult.succeeded) Icons.Filled.CheckCircle else Icons.Filled.Cancel,
                contentDescription = null,
                modifier = Modifier.size(64.dp),
                tint = if (paymentResult.succeeded) Color(0xFF22C55E) else Color(0xFFEF4444)
            )

            Text(
                text = if (paymentResult.succeeded) "Оплата прошла" else "Оплата не прошла",
                style = MaterialTheme.typography.headlineSmall,
                fontWeight = FontWeight.Bold
            )

            // Details card
            Card(
                modifier = Modifier.fillMaxWidth(),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
            ) {
                Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    DetailRow("Сумма:", paymentResult.amountFormatted)
                    DetailRow("Способ:", paymentResult.methodFormatted)
                    if (paymentResult.succeeded) {
                        DetailRow("Дата:", paymentResult.dateFormatted)
                        Text(
                            "Чек отправлен на email",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    } else {
                        paymentResult.errorReason?.let { reason ->
                            Text(
                                "Причина: $reason",
                                color = MaterialTheme.colorScheme.error
                            )
                        }
                    }
                }
            }

            // Action buttons
            Column(modifier = Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                if (paymentResult.succeeded) {
                    Button(
                        onClick = onNavigateToTechCard,
                        modifier = Modifier.fillMaxWidth(),
                        colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.primary)
                    ) {
                        Text("Перейти к техкарте", fontWeight = FontWeight.Bold)
                    }
                    OutlinedButton(
                        onClick = onNavigateToParts,
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        Text("🏪 Вернуться в каталог")
                    }
                    TextButton(onClick = onNavigateHome) {
                        Text("На главную")
                    }
                } else {
                    Button(
                        onClick = onRetry,
                        modifier = Modifier.fillMaxWidth(),
                        colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.primary)
                    ) {
                        Text("🔄 Попробовать снова", fontWeight = FontWeight.Bold)
                    }
                    OutlinedButton(
                        onClick = onNavigateToParts,
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        Text("🏪 Вернуться в каталог")
                    }
                    TextButton(onClick = onNavigateHome) {
                        Text("Отмена")
                    }
                }
            }

            Spacer(modifier = Modifier.weight(1f))
        }
    }
}

@Composable
fun DetailRow(label: String, value: String) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.SpaceBetween
    ) {
        Text(label, fontWeight = FontWeight.Medium)
        Text(value, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}
```

#### Data Models

```kotlin
data class PaymentResult(
    val id: String,
    val succeeded: Boolean,
    val amount: Double,
    val method: String,
    val date: Date,
    val errorReason: String?,
    val cardLast4: String?
) {
    val amountFormatted: String
        get() = String.format(Locale("ru", "RU"), " %,.0f ₽", amount).replace(' ', ' ')

    val methodFormatted: String
        get() = cardLast4?.let { "💳 Карта ****$it" } ?: method

    val dateFormatted: String
        get() {
            val formatter = SimpleDateFormat("d MMM yyyy, HH:mm", Locale("ru", "RU"))
            return formatter.format(date)
        }
}
```

---

### Payment History (7.3) — Android Platform

#### Composable Screen

```kotlin
@Composable
fun PaymentHistoryScreen(
    onNavigateToPayment: () -> Unit,
    onOpenSupport: () -> Unit,
    viewModel: PaymentHistoryViewModel = hiltViewModel()
) {
    val state by viewModel.state.collectAsState()

    Scaffold(
        topBar = {
            TopAppBar(
                navigationIcon = {
                    IconButton(onClick = { /* go back */ }) {
                        Icon(Icons.Filled.ArrowBack, contentDescription = "Back")
                    }
                },
                actions = {
                    IconButton(onClick = { viewModel.applyFilters() }) {
                        Icon(Icons.Filled.FilterList, contentDescription = "Filter")
                    }
                    IconButton(onClick = onOpenSupport) {
                        Icon(Icons.Filled.Settings, contentDescription = "Support")
                    }
                }
            )
        }
    ) { padding ->
        when (val s = state) {
            is ScreenState.Loading -> CenterProgressIndicator()
            is ScreenState.Empty -> EmptyState(
                message = "Пока нет платежей.",
                actionLabel = "Начать оплату",
                onActionClick = onNavigateToPayment
            )
            is ScreenState.Content -> {
                LazyColumn(
                    modifier = Modifier.padding(padding),
                    verticalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    s.groups.forEach { group ->
                        item(key = group.dateLabel) {
                            Text(
                                text = group.dateLabel,
                                style = MaterialTheme.typography.labelMedium,
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                                modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp)
                            )
                        }
                        items(group.payments, key = { it.id }) { payment ->
                            PaymentCard(
                                payment = payment,
                                onDownloadReceipt = { viewModel.downloadReceipt(payment.id) },
                                onRetry = { viewModel.retryPayment(payment.id) }
                            )
                        }
                    }
                }
            }
            is ScreenState.Error -> ErrorState(
                message = s.message,
                onRetry = { viewModel.loadPayments() }
            )
        }
    }
}

@Composable
fun PaymentCard(
    payment: PaymentItem,
    onDownloadReceipt: () -> Unit,
    onRetry: () -> Unit
) {
    val statusIcon = when (payment.status) {
        PaymentStatus.SUCCESS -> Icons.Filled.CheckCircle
        PaymentStatus.FAILED -> Icons.Filled.Cancel
        PaymentStatus.PENDING -> Icons.Filled.Schedule
    }
    val statusColor = when (payment.status) {
        PaymentStatus.SUCCESS -> Color(0xFF22C55E)
        PaymentStatus.FAILED -> Color(0xFFEF4444)
        PaymentStatus.PENDING -> Color(0xFFEAB308)
    }

    Card(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
        shape = RoundedCornerShape(8.dp),
        border = BorderStroke(
            width = 1.dp,
            color = when (payment.status) {
                PaymentStatus.SUCCESS -> Color(0xFF22C55E)
                PaymentStatus.FAILED -> Color(0xFFEF4444)
                PaymentStatus.PENDING -> Color(0xFFEAB308)
            }
        )
    ) {
        Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            // Header
            Row(verticalAlignment = Alignment.CenterVertically) {
                Icon(
                    imageVector = statusIcon,
                    contentDescription = null,
                    tint = statusColor
                )
                Spacer(modifier = Modifier.width(8.dp))
                Text(
                    text = payment.statusText,
                    style = MaterialTheme.typography.bodyMedium,
                    fontWeight = FontWeight.Medium
                )
            }

            // Body
            Text(payment.description, style = MaterialTheme.typography.bodyMedium)
            Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                Text(payment.amountFormatted, fontWeight = FontWeight.SemiBold)
                Text(payment.methodFormatted, style = MaterialTheme.typography.bodySmall)
                Text(payment.timeFormatted, style = MaterialTheme.typography.bodySmall)
            }

            payment.errorReason?.let { reason ->
                Text(reason, color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall)
            }

            // Actions
            if (payment.status == PaymentStatus.SUCCESS) {
                TextButton(onClick = onDownloadReceipt) {
                    Text("Скачать чек")
                }
            }
            if (payment.status == PaymentStatus.FAILED) {
                TextButton(onClick = onRetry) {
                    Text("Попробовать снова")
                }
            }
        }
    }
}

data class PaymentItem(
    val id: String,
    val status: PaymentStatus,
    val amount: Double,
    val method: String,
    val date: Date,
    val description: String,
    val errorReason: String?,
    val cardLast4: String?
) {
    val amountFormatted: String
        get() = String.format(Locale("ru", "RU"), " %,.0f ₽", amount).replace(' ', ' ')
    val methodFormatted: String
        get() = cardLast4?.let { "💳 Карта ****$it" } ?: method
    val timeFormatted: String
        get() {
            val formatter = SimpleDateFormat("HH:mm", Locale("ru", "RU"))
            return formatter.format(date)
        }
    val statusText: String
        get() = when (status) {
            PaymentStatus.SUCCESS -> "Оплата прошла"
            PaymentStatus.FAILED -> "Оплата отклонена"
            PaymentStatus.PENDING -> "Ожидание"
        }
}

enum class PaymentStatus { SUCCESS, FAILED, PENDING }
```

#### ViewModel

```kotlin
@HiltViewModel
class PaymentHistoryViewModel @Inject constructor(
    private val billingApi: BillingApi
) : ViewModel() {

    private val _state = MutableStateFlow<ScreenState>(ScreenState.Loading)
    val state: StateFlow<ScreenState> = _state

    fun loadPayments() {
        viewModelScope.launch {
            try {
                val response = billingApi.getPaymentHistory()
                val groups = response.payments.groupBy { payment ->
                    val formatter = SimpleDateFormat("d MMM yyyy", Locale("ru", "RU"))
                    formatter.format(payment.date)
                }.map { (date, payments) ->
                    DateGroup(date, payments)
                }
                _state.value = ScreenState.Content(groups)
            } catch (e: Exception) {
                _state.value = ScreenState.Error(e.message ?: "Unknown error")
            }
        }
    }

    fun retryPayment(paymentId: String) {
        viewModelScope.launch {
            try {
                billingApi.retryPayment(paymentId)
                loadPayments()
            } catch (e: Exception) {
                _state.value = ScreenState.Error(e.message ?: "Unknown error")
            }
        }
    }

    fun downloadReceipt(paymentId: String) {
        viewModelScope.launch {
            try {
                val url = billingApi.downloadReceipt(paymentId)
                // Download file
            } catch (e: Exception) {
                _state.value = ScreenState.Error(e.message ?: "Unknown error")
            }
        }
    }

    fun applyFilters() {
        // Open filter panel
    }
}

data class DateGroup(val dateLabel: String, val payments: List<PaymentItem>)

sealed interface ScreenState {
    object Loading : ScreenState
    data class Content(val groups: List<DateGroup>) : ScreenState
    object Empty : ScreenState
    data class Error(val message: String) : ScreenState
}
```

---

## Component Mapping

| Shared Spec Element | Android Compose Component | Material Icon |
|---------------------|--------------------------|---------------|
| Order summary | `Card` with `SummaryRow` | — |
| Payment method radio | `RadioButtonRow` custom composable | `payment`, `phone_android`, `apps` |
| Success icon | `Icons.Filled.CheckCircle` | `check_circle` |
| Error icon | `Icons.Filled.Cancel` | `cancel` |
| Pending icon | `Icons.Filled.Schedule` | `schedule` |
| Pay button | `Button` | — |
| Retry button | `TextButton` | `refresh` |
| Receipt icon | `Icons.Filled.Download` | `download` |
| Support button | `IconButton(onClick = { openSupport() })` | `settings` |
| Loading | `CircularProgressIndicator()` | `progress_activity` |
| Empty state | `EmptyState` composable | `payments` |
| Filter icon | `Icons.Filled.FilterList` | `filter_list` |

---

## Navigation

| Action | Navigation Code |
|--------|----------------|
| Payment → Success | `navController.navigate("payment_result/success/{paymentId}")` |
| Payment → Error | `navController.navigate("payment_result/failed/{paymentId}")` |
| Result → TechCard | `navController.navigate("techcard/{id}")` |
| Result → Parts | `navController.navigate("parts")` |
| Result → Dashboard | `navController.navigate("dashboard")` with popUpTo |
| History → Payment | `navController.navigate("payment_method")` |
| Support | `navController.navigate("support_menu")` |

---

## Design Tokens (Android)

| Token | Compose Value | Source |
|-------|---------------|--------|
| Primary | `Color(0xFF1E40AF)` | `MaterialTheme.colorScheme.primary` |
| Success | `Color(0xFF22C55E)` | `MaterialTheme.colorScheme.success` |
| Warning | `Color(0xFFEAB308)` | `MaterialTheme.colorScheme.warning` |
| Error | `Color(0xFFEF4444)` | `MaterialTheme.colorScheme.error` |
| Text primary | `Color(0xFF111827)` | `MaterialTheme.colorScheme.onSurface` |
| Text secondary | `Color(0xFF6B7280)` | `MaterialTheme.colorScheme.onSurfaceVariant` |
| Radius S2 | `8.dp` | `RoundedCornerShape(8.dp)` |
| Radius S4 | `16.dp` | `RoundedCornerShape(16.dp)` |
| Spacing M4 | `16.dp` | `MaterialTheme.spacing` |
| Spacing M8 | `32.dp` | `MaterialTheme.spacing` |

---

## Implementation Checklist

- [ ] PaymentMethodScreen with Scaffold and TopAppBar
- [ ] PaymentResultScreen with success/error states
- [ ] PaymentHistoryScreen with date grouping and LazyColumn
- [ ] ViewModel with StateFlow
- [ ] API client integration (Retrofit + kotlinx.serialization)
- [ ] All 4 states: loading, empty, content, error
- [ ] Material Icons for all icons
- [ ] Accessibility labels + content descriptions
- [ ] Design tokens (colors, spacing, shape)
- [ ] Support button [⚙️] with Material Icon `settings`
- [ ] Navigation graph route definition
- [ ] Error handling with retry

---

## Test Coverage

| Test File | Tests | Status |
|-----------|-------|:------:|
| `android/app/src/test/PaymentMethodViewModelTests.kt` | Payment processing | ⏳ |
| `android/app/src/test/PaymentHistoryViewModelTests.kt` | Load, retry, download | ⏳ |
| `android/app/src/androidTest/PaymentMethodScreenTests.kt` | Compose UI tests | ⏳ |
| `android/app/src/androidTest/PaymentHistoryScreenTests.kt` | Compose UI tests | ⏳ |
