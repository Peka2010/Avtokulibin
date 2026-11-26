/*
 * TechCardModels.kt
 *
 * Typed models matching the backend techcards API contract.
 * Covers TechCard List (MS-12) + Detail/Download (MS-13).
 */
package ru.autokulibin.core.models

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

// ─── TechCardStatus ──────────────────────────────────────────────

@Serializable
enum class TechCardStatus(val value: String) {
    @SerialName("pending") PENDING("pending"),
    @SerialName("generating") GENERATING("generating"),
    @SerialName("ready") READY("ready"),
    @SerialName("downloaded") DOWNLOADED("downloaded"),
    @SerialName("expired") EXPIRED("expired"),
    @SerialName("failed") FAILED("failed"),
    @SerialName("archived") ARCHIVED("archived");

    val displayName: String
        get() = when (this) {
            PENDING -> "Ожидание"
            GENERATING -> "Генерация…"
            READY -> "Готова"
            DOWNLOADED -> "Скачана"
            EXPIRED -> "Истёк срок"
            FAILED -> "Ошибка"
            ARCHIVED -> "Архив"
        }

    val icon: String
        get() = when (this) {
            READY -> "description"
            DOWNLOADED -> "file_download"
            EXPIRED -> "schedule"
            FAILED -> "error"
            GENERATING -> "sync"
            PENDING -> "hourglass_empty"
            ARCHIVED -> "archive"
        }
}

// ─── TechCardPart ────────────────────────────────────────────────

@Serializable
data class TechCardPart(
    @SerialName("part_name") val partName: String,
    val article: String,
    val price: Double = 0.0,
)

// ─── TechCardResponse ────────────────────────────────────────────

@Serializable
data class TechCardResponse(
    @SerialName("techcard_id") val techcardId: String,
    @SerialName("car_make") val carMake: String,
    @SerialName("car_model") val carModel: String,
    @SerialName("car_year") val carYear: String,
    @SerialName("diagnosis_id") val diagnosisId: String,
    @SerialName("diagnosis_summary") val diagnosisSummary: String? = null,
    val status: TechCardStatus = TechCardStatus.PENDING,
    @SerialName("is_confirmed") val isConfirmed: Boolean = false,
    @SerialName("docx_url") val docxUrl: String? = null,
    @SerialName("docx_url_expires_at") val docxUrlExpiresAt: String? = null,
    @SerialName("parts_list") val partsList: List<TechCardPart> = emptyList(),
    @SerialName("generated_at") val generatedAt: String? = null,
    @SerialName("downloaded_at") val downloadedAt: String? = null,
    @SerialName("created_at") val createdAt: String = "",
    @SerialName("updated_at") val updatedAt: String = "",
)

// ─── TechCardHistoryResponse ─────────────────────────────────────

@Serializable
data class TechCardHistoryResponse(
    val techcards: List<TechCardResponse> = emptyList(),
    val total: Int = 0,
    val cursor: String? = null,
    val hasMore: Boolean = false,
)

// ─── TechCardRegenerateRequest ───────────────────────────────────

@Serializable
data class TechCardRegenerateRequest(
    @SerialName("diagnosis_id") val diagnosisId: String,
)
