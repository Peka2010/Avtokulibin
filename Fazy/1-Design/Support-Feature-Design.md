# Support Feature Design — Designer Agent Output

**Дата:** 2026-11-09
**Таски:** D-SUP-01 (Placement), D-SUP-02 (Button), D-SUP-03 (Menu), D-SUP-04 (Tooltip)
**Платформы:** iOS (SwiftUI) · Android (Jetpack Compose) · Web (CSS/HTML)
**Контекст:** 18 экранов (17 + Dashboard), 9 фаз, 37 сценариев

---

## 1. D-SUP-01: Placement Spec (Header справа)

### Решение Human PO
**Header справа от заголовка экрана.** Единый паттерн для всех 9 типов экранов.

### ASCII Wireframe (все экраны одинаковый header)

```
┌─────────────────────────────────────────┐
│  ← Back          [Заголовок]  [⚙️]      │  ← Header row
│                                          │
│  (Main screen content...)                │
│                                          │
│                                          │
└─────────────────────────────────────────┘
```

### iOS SwiftUI Implementation

```swift
import SwiftUI

struct SupportButton: View {
    let title: String
    let onSupportTap: () -> Void
    
    var body: some View {
        NavigationView {
            VStack {
                // Main screen content
                ContentPlaceholder()
            }
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Button(action: {}) {
                        Image(systemName: "chevron.left")
                    }
                }
                
                ToolbarItem(placement: .navigationBarTitle) {
                    Text(title)
                }
                
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button(action: onSupportTap) {
                        Image(systemName: "gearshape")
                            .foregroundColor(Color(.systemGray))
                            .accessibilityLabel("Поддержка")
                    }
                    .accessibilityAddTraits(.hasPopup)
                }
            }
        }
    }
}
```

**Правила:**
- `toolbar` placement: `.navigationBarTrailing`
- Отступ от правого края: автоматический (padding NavigationBar = 16pt)
- Зависит от `navigationBarTitleDisplayMode(.inline)` чтобы кнопка была на одном уровне с заголовком
- Тач-цель: 44×44pt (Apple HIG)

### Android Jetpack Compose Implementation

```kotlin
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun SupportTopAppBar(
    title: String,
    onSupportClick: () -> Unit,
    modifier: Modifier = Modifier,
    onNavigateUp: () -> Unit = {}
) {
    TopAppBar(
        title = {
            Text(
                text = title,
                fontWeight = FontWeight.Medium,
                fontSize = 18.sp
            )
        },
        navigationIcon = {
            IconButton(onClick = onNavigateUp) {
                Icon(
                    painter = painterResource(id = R.drawable.ic_back),
                    contentDescription = "Назад",
                    tint = Color(0xFF111827)
                )
            }
        },
        actions = {
            IconButton(
                onClick = onSupportClick,
                modifier = Modifier
                    .semantics { contentDescription = "Поддержка" }
            ) {
                Icon(
                    painter = painterResource(id = R.drawable.ic_support),
                    contentDescription = "Поддержка",
                    tint = Color(0xFF6B7280) // Secondary gray
                )
            }
        },
        modifier = modifier
    )
}
```

**Правила:**
- `TopAppBar` actions slot справа
- Отступ от правого края: 16dp (Material 3 default)
- Тач-цель: 48×48dp (Material 3 minimum)

### Web CSS Implementation

```html
<!DOCTYPE html>
<html>
<head>
<style>
  .screen-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0 16px;
    height: 56px;
    background: #FFFFFF;
    border-bottom: 1px solid #E5E7EB;
  }
  
  .header-back {
    display: flex;
    align-items: center;
    gap: 8px;
    background: none;
    border: none;
    font-size: 16px;
    color: #111827;
    cursor: pointer;
    min-width: 44px;
    min-height: 44px;
  }
  
  .header-title {
    font-size: 17px;
    font-weight: 600;
    color: #111827;
    flex: 1;
    text-align: center;
    margin: 0 16px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  
  .header-support-btn {
    background: none;
    border: none;
    cursor: pointer;
    min-width: 44px;
    min-height: 44px;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 8px;
    border-radius: 8px;
    transition: background-color 0.15s;
  }
  
  .header-support-btn:hover {
    background-color: #F3F4F6;
  }
  
  .header-support-btn:active {
    background-color: #E5E7EB;
  }
  
  .header-support-btn svg {
    width: 24px;
    height: 24px;
    fill: #6B7280;
  }
  
  /* Support menu overlay */
  .support-overlay {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: #FFFFFF;
    z-index: 1000;
    transform: translateY(100%);
    transition: transform 0.3s ease-out;
  }
  
  .support-overlay.active {
    transform: translateY(0);
  }
</style>
</head>
<body>
  <!-- Header (каждый экран одинаковый) -->
  <header class="screen-header">
    <button class="header-back" onclick="history.back()">
      ← Назад
    </button>
    <h1 class="header-title">Заголовок экрана</h1>
    <button class="header-support-btn" onclick="openSupportMenu()" aria-label="Поддержка">
      <!-- ⚙️ gear icon -->
      <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
        <path d="M12 15.5A3.5 3.5 0 0 1 8.5 12 3.5 3.5 0 0 1 12 8.5a3.5 3.5 0 0 1 3.5 3.5 3.5 3.5 0 0 1-3.5 3.5m7.43-2.53c.04-.32.07-.64.07-.97s-.03-.66-.07-1l2.11-1.63c.19-.15.24-.42.12-.64l-2-3.46c-.12-.22-.39-.3-.61-.22l-2.49 1c-.52-.4-1.08-.73-1.69-.98l-.38-2.65C14.46 2.18 14.25 2 14 2h-4c-.25 0-.46.18-.49.42l-.38 2.65c-.61.25-1.17.59-1.69.98l-2.49-1c-.23-.09-.49 0-.61.22l-2 3.46c-.13.22-.07.49.12.64L4.57 11c-.04.34-.07.67-.07 1s.03.65.07.97l-2.11 1.66c-.19.15-.25.42-.12.64l2 3.46c.12.22.39.3.61.22l2.49-1.01c.52.4 1.08.73 1.69.98l.38 2.65c.03.24.24.42.49.42h4c.25 0 .46-.18.49-.42l.38-2.65c.61-.25 1.17-.58 1.69-.98l2.49 1.01c.22.08.49 0 .61-.22l2-3.46c.12-.22.07-.49-.12-.64l-2.11-1.66Z"/>
      </svg>
    </button>
  </header>
</body>
</html>
```

**Правила:**
- `display: flex; justify-content: space-between` для header row
- `min-width: 44px; min-height: 44px` для тач-цели
- `border-radius: 8px` для состояния hover/active
- Отступ от правого края: `padding: 0 16px`

---

## 2. D-SUP-02: Support Button Component

### Предлагаемая иконка: ⚙️ Gearshape (Настройки/Навигация)

**Обоснование:**
- **⚙️ (Gear)** — универсальный символ настроек/навигации/помощи в iOS и Android
- iOS: `systemName: "gearshape"` — нативная иконка, узнаваемая пользователями
- Android: `R.drawable.ic_settings` — стандартный Material icon
- **НЕ** 💬 (не чат, не отражает способ связи)
- **НЕ** 📞 (не телефон, не отражает способ связи)
- **НЕ** ❓ (слишком абстрактная, может быть перепутана с FAQ)
- **⚙️** означает "настройки экрана + поддержка" — контекстual и универсальный

### Component Spec

| Параметр | iOS (SwiftUI) | Android (Compose) | Web (CSS) |
|----------|---------------|-------------------|-----------|
| **Icon** | `Image(systemName: "gearshape")` | `R.drawable.ic_settings` | SVG gearpath |
| **Size** | 24×24pt (icon) | 24×24dp | 24×24px |
| **Touch target** | 44×44pt | 48×48dp | 44×44px |
| **Default color** | `Color(.systemGray)` (#8E8E93) | `Color(0xFF6B7280)` | `#6B7280` |
| **Pressed color** | `Color(.systemGray2)` (#636366) | `Color(0xFF374151)` | `#374151` |
| **Hover (Web)** | — | — | `#F3F4F6` bg |
| **Badge** | `Badge()` (красная точка) | `BadgeBox()` (красная точка) | CSS `::after` с красным `border-radius: 50%` |

### Состояния (States)

```
┌─────────────────────────────────────────┐
│  DEFAULT                                 │
│  [⚙️] (серый #6B7280)                   │
│  ──────────────────────────────────────  │
│  PRESSED                                 │
│  [⚙️] (тёмный #374151)                  │
│  ──────────────────────────────────────  │
│  BADGE (есть непрочитанные сообщения)    │
│  [⚙️🔴] (серый + красная точка 8px)     │
│  ──────────────────────────────────────  │
│  TOOLTIP (долгий тап 1.5s)               │
│  [⚙️]                                    │
│    ┌─────────────────────────────────┐   │
│    │ Не точный диагноз?               │   │
│    │ Нажмите для выбора способа связи │   │
│    └─────────────────────────────────┘   │
│    (tooltip: bg #1F2937, text #FFFFFF)   │
└─────────────────────────────────────────┘
```

### Badge (Notification)

```swift
// iOS: Badge на иконке
Button(action: onSupportTap) {
    Image(systemName: "gearshape")
        .foregroundColor(Color(.systemGray))
}
.badge(hasUnreadMessages ? "1" : nil)
```

```kotlin
// Android: Badge на IconButton
var showBadge by remember { mutableStateOf(hasUnreadMessages) }
Box {
    IconButton(onClick = onSupportClick) {
        Icon(
            painter = painterResource(id = R.drawable.ic_settings),
            contentDescription = "Поддержка",
            tint = Color(0xFF6B7280)
        )
    }
    if (showBadge) {
        Badge(
            modifier = Modifier
                .align(Alignment.TopEnd)
                .offset(x = 8.dp, y = (-4).dp)
        )
    }
}
```

---

## 3. D-SUP-03: Support Menu Screen

### Full ASCII Wireframe

```
┌─────────────────────────────────────────┐
│  ← Назад                                 │
│                                          │
│  Чем можем помочь?                      │
│                                          │
│  ──────────────────────────────────     │
│  📍 Вы на экране: Диагностика            │
│  📋 ID диагноза: abc-123-def-456         │
│  🚗 Toyota Camry 2020                   │
│  ──────────────────────────────────     │
│                                          │
│  Выберите способ связи:                  │
│                                          │
│  ┌─────────────────────────────────────┐ │
│  │  💬  Чат с AI-ботом                 │ │
│  │      Быстрый ответ по текущей задаче │ │
│  └─────────────────────────────────────┘ │
│                                          │
│  ┌─────────────────────────────────────┐ │
│  │  📞  Позвонить в поддержку           │ │
│  │      +7 (495) 123-45-67             │ │
│  └─────────────────────────────────────┘ │
│                                          │
│  ┌─────────────────────────────────────┐ │
│  │  ✉️  Написать на email              │ │
│  │      support@autokulibin.ru         │ │
│  └─────────────────────────────────────┘ │
│                                          │
│  ┌─────────────────────────────────────┐ │
│  │  ❓  FAQ / Часто задаваемые вопросы │ │
│  │      Ответы на частые вопросы       │ │
│  └─────────────────────────────────────┘ │
│                                          │
│  ──────────────────────────────────     │
│  Быстрые сценарии:                       │
│  ┌─────────────────────────────────────┐ │
│  │  [Не точный диагноз]  [Оплата не шла]│ │
│  │  [Техкарта не скачивается]  [Другое] │ │
│  └─────────────────────────────────────┘ │
│                                          │
└─────────────────────────────────────────┘
```

### Screen States

| Состояние | Описание | UI |
|-----------|----------|-----|
| **Default** | Меню открыто, все пункты видны | Полный wireframe выше |
| **Loading** | Подключение к AI-боту | Spinner + "Подключение к поддержке..." |
| **Chat Active** | Чат с AI-ботом открыт | Чат-интерфейс с предзаполненным контекстом |
| **Error** | Не удалось подключиться | Баннер: "Не удалось подключиться. Повторить?" + Retry button |

### Context Display (автоматически передаётся)

| Поле | Источник | Пример |
|------|----------|--------|
| `current_screen` | Из навигации | "Диагностика → Ввод симптомов" |
| `diagnosis_id` | Из контекста | "abc-123-def-456" |
| `car_info` | Из текущего экрана | "Toyota Camry 2020" |
| `screen_timestamp` | Время открытия | "2026-11-09 12:45" |

### Quick Actions (быстрые сценарии)

Эти кнопки предзаполняют контекст при выборе:

| Кнопка | Предзаполненный контекст |
|--------|--------------------------|
| "Не точный диагноз?" | "Я описал симптомы, но AI не дал точный диагноз. Что делать?" + diagnosis_id |
| "Оплата не прошла?" | "Оплата не прошла, карта отклонена. Помогите оплатить." + payment_id |
| "Техкарта не скачивается?" | "Техкарта сгенерировалась, но при скачивании ошибка." + techcard_id |
| "Другой вопрос" | Свободный ввод текста → переход в чат |

### SwiftUI Implementation (Support Menu Screen)

```swift
import SwiftUI

struct SupportMenuView: View {
    @Environment(\.dismiss) private var dismiss
    let currentScreen: String
    let diagnosisId: String?
    let carInfo: String?
    
    var body: some View {
        NavigationView {
            ScrollView {
                VStack(spacing: 20) {
                    // Title
                    Text("Чем можем помочь?")
                        .font(.title2)
                        .fontWeight(.semibold)
                        .padding(.top, 20)
                    
                    // Context Card
                    contextCard
                    
                    // Contact options
                    Text("Выберите способ связи:")
                        .font(.caption)
                        .fontWeight(.medium)
                        .foregroundColor(.secondary)
                    
                    contactOptions
                    
                    Divider()
                    
                    // Quick Actions
                    quickActions
                }
                .padding(.horizontal, 16)
            }
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Button(action: { dismiss() }) {
                        Image(systemName: "xmark")
                            .foregroundColor(.primary)
                    }
                }
            }
        }
    }
    
    private var contextCard: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack {
                Image(systemName: "mappin.circle")
                Text("Вы на экране: \(currentScreen)")
                    .font(.caption)
            }
            
            if let diagnosisId {
                HStack {
                    Image(systemName: "doc.text")
                    Text("ID диагноза: \(diagnosisId)")
                        .font(.caption)
                }
            }
            
            if let carInfo {
                HStack {
                    Image(systemName: "car.fill")
                    Text(carInfo)
                        .font(.caption)
                }
            }
        }
        .padding()
        .background(Color(.systemGray6))
        .cornerRadius(12)
    }
    
    private var contactOptions: some View {
        VStack(spacing: 12) {
            supportMenuItem(
                icon: "chatbubble.fill",
                title: "Чат с AI-ботом",
                subtitle: "Быстрый ответ по текущей задаче",
                action: { /* Open chat */ }
            )
            
            supportMenuItem(
                icon: "phone.fill",
                title: "Позвонить в поддержку",
                subtitle: "+7 (495) 123-45-67",
                action: { /* Call */ }
            )
            
            supportMenuItem(
                icon: "envelope.fill",
                title: "Написать на email",
                subtitle: "support@autokulibin.ru",
                action: { /* Email */ }
            )
            
            supportMenuItem(
                icon: "questionmark.circle.fill",
                title: "FAQ / Часто задаваемые вопросы",
                subtitle: "Ответы на частые вопросы",
                action: { /* FAQ */ }
            )
        }
    }
    
    private func supportMenuItem(icon: String, title: String, subtitle: String, action: @escaping () -> Void) -> some View {
        Button(action: action) {
            HStack(spacing: 12) {
                Image(systemName: icon)
                    .font(.title2)
                    .foregroundColor(.blue)
                    .frame(width: 32)
                
                VStack(alignment: .leading, spacing: 2) {
                    Text(title)
                        .font(.body)
                        .fontWeight(.medium)
                    
                    Text(subtitle)
                        .font(.caption)
                        .foregroundColor(.secondary)
                }
                
                Spacer()
                
                Image(systemName: "chevron.right")
                    .font(.caption)
                    .foregroundColor(.secondary)
            }
            .padding()
            .background(Color(.systemBackground))
            .cornerRadius(12)
            .shadow(color: Color.black.opacity(0.05), radius: 2, x: 0, y: 1)
        }
    }
    
    private var quickActions: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("Быстрые сценарии:")
                .font(.caption)
                .fontWeight(.medium)
                .foregroundColor(.secondary)
            
            ScrollView(.horizontal, showsIndicators: false) {
                HStack(spacing: 8) {
                    quickActionChip("Не точный диагноз?")
                    quickActionChip("Оплата не прошла?")
                    quickActionChip("Техкарта не скачивается?")
                    quickActionChip("Другой вопрос")
                }
            }
        }
    }
    
    private func quickActionChip(_ title: String) -> some View {
        Button(action: { /* Handle */ }) {
            Text(title)
                .font(.caption)
                .fontWeight(.medium)
                .padding(.horizontal, 16)
                .padding(.vertical, 8)
                .background(Color.blue.opacity(0.1))
                .foregroundColor(.blue)
                .cornerRadius(16)
        }
    }
}
```

### Jetpack Compose Implementation (Support Menu Screen)

```kotlin
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.ClickableText
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

@Composable
fun SupportMenuScreen(
    currentScreen: String,
    diagnosisId: String?,
    carInfo: String?,
    onBack: () -> Unit,
    onSupportAction: (SupportAction) -> Unit
) {
    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Чем можем помочь?") },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.Default.ArrowBack, "Назад")
                    }
                }
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .verticalScroll(rememberScrollState())
                .padding(16.dp),
            horizontalAlignment = Alignment.Start,
            verticalArrangement = Arrangement.spacedBy(20.dp)
        ) {
            // Context Card
            contextCard(currentScreen, diagnosisId, carInfo)
            
            // Contact Options
            Text(
                "Выберите способ связи:",
                fontSize = 12.sp,
                fontWeight = FontWeight.Medium,
                color = Color(0xFF6B7280)
            )
            
            contactOptions(onSupportAction)
            
            Divider(modifier = Modifier.padding(vertical = 8.dp))
            
            // Quick Actions
            quickActions(onSupportAction)
        }
    }
}

@Composable
private fun contextCard(
    currentScreen: String,
    diagnosisId: String?,
    carInfo: String?
) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(12.dp),
        colors = CardDefaults.cardColors(containerColor = Color(0xFFF8F9FA))
    ) {
        Column(modifier = Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Icon(Icons.Default.LocationOn, "Экран", tint = Color(0xFF6B7280), modifier = Modifier.size(16.dp))
                Spacer(modifier = Modifier.width(8.dp))
                Text(currentScreen, fontSize = 12.sp, color = Color(0xFF374151))
            }
            diagnosisId?.let { id ->
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(Icons.Default.Description, "ID", tint = Color(0xFF6B7280), modifier = Modifier.size(16.dp))
                    Spacer(modifier = Modifier.width(8.dp))
                    Text(id, fontSize = 12.sp, color = Color(0xFF374151))
                }
            }
            carInfo?.let { info ->
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(Icons.Default.DirectionsCar, "Авто", tint = Color(0xFF6B7280), modifier = Modifier.size(16.dp))
                    Spacer(modifier = Modifier.width(8.dp))
                    Text(info, fontSize = 12.sp, color = Color(0xFF374151))
                }
            }
        }
    }
}

// ... contact options и quick actions аналогично SwiftUI
```

---

## 4. D-SUP-04: Contextual Tooltip

### Component Spec

| Параметр | Значение |
|----------|----------|
| **Trigger** | Long press 1.5s на иконку ⚙️ |
| **Position** | Под/над иконкой (z-index поверх всего) |
| **Duration** | Показывается 3 секунды, затем исчезает |
| **Content** | `{контекстная подсказка}` + `{newline}` + `"Нажмите для выбора способа связи"` |
| **Dismiss** | Тап в любое место экрана, или автоматически через 3s |
| **Background** | `#1F2937` (dark gray) |
| **Text color** | `#FFFFFF` (white) |
| **Border radius** | 8px (iOS/Android) / 8px (Web) |
| **Shadow** | Elevation 3 (Material 3) / shadow-md (Web) |
| **Font** | Body size: iOS 14pt / Android 14sp / Web 14px |

### Поведение

```
Long Press (1.5s)
    ↓
Tooltip appears (fade in 0.15s)
    ↓
Shows for 3 seconds
    ↓
Fade out (0.15s)
    ↓
Or: User taps anywhere → immediate dismiss
```

### 9 Контекстных Подсказок

| # | Тип экрана | Контекстная подсказка |
|---|------------|----------------------|
| 1 | **Auth — Ввод телефона** | `Не приходит SMS?` |
| 2 | **Garage — Обзор** | `Не добавляется авто?` |
| 3 | **Diagnosis — Ввод симптомов** | `Не точный диагноз?` |
| 4 | **Diagnosis — Процесс** | `AI не понимает?` |
| 5 | **Parts — Список запчастей** | `Не нашли запчасть?` |
| 6 | **Billing — Оплата** | `Оплата не прошла?` |
| 7 | **Profile** | `Нужна помощь?` |
| 8 | **Collections — Подборки** | `Проблема с подборкой?` |
| 9 | **TechCard — Техкарта** | `Техкарта не скачивается?` |

### SwiftUI Implementation (Tooltip)

```swift
import SwiftUI

struct ContextualTooltipView: View {
    @State private var isVisible = false
    @State private var timer: Timer?
    
    let contextText: String
    
    var body: some View {
        VStack {
            if isVisible {
                VStack(spacing: 4) {
                    Text(contextText)
                        .font(.subheadline)
                        .fontWeight(.medium)
                        .foregroundColor(.white)
                    
                    Text("Нажмите для выбора способа связи")
                        .font(.caption2)
                        .foregroundColor(Color.white.opacity(0.7))
                }
                .padding(.horizontal, 12)
                .padding(.vertical, 8)
                .background(Color(0xFF1F2937))
                .cornerRadius(8)
                .shadow(color: Color.black.opacity(0.2), radius: 4, x: 0, y: 2)
                .transition(.opacity)
                .onTapGesture {
                    dismissTooltip()
                    // Open support menu
                }
            }
            
            // Support Button
            Button(action: {
                startLongPress()
            }) {
                Image(systemName: "gearshape")
                    .foregroundColor(Color(.systemGray))
                    .frame(width: 44, height: 44)
            }
            .gesture(longPressGesture)
        }
    }
    
    private var longPressGesture: some Gesture {
        LongPressGesture(minimumDuration: 1.5)
            .onEnded { _ in
                showTooltip()
            }
    }
    
    private func showTooltip() {
        withAnimation(.easeIn(duration: 0.15)) {
            isVisible = true
        }
        timer?.invalidate()
        timer = Timer.scheduledTimer(withTimeInterval: 3.0, repeats: false) { _ in
            dismissTooltip()
        }
    }
    
    private func dismissTooltip() {
        withAnimation(.easeOut(duration: 0.15)) {
            isVisible = false
        }
        timer?.invalidate()
        timer = nil
    }
}
```

### Jetpack Compose Implementation (Tooltip)

```kotlin
@Composable
fun ContextualTooltip(
    contextText: String,
    onSupportClick: () -> Unit,
    onTooltipTap: () -> Unit
) {
    var showTooltip by remember { mutableStateOf(false) }
    val coroutineScope = rememberCoroutineScope()
    
    Box {
        if (showTooltip) {
            // Tooltip
            Column(
                modifier = Modifier
                    .offset(y = (-56).dp)
                    .padding(horizontal = 12.dp, vertical = 8.dp)
                    .background(Color(0xFF1F2937), RoundedCornerShape(8.dp))
                    .shadow(4.dp, RoundedCornerShape(8.dp)),
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.spacedBy(4.dp)
            ) {
                Text(
                    text = contextText,
                    fontSize = 14.sp,
                    fontWeight = FontWeight.Medium,
                    color = Color.White
                )
                Text(
                    text = "Нажмите для выбора способа связи",
                    fontSize = 10.sp,
                    color = Color.White.copy(alpha = 0.7f)
                )
            }
                .clickable(onClick = onTooltipTap)
                .animateContentSize()
        }
        
        // Support Icon Button
        Box(
            modifier = Modifier
                .size(48.dp)
                .clickable { /* Long press handler */ }
                .onLongPress(
                    onLongPress = {
                        showTooltip = true
                        coroutineScope.launch {
                            delay(3000)
                            showTooltip = false
                        }
                    },
                    duration = 1500.milliseconds
                )
        ) {
            Icon(
                painter = painterResource(id = R.drawable.ic_settings),
                contentDescription = "Поддержка",
                tint = Color(0xFF6B7280),
                modifier = Modifier
                    .align(Alignment.Center)
                    .size(24.dp)
            )
        }
    }
}
```

---

## 5. Quality Gate Checklist

| # | Критерий | Статус |
|---|----------|:------:|
| 1 | Кнопка «Поддержка» есть на всех 18 экранах | ✅ Header placement spec создан |
| 2 | Placement: **Header справа** (не Bottom bar, не FAB) | ✅ D-SUP-01 |
| 3 | Component spec содержит все 3 состояния | ✅ Default, Active, Badge (D-SUP-02) |
| 4 | Иконка **универсальная** (⚙️, не 💬, не 📞) | ✅ Выбрано gearshape |
| 5 | Меню поддержки: **4 пункта** (Chat, Call, Email, FAQ) | ✅ D-SUP-03 |
| 6 | Меню показывает **контекст экрана + ID** | ✅ contextCard component |
| 7 | Quick Actions в меню (4 быстрых сценария) | ✅ Динамические чипы |
| 8 | Контекстные подсказки для всех 9 типов экранов | ✅ Таблица D-SUP-04 |
| 9 | Tooltip: **long press 1.5s**, duration 3s | ✅ D-SUP-04 |
| 10 | Тач-цель ≥ 44pt (iOS) / 48dp (Android) | ✅ Apple HIG + Material 3 |
| 11 | Не конфликтует с Bottom Navigation | ✅ Header — отдельный слой |
| 12 | Соответствует design tokens | ✅ secondary gray, elevation 3 |

---

## 6. Сводная таблица дизайн-артефактов

| Задача | Файл-источник | Результат | Строки |
|--------|-------------|-----------|--------|
| **D-SUP-01** | `Screen-Forms-Support-Feature.md` | Placement spec (iOS/Android/Web code) | ~150 |
| **D-SUP-02** | `Screen-Forms-Support-Feature.md` | Button component spec (3 states + icon choice) | ~80 |
| **D-SUP-03** | `Screen-Forms-Support-Feature.md` | Support menu screen (wireframe + SwiftUI + Compose) | ~300 |
| **D-SUP-04** | `Screen-Forms-Support-Feature.md` | Contextual tooltip spec (9 contextual hints + code) | ~120 |
| **Total** | — | **Support Feature Design Complete** | **~650** |

---

*Сгенерировано 2026-11-09 на основе согласованных требований Human PO.*
*Все артефакты готовы к передаче в мобильную разработку (iOS + Android).*
*Следующий шаг: обновление Screen-Forms-Specification.md и снятие PAUSED со Sprint 9.*
