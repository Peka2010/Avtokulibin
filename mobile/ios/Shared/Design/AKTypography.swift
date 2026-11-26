//
//  AKTypography.swift
//  AutoKulibin
//
//  Design tokens: typography scale.
//  Matches Android `AKTypography.kt`.
//

import SwiftUI

extension Font {
    // MARK: - Headings

    /// Large heading — onboarding screens, empty states.
    static let akHeadingLarge = Font.custom("SFProDisplay-Medium", size: 32)

    /// Medium heading — section titles, modal titles.
    static let akHeadingMedium = Font.custom("SFProDisplay-Medium", size: 24)

    /// Small heading — card titles, form section headers.
    static let akHeadingSmall = Font.custom("SFProDisplay-Medium", size: 20)

    // MARK: - Body text

    /// Large body — paragraphs, descriptions.
    static let akBodyLarge = Font.custom("SFProDisplay-Regular", size: 17)

    /// Medium body — secondary text, captions.
    static let akBodyMedium = Font.custom("SFProDisplay-Regular", size: 15)

    /// Small body — metadata, timestamps.
    static let akBodySmall = Font.custom("SFProDisplay-Regular", size: 13)

    // MARK: - UI elements

    /// Button text.
    static let akButtonText = Font.custom("SFProDisplay-Medium", size: 17)

    /// Overline / uppercase label.
    static let akOverline = Font.custom("SFProDisplay-Medium", size: 11)
}
