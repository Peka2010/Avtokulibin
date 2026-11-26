//
//  AKRadius.swift
//  AutoKulibin
//
//  Design tokens: border radius scale.
//

import SwiftUI

/// Border radius scale in points (pt).
enum AKRadius {
    /// Small — inline badges, tight pills.
    static let sm: CGFloat = 4

    /// Medium — standard cards, buttons, inputs.
    static let md: CGFloat = 8

    /// Large — elevated cards, dropdowns.
    static let lg: CGFloat = 12

    /// Extra‑large — modals, sheets.
    static let xl: CGFloat = 16

    /// Fully rounded — avatars, chips, icon buttons.
    static let full: CGFloat = 9999
}
