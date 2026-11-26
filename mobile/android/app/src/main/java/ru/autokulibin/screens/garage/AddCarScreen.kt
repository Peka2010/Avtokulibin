//
//  AddCarScreen.kt
//  AutoKulibin
//
//  MS-04: Add/Edit Car screen (Android/Compose equivalent).
//  Features: dual input — catalog search (make→model→year) + manual form
//  with validation (make, model, year required; VIN optional 17 chars).
//  API: POST /cars
//

package ru.autokulibin.screens.garage

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.TextFieldValue
import androidx.compose.ui.unit.dp
import ru.autokulibin.core.designsystem.*

/**
 * Add/Edit Car screen.
 *
 * @param mode .Add (default) or .Edit(car).
 * @param onSave Called when car is saved successfully.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun AddCarScreen(
    mode: AddCarMode = AddCarMode.Add,
    onSave: () -> Unit,
    modifier: Modifier = Modifier,
    viewModel: AddCarViewModel = hiltViewModel()
) {
    val state by viewModel.state.collectAsState()
    
    Scaffold(
        modifier = modifier,
        topBar = {
            TopAppBar(
                title = {
                    Text(
                        text = if (mode is AddCarMode.Edit) "Редактировать" else "Добавить авто"
                    )
                },
                navigationIcon = {
                    IconButton(onClick = { /* Dismiss */ }) {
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
                .padding(horizontal = AKSpacing.lg),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            // ── Mode header ──
            Text(
                text = if (mode is AddCarMode.Edit) "Редактировать автомобиль" else "Добавить автомобиль",
                style = AKTypography.HeadingMedium,
                color = TextPrimary,
                modifier = Modifier.padding(top = AKSpacing.md)
            )
            
            Spacer(modifier = Modifier.height(AKSpacing.lg))
            
            // ── Input mode toggle ──
            SegmentedButtonRow(state.inputMode) { mode ->
                viewModel.setInputMode(mode)
            }
            
            Spacer(modifier = Modifier.height(AKSpacing.lg))
            
            // ── Catalog search flow ──
            if (state.inputMode == InputMode.Catalog) {
                CatalogSection(
                    makeText = state.catalogMakeText,
                    onMakeTextChanged = { viewModel.onCatalogMakeChanged(it) },
                    modelText = state.catalogModelText,
                    onModelTextChanged = { viewModel.onCatalogModelChanged(it) },
                    selectedMake = state.selectedMake,
                    onSelectMake = { viewModel.selectMake(it) },
                    selectedModel = state.selectedModel,
                    onSelectModel = { viewModel.selectModel(it) },
                    selectedYear = state.selectedYear,
                    onSelectYear = { viewModel.selectYear(it) },
                    catalogMakes = state.catalogMakes,
                    catalogModels = state.catalogModels
                )
            }
            
            Spacer(modifier = Modifier.height(AKSpacing.lg))
            
            // ── Manual form ──
            ManualFormSection(
                make = state.manualMake,
                onMakeChanged = { viewModel.onManualMakeChanged(it) },
                model = state.manualModel,
                onModelChanged = { viewModel.onManualModelChanged(it) },
                yearText = state.manualYearText,
                onYearChanged = { viewModel.onManualYearChanged(it) },
                vin = state.manualVin,
                onVinChanged = { viewModel.onManualVinChanged(it) }
            )
            
            Spacer(modifier = Modifier.height(AKSpacing.lg))
            
            // ── Submit button ──
            Button(
                onClick = { viewModel.saveCar(onSave) },
                enabled = state.canSubmit && !state.isLoading,
                modifier = Modifier
                    .fillMaxWidth()
                    .height(48.dp)
                    .clip(RoundedCornerShape(12.dp)),
                colors = ButtonDefaults.buttonColors(
                    containerColor = if (state.canSubmit) Primary else Primary.copy(alpha = 0.4f)
                )
            ) {
                if (state.isLoading) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(20.dp),
                        color = Color.White,
                        strokeWidth = 2.dp
                    )
                    Spacer(modifier = Modifier.width(8.dp))
                }
                Text(
                    text = if (mode is AddCarMode.Edit) "Сохранить" else "Добавить автомобиль",
                    style = AKTypography.ButtonText,
                    color = Color.White
                )
            }
            
            Spacer(modifier = Modifier.height(AKSpacing.lg))
        }
    }
}

// MARK: - Input Mode Segmented Button Row

@Composable
private fun SegmentedButtonRow(
    selected: InputMode,
    onSelectedChanged: (InputMode) -> Unit
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = AKSpacing.lg),
        horizontalArrangement = Arrangement.spacedBy(AKSpacing.sm)
    ) {
        InputMode.values().forEach { mode ->
            val isSelected = mode == selected
            val label = when (mode) {
                InputMode.Catalog -> "Каталог"
                InputMode.Manual -> "Ручной ввод"
            }
            
            FilledTonalButton(
                onClick = { onSelectedChanged(mode) },
                modifier = Modifier.weight(1f),
                shape = RoundedCornerShape(8.dp),
                colors = ButtonDefaults.buttonColors(
                    containerColor = if (isSelected) Primary else Color(0xFFF8F9FA),
                    contentColor = if (isSelected) Color.White else TextSecondary
                )
            ) {
                Text(label, style = AKTypography.BodyMedium)
            }
        }
    }
}

// MARK: - Catalog Section

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun CatalogSection(
    makeText: String,
    onMakeTextChanged: (String) -> Unit,
    modelText: String,
    onModelTextChanged: (String) -> Unit,
    selectedMake: String?,
    onSelectMake: (String) -> Unit,
    selectedModel: String?,
    onSelectModel: (String) -> Unit,
    selectedYear: Int?,
    onSelectYear: (Int) -> Unit,
    catalogMakes: List<String>,
    catalogModels: List<String>
) {
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = AKSpacing.lg),
        verticalArrangement = Arrangement.spacedBy(AKSpacing.md)
    ) {
        // Make search
        Text("Марка", style = AKTypography.BodySmall, color = TextSecondary)
        OutlinedTextField(
            value = makeText,
            onValueChange = onMakeTextChanged,
            placeholder = { Text("Поиск: Toyota") },
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(8.dp)
        )
        
        // Selected make
        selectedMake?.let {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 16.dp)
                    .padding(vertical = 12.dp)
                    .background(Color(0xFFE8F0FE), shape = RoundedCornerShape(8.dp)),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(it, style = AKTypography.BodyLarge, color = TextPrimary)
                Spacer(modifier = Modifier.weight(1f))
            }
        }
        
        // Model search
        Text("Модель", style = AKTypography.BodySmall, color = TextSecondary)
        OutlinedTextField(
            value = modelText,
            onValueChange = onModelTextChanged,
            placeholder = { Text("Поиск: Camry") },
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(8.dp)
        )
        
        // Year selection (scrollable chips)
        Text("Год выпуска", style = AKTypography.BodySmall, color = TextSecondary)
        selectedYear?.let { year ->
            Text(
                text = "$year",
                style = AKTypography.BodyLarge,
                color = TextPrimary,
                modifier = Modifier
                    .padding(horizontal = 16.dp)
                    .padding(vertical = 12.dp)
                    .background(Color(0xFFE8F0FE), shape = RoundedCornerShape(8.dp))
            )
        } ?: run {
            val currentYear = java.util.Calendar.getInstance().get(java.util.Calendar.YEAR)
            HorizontalDivider(modifier = Modifier.height(1.dp))
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(vertical = AKSpacing.sm),
                horizontalArrangement = Arrangement.spacedBy(AKSpacing.sm)
            ) {
                (currentYear - 30)..(currentYear + 1).forEach { year ->
                    FilterChip(
                        onClick = { onSelectYear(year) },
                        selected = selectedYear == year,
                        label = { Text("$year", style = AKTypography.BodyMedium) },
                        shape = RoundedCornerShape(8.dp)
                    )
                }
            }
        }
    }
}

// MARK: - Manual Form Section

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun ManualFormSection(
    make: String,
    onMakeChanged: (String) -> Unit,
    model: String,
    onModelChanged: (String) -> Unit,
    yearText: String,
    onYearChanged: (String) -> Unit,
    vin: String,
    onVinChanged: (String) -> Unit
) {
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = AKSpacing.lg),
        verticalArrangement = Arrangement.spacedBy(AKSpacing.md)
    ) {
        // Make (required)
        Text("Марка *", style = AKTypography.BodySmall, color = TextSecondary)
        OutlinedTextField(
            value = make,
            onValueChange = onMakeChanged,
            placeholder = { Text("Toyota") },
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(8.dp)
        )
        
        // Model (required)
        Text("Модель *", style = AKTypography.BodySmall, color = TextSecondary)
        OutlinedTextField(
            value = model,
            onValueChange = onModelChanged,
            placeholder = { Text("Camry") },
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(8.dp)
        )
        
        // Year (required)
        Text("Год выпуска *", style = AKTypography.BodySmall, color = TextSecondary)
        OutlinedTextField(
            value = yearText,
            onValueChange = onYearChanged,
            placeholder = { Text("2019") },
            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(8.dp)
        )
        
        // VIN (optional)
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text("VIN", style = AKTypography.BodySmall, color = TextSecondary)
            Text(" (необязательно)", style = AKTypography.BodySmall, color = TextSecondary.copy(alpha = 0.7f))
        }
        OutlinedTextField(
            value = vin,
            onValueChange = {
                // Uppercase only
                onVinChanged(it.uppercase())
            },
            placeholder = { Text("JT2...X47") },
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(8.dp)
        )
        
        if (vin.isNotEmpty() && vin.length != 17) {
            Text(
                "VIN должен содержать 17 символов",
                style = AKTypography.BodySmall,
                color = Color(0xFFD32F2F)
            )
        }
    }
}

// MARK: - Enums & Data Classes

sealed interface AddCarMode {
    object Add : AddCarMode
    data class Edit(val carId: String) : AddCarMode
}

enum class InputMode {
    Catalog,
    Manual
}
