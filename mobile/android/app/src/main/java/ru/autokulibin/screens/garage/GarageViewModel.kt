//
//  GarageViewModel.kt
//  AutoKulibin
//
//  MS-03: ViewModel for My Cars List screen.
//  Handles car list loading, deletion, pull-to-refresh.
//

package ru.autokulibin.screens.garage

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.*
import kotlinx.coroutines.launch
import ru.autokulibin.core.network.ApiClient
import javax.inject.Inject

/** UI state for the garage list screen. */
data class GarageState(
    val cars: List<CarItem> = emptyList(),
    val isLoading: Boolean = false,
    val errorMessage: String? = null,
    val isRefreshing: Boolean = false
)

/**
 * ViewModel for the garage list screen.
 * Manages car list CRUD operations.
 */
@HiltViewModel
class GarageViewModel @Inject constructor(
    private val apiClient: ApiClient
) : ViewModel() {
    
    private val _state = MutableStateFlow(GarageState())
    val state: StateFlow<GarageState> = _state.asStateFlow()
    
    init {
        loadCars()
    }
    
    /** Load cars from API */
    fun loadCars() {
        viewModelScope.launch {
            _state.update { it.copy(isLoading = true) }
            
            try {
                // GET /api/v1/cars
                val response = apiClient.request<Map<String, Any>>(
                    endpoint = "/api/v1/cars",
                    method = "GET"
                )
                
                // Parse cars from response (mock parsing for now)
                val cars = parseCarsFromResponse(response)
                
                _state.update { 
                    it.copy(
                        cars = cars,
                        isLoading = false,
                        isRefreshing = false
                    )
                }
            } catch (e: Exception) {
                _state.update { 
                    it.copy(
                        isLoading = false,
                        isRefreshing = false,
                        errorMessage = "Не удалось загрузить список авто"
                    )
                }
            }
        }
    }
    
    /** Delete a car via API */
    fun deleteCar(car: CarItem) {
        viewModelScope.launch {
            try {
                // DELETE /api/v1/cars/{id}
                apiClient.request<Map<String, Any>>(
                    endpoint = "/api/v1/cars/${car.id}",
                    method = "DELETE"
                )
                
                // Remove from list
                _state.update { 
                    it.copy(
                        cars = it.cars.filter { c -> c.id != car.id }
                    )
                }
            } catch (e: Exception) {
                _state.update { 
                    it.copy(
                        errorMessage = "Не удалось удалить автомобиль"
                    )
                }
            }
        }
    }
    
    /** Parse car list from API response (mock implementation) */
    private fun parseCarsFromResponse(response: Map<String, Any>): List<CarItem> {
        // In production, parse from actual API response
        // For now, return empty list
        return emptyList()
    }
}

/** Car data model */
data class CarItem(
    val id: String,
    val make: String,
    val model: String,
    val year: Int,
    val vin: String? = null,
    val bodyType: String? = null,
    val engine: String? = null,
    val createdAt: String? = null
)
