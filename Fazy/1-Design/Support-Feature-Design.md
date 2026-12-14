# Support Feature Design — Designer Agent Output

**Дата:** 2026-11-09
**Таски:** D-SUP-01 (Placement), D-SUP-02 (Button), D-SUP-03 (Menu), D-SUP-04 (Tooltip)
**Платформы:** Mobile — React Native + Expo (iOS/Android, единая кодовая база) · Web (CSS/HTML)
**Редакция ADR-014 (2026-12-14):** implementation-секции переведены на RN; дизайн-слой (wireframes, состав/тексты пунктов, состояния, токены, QC-чеклист) не изменялся (RULE-4). Нативные implementation-блоки вынесены в `docs/archive/design-native-impl/Support-Feature-Design.native.md`; эталон нативного кода — трек-ветка `src/mobile` (тег `mobile-native-final`).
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

### Mobile (React Native) Implementation

Единая RN-реализация для iOS и Android (ADR-014); платформенные различия — в оверрайдах `specs/screens/global/ios/spec.md` / `specs/screens/global/android/spec.md`.

```tsx
// src/mobile-rn/src/components/SupportHeaderButton.tsx
import { Ionicons, MaterialIcons } from '@expo/vector-icons';
import { Platform, Pressable, View } from 'react-native';

type Props = { onPress: () => void; hasUnread?: boolean };

export function SupportHeaderButton({ onPress, hasUnread = false }: Props) {
  return (
    <Pressable
      onPress={onPress}
      hitSlop={12}
      accessibilityRole="button"
      accessibilityLabel="Поддержка"
      style={({ pressed }) => [styles.touch, pressed && styles.pressed]}
    >
      {Platform.OS === 'ios'
        ? <Ionicons name="ios-settings" size={24} color={theme.colors.supportIcon} />
        : <MaterialIcons name="settings" size={24} color={theme.colors.supportIcon} />}
      {hasUnread && <View style={styles.badge} />}
    </Pressable>
  );
}
```

**Правила:**
- Кнопка — правый слот header (`headerRight` в `expo-router`), отступ от края 16
- Тач-цель: 44×44 (iOS, HIG) / 48×48 (Android, Material) — иконка 24 + `hitSlop={12}`
- Глиф ⚙️ один по смыслу, рисуется платформенным набором: Ionicons (iOS-стиль) / MaterialIcons (Android)
- Цвета — из RN-темы (`12-Design-Tokens.md` → `theme.colors.supportIcon`: #8E8E93 iOS / #6B7280 Android задаются в теме через `Platform.select`), не хардкод
- Отступы — `react-native-safe-area-context` (safe area inset сверху)
- Нативные implementation-блоки (до ADR-014) вынесены в `docs/archive/design-native-impl/Support-Feature-Design.native.md`; эталон нативного кода — трек-ветка `src/mobile` (тег `mobile-native-final`)
- TODO(rn): имена компонентов/state/api-mapping фиксируются в `specs/screens/global/spec.md` (секция «RN-реализация») при G-28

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
- iOS: `Ionicons name="ios-settings"` — глиф в стиле платформы, узнаваемый пользователями
- Android: `MaterialIcons name="settings"` — стандартный Material icon
- **НЕ** 💬 (не чат, не отражает способ связи)
- **НЕ** 📞 (не телефон, не отражает способ связи)
- **НЕ** ❓ (слишком абстрактная, может быть перепутана с FAQ)
- **⚙️** означает "настройки экрана + поддержка" — контекстual и универсальный

### Component Spec

| Параметр | iOS (RN) | Android (RN) | Web (CSS) |
|----------|----------|--------------|-----------|
| **Icon** | `Ionicons name="ios-settings"` | `MaterialIcons name="settings"` | SVG gearpath |
| **Size** | 24×24 | 24×24 | 24×24px |
| **Touch target** | 44×44 (иконка 24 + `hitSlop` 12) | 48×48 (иконка 24 + `hitSlop` 12) | 44×44px |
| **Default color** | `theme.colors.supportIcon` (#8E8E93) | `theme.colors.supportIcon` (#6B7280) | `#6B7280` |
| **Pressed color** | `#636366` | `#374151` | `#374151` |
| **Hover (Web)** | — | — | `#F3F4F6` bg |
| **Badge** | `<View style={styles.badge}/>` (красная точка) | `<View style={styles.badge}/>` (красная точка) | CSS `::after` с красным `border-radius: 50%` |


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

```tsx
// src/mobile-rn — единый badge для обеих платформ (красная точка 8×8 поверх иконки)
{hasUnread && <View style={styles.badge} />}

const styles = StyleSheet.create({
  badge: {
    position: 'absolute',
    top: -2,
    right: -2,
    width: 8,
    height: 8,
    borderRadius: 4,
    backgroundColor: theme.colors.error, // #EF4444
  },
});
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

### Mobile (React Native) Implementation (Support Menu Screen)

Дизайн-слой (wireframe, состав и тексты пунктов, контекст, состояния) — без изменений (RULE-4). Ниже — только RN-реализация (ADR-014).

| Блок спека | RN-компонент | Примечание |
|------------|--------------|------------|
| Header «← Назад» | `Pressable` + `router.back()` (`expo-router`) | safe area — `SafeAreaView` |
| Заголовок «Чем можем помочь?» | `Text` (`theme.typography`) | текст замережен |
| Context Card (экран, ID диагноза, авто) | `View` + `Text` | копирование по долгому тапу — `expo-clipboard` |
| Contact options (Chat / Call / Email / FAQ) | строки-`Pressable` | `Linking.openURL` для `tel:` / `mailto:`, FAQ — внутренний роут |
| Quick Actions (контекстные чипы) | горизонтальный `ScrollView` + чип-`Pressable` | набор зависит от типа экрана |
| Появление экрана снизу вверх | `Modal animationType="slide"` либо `presentation: 'transparentModal'` | iOS swipe-back — оверрайд `ios/spec.md` |
| Состояния Loading / Error | `ActivityIndicator` + retry-строка | по shared spec |

```tsx
// src/mobile-rn/src/components/SupportMenu.tsx — структура экрана (реализация: G-28)
import { Modal, ScrollView } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

export function SupportMenu({ visible, onClose }: Props) {
  return (
    <Modal visible={visible} animationType="slide" onRequestClose={onClose}>
      <SafeAreaView style={styles.screen}>
        <SupportHeader onBack={onClose} />
        <ScrollView contentContainerStyle={styles.content}>
          <SupportTitle />
          <SupportContextCard />
          <SupportContactOptions />
          <SupportQuickActions />
        </ScrollView>
      </SafeAreaView>
    </Modal>
  );
}
```

**TODO(rn):** полная декомпозиция компонентов/state/api-mapping — при G-28 в `specs/screens/global/spec.md`; платформенные различия (жесты, keyboard, push-badge) — `ios/spec.md` / `android/spec.md`.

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

### Mobile (React Native) Implementation (Tooltip)

Поведение из спека сохранено: long press 1.5 s → показ на 3 s, bg `#1F2937`, text `#FFFFFF`.

```tsx
// src/mobile-rn/src/components/SupportTooltip.tsx
const LONG_PRESS_MS = 1500;
const VISIBLE_MS = 3000;

export function SupportTooltip({ text, children }: Props) {
  const [shown, setShown] = useState(false);
  const timers = useRef<{ show?: ReturnType<typeof setTimeout>; hide?: ReturnType<typeof setTimeout> }>({});

  useEffect(() => () => Object.values(timers.current).forEach(clearTimeout), []);

  return (
    <View style={styles.host}>
      <Pressable
        onPressIn={() => {
          timers.current.show = setTimeout(() => {
            setShown(true);
            timers.current.hide = setTimeout(() => setShown(false), VISIBLE_MS);
          }, LONG_PRESS_MS);
        }}
        onPressOut={() => clearTimeout(timers.current.show)}
      >
        {children}
      </Pressable>
      {shown && (
        <View style={styles.tooltip} accessibilityLiveRegion="polite">
          <Text style={styles.tooltipText}>{text}</Text>
        </View>
      )}
    </View>
  );
}
```

**Правила:**
- Позиционирование — абсолютно от header (`position: 'absolute'`, `top` = высота header + safe-area inset), без платформенных popover-API
- Таймеры очищаются на `onPressOut` и unmount → нет накопления подписок (паттерн B-BUG-14)
- 9 контекстных текстов — единый словарь `supportHints` по таблице D-SUP-04, в компонентах не дублируются
- TODO(rn): отличия жестов и поведения клавиатуры — в `ios/spec.md` / `android/spec.md`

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
| **D-SUP-03** | `Screen-Forms-Support-Feature.md` | Support menu screen (wireframe + RN implementation) | ~300 |
| **D-SUP-04** | `Screen-Forms-Support-Feature.md` | Contextual tooltip spec (9 contextual hints + code) | ~120 |
| **Total** | — | **Support Feature Design Complete** | **~650** |

---

*Сгенерировано 2026-11-09 на основе согласованных требований Human PO.*
*Все артефакты готовы к передаче в мобильную разработку (iOS + Android).*
*Следующий шаг: обновление Screen-Forms-Specification.md и снятие PAUSED со Sprint 9.*
