//
//  AKSpacing.kt
//  AutoKulibin
//
//  Design tokens: spacing scale.
//  Matches iOS `AKSpacing.swift`.
//

package ru.autokulibin.core.designsystem

/**
 * Spacing scale in density-independent pixels (dp).
 * All values are `Int`-compatible; access as `val` for use in Modifiers.
 */
object AKSpacing {
    /** Extra‑small — inline icons, tight inline labels. */
    const val xs: Int = 4

    /** Small — tight list items, compact cards. */
    const val sm: Int = 8

    /** Medium — standard padding, section gaps. */
    const val md: Int = 16

    /** Large — section headers, card padding. */
    const val lg: Int = 24

    /** Extra‑large — screen margins, dialog padding. */
    const val xl: Int = 32

    /** Two × large — hero sections, onboarding. */
    const val twoXl: Int = 48

    /** Three × large — modal screens, splash. */
    const val threeXl: Int = 64
}
