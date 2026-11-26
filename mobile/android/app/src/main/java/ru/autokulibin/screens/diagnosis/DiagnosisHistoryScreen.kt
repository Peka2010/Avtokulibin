/*
 * DiagnosisHistoryScreen.kt
 *
 * MS-17: Diagnosis History — paginated list of past diagnoses
 * with optional car filter.
 */
package ru.autokulibin.screens.diagnosis

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import ru.autokulibin.core.designsystem.*
import ru.autokulibin.core.models.*

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun DiagnosisHistoryScreen(
    carFilter: ru.autokulibin.core.models.CarItem? = null,
    onSelect: (DiagnosisHistoryItem) -> Unit = {},
    modifier: Modifier = Modifier,
    viewModel: DiagnosisViewModel = hiltViewModel(),
) {
    val items by viewModel.historyItems.collectAsState()
    val isLoading by viewModel.isLoadingHistory.collectAsState()
    val hasMore by viewModel.hasMoreHistory.collectAsState()

    LaunchedEffect(carFilter?.id) {
        viewModel.loadHistory(carId = carFilter?.id)
    }

    // Infinite scroll trigger
    LaunchedEffect(items.size, hasMore, isLoading) {
        // In production, use LazyListState to detect scroll position
    }

    Scaffold(
        modifier = modifier,
        topBar = {
            TopAppBar(
                title = { Text("История диагностики") },
                navigationIcon = {
                    IconButton(onClick = { /* navigate back */ }) {
                        Icon(Icons.Default.ArrowBack, contentDescription = "Назад")
                    }
                },
            )
        },
    ) { padding ->
        when {
            isLoading && items.isEmpty() -> LoadingState(padding)
            items.isEmpty() -> EmptyState(padding)
            else -> HistoryList(padding, carFilter, items, hasMore, isLoading, onSelect, viewModel::loadHistory)
        }
    }
}

// ─── History List ────────────────────────────────────────────────

@Composable
private fun HistoryList(
    padding: PaddingValues,
    carFilter: ru.autokulibin.core.models.CarItem?,
    items: List<DiagnosisHistoryItem>,
    hasMore: Boolean,
    isLoading: Boolean,
    onSelect: (DiagnosisHistoryItem) -> Unit,
    onLoadMore: () -> Unit,
) {
    LazyColumn(
        modifier = Modifier
            .fillMaxSize()
            .padding(padding),
        contentPadding = PaddingValues(vertical = AKSpacing.sm),
        verticalArrangement = Arrangement.spacedBy(AKSpacing.sm),
    ) {
        // Car filter banner
        carFilter?.let { car ->
            item {
                FilterBanner(car)
            }
        }

        // History items
        items(items, key = { it.id }) { item ->
            HistoryCard(item, onClick = { onSelect(item) })
        }

        // Load more
        if (isLoading) {
            item {
                LoadMoreIndicator()
            }
        }

        // No more items
        if (!hasMore && items.isNotEmpty()) {
            item {
                NoMoreItems()
            }
        }
    }
}

// ─── Car Filter Banner ───────────────────────────────────────────

@Composable
private fun FilterBanner(car: ru.autokulibin.core.models.CarItem) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = AKSpacing.md),
        shape = RoundedCornerShape(8.dp),
        colors = CardDefaults.cardColors(containerColor = AKColors.Primary.copy(alpha = 0.06f)),
    ) {
        Row(
            modifier = Modifier
                .padding(horizontal = AKSpacing.md, vertical = AKSpacing.xs)
                .fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Icon(
                imageVector = Icons.Default.Car,
                contentDescription = null,
                tint = AKColors.Primary,
                modifier = Modifier.size(16.dp),
            )
            Spacer(modifier = Modifier.width(AKSpacing.sm))
            Text(
                text = "Фильтр: ${car.make} ${car.model} ${car.year}",
                style = MaterialTheme.typography.labelMedium,
                color = AKColors.TextPrimary,
                modifier = Modifier.weight(1f),
            )
        }
    }
}

// ─── History Card ────────────────────────────────────────────────

@Composable
private fun HistoryCard(item: DiagnosisHistoryItem, onClick: () -> Unit) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = AKSpacing.md)
            .clickable(onClick = onClick),
        shape = RoundedCornerShape(AKRadius.md),
        colors = CardDefaults.cardColors(containerColor = AKColors.BackgroundSecondary),
    ) {
        Column(
            modifier = Modifier.padding(AKSpacing.md),
            verticalArrangement = Arrangement.spacedBy(AKSpacing.sm),
        ) {
            // Query preview
            Text(
                text = if (item.query.length > 80) item.query.take(80) + "…" else item.query,
                style = MaterialTheme.typography.bodyMedium,
                color = AKColors.TextPrimary,
                maxLines = 2,
            )

            // Meta row
            Row(
                horizontalArrangement = Arrangement.spacedBy(AKSpacing.md),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                // Confidence dot
                Box(
                    modifier = Modifier
                        .size(8.dp)
                        .clip(androidx.compose.foundation.shape.CircleShape)
                        .background(item.confidence.color()),
                )
                Text(
                    text = String.format("%.0f%%", item.confidence * 100),
                    style = MaterialTheme.typography.caption,
                    color = AKColors.TextSecondary,
                )

                // Status badge
                StatusBadge(item.status)

                Spacer(modifier = Modifier.weight(1f))

                // Timestamp
                Text(
                    text = item.createdAt,
                    style = MaterialTheme.typography.caption2,
                    color = AKColors.TextSecondary,
                )
            }

            // Confirm indicator
            if (item.isConfirmed) {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(AKSpacing.xs),
                ) {
                    Icon(
                        imageVector = Icons.Default.CheckCircle,
                        contentDescription = null,
                        tint = AKColors.ConfidenceHigh,
                        modifier = Modifier.size(16.dp),
                    )
                    Text(
                        text = "Подтверждено",
                        style = MaterialTheme.typography.caption,
                        color = AKColors.ConfidenceHigh,
                    )
                }
            }
        }
    }
}

// ─── Status Badge ────────────────────────────────────────────────

@Composable
private fun StatusBadge(status: DiagnosisStatus) {
    Text(
        text = status.displayText,
        style = MaterialTheme.typography.labelSmall.copy(fontWeight = FontWeight.Medium),
        color = status.color(1f),
        modifier = Modifier
            .background(status.color(0.1f), RoundedCornerShape(999.dp))
            .padding(horizontal = AKSpacing.sm, vertical = 2.dp),
    )
}

private fun DiagnosisStatus.color(alpha: Float): Color = when (this) {
    DiagnosisStatus.COMPLETE, DiagnosisStatus.CONFIRMED -> AKColors.ConfidenceHigh.copy(alpha = alpha)
    DiagnosisStatus.FAILED -> AKColors.Danger.copy(alpha = alpha)
    DiagnosisStatus.PENDING, DiagnosisStatus.ANALYZING -> AKColors.Primary.copy(alpha = alpha)
    DiagnosisStatus.CLARIFIED -> AKColors.Warning.copy(alpha = alpha)
    DiagnosisStatus.ARCHIVED -> AKColors.TextSecondary.copy(alpha = alpha)
}

private fun Double.color(): Color = when {
    this >= 0.8 -> AKColors.ConfidenceHigh
    this >= 0.6 -> AKColors.ConfidenceMedium
    else -> AKColors.ConfidenceLow
}

// ─── Loading / Empty States ──────────────────────────────────────

@Composable
private fun LoadingState(padding: PaddingValues) {
    Box(
        modifier = Modifier
            .fillMaxSize()
            .padding(padding),
        contentAlignment = Alignment.Center,
    ) {
        CircularProgressIndicator(color = AKColors.Primary)
    }
}

@Composable
private fun EmptyState(padding: PaddingValues) {
    Box(
        modifier = Modifier
            .fillMaxSize()
            .padding(padding),
        contentAlignment = Alignment.Center,
    ) {
        Column(
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(AKSpacing.lg),
        ) {
            Icon(
                imageVector = Icons.Default.Schedule,
                contentDescription = null,
                tint = AKColors.TextSecondary,
                modifier = Modifier.size(56.dp),
            )
            Text(
                text = "История пуста",
                style = MaterialTheme.typography.titleMedium,
                color = AKColors.TextPrimary,
            )
            Text(
                text = "Здесь появится история ваших диагностик",
                style = MaterialTheme.typography.bodyMedium,
                color = AKColors.TextSecondary,
            )
        }
    }
}

@Composable
private fun LoadMoreIndicator() {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = AKSpacing.sm),
        horizontalArrangement = Arrangement.Center,
        verticalAlignment = Alignment.CenterVertically,
    ) {
        CircularProgressIndicator(
            modifier = Modifier.size(16.dp),
            strokeWidth = 2.dp,
            color = AKColors.Primary,
        )
        Spacer(modifier = Modifier.width(AKSpacing.sm))
        Text(
            text = "Загрузка...",
            style = MaterialTheme.typography.caption,
            color = AKColors.TextSecondary,
        )
    }
}

@Composable
private fun NoMoreItems() {
    Text(
        text = "Показаны все результаты",
        style = MaterialTheme.typography.caption,
        color = AKColors.TextSecondary,
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = AKSpacing.sm),
        textAlign = androidx.compose.ui.text.style.TextAlign.Center,
    )
}

// ─── Helpers ─────────────────────────────────────────────────────

private val DiagnosisStatus.displayText: String
    get() = when (this) {
        DiagnosisStatus.PENDING -> "Ожидание"
        DiagnosisStatus.ANALYZING -> "Анализ"
        DiagnosisStatus.COMPLETE -> "Готово"
        DiagnosisStatus.CONFIRMED -> "Подтверждено"
        DiagnosisStatus.CLARIFIED -> "Уточняется"
        DiagnosisStatus.FAILED -> "Ошибка"
        DiagnosisStatus.ARCHIVED -> "Архив"
    }
