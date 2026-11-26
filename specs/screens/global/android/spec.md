---
spec: global-android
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

# Global Screens — Android Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** Android (Jetpack Compose + Kotlin)

---

## Screen Implementation

### Dashboard / Home (0.1) — Android Platform

#### Composable Screen

```kotlin
@Composable
fun DashboardScreen(
    onNavigateBack: () -> Unit,
    onNavigateToDiagnosis: () -> Unit,
    onNavigateToCollections: () -> Unit,
    onNavigateToGarage: () -> Unit,
    onNavigateToTechCards: () -> Unit,
    onNavigateToProfile: () -> Unit,
    onNavigateToCarDetails: (Car) -> Unit,
    onOpenSupport: () -> Unit,
    viewModel: DashboardViewModel = hiltViewModel()
) {
    val state by viewModel.state.collectAsState()
    val primaryCar by viewModel.primaryCar.collectAsState()
    val lastDiagnoses by viewModel.lastDiagnoses.collectAsState()

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("АвтоКулибин") },
                actions = {
                    IconButton(onClick = onOpenSupport) {
                        Icon(
                            Icons.Filled.Settings,
                            contentDescription = "Support"
                        )
                    }
                }
            )
        },
        bottomBar = {
            BottomNavigation { currentRoute ->
                BottomNavigationItem(
                    icon = Icons.Filled.Search,
                    label = "Diag.",
                    selected = currentRoute == Routes.Dashboard,
                    onClick = onNavigateToDiagnosis
                )
                BottomNavigationItem(
                    icon = Icons.Filled.ShoppingCart,
                    label = "Collections",
                    selected = currentRoute == Routes.Collections,
                    onClick = onNavigateToCollections
                )
                BottomNavigationItem(
                    icon = Icons.Filled.DirectionsCar,
                    label = "Garage",
                    selected = currentRoute == Routes.Garage,
                    onClick = onNavigateToGarage
                )
                BottomNavigationItem(
                    icon = Icons.Filled.Description,
                    label = "TechCards",
                    selected = currentRoute == Routes.TechCards,
                    onClick = onNavigateToTechCards
                )
                BottomNavigationItem(
                    icon = Icons.Filled.Person,
                    label = "Profile",
                    selected = currentRoute == Routes.Profile,
                    onClick = onNavigateToProfile
                )
            }
        }
    ) { padding ->
        when (state) {
            is ScreenState.Loading -> CircularProgressIndicator(
                modifier = Modifier
                    .fillMaxSize()
                    .wrapContentSize(Alignment.Center)
            )
            is ScreenState.Empty -> EmptyScreen(
                icon = Icons.Filled.DirectionsCar,
                title = "No primary car",
                subtitle = "Add a car to get started",
                onAction = { /* navigate to add car */ }
            )
            is ScreenState.Content -> {
                val content = state as ScreenState.Content
                ScrollView(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(padding)
                        .padding(horizontal = 16.dp, vertical = 8.dp)
                ) {
                    // Primary car card
                    primaryCar?.let { car ->
                        CarCard(
                            car = car,
                            onClick = { onNavigateToCarDetails(car) }
                        )
                    }

                    Spacer(modifier = Modifier.height(16.dp))
                    HorizontalDivider()

                    // Quick actions
                    QuickActionsRow(
                        onDiagnosis = onNavigateToDiagnosis,
                        onCollections = onNavigateToCollections,
                        onTechCards = onNavigateToTechCards
                    )

                    Spacer(modifier = Modifier.height(16.dp))
                    HorizontalDivider()

                    // Recent diagnoses
                    if (lastDiagnoses.isNotEmpty()) {
                        Text(
                            text = "Recent Diagnoses:",
                            style = MaterialTheme.typography.headlineSmall,
                            modifier = Modifier.padding(vertical = 8.dp)
                        )
                        lastDiagnoses.take(2).forEach { diagnosis ->
                            DiagnosisListItem(
                                diagnosis = diagnosis,
                                onClick = { /* navigate to result */ }
                            )
                        }
                    }
                }
            }
            is ScreenState.Error -> ErrorScreen(
                message = (state as ScreenState.Error).message,
                onRetry = { viewModel.retry() }
            )
        }
    }
}
```

#### Component: Bottom Navigation

```kotlin
@Composable
fun BottomNavigation(
    currentRoute: String,
    onNavigateToDiagnosis: () -> Unit,
    onNavigateToCollections: () -> Unit,
    onNavigateToGarage: () -> Unit,
    onNavigateToTechCards: () -> Unit,
    onNavigateToProfile: () -> Unit
) {
    NavigationBar {
        NavigationBarItem(
            icon = { Icon(Icons.Filled.Search, contentDescription = "Dashboard") },
            label = { Text("Diag.") },
            selected = currentRoute == Routes.Dashboard,
            onClick = onNavigateToDiagnosis
        )
        NavigationBarItem(
            icon = { Icon(Icons.Filled.ShoppingCart, contentDescription = "Collections") },
            label = { Text("Collections") },
            selected = currentRoute == Routes.Collections,
            onClick = onNavigateToCollections
        )
        NavigationBarItem(
            icon = { Icon(Icons.Filled.DirectionsCar, contentDescription = "Garage") },
            label = { Text("Garage") },
            selected = currentRoute == Routes.Garage,
            onClick = onNavigateToGarage
        )
        NavigationBarItem(
            icon = { Icon(Icons.Filled.Description, contentDescription = "TechCards") },
            label = { Text("TechCards") },
            selected = currentRoute == Routes.TechCards,
            onClick = onNavigateToTechCards
        )
        NavigationBarItem(
            icon = { Icon(Icons.Filled.Person, contentDescription = "Profile") },
            label = { Text("Profile") },
            selected = currentRoute == Routes.Profile,
            onClick = onNavigateToProfile
        )
    }
}
```

#### ViewModel

```kotlin
@HiltViewModel
class DashboardViewModel @Inject constructor(
    private val apiClient: GlobalApi
) : ViewModel() {

    private val _state = MutableStateFlow<ScreenState>(ScreenState.Loading)
    val state: StateFlow<ScreenState> = _state

    private val _primaryCar = MutableStateFlow<Car?>(null)
    val primaryCar: StateFlow<Car?> = _primaryCar

    private val _lastDiagnoses = MutableStateFlow<List<Diagnosis>>(emptyList())
    val lastDiagnoses: StateFlow<List<Diagnosis>> = _lastDiagnoses

    sealed interface ScreenState {
        object Loading : ScreenState
        object Empty : ScreenState
        data class Content(val data: DashboardData) : ScreenState
        data class Error(val message: String) : ScreenState
    }

    init {
        viewModelScope.launch {
            try {
                _state.value = ScreenState.Loading
                val data = apiClient.getDashboard()
                _primaryCar.value = data.primaryCar
                _lastDiagnoses.value = data.lastDiagnoses
                _state.value = ScreenState.Content(data)
            } catch (e: Exception) {
                _state.value = ScreenState.Error(e.message ?: "Unknown error")
            }
        }
    }

    fun retry() {
        viewModelScope.launch {
            try {
                val data = apiClient.getDashboard()
                _primaryCar.value = data.primaryCar
                _lastDiagnoses.value = data.lastDiagnoses
                _state.value = ScreenState.Content(data)
            } catch (e: Exception) {
                _state.value = ScreenState.Error(e.message ?: "Unknown error")
            }
        }
    }
}
```

#### Component Mapping

| Shared Spec Element | Android Compose Component | Material Icon |
|---------------------|--------------------------|---------------|
| Primary button | `Button(onClick = {...}) { Text("Label") }` | — |
| Car card | Custom `CarCard` composable | `directions_car` |
| Quick action | `Button` with icon + text | `wrench_and_screwdriver`, `shopping_cart`, `description` |
| Diagnosis list item | `DiagnosisListItem` composable | `circle` (green/red) |
| Bottom nav | `NavigationBar` + `NavigationBarItem` | `search`, `shopping_cart`, `directions_car`, `description`, `person` |
| Loading | `CircularProgressIndicator()` | `progress_activity` |
| Empty state | `EmptyScreen` composable | `directions_car` / `inbox` |
| Error screen | `ErrorScreen` composable | `error` |
| Support button | `IconButton(onClick = { openSupport() })` | `settings` |

#### Navigation

| Action | Navigation Code |
|--------|----------------|
| Navigate to Diagnosis | `navController.navigate(Routes.DiagnosisSelectCar)` |
| Navigate to Collections | `navController.navigate(Routes.CollectionsList)` |
| Navigate to Garage | `navController.navigate(Routes.Garage)` |
| Navigate to TechCards | `navController.navigate(Routes.TechCardHistory)` |
| Navigate to Profile | `navController.navigate(Routes.Profile)` |
| Navigate to Car Details | `navController.navigate("${Routes.CarDetails}/$carId")` |
| Pop back stack | `navController.popBackStack()` or `navController.popBackStack(route, inclusive)` |
| Bottom nav selection | `navController.navigate(route) { popUpTo(navGraph.findRoute(Routes.Dashboard)) }` |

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
| `android/app/src/test/DashboardViewModelTests.kt` | TBD | ⏳ |
| `android/app/src/androidTest/DashboardScreenTests.kt` | Compose UI tests | ⏳ |
