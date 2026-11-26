//
//  AKColors.swift
//  AutoKulibin
//
//  Design tokens: colour palette.
//  Mirrors the Android `AKColors.kt` so that UI looks identical on both platforms.
//

import SwiftUI

extension Color {
    // MARK: - Brand colours

    /// Primary brand blue — buttons, links, accents.
    static let akPrimary = Color("1A73E8")

    /// Light variant of the primary blue (backgrounds, hover).
    static let akPrimaryLight = Color("E8F0FE")

    /// Dark variant of the primary blue (selected states, dark accents).
    static let akPrimaryDark = Color("1557B0")

    // MARK: - Text colours

    /// Primary text — headings, body copy, labels.
    static let akTextPrimary = Color("202124")

    /// Secondary / muted text — captions, placeholders, hints.
    static let akTextSecondary = Color("5F6368")

    // MARK: - Background colours

    /// Primary background — screen backgrounds, card backgrounds.
    static let akBackgroundPrimary = Color("FFFFFF")

    /// Secondary background — section backgrounds, card insets.
    static let akBackgroundSecondary = Color("F8F9FA")

    // MARK: - Confidence / severity colours

    /// High confidence / success indicator (green).
    static let akConfidenceHigh = Color("22C55E")

    /// Medium confidence / caution indicator (amber).
    static let akConfidenceMedium = Color("EAB308")

    /// Low confidence / error indicator (red).
    static let akConfidenceLow = Color("EF4444")

    /// Warning badge / highlight.
    static let akWarning = Color("F59E0B")

    /// Confirmation / positive feedback.
    static let akSuccess = Color("16A34A")

    /// Danger / destructive action.
    static let akDanger = Color("D32F2F")
}
