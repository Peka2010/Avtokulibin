/*
 * DiagnosisStreamingScreen.kt
 *
 * MS-07: Diagnosis Streaming — real-time SSE streaming UI.
 * Shows progress stages, clarifying questions, and final result.
 */
package ru.autokulibin.screens.diagnosis

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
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

@Composable
fun DiagnosisStreamingScreen(
    car: ru.autokulibin.core.models.CarItem,
    initialQuery: String,
    onResult: (DiagnosisResult) -> Unit = {},
    modifier: Modifier = Modifier,
    viewModel: DiagnosisViewModel = hiltViewModel(),
) {
    val chunks by viewModel.streamChunks.collectAsState()
    val progress by viewModel.streamProgress.collectAsState()
    val stage by viewModel.streamStage.collectAsState()
    val result by viewModel.result.collectAsState()
    val isStreaming by viewModel.isStreaming.collectAsState()
    val error by viewModel.streamError.collectAsState()

    LaunchedEffect(car, initialQuery) {
        viewModel.startStreamingDiagnosis(car.id, initialQuery)
    }

    Column(
        modifier = modifier
            .fillMaxSize()
            .verticalScroll(androidx.compose.foundation.rememberScrollState())
            .padding(horizontal = AKSpacing.md, vertical = AKSpacing.lg),
        verticalArrangement = Arrangement.spacedBy(AKSpacing.lg),
    ) {
        // Progress indicator
        ProgressSection(progress)

        // Current stage
        stage?.let { StageLabel(it, isStreaming) }

        // Streaming timeline
        if (chunks.isNotEmpty()) {
            StreamingTimeline(chunks)
        }

        // Final result
        result?.let {
            StreamingResult(it, onConfirm = {
                viewModel.confirmDiagnosis(it.id)
            })
        }

        // Error
        error?.let { ErrorBanner(it) }

        // Streaming progress
        if (isStreaming) {
            Spacer(modifier = Modifier.height(AKSpacing.lg))
            Row(verticalAlignment = Alignment.CenterVertically) {
                CircularProgressIndicator(
                    modifier = Modifier.size(24.dp),
                    strokeWidth = 2.dp,
                    color = AKColors.Primary,
                )
                Spacer(modifier = Modifier.width(AKSpacing.md))
                Text(
                    text = "AI анализирует...",
                    style = MaterialTheme.typography.bodyMedium,
                    color = AKColors.TextSecondary,
                )
            }
        }

        Spacer(modifier = Modifier.height(AKSpacing.xl))
    }

    // When streaming completes with result, notify parent
    LaunchedEffect(result, !isStreaming) {
        if (result != null && !isStreaming) {
            onResult(result!!)
        }
    }
}

// ─── Progress Section ────────────────────────────────────────────

@Composable
private fun ProgressSection(progress: Double) {
    Column(horizontalAlignment = Alignment.CenterHorizontally, spacing = AKSpacing.sm) {
        Box(
            modifier = Modifier
                .size(80.dp)
                .clip(CircleShape)
                .background(AKColors.BackgroundSecondary.copy(alpha = 0.3f)),
            contentAlignment = Alignment.Center,
        ) {
            // Circular progress ring
            CircularProgressIndicator(
                progress = { progress.toFloat() },
                modifier = Modifier
                    .size(80.dp)
                    .clip(CircleShape),
                strokeWidth = 8.dp,
                color = AKColors.Primary,
                trackColor = Color.Transparent,
            )
            Text(
                text = "${(progress * 100).toInt()}%",
                style = MaterialTheme.typography.titleMedium.copy(fontWeight = FontWeight.Bold),
                color = AKColors.TextPrimary,
            )
        }
        Text(
            text = "Прогресс анализа",
            style = MaterialTheme.typography.bodySmall,
            color = AKColors.TextSecondary,
        )
    }
}

// ─── Stage Label ─────────────────────────────────────────────────

@Composable
private fun StageLabel(stage: String, isStreaming: Boolean) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = AKSpacing.md)
            .padding(vertical = AKSpacing.sm)
            .background(AKColors.Primary.copy(alpha = 0.08f), RoundedCornerShape(AKRadius.lg)),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(AKSpacing.sm),
    ) {
        if (isStreaming) {
            CircularProgressIndicator(
                modifier = Modifier.size(16.dp),
                strokeWidth = 2.dp,
                color = AKColors.Primary,
            )
        }
        Text(
            text = stage,
            style = MaterialTheme.typography.bodyMedium.copy(fontWeight = FontWeight.Medium),
            color = AKColors.TextPrimary,
            modifier = Modifier.weight(1f),
        )
    }
}

// ─── Streaming Timeline ──────────────────────────────────────────

@Composable
private fun StreamingTimeline(chunks: List<SSEChunk>) {
    LazyColumn(
        verticalArrangement = Arrangement.spacedBy(AKSpacing.md),
    ) {
        items(chunks, key = { it.type.name + it.progress?.toInt() }) { chunk ->
            TimelineChunk(chunk)
        }
    }
}

@Composable
private fun TimelineChunk(chunk: SSEChunk) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        verticalAlignment = Alignment.Top,
    ) {
        // Timeline dot
        Box(
            modifier = Modifier
                .size(12.dp)
                .clip(CircleShape)
                .background(chunkColor(chunk.type)),
        )
        Spacer(modifier = Modifier.width(AKSpacing.md))

        Column(
            modifier = Modifier.weight(1f),
            verticalArrangement = Arrangement.spacedBy(AKSpacing.xs),
        ) {
            chunk.stage?.let {
                Text(
                    text = it,
                    style = MaterialTheme.typography.bodySmall.copy(fontWeight = FontWeight.Medium),
                    color = AKColors.TextPrimary,
                )
            }

            // Clarifying question
            if (!chunk.question.isNullOrEmpty() && !chunk.options.isNullOrEmpty()) {
                ClarifyingQuestion(chunk.question!!, chunk.options!!)
            }
        }

        // Progress indicator
        chunk.progress?.let {
            Text(
                text = "${(it * 100).toInt()}%",
                style = MaterialTheme.typography.caption,
                color = AKColors.TextSecondary,
            )
        }
    }
}

@Composable
private fun ClarifyingQuestion(question: String, options: List<String>) {
    Column(verticalArrangement = Arrangement.spacedBy(AKSpacing.sm)) {
        Row(
            verticalAlignment = Alignment.Top,
            horizontalArrangement = Arrangement.spacedBy(AKSpacing.xs),
        ) {
            Icon(
                imageVector = Icons.Default.Help,
                contentDescription = null,
                tint = AKColors.Warning,
                modifier = Modifier.size(16.dp),
            )
            Text(
                text = question,
                style = MaterialTheme.typography.bodySmall,
                color = AKColors.TextPrimary,
            )
        }
        Row(
            horizontalArrangement = Arrangement.spacedBy(AKSpacing.sm),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            options.forEach { opt ->
                AssistChip(
                    onClick = { },
                    label = { Text(opt, style = MaterialTheme.typography.labelSmall) },
                    colors = AssistChipDefaults.assistChipColors(
                        containerColor = AKColors.Warning.copy(alpha = 0.15f),
                        labelColor = AKColors.Warning,
                    ),
                )
            }
        }
    }
}

// ─── Final Result ────────────────────────────────────────────────

@Composable
private fun StreamingResult(result: DiagnosisResult, onConfirm: () -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(AKSpacing.md)) {
        // Confidence badge
        ConfidenceBadge(result.confidenceLevel, result.confidence)

        // STC Warning
        result.stcWarningMessage?.let { STCWarning(it) }

        // Parts needed
        if (result.partsNeeded) {
            Card(
                colors = CardDefaults.cardColors(containerColor = AKColors.Primary.copy(alpha = 0.08f)),
            ) {
                Row(
                    modifier = Modifier.padding(horizontal = AKSpacing.md, vertical = AKSpacing.sm),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Icon(
                        imageVector = Icons.Default.Build,
                        contentDescription = null,
                        tint = AKColors.Primary,
                        modifier = Modifier.size(20.dp),
                    )
                    Spacer(modifier = Modifier.width(AKSpacing.sm))
                    Text(
                        text = "Требуется подбор запчастей",
                        style = MaterialTheme.typography.bodyMedium.copy(fontWeight = FontWeight.Medium),
                        color = AKColors.TextPrimary,
                        modifier = Modifier.weight(1f),
                    )
                }
            }
        }

        // Causes
        Text(
            text = "Возможные причины",
            style = MaterialTheme.typography.titleSmall,
            color = AKColors.TextPrimary,
        )
        result.causes.forEach { cause ->
            CauseCard(cause)
        }

        Divider(modifier = Modifier.padding(vertical = AKSpacing.sm))

        // Confirm button
        if (!result.isConfirmed) {
            Button(
                onClick = onConfirm,
                modifier = Modifier
                    .fillMaxWidth()
                    .height(56.dp),
                shape = RoundedCornerShape(AKRadius.lg),
            ) {
                Icon(Icons.Default.CheckCircle, contentDescription = null, modifier = Modifier.size(20.dp))
                Spacer(modifier = Modifier.width(AKSpacing.sm))
                Text("Подтвердить диагностику", fontWeight = FontWeight.Medium)
            }
        } else {
            ConfirmedBanner()
        }
    }
}

// ─── UI Components ───────────────────────────────────────────────

@Composable
private fun ConfidenceBadge(level: ConfidenceLevel, confidence: Double) {
    Card(
        colors = CardDefaults.cardColors(containerColor = level.color(alpha = 0.1f)),
    ) {
        Row(
            modifier = Modifier.padding(horizontal = AKSpacing.md, vertical = AKSpacing.sm),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Icon(
                imageVector = confidenceIcon(level),
                contentDescription = null,
                tint = level.color(1f),
                modifier = Modifier.size(20.dp),
            )
            Spacer(modifier = Modifier.width(AKSpacing.sm))
            Text(
                text = "Уверенность: ${level.displayText}",
                style = MaterialTheme.typography.bodyMedium.copy(fontWeight = FontWeight.Medium),
                color = AKColors.TextPrimary,
                modifier = Modifier.weight(1f),
            )
            Text(
                text = String.format("%.0f%%", confidence * 100),
                style = MaterialTheme.typography.bodySmall.copy(fontWeight = FontWeight.SemiBold),
                color = level.color(1f),
            )
        }
    }
}

@Composable
private fun STCWarning(message: String) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = AKSpacing.md)
            .padding(vertical = AKSpacing.sm)
            .background(AKColors.Warning.copy(alpha = 0.1f), RoundedCornerShape(AKRadius.md)),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Icon(
            imageVector = Icons.Default.Warning,
            contentDescription = null,
            tint = AKColors.Warning,
            modifier = Modifier.size(20.dp),
        )
        Spacer(modifier = Modifier.width(AKSpacing.sm))
        Text(
            text = message,
            style = MaterialTheme.typography.bodySmall,
            color = AKColors.TextPrimary,
            modifier = Modifier.weight(1f),
        )
    }
}

@Composable
private fun CauseCard(cause: DiagnosisCause) {
    Card(
        colors = CardDefaults.cardColors(containerColor = AKColors.BackgroundSecondary),
    ) {
        Column(
            modifier = Modifier.padding(AKSpacing.md),
            verticalArrangement = Arrangement.spacedBy(AKSpacing.sm),
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
            ) {
                Text(
                    text = cause.description,
                    style = MaterialTheme.typography.bodyMedium.copy(fontWeight = FontWeight.Medium),
                    color = AKColors.TextPrimary,
                    modifier = Modifier.weight(1f),
                )
                Text(
                    text = String.format("%.0f%%", cause.probability * 100),
                    style = MaterialTheme.typography.bodySmall.copy(fontWeight = FontWeight.SemiBold),
                    color = AKColors.Primary,
                )
            }
            cause.recommendedAction?.let { action ->
                Text(
                    text = "Рекомендация: $action",
                    style = MaterialTheme.typography.bodySmall,
                    color = AKColors.TextSecondary,
                )
            }
        }
    }
}

@Composable
private fun ConfirmedBanner() {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(AKSpacing.md)
            .background(AKColors.ConfidenceHigh.copy(alpha = 0.1f), RoundedCornerShape(AKRadius.md)),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Icon(
            imageVector = Icons.Default.CheckCircle,
            contentDescription = null,
            tint = AKColors.ConfidenceHigh,
            modifier = Modifier.size(20.dp),
        )
        Spacer(modifier = Modifier.width(AKSpacing.sm))
        Text(
            text = "Диагностика подтверждена",
            style = MaterialTheme.typography.bodyMedium.copy(fontWeight = FontWeight.Medium),
            color = AKColors.ConfidenceHigh,
        )
    }
}

@Composable
private fun ErrorBanner(message: String) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(AKSpacing.md)
            .background(AKColors.Danger.copy(alpha = 0.08f), RoundedCornerShape(AKRadius.md)),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Icon(
            imageVector = Icons.Default.Error,
            contentDescription = null,
            tint = AKColors.Danger,
            modifier = Modifier.size(20.dp),
        )
        Spacer(modifier = Modifier.width(AKSpacing.sm))
        Text(
            text = message,
            style = MaterialTheme.typography.bodySmall,
            color = AKColors.Danger,
            modifier = Modifier.weight(1f),
        )
    }
}

// ─── Helpers ─────────────────────────────────────────────────────

private fun chunkColor(type: ru.autokulibin.core.models.SSEChunkType): Color {
    return when (type) {
        ru.autokulibin.core.models.SSEChunkType.ANALYZING -> AKColors.Primary
        ru.autokulibin.core.models.SSEChunkType.CLARIFYING -> AKColors.Warning
        ru.autokulibin.core.models.SSEChunkType.ANSWER -> AKColors.ConfidenceMedium
        ru.autokulibin.core.models.SSEChunkType.COMPLETE -> AKColors.ConfidenceHigh
    }
}

private fun confidenceIcon(level: ConfidenceLevel): androidx.compose.ui.graphics.vector.ImageVector {
    return when (level) {
        ConfidenceLevel.HIGH -> Icons.Default.CheckCircle
        ConfidenceLevel.MEDIUM -> Icons.Default.Warning
        ConfidenceLevel.LOW -> Icons.Default.Error
    }
}

private fun ConfidenceLevel.color(alpha: Float): Color {
    return when (this) {
        ConfidenceLevel.HIGH -> AKColors.ConfidenceHigh.copy(alpha = alpha)
        ConfidenceLevel.MEDIUM -> AKColors.ConfidenceMedium.copy(alpha = alpha)
        ConfidenceLevel.LOW -> AKColors.ConfidenceLow.copy(alpha = alpha)
    }
}

private val ConfidenceLevel.displayText: String
    get() = when (this) {
        ConfidenceLevel.HIGH -> "Высокая"
        ConfidenceLevel.MEDIUM -> "Средняя"
        ConfidenceLevel.LOW -> "Низкая"
    }
