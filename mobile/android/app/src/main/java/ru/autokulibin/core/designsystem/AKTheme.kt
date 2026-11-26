//
//  AKTheme.kt
//  AutoKulibin
//
//  Compose theme that applies the AutoKulibin design system
// (colours, typography, shape) across the entire app.
//

package ru.autokulibin.core.designsystem

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.ColorScheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp

// ------------------------------------------------------------------
// CompositionLocal for spacing (available everywhere in the tree)
// ------------------------------------------------------------------

/** Provides the spacing scale without requiring a parameter on every modifier. */
val LocalSpacing = staticCompositionLocalOf {
    AKSpacing
}

// ------------------------------------------------------------------
// Color schemes
// ------------------------------------------------------------------

/** Light colour scheme matching the iOS palette. */
private val LightColorScheme = lightColorScheme(
    primary = Primary,
    primaryContainer = PrimaryLight,
    onPrimary = Color.White,
    secondary = TextPrimary,
    secondaryContainer = BackgroundSecondary,
    onSecondary = TextPrimary,
    surface = BackgroundPrimary,
    onSurface = TextPrimary,
    surfaceVariant = BackgroundSecondary,
    error = Danger,
    onError = Color.White,
    success = Success,
    warning = Warning,
    highConfidence = ConfidenceHigh,
    mediumConfidence = ConfidenceMedium,
    lowConfidence = ConfidenceLow
)

/** Dark colour scheme — mirrors the light palette with dark backgrounds. */
private val DarkColorScheme = darkColorScheme(
    primary = PrimaryDark,
    primaryContainer = Primary,
    onPrimary = Color.Black,
    secondary = Color.White,
    secondaryContainer = BackgroundSecondary.copy(alpha = 0.12f),
    onSecondary = Color.White,
    surface = Color(0xFF121212),
    onSurface = Color.White,
    surfaceVariant = Color(0xFF1E1E1E),
    error = Danger,
    onError = Color.Black,
    success = Success,
    warning = Warning,
    highConfidence = ConfidenceHigh,
    mediumConfidence = ConfidenceMedium,
    lowConfidence = ConfidenceLow
)

// ------------------------------------------------------------------
// Extended ColorScheme extensions (material3 1.2+)
// ------------------------------------------------------------------

/** Application‑specific colour extensions on [ColorScheme]. */
val ColorScheme.success: Color
    @Composable get() = this@LightColorScheme.success

val ColorScheme.warning: Color
    @Composable get() = this@LightColorScheme.warning

val ColorScheme.highConfidence: Color
    @Composable get() = this@LightColorScheme.highConfidence

val ColorScheme.mediumConfidence: Color
    @Composable get() = this@LightColorScheme.mediumConfidence

val ColorScheme.lowConfidence: Color
    @Composable get() = this@LightColorScheme.lowConfidence

// ------------------------------------------------------------------
// Theme entry point
// ------------------------------------------------------------------

/**
 * The AutoKulibin Compose theme.
 *
 * Apply this at the root of the app (or above the [androidx.navigation.compose.NavHost]).
 *
 * @param darkColorScheme Custom dark colour scheme; `null` to auto-detect via
 *   [androidx.compose.foundation.isSystemInDarkTheme].
 * @param content Content of the app.
 */
@Composable
fun AutoKulibinTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    darkColorScheme: ColorScheme? = null,
    content: @Composable () -> Unit
) {
    val colorScheme = darkColorScheme ?: if (darkTheme) DarkColorScheme else LightColorScheme

    MaterialTheme(
        colorScheme = colorScheme,
        typography = androidx.compose.material3.Typography(
            displayLarge = AKTypography.HeadingLarge,
            displayMedium = AKTypography.HeadingMedium,
            displaySmall = AKTypography.HeadingSmall,
            bodyLarge = AKTypography.BodyLarge,
            bodyMedium = AKTypography.BodyMedium,
            bodySmall = AKTypography.BodySmall,
            labelLarge = AKTypography.ButtonText,
            labelSmall = AKTypography.Overline
        ),
        shapes = androidx.compose.material3.Shapes(
            small = androidx.compose.material3.CornerBasedShape(
                topStart = androidx.compose.foundation.shape.RoundedCornerShape(AKSpacing.sm.dp),
                topEnd = androidx.compose.foundation.shape.RoundedCornerShape(AKSpacing.sm.dp),
                bottomStart = androidx.compose.foundation.shape.RoundedCornerShape(AKSpacing.sm.dp),
                bottomEnd = androidx.compose.foundation.shape.RoundedCornerShape(AKSpacing.sm.dp)
            ),
            medium = androidx.compose.material3.CornerBasedShape(
                topStart = androidx.compose.foundation.shape.RoundedCornerShape(AKSpacing.md.dp),
                topEnd = androidx.compose.foundation.shape.RoundedCornerShape(AKSpacing.md.dp),
                bottomStart = androidx.compose.foundation.shape.RoundedCornerShape(AKSpacing.md.dp),
                bottomEnd = androidx.compose.foundation.shape.RoundedCornerShape(AKSpacing.md.dp)
            ),
            large = androidx.compose.material3.CornerBasedShape(
                topStart = androidx.compose.foundation.shape.RoundedCornerShape(AKSpacing.lg.dp),
                topEnd = androidx.compose.foundation.shape.RoundedCornerShape(AKSpacing.lg.dp),
                bottomStart = androidx.compose.foundation.shape.RoundedCornerShape(AKSpacing.lg.dp),
                bottomEnd = androidx.compose.foundation.shape.RoundedCornerShape(AKSpacing.lg.dp)
            )
        )
    ) {
        CompositionLocalProvider(LocalSpacing provides AKSpacing) {
            content()
        }
    }
}
