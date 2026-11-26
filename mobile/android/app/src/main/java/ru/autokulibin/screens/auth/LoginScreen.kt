//
//  LoginScreen.kt
//  AutoKulibin
//
//  MS-01: Login screen — SMS request entry point (Android/Compose equivalent).
//  Features: E.164 phone validation, rate-limit countdown, brand logo.
//  API: POST /auth/sms/request
//

package ru.autokulibin.screens.auth

import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Car
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import org.jetbrains.compose.resources.vectorResource
import ru.autokulibin.core.designsystem.*

/**
 * Login screen — entry point for SMS authentication.
 *
 * @param onLoginSuccess Callback when SMS is sent successfully (navigate to SMS code screen).
 */
@Composable
fun LoginScreen(
    onLoginSuccess: () -> Unit,
    modifier: Modifier = Modifier,
    viewModel: LoginViewModel = hiltViewModel()
) {
    val state by viewModel.state.collectAsState()
    
    LaunchedEffect(state.showSuccess) {
        if (state.showSuccess) {
            onLoginSuccess()
        }
    }
    
    Column(
        modifier = modifier
            .fillMaxSize()
            .padding(horizontal = AKSpacing.lg),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Center
    ) {
        // ── Logo + Brand ──
        Column(
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.Center,
            modifier = Modifier.padding(top = AKSpacing.twoXl)
        ) {
            Box(
                modifier = Modifier
                    .size(80.dp)
                    .background(Color(0xFFE8F0FE), shape = CircleShape),
                contentAlignment = Alignment.Center
            ) {
                Image(
                    imageVector = Icons.Default.Car,
                    contentDescription = null,
                    modifier = Modifier.size(48.dp),
                    colorTint = Primary
                )
            }
            
            Spacer(modifier = Modifier.height(AKSpacing.sm))
            
            Text(
                text = "АвтоКулибин",
                style = AKTypography.HeadingLarge,
                color = TextPrimary
            )
            
            Text(
                text = "AI-диагностика авто",
                style = AKTypography.BodyMedium,
                color = TextSecondary
            )
        }
        
        Divider(color = TextSecondary.copy(alpha = 0.2f), modifier = Modifier.padding(vertical = AKSpacing.md))
        
        // ── Phone Input ──
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = AKSpacing.lg),
            horizontalAlignment = Alignment.Start
        ) {
            Text(
                text = "Введите номер телефона",
                style = AKTypography.HeadingSmall,
                color = TextPrimary
            )
            
            Spacer(modifier = Modifier.height(AKSpacing.sm))
            
            // Phone text field
            var phoneText by remember { mutableStateOf("") }
            
            BasicTextField(
                value = phoneText,
                onValueChange = {
                    phoneText = it
                    viewModel.onPhoneChanged(it)
                },
                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Phone),
                decorator = { innerTextField ->
                    Box(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(vertical = AKSpacing.md)
                            .background(Color(0xFFF8F9FA), shape = RoundedCornerShape(8.dp))
                    ) {
                        Box(
                            modifier = Modifier
                                .fillMaxWidth()
                                .padding(horizontal = 16.dp)
                        ) {
                            innerTextField()
                            if (phoneText.isEmpty()) {
                                Text(
                                    text = "+7 (___) ___-__-__",
                                    style = AKTypography.BodyLarge,
                                    color = TextSecondary.copy(alpha = 0.5f)
                                )
                            }
                        }
                    }
                }
            )
            
            // Validation error
            state.validationError?.let { error ->
                Text(
                    text = error,
                    style = AKTypography.BodySmall,
                    color = Danger,
                    modifier = Modifier.padding(top = 4.dp)
                )
            }
            
            // Rate-limit countdown
            state.countdownSeconds?.let { countdown ->
                if (countdown > 0) {
                    Spacer(modifier = Modifier.height(AKSpacing.sm))
                    Text(
                        text = "Отправить повторно через ${formatCountdown(countdown)}",
                        style = AKTypography.BodySmall,
                        color = TextSecondary
                    )
                }
            }
        }
        
        Spacer(modifier = Modifier.weight(1f))
        
        // ── Submit Button ──
        Column(
            horizontalAlignment = Alignment.CenterHorizontally,
            modifier = Modifier
                .fillMaxWidth()
                .padding(bottom = AKSpacing.lg)
        ) {
            Button(
                onClick = { viewModel.requestSMS() },
                enabled = state.canSubmit && !state.isLoading,
                modifier = Modifier
                    .fillMaxWidth()
                    .height(48.dp),
                shape = RoundedCornerShape(12.dp),
                colors = ButtonDefaults.buttonColors(
                    containerColor = if (state.canSubmit) Primary else Primary.copy(alpha = 0.4f)
                )
            ) {
                if (state.isLoading) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(20.dp),
                        color = Color.White,
                        strokeWidth = 2.dp
                    )
                    Spacer(modifier = Modifier.width(8.dp))
                }
                Text(
                    text = "Отправить код",
                    style = AKTypography.ButtonText,
                    color = Color.White
                )
            }
            
            Spacer(modifier = Modifier.height(AKSpacing.md))
            
            Text(
                text = "Нажимая кнопку, вы принимаете\nусловия политики конфиденциальности",
                style = AKTypography.BodySmall,
                color = TextSecondary,
                textAlign = TextAlign.Center
            )
        }
    }
    
    // Error banner
    state.errorMessage?.let { error ->
        Snackbar(
            modifier = Modifier
                .padding(horizontal = AKSpacing.lg, vertical = AKSpacing.lg)
                .align(Alignment.BottomCenter),
            containerColor = Color.White,
            tonalElevation = 4.dp
        ) {
            Row(
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier.fillMaxWidth()
            ) {
                Text(
                    text = "⚠️",
                    modifier = Modifier.padding(end = AKSpacing.sm)
                )
                Text(
                    text = error,
                    style = AKTypography.BodySmall,
                    color = TextPrimary
                )
            }
        }
    }
}

/** Format countdown seconds to MM:SS */
private fun formatCountdown(seconds: Int): String {
    val minutes = seconds / 60
    val secs = seconds % 60
    return String.format("%d:%02d", minutes, secs)
}
