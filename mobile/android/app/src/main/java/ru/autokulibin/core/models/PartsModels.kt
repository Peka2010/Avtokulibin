/*
 * PartsModels.kt
 *
 * Typed models matching the backend parts API contract.
 * Covers Parts Search (MS-09), Part Detail + Analogs (MS-10).
 */
package ru.autokulibin.core.models

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

// ─── Availability ────────────────────────────────────────────────

@Serializable
enum class Availability(val value: String) {
    @SerialName("IN_STOCK") IN_STOCK("IN_STOCK"),
    @SerialName("LOW") LOW("LOW"),
    @SerialName("OUT_OF_STOCK") OUT_OF_STOCK("OUT_OF_STOCK");

    val displayName: String
        get() = when (this) {
            IN_STOCK -> "В наличии"
            LOW -> "Мало"
            OUT_OF_STOCK -> "Нет в наличии"
        }

    val icon: String
        get() = when (this) {
            IN_STOCK -> "check_circle"
            LOW -> "warning"
            OUT_OF_STOCK -> "cancel"
        }
}

// ─── PartItem (API Contract v1.2.1) ──────────────────────────────

@Serializable
data class PartItem(
    val id: String,
    val name: String,
    val article: String,
    @SerialName("is_original") val isOriginal: Boolean = true,
    val manufacturer: String? = null,
    @SerialName("price_min") val priceMin: Double = 0.0,
    @SerialName("price_max") val priceMax: Double = 0.0,
    @SerialName("price_range") val priceRange: String? = null,
    val compatibility: Double = 0.0,
    @SerialName("online_stores") val onlineStores: List<String> = emptyList(),
) {
    val compatibilityLabel: String
        get() = "${(compatibility * 100).toInt()}% совпадение"

    val displayPrice: String
        get() = priceRange ?: String.format("%.0f ₽", priceMin)

    val hasDiscount: Boolean
        get() = priceMax > priceMin
}

// ─── PartDetail ──────────────────────────────────────────────────

@Serializable
data class PartDetail(
    @SerialName("part_id") val partId: String,
    val brand: String,
    val article: String,
    val name: String,
    val description: String? = null,
    val price: Double = 0.0,
    @SerialName("original_price") val originalPrice: Double? = null,
    val availability: Availability = Availability.IN_STOCK,
    @SerialName("compatibility_score") val compatibilityScore: Double = 0.5,
    @SerialName("created_at") val createdAt: String = "",
    @SerialName("updated_at") val updatedAt: String = "",
)

// ─── Search Request / Response ───────────────────────────────────

@Serializable
data class PartSearchRequest(
    val keyword: String? = null,
    val brand: String? = null,
    @SerialName("car_ids") val carIds: List<String> = emptyList(),
)

@Serializable
data class PartSearchResponse(
    val parts: List<PartItem> = emptyList(),
    val total: Int = 0,
    val page: Int = 1,
    @SerialName("page_size") val pageSize: Int = 20,
)

@Serializable
data class PartCatalogResponse(
    val items: List<PartItem> = emptyList(),
    val total: Int = 0,
    val page: Int = 1,
    @SerialName("page_size") val pageSize: Int = 20,
)

// ─── Analogs ─────────────────────────────────────────────────────

@Serializable
data class PartAnalogResponse(
    @SerialName("part_id") val partId: String,
    val analogs: List<PartItem> = emptyList(),
)
