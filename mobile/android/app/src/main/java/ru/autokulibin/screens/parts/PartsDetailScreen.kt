/*
 * PartsDetailScreen.kt
 *
 * MS-10: Part Detail + Analogs screen (Android/Compose).
 * Features: part info display, compatibility, analogs list,
 * loading states, error handling.
 * API: GET /parts/{id}, GET /parts/{id}/analogs
 */
package ru.autokulibin.screens.parts

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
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
import androidx.compose.ui.text.style.TextDecoration
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import ru.autokulibin.core.designsystem.*
import ru.autokulibin.core.models.Availability

/**
 * Part Detail + Analogs screen.
 *
 * @param partId The part ID to display.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun PartsDetailScreen(
    partId: String,
    onBack: () -> Unit,
    modifier: Modifier = Modifier,
    viewModel: PartsViewModel = hiltViewModel()
) {
    val selectedPart by viewModel.selectedPart.collectAsState()
    val analogs by viewModel.analogs.collectAsState()
    val isLoadingDetail by viewModel.isLoadingDetail.collectAsState()
    val isLoadingAnalogs by viewModel.isLoadingAnalogs.collectAsState()
    val detailError by viewModel.detailError.collectAsState()

    LaunchedEffect(partId) {
        viewModel.loadPartDetail(partId)
    }

    Scaffold(
        modifier = modifier,
        topBar = {
            TopAppBar(
                title = { Text("Детали запчасти") },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(
                            imageVector = Icons.AutoMirrored.Default.ArrowBack,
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
                isLoadingDetail -> {
                    SkeletonDetailCard()
                    Text("Загрузка аналогов…", style = AKTypography.BodySmall, color = TextSecondary)
                }
                selectedPart != null -> {
                    // ── Part Detail ──
                    PartDetailCard(detail = selectedPart!!)

                    // ── Analogs ──
                    if (analogs.isNotEmpty()) {
                        AnalogsSection(analogs)
                    } else if (isLoadingAnalogs) {
                        ProgressIndicator()
                    }
                }
                detailError != null -> {
                    EmptyState(
                        icon = Icons.Default.Warning,
                        title = "Ошибка",
                        subtitle = detailError!!
                    )
                }
            }
        }
    }
}

// MARK: - Part Detail Card

@Composable
private fun PartDetailCard(detail: ru.autokulibin.core.models.PartDetail) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(12.dp),
        tonalElevation = 2.dp
    ) {
        Column(modifier = Modifier.padding(AKSpacing.md), spacing = AKSpacing.md) {
            // Header
            Column(horizontalAlignment = Alignment.Start, verticalArrangement = Arrangement.spacedBy(2.dp)) {
                Text(
                    text = detail.brand,
                    style = AKTypography.Caption,
                    fontWeight = FontWeight.Semibold,
                    color = Primary
                )
                Text(
                    text = detail.name,
                    style = AKTypography.HeadingSmall,
                    color = TextPrimary
                )
            }

            Divider(color = TextSecondary.copy(alpha = 0.2f))

            // Article
            Row(
                horizontalArrangement = Arrangement.SpaceBetween,
                modifier = Modifier.fillMaxWidth()
            ) {
                Text("Артикул:", style = AKTypography.Caption, color = TextSecondary)
                Text(
                    text = detail.article,
                    style = AKTypography.Caption,
                    fontWeight = FontWeight.Medium,
                    color = TextPrimary
                )
            }

            // Description
            detail.description?.let { desc ->
                Text(
                    text = desc,
                    style = AKTypography.BodySmall,
                    color = TextSecondary
                )
            }

            Divider(color = TextSecondary.copy(alpha = 0.2f))

            // Price + Availability
            Row(
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.Top,
                modifier = Modifier.fillMaxWidth()
            ) {
                Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
                    Text("Цена", style = AKTypography.Caption, color = TextSecondary)
                    Row(verticalAlignment = Alignment.Bottom) {
                        Text(
                            text = String.format("%.0f ₽", detail.price),
                            style = AKTypography.HeadingMedium,
                            fontWeight = FontWeight.Bold,
                            color = TextPrimary
                        )
                        detail.originalPrice?.takeIf { it > detail.price }?.let { original ->
                            Text(
                                text = String.format("%.0f ₽", original),
                                style = AKTypography.Caption,
                                color = TextSecondary,
                                textDecoration = TextDecoration.LineThrough,
                                modifier = Modifier.padding(start = AKSpacing.sm)
                            )
                        }
                    }
                }

                Spacer(modifier = Modifier.weight(1f))

                // Availability badge
                AvailabilityBadge(detail.availability)
            }
        }
    }
}

@Composable
private fun AvailabilityBadge(availability: Availability) {
    val badgeColor = when (availability) {
        Availability.IN_STOCK -> Color(0xFF22C55E)
        Availability.LOW -> Color(0xFFF59E0B)
        Availability.OUT_OF_STOCK -> Color(0xFFEF4444)
    }
    val icon = when (availability) {
        Availability.IN_STOCK -> Icons.Default.CheckCircle
        Availability.LOW -> Icons.Default.Warning
        Availability.OUT_OF_STOCK -> Icons.Default.Cancel
    }

    Row(
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(4.dp),
        modifier = Modifier
            .padding(horizontal = AKSpacing.md, vertical = AKSpacing.xs)
            .background(badgeColor.copy(alpha = 0.12), RoundedCornerShape(16.dp))
            .padding(horizontal = AKSpacing.md, vertical = AKSpacing.xs)
    ) {
        Icon(
            imageVector = icon,
            contentDescription = null,
            tint = badgeColor,
            modifier = Modifier.size(12.dp)
        )
        Text(
            text = availability.displayName,
            style = AKTypography.Caption,
            fontWeight = FontWeight.Semibold,
            color = badgeColor
        )
    }
}

// MARK: - Analogs Section

@Composable
private fun AnalogsSection(analogs: List<ru.autokulibin.core.models.PartItem>) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(12.dp),
        tonalElevation = 2.dp
    ) {
        Column(modifier = Modifier.padding(AKSpacing.md), verticalArrangement = Arrangement.spacedBy(AKSpacing.sm)) {
            Text(
                text = "Аналоги",
                style = AKTypography.HeadingSmall,
                fontWeight = FontWeight.Semibold,
                color = TextPrimary
            )

            analogs.forEach { analog ->
                AnalogRow(analog = analog)
            }
        }
    }
}

@Composable
private fun AnalogRow(analog: ru.autokulibin.core.models.PartItem) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 2.dp),
        shape = RoundedCornerShape(8.dp),
        colors = CardDefaults.cardColors(containerColor = Color(0xFFF8F9FA))
    ) {
        Column(modifier = Modifier.padding(AKSpacing.sm), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Row(
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = analog.manufacturer ?: analog.article,
                    style = AKTypography.Caption,
                    fontWeight = FontWeight.Semibold,
                    color = Primary
                )
                Text(
                    text = analog.displayPrice,
                    style = AKTypography.BodySmall,
                    fontWeight = FontWeight.Semibold,
                    color = TextPrimary
                )
            }

            Text(
                text = analog.name,
                style = AKTypography.BodySmall,
                color = TextSecondary,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis
            )

            // Compatibility progress bar
            val compColor = when {
                analog.compatibility >= 0.8 -> Color(0xFF22C55E)
                analog.compatibility >= 0.5 -> Color(0xFFF59E0B)
                else -> TextSecondary
            }
            Surface(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(4.dp)
                    .clip(RoundedCornerShape(2.dp)),
                color = Color(0xFFF8F9FA)
            ) {
                Box(
                    modifier = Modifier
                        .fillMaxSize()
                        .fillMaxWidth(analog.compatibility)
                        .background(compColor)
                )
            }
        }
    }
}

// MARK: - Skeleton Detail Card

@Composable
private fun SkeletonDetailCard() {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(12.dp)
    ) {
        Column(modifier = Modifier.padding(AKSpacing.md), verticalArrangement = Arrangement.spacedBy(AKSpacing.md)) {
            // Brand
            Box(
                modifier = Modifier
                    .width(80.dp)
                    .height(14.dp)
                    .background(Color(0xFFF8F9FA), RoundedCornerShape(4.dp))
            )
            // Name
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(20.dp)
                    .background(Color(0xFFF8F9FA), RoundedCornerShape(4.dp))
            )
            // Article row
            Row(horizontalArrangement = Arrangement.SpaceBetween) {
                Box(
                    modifier = Modifier
                        .width(50.dp)
                        .height(14.dp)
                        .background(Color(0xFFF8F9FA), RoundedCornerShape(4.dp))
                )
                Box(
                    modifier = Modifier
                        .width(60.dp)
                        .height(14.dp)
                        .background(Color(0xFFF8F9FA), RoundedCornerShape(4.dp))
                )
            }
            // Description
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(40.dp)
                    .background(Color(0xFFF8F9FA), RoundedCornerShape(4.dp))
            )
            // Price + Availability
            Row(horizontalArrangement = Arrangement.SpaceBetween) {
                Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Box(
                        modifier = Modifier
                            .width(40.dp)
                            .height(12.dp)
                            .background(Color(0xFFF8F9FA), RoundedCornerShape(4.dp))
                    )
                    Box(
                        modifier = Modifier
                            .width(80.dp)
                            .height(22.dp)
                            .background(Color(0xFFF8F9FA), RoundedCornerShape(4.dp))
                    )
                }
                Spacer(modifier = Modifier.weight(1f))
                Box(
                    modifier = Modifier
                        .width(80.dp)
                        .height(24.dp)
                        .background(Color(0xFFF8F9FA), RoundedCornerShape(12.dp))
                )
            }
        }
    }
}
