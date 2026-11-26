---
spec: profile-android
version: "1.0.0"
status: approved
owner: Android Agent
approved_by: Product Owner
approved_date: "2026-11-13"
last_updated: "2026-11-13"
platform: android
base_spec: "../spec.md"
implementation_status: pending
file_location: "src/mobile/android/app/src/main/java/com/autokulibin/ui/screen/profile/"
compose_version: "Material3"
navigation_pattern: "NavController"
icon_system: "Material Icons"
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "Android platform spec created (pending implementation)"
---

# Profile Screens — Android Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** Android (Jetpack Compose + Kotlin)

---

## Screen Implementation

### View Profile (9.1) — Android Platform

#### Composable Screen

```kotlin
@Composable
fun ProfileScreen(
    onNavigateToEdit: () -> Unit,
    onOpenSupport: () -> Unit,
    viewModel: ProfileViewModel = hiltViewModel()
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
                    TextButton(onClick = onNavigateToEdit) {
                        Text("Edit")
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
            is ScreenState.Content -> {
                LazyColumn(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(padding)
                        .padding(16.dp),
                    verticalArrangement = Arrangement.spacedBy(16.dp)
                ) {
                    // Profile card
                    item {
                        ProfileCard(
                            name = s.name,
                            phone = s.maskedPhone,
                            modifier = Modifier.fillMaxWidth()
                        )
                    }

                    // Sections
                    item {
                        ProfileSection(title = "👤 Личные данные") {
                            ProfileRow(label = "Имя", value = s.name)
                            ProfileRow(label = "Email", value = s.email) { viewModel.goToEdit() }
                            ProfileRow(label = "Телефон", value = s.maskedPhone)
                        }
                    }

                    item {
                        ProfileSection(title = "🔐 Безопасность") {
                            ProfileRow(label = "Биометрия", value = "ON") { /* disabled toggle */ }
                            ProfileRow(label = "Сменить пароль", value = "→")
                            ProfileRow(label = "Активные сессии", value = "${s.sessionCount} активных")
                        }
                    }

                    item {
                        ProfileSection(title = "⚙️ Приложения") {
                            ProfileRow(label = "Уведомления", value = if (s.notificationsEnabled) "ON" else "OFF")
                        }
                    }

                    item {
                        ProfileSection(title = "") {
                            ProfileRow(label = "📖 Условия использования", value = "→")
                            ProfileRow(label = "🔒 Политика конфиденциальности", value = "→")
                            Text(
                                text = "Версия приложения: ${s.appVersion}",
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                        }
                    }

                    // Logout
                    item {
                        Button(
                            onClick = { viewModel.showLogoutDialog = true },
                            modifier = Modifier.fillMaxWidth(),
                            colors = ButtonDefaults.buttonColors(
                                containerColor = Color(0xFFEF4444)
                            ),
                            shape = RoundedCornerShape(8.dp)
                        ) {
                            Icon(
                                imageVector = Icons.Filled.ExitToApp,
                                contentDescription = null,
                                modifier = Modifier.size(20.dp)
                            )
                            Spacer(modifier = Modifier.width(8.dp))
                            Text("Выйти из аккаунта")
                        }
                    }
                }
            }
            is ScreenState.Error -> ErrorState(
                message = s.message,
                onRetry = { viewModel.loadProfile() }
            )
        }
    }

    // Logout dialog
    if (viewModel.showLogoutDialog) {
        LogoutConfirmationDialog(
            onConfirm = { viewModel.logout() },
            onCancel = { viewModel.showLogoutDialog = false }
        )
    }
}

@Composable
fun ProfileCard(
    name: String,
    phone: String,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier,
        shape = RoundedCornerShape(16.dp),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
    ) {
        Column(
            modifier = Modifier.padding(24.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            Icon(
                imageVector = Icons.Filled.PersonOutline,
                contentDescription = null,
                modifier = Modifier.size(64.dp),
                tint = MaterialTheme.colorScheme.onSurfaceVariant
            )
            Text(phone, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
            Text(name, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
        }
    }
}

@Composable
fun ProfileSection(title: String, content: @Composable () -> Unit) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(8.dp)
    ) {
        Column {
            if (title.isNotBlank()) {
                Text(
                    text = title,
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.SemiBold,
                    modifier = Modifier.padding(horizontal = 16.dp, vertical = 12.dp)
                )
            }
            content()
        }
    }
}

@Composable
fun ProfileRow(label: String, value: String, onClick: (() -> Unit)? = null) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .then(if (onClick != null) Modifier.clickable(onClick = onClick) else Modifier)
            .padding(horizontal = 16.dp, vertical = 12.dp),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically
    ) {
        Text(label, style = MaterialTheme.typography.bodyMedium)
        Text(value, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}

@Composable
fun LogoutConfirmationDialog(
    onConfirm: () -> Unit,
    onCancel: () -> Unit
) {
    AlertDialog(
        onDismissRequest = onCancel,
        icon = {
            Icon(
                imageVector = Icons.Filled.ExitToApp,
                contentDescription = null
            )
        },
        title = { Text("Выход") },
        text = {
            Column {
                Text("Выйти из аккаунта?")
                Text("Все сессии будут удалены.", style = MaterialTheme.typography.bodySmall)
            }
        },
        confirmButton = {
            TextButton(onClick = onConfirm) {
                Text("Выйти", color = Color(0xFFEF4444))
            }
        },
        dismissButton = {
            TextButton(onClick = onCancel) {
                Text("Отмена")
            }
        }
    )
}
```

#### ViewModel

```kotlin
@HiltViewModel
class ProfileViewModel @Inject constructor(
    private val authApi: AuthApi
) : ViewModel() {

    private val _state = MutableStateFlow<ScreenState>(ScreenState.Loading)
    val state: StateFlow<ScreenState> = _state

    var showLogoutDialog by mutableStateOf(false)

    fun loadProfile() {
        viewModelScope.launch {
            try {
                val profile = authApi.getProfile()
                _state.value = ScreenState.Content(
                    name = profile.name ?: "",
                    email = profile.email ?: "",
                    maskedPhone = maskPhone(profile.phone),
                    sessionCount = profile.sessionCount,
                    notificationsEnabled = true,
                    appVersion = "1.0.0 (42)"
                )
            } catch (e: Exception) {
                _state.value = ScreenState.Error(e.message ?: "Unknown error")
            }
        }
    }

    fun goToEdit() {
        // Navigate to EditProfileScreen
    }

    fun logout() {
        showLogoutDialog = false
        viewModelScope.launch {
            try {
                authApi.logout()
                // Clear tokens, navigate to login
            } catch (e: Exception) {
                // Show error
            }
        }
    }

    companion object {
        fun maskPhone(phone: String): String {
            if (phone.length <= 4) return phone
            val last4 = phone.takeLast(4)
            return "+7 (***)-**-$last4"
        }
    }
}

data class ProfileContent(
    val name: String,
    val email: String,
    val maskedPhone: String,
    val sessionCount: Int,
    val notificationsEnabled: Boolean,
    val appVersion: String
)

sealed interface ScreenState {
    object Loading : ScreenState
    data class Content(val data: ProfileContent) : ScreenState
    object Empty : ScreenState
    data class Error(val message: String) : ScreenState
}
```

---

### Edit Profile (9.2) — Android Platform

#### Composable Screen

```kotlin
@Composable
fun EditProfileScreen(
    onNavigateBack: () -> Unit,
    onOpenSupport: () -> Unit,
    viewModel: EditProfileViewModel = hiltViewModel()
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
                    TextButton(
                        onClick = { viewModel.saveProfile() },
                        enabled = viewModel.isValid && !viewModel.isSaving
                    ) {
                        Text("Сохранить")
                    }
                    IconButton(onClick = onOpenSupport) {
                        Icon(Icons.Filled.Settings, contentDescription = "Support")
                    }
                }
            )
        }
    ) { padding ->
        LazyColumn(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            // Avatar
            item {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Icon(
                        imageVector = Icons.Filled.PersonOutline,
                        contentDescription = null,
                        modifier = Modifier.size(48.dp),
                        tint = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                    TextButton(onClick = { /* open avatar picker */ }) {
                        Text("Изменить фото")
                    }
                }
            }

            // Name
            item {
                OutlinedTextField(
                    value = viewModel.name,
                    onValueChange = { viewModel.updateName(it) },
                    label = { Text("Имя") },
                    placeholder = { Text("Ivan Petrov") },
                    modifier = Modifier.fillMaxWidth(),
                    singleLine = true,
                    supportingText = {
                        if (viewModel.nameError.isNotBlank()) {
                            Text(viewModel.nameError, color = MaterialTheme.colorScheme.error)
                        }
                    }
                )
                Text("1–100 символов", style = MaterialTheme.typography.bodySmall)
            }

            // Email
            item {
                OutlinedTextField(
                    value = viewModel.email,
                    onValueChange = { viewModel.updateEmail(it) },
                    label = { Text("Email") },
                    placeholder = { Text("ivan@example.com") },
                    modifier = Modifier.fillMaxWidth(),
                    singleLine = true,
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Email),
                    supportingText = {
                        if (viewModel.emailError.isNotBlank()) {
                            Text(viewModel.emailError, color = MaterialTheme.colorScheme.error)
                        }
                    }
                )
            }

            // Phone (readonly)
            item {
                OutlinedTextField(
                    value = viewModel.maskedPhone,
                    onValueChange = { },
                    readOnly = true,
                    label = { Text("Телефон (нельзя изменить)") },
                    modifier = Modifier.fillMaxWidth(),
                    enabled = false,
                    supportingText = {
                        Text("Телефон привязан к SMS-аутентификации")
                    }
                )
            }

            // Save button
            item {
                Button(
                    onClick = { viewModel.saveProfile() },
                    enabled = viewModel.isValid && !viewModel.isSaving,
                    modifier = Modifier.fillMaxWidth(),
                    colors = ButtonDefaults.buttonColors(
                        disabledContainerColor = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.38f)
                    )
                ) {
                    if (viewModel.isSaving) {
                        CircularProgressIndicator(
                            modifier = Modifier.size(24.dp),
                            strokeWidth = 2.dp
                        )
                    } else {
                        Text("Сохранить изменения")
                    }
                }
            }
        }
    }
}
```

#### ViewModel

```kotlin
@HiltViewModel
class EditProfileViewModel @Inject constructor(
    private val authApi: AuthApi
) : ViewModel() {

    private val _name = MutableStateFlow("")
    private val _email = MutableStateFlow("")
    private val _maskedPhone = MutableStateFlow("")

    val name: StateFlow<String> = _name
    val email: StateFlow<String> = _email
    val maskedPhone: StateFlow<String> = _maskedPhone

    var nameError by mutableStateOf("")
    var emailError by mutableStateOf("")
    var isSaving by mutableStateOf(false)

    val isValid: Boolean
        get() = _name.value.isNotBlank() &&
                _name.value.length <= 100 &&
                _email.value.isValidEmail()

    fun updateName(newName: String) {
        _name.value = newName
        nameError = if (newName.isBlank()) "Имя не может быть пустым"
        else if (newName.length > 100) "Имя слишком длинное (макс. 100)"
        else ""
    }

    fun updateEmail(newEmail: String) {
        _email.value = newEmail
        emailError = if (!newEmail.isValidEmail()) "Неверный формат email"
        else ""
    }

    fun saveProfile() {
        if (!isValid) return
        isSaving = true

        viewModelScope.launch {
            try {
                authApi.updateProfile(name = _name.value, email = _email.value)
                isSaving = false
                // Navigate back to profile view
            } catch (e: Exception) {
                isSaving = false
                // Show error
            }
        }
    }

    private fun String.isValidEmail(): Boolean {
        val regex = Regex("^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$")
        return matches(regex)
    }
}
```

---

## Component Mapping

| Shared Spec Element | Android Compose Component | Material Icon |
|---------------------|--------------------------|---------------|
| Profile card | `ProfileCard` composable | `person_outline` |
| Sections | `ProfileSection` composable | — |
| Profile row | `ProfileRow` composable | — |
| Avatar | `Icon(Icons.Filled.PersonOutline)` | `person_outline` |
| Logout | `Button(role: .destructive)` | `exit_to_app` |
| Logout dialog | `AlertDialog` | `exit_to_app` |
| Edit button | `TextButton(onClick = { goToEdit() })` | `edit` |
| Save button | `TextButton(onClick = { saveProfile() })` | `check` |
| Support button | `IconButton(onClick = { openSupport() })` | `settings` |
| Loading | `CircularProgressIndicator()` | `progress_activity` |
| Error state | `ErrorState` composable | `error` |
| Toggle (disabled) | `Switch(enabled = false)` | — |

---

## Navigation

| Action | Navigation Code |
|--------|----------------|
| Profile → Edit | `navController.navigate(Routes.EditProfile)` |
| Edit → Profile | `navController.popBackStack()` |
| Logout | POST /logout → clear tokens → `navController.navigate(Routes.Login)` |
| Support | `navController.navigate(Routes.SupportMenu)` |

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

---

## Implementation Checklist

- [ ] ProfileScreen with Scaffold and LazyColumn
- [ ] EditProfileScreen with validation
- [ ] Logout AlertDialog
- [ ] ViewModel with StateFlow
- [ ] API client integration (Retrofit + kotlinx.serialization)
- [ ] All 4 states: loading, empty, content, error
- [ ] Material Icons for all icons
- [ ] Accessibility labels + content descriptions
- [ ] Design tokens (colors, spacing, shape)
- [ ] Support button [⚙️] with Material Icon `settings`
- [ ] Navigation graph route definition
- [ ] Error handling with retry
- [ ] Phone number readonly in edit mode

---

## Test Coverage

| Test File | Tests | Status |
|-----------|-------|:------:|
| `android/app/src/test/ProfileViewModelTests.kt` | Load profile | ⏳ |
| `android/app/src/test/EditProfileViewModelTests.kt` | Validate, save | ⏳ |
| `android/app/src/androidTest/ProfileScreenTests.kt` | Compose UI tests | ⏳ |
| `android/app/src/androidTest/EditProfileScreenTests.kt` | Form validation | ⏳ |
| `android/app/src/androidTest/LogoutTests.kt` | Logout flow | ⏳ |
