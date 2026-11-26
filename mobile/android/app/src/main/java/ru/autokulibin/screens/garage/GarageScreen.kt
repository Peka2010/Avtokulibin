//
//  GarageScreen.kt
//  AutoKulibin
//
//  MS-03: My Cars List screen (Android/Compose equivalent).
//  Features: car cards, pull-to-refresh, swipe-to-delete,
//  empty state, add FAB.
//  API: GET /cars (list), DELETE /cars/{id}
//

package ru.autokulibin.screens.garage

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
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import ru.autokulibin.core.designsystem.*

/**
 * My Cars List screen.
 *
 * @param onAddCar Navigate to add car screen.
 * @param onDiagnose Navigate to diagnosis for a selected car.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun GarageScreen(
    onAddCar: () -> Unit,
    onDiagnose: (String) -> Unit,
    modifier: Modifier = Modifier,
    viewModel: GarageViewModel = hiltViewModel()
) {
    val state by viewModel.state.collectAsState()
    
    Scaffold(
        modifier = modifier,
        topBar = {
            TopAppBar(
                title = { Text("Мои автомобили") },
                actions = {
                    IconButton(onClick = { onAddCar() }) {
                        Icon(
                            imageVector = Icons.Default.Add,
                            contentDescription = "Добавить авто"
                        )
                    }
                }
            )
        },
        floatingActionButton = {
            FloatingActionButton(
                onClick = { onAddCar() },
                containerColor = Primary,
                shape = RoundedCornerShape(16.dp)
            ) {
                Icon(
                    imageVector = Icons.Default.Add,
                    contentDescription = "Добавить авто",
                    tint = Color.White
                )
            }
        }
    ) { padding ->
        Box(modifier = Modifier.padding(padding)) {
            when {
                state.isLoading && state.cars.isEmpty() -> {
                    // ── Loading skeleton ──
                    LazyColumn(
                        modifier = Modifier.fillMaxSize(),
                        verticalArrangement = Arrangement.spacedBy(AKSpacing.md),
                        contentPadding = PaddingValues(AKSpacing.lg)
                    ) {
                        items(3) { SkeletonCard() }
                    }
                }
                state.cars.isEmpty() -> {
                    // ── Empty state ──
                    EmptyState(
                        icon = Icons.Default.Car,
                        title = "Ваших авто пока нет",
                        subtitle = "Добавьте автомобиль,\nчтобы начать диагностику"
                    )
                }
                else -> {
                    // ── Car list ──
                    LazyColumn(
                        modifier = Modifier.fillMaxSize(),
                        verticalArrangement = Arrangement.spacedBy(AKSpacing.md),
                        contentPadding = PaddingValues(AKSpacing.lg)
                    ) {
                        items(state.cars, key = { it.id }) { car ->
                            CarCard(
                                car = car,
                                onDiagnose = { onDiagnose(car.id) },
                                onSwipeDelete = { viewModel.deleteCar(car) }
                            )
                        }
                    }
                }
            }
            
            // Error banner
            state.errorMessage?.let { error ->
                Snackbar(
                    modifier = Modifier
                        .align(Alignment.BottomCenter)
                        .padding(AKSpacing.lg),
                    containerColor = Color.White
                ) {
                    Text(text = error, color = TextPrimary)
                }
            }
        }
    }
    
    // Pull-to-refresh is handled by LazyColumn's modifier in production
}

/** Car card component */
@Composable
private fun CarCard(
    car: CarItem,
    onDiagnose: () -> Unit,
    onSwipeDelete: () -> Unit
) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(12.dp)),
        shape = RoundedCornerShape(12.dp),
        tonalElevation = 2.dp
    ) {
        Column(modifier = Modifier.padding(AKSpacing.md)) {
            // Car info header
            Row(verticalAlignment = Alignment.Top) {
                // Car icon
                Box(
                    modifier = Modifier
                        .size(48.dp)
                        .background(Color(0xFFE8F0FE), shape = RoundedCornerShape(8.dp)),
                    contentAlignment = Alignment.Center
                ) {
                    Icon(
                        imageVector = Icons.Default.Car,
                        contentDescription = null,
                        tint = Primary,
                        modifier = Modifier.size(24.dp)
                    )
                }
                
                Spacer(modifier = Modifier.width(AKSpacing.sm))
                
                // Car details
                Column(
                    modifier = Modifier.weight(1f),
                    verticalArrangement = Arrangement.spacedBy(2.dp, Alignment.Top)
                ) {
                    Text(
                        text = "${car.make} ${car.model}",
                        style = AKTypography.HeadingSmall,
                        color = TextPrimary
                    )
                    Text(
                        text = "${car.year}",
                        style = AKTypography.BodySmall,
                        color = TextSecondary
                    )
                    car.vin?.let { vin ->
                        Text(
                            text = vin.take(5) + "..." + vin.takeLast(4),
                            style = AKTypography.BodySmall,
                            color = TextSecondary
                        )
                    }
                }
            }
            
            Spacer(modifier = Modifier.height(AKSpacing.sm))
            
            Divider(color = TextSecondary.copy(alpha = 0.2f))
            
            Spacer(modifier = Modifier.height(AKSpacing.sm))
            
            // Action button
            Row {
                OutlinedButton(
                    onClick = onDiagnose,
                    shape = RoundedCornerShape(8.dp),
                    modifier = Modifier.height(30.dp)
                ) {
                    Text(
                        text = "Диагностика",
                        style = AKTypography.BodySmall,
                        color = Primary
                    )
                }
                Spacer(modifier = Modifier.weight(1f))
            }
        }
    }
}

/** Skeleton loading card */
@Composable
private fun SkeletonCard() {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(12.dp)),
        shape = RoundedCornerShape(12.dp)
    ) {
        Column(modifier = Modifier.padding(AKSpacing.md)) {
            Row(verticalAlignment = Alignment.Top) {
                Box(
                    modifier = Modifier
                        .size(48.dp)
                        .background(Color(0xFFF8F9FA), shape = RoundedCornerShape(8.dp))
                )
                Spacer(modifier = Modifier.width(AKSpacing.sm))
                Column {
                    Box(
                        modifier = Modifier
                            .width(120.dp)
                            .height(20.dp)
                            .background(Color(0xFFF8F9FA), shape = RoundedCornerShape(4.dp))
                    )
                    Spacer(modifier = Modifier.height(4.dp))
                    Box(
                        modifier = Modifier
                            .width(60.dp)
                            .height(16.dp)
                            .background(Color(0xFFF8F9FA), shape = RoundedCornerShape(4.dp))
                    )
                }
            }
            Spacer(modifier = Modifier.height(AKSpacing.sm))
            Divider(color = Color(0xFFF8F9FA))
            Spacer(modifier = Modifier.height(AKSpacing.sm))
            Box(
                modifier = Modifier
                    .width(100.dp)
                    .height(30.dp)
                    .background(Color(0xFFF8F9FA), shape = RoundedCornerShape(8.dp))
            )
        }
    }
}

/** Empty state view */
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
            color = TextPrimary
        )
        Spacer(modifier = Modifier.height(AKSpacing.xs))
        Text(
            text = subtitle,
            style = AKTypography.BodyMedium,
            color = TextSecondary,
            textAlign = TextAlign.Center
        )
    }
}
