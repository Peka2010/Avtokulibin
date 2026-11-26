/*
 * DiagnosisViewModel.kt
 *
 * Hilt ViewModel for the diagnosis flow screens (MS-05 through MS-08, MS-17).
 * Handles car selection, symptom input, streaming, results, and history.
 */
package ru.autokulibin.screens.diagnosis

import android.util.Log
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.*
import kotlinx.coroutines.launch
import ru.autokulibin.core.models.*
import java.util.UUID
import javax.inject.Inject

private const val TAG = "DiagnosisViewModel"

@HiltViewModel
class DiagnosisViewModel @Inject constructor(
    private val apiClient: ru.autokulibin.core.network.ApiClient,
) : ViewModel() {

    // ─── Car Selection (MS-05) ───────────────────────────────────

    private val _cars = MutableStateFlow<List<CarItem>>(emptyList())
    val cars: StateFlow<List<CarItem>> = _cars.asStateFlow()

    private val _selectedCar = MutableStateFlow<CarItem?>(null)
    val selectedCar: StateFlow<CarItem?> = _selectedCar.asStateFlow()

    private val _isLoadingCars = MutableStateFlow(false)
    val isLoadingCars: StateFlow<Boolean> = _isLoadingCars.asStateFlow()

    private val _carError = MutableStateFlow<String?>(null)
    val carError: StateFlow<String?> = _carError.asStateFlow()

    // ─── Symptom Input (MS-06) ──────────────────────────────────

    private val _symptomQuery = MutableStateFlow("")
    val symptomQuery: StateFlow<String> = _symptomQuery.asStateFlow()

    val commonSymptoms = listOf(
        "Стук", "Свист", "Вибрация", "Перегрев",
        "Течь", "Троит двигатель", "Проблемы с тормозами",
        "Руль бьёт", "Проблемы с АКБ"
    )

    val hasValidQuery: Boolean
        get() = _symptomQuery.value.trim().length >= 10

    // ─── Streaming (MS-07) ──────────────────────────────────────

    private val _streamChunks = MutableStateFlow<List<SSEChunk>>(emptyList())
    val streamChunks: StateFlow<List<SSEChunk>> = _streamChunks.asStateFlow()

    private val _streamProgress = MutableStateFlow(0.0)
    val streamProgress: StateFlow<Double> = _streamProgress.asStateFlow()

    private val _streamStage = MutableStateFlow<String?>(null)
    val streamStage: StateFlow<String?> = _streamStage.asStateFlow()

    private val _isStreaming = MutableStateFlow(false)
    val isStreaming: StateFlow<Boolean> = _isStreaming.asStateFlow()

    private val _streamError = MutableStateFlow<String?>(null)
    val streamError: StateFlow<String?> = _streamError.asStateFlow()

    // ─── Result (MS-08) ─────────────────────────────────────────

    private val _result = MutableStateFlow<DiagnosisResult?>(null)
    val result: StateFlow<DiagnosisResult?> = _result.asStateFlow()

    private val _isConfirming = MutableStateFlow(false)
    val isConfirming: StateFlow<Boolean> = _isConfirming.asStateFlow()

    private val _confirmError = MutableStateFlow<String?>(null)
    val confirmError: StateFlow<String?> = _confirmError.asStateFlow()

    // ─── History (MS-17) ────────────────────────────────────────

    private val _historyItems = MutableStateFlow<List<DiagnosisHistoryItem>>(emptyList())
    val historyItems: StateFlow<List<DiagnosisHistoryItem>> = _historyItems.asStateFlow()

    private val _historyPage = MutableStateFlow(1)
    val historyPage: StateFlow<Int> = _historyPage.asStateFlow()

    private val _totalHistory = MutableStateFlow(0)
    val totalHistory: StateFlow<Int> = _totalHistory.asStateFlow()

    private val _isLoadingHistory = MutableStateFlow(false)
    val isLoadingHistory: StateFlow<Boolean> = _isLoadingHistory.asStateFlow()

    private val _hasMoreHistory = MutableStateFlow(false)
    val hasMoreHistory: StateFlow<Boolean> = _hasMoreHistory.asStateFlow()

    // ─── Actions ────────────────────────────────────────────────

    fun loadCars() {
        viewModelScope.launch {
            _isLoadingCars.value = true
            _carError.value = null
            try {
                val response = apiClient.request(
                    endpoint = "/api/v1/cars",
                    method = "GET",
                )
                _cars.value = response
            } catch (e: Exception) {
                Log.e(TAG, "loadCars failed", e)
                _carError.value = e.message ?: "Ошибка загрузки"
            }
            _isLoadingCars.value = false
        }
    }

    fun selectCar(car: CarItem) {
        _selectedCar.value = car
    }

    fun onSymptomQueryChanged(query: String) {
        _symptomQuery.value = query
    }

    fun appendSymptom(symptom: String) {
        val current = _symptomQuery.value
        val separator = if (current.isBlank()) "" else ", "
        _symptomQuery.value = current + separator + symptom
    }

    suspend fun createDiagnosis(carId: String, query: String): DiagnosisResult? {
        if (carId.isEmpty()) {
            _carError.value = "Выберите автомобиль"
            return null
        }
        val trimmed = query.trim()
        if (trimmed.length < 10) {
            _carError.value = "Описание должно быть не менее 10 символов"
            return null
        }
        try {
            val request = DiagnoseRequest(carId = carId, query = trimmed)
            val result = apiClient.request(
                endpoint = "/api/v1/diagnose",
                method = "POST",
                body = request,
            )
            _result.value = result
            return result
        } catch (e: Exception) {
            Log.e(TAG, "createDiagnosis failed", e)
            _carError.value = e.message ?: "Ошибка диагностики"
            return null
        }
    }

    suspend fun startStreamingDiagnosis(carId: String, query: String): List<SSEChunk> {
        _isStreaming.value = true
        _streamChunks.value = emptyList()
        _streamProgress.value = 0.0
        _streamError.value = null
        _result.value = null

        val trimmed = query.trim()
        if (carId.isEmpty()) {
            _streamError.value = "Выберите автомобиль"
            _isStreaming.value = false
            return emptyList()
        }
        if (trimmed.length < 10) {
            _streamError.value = "Описание должно быть не менее 10 символов"
            _isStreaming.value = false
            return emptyList()
        }

        try {
            // Simulate streaming for MVP (real SSE requires OkHttp SSE client)
            val chunks = simulateStreaming(carId, trimmed)
            _streamChunks.value = chunks

            if (chunks.isNotEmpty()) {
                val last = chunks.last()
                _streamProgress.value = last.progress ?: 1.0
                _streamStage.value = last.stage
                _result.value = last.diagnosis
            }
            return chunks
        } catch (e: Exception) {
            Log.e(TAG, "streaming failed", e)
            _streamError.value = e.message ?: "Ошибка потока"
            return emptyList()
        } finally {
            _isStreaming.value = false
        }
    }

    suspend fun confirmDiagnosis(diagnosisId: String) {
        _isConfirming.value = true
        _confirmError.value = null
        try {
            apiClient.request(
                endpoint = "/api/v1/diagnose/$diagnosisId/confirm",
                method = "POST",
            )
            _result.value?.let {
                _result.value = it.copy(isConfirmed = true, status = DiagnosisStatus.CONFIRMED)
            }
        } catch (e: Exception) {
            Log.e(TAG, "confirm failed", e)
            _confirmError.value = e.message ?: "Ошибка подтверждения"
        }
        _isConfirming.value = false
    }

    fun loadHistory(carId: String? = null, page: Int = 1) {
        viewModelScope.launch {
            _isLoadingHistory.value = true
            _historyPage.value = page
            try {
                val endpoint = buildQueryString("/api/v1/diagnose/history", page, carId)
                val response = apiClient.request(
                    endpoint = endpoint,
                    method = "GET",
                )
                if (page == 1) {
                    _historyItems.value = response.items
                } else {
                    _historyItems.value = _historyItems.value + response.items
                }
                _totalHistory.value = response.total
                _hasMoreHistory.value = _historyItems.value.size < response.total
            } catch (e: Exception) {
                Log.e(TAG, "loadHistory failed", e)
            }
            _isLoadingHistory.value = false
        }
    }

    // ─── Helpers ────────────────────────────────────────────────

    private suspend fun simulateStreaming(
        carId: String,
        query: String,
    ): List<SSEChunk> {
        // Mock streaming simulation (replaces real SSE during MVP)
        val stages = listOf(
            "Расшифровка симптомов" to 0.1,
            "Поиск по базе знаний и аналогам" to 0.3,
            "Анализ совместимости с вашим авто" to 0.5,
        )
        val chunks = stages.mapIndexed { index, (stage, progress) ->
            SSEChunk(
                type = SSEChunkType.ANALYZING,
                status = "analyzing",
                progress = progress,
                stage = stage,
            )
        }

        // Clarifying question
        chunks.add(
            SSEChunk(
                type = SSEChunkType.CLARIFYING,
                status = "clarifying",
                progress = 0.6,
                stage = "Уточняющий вопрос",
                question = "Заметили ли стук при торможении?",
                options = listOf("Да", "Нет", "Не уверен"),
            )
        )

        // Process answer
        chunks.add(
            SSEChunk(
                type = SSEChunkType.ANSWER,
                status = "analyzing",
                progress = 0.7,
                stage = "Обработка ответа",
            )
        )

        // Final
        chunks.add(
            SSEChunk(
                type = SSEChunkType.ANALYZING,
                status = "analyzing",
                progress = 0.9,
                stage = "Формирование рекомендаций",
            )
        )

        // Complete
        val mockResult = mockDiagnosisResult(carId, query)
        chunks.add(
            SSEChunk(
                type = SSEChunkType.COMPLETE,
                status = "complete",
                progress = 1.0,
                stage = "Диагностика завершена",
                diagnosis = mockResult,
            )
        )

        return chunks
    }

    private fun mockDiagnosisResult(carId: String, query: String): DiagnosisResult {
        val causes = listOf(
            DiagnosisCause(
                description = "Вероятная причина: Проверить амортизаторы и опорные подшипники",
                probability = 0.72,
                recommendedAction = "Проверить состояние и при необходимости заменить",
                partsCount = 2,
            ),
            DiagnosisCause(
                description = "Проверить ремень генератора и натяжитель",
                probability = 0.59,
                recommendedAction = "Заменить при износе",
                partsCount = 1,
            ),
        )

        val confidence = 0.72
        return DiagnosisResult(
            id = UUID.randomUUID().toString(),
            carId = carId,
            userId = "current-user",
            query = query,
            causes = causes,
            confidence = confidence,
            confidenceLevel = if (confidence >= 0.8) ConfidenceLevel.HIGH
            else if (confidence >= 0.6) ConfidenceLevel.MEDIUM
            else ConfidenceLevel.LOW,
            stcWarningMessage = if (confidence < 0.7) "Низкая уверенность. Рекомендуем обратиться к специалисту." else null,
            isConfirmed = false,
            status = DiagnosisStatus.COMPLETE,
            needsStc = confidence < 0.7,
            partsNeeded = true,
            createdAt = kotlin.math.round((System.currentTimeMillis() / 1000.0)).toLong().toString(),
        )
    }

    private fun buildQueryString(
        base: String,
        page: Int,
        carId: String? = null,
    ): String {
        val sb = StringBuilder()
        sb.append(base).append("?page=").append(page).append("&page_size=20")
        carId?.let { sb.append("&car_id=").append(it) }
        return sb.toString()
    }
}
