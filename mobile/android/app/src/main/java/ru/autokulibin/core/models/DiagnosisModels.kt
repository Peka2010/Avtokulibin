/*
 * DiagnosisModels.kt
 *
 * Typed models matching the backend diagnosis API contract.
 */
package ru.autokulibin.core.models

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

// ─── Status & Level Enums ───────────────────────────────────────

@Serializable
enum class DiagnosisStatus(val value: String) {
    @SerialName("pending") PENDING("pending"),
    @SerialName("analyzing") ANALYZING("analyzing"),
    @SerialName("complete") COMPLETE("complete"),
    @SerialName("confirmed") CONFIRMED("confirmed"),
    @SerialName("clarified") CLARIFIED("clarified"),
    @SerialName("failed") FAILED("failed"),
    @SerialName("archived") ARCHIVED("archived"),
}

@Serializable
enum class ConfidenceLevel(val value: String) {
    @SerialName("high") HIGH("high"),
    @SerialName("medium") MEDIUM("medium"),
    @SerialName("low") LOW("low"),
}

// ─── Diagnosis Cause ────────────────────────────────────────────

@Serializable
data class DiagnosisCause(
    val description: String,
    val probability: Double,
    @SerialName("recommended_action") val recommendedAction: String? = null,
    @SerialName("parts_count") val partsCount: Int? = null,
)

// ─── Request / Response ─────────────────────────────────────────

@Serializable
data class DiagnoseRequest(
    @SerialName("car_id") val carId: String,
    val query: String,
)

@Serializable
data class DiagnosisResult(
    val id: String,
    @SerialName("car_id") val carId: String,
    @SerialName("user_id") val userId: String,
    val query: String,
    val causes: List<DiagnosisCause> = emptyList(),
    val confidence: Double = 0.0,
    @SerialName("confidence_level") val confidenceLevel: ConfidenceLevel = ConfidenceLevel.LOW,
    @SerialName("stc_warning_message") val stcWarningMessage: String? = null,
    @SerialName("is_confirmed") val isConfirmed: Boolean = false,
    val status: DiagnosisStatus = DiagnosisStatus.PENDING,
    @SerialName("needs_stc") val needsStc: Boolean = false,
    @SerialName("parts_needed") val partsNeeded: Boolean = false,
    @SerialName("follow_up_questions") val followUpQuestions: List<String> = emptyList(),
    @SerialName("suggested_parts_query") val suggestedPartsQuery: String? = null,
    @SerialName("created_at") val createdAt: String,
)

@Serializable
data class DiagnosisHistoryItem(
    val id: String,
    @SerialName("car_id") val carId: String,
    val query: String,
    val causes: List<DiagnosisCause> = emptyList(),
    val confidence: Double = 0.0,
    val status: DiagnosisStatus = DiagnosisStatus.PENDING,
    @SerialName("is_confirmed") val isConfirmed: Boolean = false,
    @SerialName("created_at") val createdAt: String,
)

@Serializable
data class DiagnosisHistoryResponse(
    val items: List<DiagnosisHistoryItem> = emptyList(),
    val total: Int = 0,
    val page: Int = 1,
    @SerialName("page_size") val pageSize: Int = 20,
)

// ─── Car Item ───────────────────────────────────────────────────

@Serializable
data class CarItem(
    val id: String,
    val make: String,
    val model: String,
    val year: String,
    val vin: String? = null,
)

@Serializable
data class CarListResponse(
    val items: List<CarItem> = emptyList(),
    val total: Int = 0,
    val page: Int = 1,
    @SerialName("page_size") val pageSize: Int = 20,
)

// ─── SSE Event Models ───────────────────────────────────────────

@Serializable
enum class SSEChunkType(val value: String) {
    @SerialName("analyzing") ANALYZING("analyzing"),
    @SerialName("clarifying") CLARIFYING("clarifying"),
    @SerialName("answer") ANSWER("answer"),
    @SerialName("complete") COMPLETE("complete"),
}

@Serializable
data class SSEChunk(
    val type: SSEChunkType,
    val status: String,
    val progress: Double? = null,
    val stage: String? = null,
    val question: String? = null,
    val options: List<String>? = null,
    val diagnosis: DiagnosisResult? = null,
)
