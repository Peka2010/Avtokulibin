/*
 * DiagnosisStartScreen.kt
 *
 * MS-05: Diagnosis Start — car selection screen.
 * Shows list of user's cars with a "Диагностика" button on each card.
 * Tapped car becomes selected, user navigates to DiagnosisInputScreen.
 */
package ru.autokulibin.screens.diagnosis

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import ru.autokulibin.core.designsystem.*
import ru.autokulibin.core.models.CarItem
import ru.autokulibin.core.models.CarListResponse

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun DiagnosisStartScreen(
    onDiagnose: (CarItem) -> Unit,
    modifier: Modifier = Modifier,
    viewModel: DiagnosisViewModel = hiltViewModel(),
) {
    val cars by viewModel.cars.collectAsState()
    val isLoading by viewModel.isLoadingCars.collectAsState()
    val error by viewModel.carError.collectAsState()

    LaunchedEffect(Unit) { viewModel.loadCars() }

    Scaffold(
        modifier = modifier,
        topBar = {
            TopAppBar(
                title = { Text("Выберите автомобиль") },
                navigationIcon = {
                    IconButton(onClick = { /* navigate back */ }) {
                        Icon(Icons.Default.ArrowBack, contentDescription = "Назад")
                    }
                },
            )
        },
    ) { padding ->
        when {
            isLoading -> LoadingSkeleton(padding)
            error != null -> ErrorState(padding, error!!, onRetry = { viewModel.loadCars() })
            cars.isEmpty() -> EmptyState(padding)
            else -> CarList(padding, cars, onDiagnose)
        }
    }
}

// ─── Car List ────────────────────────────────────────────────────

@Composable
private fun CarList(
    padding: PaddingValues,
    cars: List<CarItem>,
    onDiagnose: (CarItem) -> Unit,
) {
    LazyColumn(
        modifier = Modifier
            .fillMaxSize()
            .padding(padding),
        contentPadding = PaddingValues(vertical = 8.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        items(cars, key = { it.id }) { car ->
            CarSelectionCard(car = car, onClick = { onDiagnose(car) })
        }
    }
}

@Composable
private fun CarSelectionCard(
    car: CarItem,
    onClick: () -> Unit,
) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = AKSpacing.md)
            .clickable(onClick = onClick),
        shape = MaterialTheme.shapes.medium,
    ) {
        Row(
            modifier = Modifier
                .padding(horizontal = AKSpacing.md, vertical = AKSpacing.sm),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            // Car icon
            Box(
                modifier = Modifier
                    .size(56.dp)
                    .clip(CircleShape)
                    .background(Color(0xFFE8F0FE)),
                contentAlignment = Alignment.Center,
            ) {
                Icon(
                    imageVector = Icons.Default.Car,
                    contentDescription = null,
                    tint = AKColors.Primary,
                    modifier = Modifier.size(28.dp),
                )
            }

            Spacer(modifier = Modifier.width(AKSpacing.md))

            // Car info
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = carDisplayName(car),
                    style = MaterialTheme.typography.bodyLarge.copy(fontWeight = FontWeight.Medium),
                    color = AKColors.TextPrimary,
                    maxLines = 1,
                )
                car.vin?.let { vin ->
                    Text(
                        text = "VIN: ${vin.take(8)}***",
                        style = MaterialTheme.typography.bodySmall,
                        color = AKColors.TextSecondary,
                    )
                }
            }

            // Chevron
            Icon(
                imageVector = Icons.Default.ChevronRight,
                contentDescription = null,
                tint = AKColors.TextSecondary,
                modifier = Modifier.size(20.dp),
            )
        }
    }
}

// ─── Empty State ─────────────────────────────────────────────────

@Composable
private fun EmptyState(padding: PaddingValues) {
    Box(
        modifier = Modifier
            .fillMaxSize()
            .padding(padding),
        contentAlignment = Alignment.Center,
    ) {
        Column(horizontalAlignment = Alignment.CenterHorizontally, spacing = AKSpacing.lg) {
            Icon(
                imageVector = Icons.Default.Car,
                contentDescription = null,
                tint = AKColors.TextSecondary,
                modifier = Modifier.size(56.dp),
            )
            Text(
                text = "У вас пока нет автомобилей",
                style = MaterialTheme.typography.titleMedium,
                color = AKColors.TextPrimary,
            )
            Text(
                text = "Добавьте автомобиль из раздела «Мои авто»",
                style = MaterialTheme.typography.bodyMedium,
                color = AKColors.TextSecondary,
            )
        }
    }
}

// ─── Loading Skeleton ────────────────────────────────────────────

@Composable
private fun LoadingSkeleton(padding: PaddingValues) {
    LazyColumn(
        modifier = Modifier
            .fillMaxSize()
            .padding(padding),
        contentPadding = PaddingValues(vertical = AKSpacing.md),
        verticalArrangement = Arrangement.spacedBy(AKSpacing.sm),
    ) {
        items(5) { _ ->
            Card(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = AKSpacing.md)
                    .height(72.dp),
                shape = MaterialTheme.shapes.medium,
            ) {
                Box(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(AKSpacing.md),
                ) {
                    // Shimmer placeholder
                    Box(
                        modifier = Modifier
                            .fillMaxWidth()
                            .height(20.dp)
                            .clip(MaterialTheme.shapes.medium)
                            .background(AKColors.BackgroundSecondary),
                    )
                }
            }
        }
    }
}

// ─── Error State ─────────────────────────────────────────────────

@Composable
private fun ErrorState(padding: PaddingValues, message: String, onRetry: () -> Unit) {
    Box(
        modifier = Modifier
            .fillMaxSize()
            .padding(padding),
        contentAlignment = Alignment.Center,
    ) {
        Column(horizontalAlignment = Alignment.CenterHorizontally, spacing = AKSpacing.md) {
            Icon(
                imageVector = Icons.Default.Error,
                contentDescription = null,
                tint = AKColors.Danger,
                modifier = Modifier.size(40.dp),
            )
            Text(
                text = "Не удалось загрузить автомобили",
                style = MaterialTheme.typography.titleMedium,
                color = AKColors.TextPrimary,
            )
            Text(
                text = message,
                style = MaterialTheme.typography.bodySmall,
                color = AKColors.TextSecondary,
            )
            Button(onClick = onRetry) {
                Text("Повторить")
            }
        }
    }
}

// ─── Helpers ─────────────────────────────────────────────────────

private fun carDisplayName(car: CarItem): String {
    return buildString {
        append(car.make)
        if (car.model.isNotBlank()) append(" ${car.model}")
        if (car.year.isNotBlank()) append(" ${car.year}")
    }
}
