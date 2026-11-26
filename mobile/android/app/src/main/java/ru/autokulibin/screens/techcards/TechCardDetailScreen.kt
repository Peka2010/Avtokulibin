/*
 * TechCardDetailScreen.kt
 *
 * MS-13: Tech Card Detail + Download screen (Android/Compose).
 * Features: full tech card info, download button, regenerate expired,
 * parts list, status tracking.
 * API: GET /techcards/{id}, GET /{id}/download, POST /{id}/regenerate
 */
package ru.autokulibin.screens.techcards

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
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
import ru.autokulibin.core.models.TechCardStatus

/**
 * Tech Card Detail + Download screen.
 *
 * @param techcardId The techcard ID to display.
 * @param onBack Called when user taps back.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun TechCardDetailScreen(
    techcardId: String,
    onBack: () -> Unit,
    modifier: Modifier = Modifier,
    viewModel: TechCardViewModel = hiltViewModel()
) {
    val tc by viewModel.detailState.collectAsState()
    val isLoading by viewModel.isDetailLoading.collectAsState()
    val error by viewModel.detailError.collectAsState()
    val isRegenerating by viewModel.isRegenerating.collectAsState()

    LaunchedEffect(techcardId) {
        viewModel.loadDetail(techcardId)
    }

    Scaffold(
        modifier = modifier,
        topBar = {
            TopAppBar(
                title = { Text("Техкарта") },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(
                            imageVector = Icons.Default.ArrowBack,
                            contentDescription = "Назад"
                        )
                    }
                }
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .padding(padding)
                .verticalScroll(rememberScrollState())
                .padding(AKSpacing.md)
                .fillMaxSize(),
            verticalArrangement = Arrangement.spacedBy(AKSpacing.lg)
        ) {
            when {
                isLoading -> {
                    SkeletonDetailCard()
                }
                tc != null -> {
                    val card = tc!!

                    // ── Header ──
                    techCardHeader(card)

                    // ── Diagnosis Summary ──
                    card.diagnosisSummary?.let { summary ->
                        infoSection("Описание проблемы", summary)
                    }

                    // ── Parts List ──
                    if (card.partsList.isNotEmpty()) {
                        partsSection(card.partsList)
                    }

                    // ── Actions ──
                    actionsSection(card, viewModel)
                }
                error != null -> {
                    EmptyState(
                        icon = Icons.Default.Warning,
                        title = "Ошибка",
                        subtitle = error!!
                    )
                }
            }
        }
    }
}

// ─── Tech Card Header ────────────────────────────────────────────

@Composable
private fun techCardHeader(tc: ru.autokulibin.core.models.TechCardResponse) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(12.dp),
        tonalElevation = 2.dp
    ) {
        Column(modifier = Modifier.padding(AKSpacing.md), verticalArrangement = Arrangement.spacedBy(AKSpacing.md)) {
            Row(
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Column(horizontalAlignment = Alignment.Start, verticalArrangement = Arrangement.spacedBy(2.dp)) {
                    Text(
                        text = "${tc.carMake} ${tc.carModel} ${tc.carYear}",
                        style = AKTypography.HeadingSmall,
                        fontWeight = FontWeight.Semibold,
                        color = TextPrimary
                    )
                    Text(
                        text = "ID: ${tc.techcardId.take(8)}",
                        style = AKTypography.Caption,
                        color = TextSecondary
                    )
                }

                // Status badge
                val badgeColor = when (tc.status) {
                    TechCardStatus.READY, TechCardStatus.DOWNLOADED -> Color(0xFF22C55E)
                    TechCardStatus.PENDING, TechCardStatus.GENERATING -> Color(0xFFF59E0B)
                    TechCardStatus.EXPIRED, TechCardStatus.FAILED -> Color(0xFFEF4444)
                    TechCardStatus.ARCHIVED -> Color(0xFF5F6368)
                }
                Text(
                    text = tc.status.displayName,
                    style = AKTypography.Caption,
                    fontWeight = FontWeight.Semibold,
                    color = badgeColor,
                    modifier = Modifier
                        .padding(horizontal = AKSpacing.md, vertical = AKSpacing.xs)
                        .background(badgeColor.copy(alpha = 0.12), RoundedCornerShape(16.dp))
                        .padding(horizontal = AKSpacing.md, vertical = AKSpacing.xs)
                )
            }

            // Dates
            Row(horizontalArrangement = Arrangement.spacedBy(AKSpacing.md)) {
                Text(
                    text = "Создана: ${tc.createdAt}",
                    style = AKTypography.Caption,
                    color = TextSecondary
                )
                tc.docxUrlExpiresAt?.let { expires ->
                    Text(
                        text = "Истекает: $expires",
                        style = AKTypography.Caption,
                        color = TextSecondary
                    )
                }
            }
        }
    }
}

// ─── Info Section ────────────────────────────────────────────────

@Composable
private fun infoSection(title: String, content: String) {
    Column(verticalArrangement = Arrangement.spacedBy(AKSpacing.sm)) {
        Text(
            text = title,
            style = AKTypography.Caption,
            fontWeight = FontWeight.Semibold,
            color = TextSecondary
        )
        Text(
            text = content,
            style = AKTypography.BodyMedium,
            color = TextPrimary
        )
    }
}

// ─── Parts Section ───────────────────────────────────────────────

@Composable
private fun partsSection(parts: List<ru.autokulibin.core.models.TechCardPart>) {
    Column(verticalArrangement = Arrangement.spacedBy(AKSpacing.sm)) {
        Text(
            text = "Необходимые запчасти (${parts.size})",
            style = AKTypography.Caption,
            fontWeight = FontWeight.Semibold,
            color = TextSecondary
        )

        parts.forEach { part ->
            Row(
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier.fillMaxWidth()
            ) {
                Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
                    Text(
                        text = part.partName,
                        style = AKTypography.BodySmall,
                        color = TextPrimary
                    )
                    Text(
                        text = part.article,
                        style = AKTypography.Caption,
                        color = TextSecondary
                    )
                }
                Text(
                    text = String.format("%.0f ₽", part.price),
                    style = AKTypography.BodySmall,
                    fontWeight = FontWeight.Semibold,
                    color = TextPrimary
                )
            }
        }
    }
}

// ─── Actions Section ─────────────────────────────────────────────

@Composable
private fun actionsSection(
    tc: ru.autokulibin.core.models.TechCardResponse,
    viewModel: TechCardViewModel
) {
    when (tc.status) {
        TechCardStatus.READY -> {
            // Download button
            Button(
                onClick = { /* download docx */ },
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(8.dp)
            ) {
                Icon(
                    imageVector = Icons.Default.Download,
                    contentDescription = null,
                    modifier = Modifier.size(18.dp)
                )
                Spacer(modifier = Modifier.width(8.dp))
                Text("Скачать DOCX")
            }
        }
        TechCardStatus.EXPIRED -> {
            Button(
                onClick = { tc.generatedAt?.let { viewModel.regenerate(tc.techcardId, tc.diagnosisId) } },
                enabled = !isRegenerating,
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(8.dp),
                colors = ButtonDefaults.buttonColors(
                    containerColor = if (isRegenerating) Color(0xFF5F6368) else Primary
                )
            ) {
                if (isRegenerating) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(18.dp),
                        strokeWidth = 2.dp,
                        color = Color.White
                    )
                    Spacer(modifier = Modifier.width(8.dp))
                    Text("Перевыпуск…")
                } else {
                    Icon(
                        imageVector = Icons.Default.Refresh,
                        contentDescription = null,
                        modifier = Modifier.size(18.dp)
                    )
                    Spacer(modifier = Modifier.width(8.dp))
                    Text("Перевыпустить техкарту")
                }
            }
        }
        TechCardStatus.DOWNLOADED -> {
            OutlinedButton(
                onClick = { /* re-download */ },
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(8.dp)
            ) {
                Icon(
                    imageVector = Icons.Default.Refresh,
                    contentDescription = null,
                    modifier = Modifier.size(18.dp)
                )
                Spacer(modifier = Modifier.width(8.dp))
                Text("Повторно скачать")
            }
        }
        else -> {
            Text(
                text = "Статус: ${tc.status.displayName}",
                style = AKTypography.BodySmall,
                color = TextSecondary,
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(vertical = AKSpacing.md)
                    .background(Color(0xFFF8F9FA), RoundedCornerShape(8.dp))
                    .padding(AKSpacing.md),
                textAlign = androidx.compose.ui.text.style.TextAlign.Center
            )
        }
    }
}

// ─── Skeleton Detail Card ────────────────────────────────────────

@Composable
private fun SkeletonDetailCard() {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(12.dp)
    ) {
        Column(
            modifier = Modifier.padding(AKSpacing.md),
            verticalArrangement = Arrangement.spacedBy(AKSpacing.md)
        ) {
            // Header
            Row(horizontalArrangement = Arrangement.SpaceBetween) {
                Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Box(
                        modifier = Modifier
                            .width(120.dp)
                            .height(20.dp)
                            .background(Color(0xFFF8F9FA), RoundedCornerShape(4.dp))
                    )
                    Box(
                        modifier = Modifier
                            .width(80.dp)
                            .height(14.dp)
                            .background(Color(0xFFF8F9FA), RoundedCornerShape(4.dp))
                    )
                }
                Box(
                    modifier = Modifier
                        .width(70.dp)
                        .height(24.dp)
                        .background(Color(0xFFF8F9FA), RoundedCornerShape(16.dp))
                )
            }

            // Date
            Box(
                modifier = Modifier
                    .fillMaxWidth(0.7f)
                    .height(14.dp)
                    .background(Color(0xFFF8F9FA), RoundedCornerShape(4.dp))
            )

            // Summary
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(60.dp)
                    .background(Color(0xFFF8F9FA), RoundedCornerShape(4.dp))
            )

            // Parts header
            Box(
                modifier = Modifier
                    .width(140.dp)
                    .height(14.dp)
                    .background(Color(0xFFF8F9FA), RoundedCornerShape(4.dp))
            )
            for (i in 0..2) {
                Row(horizontalArrangement = Arrangement.SpaceBetween) {
                    Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                        Box(
                            modifier = Modifier
                                .width(140.dp)
                                .height(16.dp)
                                .background(Color(0xFFF8F9FA), RoundedCornerShape(4.dp))
                        )
                        Box(
                            modifier = Modifier
                                .width(60.dp)
                                .height(12.dp)
                                .background(Color(0xFFF8F9FA), RoundedCornerShape(4.dp))
                        )
                    }
                    Box(
                        modifier = Modifier
                            .width(50.dp)
                            .height(16.dp)
                            .background(Color(0xFFF8F9FA), RoundedCornerShape(4.dp))
                    )
                }
            }
        }
    }
}
