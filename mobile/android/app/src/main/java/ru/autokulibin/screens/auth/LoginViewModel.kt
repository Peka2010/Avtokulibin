//
//  LoginViewModel.kt
//  AutoKulibin
//
//  MS-01: ViewModel for Login screen.
//  Handles E.164 validation, SMS request, rate-limit countdown.
//

package ru.autokulibin.screens.auth

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.*
import kotlinx.coroutines.launch
import ru.autokulibin.core.network.ApiClient
import java.util.regex.Pattern
import javax.inject.Inject

/** UI state for the login screen. */
data class LoginScreenState(
    val isLoading: Boolean = false,
    val errorMessage: String? = null,
    val countdownSeconds: Int? = null,
    val isValid: Boolean = false,
    val validationError: String? = null,
    val showSuccess: Boolean = false
) {
    val canSubmit: Boolean = isValid && !isLoading && (countdownSeconds == null || countdownSeconds <= 0)
}

/**
 * ViewModel for the login screen.
 * Validates phone in E.164 format and requests SMS code.
 */
@HiltViewModel
class LoginViewModel @Inject constructor(
    private val apiClient: ApiClient
) : ViewModel() {
    
    private val _state = MutableStateFlow(LoginScreenState())
    val state: StateFlow<LoginScreenState> = _state.asStateFlow()
    
    // Raw digits entered by the user (without formatting)
    private var rawDigits = ""
    
    /** Format phone number as user types: +7 (XXX) XXX-XX-XX */
    fun onPhoneChanged(text: String) {
        // Extract only digits
        rawDigits = text.filter { it.isDigit() }
        
        // Convert +8 to +7
        if (rawDigits.startsWith("8") && rawDigits.length == 11) {
            rawDigits = "7" + rawDigits.drop(1)
        }
        
        updateValidationState()
    }
    
    /** Validate phone number and update state */
    private fun updateValidationState() {
        val e164 = toE164()
        val isValid = e164 != null
        val error = when {
            rawDigits.isEmpty() -> null
            !rawDigits.startsWith("7") && !rawDigits.startsWith("8") -> "Введите номер в формате +7 (999) 123-45-67"
            rawDigits.length > 11 -> "Номер должен содержать 11 цифр"
            rawDigits.length > 0 && rawDigits.length < 11 && !isValid -> "Введите номер в формате +7 (999) 123-45-67"
            else -> null
        }
        
        _state.update { current ->
            current.copy(
                isValid = isValid,
                validationError = error
            )
        }
    }
    
    /** Convert raw digits to E.164 format */
    private fun toE164(): String? {
        var digits = rawDigits
        if (digits.startsWith("8") && digits.length == 11) {
            digits = "7" + digits.drop(1)
        }
        return if (digits.startsWith("7") && digits.length == 11) {
            "+$digits"
        } else {
            null
        }
    }
    
    /** Request SMS code via API */
    fun requestSMS() {
        val phone = toE164() ?: run {
            _state.update { it.copy(errorMessage = "Введите номер в формате +7 (999) 123-45-67") }
            return
        }
        
        viewModelScope.launch {
            _state.update { it.copy(isLoading = true, errorMessage = null) }
            
            try {
                val request = mapOf("phone" to phone)
                // POST /auth/sms/request
                val response = apiClient.request<Map<String, Any>>(
                    endpoint = "/api/v1/auth/sms/request",
                    method = "POST",
                    body = request
                )
                
                // Check if rate limited
                val rateLimited = response["rate_limited"] as? Boolean ?: false
                val retryAfter = response["retry_after"] as? Int ?: 300
                
                if (rateLimited) {
                    _state.update { 
                        it.copy(
                            isLoading = false,
                            countdownSeconds = retryAfter
                        )
                    }
                    startCountdown(retryAfter)
                } else {
                    _state.update { 
                        it.copy(
                            isLoading = false,
                            showSuccess = true
                        )
                    }
                }
            } catch (e: Exception) {
                _state.update { 
                    it.copy(
                        isLoading = false,
                        errorMessage = parseErrorMessage(e)
                    )
                }
            }
        }
    }
    
    /** Start a countdown timer for rate limiting */
    private fun startCountdown(seconds: Int) {
        viewModelScope.launch {
            for (i in seconds downTo 1) {
                _state.update { it.copy(countdownSeconds = i) }
                kotlinx.coroutines.delay(1000)
            }
            _state.update { it.copy(countdownSeconds = null) }
        }
    }
    
    /** Parse errors into user-friendly messages */
    private fun parseErrorMessage(error: Exception): String {
        return when {
            error.message?.contains("rate") == true || error.message?.contains("Limit") == true ->
                "Отправить повторно через 2:30"
            error.message?.contains("SMS") == true ->
                "Не удалось отправить SMS. Попробуйте позже"
            else ->
                "Не удалось отправить SMS. Попробуйте позже"
        }
    }
}
