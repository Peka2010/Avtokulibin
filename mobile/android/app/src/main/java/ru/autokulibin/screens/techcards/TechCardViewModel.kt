/*
 * TechCardViewModel.kt
 *
 * ViewModel for the TechCards flow screens.
 * Handles API calls for history, detail, download, regenerate.
 */
package ru.autokulibin.screens.techcards

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import ru.autokulibin.core.models.TechCardHistoryResponse
import ru.autokulibin.core.models.TechCardResponse
import ru.autokulibin.core.network.ApiClient
import javax.inject.Inject

/** UI state for tech card list */
data class TechCardListState(
    val techcards: List<TechCardResponse> = emptyList(),
    val isLoading: Boolean = false,
    val errorMessage: String? = null,
)

/**
 * ViewModel for the TechCards flow.
 */
@HiltViewModel
class TechCardViewModel @Inject constructor(
    private val apiClient: ApiClient
) : ViewModel() {

    // ── List (MS-12) ────────────────────────────────────────────

    private val _listState = MutableStateFlow(TechCardListState())
    val listState: StateFlow<TechCardListState> = _listState.asStateFlow()

    fun loadHistory(carId: String? = null) {
        viewModelScope.launch {
            _listState.value = _listState.value.copy(isLoading = true)

            try {
                val endpoint = buildString {
                    append("/api/v1/techcards/history?limit=20")
                    carId?.let { append("&car_id=$it") }
                }

                val response = apiClient.request<Map<String, Any>>(
                    endpoint = endpoint,
                    method = "GET"
                )

                val techcards = parseTechCards(response)
                _listState.value = _listState.value.copy(
                    techcards = techcards,
                    isLoading = false
                )
            } catch (e: Exception) {
                _listState.value = _listState.value.copy(
                    isLoading = false,
                    errorMessage = "Не удалось загрузить список техкарт"
                )
            }
        }
    }

    // ── Detail (MS-13) ──────────────────────────────────────────

    private val _detailState = MutableStateFlow<TechCardResponse?>(null)
    val detailState: StateFlow<TechCardResponse?> = _detailState.asStateFlow()

    private val _isDetailLoading = MutableStateFlow(false)
    val isDetailLoading: StateFlow<Boolean> = _isDetailLoading.asStateFlow()

    private val _detailError = MutableStateFlow<String?>(null)
    val detailError: StateFlow<String?> = _detailError.asStateFlow()

    private val _isRegenerating = MutableStateFlow(false)
    val isRegenerating: StateFlow<Boolean> = _isRegenerating.asStateFlow()

    fun loadDetail(techcardId: String) {
        viewModelScope.launch {
            _isDetailLoading.value = true
            _detailError.value = null

            try {
                val raw = apiClient.request<Map<String, Any>>(
                    endpoint = "/api/v1/techcards/$techcardId",
                    method = "GET"
                )
                _detailState.value = parseTechCardFromMap(raw)
            } catch (e: Exception) {
                _detailError.value = "Не удалось загрузить техкарту"
            }

            _isDetailLoading.value = false
        }
    }

    fun regenerate(techcardId: String, diagnosisId: String) {
        viewModelScope.launch {
            _isRegenerating.value = true
            _detailError.value = null

            try {
                apiClient.request<Map<String, Any>>(
                    endpoint = "/api/v1/techcards/$techcardId/regenerate",
                    method = "POST",
                    body = mapOf("diagnosis_id" to diagnosisId)
                )
                loadDetail(techcardId)
            } catch (e: Exception) {
                _detailError.value = "Не удалось перевыпустить техкарту"
            }

            _isRegenerating.value = false
        }
    }

    // ── Helpers ─────────────────────────────────────────────────

    private fun parseTechCards(response: Map<String, Any>): List<TechCardResponse> {
        val techcardsRaw = response["techcards"] as? List<Map<String, Any>> ?: emptyList()
        return techcardsRaw.map { parseTechCardFromMap(it) }
    }

    private fun parseTechCardFromMap(map: Map<String, Any>): TechCardResponse {
        val partsRaw = map["parts_list"] as? List<Map<String, Any>> ?: emptyList()
        val parts = partsRaw.map { partMap ->
            TechCardPart(
                partName = partMap["part_name"]?.toString() ?: "",
                article = partMap["article"]?.toString() ?: "",
                price = (partMap["price"] as? Number)?.toDouble() ?: 0.0,
            )
        }

        return TechCardResponse(
            techcardId = map["techcard_id"]?.toString() ?: map["id"]?.toString() ?: "",
            carMake = map["car_make"]?.toString() ?: "",
            carModel = map["car_model"]?.toString() ?: "",
            carYear = map["car_year"]?.toString() ?: "",
            diagnosisId = map["diagnosis_id"]?.toString() ?: "",
            diagnosisSummary = map["diagnosis_summary"]?.toString(),
            status = try {
                TechCardStatus.valueOf(map["status"]?.toString() ?: "PENDING")
            } catch (e: Exception) {
                TechCardStatus.PENDING
            },
            isConfirmed = map["is_confirmed"] as? Boolean ?: false,
            docxUrl = map["docx_url"]?.toString(),
            docxUrlExpiresAt = map["docx_url_expires_at"]?.toString(),
            partsList = parts,
            generatedAt = map["generated_at"]?.toString(),
            downloadedAt = map["downloaded_at"]?.toString(),
            createdAt = map["created_at"]?.toString() ?: "",
            updatedAt = map["updated_at"]?.toString() ?: "",
        )
    }
}
