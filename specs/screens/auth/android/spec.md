---
spec: auth-android
version: "1.0.0"
status: approved
owner: Android Agent
approved_by: Product Owner
approved_date: "2026-11-13"
last_updated: "2026-11-13"
platform: android
base_spec: "../spec.md"
implementation_status: pending
file_location: "src/mobile/android/app/src/main/java/com/autokulibin/ui/screen/"
compose_version: "Material3"
navigation_pattern: "NavController"
icon_system: "Material Icons"
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "Android platform spec created (pending implementation)"
---

# Auth Screens — Android Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** Android (Jetpack Compose + Kotlin)

---

## Screen Implementation

### Phone Number Entry (1.1) — Android Platform

#### Composable Screen

```kotlin
@Composable
fun PhoneEntryScreen(
    onNavigateToSms: (String) -> Unit,
    onOpenSupport: () -> Unit,
    viewModel: PhoneEntryViewModel = hiltViewModel()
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
                .padding(32.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(24.dp)
        ) {
            // Logo
            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                Icon(
                    imageVector = Icons.Filled.DirectionsCar,
                    contentDescription = null,
                    modifier = Modifier.size(64.dp),
                    tint = MaterialTheme.colorScheme.primary
                )
                Text(
                    text = "AutoKulibin",
                    style = MaterialTheme.typography.headlineMedium
                )
            }

            Text(
                text = "Введите номер телефона",
                style = MaterialTheme.typography.titleLarge
            )
            Text(
                text = "Для входа или регистрации",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )

            // Phone input group
            OutlinedTextField(
                value = viewModel.phoneNumber,
                onValueChange = {
                    if (it.all { c -> c.isDigit() } && it.length <= 10) {
                        viewModel.updatePhoneNumber(it)
                    }
                },
                placeholder = { Text("Введите номер") },
                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Phone),
                keyboardActions = KeyboardActions(
                    onDone = { viewModel.submit() }
                ),
                modifier = Modifier.fillMaxWidth(),
                leadingIcon = {
                    Row(
                        horizontalArrangement = Arrangement.Center,
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Text("RU", fontSize = 12.sp)
                        Spacer(modifier = Modifier.width(4.dp))
                        Text("+7", fontWeight = FontWeight.Bold)
                    }
                },
                singleLine = true,
                colors = OutlinedTextFieldDefaults.colors(
                    focusedBorderColor = if (viewModel.isInvalid) Color.Red else MaterialTheme.colorScheme.primary,
                    unfocusedBorderColor = Color.Gray.copy(alpha = 0.3f)
                )
            )

            Text(
                text = "Введите номер в формате E.164\nНапример: +7 999 123-45-67",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )

            // Submit button
            Button(
                onClick = { viewModel.submit() },
                enabled = viewModel.isValid && !viewModel.isSubmitting && !viewModel.isRateLimited,
                modifier = Modifier.fillMaxWidth(),
                colors = ButtonDefaults.buttonColors(
                    disabledContainerColor = Color.Gray
                )
            ) {
                if (viewModel.isSubmitting) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(24.dp),
                        strokeWidth = 2.dp
                    )
                } else {
                    Text("Отправить код")
                }
            }

            if (viewModel.isRateLimited) {
                Text(
                    text = "Отправить повторно через ${viewModel.retryAfter}",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            }

            Text(
                text = "Нажимая \"Отправить\", вы соглашаетесь с условиями использования",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant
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
```

### SMS Code Entry (1.2) — Android Platform

```kotlin
@Composable
fun SMSCodeEntryScreen(
    onNavigateToGarage: () -> Unit,
    onOpenSupport: () -> Unit,
    viewModel: SMSCodeEntryViewModel = hiltViewModel(),
    maskedPhone: String = ""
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
                .padding(32.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(24.dp)
        ) {
            Text(
                text = "Введите код из SMS",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.SemiBold
            )

            Text(
                text = maskedPhone,
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )

            // 6-digit code inputs
            Row(
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                for (i in 0 until 6) {
                    CodeDigitBox(
                        text = viewModel.digits[i],
                        isError = viewModel.isError && i == viewModel.errorIndex
                    )
                }
            }

            if (viewModel.isPasted) {
                Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                    Icon(
                        imageVector = Icons.Filled.ContentPasteGo,
                        contentDescription = null,
                        modifier = Modifier.size(16.dp)
                    )
                    Text(
                        text = "Code pasted from clipboard",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.primary
                    )
                }
            }

            // Resend button
            TextButton(
                onClick = { viewModel.resendCode() },
                enabled = !viewModel.resending && viewModel.canResend
            ) {
                if (viewModel.resending) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(16.dp),
                        strokeWidth = 2.dp
                    )
                } else {
                    Text("Отправить код повторно через ${viewModel.resendCooldown}")
                }
            }

            // Verify button
            Button(
                onClick = { viewModel.verify() },
                enabled = viewModel.isComplete && !viewModel.isSubmitting,
                modifier = Modifier.fillMaxWidth()
            ) {
                if (viewModel.isSubmitting) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(24.dp),
                        strokeWidth = 2.dp
                    )
                } else {
                    Text("Подтвердить")
                }
            }

            // Attempt counter
            val filled = 6 - viewModel.remainingAttempts
            Text(
                text = "попыток осталось: ${"█".repeat(maxOf(0, filled))}${"░".repeat(minOf(6, viewModel.remainingAttempts))}",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )

            Text(
                text = "Не пришёл код? Позвоните нам",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.clickable { viewModel.openSupportWithPreFilledContext() }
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
fun CodeDigitBox(text: String?, isError: Boolean) {
    Box(
        modifier = Modifier
            .size(44.dp, 48.dp)
            .border(
                width = if (isError) 2.dp else 1.dp,
                color = if (isError) Color.Red else Color.Gray.copy(alpha = 0.3f),
                shape = RoundedCornerShape(8.dp)
            ),
        contentAlignment = Alignment.Center
    ) {
        if (text != null) {
            Text(
                text = text,
                style = MaterialTheme.typography.titleLarge.copy(fontWeight = FontWeight.SemiBold)
            )
        }
    }
}
```

#### ViewModel

```kotlin
@HiltViewModel
class PhoneEntryViewModel @Inject constructor(
    private val authApi: AuthApi
) : ViewModel() {

    private val _phoneNumber = MutableStateFlow("")
    val phoneNumber: StateFlow<String> = _phoneNumber

    private val _state = MutableStateFlow<ScreenState>(ScreenState.Loading)
    val state: StateFlow<ScreenState> = _state

    var isSubmitting by mutableStateOf(false)
    var isRateLimited by mutableStateOf(false)
    var retryAfter by mutableStateOf("")
    var isInvalid by mutableStateOf(false)

    val isValid: Boolean
        get() = _phoneNumber.value.length == 10

    fun updatePhoneNumber(value: String) {
        _phoneNumber.value = value
        isInvalid = false
    }

    fun submit() {
        if (!isValid) {
            isInvalid = true
            return
        }
        if (isRateLimited) return

        isSubmitting = true
        viewModelScope.launch {
            try {
                val phone = "+7${_phoneNumber.value}"
                authApi.sendSms(phone = phone)
                isSubmitting = false
                // Navigate to SMS entry
            } catch (e: Exception) {
                _state.value = ScreenState.Error(e.message ?: "Unknown error")
                isSubmitting = false
            }
        }
    }
}

@HiltViewModel
class SMSCodeEntryViewModel @Inject constructor(
    private val authApi: AuthApi
) : ViewModel() {

    private val _digits = MutableStateFlow(Array(6) { "" })
    val digits: StateFlow<Array<String>> = _digits

    private val _state = MutableStateFlow<ScreenState>(ScreenState.Loading)
    val state: StateFlow<ScreenState> = _state

    var isSubmitting by mutableStateOf(false)
    var resending by mutableStateOf(false)
    var resendCooldown by mutableStateOf("00:30")
    var canResend by mutableStateOf(false)
    var remainingAttempts by mutableStateOf(5)
    var isError by mutableStateOf(false)
    var errorIndex by mutableStateOf(0)
    var isPasted by mutableStateOf(false)

    val isComplete: Boolean
        get() = _digits.value.all { it.isNotEmpty() }

    val code: String
        get() = _digits.value.joinToString("")

    fun setDigit(index: Int, char: String?) {
        if (char != null && !char.all { it.isDigit() }) return
        val newDigits = _digits.value.copyOf()
        newDigits[index] = char ?: ""
        _digits.value = newDigits

        // Auto-advance
        if (char != null && index < 5) {
            // Focus next field
        }

        // Auto-submit
        if (isComplete) {
            viewModelScope.launch { verify() }
        }
    }

    fun verify() {
        if (!isComplete || remainingAttempts <= 0) return
        isSubmitting = true
        viewModelScope.launch {
            try {
                authApi.verifyCode(phone = "+7", code = code)
                isSubmitting = false
                // Navigate to garage
            } catch (e: Exception) {
                isError = true
                errorIndex = 0
                remainingAttempts--
                isSubmitting = false
            }
        }
    }

    fun resendCode() {
        if (!canResend) return
        resending = true
        viewModelScope.launch {
            try {
                authApi.sendSms(phone = "+7")
                resending = false
                startResendCooldown()
            } catch (e: Exception) {
                resending = false
            }
        }
    }

    private fun startResendCooldown() {
        var seconds = 30
        CoroutineScope(Dispatchers.Main).launch {
            while (seconds > 0) {
                delay(1000)
                seconds--
                resendCooldown = String.format("00:%02d", seconds)
                if (seconds <= 0) canResend = true
            }
        }
    }
}
```

#### Component Mapping

| Shared Spec Element | Android Compose Component | Material Icon |
|---------------------|--------------------------|---------------|
| Logo | `Icon(Icons.Filled.DirectionsCar)` | `directions_car` |
| Phone input | `OutlinedTextField` with `.keyboardType(Phone)` | — |
| Code digit box | Custom `CodeDigitBox` | — |
| Submit button | `Button` | — |
| Resend button | `TextButton` | `arrow_circle_right` |
| Loading | `CircularProgressIndicator()` | `progress_activity` |
| Error state | `Text` in error color | `error` |
| Empty state | `EmptyScreen` composable | `inbox` |
| Support button | `IconButton(onClick = { openSupport() })` | `settings` |

#### Navigation

| Action | Navigation Code |
|--------|----------------|
| Phone → SMS | `navController.navigate(Routes.SmsCodeEntry)` |
| SMS → Garage | After JWT success → `navController.navigate(Routes.Garage)` |
| Back from Phone | `navController.popBackStack()` |
| Deep link | `navController.navigate(Routes.PhoneEntry)` |

#### Design Tokens (Android)

| Token | Compose Value | Source |
|-------|---------------|--------|
| Primary | `Color(0xFF1E40AF)` | `MaterialTheme.colorScheme.primary` |
| Success | `Color(0xFF22C55E)` | `MaterialTheme.colorScheme.success` |
| Warning | `Color(0xFFEAB308)` | `MaterialTheme.colorScheme.warning` |
| Error | `Color(0xFFEF4444)` | `MaterialTheme.colorScheme.error` |
| Text primary | `Color(0xFF111827)` | `MaterialTheme.colorScheme.onSurface` |
| Text secondary | `Color(0xFF6B7280)` | `MaterialTheme.colorScheme.onSurfaceVariant` |
| Radius S2 | `8.dp` | `shapeCalculator()` |
| Radius S4 | `16.dp` | `shapeCalculator()` |
| Spacing M4 | `16.dp` | `MaterialTheme.spacing` |

---

## Implementation Checklist

- [ ] @Composable screen function with Scaffold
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
| `android/app/src/test/PhoneEntryViewModelTests.kt` | TBD | ⏳ |
| `android/app/src/test/SMSCodeEntryViewModelTests.kt` | TBD | ⏳ |
| `android/app/src/androidTest/PhoneEntryScreenTests.kt` | Compose UI tests | ⏳ |
| `android/app/src/androidTest/SMSCodeEntryScreenTests.kt` | Compose UI tests | ⏳ |
