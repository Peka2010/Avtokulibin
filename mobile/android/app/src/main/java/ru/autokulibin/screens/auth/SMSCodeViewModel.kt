//
//  SMSCodeViewModel.kt
//  AutoKulibin
//
//  MS-02: ViewModel for SMS code screen.
//  Handles 6-digit code verification, rate-limit, attempt tracking.
//

package ru.autokulibin.screens.auth

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.*
import kotlinx.coroutines.launch
import ru.autokulibin.core.network.ApiClient
import javax.inject.Inject

/** UI state for the SMS code screen. */
data class SMSCodeState(
    val digits: List<String> = List(6) { "" },
    val isLoading: Boolean = false,
    val errorMessage: String? = null,
    val countdownSeconds: Int? = null,
    val attemptsUsed: Int = 0,
    val focusedDigit: Int = 0,
    val isBlocked: Boolean = false,
    val showSuccess: Boolean = false
) {
    val code: String = digits.joinToString("")
    val canVerify: Boolean = code.length == 6 && code.all { it.isDigit() } && 
                              !isLoading && !isBlocked && 
                              (countdownSeconds == null || countdownSeconds <= 0)
    val hasError: Boolean = errorMessage != null
}

/**
 * ViewModel for the SMS code input screen.
 * Manages 6-digit code entry, verification, and rate limiting.
 */
@HiltViewModel
class SMSCodeViewModel @Inject constructor(
    private val apiClient: ApiClient
) : ViewModel() {
    
    private val _state = MutableStateFlow(SMSCodeState())
    val state: StateFlow<SMSCodeState> = _state.asStateFlow()
    
    /** Focus a specific digit input box */
    fun focusDigit(index: Int) {
        _state.update { it.copy(focusedDigit = index) }
    }
    
    /** Set a single digit at a specific index */
    private fun setDigit(index: Int, char: String) {
        val digits = _state.value.digits.toMutableList()
        if (char.isEmpty()) {
            digits[index] = ""
        } else if (char.first().isDigit()) {
            digits[index] = char.first().toString()
            // Auto-advance to next digit
            if (index < 5 && digits[index].isNotEmpty()) {
                _state.update { it.copy(focusedDigit = index + 1) }
            }
            // Auto-submit when all 6 filled
            if (index == 5 && digits.all { it.isNotEmpty() }) {
                viewModelScope.launch { verify() }
            }
        }
        _state.update { it.copy(digits = digits) }
    }
    
    /** Handle backspace: clear current digit and move back */
    fun handleBackspace() {
        val state = _state.value
        if (state.digits[state.focusedDigit].isEmpty() && state.focusedDigit > 0) {
            _state.update { it.copy(focusedDigit = state.focusedDigit - 1) }
        } else {
            setDigit(state.focusedDigit, "")
        }
    }
    
    /** Set all 6 digits at once (for AutoFill / paste) */
    fun setAllDigits(code: String) {
        val chars = code.take(6).map { it.toString() }
        val digits = List(6) { i -> chars.getOrElse(i) { "" } }
        _state.update { it.copy(digits = digits, focusedDigit = minOf(5, code.length)) }
    }
    
    /** Verify SMS code via API */
    fun verify() {
        val currentState = _state.value
        val code = currentState.code
        
        if (code.length != 6 || !code.all { it.isDigit() }) {
            _state.update { it.copy(errorMessage = "Введите 6-значный код") }
            return
        }
        
        if (currentState.attemptsUsed >= 5) {
            _state.update { it.copy(isBlocked = true, countdownSeconds = 900) }
            startBlockedCountdown(900)
            return
        }
        
        viewModelScope.launch {
            _state.update { it.copy(isLoading = true, errorMessage = null) }
            
            try {
                // POST /auth/sms/verify
                // Request: { "phone": "...", "code": "123456" }
                apiClient.request<Map<String, Any>>(
                    endpoint = "/api/v1/auth/sms/verify",
                    method = "POST",
                    body = mapOf("phone" to "", "code" to code)
                )
                
                _state.update { 
                    it.copy(
                        isLoading = false,
                        showSuccess = true
                    )
                }
            } catch (e: Exception) {
                _state.update { 
                    it.copy(
                        isLoading = false,
                        attemptsUsed = currentState.attemptsUsed + 1
                    )
                }
                
                val newAttempts = currentState.attemptsUsed + 1
                if (newAttempts >= 5) {
                    _state.update { 
                        it.copy(
                            isBlocked = true,
                            countdownSeconds = 900,
                            errorMessage = "Слишком много попыток. Блокировка на 15 минут"
                        )
                    }
                    startBlockedCountdown(900)
                } else {
                    _state.update { 
                        it.copy(
                            errorMessage = "Неверный код. Осталось попыток: ${5 - newAttempts}"
                        )
                    }
                }
            }
        }
    }
    
    /** Start countdown for blocked state (15 minutes) */
    private fun startBlockedCountdown(seconds: Int) {
        viewModelScope.launch {
            for (i in seconds downTo 1) {
                _state.update { it.copy(countdownSeconds = i) }
                kotlinx.coroutines.delay(1000)
            }
            _state.update { it.copy(countdownSeconds = null) }
        }
    }
}
