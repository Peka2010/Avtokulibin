/*
 * PartsSearchScreen.kt
 *
 * MS-09: Parts Search / Catalog screen (Android/Compose).
 * Features: search bar, brand filter chips, results list,
 * pull-to-refresh, empty state, skeleton loading.
 * API: GET /parts/catalog, GET /parts/search?car_id=&query=
 */
package ru.autokulibin.screens.parts

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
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

/**
 * Parts Search / Catalog screen.
 *
 * @param carId Optional pre-set car ID for targeted search.
 * @param onPartSelected Navigate to part detail.
 * @param onCollections Navigate to collections.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun PartsSearchScreen(
    carId: String? = null,
    onPartSelected: (String) -> Unit,
    onCollections: () -> Unit,
    modifier: Modifier = Modifier,
    viewModel: PartsViewModel = hiltViewModel()
) {
    val searchState by viewModel.searchState.collectAsState()
    val searchError by viewModel.searchError.collectAsState()
    val searchQuery by viewModel.searchQuery.collectAsState()

    var queryText by remember { mutableStateOf(searchQuery) }

    LaunchedEffect(carId) {
        if (carId != null) {
            // Pre-set car selected — will search when user types
        } else {
            viewModel.loadCatalog()
        }
    }

    Scaffold(
        modifier = modifier,
        topBar = {
            TopAppBar(
                title = { Text("Запчасти") },
                actions = {
                    IconButton(onClick = onCollections) {
                        Icon(
                            imageVector = Icons.Default.Folder,
                            contentDescription = "Коллекции"
                        )
                    }
                }
            )
        }
    ) { padding ->
        Box(modifier = Modifier.padding(padding)) {
            Column(modifier = Modifier.fillMaxSize()) {
                // ── Search Bar + Filters ──
                SearchAndFilterSection(
                    query = queryText,
                    onQueryChanged = { queryText = it },
                    onSearch = {
                        if (carId != null) {
                            viewModel.searchParts(carId = carId, query = queryText)
                        }
                    },
                    onClearQuery = { queryText = "" }
                )

                // ── Results ──
                when (searchState) {
                    is PartsSearchState.Loading -> {
                        LazyColumn(
                            modifier = Modifier.fillMaxSize(),
                            verticalArrangement = Arrangement.spacedBy(AKSpacing.md),
                            contentPadding = PaddingValues(AKSpacing.md)
                        ) {
                            items(3) { SkeletonPartCard() }
                        }
                    }
                    is PartsSearchState.Error -> {
                        EmptyState(
                            icon = Icons.Default.Warning,
                            title = searchError ?: "Ошибка",
                            subtitle = "Попробуйте изменить параметры поиска"
                        )
                    }
                    is PartsSearchState.Loaded -> {
                        val parts = (searchState as PartsSearchState.Loaded).parts
                        if (parts.isEmpty()) {
                            EmptyState(
                                icon = Icons.Default.Search,
                                title = "Запчасти не найдены",
                                subtitle = "Попробуйте изменить параметры поиска"
                            )
                        } else {
                            LazyColumn(
                                verticalArrangement = Arrangement.spacedBy(AKSpacing.md),
                                contentPadding = PaddingValues(AKSpacing.md)
                            ) {
                                items(parts, key = { it.id }) { part ->
                                    PartCard(part = part) {
                                        onPartSelected(part.id)
                                    }
                                }
                            }
                        }
                    }
                    else -> {
                        // Idle state — show catalog
                        LazyColumn(
                            verticalArrangement = Arrangement.spacedBy(AKSpacing.md),
                            contentPadding = PaddingValues(AKSpacing.md)
                        ) {
                            items(3) { SkeletonPartCard() }
                        }
                    }
                }
            }
        }
    }
}

// MARK: - Search And Filter Section

@Composable
private fun SearchAndFilterSection(
    query: String,
    onQueryChanged: (String) -> Unit,
    onSearch: () -> Unit,
    onClearQuery: () -> Unit
) {
    Column(modifier = Modifier.padding(AKSpacing.sm)) {
        // Search field
        Row(
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(AKSpacing.sm)
        ) {
            Icon(
                imageVector = Icons.Default.Search,
                contentDescription = null,
                tint = TextSecondary,
                modifier = Modifier.padding(start = AKSpacing.sm)
            )

            BasicTextField(
                value = query,
                onValueChange = onQueryChanged,
                modifier = Modifier
                    .weight(1f)
                    .background(Color(0xFFF8F9FA), RoundedCornerShape(8.dp))
                    .padding(horizontal = AKSpacing.sm, vertical = AKSpacing.xs),
                decorationBox = { innerTextField ->
                    if (query.isEmpty()) {
                        Text("Марка, артикул или название", color = TextSecondary)
                    }
                    innerTextField()
                }
            )

            if (query.isNotBlank()) {
                IconButton(onClick = onClearQuery) {
                    Icon(
                        imageVector = Icons.Default.Close,
                        contentDescription = "Очистить",
                        tint = TextSecondary
                    )
                }
            }

            IconButton(onClick = onSearch) {
                Icon(
                    imageVector = Icons.Default.ArrowUpward,
                    contentDescription = "Поиск",
                    tint = Primary
                )
            }
        }

        // Filter chips
        Spacer(modifier = Modifier.height(AKSpacing.xs))
        HorizontalFilterChips()
    }
}

@Composable
private fun HorizontalFilterChips() {
    val brands = listOf("", "Brembo", "TRW", "ATE")
    var selectedBrand by remember { mutableStateOf<String?>(null) }

    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.spacedBy(AKSpacing.sm)
    ) {
        brands.forEach { brand ->
            FilterChip(
                title = brand.takeIf { it.isNotEmpty() } ?: "Все",
                isSelected = selectedBrand == brand,
                onClick = { selectedBrand = if (selectedBrand == brand) null else brand }
            )
        }
    }
}

@Composable
private fun FilterChip(
    title: String,
    isSelected: Boolean,
    onClick: () -> Unit
) {
    Text(
        text = title,
        style = AKTypography.Caption,
        fontWeight = if (isSelected) FontWeight.Semibold else FontWeight.Normal,
        color = if (isSelected) Color.White else TextPrimary,
        modifier = Modifier
            .padding(horizontal = AKSpacing.md, vertical = AKSpacing.xs)
            .background(
                color = if (isSelected) Primary else BackgroundSecondary,
                shape = RoundedCornerShape(16.dp)
            )
            .clickable(onClick = onClick)
            .padding(horizontal = AKSpacing.md, vertical = AKSpacing.xs)
    )
}

// MARK: - Part Card

@Composable
private fun PartCard(
    part: PartItem,
    onTap: () -> Unit
) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onTap)
            .clip(RoundedCornerShape(12.dp)),
        shape = RoundedCornerShape(12.dp),
        tonalElevation = 2.dp
    ) {
        Column(modifier = Modifier.padding(AKSpacing.md), spacing = AKSpacing.sm) {
            // Brand + Article
            Row(
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = part.manufacturer ?: part.article,
                    style = AKTypography.Caption,
                    fontWeight = FontWeight.Semibold,
                    color = Primary
                )
                Text(
                    text = part.article,
                    style = AKTypography.Caption,
                    color = TextSecondary
                )
            }

            // Name
            Text(
                text = part.name,
                style = AKTypography.BodyMedium,
                color = TextPrimary,
                maxLines = 2
            )

            // Compatibility + Price
            Row(
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                // Compatibility
                val compColor = when {
                    part.compatibility >= 0.8 -> Color(0xFF22C55E)
                    part.compatibility >= 0.5 -> Color(0xFFF59E0B)
                    else -> TextSecondary
                }
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(2.dp)
                ) {
                    Icon(
                        imageVector = Icons.Default.CheckCircle,
                        contentDescription = null,
                        tint = compColor,
                        modifier = Modifier.size(12.dp)
                    )
                    Text(
                        text = part.compatibilityLabel,
                        style = AKTypography.Caption,
                        color = compColor
                    )
                }

                // Price
                Column(horizontalAlignment = Alignment.End) {
                    Text(
                        text = part.displayPrice,
                        style = AKTypography.HeadingSmall,
                        fontWeight = FontWeight.Semibold,
                        color = TextPrimary
                    )
                    if (part.hasDiscount) {
                        Text(
                            text = String.format("%.0f ₽", part.priceMax),
                            style = AKTypography.Caption,
                            color = TextSecondary,
                            textDecoration = TextDecoration.LineThrough
                        )
                    }
                }
            }
        }
    }
}

// MARK: - Skeleton Part Card

@Composable
fun SkeletonPartCard() {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(12.dp)),
        shape = RoundedCornerShape(12.dp)
    ) {
        Column(modifier = Modifier.padding(AKSpacing.md), spacing = AKSpacing.sm) {
            // Brand + Article
            Row(horizontalArrangement = Arrangement.SpaceBetween) {
                Box(
                    modifier = Modifier
                        .width(60.dp)
                        .height(14.dp)
                        .background(Color(0xFFF8F9FA), RoundedCornerShape(4.dp))
                )
                Box(
                    modifier = Modifier
                        .width(80.dp)
                        .height(14.dp)
                        .background(Color(0xFFF8F9FA), RoundedCornerShape(4.dp))
                )
            }

            // Name
            Box(
                modifier = Modifier
                    .fillMaxWidth(0.8f)
                    .height(18.dp)
                    .background(Color(0xFFF8F9FA), RoundedCornerShape(4.dp))
            )

            // Compatibility + Price
            Row(horizontalArrangement = Arrangement.SpaceBetween) {
                Box(
                    modifier = Modifier
                        .width(80.dp)
                        .height(12.dp)
                        .background(Color(0xFFF8F9FA), RoundedCornerShape(4.dp))
                )
                Box(
                    modifier = Modifier
                        .width(60.dp)
                        .height(16.dp)
                        .background(Color(0xFFF8F9FA), RoundedCornerShape(4.dp))
                )
            }
        }
    }
}
