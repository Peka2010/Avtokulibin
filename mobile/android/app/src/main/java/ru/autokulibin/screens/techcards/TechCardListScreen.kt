/*
 * TechCardListScreen.kt
 *
 * MS-12: Tech Cards List screen (Android/Compose).
 * Features: list of tech cards with status badges, car info,
 * pull-to-refresh, empty state.
 * API: GET /techcards/history
 */
package ru.autokulibin.screens.techcards

import androidx.compose.foundation.background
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
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import ru.autokulibin.core.designsystem.*
import ru.autokulibin.core.models.TechCardResponse

/**
 * Tech Card List screen.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun TechCardListScreen(
    modifier: Modifier = Modifier,
    viewModel: TechCardViewModel = hiltViewModel()
) {
    val state by viewModel.listState.collectAsState()

    LaunchedEffect(Unit) {
        viewModel.loadHistory()
    }

    Scaffold(
        modifier = modifier,
        topBar = {
            TopAppBar(
                title = { Text("Техкарты") },
                navigationIcon = {
                    IconButton(onClick = { /* pop back */ }) {
                        Icon(
                            imageVector = Icons.Default.ArrowBack,
                            contentDescription = "Назад"
                        )
                    }
                }
            )
        }
    ) { padding ->
        Box(modifier = Modifier.padding(padding)) {
            when {
                state.isLoading && state.techcards.isEmpty() -> {
                    // ── Skeleton Loading ──
                    LazyColumn(
                        modifier = Modifier.fillMaxSize(),
                        verticalArrangement = Arrangement.spacedBy(AKSpacing.md),
                        contentPadding = PaddingValues(AKSpacing.md)
                    ) {
                        items(3) { SkeletonTechCardRow() }
                    }
                }
                state.techcards.isEmpty() -> {
                    // ── Empty State ──
                    EmptyState(
                        icon = Icons.Default.Description,
                        title = "Техкарт пока нет",
                        subtitle = "Техкарты создаются\nавтоматически после\nподтверждения диагностики"
                    )
                }
                else -> {
                    // ── Tech Cards List ──
                    LazyColumn(
                        contentPadding = PaddingValues(AKSpacing.md),
                        verticalArrangement = Arrangement.spacedBy(AKSpacing.sm)
                    ) {
                        items(state.techcards, key = { it.techcardId }) { tc ->
                            TechCardRow(tc = tc)
                        }
                    }
                }
            }
        }
    }
}

// ─── Tech Card Row ───────────────────────────────────────────────

@Composable
private fun TechCardRow(tc: TechCardResponse) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(12.dp),
        tonalElevation = 1.dp
    ) {
        Row(
            horizontalArrangement = Arrangement.spacedBy(AKSpacing.md),
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier.padding(AKSpacing.md)
        ) {
            // Status icon
            val statusColor = when (tc.status) {
                TechCardStatus.READY, TechCardStatus.DOWNLOADED -> Color(0xFF22C55E)
                TechCardStatus.PENDING, TechCardStatus.GENERATING -> Color(0xFFF59E0B)
                TechCardStatus.EXPIRED, TechCardStatus.FAILED -> Color(0xFFEF4444)
                TechCardStatus.ARCHIVED -> Color(0xFF5F6368)
            }

            Icon(
                imageVector = Icons.Default.Description,
                contentDescription = null,
                tint = statusColor,
                modifier = Modifier.size(40.dp)
            )

            // Car + diagnosis
            Column(
                modifier = Modifier.weight(1f),
                verticalArrangement = Arrangement.spacedBy(2.dp)
            ) {
                Text(
                    text = "${tc.carMake} ${tc.carModel} ${tc.carYear}",
                    style = AKTypography.BodyMedium,
                    fontWeight = androidx.compose.ui.text.font.FontWeight.Semibold,
                    color = TextPrimary
                )
                tc.diagnosisSummary?.let { summary ->
                    Text(
                        text = summary,
                        style = AKTypography.Caption,
                        color = TextSecondary,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis
                    )
                }
                Text(
                    text = tc.createdAt,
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
                fontWeight = androidx.compose.ui.text.font.FontWeight.Semibold,
                color = badgeColor,
                modifier = Modifier
                    .padding(horizontal = AKSpacing.md, vertical = AKSpacing.xs)
                    .background(badgeColor.copy(alpha = 0.12), RoundedCornerShape(16.dp))
                    .padding(horizontal = AKSpacing.md, vertical = AKSpacing.xs)
            )
        }
    }
}

// ─── Skeleton Row ────────────────────────────────────────────────

@Composable
private fun SkeletonTechCardRow() {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(12.dp)
    ) {
        Row(
            horizontalArrangement = Arrangement.spacedBy(AKSpacing.md),
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier.padding(AKSpacing.md)
        ) {
            // Icon placeholder
            Box(
                modifier = Modifier
                    .size(40.dp)
                    .background(Color(0xFFF8F9FA), RoundedCornerShape(8.dp))
            )

            Column(
                modifier = Modifier.weight(1f),
                verticalArrangement = Arrangement.spacedBy(4.dp)
            ) {
                Box(
                    modifier = Modifier
                        .width(120.dp)
                        .height(18.dp)
                        .background(Color(0xFFF8F9FA), RoundedCornerShape(4.dp))
                )
                Box(
                    modifier = Modifier
                        .width(180.dp)
                        .height(12.dp)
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
                    .width(70.dp)
                    .height(20.dp)
                    .background(Color(0xFFF8F9FA), RoundedCornerShape(16.dp))
            )
        }
    }
}

// ─── Empty State ─────────────────────────────────────────────────

@Composable
private fun EmptyState(
    icon: androidx.compose.ui.graphics.vector.ImageVector,
    title: String,
    subtitle: String
) {
    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(AKSpacing.lg),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Center
    ) {
        Icon(
            imageVector = icon,
            contentDescription = null,
            modifier = Modifier.size(48.dp),
            tint = TextSecondary.copy(alpha = 0.5f)
        )
        Spacer(modifier = Modifier.height(AKSpacing.md))
        Text(
            text = title,
            style = AKTypography.HeadingMedium,
            color = TextPrimary,
            textAlign = androidx.compose.ui.text.style.TextAlign.Center
        )
        Spacer(modifier = Modifier.height(AKSpacing.xs))
        Text(
            text = subtitle,
            style = AKTypography.BodyMedium,
            color = TextSecondary,
            textAlign = androidx.compose.ui.text.style.TextAlign.Center
        )
    }
}
