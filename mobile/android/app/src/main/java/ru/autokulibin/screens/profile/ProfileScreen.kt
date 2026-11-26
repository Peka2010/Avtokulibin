/*
 * ProfileScreen.kt
 *
 * MS-16: Profile / Settings screen (Android/Compose).
 * Features: user info display, edit name, logout,
 * app version, privacy policy links.
 * API: GET /auth/me
 */
package ru.autokulibin.screens.profile

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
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
import androidx.compose.ui.text.input.TextFieldValue
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import ru.autokulibin.core.designsystem.*

/**
 * Profile / Settings screen.
 *
 * @param onLogout Called when user taps logout.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ProfileScreen(
    onLogout: () -> Unit = {},
    modifier: Modifier = Modifier,
    viewModel: ProfileViewModel = hiltViewModel()
) {
    val state by viewModel.state.collectAsState()
    var editingName by remember { mutableStateOf(false) }
    var nameText by remember { mutableStateOf(TextFieldValue(viewModel.displayName)) }

    LaunchedEffect(Unit) {
        viewModel.loadProfile()
    }

    Scaffold(
        modifier = modifier,
        topBar = {
            TopAppBar(
                title = { Text("Профиль") }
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
            // ── Profile Header ──
            profileHeader(state, editingName, nameText) { nameText = it }

            // ── Account Section ──
            accountSection(state, editingName, nameText) { newName, newEditing ->
                nameText = TextFieldValue(newName)
                editingName = newEditing
            }

            // ── App Info ──
            appInfoSection()

            // ── Logout ──
            logoutSection(viewModel)
        }
    }
}

// ─── Profile Header ──────────────────────────────────────────────

@Composable
private fun profileHeader(
    state: ru.autokulibin.screens.profile.ProfileState,
    editingName: Boolean,
    nameText: TextFieldValue,
    onNameChanged: (String) -> Unit
) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(12.dp),
        tonalElevation = 2.dp
    ) {
        Column(
            modifier = Modifier.padding(AKSpacing.lg),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(AKSpacing.md)
        ) {
            // Avatar
            val initial = if (editingName) {
                nameText.text.take(1).takeIf { it.isNotBlank() }?.uppercase()
                    ?: state.phoneMasked?.take(2) ?: "А"
            } else {
                state.displayName?.take(1)?.takeIf { it.isNotBlank() }
                    ?: state.phoneMasked?.take(2) ?: "А"
            }

            Box(
                modifier = Modifier
                    .size(72.dp)
                    .clip(CircleShape)
                    .background(Color(0xFFE8F0FE)),
                contentAlignment = Alignment.Center
            ) {
                Text(
                    text = initial,
                    style = androidx.compose.ui.text.TextStyle(
                        fontSize = androidx.compose.ui.unit.TextUnit(28f),
                        fontWeight = FontWeight.Semibold
                    ),
                    color = Primary
                )
            }

            // Name
            if (!editingName) {
                Text(
                    text = state.displayName ?: "",
                    style = AKTypography.HeadingSmall,
                    fontWeight = FontWeight.Semibold,
                    color = TextPrimary
                )
            }

            // Phone
            Text(
                text = state.phoneMasked ?: "—",
                style = AKTypography.BodySmall,
                color = TextSecondary
            )
        }
    }
}

// ─── Account Section ─────────────────────────────────────────────

@Composable
private fun accountSection(
    state: ru.autokulibin.screens.profile.ProfileState,
    editingName: Boolean,
    nameText: TextFieldValue,
    onEdit: (String, Boolean) -> Unit
) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(12.dp),
        tonalElevation = 2.dp
    ) {
        Column {
            // Name row
            Row(
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(AKSpacing.md)
            ) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(
                        imageVector = Icons.Default.Person,
                        contentDescription = null,
                        tint = TextSecondary,
                        modifier = Modifier.size(20.dp)
                    )
                    Spacer(modifier = Modifier.width(AKSpacing.sm))
                    Text("Имя", color = TextSecondary)
                }
                Spacer(modifier = Modifier.weight(1f))

                if (editingName) {
                    BasicTextField(
                        value = nameText.text,
                        onValueChange = { onEdit(it, true) },
                        modifier = Modifier
                            .weight(1f)
                            .padding(start = AKSpacing.sm)
                    )
                } else {
                    Text(
                        text = state.displayName?.takeIf { it.isNotBlank() } ?: "Не указано",
                        color = TextPrimary
                    )
                }
            }

            Divider(color = TextSecondary.copy(alpha = 0.2f))

            // Phone row (non-editable)
            Row(
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(AKSpacing.md)
            ) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(
                        imageVector = Icons.Default.Phone,
                        contentDescription = null,
                        tint = TextSecondary,
                        modifier = Modifier.size(20.dp)
                    )
                    Spacer(modifier = Modifier.width(AKSpacing.sm))
                    Text("Телефон", color = TextSecondary)
                }
                Spacer(modifier = Modifier.weight(1f))
                Text(
                    text = state.phoneMasked ?: "—",
                    color = TextPrimary
                )
            }
        }
    }
}

// ─── App Info Section ────────────────────────────────────────────

@Composable
private fun appInfoSection() {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(12.dp),
        tonalElevation = 2.dp
    ) {
        Column {
            AppInfoRow(Icons.Default.Description, "Условия использования", "")
            Divider(color = TextSecondary.copy(alpha = 0.2f))
            AppInfoRow(Icons.Default.Lock, "Политика конфиденциальности", "")
            Divider(color = TextSecondary.copy(alpha = 0.2f))
            AppInfoRow(Icons.Default.Info, "Версия", "1.0.0")
        }
    }
}

@Composable
private fun AppInfoRow(
    icon: androidx.compose.ui.graphics.vector.ImageVector,
    label: String,
    value: String
) {
    Row(
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier
            .fillMaxWidth()
            .padding(AKSpacing.md)
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Icon(
                imageVector = icon,
                contentDescription = null,
                tint = TextSecondary,
                modifier = Modifier.size(20.dp)
            )
            Spacer(modifier = Modifier.width(AKSpacing.sm))
            Text(label, color = TextSecondary)
        }
        Spacer(modifier = Modifier.weight(1f))
        if (value.isNotBlank()) {
            Text(value, color = TextSecondary)
        }
    }
}

// ─── Logout ──────────────────────────────────────────────────────

@Composable
private fun logoutSection(viewModel: ProfileViewModel) {
    val isLoggingOut by viewModel.isLoggingOut.collectAsState()

    Button(
        onClick = { viewModel.logout() },
        enabled = !isLoggingOut,
        modifier = Modifier
            .fillMaxWidth()
            .padding(AKSpacing.sm),
        colors = ButtonDefaults.buttonColors(containerColor = Color.White),
        shape = RoundedCornerShape(8.dp),
        elevation = ButtonDefaults.buttonElevation(defaultElevation = 0.dp)
    ) {
        Icon(
            imageVector = Icons.Default.ExitToApp,
            contentDescription = null,
            tint = Color(0xFFD32F2F),
            modifier = Modifier.size(18.dp)
        )
        Spacer(modifier = Modifier.width(8.dp))
        Text(
            text = if (isLoggingOut) "Выход…" else "Выйти",
            color = Color(0xFFD32F2F)
        )
    }
}
