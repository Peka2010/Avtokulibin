/*
 * BillingModels.kt
 *
 * Typed models matching the backend billing/payment API contract.
 * Covers Payment Flow (MS-14) + Payment Result (MS-15).
 */
package ru.autokulibin.core.models

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

// ─── PaymentMethod ───────────────────────────────────────────────

@Serializable
enum class PaymentMethod(val value: String) {
    @SerialName("SBP") SBP("SBP"),
    @SerialName("CARD") CARD("CARD"),
    @SerialName("WALLET") WALLET("WALLET");

    val displayName: String
        get() = when (this) {
            SBP -> "СБП"
            CARD -> "Банковская карта"
            WALLET -> "Электронный кошелёк"
        }

    val icon: String
        get() = when (this) {
            SBP -> "spark"
            CARD -> "credit_card"
            WALLET -> "account_balance_wallet"
        }
}

// ─── PaymentStatus ───────────────────────────────────────────────

@Serializable
enum class PaymentStatus(val value: String) {
    @SerialName("pending") PENDING("pending"),
    @SerialName("processing") PROCESSING("processing"),
    @SerialName("completed") COMPLETED("completed"),
    @SerialName("failed") FAILED("failed"),
    @SerialName("refunded") REFUNDED("refunded");

    val displayName: String
        get() = when (this) {
            PENDING -> "Ожидание"
            PROCESSING -> "Обработка"
            COMPLETED -> "Оплачено"
            FAILED -> "Ошибка"
            REFUNDED -> "Возврат"
        }

    val color: Int
        get() = when (this) {
            COMPLETED -> 0xFF22C55E.toInt()
            FAILED -> 0xFFEF4444.toInt()
            PENDING, PROCESSING -> 0xFFF59E0B.toInt()
            REFUNDED -> 0xFF5F6368.toInt()
        }
}

// ─── PaymentRequest ──────────────────────────────────────────────

@Serializable
data class PaymentRequest(
    @SerialName("amount_snapshot") val amountSnapshot: Double,
    @SerialName("payment_method") val paymentMethod: String,
    @SerialName("diagnosis_id") val diagnosisId: String? = null,
    @SerialName("techcard_id") val techcardId: String? = null,
)

// ─── PaymentResponse ─────────────────────────────────────────────

@Serializable
data class PaymentResponse(
    @SerialName("payment_id") val paymentId: String,
    @SerialName("amount_snapshot") val amountSnapshot: Double,
    val currency: String = "RUB",
    @SerialName("payment_method") val paymentMethod: String,
    val status: PaymentStatus = PaymentStatus.PENDING,
    @SerialName("idempotency_key") val idempotencyKey: String,
) {
    val formattedAmount: String
        get() = String.format("%.0f ₽", amountSnapshot)
}

// ─── PaymentDetail ───────────────────────────────────────────────

@Serializable
data class PaymentDetail(
    @SerialName("payment_id") val paymentId: String,
    @SerialName("user_id") val userId: String? = null,
    @SerialName("amount_snapshot") val amountSnapshot: Double,
    val currency: String = "RUB",
    @SerialName("payment_method") val paymentMethod: String,
    val status: PaymentStatus = PaymentStatus.PENDING,
    @SerialName("idempotency_key") val idempotencyKey: String,
    @SerialName("diagnosis_id") val diagnosisId: String? = null,
    @SerialName("techcard_id") val techcardId: String? = null,
    @SerialName("created_at") val createdAt: String = "",
    @SerialName("updated_at") val updatedAt: String? = null,
)

// ─── PaymentHistoryResponse ──────────────────────────────────────

@Serializable
data class PaymentHistoryResponse(
    val payments: List<PaymentResponse> = emptyList(),
    val total: Int = 0,
    val cursor: String? = null,
    val hasMore: Boolean = false,
)
