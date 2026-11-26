/*
 * PartsViewModel.kt
 *
 * ViewModel for the Parts flow screens.
 * Handles API calls for search, catalog, detail, and analogs.
 */
package ru.autokulibin.screens.parts

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import ru.autokulibin.core.models.*
import ru.autokulibin.core.network.ApiClient
import javax.inject.Inject

/** UI states for parts search */
sealed interface PartsSearchState {
    object Idle : PartsSearchState
    object Loading : PartsSearchState
    data class Loaded(val parts: List<PartItem>) : PartsSearchState
    data class Error(val message: String) : PartsSearchState
}

/**
 * ViewModel for the Parts flow.
 */
@HiltViewModel
class PartsViewModel @Inject constructor(
    private val apiClient: ApiClient
) : ViewModel() {

    // ── Search / Catalog (MS-09) ─────────────────────────────────

    private val _searchState = MutableStateFlow<PartsSearchState>(PartsSearchState.Idle)
    val searchState: StateFlow<PartsSearchState> = _searchState.asStateFlow()

    private val _searchError = MutableStateFlow<String?>(null)
    val searchError: StateFlow<String?> = _searchError.asStateFlow()

    private val _selectedCarId = MutableStateFlow<String?>(null)
    val selectedCarId: StateFlow<String?> = _selectedCarId.asStateFlow()

    private val _searchQuery = MutableStateFlow("")
    val searchQuery: StateFlow<String> = _searchQuery.asStateFlow()

    private val _currentPage = MutableStateFlow(1)
    val currentPage: StateFlow<Int> = _currentPage.asStateFlow()

    private var _hasMore = false
    val hasMore: Boolean get() = _hasMore

    private var _totalResults = 0
    val totalResults: Int get() = _totalResults

    // Filters
    private val _selectedBrand = MutableStateFlow<String?>(null)
    val selectedBrand: StateFlow<String?> = _selectedBrand.asStateFlow()

    // ── Detail (MS-10) ───────────────────────────────────────────

    private val _selectedPart = MutableStateFlow<PartDetail?>(null)
    val selectedPart: StateFlow<PartDetail?> = _selectedPart.asStateFlow()

    private val _isLoadingDetail = MutableStateFlow(false)
    val isLoadingDetail: StateFlow<Boolean> = _isLoadingDetail.asStateFlow()

    private val _detailError = MutableStateFlow<String?>(null)
    val detailError: StateFlow<String?> = _detailError.asStateFlow()

    // ── Analogs (MS-10) ─────────────────────────────────────────

    private val _analogs = MutableStateFlow<List<PartItem>>(emptyList())
    val analogs: StateFlow<List<PartItem>> = _analogs.asStateFlow()

    private val _isLoadingAnalogs = MutableStateFlow(false)
    val isLoadingAnalogs: StateFlow<Boolean> = _isLoadingAnalogs.asStateFlow()

    // ── Collections (MS-11) ──────────────────────────────────────

    private val _isCreatingCollection = MutableStateFlow(false)
    val isCreatingCollection: StateFlow<Boolean> = _isCreatingCollection.asStateFlow()

    // ── Catalog ──────────────────────────────────────────────────

    fun loadCatalog(brand: String? = null) {
        viewModelScope.launch {
            _searchState.value = PartsSearchState.Loading
            _searchError.value = null

            try {
                val endpoint = buildString {
                    append("/api/v1/parts/catalog?limit=20")
                    brand?.let { append("&brand=$it") }
                }

                // Parse raw response
                val raw = apiClient.request<Map<String, Any>>(
                    endpoint = endpoint,
                    method = "GET"
                )

                val items = parsePartsFromResponse(raw)
                _searchState.value = PartsSearchState.Loaded(items)
                _hasMore = items.size >= 20
            } catch (e: Exception) {
                _searchError.value = "Не удалось загрузить каталог"
                _searchState.value = PartsSearchState.Error(_searchError.value ?: "Ошибка")
            }
        }
    }

    // ── Search ───────────────────────────────────────────────────

    fun searchParts(carId: String, query: String) {
        _selectedCarId.value = carId
        _searchQuery.value = query

        if (query.trim().length < 2) {
            _searchError.value = "Поисковый запрос слишком короткий"
            _searchState.value = PartsSearchState.Error(_searchError.value ?: "Ошибка")
            return
        }

        viewModelScope.launch {
            _searchState.value = PartsSearchState.Loading
            _searchError.value = null

            try {
                val trimmedQuery = query.trim()
                val endpoint = buildString {
                    append("/api/v1/parts/search?car_id=$carId&query=$trimmedQuery&page=1&page_size=20")
                    _selectedBrand.value?.let { append("&brand=$it") }
                }

                val raw = apiClient.request<Map<String, Any>>(
                    endpoint = endpoint,
                    method = "GET"
                )

                val items = parsePartsFromResponse(raw)
                _totalResults = raw["total"]?.toString()?.toIntOrNull() ?: items.size
                _searchState.value = PartsSearchState.Loaded(items)
                _hasMore = items.size >= 20
            } catch (e: Exception) {
                _searchError.value = "Не удалось найти запчасти"
                _searchState.value = PartsSearchState.Error(_searchError.value ?: "Ошибка")
            }
        }
    }

    // ── Part Detail ──────────────────────────────────────────────

    fun loadPartDetail(partId: String) {
        viewModelScope.launch {
            _isLoadingDetail.value = true
            _detailError.value = null

            try {
                val raw = apiClient.request<Map<String, Any>>(
                    endpoint = "/api/v1/parts/$partId",
                    method = "GET"
                )

                val detail = parsePartDetailFromResponse(raw)
                _selectedPart.value = detail
                loadAnalogs(partId)
            } catch (e: Exception) {
                _detailError.value = "Не удалось загрузить деталь"
            }

            _isLoadingDetail.value = false
        }
    }

    // ── Analogs ──────────────────────────────────────────────────

    private fun loadAnalogs(partId: String) {
        viewModelScope.launch {
            _isLoadingAnalogs.value = true

            try {
                val raw = apiClient.request<Map<String, Any>>(
                    endpoint = "/api/v1/parts/$partId/analogs?limit=10",
                    method = "GET"
                )

                val analogsRaw = raw["analogs"] as? List<Map<String, Any>> ?: emptyList()
                val analogs = analogsRaw.map { map ->
                    PartItem(
                        id = map["id"]?.toString() ?: "",
                        name = map["name"]?.toString() ?: "",
                        article = map["article"]?.toString() ?: "",
                        isOriginal = map["is_original"] as? Boolean ?: true,
                        manufacturer = map["manufacturer"]?.toString(),
                        priceMin = (map["price_min"] as? Number)?.toDouble() ?: 0.0,
                        priceMax = (map["price_max"] as? Number)?.toDouble() ?: 0.0,
                        priceRange = map["price_range"]?.toString(),
                        compatibility = (map["compatibility"] as? Number)?.toDouble() ?: 0.0,
                        onlineStores = (map["online_stores"] as? List<*>)?.filterIsInstance<String>() ?: emptyList(),
                    )
                }
                _analogs.value = analogs
            } catch (e: Exception) {
                // Silently fail — analogs section just stays empty
            }

            _isLoadingAnalogs.value = false
        }
    }

    // ── Collections (Stub) ───────────────────────────────────────

    fun createCollection(name: String) {
        viewModelScope.launch {
            _isCreatingCollection.value = true
            // Stub — not implemented on backend yet
            _isCreatingCollection.value = false
        }
    }

    fun setSelectedBrand(brand: String?) {
        _selectedBrand.value = brand
    }

    // ── Helper: Parse PartItem from raw Map ──────────────────────

    private fun parsePartsFromResponse(raw: Map<String, Any>): List<PartItem> {
        val items = raw["items"] as? List<Map<String, Any>>
            ?: raw["parts"] as? List<Map<String, Any>>
            ?: emptyList()

        return items.map { map ->
            PartItem(
                id = map["id"]?.toString() ?: "",
                name = map["name"]?.toString() ?: "",
                article = map["article"]?.toString() ?: "",
                isOriginal = map["is_original"] as? Boolean ?: true,
                manufacturer = map["manufacturer"]?.toString(),
                priceMin = (map["price_min"] as? Number)?.toDouble() ?: 0.0,
                priceMax = (map["price_max"] as? Number)?.toDouble() ?: 0.0,
                priceRange = map["price_range"]?.toString(),
                compatibility = (map["compatibility"] as? Number)?.toDouble() ?: 0.0,
                onlineStores = (map["online_stores"] as? List<*>)?.filterIsInstance<String>() ?: emptyList(),
            )
        }
    }

    private fun parsePartDetailFromResponse(raw: Map<String, Any>): PartDetail {
        return PartDetail(
            partId = raw["part_id"]?.toString() ?: raw["id"]?.toString() ?: "",
            brand = raw["brand"]?.toString() ?: "",
            article = raw["article"]?.toString() ?: "",
            name = raw["name"]?.toString() ?: "",
            description = raw["description"]?.toString(),
            price = (raw["price"] as? Number)?.toDouble() ?: 0.0,
            originalPrice = (raw["original_price"] as? Number)?.toDouble(),
            availability = try {
                Availability.valueOf(raw["availability"]?.toString() ?: "IN_STOCK")
            } catch (e: Exception) {
                Availability.IN_STOCK
            },
            compatibilityScore = (raw["compatibility_score"] as? Number)?.toDouble() ?: 0.5,
            createdAt = raw["created_at"]?.toString() ?: "",
            updatedAt = raw["updated_at"]?.toString() ?: "",
        )
    }
}
