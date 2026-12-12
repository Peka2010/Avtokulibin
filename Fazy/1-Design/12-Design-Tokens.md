# Design Tokens — АвтоКулибин (Phase 1.3)

**Дата:** 2026-09-29
**Версия:** 1.0.0
**Платформы:** React Native + Expo (единая кодовая база iOS+Android, ADR-014); применение в RN — StyleSheet/theme (§8.1)
**Статус:** ✅ Completed

---

## 1. Цветовая палитра

### Primary Colors

| Token | HEX | RGB | Usage |
|-------|-----|-----|-------|
| `primary` | `#1A73E8` | rgb(26, 115, 232) | Primary buttons, links, active states |
| `primary-light` | `#E8F0FE` | rgb(232, 240, 254) | Primary backgrounds, hover states |
| `primary-dark` | `#1557B0` | rgb(21, 87, 176) | Primary buttons pressed state |
| `on-primary` | `#FFFFFF` | rgb(255, 255, 255) | Text on primary background |

### Secondary Colors

| Token | HEX | RGB | Usage |
|-------|-----|-----|-------|
| `secondary` | `#5F6368` | rgb(95, 99, 104) | Icons, disabled text, borders |
| `secondary-light` | `#F1F3F4` | rgb(241, 243, 244) | Backgrounds, cards, dividers |
| `secondary-dark` | `#3C4043` | rgb(60, 64, 67) | Body text, headings |
| `on-secondary` | `#FFFFFF` | rgb(255, 255, 255) | Text on secondary background |

### Semantic Colors — Confidence Score (US-01-04)

| Token | HEX | RGB | Usage |
|-------|-----|-----|-------|
| `confidence-high` | `#22C55E` | rgb(34, 197, 94) | Confidence ≥ 0.8 — green badge |
| `confidence-high-bg` | `#DCFCE7` | rgb(220, 252, 231) | Confidence ≥ 0.8 — green background |
| `confidence-medium` | `#EAB308` | rgb(234, 179, 8) | Confidence 0.6–0.8 — yellow badge |
| `confidence-medium-bg` | `#FEF9C3` | rgb(254, 249, 195) | Confidence 0.6–0.8 — yellow background |
| `confidence-low` | `#EF4444` | rgb(239, 68, 68) | Confidence < 0.6 — red badge |
| `confidence-low-bg` | `#FEE2E2` | rgb(254, 226, 226) | Confidence < 0.6 — red background |
| `on-confidence-high` | `#FFFFFF` | rgb(255, 255, 255) | Text on confidence-high |
| `on-confidence-medium` | `#713F12` | rgb(113, 63, 18) | Text on confidence-medium |
| `on-confidence-low` | `#FFFFFF` | rgb(255, 255, 255) | Text on confidence-low |

### Semantic Colors — Warning & STK Recommendation (US-01-05)

| Token | HEX | RGB | Usage |
|-------|-----|-----|-------|
| `warning` | `#F59E0B` | rgb(245, 158, 11) | Warning banner background |
| `warning-text` | `#92400E` | rgb(146, 64, 14) | Warning banner text |
| `warning-icon` | `#DC2626` | rgb(220, 38, 38) | Warning icon color |
| `info` | `#3B82F6` | rgb(59, 130, 246) | Info banners, tooltips |
| `success` | `#16A34A` | rgb(22, 163, 74) | Success states, checkmarks |

### Text Colors

| Token | HEX | RGB | Usage |
|-------|-----|-----|-------|
| `text-primary` | `#202124` | rgb(32, 33, 36) | Headings, body text |
| `text-secondary` | `#5F6368` | rgb(95, 99, 104) | Secondary text, captions |
| `text-hint` | `#9AA0A6` | rgb(154, 160, 166) | Placeholder text, disabled |
| `text-disabled` | `#BDC1C6` | rgb(189, 193, 198) | Disabled elements |
| `text-on-dark` | `#FFFFFF` | rgb(255, 255, 255) | Text on dark backgrounds |

### Background Colors

| Token | HEX | RGB | Usage |
|-------|-----|-----|-------|
| `bg-primary` | `#FFFFFF` | rgb(255, 255, 255) | Main background |
| `bg-secondary` | `#F8F9FA` | rgb(248, 249, 250) | Cards, sections, list backgrounds |
| `bg-tertiary` | `#F1F3F4` | rgb(241, 243, 244) | Input backgrounds, dividers |
| `bg-overlay` | `#3C404380` | rgba(60, 64, 67, 0.5) | Modal overlays, dimming |

### Border Colors

| Token | HEX | RGB | Usage |
|-------|-----|-----|-------|
| `border-primary` | `#DADCE0` | rgb(218, 220, 224) | Input borders, card borders |
| `border-focus` | `#1A73E8` | rgb(26, 115, 232) | Input focus border |
| `border-error` | `#D32F2F` | rgb(211, 47, 47) | Validation error borders |

---

## 2. Типографика

### iOS (SF Pro) / Android (Roboto)

| Token | iOS | Android | Size (pt/sp) | Weight | Line Height | Usage |
|-------|-----|---------|-------------|--------|-------------|-------|
| `heading-large` | `.titleLarge` | `h1` | 32 / 32sp | Medium | 40 pt/sp | Screen titles (onboarding) |
| `heading-medium` | `.titleMedium` | `h2` | 24 / 24sp | Medium | 32 pt/sp | Section titles |
| `heading-small` | `.titleSmall` | `h3` | 20 / 20sp | Medium | 28 pt/sp | Card titles, sub-sections |
| `body-large` | `.bodyLarge` | `bodyLarge` | 17 / 16sp | Regular | 24 pt/sp | Primary body text |
| `body-medium` | `.bodyMedium` | `bodyMedium` | 15 / 14sp | Regular | 20 pt/sp | Secondary body, descriptions |
| `body-small` | `.bodySmall` | `bodySmall` | 13 / 12sp | Regular | 16 pt/sp | Captions, footnotes |
| `button-text` | `.bodyLarge` | `bodyLarge` | 17 / 16sp | Medium | 24 pt/sp | Button labels |
| `overline` | `.overline` | `labelLarge` | 11 / 11sp | Medium | 16 pt/sp | Badges, labels, tags |

### Font Families

```yaml
iOS:
  primary: "SF Pro Display"
  fallback: ".SystemUIFont"
  
Android:
  primary: "Roboto"
  fallback: "sans-serif"
```

---

## 3. Отступы (Spacing)

### iOS (points) / Android (dp)

| Token | Value | Usage |
|-------|-------|-------|
| `spacing-xs` | 4 | Tight padding inside components |
| `spacing-sm` | 8 | Small gaps between elements |
| `spacing-md` | 16 | Standard padding, card padding |
| `spacing-lg` | 24 | Large gaps between sections |
| `spacing-xl` | 32 | Screen-level padding, hero sections |
| `spacing-2xl` | 48 | Major section dividers |
| `spacing-3xl` | 64 | Hero margins |

### Spacing Scale (all multiples of 4)

```
4, 8, 12, 16, 20, 24, 28, 32, 40, 48, 56, 64, 72, 80, 88, 96
```

---

## 4. Скругления (Border Radius)

| Token | Value | Usage |
|-------|-------|-------|
| `radius-sm` | 4 | Badge corners, small buttons |
| `radius-md` | 8 | Card corners, input fields, standard buttons |
| `radius-lg` | 12 | Large cards, modal sheets |
| `radius-xl` | 16 | Hero cards, floating panels |
| `radius-full` | 9999 | Circular buttons, avatar, badges |

---

## 5. Тени (Shadows / Elevation)

### iOS (shadow) / Android (elevation)

| Token | iOS (shadow) | Android (dp) | Usage |
|-------|-------------|--------------|-------|
| `elevation-1` | `0 1 2 rgba(0,0,0,0.05)` | 1dp | Input fields, subtle cards |
| `elevation-2` | `0 2 4 rgba(0,0,0,0.08)` | 2dp | Standard cards, navigation bar |
| `elevation-3` | `0 4 8 rgba(0,0,0,0.12)` | 4dp | Bottom sheets, floating buttons |
| `elevation-4` | `0 8 16 rgba(0,0,0,0.14)` | 8dp | Modals, dropdowns |
| `elevation-6` | `0 12 24 rgba(0,0,0,0.16)` | 12dp | Alert dialogs |

---

## 6. Размеры (Dimensions)

| Token | Value | Usage |
|-------|-------|-------|
| `icon-sm` | 16 | Small icons, inline badges |
| `icon-md` | 20 | Navigation bar icons, list icons |
| `icon-lg` | 24 | Standard button icons, body icons |
| `icon-xl` | 32 | Hero section icons |
| `button-height-sm` | 36 | Compact buttons |
| `button-height-md` | 48 | Standard buttons |
| `button-height-lg` | 56 | Full-width primary buttons |
| `input-height` | 48 | Text input fields |
| `avatar-md` | 40 | User/avatar images |
| `avatar-lg` | 64 | Profile pictures |
| `nav-bar-height` | 44 | iOS safe-area nav bar |
| `tab-bar-height` | 49 | Bottom tab bar |
| `bottom-sheet-radius` | 16 | Bottom sheet top corners |

---

## 7. Анимации (Animation)

| Token | Duration | Curve | Usage |
|-------|----------|-------|-------|
| `animation-fast` | 150ms | ease-out | Icon toggles, badge changes |
| `animation-normal` | 250ms | ease-in-out | Screen transitions, expand/collapse |
| `animation-slow` | 400ms | ease-out | Modal presentations, skeleton loading |
| `animation-spring` | 500ms | spring(bouncy: 0.8) | Success states, checkmark animations |

---

## 8. iOS reference implementation (архивный нативный трек `src/mobile`, reference-only)

> **ADR-014:** в RN токены применяются через StyleSheet/theme (единый источник для iOS/Android-сборок): константы токенов → `theme.ts`, использование — `StyleSheet.create({ ... })`; платформенные отличия — Platform.select + оверрайды спеков. Примеры ниже — исторический эталон значений.

```swift
// MARK: - Colors

extension Color {
    // Primary
    static let primary = Color("1A73E8")
    static let primaryLight = Color("E8F0FE")
    static let primaryDark = Color("1557B0")
    
    // Semantic — Confidence
    static let confidenceHigh = Color("22C55E")
    static let confidenceHighBg = Color("DCFCE7")
    static let confidenceMedium = Color("EAB308")
    static let confidenceMediumBg = Color("FEF9C3")
    static let confidenceLow = Color("EF4444")
    static let confidenceLowBg = Color("FEE2E2")
    
    // Semantic — Warning
    static let warning = Color("F59E0B")
    static let warningText = Color("92400E")
    
    // Text
    static let textPrimary = Color("202124")
    static let textSecondary = Color("5F6368")
    static let textHint = Color("9AA0A6")
    
    // Background
    static let bgPrimary = Color("FFFFFF")
    static let bgSecondary = Color("F8F9FA")
    static let bgTertiary = Color("F1F3F4")
    
    // Border
    static let borderPrimary = Color("DADCE0")
    static let borderFocus = Color("1A73E8")
    static let borderError = Color("D32F2F")
}

// MARK: - Spacing

enum AKSpacing {
    static let xs: CGFloat = 4
    static let sm: CGFloat = 8
    static let md: CGFloat = 16
    static let lg: CGFloat = 24
    static let xl: CGFloat = 32
    static let `2xl`: CGFloat = 48
    static let `3xl`: CGFloat = 64
}

// MARK: - Border Radius

enum AKRadius {
    static let sm: CGFloat = 4
    static let md: CGFloat = 8
    static let lg: CGFloat = 12
    static let xl: CGFloat = 16
    static let full: CGFloat = 9999
}

// MARK: - Typography

enum AKTypography {
    static let headingLarge = Font.title.weight(.medium)          // 32pt
    static let headingMedium = Font.headline                         // 24pt
    static let headingSmall = Font.title2                            // 20pt
    static let bodyLarge = Font.body                                   // 17pt
    static let bodyMedium = Font.subheadline                         // 15pt
    static let bodySmall = Font.caption                              // 13pt
    static let buttonText = Font.body.weight(.medium)                // 17pt
    static let overline = Font.subheadline.bold()                    // 11pt
}
```

---

## 9. Android reference implementation (архивный нативный трек `src/mobile`, reference-only)

```kotlin
// MARK: - Colors

@JvmField
val Primary = Color(0xFF1A73E8)
@JvmField
val PrimaryLight = Color(0FFE8F0FE)
@JvmField
val PrimaryDark = Color(0xFF1557B0)

// Semantic — Confidence
@JvmField
val ConfidenceHigh = Color(0xFF22C55E)
@JvmField
val ConfidenceHighBg = Color(0xFFDCFCE7)
@JvmField
val ConfidenceMedium = Color(0xFFEAB308)
@JvmField
val ConfidenceMediumBg = Color(0xFFFEF9C3)
@JvmField
val ConfidenceLow = Color(0xFFEF4444)
@JvmField
val ConfidenceLowBg = Color(0xFFFEE2E2)

// Semantic — Warning
@JvmField
val Warning = Color(0xFFF59E0B)
@JvmField
val WarningText = Color(0xFF92400E)

// Text
@JvmField
val TextPrimary = Color(0xFF202124)
@JvmField
val TextSecondary = Color(0xFF5F6368)
@JvmField
val TextHint = Color(0xFF9AA0A6)

// Background
@JvmField
val BackgroundPrimary = Color(0xFFFFFFFF)
@JvmField
val BackgroundSecondary = Color(0xFFF8F9FA)
@JvmField
val BackgroundTertiary = Color(0xFFF1F3F4)

// Border
@JvmField
val BorderPrimary = Color(0xFFDADCE0)
@JvmField
val BorderFocus = Color(0xFF1A73E8)
@JvmField
val BorderError = Color(0xFFD32F2F)

// MARK: - Spacing

object AKSpacing {
    const val Xs = 4f
    const val Sm = 8f
    const val Md = 16f
    const val Lg = 24f
    const val Xl = 32f
    const val `2Xl` = 48f
    const val `3Xl` = 64f
}

// MARK: - Radius

object AKRadius {
    const val Sm = 4f
    const val Md = 8f
    const val Lg = 12f
    const val Xl = 16f
}

// MARK: - Typography

val AKTypography.HeadingLarge = TextStyle(
    fontFamily = FontFamily.Default,
    fontSize = 32.sp,
    fontWeight = FontWeight.Medium,
    lineHeight = 40.sp
)

val AKTypography.HeadingMedium = TextStyle(
    fontSize = 24.sp,
    fontWeight = FontWeight.Medium
)

val AKTypography.HeadingSmall = TextStyle(
    fontSize = 20.sp,
    fontWeight = FontWeight.Medium
)

val AKTypography.BodyLarge = TextStyle(
    fontSize = 16.sp,
    lineHeight = 24.sp
)

val AKTypography.BodyMedium = TextStyle(
    fontSize = 14.sp,
    lineHeight = 20.sp
)

val AKTypography.BodySmall = TextStyle(
    fontSize = 12.sp,
    lineHeight = 16.sp
)

val AKTypography.ButtonText = TextStyle(
    fontSize = 16.sp,
    fontWeight = FontWeight.Medium,
    lineHeight = 24.sp
)

val AKTypography.Overline = TextStyle(
    fontSize = 11.sp,
    fontWeight = FontWeight.Medium,
    lineHeight = 16.sp
)
```

---

## 10. CSS Variables (for reference / web)

```css
:root {
  /* Primary */
  --ak-primary: #1A73E8;
  --ak-primary-light: #E8F0FE;
  --ak-primary-dark: #1557B0;
  --ak-on-primary: #FFFFFF;

  /* Secondary */
  --ak-secondary: #5F6368;
  --ak-secondary-light: #F1F3F4;
  --ak-secondary-dark: #3C4043;
  --ak-on-secondary: #FFFFFF;

  /* Confidence */
  --ak-confidence-high: #22C55E;
  --ak-confidence-high-bg: #DCFCE7;
  --ak-confidence-medium: #EAB308;
  --ak-confidence-medium-bg: #FEF9C3;
  --ak-confidence-low: #EF4444;
  --ak-confidence-low-bg: #FEE2E2;
  --ak-on-confidence-high: #FFFFFF;
  --ak-on-confidence-medium: #713F12;
  --ak-on-confidence-low: #FFFFFF;

  /* Warning */
  --ak-warning: #F59E0B;
  --ak-warning-text: #92400E;
  --ak-info: #3B82F6;
  --ak-success: #16A34A;

  /* Text */
  --ak-text-primary: #202124;
  --ak-text-secondary: #5F6368;
  --ak-text-hint: #9AA0A6;
  --ak-text-disabled: #BDC1C6;

  /* Background */
  --ak-bg-primary: #FFFFFF;
  --ak-bg-secondary: #F8F9FA;
  --ak-bg-tertiary: #F1F3F4;
  --ak-bg-overlay: rgba(60, 64, 67, 0.5);

  /* Border */
  --ak-border-primary: #DADCE0;
  --ak-border-focus: #1A73E8;
  --ak-border-error: #D32F2F;

  /* Spacing */
  --ak-spacing-xs: 4px;
  --ak-spacing-sm: 8px;
  --ak-spacing-md: 16px;
  --ak-spacing-lg: 24px;
  --ak-spacing-xl: 32px;
  --ak-spacing-2xl: 48px;
  --ak-spacing-3xl: 64px;

  /* Radius */
  --ak-radius-sm: 4px;
  --ak-radius-md: 8px;
  --ak-radius-lg: 12px;
  --ak-radius-xl: 16px;
  --ak-radius-full: 9999px;

  /* Elevation */
  --ak-elevation-1: 0 1px 2px rgba(0, 0, 0, 0.05);
  --ak-elevation-2: 0 2px 4px rgba(0, 0, 0, 0.08);
  --ak-elevation-3: 0 4px 8px rgba(0, 0, 0, 0.12);
  --ak-elevation-4: 0 8px 16px rgba(0, 0, 0, 0.14);
  --ak-elevation-6: 0 12px 24px rgba(0, 0, 0, 0.16);

  /* Animation */
  --ak-animation-fast: 150ms;
  --ak-animation-normal: 250ms;
  --ak-animation-slow: 400ms;
}
```

---

## 11. Dark Mode Tokens (Post-MVP — planned)

Planned dark mode values for future implementation. Not in MVP scope.

| Token | Dark Value | Rationale |
|-------|-----------|-----------|
| `bg-primary` | `#1E1E1E` | Dark surface |
| `bg-secondary` | `#2C2C2C` | Cards, sections |
| `text-primary` | `#E8EAED` | Light text on dark |
| `text-secondary` | `#9AA0A6` | Subdued text |
| `confidence-high` | `#4ADE80` | Brighter green for dark bg |
| `confidence-medium` | `#FACC15` | Brighter yellow |
| `confidence-low` | `#F87171` | Brighter red |

---

**Status:** ✅ Tokens defined for Light Mode (MVP). Dark Mode tokens planned for Post-MVP.
