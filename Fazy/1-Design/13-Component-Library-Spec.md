# Component Library Specification — АвтоКулибин (Phase 1.3)

**Дата:** 2026-09-29
**Версия:** 1.0.0
**Платформы:** React Native + Expo (единая кодовая база iOS+Android, ADR-014); ниже — эталонные нативные примеры архивного трека `src/mobile` (reference-only)
**Статус:** ✅ Completed

---

## 1. Button Components

### 1.1 Primary Button

```
┌──────────────────────────────────────────┐
│           Подобрать запчасти               │
└──────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Width | Full width (screen edge to edge, 16px padding) |
| Height | 48pt / 48dp |
| Background | `#1A73E8` (primary) |
| Text | White `#FFFFFF`, 16sp/pt, Medium |
| Radius | 8pt/8dp |
| Shadow | `elevation-2` |
| States | Default, Pressed (`#1557B0`), Disabled (`#E8F0FE` + text `#9AA0A6`) |
| Animation | Scale to 0.97 on press (150ms) |

```swift
// iOS native reference (архивный трек, reference-only)
struct AKPrimaryButton: View {
    let title: String
    let isLoading: Bool
    let disabled: Bool
    let action: () -> Void
    
    var body: some View {
        Button(action: action) {
            HStack {
                if isLoading {
                    ProgressView()
                        .progressViewStyle(CircularProgressViewStyle(tint: .white))
                }
                Text(title)
                    .font(AKTypography.buttonText)
                    .foregroundColor(.white)
            }
            .frame(maxWidth: .infinity)
            .frame(height: 48)
            .background(disabled ? Color("E8F0FE") : Color.primary)
            .cornerRadius(8)
        }
        .opacity(disabled ? 0.5 : 1)
        .scaleEffect(isPressed ? 0.97 : 1)
    }
}
```

```kotlin
// Android native reference (архивный трек, reference-only)
@Composable
fun AkPrimaryButton(
    text: String,
    isLoading: Boolean = false,
    enabled: Boolean = true,
    onClick: () -> Unit
) {
    Button(
        onClick = onClick,
        enabled = enabled && !isLoading,
        modifier = Modifier
            .fillMaxWidth()
            .height(48.dp),
        shape = RoundedCornerShape(8.dp),
        colors = ButtonDefaults.buttonColors(
            containerColor = if (enabled) Primary else PrimaryLight,
            contentColor = if (enabled) White else TextHint
        ),
        elevation = ButtonDefaults.buttonElevation(defaultElevation = 2.dp)
    ) {
        if (isLoading) {
            CircularProgressIndicator(
                modifier = Modifier.size(20.dp),
                color = White
            )
            Spacer(Modifier.width(8.dp))
        }
        Text(
            text = text,
            style = AkTypography.ButtonText
        )
    }
}
```

### 1.2 Secondary Button

```
┌──────────────────────────────────────────┐
│         Сохранить подборку                 │
│         (outline style)                   │
└──────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Height | 48pt / 48dp |
| Border | 1.5px, `#1A73E8` |
| Background | Transparent |
| Text | `#1A73E8`, 16sp/pt, Medium |
| Radius | 8pt/8dp |

### 1.3 Ghost / Text Button

```
Отправить повторно через 0:30
```

| Property | Value |
|----------|-------|
| Height | 48pt touch target |
| Text | `#1A73E8`, 14sp/pt, Regular |
| Radius | 4pt/4dp |

### 1.4 Danger Button

```
┌──────────────────────────────────────────┐
│            Удалить автомобиль               │
└──────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Background | `#D32F2F` |
| Text | White |
| Radius | 8pt/8dp |

---

## 2. Badges

### 2.1 Confidence Badge

```
    Высокая
   ┌─────┐
   │  ≥0.8 │
   └─────┘
```

| Property | Value |
|----------|-------|
| Padding | 4pt × 8pt |
| Font | 11sp/pt, Medium, Overline |
| Radius | 9999 (pill) |
| States | High (green+white text), Medium (yellow+brown text), Low (red+white text) |

```swift
struct ConfidenceBadge: View {
    let score: Double
    
    var bgColor: Color {
        switch score {
        case 0.8...: return Color.confidenceHigh
        case 0.6...0.8: return Color.confidenceMedium
        default: return Color.confidenceLow
        }
    }
    
    var textColor: Color {
        score >= 0.6 ? .white : Color("713F12")
    }
    
    var label: String {
        switch score {
        case 0.8...: return "Высокая"
        case 0.6...0.8: return "Средняя"
        default: return "Низкая"
        }
    }
    
    var body: some View {
        Text(label)
            .font(AKTypography.overline)
            .foregroundColor(textColor)
            .padding(.horizontal, 8)
            .padding(.vertical, 4)
            .background(bgColor.opacity(0.15))
            .background(bgColor)
            .cornerRadius(9999)
    }
}
```

### 2.2 Status Badge

| Status | Color | Label |
|--------|-------|-------|
| `pending` | Blue (`#1A73E8`) | "Ожидание" |
| `analyzing` | Yellow (`#EAB308`) | "Анализирую..." |
| `complete` | Green (`#22C55E`) | "Готово" |
| `confirmed` | Blue (`#1A73E8`) | "Подтверждено" |
| `generating` | Yellow (`#EAB308`) | "Генерация..." |
| `ready` | Green (`#22C55E`) | "Готово" |
| `expired` | Red (`#EF4444`) | "Истекла" |
| `active` | Green (`#16A34A`) | "Активна" |
| `revoked` | Red (`#D32F2F`) | "Отозвана" |

---

## 3. Cards

### 3.1 Diagnosis Result Card

```
┌─────────────────────────────────────────────┐
│  🚗                          [· · ·]        │
│                                             │
│  Стук в передних стойках                    │
│                                             │
│  ─────────────────────────────────────      │
│                                             │
│  🔍 Основные причины:                       │
│                                             │
│  ● Стойки стабилизатора         [Высокая]   │
│    Вероятность: 87%                        │
│    Признаки: стук на кочках                │
│                                             │
│  ● Амортизаторы задние            [Средняя] │
│    Вероятность: 64%                        │
│    Признаки: качка, мягкость              │
│                                             │
│  ● Подшипник передн. лев.         [Низкая]  │
│    Вероятность: 31%                        │
│                                             │
│  ─────────────────────────────────────      │
│  ⚠️ Требуется подтверждение на СТО           │
│                                             │
│  [Сохранить] [Запчасти] [Поделиться]        │
└─────────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Padding | 16pt / 16dp |
| Background | `#FFFFFF` |
| Shadow | `elevation-2` |
| Radius | 12pt / 12dp |
| Separator | 0.5px `#DADCE0` |

### 3.2 Car List Card

```
┌─────────────────────────────────────────────┐
│  🚗  Toyota Camry                           │
│     2019 • VIN: JT2...X47                  │
│                                             │
│     [История] [Диагностика]                 │
└─────────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Padding | 12pt × 16pt |
| Background | `#FFFFFF` |
| Shadow | `elevation-1` |
| Radius | 8pt / 8dp |
| Touch Target | Full card (48pt min height) |

### 3.3 Parts Item Card

```
┌─────────────────────────────────────────────┐
│  📦  Стойка стабилизатора 17mm              │
│      OEM: 48710-09Q10                       │
│                                             │
│  ─────────────────────────────────────      │
│  Toyota  |  2 450 ₽  |  В наличии           │
│  LPR     |  1 890 ₽  |  Под заказ (3д)      │
│  LESORT  |  1 650 ₽  |  Под заказ (5д)      │
│                                             │
│  [Показать аналоги (8)]                     │
└─────────────────────────────────────────────┘
```

---

## 4. Input Fields

### 4.1 Text Input

```
┌─────────────────────────────────────────────┐
│  Опишите проблему...                        │
│  Ваш описанный текст...                    │
│  ─────────────────────────────────────      │
└─────────────────────────────────────────────┘
     ↑ focused: blue border, 1A73E8
```

| Property | Value |
|----------|-------|
| Height | 48pt / 48dp (single line), min 120pt (multi-line) |
| Padding | 12pt × 16pt |
| Border | 1px, `#DADCE0` |
| Border Focus | 2px, `#1A73E8` |
| Border Error | 2px, `#D32F2F` |
| Background | `#F8F9FA` |
| Placeholder | `#9AA0A6`, 15sp/pt |
| Text | `#202124`, 17sp/pt |
| Radius | 8pt / 8dp |

### 4.2 Phone Input

```
┌─────────────────────────────────────────────┐
│  +7  (___) ___-__-__                       │
│  ─────────────────────────────────────      │
│  Формат: +7 (999) 123-45-67               │
└─────────────────────────────────────────────┘
```

### 4.3 SMS Code Input

```
┌──┬──┬──┬──┬──┬──┐
│● │● │● │● │● │● │
└──┴──┴──┴──┴──┴──┘
         ↑ 6 digits, auto-advance
```

| Property | Value |
|----------|-------|
| Box size | 40pt × 40dp |
| Gap | 8pt / 8dp |
| Border | 1px, `#DADCE0` |
| Active Box | 2px, `#1A73E8` |
| Text | 20sp/pt, Monospace |
| Autofill | SMS auto-detect (iOS SMSServiceExtension) |

---

## 5. Banner / Alert Components

### 5.1 Warning Banner (US-01-05)

```
┌─────────────────────────────────────────────┐
│  ⚠️  Диагностика требует подтверждения на СТО │
│      Для точной диагностики обратитесь       │
│      в специализированный сервис             │
│                           [✕]               │
└─────────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Background | `#FEF9C3` (confidence-medium-bg) |
| Border Left | 4px, `#F59E0B` (warning) |
| Text | `#92400E` (warning-text), 15sp/pt |
| Icon | Warning triangle, 20pt |
| Min Height | 72pt |
| Dismiss | Yes (x button top-right) |
| Persistence | User dismissible, per diagnosis |

### 5.2 Info Banner

```
┌─────────────────────────────────────────────┐
│  ℹ️  AI отвечает в демо-режиме              │
│      Точность ответов может отличаться от    │
│      реальной системы                       │
└─────────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Background | `#E8F0FE` |
| Text | `#1A73E8` |
| Icon | Info circle |

### 5.3 Error Banner

```
┌─────────────────────────────────────────────┐
│  ✕  Не удалось отправить SMS.                │
│      Попробуйте позже или используйте       │
│      email-авторизацию                       │
└─────────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Background | `#FEE2E2` |
| Text | `#991B1B` |
| Border Left | 4px, `#EF4444` |

---

## 6. Loading States

### 6.1 Spinner / Circular Progress

```
        ╭───╮
       ╭ ╭───╮ ╭
      │ │ ● ● │ │
       ╰ ╰───╯ ╰
        ╰───╯
```

| Property | Value |
|----------|-------|
| Size | 24pt / 24dp (inline), 48pt / 48dp (fullscreen) |
| Color | `#1A73E8` (primary) |
| Stroke Width | 2.5pt / 2.5dp |
| Animation | 1 rotation = 1s linear |
| Usage | AI processing, tech card generation, auth |

### 6.2 Skeleton Loading

```
════════════════════════════════════════════
▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓
  ▓▓▓▓▓▓▓▓                    ▓▓▓▓▓▓▓▓▓▓▓▓▓
  ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓
  ▓▓▓▓▓▓
        ████████████████████████████
       ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒
        ████████████████████████████
       ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒
```

| Property | Value |
|----------|-------|
| Background | `#F1F3F4` (bg-tertiary) |
| Shimmer | `#E8EAED` → `#F8F9FA` → `#E8EAED` |
| Animation | 1.5s slide left→right |
| Border Radius | 8pt / 8dp (matches card) |
| Border Radius | 4pt / 4dp (matches text) |

### 6.3 Progress Steps

```
[✓] [✓] [●] [ ]
 Auth   Car  AI   Result
```

| Property | Value |
|----------|-------|
| Step dot | 24pt / 24dp |
| Completed | Green circle + checkmark |
| Active | Blue circle + spinner |
| Pending | Grey circle, `#DADCE0` |
| Connector | 2px line, `#DADCE0` |

---

## 7. Navigation Components

### 7.1 Bottom Navigation Bar

```
┌─────┬─────┬─────┬─────┬─────┐
│ 🏥  │ 📦  │ 🚗  │ 📋  │ 👤  │
│Диаг.│Запч.│ Авто│Техк.│Проф.│
└─────┴─────┴─────┴─────┴─────┘
 ↑ active = 1A73E8, inactive = 5F6368
```

| Property | Value |
|----------|-------|
| Height | 49pt / 56dp (iOS safe area) |
| Background | `#FFFFFF` |
| Border Top | 0.5px, `#DADCE0` |
| Active Icon | `#1A73E8`, 24pt |
| Inactive Icon | `#5F6368`, 24pt |
| Active Label | `#1A73E8`, 11sp/pt, Medium |
| Inactive Label | `#5F6368`, 11sp/pt, Regular |
| Shadow | `elevation-3` (iOS), `elevation-4` (Android) |

### 7.2 Navigation Bar

```
┌─────────────────────────────────────────────┐
│  ←  Диагностика                           │
└─────────────────────────────────────────────┘
  ↑ Back button (left) | Title (center) | Actions (right)
```

| Property | Value |
|----------|-------|
| Height | 44pt / 56dp |
| Background | `#FFFFFF` |
| Title | 17sp/pt, Bold |
| Back text | 17sp/pt, Primary |

### 7.3 Tab Bar (in-screen)

```
┌─────────────┬─────────────┐
│  Основные   │  Анализы    │
└─────────────┴─────────────┘
  ↑ Active = underline + primary color
```

---

## 8. Chat / Message Components

### 8.1 AI Message Bubble

```
┌─────────────────────────────────────────────┐
│  🔧  AI-ассистент                           │
│                                             │
│  Судя по описанию, наиболее вероятна         │
│  проблема со стойками стабилизатора.       │
│  Рекомендую проверить в таком порядке:       │
│                                             │
│  1. Стойки стабилизатора...                 │
│  2. Амортизаторы...                         │
│  3. Подшипники...                           │
│                                             │
│  Диагностика завершена.                      │
│  ✓ 1 причина с высокой уверенностью         │
└─────────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Background | `#F8F9FA` |
| Max Width | 85% screen width |
| Padding | 12pt × 16pt |
| Radius | 12pt / 12dp (top-left rounded for bot) |
| Avatar | 32pt × 32pt, wrench icon |

### 8.2 User Message Bubble

```
                ┌─────────────────────────────┐
                │ Стучит в передних стойках   │
                │ при проезде кочек           │
                └─────────────────────────────┘
                              ↑ right-aligned
```

| Property | Value |
|----------|-------|
| Background | `#1A73E8` (primary) |
| Text | White |
| Max Width | 85% screen width |
| Radius | 12pt / 12dp (top-right rounded) |

### 8.3 Clarifying Question

```
┌─────────────────────────────────────────────┐
│  🔧  AI-ассистент                           │
│                                             │
│  Подскажите, стук слышен:                   │
│                                             │
│  [Только на кочках]                          │
│  [При торможении]                            │
│  [На прямой тоже]                            │
│  [Другое...]                                │
│                                             │
│  Раунд 2/3                                  │
└─────────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Options | Pill buttons, tappable |
| Round counter | 13sp/pt, secondary text |
| Max rounds | 3 |

---

## 9. Empty States

### 9.1 Empty Car List

```
┌─────────────────────────────────────────────┐
│                                             │
│              🚗                             │
│                                             │
│       У вас пока нет автомобилей            │
│                                             │
│       Добавьте первый автомобиль,           │
│       чтобы начать диагностику             │
│                                             │
│       ┌─────────────────────────────┐       │
│       │     + Добавить автомобиль    │       │
│       └─────────────────────────────┘       │
│                                             │
└─────────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Icon | 64pt, `#E8F0FE` background |
| Title | 20sp/pt, Medium |
| Description | 15sp/pt, secondary |
| CTA | Primary button |
| Vertical center | ~40% from top |

### 9.2 Empty Diagnosis History

```
┌─────────────────────────────────────────────┐
│                                             │
│              🔍                             │
│                                             │
│       История诊断озов пуста                  │
│                                             │
│       Пройдите диагностику,                │
│       чтобы увидеть результаты здесь        │
│                                             │
└─────────────────────────────────────────────┘
```

---

## 10. Error States

### 10.1 Network Error

```
┌─────────────────────────────────────────────┐
│                                             │
│              📡                             │
│                                             │
│       Нет подключения к интернету           │
│                                             │
│       Проверьте соединение и попробуйте     │
│       снова                                 │
│                                             │
│       ┌─────────────────────────────┐       │
│       │      Попробовать снова       │       │
│       └─────────────────────────────┘       │
│                                             │
└─────────────────────────────────────────────┘
```

### 10.2 API Error (Toast)

```
┌─────────────────────────────┐
│  ✕  Слишком много запросов, │
│      подождите 2:30         │
└─────────────────────────────┘
  ↑ bottom-centered, 250ms slide up, auto-dismiss 4s
```

| Property | Value |
|----------|-------|
| Background | `#202124` (text-primary) |
| Text | White, 14sp/pt |
| Radius | 8pt |
| Padding | 12pt × 16pt |
| Duration | 4s, dismissible |
| Animation | Slide up 250ms, slide down 250ms |

### 10.3 Rate Limit Countdown

```
    [Отправить код] — disabled
    Отправить повторно через 0:25
```

| Property | Value |
|----------|-------|
| Button | Disabled state |
| Countdown text | 13sp/pt, secondary text |
| Update | Every second |

---

## 11. Modal / Bottom Sheet

### 11.1 Share Tech Card

```
┌─────────────────────────────────────────────┐
│                         [✕]                 │
│  Поделить техкарту                           │
│                                             │
│  ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐           │
│  │ 📱  │ │ 📧  │ │ 💬  │ │ 🔗  │           │
│  │Telegram│Email │WhatsApp │Link │           │
│  └─────┘ └─────┘ └─────┘ └─────┘           │
│                                             │
└─────────────────────────────────────────────┘
         ▄▄▄▄▄▄▄▄▄▄▄                          ← drag handle
```

| Property | Value |
|----------|-------|
| Height | ~60% screen |
| Radius | 16pt (top corners) |
| Background | `#FFFFFF` |
| Overlay | `rgba(60, 64, 67, 0.5)` |
| Animation | Slide up 400ms spring |

### 11.2 Confirmation Dialog

```
┌─────────────────────────────────────────────┐
│  ⚠️                                         │
│  Удалить автомобиль?                        │
│                                             │
│  Вся история диагностики будет потеряна     │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │         Отмена                       │    │
│  └─────────────────────────────────────┘    │
│  ┌─────────────────────────────────────┐    │
│  │      Удалить                        │    │
│  └─────────────────────────────────────┘    │
└─────────────────────────────────────────────┘
```

---

## 12. Table / Row Components

### 12.1 Settings Row

```
┌─────────────────────────────────────────────┐
│  Биометрия                       [●───○]    │
├─────────────────────────────────────────────┤
│  Уведомления                     [●───○]    │
├─────────────────────────────────────────────┤
│  Версия приложения                 1.0.0    │
└─────────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Height | 48pt / 56dp |
| Padding | 16pt left, 16pt right |
| Icon | 20pt left |
| Title | 17sp/pt, primary |
| Right element | Toggle / value / chevron |
| Separator | 0.5px, `#DADCE0` (no last row) |

### 12.2 Toggle Switch

| State | Color | Position |
|-------|-------|----------|
| On | `#1A73E8` | Right |
| Off | `#DADCE0` | Left |
| Width | 51pt / 48dp |
| Height | 31pt / 28dp |

### 12.3 Pagination Control

```
┌─────────────────────────────────────────────┐
│         <  1  2  3  ...  12  >               │
│       ↑ active = primary, dots = secondary  │
└─────────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Mode | Infinite scroll (preferred) OR page buttons |
| Page size | 20 items (API default) |
| Max page | 100 (API limit) |
| Loader | Skeleton cards during fetch |

---

## 13. Image / Avatar

### 13.1 Car Thumbnail

```
┌─────────────────────────────┐
│                             │
│      🚗 (placeholder)       │
│                             │
└─────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Aspect Ratio | 16:9 |
| Height | 120pt / 120dp (list), 200pt / 200dp (detail) |
| Placeholder | Car icon on `#F1F3F4` |
| Radius | 8pt / 8dp |

---

## 14. Accessibility Requirements

### Touch Targets (minimum)

| Platform | Min Touch Target |
|----------|-----------------|
| iOS | 44pt × 44pt (Apple HIG) |
| Android | 48dp × 48dp (Material Design) |
| **Our standard** | **48pt / 48dp** |

### Contrast Ratios

| Pair | Ratio | WCAG AA |
|------|-------|---------|
| `#202124` on `#FFFFFF` | 16.1:1 | AAA ✓ |
| `#5F6368` on `#FFFFFF` | 5.9:1 | AA ✓ |
| `#1A73E8` on `#FFFFFF` | 4.5:1 | AA ✓ |
| `#FFFFFF` on `#1A73E8` | 4.5:1 | AA ✓ |
| `#713F12` on `#EAB308` | 4.6:1 | AA ✓ |

### Dynamic Type / Font Scaling

- Support up to 200% scaling (iOS) / Large font (Android)
- All text must remain readable at 200% scale
- Layout should not break at 200% — vertical scrolling should handle overflow

---

## 15. Component Usage by Screen

| Screen | Components Used |
|--------|----------------|
| 1. Phone Input | NavigationBar, TextInput, PrimaryButton, InfoBanner, Timer |
| 2. SMS Code | NavigationBar, SMSCodeInput, SecondaryButton, Timer, GhostButton |
| 3. Add Car (Catalog) | NavigationBar, SearchBar, CarCard, PrimaryButton |
| 4. Add Car (Manual) | NavigationBar, TextInputs ×4, PrimaryButton |
| 5. My Cars | NavBar(Home), CarCard List, EmptyState, FAB/Add |
| 6. Describe Problem | NavBar, TextArea, PrimaryButton, AI Processing Spinner |
| 7. Clarifying Questions | NavBar, AIBubble, OptionPills, RoundCounter |
| 8. Diagnosis Result | NavBar, ResultCard, ConfidenceBadges, WarningBanner, ActionButtons |
| 9. Diagnosis History | NavBar, DiagnosisCard List, Pagination, EmptyState |
| 10. Parts Search | NavBar, SearchBar, PartsCard, SaveCollectionButton |
| 11. Saved Collections | NavBar, CollectionCard, EmptyState |
| 12. TechCard Generate | NavBar, ProgressSpinner, SuccessState, DownloadButton, ShareSheet |
| 13. TechCard History | NavBar, TechCardCard, ExpiredState, EmptyState |
| 14. Billing/Payment | NavBar, PaymentMethodCards, AmountDisplay, PrimaryButton |
| 15. Profile | NavBar, SettingsRow List, Avatar, DangerButton |

---

**Status:** ✅ Component library defined for MVP (Light Mode). All 15 screens covered.
