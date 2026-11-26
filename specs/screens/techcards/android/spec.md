---
spec: techcards-android
version: "1.0.0"
status: approved
owner: Android Agent
approved_by: Product Owner
approved_date: "2026-11-13"
last_updated: "2026-11-13"
platform: android
base_spec: "../spec.md"
implementation_status: pending
file_location: "src/mobile/android/app/src/main/java/com/autokulibin/ui/screen/techcards/"
compose_version: "Material3"
navigation_pattern: "NavController"
icon_system: "Material Icons"
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "Android platform spec created (pending implementation)"
---

# TechCards Screens — Android Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** Android (Jetpack Compose + Kotlin)

---

## Screen Implementation

### Generate TechCard (6.1) — Android Platform

#### Composable Screen

```kotlin
@Composable
fun GenerateTechCardScreen(
    onNavigateToView: (String) -> Unit,
    onOpenSupport: () -> Unit,
    viewModel: GenerateTechCardViewModel = hiltViewModel()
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
        when (val s = state) {
            is ScreenState.Loading -> CenterProgressIndicator()
            is ScreenState.Content -> {
                Column(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(padding)
                        .padding(16.dp),
                    verticalArrangement = Arrangement.spacedBy(16.dp)
                ) {
                    // Diagnosis and car info
                    Text(viewModel.diagnosisLabel, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    Text(viewModel.carName, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)

                    Text("Выберите подборку:", style = MaterialTheme.typography.titleMedium)

                    // Collection cards
                    LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        items(s.collections, key = { it.id }) { collection ->
                            CollectionSelectCard(
                                collection = collection,
                                isSelected = viewModel.selectedCollectionId == collection.id,
                                onClick = { viewModel.selectCollection(collection.id) }
                            )
                        }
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
fun CollectionSelectCard(
    collection: CollectionItem,
    isSelected: Boolean,
    onClick: () -> Unit
) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onClick),
        shape = RoundedCornerShape(8.dp),
        colors = CardDefaults.cardColors(
            containerColor = if (isSelected)
                MaterialTheme.colorScheme.primaryContainer.copy(alpha = 0.2f)
            else MaterialTheme.colorScheme.surface
        ),
        border = BorderStroke(
            1.dp,
            if (isSelected) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.outline.copy(alpha = 0.2f)
        )
    ) {
        Row(
            modifier = Modifier.padding(16.dp),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Column {
                Text(collection.name, style = MaterialTheme.typography.titleMedium)
                Text("${collection.itemsCount} запчастей · ${collection.totalPriceFormatted}", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            Icon(
                imageVector = if (isSelected) Icons.Filled.CheckCircle else Icons.Filled.RadioButtonUnchecked,
                contentDescription = null,
                tint = if (isSelected) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurfaceVariant
            )
        }
    }
}
```

#### ViewModel

```kotlin
@HiltViewModel
class GenerateTechCardViewModel @Inject constructor(
    private val techcardsApi: TechcardsApi
) : ViewModel() {

    private val _state = MutableStateFlow<ScreenState>(ScreenState.Loading)
    val state: StateFlow<ScreenState> = _state

    var diagnosisLabel by mutableStateOf("Диагностика: Износ тормозных колодок")
    var carName by mutableStateOf("Toyota Camry 2020")
    var selectedCollectionId by mutableStateOf<String?>(null)

    fun selectCollection(collectionId: String) {
        selectedCollectionId = collectionId
    }

    fun generate() {
        val collectionId = selectedCollectionId ?: return

        viewModelScope.launch {
            try {
                val result = techcardsApi.generateTechcard(
                    diagnosisId = UUID.randomUUID(),
                    carId = UUID.randomUUID(),
                    parts = emptyList()
                )
                // Navigate to TechCardDetailView
            } catch (e: Exception) {
                _state.value = ScreenState.Error(e.message ?: "Unknown error")
            }
        }
    }

    private fun loadCollections() {
        viewModelScope.launch {
            try {
                val collections = emptyList<CollectionItem>()
                _state.value = ScreenState.Content(collections)
            } catch (e: Exception) {
                _state.value = ScreenState.Error(e.message ?: "Unknown error")
            }
        }
    }
}

data class CollectionItem(
    val id: String,
    val name: String,
    val itemsCount: Int,
    val totalPrice: Double,
    val carName: String
) {
    val totalPriceFormatted: String
        get() = String.format(Locale("ru", "RU"), " %,.0f ₽", totalPrice).replace(' ', ' ')
}
```

---

### View TechCard (6.2) — Android Platform

#### Composable Screen

```kotlin
@Composable
fun TechCardDetailScreen(
    techcardId: String,
    onNavigateBack: () -> Unit,
    onOpenSupport: () -> Unit,
    viewModel: TechCardDetailViewModel = hiltViewModel()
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
                    IconButton(onClick = { viewModel.share() }) {
                        Icon(Icons.Filled.Share, contentDescription = "Share")
                    }
                    IconButton(onClick = { viewModel.export() }) {
                        Icon(Icons.Filled.SaveAlt, contentDescription = "Export")
                    }
                    IconButton(onClick = onOpenSupport) {
                        Icon(Icons.Filled.Settings, contentDescription = "Support")
                    }
                }
            )
        },
        bottomBar = {
            if (viewModel.isGenerating) {
                LinearProgressIndicator(
                    progress = viewModel.progress,
                    modifier = Modifier.fillMaxWidth()
                )
            }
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
                    // Header
                    item {
                        Column {
                            Text(
                                text = s.techcard.carName,
                                style = MaterialTheme.typography.headlineSmall,
                                fontWeight = FontWeight.Bold
                            )
                            Text(s.techcard.diagnosisSummary, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            Text("Сгенерирована: ${s.techcard.generatedAtFormatted}", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                    }

                    // Works
                    item {
                        Card(
                            modifier = Modifier.fillMaxWidth(),
                            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
                        ) {
                            Column(modifier = Modifier.padding(16.dp)) {
                                Text("📋 Выполняемые работы:", style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.SemiBold)
                                Spacer(modifier = Modifier.height(8.dp))
                                s.techcard.works.forEach { work ->
                                    Text(
                                        text = "${work.step}. ${work.description}",
                                        style = MaterialTheme.typography.bodyMedium,
                                        modifier = Modifier.padding(vertical = 4.dp)
                                    )
                                }
                            }
                        }
                    }

                    // Parts
                    item {
                        Card(
                            modifier = Modifier.fillMaxWidth(),
                            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
                        ) {
                            Column(modifier = Modifier.padding(16.dp)) {
                                Text("📦 Необходимые запчасти:", style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.SemiBold)
                                Spacer(modifier = Modifier.height(8.dp))
                                s.techcard.parts.forEach { part ->
                                    Column {
                                        Text("— ${part.name}", fontWeight = FontWeight.Medium)
                                        Text("Арт: ${part.article} · ${part.priceFormatted} · x${part.qty}", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                    }
                                }
                            }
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
                                Text("Итого запчастей:", fontWeight = FontWeight.Bold)
                                Text(s.techcard.totalPartsCostFormatted, fontWeight = FontWeight.Bold)
                            }
                        }
                    }

                    // Actions
                    item {
                        Column(modifier = Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                            Button(
                                onClick = { viewModel.downloadDocx() },
                                modifier = Modifier.fillMaxWidth(),
                                colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.primary)
                            ) {
                                Icon(Icons.Filled.Download, contentDescription = null, modifier = Modifier.size(20.dp))
                                Spacer(modifier = Modifier.width(8.dp))
                                Text("Скачать DOCX", fontWeight = FontWeight.Bold)
                            }

                            if (viewModel.hasVersions) {
                                // Version history
                                Card(
                                    modifier = Modifier.fillMaxWidth(),
                                    colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
                                ) {
                                    Column(modifier = Modifier.padding(16.dp)) {
                                        Text("─ История версий ─", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                        Spacer(modifier = Modifier.height(8.dp))
                                        s.versions.forEach { version ->
                                            Row(
                                                modifier = Modifier.fillMaxWidth(),
                                                horizontalArrangement = Arrangement.SpaceBetween,
                                                verticalAlignment = Alignment.CenterVertically
                                            ) {
                                                Row(verticalAlignment = Alignment.CenterVertically) {
                                                    Icon(
                                                        imageVector = if (version.isActive) Icons.Filled.WifiTethering else Icons.Filled.Description,
                                                        contentDescription = null,
                                                        tint = if (version.isActive) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurfaceVariant
                                                    )
                                                    Spacer(modifier = Modifier.width(8.dp))
                                                    Text("${version.id} \"${version.name}\"")
                                                }
                                                Text(version.dateLabel, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                            }
                                            Spacer(modifier = Modifier.height(4.dp))
                                        }
                                        Spacer(modifier = Modifier.height(8.dp))

                                        Button(
                                            onClick = { viewModel.showRegenerateDialog = true },
                                            modifier = Modifier.fillMaxWidth(),
                                            colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.12f))
                                        ) {
                                            Icon(Icons.Filled.Refresh, contentDescription = null, modifier = Modifier.size(20.dp))
                                            Spacer(modifier = Modifier.width(8.dp))
                                            Text("Сгенерировать заново (v${viewModel.currentVersion + 1})")
                                        }
                                    }
                                }
                            }

                            Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                                Button(
                                    onClick = { viewModel.showReviewDialog = true },
                                    modifier = Modifier.weight(1f),
                                    colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.12f))
                                ) {
                                    Text("Пересмотреть")
                                }
                                Button(
                                    onClick = { viewModel.showDeleteDialog = true },
                                    modifier = Modifier.weight(1f),
                                    colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.error)
                                ) {
                                    Icon(Icons.Filled.Delete, contentDescription = null, modifier = Modifier.size(20.dp))
                                    Spacer(modifier = Modifier.width(8.dp))
                                    Text("Удалить")
                                }
                            }
                        }
                    }
                }
            }
            is ScreenState.Error -> ErrorState(
                message = s.message,
                onRetry = { viewModel.loadTechCard() }
            )
        }
    }

    // Review Dialog
    if (viewModel.showReviewDialog) {
        AlertDialog(
            onDismissRequest = { viewModel.showReviewDialog = false },
            title = { Text("Пересмотр") },
            text = { Text("Что уточнить?") },
            confirmButton = {
                TextButton(onClick = { /* add parts */ }) { Text("Добавить запчасти") }
            },
            dismissButton = {
                Column {
                    TextButton(onClick = { /* edit works */ }) { Text("Изменить работы") }
                    TextButton(onClick = { /* add notes */ }) { Text("Добавить замечания") }
                    TextButton(onClick = { viewModel.showReviewDialog = false }) { Text("Отмена") }
                }
            }
        )
    }

    // Regenerate Dialog
    if (viewModel.showRegenerateDialog) {
        AlertDialog(
            onDismissRequest = { viewModel.showRegenerateDialog = false },
            title = { Text("Повторная генерация") },
            text = {
                Column {
                    Text("Сгенерировать новую техкарту?")
                    Spacer(modifier = Modifier.height(8.dp))
                    Text(viewModel.regenerationPreview, style = MaterialTheme.typography.bodySmall)
                }
            },
            confirmButton = {
                TextButton(onClick = { viewModel.regenerate() }) {
                    Text("Сгенерировать")
                }
            },
            dismissButton = {
                TextButton(onClick = { viewModel.showRegenerateDialog = false }) {
                    Text("Отмена")
                }
            }
        )
    }

    // Delete Dialog
    if (viewModel.showDeleteDialog) {
        AlertDialog(
            onDismissRequest = { viewModel.showDeleteDialog = false },
            title = { Text("Удалить техкарту?") },
            text = { Text("Это действие нельзя отменить.") },
            confirmButton = {
                TextButton(
                    onClick = { viewModel.delete() },
                    colors = ButtonDefaults.textButtonColors(contentColor = MaterialTheme.colorScheme.error)
                ) {
                    Text("Удалить")
                }
            },
            dismissButton = {
                TextButton(onClick = { viewModel.showDeleteDialog = false }) {
                    Text("Отмена")
                }
            }
        )
    }
}
```

#### ViewModel

```kotlin
@HiltViewModel
class TechCardDetailViewModel @Inject constructor(
    @Assisted private val techcardId: String,
    private val techcardsApi: TechcardsApi
) : ViewModel() {

    private val _state = MutableStateFlow<ScreenState>(ScreenState.Loading)
    val state: StateFlow<ScreenState> = _state

    var hasVersions by mutableStateOf(false)
    var currentVersion by mutableStateOf(0)
    var isGenerating by mutableStateOf(false)
    var progress by mutableStateOf(0f)
    var showReviewDialog by mutableStateOf(false)
    var showRegenerateDialog by mutableStateOf(false)
    var showDeleteDialog by mutableStateOf(false)
    var regenerationPreview by mutableStateOf("")

    fun loadTechCard() {
        viewModelScope.launch {
            try {
                val result = techcardsApi.getTechcard(techcardId)
                _state.value = ScreenState.Content(result)
                hasVersions = result.versions.size > 1
                currentVersion = result.currentVersion
            } catch (e: Exception) {
                _state.value = ScreenState.Error(e.message ?: "Unknown error")
            }
        }
    }

    fun downloadDocx() {
        viewModelScope.launch {
            try {
                val url = techcardsApi.downloadDocx(techcardId)
                // Download file
            } catch (e: Exception) {
                _state.value = ScreenState.Error(e.message ?: "Unknown error")
            }
        }
    }

    fun regenerate() {
        showRegenerateDialog = false
        isGenerating = true
        progress = 0f

        viewModelScope.launch {
            try {
                // Start regeneration
                val result = techcardsApi.regenerateTechcard(
                    diagnosisId = UUID.randomUUID(),
                    carId = UUID.randomUUID(),
                    parts = emptyList()
                )
                // Poll status
                // Progress: 30/60/85/100
                _state.value = ScreenState.Content(_state.value as? ScreenState.Content ?: return@launch)
            } catch (e: Exception) {
                _state.value = ScreenState.Error(e.message ?: "Unknown error")
            }
            isGenerating = false
        }
    }

    fun delete() {
        showDeleteDialog = false
        viewModelScope.launch {
            try {
                techcardsApi.deleteTechcard(techcardId)
                // Navigate back
            } catch (e: Exception) {
                _state.value = ScreenState.Error(e.message ?: "Unknown error")
            }
        }
    }

    fun share() {
        // Native share
    }

    fun export() {
        // Export options
    }
}
```

---

### TechCard History (8.2) — Android Platform

#### Composable Screen

```kotlin
@Composable
fun TechCardHistoryScreen(
    onNavigateToDetails: (String) -> Unit,
    onOpenSupport: () -> Unit,
    viewModel: TechCardHistoryViewModel = hiltViewModel()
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
        when (val s = state) {
            is ScreenState.Loading -> CenterProgressIndicator()
            is ScreenState.Empty -> EmptyState(
                message = "Пока нет техкарт."
            )
            is ScreenState.Content -> {
                LazyColumn(
                    modifier = Modifier.padding(padding),
                    verticalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    items(s.techcards, key = { it.id }) { card ->
                        TechCardCard(
                            card = card,
                            onOpen = { onNavigateToDetails(card.id) },
                            onDownload = { viewModel.downloadCard(card.id) }
                        )
                    }
                }
            }
            is ScreenState.Error -> ErrorState(
                message = s.message,
                onRetry = { viewModel.loadHistory() }
            )
        }
    }
}

@Composable
fun TechCardCard(
    card: TechCardHistoryItem,
    onOpen: () -> Unit,
    onDownload: () -> Unit
) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onOpen),
        shape = RoundedCornerShape(8.dp)
    ) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(card.carName, style = MaterialTheme.typography.titleMedium)
            Text(card.diagnosisSummary, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
            Text(card.generatedAtFormatted, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)

            Row(
                modifier = Modifier.padding(top = 12.dp),
                horizontalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                TextButton(onClick = { onOpen() }) {
                    Text("Открыть")
                }
                TextButton(onClick = onDownload) {
                    Text("Скачать")
                }
            }
        }
    }
}
```

#### ViewModel

```kotlin
@HiltViewModel
class TechCardHistoryViewModel @Inject constructor(
    private val techcardsApi: TechcardsApi
) : ViewModel() {

    private val _state = MutableStateFlow<ScreenState>(ScreenState.Loading)
    val state: StateFlow<ScreenState> = _state

    fun loadHistory() {
        viewModelScope.launch {
            try {
                val result = techcardsApi.getTechcardHistory()
                _state.value = if (result.techcards.isEmpty()) ScreenState.Empty
                else ScreenState.Content(result.techcards)
            } catch (e: Exception) {
                _state.value = ScreenState.Error(e.message ?: "Unknown error")
            }
        }
    }

    fun downloadCard(cardId: String) {
        viewModelScope.launch {
            try {
                techcardsApi.downloadDocx(cardId)
            } catch (e: Exception) {
                _state.value = ScreenState.Error(e.message ?: "Unknown error")
            }
        }
    }
}

data class TechCardHistoryItem(
    val id: String,
    val carName: String,
    val diagnosisSummary: String,
    val generatedAt: Date,
    val isExpired: Boolean,
    val isDownloaded: Boolean
) {
    val generatedAtFormatted: String
        get() {
            val formatter = SimpleDateFormat("d MMM yyyy", Locale("ru", "RU"))
            return formatter.format(generatedAt)
        }
}

sealed interface ScreenState {
    object Loading : ScreenState
    data class Content(val techcards: List<TechCardHistoryItem>) : ScreenState
    object Empty : ScreenState
    data class Error(val message: String) : ScreenState
}
```

---

## Component Mapping

| Shared Spec Element | Android Compose Component | Material Icon |
|---------------------|--------------------------|---------------|
| Works list | `LazyColumn` with `Text` | `list` |
| Parts list | `LazyColumn` with `Column` | `inventory_2` |
| Download button | `Button` with `Icons.Filled.Download` | `download` |
| Share button | `IconButton` with `Icons.Filled.Share` | `share` |
| Export button | `IconButton` with `Icons.Filled.SaveAlt` | `save_alt` |
| Review dialog | `AlertDialog` | `edit` |
| Regenerate dialog | `AlertDialog` with `Icons.Filled.Refresh` | `refresh` |
| Delete dialog | `AlertDialog` with `Icons.Filled.Delete` | `delete` |
| Support button | `IconButton(onClick = { openSupport() })` | `settings` |
| Loading | `CircularProgressIndicator()` | `progress_activity` |
| Empty state | `EmptyState` composable | `inbox` |
| Version history | `ForEach` with version items | `wifi_tethering` |

---

## Navigation

| Action | Navigation Code |
|--------|----------------|
| Generate → View | `navController.navigate("techcard_detail/$techcardId")` |
| View → Review | `showReviewDialog = true` (AlertDialog) |
| View → Regenerate | `showRegenerateDialog = true` (AlertDialog) |
| View → Delete | `showDeleteDialog = true` (AlertDialog) |
| View → Download | `downloadDocx()` → share intent |
| History → View | `navController.navigate("techcard_detail/$id")` |
| History → Download | `downloadCard(id)` |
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

---

## Implementation Checklist

- [ ] GenerateTechCardScreen with Scaffold and collection cards
- [ ] TechCardDetailScreen with full card content and dialogs
- [ ] TechCardHistoryScreen with LazyColumn
- [ ] Review, Regenerate, and Delete AlertDialogs
- [ ] ViewModel with StateFlow
- [ ] API client integration (Retrofit + kotlinx.serialization)
- [ ] All 4 states: loading, empty, content, error
- [ ] Material Icons for all icons
- [ ] Accessibility labels + content descriptions
- [ ] Design tokens (colors, spacing, shape)
- [ ] Support button [⚙️] with Material Icon `settings`
- [ ] Navigation graph route definition
- [ ] Error handling with retry
- [ ] Progress indicator for regeneration (30/60/85/100%)

---

## Test Coverage

| Test File | Tests | Status |
|-----------|-------|:------:|
| `android/app/src/test/GenerateTechCardViewModelTests.kt` | Select, generate | ⏳ |
| `android/app/src/test/TechCardDetailViewModelTests.kt` | Download, regenerate, delete | ⏳ |
| `android/app/src/test/TechCardHistoryViewModelTests.kt` | Load history | ⏳ |
| `android/app/src/androidTest/GenerateTechCardScreenTests.kt` | Compose UI tests | ⏳ |
| `android/app/src/androidTest/TechCardDetailScreenTests.kt` | Compose UI tests | ⏳ |
| `android/app/src/androidTest/TechCardHistoryScreenTests.kt` | Compose UI tests | ⏳ |
