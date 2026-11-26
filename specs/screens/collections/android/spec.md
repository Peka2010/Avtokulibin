---
spec: collections-android
version: "1.0.0"
status: approved
owner: Android Agent
approved_by: Product Owner
approved_date: "2026-11-13"
last_updated: "2026-11-13"
platform: android
base_spec: "../spec.md"
implementation_status: pending
file_location: "src/mobile/android/app/src/main/java/com/autokulibin/ui/screen/collections/"
compose_version: "Material3"
navigation_pattern: "NavController"
icon_system: "Material Icons"
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "Android platform spec created (pending implementation)"
---

# Collections Screens — Android Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** Android (Jetpack Compose + Kotlin)

---

## Screen Implementation

### Collections List (5.1) — Android Platform

#### Composable Screen

```kotlin
@Composable
fun CollectionsListScreen(
    onNavigateToCreate: () -> Unit,
    onNavigateToDetails: (String) -> Unit,
    onOpenSupport: () -> Unit,
    viewModel: CollectionsListViewModel = hiltViewModel()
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
                    TextButton(onClick = onNavigateToCreate) {
                        Text("New", fontWeight = FontWeight.SemiBold)
                    }
                    IconButton(onClick = onOpenSupport) {
                        Icon(Icons.Filled.Settings, contentDescription = "Support")
                    }
                }
            )
        },
        snackbarHost = {
            SnackbarHost(hostState = viewModel.snackbarHostState) {
                Snackbar(
                    snackbarData = it,
                    action = {
                        TextButton(onClick = { viewModel.undoDelete() }) {
                            Text("Undo")
                        }
                    }
                )
            }
        }
    ) { padding ->
        when (val s = state) {
            is ScreenState.Loading -> CenterProgressIndicator()
            is ScreenState.Empty -> EmptyState(
                message = "У вас пока нет подборок.",
                actionLabel = "Создать новую подборку",
                onActionClick = onNavigateToCreate
            )
            is ScreenState.Content -> {
                LazyColumn(
                    modifier = Modifier.padding(padding),
                    verticalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    items(s.collections, key = { it.id }) { collection ->
                        CollectionCard(
                            collection = collection,
                            onOpen = { onNavigateToDetails(collection.id) },
                            onDelete = { viewModel.deleteCollection(collection.id) }
                        )
                    }
                }
            }
            is ScreenState.Error -> ErrorState(
                message = s.message,
                onRetry = { viewModel.loadCollections() }
            )
        }
    }
}

@Composable
fun CollectionCard(
    collection: CollectionItem,
    onOpen: () -> Unit,
    onDelete: () -> Unit
) {
    var showDelete by remember { mutableStateOf(false) }

    Card(
        modifier = Modifier
            .fillMaxWidth()
            .animateItem(),
        shape = RoundedCornerShape(8.dp),
        colors = CardDefaults.cardColors()
    ) {
        if (showDelete) {
            // Delete confirmation or swipe reveal
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(16.dp),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Column(modifier = Modifier.weight(1f)) {
                    Text(collection.name, style = MaterialTheme.typography.titleMedium)
                    Text("${collection.itemsCount} запчастей · ${collection.timeAgo}", style = MaterialTheme.typography.bodySmall)
                }
                Column(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Button(onClick = onOpen) { Text("Открыть") }
                    Button(
                        onClick = { onDelete(); showDelete = false },
                        colors = ButtonDefaults.buttonColors(containerColor = Color(0xFFEF4444))
                    ) { Text("Удалить") }
                }
            }
        } else {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(16.dp)
                    .clickable(onClick = onOpen),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Column {
                    Text(collection.name, style = MaterialTheme.typography.titleMedium)
                    Text("${collection.itemsCount} запчастей · ${collection.timeAgo}", style = MaterialTheme.typography.bodySmall)
                }
                TextButton(onClick = onOpen) { Text("Открыть") }
            }
        }
    }
}
```

#### ViewModel

```kotlin
@HiltViewModel
class CollectionsListViewModel @Inject constructor(
    private val collectionsApi: CollectionsApi
) : ViewModel() {

    private val _state = MutableStateFlow<ScreenState>(ScreenState.Loading)
    val state: StateFlow<ScreenState> = _state

    private val _deletedCollectionId = mutableStateOf<String?>(null)
    private var undoSnackbar: SnackbarHostState? = null
    val snackbarHostState = SnackbarHostState()

    var isUndoAvailable by mutableStateOf(false)

    fun loadCollections() {
        viewModelScope.launch {
            try {
                val response = collectionsApi.getCollections()
                _state.value = ScreenState.Content(response.collections)
            } catch (e: Exception) {
                _state.value = ScreenState.Error(e.message ?: "Unknown error")
            }
        }
    }

    fun deleteCollection(id: String) {
        viewModelScope.launch {
            try {
                collectionsApi.deleteCollection(id, undo = true)
                isUndoAvailable = true
                _deletedCollectionId.value = id

                val result = snackbarHostState.showSnackbar(
                    message = "Подборка удалена",
                    actionLabel = "Undo",
                    duration = SnackbarDuration.Short
                )

                if (result == SnackbarResult.ActionPerformed) {
                    undoDelete()
                } else {
                    // Permanent delete after timeout
                    collectionsApi.deleteCollection(id, permanent = true)
                }
            } catch (e: Exception) {
                snackbarHostState.showSnackbar("Ошибка удаления")
            }
        }
    }

    fun undoDelete() {
        val id = _deletedCollectionId.value ?: return
        viewModelScope.launch {
            try {
                collectionsApi.restoreCollection(id)
                loadCollections()
            } catch (e: Exception) {
                snackbarHostState.showSnackbar("Ошибка восстановления")
            }
            isUndoAvailable = false
        }
    }
}

sealed interface ScreenState {
    object Loading : ScreenState
    data class Content(val collections: List<CollectionItem>) : ScreenState
    object Empty : ScreenState
    data class Error(val message: String) : ScreenState
}
```

---

### Create Collection (5.2) — Android Platform

#### Composable Screen

```kotlin
@Composable
fun CreateCollectionScreen(
    onNavigateBack: () -> Unit,
    onOpenSupport: () -> Unit,
    viewModel: CreateCollectionViewModel = hiltViewModel()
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
        LazyColumn(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            item {
                // Name
                OutlinedTextField(
                    value = viewModel.name,
                    onValueChange = { viewModel.updateName(it) },
                    label = { Text("Название:") },
                    placeholder = { Text("Тормоза — Camry 2020") },
                    modifier = Modifier.fillMaxWidth(),
                    supportingText = {
                        if (viewModel.nameError.isNotEmpty()) {
                            Text(viewModel.nameError, color = MaterialTheme.colorScheme.error)
                        }
                    }
                )
            }

            item {
                // Car selection
                OutlinedTextField(
                    value = viewModel.selectedCarName,
                    onValueChange = { },
                    readOnly = true,
                    label = { Text("Автомобиль:") },
                    modifier = Modifier.fillMaxWidth(),
                    trailingIcon = {
                        TextButton(onClick = { viewModel.showCarPicker = true }) {
                            Text("Изменить")
                        }
                    }
                )
            }

            item {
                // Parts from diagnosis
                Text("Запчасти из диагностики:", style = MaterialTheme.typography.titleSmall)
                Column(modifier = Modifier.padding(top = 8.dp)) {
                    for (part in viewModel.diagnosisParts) {
                        Row(
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable {
                                    viewModel.togglePart(part.id)
                                },
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Checkbox(
                                checked = part.isSelected,
                                onCheckedChange = { viewModel.togglePart(part.id) }
                            )
                            Text(part.name, modifier = Modifier.padding(start = 8.dp))
                        }
                    }
                }
            }

            item {
                // Add parts manually
                TextButton(
                    onClick = { viewModel.navigateToParts() },
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Text("+ Добавить запчасти вручную")
                }
            }

            item {
                // Save button
                Button(
                    onClick = { viewModel.saveCollection() },
                    enabled = viewModel.isValid && !viewModel.isSaving,
                    modifier = Modifier.fillMaxWidth()
                ) {
                    if (viewModel.isSaving) {
                        CircularProgressIndicator(modifier = Modifier.size(24.dp), strokeWidth = 2.dp)
                    } else {
                        Text("Сохранить подборку")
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
class CreateCollectionViewModel @Inject constructor(
    private val collectionsApi: CollectionsApi
) : ViewModel() {

    private val _name = MutableStateFlow(generateAutoName())
    val name: StateFlow<String> = _name

    private val _selectedCarName = MutableStateFlow("Toyota Camry 2020")
    private val _selectedCarId = MutableStateFlow("")

    private val _diagnosisParts = MutableStateFlow<List<PartItem>>(emptyList())
    private val _selectedPartIds = mutableStateOf<Set<String>>(emptySet())

    private val _state = MutableStateFlow<ScreenState>(ScreenState.Loading)
    val state: StateFlow<ScreenState> = _state

    var isSaving by mutableStateOf(false)
    var nameError by mutableStateOf("")
    var showCarPicker by mutableStateOf(false)

    val isValid: Boolean
        get() = _name.value.isNotBlank() &&
                _name.value.length >= 3 &&
                _selectedCarId.value.isNotBlank() &&
                _selectedPartIds.value.isNotEmpty()

    fun updateName(newName: String) {
        _name.value = newName
        if (newName.isBlank() || newName.length < 3) {
            nameError = "Введите название подборки"
        } else {
            nameError = ""
        }
    }

    fun togglePart(partId: String) {
        val current = _selectedPartIds.value
        if (partId in current) {
            _selectedPartIds.value = current - partId
        } else {
            _selectedPartIds.value = current + partId
        }
    }

    fun saveCollection() {
        if (!isValid) return
        isSaving = true

        val items = _diagnosisParts.value.filter { part ->
            partId in _selectedPartIds.value
        }.map { part ->
            CollectionItemRequest(partId = part.id, qty = 1)
        }

        viewModelScope.launch {
            try {
                collectionsApi.createCollection(_name.value, _selectedCarId.value, items)
                isSaving = false
                _state.value = ScreenState.Success
            } catch (e: Exception) {
                isSaving = false
                _state.value = ScreenState.Error(e.message ?: "Unknown error")
            }
        }
    }

    companion object {
        fun generateAutoName(): String {
            val formatter = SimpleDateFormat("dd.MM", Locale("ru", "RU"))
            return "[${formatter.format(Date())}] Тормоза — Camry 2020"
        }
    }
}
```

---

### Collection Details (5.4 / S-41) — Android Platform

#### Composable Screen

```kotlin
@Composable
fun CollectionDetailScreen(
    collectionId: String,
    onNavigateBack: () -> Unit,
    onOpenSupport: () -> Unit,
    viewModel: CollectionDetailViewModel = hiltViewModel()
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
                    if (!viewModel.isEditing) {
                        TextButton(onClick = { viewModel.startEditing() }) {
                            Text("Edit")
                        }
                    } else {
                        TextButton(onClick = { viewModel.saveName() }) {
                            Text("Сохранить")
                        }
                        TextButton(onClick = { viewModel.cancelEdit() }) {
                            Text("Отмена")
                        }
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
                    // Title
                    item {
                        if (viewModel.isEditing) {
                            OutlinedTextField(
                                value = viewModel.editName,
                                onValueChange = { viewModel.editName = it },
                                modifier = Modifier.fillMaxWidth()
                            )
                        } else {
                            Text(
                                text = s.collection.name,
                                style = MaterialTheme.typography.headlineMedium,
                                fontWeight = FontWeight.Bold
                            )
                            Text(
                                text = "Создана: ${s.collection.createdAtFormatted} · ${s.items.size} запчастей",
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                            Text(
                                text = "Автомобиль: ${s.collection.carName}",
                                style = MaterialTheme.typography.bodyMedium
                            )
                        }
                    }

                    // Total
                    item {
                        Card(
                            modifier = Modifier.fillMaxWidth(),
                            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
                        ) {
                            Row(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .padding(16.dp),
                                horizontalArrangement = Arrangement.SpaceBetween
                            ) {
                                Text("Итого:", fontWeight = FontWeight.Bold)
                                Text(s.collection.totalPriceFormatted, fontWeight = FontWeight.Bold)
                            }
                        }
                    }

                    // Items
                    items(s.items, key = { it.id }) { item ->
                        CollectionItemRow(
                            item = item,
                            onRemove = { viewModel.removeItem(item.id) }
                        )
                    }
                }
            }
            is ScreenState.Error -> ErrorState(
                message = s.message,
                onRetry = { viewModel.loadCollection() }
            )
        }
    }
}

@Composable
fun CollectionItemRow(
    item: CollectionItemDetail,
    onRemove: () -> Unit
) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(8.dp)
    ) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(item.name, style = MaterialTheme.typography.titleMedium)
            Text("Арт: ${item.article} · ${item.priceFormatted} · x${item.qty}", style = MaterialTheme.typography.bodySmall)

            // Compatibility bar
            LinearProgressIndicator(
                progress = item.compatibility,
                modifier = Modifier
                    .fillMaxWidth()
                    .height(6.dp)
                    .padding(vertical = 4.dp),
                trackColor = MaterialTheme.colorScheme.surfaceVariant,
                color = MaterialTheme.colorScheme.primary
            )
            Text("Совместимость: ${item.compatibilityPercent}%", style = MaterialTheme.typography.bodySmall)

            TextButton(onClick = onRemove) {
                Text("Убрать", color = MaterialTheme.colorScheme.error)
            }
        }
    }
}
```

#### ViewModel

```kotlin
@HiltViewModel
class CollectionDetailViewModel @Inject constructor(
    @Assisted private val collectionId: String,
    private val collectionsApi: CollectionsApi
) : ViewModel() {

    private val _state = MutableStateFlow<ScreenState>(ScreenState.Loading)
    val state: StateFlow<ScreenState> = _state

    var isEditing by mutableStateOf(false)
    var editName by mutableStateOf("")

    fun loadCollection() {
        viewModelScope.launch {
            try {
                val result = collectionsApi.getCollection(collectionId)
                _state.value = ScreenState.Content(result)
                editName = result.collection.name
            } catch (e: Exception) {
                _state.value = ScreenState.Error(e.message ?: "Unknown error")
            }
        }
    }

    fun startEditing() { isEditing = true }
    fun cancelEdit() { isEditing = false }

    fun saveName() {
        if (editName.isBlank() || editName.length < 3) return
        val currentState = (_state.value as? ScreenState.Content)?.collection ?: return
        viewModelScope.launch {
            try {
                collectionsApi.renameCollection(currentState.id, editName)
                loadCollection()
            } catch (e: Exception) {
                _state.value = ScreenState.Error(e.message ?: "Unknown error")
            }
        }
    }

    fun removeItem(itemId: String) {
        val currentState = (_state.value as? ScreenState.Content) ?: return
        viewModelScope.launch {
            try {
                collectionsApi.removeItem(currentState.collection.id, itemId)
                loadCollection()
            } catch (e: Exception) {
                _state.value = ScreenState.Error(e.message ?: "Unknown error")
            }
        }
    }
}
```

---

## Component Mapping

| Shared Spec Element | Android Compose Component | Material Icon |
|---------------------|--------------------------|---------------|
| Collection card | `CollectionCard` composable | — |
| Create form | `LazyColumn` with `OutlinedTextField` | — |
| Parts checkbox | `Checkbox` | — |
| Delete icon | `Icons.Filled.Delete` | `delete` |
| Support button | `IconButton(onClick = { openSupport() })` | `settings` |
| Loading | `CircularProgressIndicator()` | `progress_activity` |
| Empty state | `EmptyState` composable | `inbox` |
| Retry icon | `Icons.Filled.Refresh` | `refresh` |

---

## Navigation

| Action | Navigation Code |
|--------|----------------|
| List → Create | `navController.navigate(Routes.CreateCollection)` |
| List → Details | `navController.navigate("collection_details/$collectionId")` |
| Create → List | `navController.popBackStack()` |
| Details → Parts | `navController.navigate(Routes.PartsSearch)` |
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

- [ ] CollectionsListScreen with Scaffold and LazyColumn
- [ ] CreateCollectionScreen with Form fields and validation
- [ ] CollectionDetailScreen with inline editing
- [ ] Delete toast with Snackbar (5-second undo)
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
| `android/app/src/test/CollectionsListViewModelTests.kt` | Load, delete, restore | ⏳ |
| `android/app/src/test/CreateCollectionViewModelTests.kt` | Create, validate | ⏳ |
| `android/app/src/test/CollectionDetailViewModelTests.kt` | Edit, remove item | ⏳ |
| `android/app/src/androidTest/CollectionsListScreenTests.kt` | Compose UI tests | ⏳ |
| `android/app/src/androidTest/CollectionDetailScreenTests.kt` | Compose UI tests | ⏳ |
