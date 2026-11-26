/*
 * DiagnosisResultScreen.kt
 *
 * MS-08: Diagnosis Result — displays diagnosis results with
 * causes, confidence levels, STC warnings, and confirm action.
 */
package ru.autokulibin.screens.diagnosis

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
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
fun DiagnosisResultScreen(
    result: DiagnosisResult,
    onConfirm: () -> Unit = {},
    modifier: Modifier = Modifier,
    viewModel: DiagnosisViewModel = hiltViewModel(),
) {
    val isConfirming by viewModel.isConfirming.collectAsState()

    Scaffold(
        modifier = modifier,
        topBar = {
            TopAppBar(
                title = { Text("Результат диагностики") },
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
            // Status banner
            StatusBanner(result)

            // Confidence section
            ConfidenceSection(result.confidenceLevel, result.confidence)

            // STC warning
            result.stcWarningMessage?.let { STCWarningBanner(it) }

            // Parts needed
            if (result.partsNeeded) {
                PartsNeededBanner()
            }

            // Follow-up questions
            if (result.followUpQuestions.isNotEmpty()) {
                FollowUpSection(result.followUpQuestions)
            }

            // Suggested parts query
            result.suggestedPartsQuery?.let { SuggestedPartsQuery(it) }

            Divider(modifier = Modifier.padding(vertical = AKSpacing.sm))

            // Causes
            Text(
                text = "Возможные причины",
                style = MaterialTheme.typography.titleSmall,
                color = AKColors.TextPrimary,
            )
            result.causes.forEach { cause ->
                CauseCard(result = cause)
            }

            // Confirm button or confirmed banner
            if (!result.isConfirmed) {
                ConfirmButton(
                    onClick = {
                        if (!isConfirming) {
                            viewModel.confirmDiagnosis(result.id)
                            onConfirm()
                        }
                    },
                    isConfirming = isConfirming,
                )
            } else {
                ConfirmedBanner()
            }

            Spacer(modifier = Modifier.height(AKSpacing.xl))
        }
    }
}

// ─── Status Banner ───────────────────────────────────────────────

@Composable
private fun StatusBanner(result: DiagnosisResult) {
    Card(
        colors = CardDefaults.cardColors(containerColor = result.status.color(alpha = 0.08f)),
    ) {
        Row(
            modifier = Modifier
                .padding(horizontal = AKSpacing.md, vertical = AKSpacing.sm),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Icon(
                imageVector = result.status.icon,
                contentDescription = null,
                tint = result.status.color(1f),
                modifier = Modifier.size(20.dp),
            )
            Spacer(modifier = Modifier.width(AKSpacing.sm))
            Text(
                text = result.status.displayText,
                style = MaterialTheme.typography.bodyMedium.copy(fontWeight = FontWeight.SemiBold),
                color = AKColors.TextPrimary,
                modifier = Modifier.weight(1f),
            )
            Text(
                text = result.createdAt,
                style = MaterialTheme.typography.caption,
                color = AKColors.TextSecondary,
            )
        }
    }
}

private val DiagnosisStatus.displayText: String
    get() = when (this) {
        DiagnosisStatus.COMPLETE -> "Диагностика завершена"
        DiagnosisStatus.CONFIRMED -> "Диагностика подтверждена"
        DiagnosisStatus.PENDING -> "Ожидание анализа"
        DiagnosisStatus.ANALYZING -> "Анализ..."
        DiagnosisStatus.FAILED -> "Ошибка диагностики"
        DiagnosisStatus.CLARIFIED -> "Требует уточнения"
        DiagnosisStatus.ARCHIVED -> "Архивирована"
    }

private val DiagnosisStatus.icon: androidx.compose.ui.graphics.vector.ImageVector
    get() = when (this) {
        DiagnosisStatus.COMPLETE, DiagnosisStatus.CONFIRMED -> Icons.Default.CheckCircle
        DiagnosisStatus.FAILED -> Icons.Default.Error
        DiagnosisStatus.PENDING, DiagnosisStatus.ANALYZING -> Icons.Default.Schedule
        DiagnosisStatus.CLARIFIED -> Icons.Default.Help
        DiagnosisStatus.ARCHIVED -> Icons.Default.Article
    }

private fun DiagnosisStatus.color(alpha: Float): Color = when (this) {
    DiagnosisStatus.COMPLETE, DiagnosisStatus.CONFIRMED -> AKColors.ConfidenceHigh.copy(alpha = alpha)
    DiagnosisStatus.FAILED -> AKColors.Danger.copy(alpha = alpha)
    DiagnosisStatus.PENDING, DiagnosisStatus.ANALYZING -> AKColors.Primary.copy(alpha = alpha)
    DiagnosisStatus.CLARIFIED, DiagnosisStatus.ARCHIVED -> AKColors.TextSecondary.copy(alpha = alpha)
}

// ─── Confidence Section ──────────────────────────────────────────

@Composable
private fun ConfidenceSection(level: ConfidenceLevel, confidence: Double) {
    Card(
        colors = CardDefaults.cardColors(containerColor = AKColors.BackgroundSecondary),
    ) {
        Row(
            modifier = Modifier.padding(AKSpacing.md),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Box(
                modifier = Modifier
                    .size(64.dp)
                    .clip(CircleShape)
                    .background(level.color(alpha = 0.2f)),
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    text = String.format("%.0f%%", confidence * 100),
                    style = MaterialTheme.typography.titleSmall.copy(fontWeight = FontWeight.Bold),
                    color = level.color(1f),
                )
            }
            Spacer(modifier = Modifier.width(AKSpacing.md))
            Column {
                Text(
                    text = "Уверенность",
                    style = MaterialTheme.typography.bodySmall,
                    color = AKColors.TextSecondary,
                )
                Text(
                    text = level.displayText,
                    style = MaterialTheme.typography.bodyLarge.copy(fontWeight = FontWeight.SemiBold),
                    color = AKColors.TextPrimary,
                )
            }
        }
    }
}

private val ConfidenceLevel.displayText: String
    get() = when (this) {
        ConfidenceLevel.HIGH -> "Высокая"
        ConfidenceLevel.MEDIUM -> "Средняя"
        ConfidenceLevel.LOW -> "Низкая"
    }

private fun ConfidenceLevel.color(alpha: Float): Color = when (this) {
    ConfidenceLevel.HIGH -> AKColors.ConfidenceHigh.copy(alpha = alpha)
    ConfidenceLevel.MEDIUM -> AKColors.ConfidenceMedium.copy(alpha = alpha)
    ConfidenceLevel.LOW -> AKColors.ConfidenceLow.copy(alpha = alpha)
}

// ─── STC Warning ─────────────────────────────────────────────────

@Composable
private fun STCWarningBanner(message: String) {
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

// ─── Parts Needed ────────────────────────────────────────────────

@Composable
private fun PartsNeededBanner() {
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
            Icon(
                imageVector = Icons.Default.ChevronRight,
                contentDescription = null,
                tint = AKColors.TextSecondary,
                modifier = Modifier.size(16.dp),
            )
        }
    }
}

// ─── Follow-Up Section ───────────────────────────────────────────

@Composable
private fun FollowUpSection(questions: List<String>) {
    Card(
        colors = CardDefaults.cardColors(containerColor = AKColors.BackgroundSecondary),
    ) {
        Column(modifier = Modifier.padding(AKSpacing.md), verticalArrangement = Arrangement.spacedBy(AKSpacing.sm)) {
            Text(
                text = "Уточняющие вопросы",
                style = MaterialTheme.typography.titleSmall,
                color = AKColors.TextPrimary,
            )
            questions.forEach { q ->
                Row(
                    verticalAlignment = Alignment.Top,
                    horizontalArrangement = Arrangement.spacedBy(AKSpacing.sm),
                ) {
                    Icon(
                        imageVector = Icons.Default.Help,
                        contentDescription = null,
                        tint = AKColors.Primary,
                        modifier = Modifier.size(16.dp),
                    )
                    Text(
                        text = q,
                        style = MaterialTheme.typography.bodySmall,
                        color = AKColors.TextPrimary,
                    )
                }
            }
        }
    }
}

// ─── Suggested Parts Query ───────────────────────────────────────

@Composable
private fun SuggestedPartsQuery(query: String) {
    Card(
        colors = CardDefaults.cardColors(containerColor = AKColors.BackgroundSecondary),
    ) {
        Row(
            modifier = Modifier.padding(AKSpacing.md),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Icon(
                imageVector = Icons.Default.Search,
                contentDescription = null,
                tint = AKColors.Primary,
                modifier = Modifier.size(20.dp),
            )
            Spacer(modifier = Modifier.width(AKSpacing.sm))
            Text(
                text = query,
                style = MaterialTheme.typography.bodySmall,
                color = AKColors.TextPrimary,
                modifier = Modifier.weight(1f),
            )
        }
    }
}

// ─── Cause Card ──────────────────────────────────────────────────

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
                    text = action,
                    style = MaterialTheme.typography.bodySmall,
                    color = AKColors.TextSecondary,
                    maxLines = 3,
                )
            }
        }
    }
}

// ─── Confirm Button ──────────────────────────────────────────────

@Composable
private fun ConfirmButton(onClick: () -> Unit, isConfirming: Boolean) {
    Button(
        onClick = onClick,
        modifier = Modifier
            .fillMaxWidth()
            .height(56.dp),
        shape = RoundedCornerShape(AKRadius.lg),
    ) {
        if (isConfirming) {
            CircularProgressIndicator(
                modifier = Modifier.size(20.dp),
                strokeWidth = 2.dp,
                color = Color.White,
            )
        } else {
            Icon(Icons.Default.CheckCircle, contentDescription = null, modifier = Modifier.size(20.dp))
        }
        Spacer(modifier = Modifier.width(AKSpacing.sm))
        Text("Подтвердить диагностику", fontWeight = FontWeight.Medium)
    }
}

// ─── Confirmed Banner ────────────────────────────────────────────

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
