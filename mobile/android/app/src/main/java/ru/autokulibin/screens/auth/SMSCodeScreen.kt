//
//  SMSCodeScreen.kt
//  AutoKulibin
//
//  MS-02: SMS Code Input screen (Android/Compose equivalent).
//  Features: 6-digit input boxes, auto-advance, resend countdown,
//  max 5 attempts → 15min block.
//  API: POST /auth/sms/verify
//

package ru.autokulibin.screens.auth

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import ru.autokulibin.core.designsystem.*

/**
 * SMS Code Input screen.
 *
 * @param phone The phone number that was used to request the SMS.
 * @param onVerifySuccess Callback when verification succeeds.
 */
@Composable
fun SMSCodeScreen(
    phone: String,
    onVerifySuccess: () -> Unit,
    modifier: Modifier = Modifier,
    viewModel: SMSCodeViewModel = hiltViewModel()
) {
    val state by viewModel.state.collectAsState()
    
    LaunchedEffect(state.showSuccess) {
        if (state.showSuccess) {
            onVerifySuccess()
        }
    }
    
    Column(
        modifier = modifier
            .fillMaxSize()
            .padding(horizontal = AKSpacing.lg),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(AKSpacing.lg, Alignment.CenterVertically)
    ) {
        // ── Title ──
        Column(
            horizontalAlignment = Alignment.CenterHorizontally,
            modifier = Modifier.padding(top = AKSpacing.twoXl)
        ) {
            Text(
                text = "Введите код из SMS",
                style = AKTypography.HeadingMedium,
                color = TextPrimary
            )
            
            Spacer(modifier = Modifier.height(AKSpacing.sm))
            
            Text(
                text = maskPhone(phone),
                style = AKTypography.BodyMedium,
                color = TextSecondary
            )
        }
        
        // ── 6-digit input boxes ──
        Row(
            horizontalArrangement = Arrangement.spacedBy(AKSpacing.sm),
            verticalAlignment = Alignment.CenterVertically
        ) {
            for (i in 0 until 6) {
                CodeDigitBox(
                    digit = state.digits.getOrElse(i) { "" },
                    isActive = i == state.focusedDigit,
                    isComplete = state.digits.getOrElse(i) { "" }.isNotEmpty(),
                    isError = state.hasError && i == state.focusedDigit,
                    onClick = { viewModel.focusDigit(i) }
                )
            }
        }
        
        // ── Error message ──
        state.errorMessage?.let { error ->
            Text(
                text = error,
                style = AKTypography.BodySmall,
                color = Danger,
                textAlign = TextAlign.Center
            )
        }
        
        // ── Attempt counter / countdown ──
        Column(
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(4.dp)
        ) {
            state.countdownSeconds?.let { countdown ->
                if (countdown > 0) {
                    Text(
                        text = "Отправить повторно через ${formatCountdown(countdown)}",
                        style = AKTypography.BodySmall,
                        color = TextSecondary
                    )
                }
            }
            
            if (state.attemptsUsed > 0) {
                Text(
                    text = "Осталось попыток: ${5 - state.attemptsUsed}",
                    style = AKTypography.BodySmall,
                    color = TextSecondary
                )
            }
            
            if (state.isBlocked) {
                Text(
                    text = "Аккаунт заблокирован на 15 минут",
                    style = AKTypography.BodySmall,
                    color = Danger
                )
            }
        }
        
        Divider(color = TextSecondary.copy(alpha = 0.2f))
        
        // ── Manual input toggle ──
        TextButton(onClick = { /* TODO: switch to manual input */ }) {
            Text(
                text = "Ввод кода вручную",
                style = AKTypography.BodyMedium,
                color = Primary
            )
        }
        
        Spacer(modifier = Modifier.weight(1f))
        
        // ── Verify Button ──
        Column(
            horizontalAlignment = Alignment.CenterHorizontally,
            modifier = Modifier.padding(bottom = AKSpacing.lg)
        ) {
            Button(
                onClick = { viewModel.verify() },
                enabled = state.canVerify && !state.isLoading,
                modifier = Modifier
                    .fillMaxWidth()
                    .height(48.dp),
                shape = RoundedCornerShape(12.dp),
                colors = ButtonDefaults.buttonColors(
                    containerColor = if (state.canVerify) Primary else Primary.copy(alpha = 0.4f)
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
                    text = "Войти",
                    style = AKTypography.ButtonText,
                    color = Color.White
                )
            }
        }
    }
}

/** Single code digit box */
@Composable
private fun CodeDigitBox(
    digit: String,
    isActive: Boolean,
    isComplete: Boolean,
    isError: Boolean,
    onClick: () -> Unit
) {
    val backgroundColor = when {
        isError -> Danger.copy(alpha = 0.1f)
        isActive -> Color(0xFFE8F0FE)
        else -> Color.White
    }
    
    val textColor = when {
        isError -> Danger
        isActive -> Primary
        else -> TextPrimary
    }
    
    val borderColor = when {
        isError -> Danger
        isActive -> Primary
        else -> Color(0xFFF8F9FA)
    }
    
    Box(
        modifier = Modifier
            .size(44.dp, 56.dp)
            .background(backgroundColor, shape = RoundedCornerShape(8.dp))
            .clip(RoundedCornerShape(8.dp))
            .then(
                if (isError || isActive) {
                    Modifier.border(2.dp, borderColor, RoundedCornerShape(8.dp))
                } else {
                    Modifier.border(1.dp, borderColor, RoundedCornerShape(8.dp))
                }
            )
            .clickable(onClick = onClick),
        contentAlignment = Alignment.Center
    ) {
        Text(
            text = digit,
            style = MaterialTheme.typography.headlineMedium.copy(
                fontFamily = null, // Use default font
                fontWeight = androidx.compose.ui.text.font.FontWeight.Medium
            ),
            color = textColor,
            textAlign = TextAlign.Center
        )
    }
}

private fun formatCountdown(seconds: Int): String {
    val minutes = seconds / 60
    val secs = seconds % 60
    return String.format("%d:%02d", minutes, secs)
}

private fun maskPhone(phone: String): String {
    val digits = phone.filter { it.isDigit() }
    if (digits.length < 11) return phone
    val masked = digits.take(3) + "****" + digits.takeLast(4)
    return "+$masked"
}
