//
//  AKTypography.kt
//  AutoKulibin
//
//  Design tokens: typography scale.
//  Matches iOS `AKTypography.swift`.
//

package ru.autokulibin.core.designsystem

import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp

/** Typography scale mirroring iOS `AKTypography.swift`. */
object AKTypography {
    /** Large heading — onboarding screens, empty states. */
    val HeadingLarge = TextStyle(
        fontSize = 32.sp,
        fontWeight = FontWeight.Medium,
        lineHeight = 40.sp
    )

    /** Medium heading — section titles, modal titles. */
    val HeadingMedium = TextStyle(
        fontSize = 24.sp,
        fontWeight = FontWeight.Medium
    )

    /** Small heading — card titles, form section headers. */
    val HeadingSmall = TextStyle(
        fontSize = 20.sp,
        fontWeight = FontWeight.Medium
    )

    /** Large body — paragraphs, descriptions. */
    val BodyLarge = TextStyle(
        fontSize = 16.sp,
        lineHeight = 24.sp
    )

    /** Medium body — secondary text, captions. */
    val BodyMedium = TextStyle(
        fontSize = 14.sp,
        lineHeight = 20.sp
    )

    /** Small body — metadata, timestamps. */
    val BodySmall = TextStyle(
        fontSize = 12.sp,
        lineHeight = 16.sp
    )

    /** Button text. */
    val ButtonText = TextStyle(
        fontSize = 16.sp,
        fontWeight = FontWeight.Medium,
        lineHeight = 24.sp
    )

    /** Overline / uppercase label. */
    val Overline = TextStyle(
        fontSize = 11.sp,
        fontWeight = FontWeight.Medium,
        lineHeight = 16.sp
    )
}
