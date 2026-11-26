# Template: Android Platform Screen Spec Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** Android (Jetpack Compose)
> **Governing Rule:** RULE-6 in GIGACODE.md

---

## Feature: {feature-name} — Android Platform

| Field | Value |
|-------|-------|
| **Base Spec** | `spec.md` |
| **Platform** | Android (Jetpack Compose + Kotlin) |
| **Implementation Status** | ⏳ Pending |
| **File Location** | `src/mobile/android/app/src/main/java/com/autokulibin/ui/screen/` |
| **Compose Version** | Material3 |
| **Navigation Pattern** | NavController + NavigationHost |
| **Icon System** | Material Icons (Icons.Filled.Settings, etc.) |

---

## Screen Implementation

### {Screen Title} ({Screen ID})

#### Composable Screen

```kotlin
@Composable
fun {ScreenCamelCase}Screen(
    onNavigateBack: () -> Unit,
    onOpenSupport: () -> Unit,
    viewModel: {Feature}ViewModel = hiltViewModel()
) {
    val state by viewModel.state.collectAsState()
    
    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("{Screen Title}") },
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
        when (state) {
            is ScreenState.Loading -> CircularProgressIndicator()
            is ScreenState.Empty -> EmptyScreen { /* action */ }
            is ScreenState.Content -> ContentScreen(
                data = (state as ScreenState.Content).data,
                onAction = { /* handle action */ }
            )
            is ScreenState.Error -> ErrorScreen(
                message = (state as ScreenState.Error).message,
                onRetry = { viewModel.retry() }
            )
        }
    }
}
```

#### ViewModel

```kotlin
@HiltViewModel
class {Feature}ViewModel @Inject constructor(
    private val apiClient: {Feature}Api
) : ViewModel() {
    
    private val _state = MutableStateFlow<ScreenState>(ScreenState.Loading)
    val state: StateFlow<ScreenState> = _state
    
    sealed interface ScreenState {
        object Loading : ScreenState
        object Empty : ScreenState
        data class Content(val data: {DataType}) : ScreenState
        data class Error(val message: String) : ScreenState
    }
    
    suspend fun {actionName}(params: {ParamType}) {
        try {
            _state.value = ScreenState.Loading
            val result = apiClient.{methodName}(params)
            _state.value = ScreenState.Content(result)
        } catch (e: Exception) {
            _state.value = ScreenState.Error(e.message ?: "Unknown error")
        }
    }
}
```

#### Component Mapping

| Shared Spec Element | Android Compose Component | Material Icon |
|---------------------|--------------------------|---------------|
| Primary button | `Button(onClick = {...}) { Text("Label") }` | — |
| Input field | `OutlinedTextField(value = ..., onValueChange = ..., placeholder = {...})` | — |
| Error banner | `SnackbarHost` / `Text(..., color = MaterialTheme.colorScheme.error)` | `error` |
| Loading | `CircularProgressIndicator()` | `progress_activity` |
| Empty state | `Column(horizontalAlignment = Alignment.CenterHorizontally)` | `folder_open` |
| Back button | `IconButton(onClick = { navController.popBackStack() })` | `arrow_back` |
| Support button | `IconButton(onClick = { openSupport() })` | `settings` |

#### Navigation

| Action | Navigation Code |
|--------|----------------|
| Navigate to {screen} | `navController.navigate(Route.{TargetRoute})` |
| Navigate with args | `navController.navigate("${Route.{TargetRoute}}/$argId")` |
| Pop back stack | `navController.popBackStack()` or `navController.popBackStack(route, inclusive)` |
| Bottom nav selection | `navController.navigate(route) { popUpTo(navGraph.findRoute(Routes.Home)) }` |

#### Accessibility

| Element | Accessibility | Code |
|---------|---------------|------|
| Screen | — | `.semantics { contentDescription = "screen-id" }` |
| Primary button | Label + hint | `.clickable { onClick() } .then({ contentDescription = "action label" })` |
| Input field | Label + value | `OutlinedTextField(label = { Text("Field") }, value = ..., onValueChange = {...})` |
| Error message | Announcement | `.announceForAccessibility(errorMessage)` |
| Loading state | Status | `.progressIndicator().then({ contentDescription = "Loading" })` |

#### Design Tokens (Android)

| Token | Compose Value | Source |
|-------|---------------|--------|
| Primary | `Color(0xFF1E40AF)` | `MaterialTheme.colorScheme.primary` |
| Success | `Color(0xFF22C55E)` | `MaterialTheme.colorScheme.success` |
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
| `android/app/src/test/{Feature}ViewModelTests.kt` | TBD | ⏳ |
| `android/app/src/androidTest/{Feature}ScreenTests.kt` | Compose UI tests | ⏳ |
