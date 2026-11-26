/*
 * PaymentResultScreen.kt
 *
 * MS-15: Payment Success/Fail result screen (Android/Compose).
 * Features: shows payment status, amount, payment method,
 * details list.
 * API: GET /billing/payments/{id}
 */
package ru.autokulibin.screens.billing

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
import ru.autokulibin.core.models.PaymentDetail
import ru.autokulibin.core.models.PaymentStatus

/**
 * Payment Result screen.
 *
 * @param paymentId The payment ID to display result for.
 * @param wasSuccessful Whether the payment was successful.
 * @param onBack Called when user taps done.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun PaymentResultScreen(
    paymentId: String,
    wasSuccessful: Boolean,
    onBack: () -> Unit = {},
    modifier: Modifier = Modifier,
    viewModel: BillingViewModel = hiltViewModel()
) {
    val detail by viewModel.paymentDetail.collectAsState()
    val error by viewModel.errorMessage.collectAsState()

    LaunchedEffect(paymentId) {
        viewModel.loadPaymentDetail(paymentId)
    }

    Scaffold(
        modifier = modifier,
        topBar = {
            TopAppBar(
                title = { Text("Результат оплаты") },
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
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(AKSpacing.lg)
        ) {
            // ── Status Icon + Title ──
            statusIconSection(wasSuccessful, error)

            // ── Amount ──
            if (detail != null) {
                Text(
                    text = String.format("%.0f ₽", detail!!.amountSnapshot),
                    style = androidx.compose.ui.text.TextStyle(
                        fontSize = androidx.compose.ui.unit.TextUnit(36f),
                        fontWeight = FontWeight.Bold
                    ),
                    color = TextPrimary
                )
            } else if (wasSuccessful) {
                Text(
                    text = "Оплачено",
                    style = androidx.compose.ui.text.TextStyle(
                        fontSize = androidx.compose.ui.unit.TextUnit(28f),
                        fontWeight = FontWeight.Semibold
                    ),
                    color = TextPrimary
                )
            }

            // ── Details ──
            if (detail != null) {
                paymentDetailsView(detail!!)
            }

            // ── Done Button ──
            Button(
                onClick = onBack,
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(8.dp)
            ) {
                Text("Готово")
            }
        }
    }
}

// ─── Status Icon Section ─────────────────────────────────────────

@Composable
private fun statusIconSection(wasSuccessful: Boolean, error: String?) {
    Column(
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(AKSpacing.md)
    ) {
        Icon(
            imageVector = if (wasSuccessful) Icons.Default.CheckCircle else Icons.Default.Cancel,
            contentDescription = null,
            modifier = Modifier.size(48.dp),
            tint = if (wasSuccessful) Color(0xFF22C55E) else Color(0xFFEF4444)
        )
        Text(
            text = if (wasSuccessful) "Оплата прошла успешно" else "Оплата не выполнена",
            style = AKTypography.HeadingSmall,
            fontWeight = FontWeight.Semibold,
            color = TextPrimary
        )
        if (!wasSuccessful && error != null) {
            Text(
                text = error,
                style = AKTypography.BodySmall,
                color = TextSecondary,
                textAlign = androidx.compose.ui.text.style.TextAlign.Center
            )
        }
    }
}

// ─── Payment Details ─────────────────────────────────────────────

@Composable
private fun paymentDetailsView(detail: PaymentDetail) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(12.dp),
        tonalElevation = 2.dp
    ) {
        Column(
            modifier = Modifier.padding(AKSpacing.md),
            verticalArrangement = Arrangement.spacedBy(AKSpacing.md)
        ) {
            DetailRow("ID платежа", detail.paymentId.take(12))
            DetailRow("Способ оплаты", paymentMethodLabel(detail.paymentMethod))
            DetailRow("Статус", statusLabel(detail.status))
            DetailRow("Дата", detail.createdAt)
        }
    }
}

@Composable
private fun DetailRow(label: String, value: String) {
    Row(
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier.fillMaxWidth()
    ) {
        Text(
            text = label,
            style = AKTypography.Caption,
            color = TextSecondary
        )
        Spacer(modifier = Modifier.weight(1f))
        Text(
            text = value,
            style = AKTypography.BodySmall,
            fontWeight = FontWeight.Medium,
            color = TextPrimary
        )
    }
}

private fun paymentMethodLabel(method: String): String {
    return when (method) {
        "SBP" -> "СБП"
        "CARD" -> "Банковская карта"
        "WALLET" -> "Электронный кошелёк"
        else -> method
    }
}

private fun statusLabel(status: PaymentStatus): String {
    return status.displayName
}
