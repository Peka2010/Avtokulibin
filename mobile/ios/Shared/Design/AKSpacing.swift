//
//  AKSpacing.swift
//  AutoKulibin
//
//  Design tokens: spacing scale.
//  Matches Android `AKSpacing.kt`.
//

import SwiftUI

/// Spacing scale in points (pt).
enum AKSpacing {
    /// Extra‑small — inline icons, tight inline labels.
    static let xs: CGFloat = 4

    /// Small — tight list items, compact cards.
    static let sm: CGFloat = 8

    /// Medium — standard padding, section gaps.
    static let md: CGFloat = 16

    /// Large — section headers, card padding.
    static let lg: CGFloat = 24

    /// Extra‑large — screen margins, dialog padding.
    static let xl: CGFloat = 32

    /// Two × large — hero sections, onboarding.
    static let twoXl: CGFloat = 48

    /// Three × large — modal screens, splash.
    static let threeXl: CGFloat = 64
}
