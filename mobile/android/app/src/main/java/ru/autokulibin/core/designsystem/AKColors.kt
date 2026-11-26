//
//  AKColors.kt
//  AutoKulibin
//
//  Design tokens: colour palette.
//  Matches iOS `AKColors.swift`.
//

package ru.autokulibin.core.designsystem

import androidx.compose.ui.graphics.Color

/** Primary brand blue — buttons, links, accents. */
val Primary = Color(0xFF1A73E8)

/** Light variant of the primary blue (backgrounds, hover). */
val PrimaryLight = Color(0xFFE8F0FE)

/** Dark variant of the primary blue (selected states, dark accents). */
val PrimaryDark = Color(0xFF1557B0)

/** Primary text — headings, body copy, labels. */
val TextPrimary = Color(0xFF202124)

/** Secondary / muted text — captions, placeholders, hints. */
val TextSecondary = Color(0xFF5F6368)

/** Primary background — screen backgrounds, card backgrounds. */
val BackgroundPrimary = Color(0xFFFFFFFF)

/** Secondary background — section backgrounds, card insets. */
val BackgroundSecondary = Color(0xFFF8F9FA)

/** High confidence / success indicator (green). */
val ConfidenceHigh = Color(0xFF22C55E)

/** Medium confidence / caution indicator (amber). */
val ConfidenceMedium = Color(0xFFEAB308)

/** Low confidence / error indicator (red). */
val ConfidenceLow = Color(0xFFEF4444)

/** Warning badge / highlight. */
val Warning = Color(0xFFF59E0B)

/** Confirmation / positive feedback. */
val Success = Color(0xFF16A34A)

/** Danger / destructive action. */
val Danger = Color(0xFFD32F2F)
