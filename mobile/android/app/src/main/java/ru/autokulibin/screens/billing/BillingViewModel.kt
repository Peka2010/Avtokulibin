/*
 * BillingViewModel.kt
 *
 * ViewModel for the Billing/Payment flow screens.
 * Handles API calls for payment creation, status polling.
 */
package ru.autokulibin.screens.billing

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import ru.autokulibin.core.models.PaymentDetail
import ru.autokulibin.core.models.PaymentResponse
import ru.autokulibin.core.network.ApiClient
import java.util.UUID
import javax.inject.Inject

/**
 * ViewModel for the Billing/Payment flow.
 */
@HiltViewModel
class BillingViewModel @Inject constructor(
    private val apiClient: ApiClient
) : ViewModel() {

    private val _isLoading = MutableStateFlow(false)
    val isLoading: StateFlow<Boolean> = _isLoading.asStateFlow()

    private val _isCreatingPayment = MutableStateFlow(false)
    val isCreatingPayment: StateFlow<Boolean> = _isCreatingPayment.asStateFlow()

    private val _errorMessage = MutableStateFlow<String?>(null)
    val errorMessage: StateFlow<String?> = _errorMessage.asStateFlow()

    private val _paymentDetail = MutableStateFlow<PaymentDetail?>(null)
    val paymentDetail: StateFlow<PaymentDetail?> = _paymentDetail.asStateFlow()

    // ── Create Payment (MS-14) ─────────────────────────────────

    suspend fun createPayment(
        amount: Double,
        method: String,
        diagnosisId: String? = null,
        techcardId: String? = null
    ): Boolean {
        _isCreatingPayment.value = true
        _errorMessage.value = null

        if (amount <= 0) {
            _errorMessage.value = "Некорректная сумма"
            _isCreatingPayment.value = false
            return false
        }

        val idempotencyKey = UUID.randomUUID().toString()

        try {
            val request = mapOf(
                "amount_snapshot" to amount,
                "payment_method" to method,
                "diagnosis_id" to diagnosisId,
                "techcard_id" to techcardId,
            )

            val response = apiClient.request<Map<String, Any>>(
                endpoint = "/api/v1/billing/payment",
                method = "POST",
                body = request,
                headers = mapOf("X-Idempotency-Key" to idempotencyKey)
            )

            val status = response["status"]?.toString() ?: ""
            return status == "completed"
        } catch (e: Exception) {
            _errorMessage.value = "Не удалось создать платёж"
            _isCreatingPayment.value = false
            return false
        }
    }

    // ── Get Payment Detail (MS-15) ──────────────────────────────

    fun loadPaymentDetail(paymentId: String) {
        viewModelScope.launch {
            _isLoading.value = true
            _errorMessage.value = null

            try {
                val raw = apiClient.request<Map<String, Any>>(
                    endpoint = "/api/v1/billing/payments/$paymentId",
                    method = "GET"
                )

                val detail = parsePaymentDetail(raw)
                _paymentDetail.value = detail
            } catch (e: Exception) {
                _errorMessage.value = "Не удалось загрузить данные платежа"
            }

            _isLoading.value = false
        }
    }

    fun pollPaymentStatus(paymentId: String, completion: (PaymentDetail?) -> Unit) {
        viewModelScope.launch {
            for (i in 0..9) {
                try {
                    val raw = apiClient.request<Map<String, Any>>(
                        endpoint = "/api/v1/billing/payments/$paymentId",
                        method = "GET"
                    )
                    completion(parsePaymentDetail(raw))
                    return@launch
                } catch (e: Exception) {
                    kotlinx.coroutines.delay(2000)
                }
            }
            completion(null)
        }
    }

    // ── Helpers ─────────────────────────────────────────────────

    private fun parsePaymentDetail(raw: Map<String, Any>): PaymentDetail {
        return PaymentDetail(
            paymentId = raw["payment_id"]?.toString() ?: "",
            userId = raw["user_id"]?.toString(),
            amountSnapshot = (raw["amount_snapshot"] as? Number)?.toDouble() ?: 0.0,
            currency = raw["currency"]?.toString() ?: "RUB",
            paymentMethod = raw["payment_method"]?.toString() ?: "",
            status = try {
                PaymentStatus.valueOf(raw["status"]?.toString() ?: "PENDING")
            } catch (e: Exception) {
                PaymentStatus.PENDING
            },
            idempotencyKey = raw["idempotency_key"]?.toString() ?: "",
            diagnosisId = raw["diagnosis_id"]?.toString(),
            techcardId = raw["techcard_id"]?.toString(),
            createdAt = raw["created_at"]?.toString() ?: "",
            updatedAt = raw["updated_at"]?.toString(),
        )
    }
}
