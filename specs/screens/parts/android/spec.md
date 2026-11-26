---
spec: parts-android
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

# Parts Screens — Android Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** Android (Jetpack Compose + Kotlin)

---

## Screen Implementation

### Parts List (4.1) — Android Platform

```kotlin
@Composable
fun PartsListScreen(
    onNavigateToDetails: (String) -> Unit,
    onOpenSupport: () -> Unit,
    viewModel: PartsListViewModel = hiltViewModel()
) {
    val parts by viewModel.parts.collectAsState()

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Parts Selection") },
                actions = {
                    PopupMenu {
                        item("Share") { /* share */ }
                        item("Save") { /* save */ }
                    }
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
                .padding(16.dp)
        ) {
            // Filter bar
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(8.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                OutlinedTextField(
                    value = viewModel.searchQuery,
                    onValueChange = { viewModel.updateSearch(it) },
                    placeholder = { Text("Search parts...") },
                    modifier = Modifier.weight(1f),
                    leadingIcon = {
                        Icon(Icons.Filled.Search, contentDescription = null)
                    },
                    singleLine = true,
                    shape = RoundedCornerShape(16.dp)
                )

                FilterChip(text = "Brand", selected = false, onClick = { /* */ })
                FilterChip(text = "Price", selected = false, onClick = { /* */ })
                FilterChip(text = "Rating", selected = false, onClick = { /* */ })
            }

            Text(
                text = "${parts.size} results",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(top = 8.dp)
            )

            Spacer(modifier = Modifier.height(8.dp))

            // Parts list
            LazyColumn(
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                items(parts) { part ->
                    PartCard(part = part) {
                        onNavigateToDetails(part.id)
                    }
                }
            }
        }
    }
}

@Composable
fun PartCard(part: Part, onClick: () -> Unit) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onClick),
        shape = RoundedCornerShape(8.dp),
        colors = CardDefaults.cardColors(containerColor = Color(0xFFF9FAFB))
    ) {
        Column(modifier = Modifier.padding(16.dp)) {
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Icon(
                    imageVector = Icons.Filled.Build,
                    contentDescription = null,
                    tint = Color(0xFFFF9800)
                )
                Column {
                    Text(
                        text = part.name,
                        style = MaterialTheme.typography.titleMedium
                    )
                    Text(
                        text = "Art: ${part.article}",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            }

            Spacer(modifier = Modifier.height(8.dp))

            // Compatibility
            Text(
                text = "Compatibility: ${Math.round(part.compatibility * 100)}%",
                style = MaterialTheme.typography.bodySmall
            )
            LinearProgressIndicator(
                progress = { part.compatibility },
                modifier = Modifier.fillMaxWidth(),
                color = when {
                    part.compatibility >= 0.8 -> Color(0xFF22C55E)
                    part.compatibility >= 0.6 -> Color(0xFFEAB308)
                    else -> Color(0xFFEF4444)
                }
            )

            Spacer(modifier = Modifier.height(8.dp))

            Row(
                horizontalArrangement = Arrangement.spacedBy(12.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = "from ${part.priceFormatted}",
                    style = MaterialTheme.typography.titleMedium,
                    color = Color(0xFF22C55E)
                )

                Spacer(modifier = Modifier.weight(1f))

                TextButton(onClick = { /* compare */ }) {
                    Text("Compare")
                }
                TextButton(onClick = { /* details */ }) {
                    Text("Details")
                }
            }
        }
    }
}
```

### Part Details + Analogs (4.2) — Android Platform

```kotlin
@Composable
fun PartDetailScreen(
    partId: String,
    onNavigateBack: () -> Unit,
    onAddToCollection: () -> Unit,
    onOpenSupport: () -> Unit,
    viewModel: PartDetailViewModel = hiltViewModel()
) {
    val part by viewModel.part.collectAsState()
    val analogs by viewModel.analogs.collectAsState()

    Scaffold(
        topBar = {
            TopAppBar(
                navigationIcon = {
                    IconButton(onClick = onNavigateBack) {
                        Icon(Icons.Filled.ArrowBack, contentDescription = "Back")
                    }
                },
                title = { part?.let { Text(it.name) } ?: Text("Part Details") },
                actions = {
                    IconButton(onClick = onOpenSupport) {
                        Icon(Icons.Filled.Settings, contentDescription = "Support")
                    }
                }
            )
        }
    ) { padding ->
        if (part != null) {
            val p = part!!
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(padding)
                    .verticalScroll(rememberScrollState())
            ) {
                // Part image
                AsyncImage(
                    model = p.images.firstOrNull(),
                    contentDescription = "Part image",
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(200.dp)
                        .padding(16.dp),
                    contentScale = ContentScale.Crop
                )

                // Part info
                Column(modifier = Modifier.padding(horizontal = 16.dp)) {
                    Text(p.name, style = MaterialTheme.typography.titleLarge)
                    Text("Art: ${p.article}", style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)

                    Spacer(modifier = Modifier.height(12.dp))

                    DetailRow("Manufacturer", "${p.manufacturer} (${p.country})")
                    DetailRow("Price", p.priceFormatted)
                    DetailRow("In Stock", if (p.inStock) "Yes" else "No")
                    DetailRow("Rating", "⭐${p.rating}")

                    // Compatibility
                    Text(
                        text = "Compatibility: ${Math.round(p.compatibility * 100)}%",
                        style = MaterialTheme.typography.bodyMedium
                    )
                    LinearProgressIndicator(
                        progress = { p.compatibility },
                        modifier = Modifier.fillMaxWidth(),
                        color = if (p.compatibility >= 0.8) Color(0xFF22C55E) else Color(0xFFEAB308)
                    )
                }

                // Analogs section
                if (analogs.isNotEmpty()) {
                    Column(modifier = Modifier.padding(16.dp)) {
                        Text(
                            text = "ANALOGS (${analogs.size} items)",
                            style = MaterialTheme.typography.titleMedium
                        )
                        Spacer(modifier = Modifier.height(8.dp))
                        analogs.forEach { analog ->
                            AnalogCard(
                                analog = analog,
                                isSelected = viewModel.selectedAnalog == analog,
                                onClick = { viewModel.selectAnalog(analog) }
                            )
                        }
                    }
                }

                // Add to collection
                Button(
                    onClick = onAddToCollection,
                    enabled = !viewModel.isAdding,
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(16.dp)
                ) {
                    if (viewModel.isAdding) {
                        CircularProgressIndicator(
                            modifier = Modifier.size(24.dp),
                            strokeWidth = 2.dp
                        )
                    } else {
                        Text("Add to Collection")
                    }
                }
            }
        }
    }
}

@Composable
fun AnalogCard(analog: Analog, isSelected: Boolean, onClick: () -> Unit) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onClick)
            .background(
                color = if (isSelected) Color(0xFFF0FDF4) else Color.Transparent,
                shape = RoundedCornerShape(8.dp)
            )
            .padding(12.dp),
        horizontalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        Icon(
            imageVector = if (isSelected) Icons.Filled.CheckCircle else Icons.Filled.Circle,
            contentDescription = null,
            tint = if (isSelected) Color(0xFF22C55E) else Color.Gray
        )
        Column {
            Text(
                text = "${analog.article} · ${analog.priceFormatted}",
                style = MaterialTheme.typography.titleMedium
            )
            Text(
                text = "Compatibility: ${Math.round(analog.compatibility * 100)}%",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
        }
    }
}
```

### Collection View / Cart (4.3) — Android Platform

```kotlin
@Composable
fun CollectionScreen(
    onNavigateBack: () -> Unit,
    onNavigateToSave: () -> Unit,
    onNavigateToParts: () -> Unit,
    onOpenSupport: () -> Unit,
    viewModel: CollectionViewModel = hiltViewModel()
) {
    val items by viewModel.items.collectAsState()
    val totalPrice by viewModel.totalPrice.collectAsState()

    Scaffold(
        topBar = {
            TopAppBar(
                navigationIcon = {
                    IconButton(onClick = onNavigateBack) {
                        Icon(Icons.Filled.ArrowBack, contentDescription = "Back")
                    }
                },
                title = { Text("Parts Collection") },
                actions = {
                    PopupMenu {
                        item("Share") { /* share */ }
                    }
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
                .verticalScroll(rememberScrollState())
        ) {
            if (items.isEmpty()) {
                EmptyScreen(
                    icon = Icons.Filled.ShoppingCart,
                    title = "No parts selected",
                    subtitle = "Start selection to add parts",
                    onAction = onNavigateToParts
                )
            } else {
                // Items list
                items.forEach { item ->
                    CollectionItemRow(
                        item = item,
                        onQtyChange = { newQty ->
                            viewModel.updateQty(item.id, newQty)
                        }
                    )
                }

                // Total
                Surface(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(16.dp),
                    tonalElevation = 2.dp
                ) {
                    Text(
                        text = "Total: $totalPrice",
                        style = MaterialTheme.typography.headlineMedium,
                        modifier = Modifier.padding(16.dp)
                    )
                }

                // Save button
                Button(
                    onClick = onNavigateToSave,
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 16.dp)
                ) {
                    Text("Save as Collection")
                }

                // Continue selection
                OutlinedButton(
                    onClick = onNavigateToParts,
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 16.dp, vertical = 8.dp)
                ) {
                    Text("Continue Parts Selection")
                }
            }
        }
    }
}

@Composable
fun CollectionItemRow(
    item: CartItem,
    onQtyChange: (Int) -> Unit
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(16.dp)
            .background(Color(0xFFF9FAFB), RoundedCornerShape(8.dp)),
        horizontalArrangement = Arrangement.spacedBy(12.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Icon(Icons.Filled.Build, contentDescription = null, tint = Color(0xFFFF9800))

        Column(modifier = Modifier.weight(1f)) {
            Text(item.name, style = MaterialTheme.typography.titleMedium)
            Text("Art: ${item.article} · ${item.priceFormatted}", style = MaterialTheme.typography.bodySmall)
            LinearProgressIndicator(
                progress = { item.compatibility },
                modifier = Modifier.fillMaxWidth(),
                color = if (item.compatibility >= 0.8) Color(0xFF22C55E) else Color(0xFFEAB308)
            )
        }

        // Qty controls
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            IconButton(onClick = { onQtyChange(maxOf(1, item.qty - 1)) }) {
                Text("−", style = MaterialTheme.typography.titleLarge)
            }
            Text("${item.qty}", style = MaterialTheme.typography.titleMedium)
            IconButton(onClick = { onQtyChange(item.qty + 1) }) {
                Text("+", style = MaterialTheme.typography.titleLarge)
            }
        }
    }
}
```

### Save Collection (4.4) — Android Platform

```kotlin
@Composable
fun SaveCollectionDialog(
    onDismiss: () -> Unit,
    onSave: () -> Unit,
    viewModel: SaveCollectionViewModel = hiltViewModel()
) {
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Save Collection") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(16.dp)) {
                // Collection name
                OutlinedTextField(
                    value = viewModel.name,
                    onValueChange = {
                        if (it.length <= 100) {
                            viewModel.updateName(it)
                        }
                    },
                    label = { Text("Collection name") },
                    placeholder = { Text("[DD.MM] Name — Car") },
                    modifier = Modifier.fillMaxWidth()
                )
                if (viewModel.hasNameError) {
                    Text(
                        text = viewModel.nameError,
                        color = Color(0xFFEF4444),
                        style = MaterialTheme.typography.bodySmall
                    )
                }

                // Car
                Text("Car: ${viewModel.selectedCarName}", style = MaterialTheme.typography.bodyMedium)

                // Contents
                Text("Collection contents:", style = MaterialTheme.typography.titleMedium)
                viewModel.items.forEach { item ->
                    Row(
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Icon(
                            imageVector = Icons.Filled.CheckCircle,
                            contentDescription = null,
                            tint = Color(0xFF22C55E),
                            modifier = Modifier.size(16.dp)
                        )
                        Text(
                            text = "${item.name} (x${item.qty}) · ${item.priceFormatted} · ${item.lineTotalFormatted}",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }

                // Total
                Text(
                    text = "Total: ${viewModel.totalPriceFormatted}",
                    style = MaterialTheme.typography.titleMedium
                )
            }
        },
        confirmButton = {
            Button(
                onClick = onSave,
                enabled = viewModel.isValid
            ) {
                Text("Save Collection")
            }
        },
        dismissButton = {
            TextButton(onClick = onDismiss) {
                Text("Cancel")
            }
        }
    )
}
```

#### ViewModel

```kotlin
@HiltViewModel
class CollectionViewModel @Inject constructor(
    private val cartsApi: CartsApi,
    private val collectionsApi: CollectionsApi
) : ViewModel() {

    private val _items = MutableStateFlow<List<CartItem>>(emptyList())
    val items: StateFlow<List<CartItem>> = _items

    private val _totalPrice = MutableStateFlow(BigDecimal.ZERO)
    val totalPrice: StateFlow<BigDecimal> = _totalPrice

    private val _state = MutableStateFlow<ScreenState>(ScreenState.Loading)
    val state: StateFlow<ScreenState> = _state

    sealed interface ScreenState {
        object Loading : ScreenState
        object Empty : ScreenState
        data class Content(val items: List<CartItem>, val totalPrice: BigDecimal) : ScreenState
        data class Saving : ScreenState
        data class Error(val message: String) : ScreenState
    }

    init {
        loadCartItems()
    }

    private fun loadCartItems() {
        viewModelScope.launch {
            try {
                _state.value = ScreenState.Loading
                val result = cartsApi.getCartItems()
                _items.value = result.items
                _totalPrice.value = result.totalPrice
                _state.value = if (result.items.isEmpty()) ScreenState.Empty
                    else ScreenState.Content(result.items, result.totalPrice)
            } catch (e: Exception) {
                _state.value = ScreenState.Error(e.message ?: "Unknown error")
            }
        }
    }

    fun updateQty(itemId: String, qty: Int) {
        if (qty !in 1..99) return
        viewModelScope.launch {
            try {
                cartsApi.updateQty(itemId, qty)
                // Recalculate
            } catch (e: Exception) {
                _state.value = ScreenState.Error(e.message ?: "Update failed")
            }
        }
    }

    fun saveCollection() {
        _state.value = ScreenState.Saving
        viewModelScope.launch {
            try {
                val autoName = generateAutoName()
                collectionsApi.createCollection(
                    name = autoName,
                    carId = carId,
                    items = items.value.map { it.toCollectionItem() }
                )
                // Navigate to collections overview
            } catch (e: Exception) {
                _state.value = ScreenState.Error(e.message ?: "Save failed")
            }
        }
    }

    private fun generateAutoName(): String {
        val dateFormat = SimpleDateFormat("dd.MM", Locale.getDefault())
        val dateStr = dateFormat.format(Date())
        return "[$dateStr] Brakes — Camry 2020"
    }
}
```

#### Component Mapping

| Shared Spec Element | Android Compose Component | Material Icon |
|---------------------|--------------------------|---------------|
| Part card | Custom `PartCard` with `LinearProgressIndicator` | `build` |
| Filter chips | `FilterChip` (Material3) | — |
| Analog card | Custom `AnalogCard` | `check_circle`, `circle` |
| Collection item | Custom `CollectionItemRow` with qty buttons | `build` |
| Quantity buttons | `IconButton` with text (−/+) | — |
| Empty state | `EmptyScreen` composable | `shopping_cart` |
| Save dialog | `AlertDialog` | — |
| Loading | `CircularProgressIndicator()` | `progress_activity` |
| Error state | `ErrorScreen` composable | `error` |
| Support button | `IconButton(onClick = { openSupport() })` | `settings` |

#### Navigation

| Action | Navigation Code |
|--------|----------------|
| Diagnosis → Parts | `navController.navigate(Routes.PartsList)` |
| Parts → Details | `navController.navigate("${Routes.PartDetails}/$partId")` |
| Parts → Collection | After adding items → `navController.navigate(Routes.Collection)` |
| Collection → Save | `navController.navigate(Routes.SaveCollection)` |
| Save → Collections | After save → `navController.navigate(Routes.CollectionsList)` |
| Continue selection | `navController.popBackStack()` |
| Pop back stack | `navController.popBackStack()` |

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
| `android/app/src/test/PartsListViewModelTests.kt` | TBD | ⏳ |
| `android/app/src/test/PartDetailViewModelTests.kt` | TBD | ⏳ |
| `android/app/src/test/CollectionViewModelTests.kt` | TBD | ⏳ |
| `android/app/src/androidTest/PartsListScreenTests.kt` | Compose UI tests | ⏳ |
| `android/app/src/androidTest/CollectionViewScreenTests.kt` | Compose UI tests | ⏳ |
