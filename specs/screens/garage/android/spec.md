---
spec: garage-android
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

# Garage Screens — Android Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** Android (Jetpack Compose + Kotlin)

---

## Screen Implementation

### Garage Overview (2.1) — Android Platform

#### Composable Screen

```kotlin
@Composable
fun GarageScreen(
    onNavigateToAddCar: () -> Unit,
    onNavigateToCarDetails: (Car) -> Unit,
    onOpenSupport: () -> Unit,
    viewModel: GarageViewModel = hiltViewModel()
) {
    val state by viewModel.state.collectAsState()
    val cars by viewModel.cars.collectAsState()
    val searchQuery by viewModel.searchQuery.collectAsState()

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Мои автомобили") },
                actions = {
                    IconButton(onClick = onNavigateToAddCar) {
                        Icon(Icons.Filled.Add, contentDescription = "Add car")
                    }
                    IconButton(onClick = onOpenSupport) {
                        Icon(Icons.Filled.Settings, contentDescription = "Support")
                    }
                }
            )
        }
    ) { padding ->
        when (state) {
            is ScreenState.Loading -> CircularProgressIndicator(
                modifier = Modifier.fillMaxSize().wrapContentSize(Alignment.Center)
            )
            is ScreenState.Empty -> EmptyScreen(
                icon = Icons.Filled.DirectionsCar,
                title = "У вас пока нет автомобилей",
                subtitle = "Добавьте первый автомобиль",
                onAction = onNavigateToAddCar
            )
            is ScreenState.Content -> {
                val content = state as ScreenState.Content
                Column(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(padding)
                        .padding(16.dp)
                ) {
                    // Search field
                    OutlinedTextField(
                        value = searchQuery,
                        onValueChange = { viewModel.updateSearch(it) },
                        placeholder = { Text("Поиск автомобиля...") },
                        modifier = Modifier.fillMaxWidth(),
                        leadingIcon = {
                            Icon(Icons.Filled.Search, contentDescription = null)
                        },
                        singleLine = true
                    )

                    Spacer(modifier = Modifier.height(16.dp))

                    // Car list
                    LazyColumn(
                        verticalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        items(cars) { car ->
                            CarCard(car = car) {
                                onNavigateToCarDetails(car)
                            }
                        }

                        // Add car card
                        item {
                            AddCarCard { onNavigateToAddCar() }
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

@Composable
fun CarCard(car: Car, onClick: () -> Unit) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onClick),
        shape = RoundedCornerShape(8.dp),
        colors = CardDefaults.cardColors(
            containerColor = Color(0xFFF9FAFB)
        )
    ) {
        Row(
            modifier = Modifier.padding(16.dp),
            horizontalArrangement = Arrangement.spacedBy(12.dp),
            verticalAlignment = Alignment.Top
        ) {
            Icon(
                imageVector = Icons.Filled.DirectionsCar,
                contentDescription = null,
                tint = MaterialTheme.colorScheme.primary
            )
            Column {
                Text(
                    text = "${car.make} ${car.model}",
                    style = MaterialTheme.typography.titleMedium
                )
                Text(
                    text = "${car.year} · ${car.engine ?: ""}",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
                car.licensePlate?.let { plate ->
                    Text(
                        text = "Гос: $plate",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
                Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                    if (car.isPrimary) {
                        Text(
                            text = "Основная",
                            style = MaterialTheme.typography.caption,
                            color = MaterialTheme.colorScheme.primary
                        )
                    }
                    if (car.diagnosisCount > 0) {
                        Text(
                            text = "${car.diagnosisCount} диагностики",
                            style = MaterialTheme.typography.caption,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
            }
        }
    }
}

@Composable
fun AddCarCard(onClick: () -> Unit) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onClick)
            .border(
                width = 1.dp,
                color = Color.Gray.copy(alpha = 0.3f),
                shape = RoundedCornerShape(8.dp),
                style = DashedStroke(width = 2.dp, dash = 8.dp, gap = 4.dp)
            ),
        shape = RoundedCornerShape(8.dp),
        colors = CardDefaults.cardColors(containerColor = Color.Transparent)
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(24.dp),
            horizontalArrangement = Arrangement.Center,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(
                text = "+ Добавить автомобиль",
                style = MaterialTheme.typography.titleMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
        }
    }
}
```

#### ViewModel

```kotlin
@HiltViewModel
class GarageViewModel @Inject constructor(
    private val carsApi: CarsApi
) : ViewModel() {

    private val _state = MutableStateFlow<ScreenState>(ScreenState.Loading)
    val state: StateFlow<ScreenState> = _state

    private val _cars = MutableStateFlow<List<Car>>(emptyList())
    val cars: StateFlow<List<Car>> = _cars

    private val _searchQuery = MutableStateFlow("")
    val searchQuery: StateFlow<String> = _searchQuery

    sealed interface ScreenState {
        object Loading : ScreenState
        object Empty : ScreenState
        data class Content(val cars: List<Car>) : ScreenState
        data class Error(val message: String) : ScreenState
    }

    init {
        loadCars()
    }

    fun loadCars() {
        viewModelScope.launch {
            try {
                _state.value = ScreenState.Loading
                val result = carsApi.getCarList(
                    query = searchQuery.value,
                    type = "mixed"
                )
                _cars.value = result.cars
                _state.value = if (result.cars.isEmpty()) ScreenState.Empty
                    else ScreenState.Content(result.cars)
            } catch (e: Exception) {
                _state.value = ScreenState.Error(e.message ?: "Unknown error")
            }
        }
    }

    fun updateSearch(query: String) {
        _searchQuery.value = query
        loadCars()
    }

    fun deleteCar(car: Car) {
        viewModelScope.launch {
            try {
                carsApi.deleteCar(car.id, newPrimaryId = null)
                loadCars()
            } catch (e: Exception) {
                _state.value = ScreenState.Error(e.message ?: "Delete failed")
            }
        }
    }

    fun retry() {
        loadCars()
    }
}
```

#### Component Mapping

| Shared Spec Element | Android Compose Component | Material Icon |
|---------------------|--------------------------|---------------|
| Car card | Custom `CarCard` composable | `directions_car` |
| Add car card | Custom `AddCarCard` with dashed border | — |
| Search field | `OutlinedTextField` with leading icon | `search` |
| Add button | `IconButton` | `add` |
| Loading | `CircularProgressIndicator()` | `progress_activity` |
| Empty state | `EmptyScreen` composable | `directions_car` / `inbox` |
| Error state | `ErrorScreen` composable | `error` |
| Support button | `IconButton(onClick = { openSupport() })` | `settings` |

#### Navigation

| Action | Navigation Code |
|--------|----------------|
| Garage → Add Car | `navController.navigate(Routes.AddCar)` |
| Car card → Details | `navController.navigate("${Routes.CarDetails}/$carId")` |
| Car Details → Diagnosis | `navController.navigate(Routes.DiagnosisSelectCar)` |
| Car Details → Delete | Custom dialog with confirmation |
| Pop back stack | `navController.popBackStack()` |
| Bottom nav | `navController.navigate(route) { popUpTo(navGraph.findRoute(Routes.Garage)) }` |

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
| `android/app/src/test/GarageViewModelTests.kt` | TBD | ⏳ |
| `android/app/src/androidTest/GarageScreenTests.kt` | Compose UI tests | ⏳ |
