/*
 * DiagnosisInputScreen.kt
 *
 * MS-06: Diagnosis Input — symptom description with chip suggestions.
 * User types a problem description (min 10 chars) and submits.
 * Shows common symptom chips for quick selection.
 */
package ru.autokulibin.screens.diagnosis

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.TextFieldValue
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import ru.autokulibin.core.designsystem.*
import ru.autokulibin.core.models.DiagnosisResult
import ru.autokulibin.core.models.DiagnosisStatus
import ru.autokulibin.core.models.confidenceColor

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun DiagnosisInputScreen(
    selectedCar: ru.autokulibin.core.models.CarItem? = null,
    onSubmit: (DiagnosisResult) -> Unit,
    modifier: Modifier = Modifier,
    viewModel: DiagnosisViewModel = hiltViewModel(),
) {
    val symptomQuery by viewModel.symptomQuery.collectAsState()
    val hasValid by viewModel.hasValidQuery
    val isStreaming by viewModel.isStreaming.collectAsState()

    LaunchedEffect(selectedCar) {
        selectedCar?.let { viewModel.selectCar(it) }
    }

    Scaffold(
        modifier = modifier,
        topBar = {
            TopAppBar(
                title = { Text("Новая диагностика") },
                navigationIcon = {
                    IconButton(onClick = { /* navigate back */ }) {
                        Icon(Icons.Default.ArrowBack, contentDescription = "Назад")
                    }
                },
            )
        },
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .verticalScroll(rememberScrollState())
                .padding(padding)
                .padding(horizontal = AKSpacing.md, vertical = AKSpacing.lg),
            verticalArrangement = Arrangement.spacedBy(AKSpacing.lg),
        ) {
            // Selected car card
            selectedCar?.let { car ->
                SelectedCarCard(car)
            }

            // Symptom description
            Text(
                text = "Опишите проблему",
                style = MaterialTheme.typography.titleSmall,
                color = AKColors.TextPrimary,
            )
            Text(
                text = "Расскажите подробнее о симптомах или неисправности",
                style = MaterialTheme.typography.bodySmall,
                color = AKColors.TextSecondary,
            )

            // Text editor
            var textFieldState by remember {
                val hasCar = selectedCar != null
                mutableStateOf(TextFieldValue(symptomQuery))
            }

            BasicTextField(
                value = textFieldState,
                onValueChange = {
                    textFieldState = it
                    viewModel.onSymptomQueryChanged(it.text)
                },
                modifier = Modifier
                    .fillMaxWidth()
                    .minimumHeight(140.dp)
                    .background(AKColors.BackgroundSecondary, RoundedCornerShape(AKRadius.md))
                    .clip(RoundedCornerShape(AKRadius.md)),
                textStyle = MaterialTheme.typography.bodyMedium.copy(
                    color = AKColors.TextPrimary,
                ),
                decorationBox = { inner ->
                    Box(
                        modifier = Modifier
                            .padding(AKSpacing.md)
                            .fillMaxWidth(),
                    ) {
                        inner()
                        if (symptomQuery.isEmpty()) {
                            Text(
                                text = "Например: Стучит подвеска на кочках, свистит ремень...",
                                style = MaterialTheme.typography.bodyMedium,
                                color = AKColors.TextSecondary,
                            )
                        }
                    }
                },
            )

            // Character count
            val count = symptomQuery.length
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
            ) {
                Text(
                    text = if (count >= 10) "Минимум выполнено" else "$count/10 мин.",
                    style = MaterialTheme.typography.bodySmall,
                    color = if (count >= 10) AKColors.Success else AKColors.TextSecondary,
                )
            }

            // Symptom chips
            SymptomChipsSection(
                symptoms = viewModel.commonSymptoms,
                currentQuery = symptomQuery,
                onChipTap = { viewModel.appendSymptom(it) },
            )

            // Submit button
            Button(
                onClick = {
                    if (hasValid && !isStreaming) {
                        val car = viewModel.selectedCar.value
                        if (car != null) {
                            viewModel.startStreamingDiagnosis(car.id, symptomQuery)
                        }
                    }
                },
                enabled = hasValid && !isStreaming,
                modifier = Modifier
                    .fillMaxWidth()
                    .height(56.dp),
                shape = RoundedCornerShape(AKRadius.lg),
                colors = ButtonDefaults.buttonColors(
                    containerColor = if (hasValid) AKColors.Primary else AKColors.TextSecondary.copy(alpha = 0.3f),
                ),
            ) {
                if (isStreaming) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(20.dp),
                        strokeWidth = 2.dp,
                        color = Color.White,
                    )
                    Spacer(modifier = Modifier.width(AKSpacing.sm))
                    Text("Анализ...")
                } else {
                    Icon(Icons.Default.Search, contentDescription = null, modifier = Modifier.size(20.dp))
                    Spacer(modifier = Modifier.width(AKSpacing.sm))
                    Text("Начать диагностику", fontWeight = FontWeight.Medium)
                }
            }
        }
    }
}

// ─── Selected Car Card ───────────────────────────────────────────

@Composable
private fun SelectedCarCard(car: ru.autokulibin.core.models.CarItem) {
    Card(
        shape = RoundedCornerShape(AKRadius.md),
        colors = CardDefaults.cardColors(containerColor = AKColors.BackgroundSecondary),
    ) {
        Row(
            modifier = Modifier
                .padding(horizontal = AKSpacing.md, vertical = AKSpacing.sm)
                .fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Box(
                modifier = Modifier
                    .size(40.dp)
                    .clip(RoundedCornerShape(8.dp))
                    .background(AKColors.Primary.copy(alpha = 0.1f)),
                contentAlignment = Alignment.Center,
            ) {
                Icon(
                    imageVector = Icons.Default.Car,
                    contentDescription = null,
                    tint = AKColors.Primary,
                    modifier = Modifier.size(20.dp),
                )
            }
            Spacer(modifier = Modifier.width(AKSpacing.md))
            Text(
                text = carDisplayName(car),
                style = MaterialTheme.typography.bodyMedium.copy(fontWeight = FontWeight.Medium),
                color = AKColors.TextPrimary,
                modifier = Modifier.weight(1f),
            )
            Text(
                text = "Выбран",
                style = MaterialTheme.typography.bodySmall,
                color = AKColors.Primary,
            )
        }
    }
}

// ─── Symptom Chips ───────────────────────────────────────────────

@Composable
private fun SymptomChipsSection(
    symptoms: List<String>,
    currentQuery: String,
    onChipTap: (String) -> Unit,
) {
    Text(
        text = "Частые симптомы",
        style = MaterialTheme.typography.titleSmall,
        color = AKColors.TextPrimary,
    )
    HorizontalPager(
        state = remember { PagerState(pageCount = symptoms.size) },
        modifier = Modifier.height(40.dp),
    ) { pageIndex ->
        // Use a simple row instead of pager for chips
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(AKSpacing.sm),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            symptoms.forEach { symptom ->
                val isSelected = currentQuery.lowercase().contains(symptom.lowercase())
                FilterChip(
                    onClick = { onChipTap(symptom) },
                    selected = isSelected,
                    label = { Text(symptom, style = MaterialTheme.typography.bodySmall) },
                    colors = FilterChipDefaults.filterChipColors(
                        selectedContainerColor = AKColors.Primary,
                        labelColor = if (isSelected) Color.White else AKColors.TextPrimary,
                    ),
                )
            }
        }
    }
}

// ─── Helpers ─────────────────────────────────────────────────────

private fun carDisplayName(car: ru.autokulibin.core.models.CarItem): String {
    return buildString {
        append(car.make)
        if (car.model.isNotBlank()) append(" ${car.model}")
        if (car.year.isNotBlank()) append(" ${car.year}")
    }
}
