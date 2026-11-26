---
spec: diagnosis-android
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

# Diagnosis Screens — Android Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** Android (Jetpack Compose + Kotlin)

---

## Screen Implementation

### Select Car for Diagnosis (3.1) — Android Platform

```kotlin
@Composable
fun DiagnosisSelectCarScreen(
    onNavigateToAddCar: () -> Unit,
    onNavigateToSymptomInput: (Car) -> Unit,
    onOpenSupport: () -> Unit,
    viewModel: DiagnosisSelectCarViewModel = hiltViewModel()
) {
    val cars by viewModel.cars.collectAsState()

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Выберите автомобиль") },
                actions = {
                    TextButton(onClick = onNavigateToAddCar) {
                        Text("Добавить")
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
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            items(cars) { car ->
                CarSelectionRow(
                    car = car,
                    isSelected = viewModel.selectedCarId == car.id,
                    onClick = { viewModel.selectCar(car) }
                ) {
                    onNavigateToSymptomInput(car)
                }
            }
        }
    }
}

@Composable
fun CarSelectionRow(
    car: Car,
    isSelected: Boolean,
    onClick: () -> Unit,
    onNavigate: () -> Unit
) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .clickable {
                onClick()
                onNavigate()
            },
        shape = RoundedCornerShape(8.dp),
        colors = CardDefaults.cardColors(
            containerColor = if (isSelected) Color(0xFFDBEAFE) else Color(0xFFF9FAFB)
        )
    ) {
        Row(
            modifier = Modifier.padding(16.dp),
            horizontalArrangement = Arrangement.spacedBy(12.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Icon(
                imageVector = Icons.Filled.DirectionsCar,
                contentDescription = null,
                tint = if (isSelected) MaterialTheme.colorScheme.primary
                       else Color.Gray
            )
            Column {
                Text(
                    text = "${car.make} ${car.model}",
                    style = MaterialTheme.typography.titleMedium
                )
                Text(
                    text = "${car.year} · ${car.engine ?: ""}",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
                if (car.isPrimary) {
                    Text(
                        text = "Основная",
                        style = MaterialTheme.typography.caption,
                        color = MaterialTheme.colorScheme.primary
                    )
                }
            }
            Spacer(modifier = Modifier.weight(1f))
            if (isSelected) {
                Icon(
                    imageVector = Icons.Filled.CheckCircle,
                    contentDescription = "Selected",
                    tint = MaterialTheme.colorScheme.primary
                )
            }
        }
    }
}
```

### Symptom Input (3.2) — Android Platform

```kotlin
@Composable
fun SymptomInputScreen(
    onNavigateBack: () -> Unit,
    onOpenSupport: () -> Unit,
    viewModel: SymptomInputViewModel = hiltViewModel()
) {
    val queryText by viewModel.queryText.collectAsState()

    Scaffold(
        topBar = {
            TopAppBar(
                navigationIcon = {
                    IconButton(onClick = onNavigateBack) {
                        Icon(Icons.Filled.ArrowBack, contentDescription = "Back")
                    }
                },
                title = { Text("Опишите проблему") },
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
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            // Car context
            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                Icon(Icons.Filled.DirectionsCar, contentDescription = null)
                Text(
                    text = viewModel.carContext,
                    style = MaterialTheme.typography.bodyMedium
                )
            }

            // Description
            OutlinedTextField(
                value = queryText,
                onValueChange = {
                    if (it.length <= 2000) {
                        viewModel.updateQuery(it)
                    }
                },
                placeholder = { Text("Что происходит с автомобилем?") },
                modifier = Modifier
                    .fillMaxWidth()
                    .height(120.dp),
                maxLines = 4
            )
            Text(
                text = "${queryText.length}/2000",
                style = MaterialTheme.typography.bodySmall,
                color = if (queryText.length > 1800) Color.Red
                        else MaterialTheme.colorScheme.onSurfaceVariant
            )

            // Symptom tags
            TagsSection(
                title = "Симптомы",
                tags = viewModel.symptomTags,
                placeholder = "Добавить симптом",
                tagType = SymptomInputViewModel.TagType.Symptom,
                onRemove = { tag -> viewModel.removeSymptom(tag) }
            )

            // Location tags
            TagsSection(
                title = "Локация",
                tags = viewModel.locationTags,
                placeholder = "Добавить локацию",
                tagType = SymptomInputViewModel.TagType.Location,
                onRemove = { tag -> viewModel.removeLocation(tag) }
            )

            // Submit button
            Button(
                onClick = { viewModel.submit() },
                enabled = viewModel.isValid && !viewModel.isSubmitting,
                modifier = Modifier.fillMaxWidth()
            ) {
                if (viewModel.isSubmitting) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(24.dp),
                        strokeWidth = 2.dp
                    )
                } else {
                    Text("Диагностика")
                }
            }
        }
    }
}

@Composable
fun TagsSection(
    title: String,
    tags: List<String>,
    placeholder: String,
    tagType: SymptomInputViewModel.TagType,
    onRemove: (String) -> Unit
) {
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text(text = title, style = MaterialTheme.typography.titleMedium)

        // Tag chips
        HorizontalScroll(
            modifier = Modifier.fillMaxWidth()
        ) {
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                tags.forEach { tag ->
                    TagChip(text = tag, type = tagType) {
                        onRemove(tag)
                    }
                }
            }
        }

        // Tag input
        OutlinedTextField(
            value = "",
            onValueChange = { /* handle submit on Enter */ },
            placeholder = { Text(placeholder) },
            modifier = Modifier.fillMaxWidth(),
            singleLine = true
        )
    }
}

@Composable
fun TagChip(text: String, type: SymptomInputViewModel.TagType, onRemove: () -> Unit) {
    val bgColor = when (type) {
        SymptomInputViewModel.TagType.Symptom -> Color(0xFFDBEAFE)
        SymptomInputViewModel.TagType.Location -> Color(0xFFD1FAE5)
    }

    Row(
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(4.dp),
        modifier = Modifier
            .background(bgColor, RoundedCornerShape(16.dp))
            .padding(horizontal = 8.dp, vertical = 4.dp)
    ) {
        Text(text = text, style = MaterialTheme.typography.bodySmall)
        IconButton(onClick = onRemove) {
            Icon(
                imageVector = Icons.Filled.Close,
                contentDescription = "Remove tag",
                modifier = Modifier.size(16.dp)
            )
        }
    }
}
```

### Diagnosis Process (3.3) — Android Platform

```kotlin
@Composable
fun DiagnosisProcessScreen(
    onNavigateBack: () -> Unit,
    onNavigateToResult: () -> Unit,
    onOpenSupport: () -> Unit,
    viewModel: DiagnosisProcessViewModel = hiltViewModel()
) {
    val currentPhase by viewModel.currentPhase.collectAsState()
    val progress by viewModel.progress.collectAsState()
    val streamingText by viewModel.streamingText.collectAsState()
    val chatMessages by viewModel.chatMessages.collectAsState()
    val answerText by viewModel.answerText.collectAsState()

    Scaffold(
        topBar = {
            TopAppBar(
                navigationIcon = {
                    IconButton(onClick = onNavigateBack) {
                        Icon(Icons.Filled.ArrowBack, contentDescription = "Back")
                    }
                },
                title = { Text(viewModel.carContext) },
                actions = {
                    TextButton(onClick = { viewModel.showProblemSheet = true }) {
                        Text("Problem")
                    }
                    IconButton(onClick = onOpenSupport) {
                        Icon(Icons.Filled.Settings, contentDescription = "Support")
                    }
                }
            )
        },
        bottomBar = {
            if (currentPhase == DiagnosisPhase.Clarifying) {
                Surface(
                    tonalElevation = 8.dp,
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(12.dp),
                        horizontalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        OutlinedTextField(
                            value = answerText,
                            onValueChange = { viewModel.updateAnswer(it) },
                            placeholder = { Text("Type answer...") },
                            modifier = Modifier.weight(1f),
                            singleLine = true,
                            shape = RoundedCornerShape(24.dp)
                        )
                        Button(
                            onClick = { viewModel.sendAnswer() },
                            enabled = answerText.isNotBlank() && !viewModel.isSending,
                            shape = RoundedCornerShape(24.dp)
                        ) {
                            if (viewModel.isSending) {
                                CircularProgressIndicator(
                                    modifier = Modifier.size(16.dp),
                                    strokeWidth = 2.dp
                                )
                            } else {
                                Text("Send")
                            }
                        }
                    }
                }
            }
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
        ) {
            // Progress bar
            DiagnosisProgressBar(
                phase = currentPhase,
                progress = progress
            )

            // Content area
            when (currentPhase) {
                DiagnosisPhase.Analyzing -> {
                    StreamingText(text = streamingText)
                }
                DiagnosisPhase.Clarifying -> {
                    LazyColumn(
                        modifier = Modifier.fillMaxSize(),
                        reverseLayout = true
                    ) {
                        items(chatMessages.reversed()) { msg ->
                            ChatBubble(message = msg)
                        }
                        if (viewModel.isSending) {
                            item {
                                CircularProgressIndicator(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .wrapContentSize(Alignment.Center)
                                )
                            }
                        }
                    }
                }
                DiagnosisPhase.Synthesizing -> {
                    SynthesizingProgress(
                        partsProgress = viewModel.partsProgress,
                        compatProgress = viewModel.compatProgress
                    )
                }
                DiagnosisPhase.Ready -> {
                    ReadyContent { onNavigateToResult() }
                }
            }
        }
    }
}

@Composable
fun DiagnosisProgressBar(phase: DiagnosisPhase, progress: Double) {
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .padding(16.dp),
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        LinearProgressIndicator(
            progress = { progress.toFloat() },
            modifier = Modifier.fillMaxWidth()
        )
        Spacer(modifier = Modifier.height(4.dp))
        Text(text = phase.label, style = MaterialTheme.typography.bodySmall)
    }
}

@Composable
fun ChatBubble(message: ChatMessage) {
    Row(
        horizontalArrangement = if (message.sender == Sender.Ai) Arrangement.Start else Arrangement.End,
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 4.dp)
    ) {
        Row(
            horizontalArrangement = Arrangement.spacedBy(8.dp),
            verticalAlignment = Alignment.Top,
            modifier = Modifier
                .background(
                    color = if (message.sender == Sender.Ai) Color.Gray.copy(alpha = 0.1f)
                            else MaterialTheme.colorScheme.primary,
                    shape = RoundedCornerShape(12.dp)
                )
                .padding(12.dp)
        ) {
            if (message.sender == Sender.Ai) {
                Icon(
                    imageVector = Icons.Filled.Star,
                    contentDescription = null,
                    modifier = Modifier.size(20.dp)
                )
            }
            Text(
                text = message.text,
                color = if (message.sender == Sender.Ai) MaterialTheme.colorScheme.onSurface
                        else MaterialTheme.colorScheme.onPrimary
            )
            if (message.sender == Sender.User) {
                Icon(
                    imageVector = Icons.Filled.Person,
                    contentDescription = null,
                    modifier = Modifier.size(20.dp)
                )
            }
        }
    }
}
```

#### ViewModel

```kotlin
@HiltViewModel
class DiagnosisProcessViewModel @Inject constructor(
    private val diagnosisApi: DiagnosisApi
) : ViewModel() {

    private val _currentPhase = MutableStateFlow<DiagnosisPhase>(DiagnosisPhase.Analyzing)
    val currentPhase: StateFlow<DiagnosisPhase> = _currentPhase

    private val _progress = MutableStateFlow(0.0)
    val progress: StateFlow<Double> = _progress

    private val _streamingText = MutableStateFlow("Searching for information...")
    val streamingText: StateFlow<String> = _streamingText

    private val _chatMessages = MutableStateFlow<List<ChatMessage>>(emptyList())
    val chatMessages: StateFlow<List<ChatMessage>> = _chatMessages

    private val _answerText = MutableStateFlow("")
    val answerText: StateFlow<String> = _answerText

    var isSending by mutableStateOf(false)
    var partsProgress by mutableStateOf(0.0)
    var compatProgress by mutableStateOf(0.0)
    var showProblemSheet by mutableStateOf(false)
    var carContext by mutableStateOf("")

    enum class DiagnosisPhase(val label: String) {
        Analyzing("Analyzing symptoms..."),
        Clarifying("Clarifying details..."),
        Synthesizing("Generating diagnosis..."),
        Ready("Diagnosis ready")
    }

    fun sendAnswer() {
        val text = _answerText.value.trim()
        if (text.isBlank() || isSending) return

        isSending = true
        val userMsg = ChatMessage(sender = Sender.User, text = text)
        _chatMessages.value = _chatMessages.value + userMsg
        _answerText.value = ""

        viewModelScope.launch {
            try {
                val response = diagnosisApi.sendClarification(
                    diagnosisId, answerText = text
                )
                // Handle response, update phase
                isSending = false
            } catch (e: Exception) {
                isSending = false
            }
        }
    }

    fun showResult() {
        _currentPhase.value = DiagnosisPhase.Ready
        _progress.value = 1.0
    }
}

data class ChatMessage(
    val id: String = UUID.randomUUID().toString(),
    val sender: Sender,
    val text: String,
    val timestamp: Long = System.currentTimeMillis()
) {
    enum class Sender { Ai, User }
}
```

#### Component Mapping

| Shared Spec Element | Android Compose Component | Material Icon |
|---------------------|--------------------------|---------------|
| Car selection row | Custom `CarSelectionRow` | `directions_car`, `check_circle` |
| Tags | Custom `TagsSection` + `TagChip` | `close` |
| Streaming text | `Text` with auto-scroll | `star` (AI indicator) |
| Chat bubbles | Custom `ChatBubble` | `star` (AI) / `person` (user) |
| Progress bar | `LinearProgressIndicator` | `progress_activity` |
| Synthesizing | Custom `SynthesizingProgress` | `progress_activity` |
| Ready content | Custom `ReadyContent` | `check_circle` |
| Support button | `IconButton(onClick = { openSupport() })` | `settings` |

#### Navigation

| Action | Navigation Code |
|--------|----------------|
| Diagnosis select → Symptom input | `navController.navigate(Routes.SymptomInput)` |
| Symptom input → Process | After POST /diagnose → `navController.navigate(Routes.DiagnosisProcess)` |
| Process → Result | After synthesis → `navController.navigate(Routes.DiagnosisResult)` |
| Result → Parts | After confirm → `navController.navigate(Routes.CollectionsList)` |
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
| `android/app/src/test/DiagnosisSelectCarViewModelTests.kt` | TBD | ⏳ |
| `android/app/src/test/SymptomInputViewModelTests.kt` | TBD | ⏳ |
| `android/app/src/test/DiagnosisProcessViewModelTests.kt` | TBD | ⏳ |
| `android/app/src/androidTest/DiagnosisProcessScreenTests.kt` | Compose UI tests | ⏳ |
