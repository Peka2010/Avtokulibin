/*
 * ProfileViewModel.kt
 *
 * ViewModel for the Profile screen.
 * Handles API calls for profile loading, updating.
 */
package ru.autokulibin.screens.profile

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import ru.autokulibin.core.network.ApiClient
import javax.inject.Inject

/** UI state for profile */
data class ProfileState(
    val displayName: String = "",
    val phoneMasked: String? = null,
    val isLoading: Boolean = false,
    val errorMessage: String? = null,
)

/**
 * ViewModel for the Profile screen.
 */
@HiltViewModel
class ProfileViewModel @Inject constructor(
    private val apiClient: ApiClient
) : ViewModel() {

    private val _state = MutableStateFlow(ProfileState())
    val state: StateFlow<ProfileState> = _state.asStateFlow()

    private val _isLoggingOut = MutableStateFlow(false)
    val isLoggingOut: StateFlow<Boolean> = _isLoggingOut.asStateFlow()

    private var onLogout: (() -> Unit)? = null

    fun setOnLogout(listener: () -> Unit) {
        onLogout = listener
    }

    fun loadProfile() {
        viewModelScope.launch {
            _state.value = _state.value.copy(isLoading = true)

            try {
                val raw = apiClient.request<Map<String, Any>>(
                    endpoint = "/api/v1/auth/me",
                    method = "GET"
                )

                val displayName = raw["display_name"]?.toString() ?: ""
                val phoneMasked = raw["phone_masked"]?.toString()

                _state.value = _state.value.copy(
                    displayName = displayName,
                    phoneMasked = phoneMasked,
                    isLoading = false
                )
            } catch (e: Exception) {
                _state.value = _state.value.copy(
                    isLoading = false,
                    errorMessage = "Не удалось загрузить профиль"
                )
            }
        }
    }

    fun logout() {
        viewModelScope.launch {
            _isLoggingOut.value = true

            try {
                // POST /auth/logout
                apiClient.request<Map<String, Any>>(
                    endpoint = "/api/v1/auth/logout",
                    method = "POST"
                )
            } catch (e: Exception) {
                // Even if logout API fails, clear local state
            }

            _isLoggingOut.value = false
            onLogout?.invoke()
        }
    }
}
