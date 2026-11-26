/*
 * PaymentFlowScreen.kt
 *
 * MS-14: Payment Flow screen (Android/Compose).
 * Features: amount display, payment method selection (SBP, Card, Wallet),
 * submit button, loading state.
 * The actual payment form is rendered externally via WebView.
 * API: POST /billing/payment
 */
package ru.autokulibin.screens.billing

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import ru.autokulibin.core.designsystem.*

/**
 * Payment Flow screen.
 *
 * @param amount Amount to pay.
 * @param description Payment description.
 * @param diagnosisId Optional diagnosis ID.
 * @param techcardId Optional techcard ID.
 * @param onPaymentComplete Called when payment completes.
 * @param onBack Called when user taps back.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun PaymentFlowScreen(
    amount: Double,
    description: String = "",
    diagnosisId: String? = null,
    techcardId: String? = null,
    onPaymentComplete: (Boolean) -> Unit = {},
    onBack: () -> Unit = {},
    modifier: Modifier = Modifier,
    viewModel: BillingViewModel = hiltViewModel()
) {
    val isCreating by viewModel.isCreatingPayment.collectAsState()
    var selectedMethod by remember { mutableStateOf("SBP") }

    Scaffold(
        modifier = modifier,
        topBar = {
            TopAppBar(
                title = { Text("Оплата") },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(
                            imageVector = Icons.Default.ArrowBack,
                            contentDescription = "Назад"
                        )
                    }
                }
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .padding(padding)
                .verticalScroll(rememberScrollState())
                .padding(AKSpacing.md)
                .fillMaxSize(),
            verticalArrangement = Arrangement.spacedBy(AKSpacing.lg)
        ) {
            // ── Amount Card ──
            amountCard(amount, description)

            // ── Payment Methods ──
            paymentMethodsSection(selectedMethod) { selectedMethod = it }

            // ── Submit Button ──
            Button(
                onClick = {
                    viewModel.createPayment(
                        amount = amount,
                        method = selectedMethod,
                        diagnosisId = diagnosisId,
                        techcardId = techcardId
                    ) { success ->
                        onPaymentComplete(success)
                        if (success) onBack()
                    }
                },
                enabled = !isCreating,
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(8.dp),
                colors = ButtonDefaults.buttonColors(
                    containerColor = if (isCreating) Color(0xFF5F6368) else Primary
                )
            ) {
                if (isCreating) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(18.dp),
                        strokeWidth = 2.dp,
                        color = Color.White
                    )
                    Spacer(modifier = Modifier.width(8.dp))
                    Text("Обработка…")
                } else {
                    Text("Оплатить ${String.format("%.0f ₽", amount)}")
                    Spacer(modifier = Modifier.weight(1f))
                    Icon(
                        imageVector = Icons.Default.Lock,
                        contentDescription = null,
                        modifier = Modifier.size(14.dp)
                    )
                }
            }

            // ── Security Note ──
            Row(
                horizontalArrangement = Arrangement.Center,
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier.fillMaxWidth()
            ) {
                Icon(
                    imageVector = Icons.Default.Shield,
                    contentDescription = null,
                    modifier = Modifier.size(12.dp),
                    tint = TextSecondary
                )
                Spacer(modifier = Modifier.width(4.dp))
                Text(
                    text = "Платёж защищён. Данные карты не хранятся.",
                    style = AKTypography.Caption,
                    color = TextSecondary
                )
            }
        }
    }
}

// ─── Amount Card ─────────────────────────────────────────────────

@Composable
private fun amountCard(amount: Double, description: String) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(12.dp),
        colors = CardDefaults.cardColors(containerColor = Color(0xFFE8F0FE))
    ) {
        Column(
            modifier = Modifier.padding(AKSpacing.lg),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(AKSpacing.sm)
        ) {
            Text(
                text = "Сумма к оплате",
                style = AKTypography.Caption,
                color = TextSecondary
            )
            Text(
                text = String.format("%.0f ₽", amount),
                style = androidx.compose.ui.text.TextStyle(
                    fontSize = androidx.compose.ui.unit.TextUnit(36f),
                    fontWeight = FontWeight.Bold
                ),
                color = TextPrimary
            )
            if (description.isNotBlank()) {
                Text(
                    text = description,
                    style = AKTypography.BodySmall,
                    color = TextSecondary
                )
            }
        }
    }
}

// ─── Payment Methods ─────────────────────────────────────────────

@Composable
private fun paymentMethodsSection(
    selected: String,
    onSelected: (String) -> Unit
) {
    Column(verticalArrangement = Arrangement.spacedBy(AKSpacing.sm)) {
        Text(
            text = "Способ оплаты",
            style = AKTypography.Caption,
            fontWeight = FontWeight.Semibold,
            color = TextSecondary
        )

        val methods = listOf(
            "SBP" to "СБП" to Icons.Default.Spark,
            "CARD" to "Банковская карта" to Icons.Default.CreditCard,
            "WALLET" to "Электронный кошелёк" to Icons.Default.AccountBalanceWallet,
        )

        methods.forEach { (code, label, icon) ->
            PaymentMethodRow(
                code = code,
                label = label,
                icon = icon,
                isSelected = selected == code,
                onClick = { onSelected(code) }
            )
        }
    }
}

@Composable
private fun PaymentMethodRow(
    code: String,
    label: String,
    icon: androidx.compose.ui.graphics.vector.ImageVector,
    isSelected: Boolean,
    onClick: () -> Unit
) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onClick),
        shape = RoundedCornerShape(8.dp),
        colors = CardDefaults.cardColors(
            containerColor = if (isSelected) Color(0xFFF8F9FA) else Color.White
        )
    ) {
        Row(
            horizontalArrangement = Arrangement.spacedBy(AKSpacing.md),
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier.padding(AKSpacing.md)
        ) {
            Icon(
                imageVector = icon,
                contentDescription = null,
                tint = if (isSelected) Primary else TextSecondary,
                modifier = Modifier.size(32.dp)
            )
            Text(
                text = label,
                style = AKTypography.BodyMedium,
                color = if (isSelected) TextPrimary else TextSecondary
            )
            Spacer(modifier = Modifier.weight(1f))
            if (isSelected) {
                Icon(
                    imageVector = Icons.Default.CheckCircle,
                    contentDescription = null,
                    tint = Primary
                )
            }
        }
    }
}
