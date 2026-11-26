//
//  AddCarViewModel.kt
//  AutoKulibin
//
//  MS-04: ViewModel for Add/Edit Car screen.
//  Handles catalog search filtering, manual form validation, and API submission.
//

package ru.autokulibin.screens.garage

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.*
import kotlinx.coroutines.launch
import ru.autokulibin.core.network.ApiClient
import javax.inject.Inject

/** UI state for the add/edit car screen. */
data class AddCarState(
    val inputMode: InputMode = InputMode.Catalog,
    
    // Catalog fields
    val catalogMakeText: String = "",
    val catalogModelText: String = "",
    val selectedMake: String? = null,
    val selectedModel: String? = null,
    val selectedYear: Int? = null,
    val catalogMakes: List<String> = emptyList(),
    val catalogModels: List<String> = emptyList(),
    
    // Manual form fields
    val manualMake: String = "",
    val manualModel: String = "",
    val manualYearText: String = "",
    val manualVin: String = "",
    
    // State
    val isLoading: Boolean = false
) {
    val canSubmit: Boolean = when (inputMode) {
        InputMode.Catalog -> selectedMake != null && selectedModel != null && selectedYear != null
        InputMode.Manual -> manualMake.isNotBlank() && 
                            manualModel.isNotBlank() && 
                            isValidYear(manualYearText)
    }
}

/** Validate year string */
private fun isValidYear(text: String): Boolean {
    return try {
        val year = text.toInt()
        year in 1950..2030
    } catch (e: NumberFormatException) {
        false
    }
}

/**
 * ViewModel for the add/edit car screen.
 * Manages catalog search, manual form, and car submission.
 */
@HiltViewModel
class AddCarViewModel @Inject constructor(
    private val apiClient: ApiClient
) : ViewModel() {
    
    private val _state = MutableStateFlow(AddCarState())
    val state: StateFlow<AddCarState> = _state.asStateFlow()
    
    // Mock catalog data — replace with API call
    private val mockCatalog = listOf(
        CatalogEntry("Toyota", "Camry", 2019),
        CatalogEntry("Toyota", "RAV4", 2021),
        CatalogEntry("Honda", "CR-V", 2020),
        CatalogEntry("Honda", "Civic", 2019),
        CatalogEntry("Hyundai", "Solaris", 2018),
        CatalogEntry("Kia", "Rio", 2021),
    )
    
    /** Set input mode (catalog vs manual) */
    fun setInputMode(mode: InputMode) {
        _state.update { it.copy(inputMode = mode) }
    }
    
    // ── Catalog methods ──
    
    fun onCatalogMakeChanged(text: String) {
        _state.update { 
            it.copy(
                catalogMakeText = text,
                catalogMakes = filterMakes(text)
            )
        }
    }
    
    fun onCatalogModelChanged(text: String) {
        _state.update { 
            it.copy(
                catalogModelText = text,
                catalogModels = filterModels(text)
            )
        }
    }
    
    fun selectMake(make: String) {
        _state.update { it.copy(selectedMake = make, catalogMakes = emptyList()) }
    }
    
    fun selectModel(model: String) {
        _state.update { it.copy(selectedModel = model, catalogModels = emptyList()) }
    }
    
    fun selectYear(year: Int) {
        _state.update { it.copy(selectedYear = year) }
    }
    
    private fun filterMakes(query: String): List<String> {
        if (query.isBlank()) return emptyList()
        return mockCatalog
            .map { it.make }
            .distinct()
            .filter { it.lowercase().contains(query.lowercase()) }
    }
    
    private fun filterModels(query: String): List<String> {
        if (query.isBlank()) return emptyList()
        return mockCatalog
            .filter { state.value.selectedMake?.lowercase() == it.make.lowercase() }
            .map { it.model }
            .distinct()
            .filter { it.lowercase().contains(query.lowercase()) }
    }
    
    // ── Manual form methods ──
    
    fun onManualMakeChanged(text: String) {
        _state.update { it.copy(manualMake = text) }
    }
    
    fun onManualModelChanged(text: String) {
        _state.update { it.copy(manualModel = text) }
    }
    
    fun onManualYearChanged(text: String) {
        _state.update { it.copy(manualYearText = text) }
    }
    
    fun onManualVinChanged(text: String) {
        _state.update { it.copy(manualVin = text) }
    }
    
    // ── Submit ──
    
    /** Save the car via API */
    fun saveCar(onSuccess: () -> Unit) {
        val currentState = _state.value
        if (!currentState.canSubmit) return
        
        viewModelScope.launch {
            _state.update { it.copy(isLoading = true) }
            
            try {
                val request = when (currentState.inputMode) {
                    InputMode.Catalog -> {
                        val make = currentState.selectedMake ?: return@launch
                        val model = currentState.selectedModel ?: return@launch
                        val year = currentState.selectedYear ?: return@launch
                        
                        mapOf(
                            "make" to make,
                            "model" to model,
                            "year" to year,
                            "vin" to if (currentState.manualVin.isNotBlank()) currentState.manualVin.uppercase() else null
                        ).filterValues { it != null } as Map<String, Any>
                    }
                    InputMode.Manual -> {
                        val make = currentState.manualMake
                        val model = currentState.manualModel
                        val yearText = currentState.manualYearText
                        
                        // Validate year
                        if (!isValidYear(yearText)) {
                            _state.update { it.copy(isLoading = false) }
                            return@launch
                        }
                        val year = yearText.toInt()
                        
                        mapOf(
                            "make" to make,
                            "model" to model,
                            "year" to year,
                            "vin" to if (currentState.manualVin.isNotBlank()) currentState.manualVin.uppercase() else null
                        ).filterValues { it != null } as Map<String, Any>
                    }
                }
                
                // POST /api/v1/cars
                apiClient.request<Map<String, Any>>(
                    endpoint = "/api/v1/cars",
                    method = "POST",
                    body = request
                )
                
                _state.update { it.copy(isLoading = false) }
                onSuccess()
            } catch (e: Exception) {
                _state.update { it.copy(isLoading = false) }
                // Handle error
            }
        }
    }
}

/** Catalog entry for search */
data class CatalogEntry(
    val make: String,
    val model: String,
    val year: Int
)
