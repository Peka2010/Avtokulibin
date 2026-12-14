# Архив: нативные implementation-секции — Support Feature Design

**Источник:** `Fazy/1-Design/Support-Feature-Design.md` (состояние до ADR-014), коммит `8beb5d4` (Session 87 FINAL).
**Перенесено:** 2026-12-14 (Session 88, зона 9 плана RN-миграции).
**Основание:** ADR-014 (React Native + Expo), L3-6. Эталон нативного кода экранов — трек-ветка `src/mobile` (тег `mobile-native-final`).

> Дизайн-слой живого документа (wireframes, состав и тексты пунктов, состояния, токены, QC-чеклист) не изменялся — RULE-4. Архивируется только платформенная реализация нативного стека.

---

## D-SUP-04 Tooltip (iOS + Android)

Исходное положение (до правки): строки 737–880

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

## D-SUP-03 Support Menu Screen (iOS + Android)

Исходное положение (до правки): строки 406–689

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

## D-SUP-02 Badge (iOS + Android)

Исходное положение (до правки): строки 297–326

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

## D-SUP-02 Component Spec (таблица платформ)

Исходное положение (до правки): строки 262–270

| Параметр | iOS (SwiftUI) | Android (Compose) | Web (CSS) |
|----------|---------------|-------------------|-----------|
| **Icon** | `Image(systemName: "gearshape")` | `R.drawable.ic_settings` | SVG gearpath |
| **Size** | 24×24pt (icon) | 24×24dp | 24×24px |
| **Touch target** | 44×44pt | 48×48dp | 44×44px |
| **Default color** | `Color(.systemGray)` (#8E8E93) | `Color(0xFF6B7280)` | `#6B7280` |
| **Pressed color** | `Color(.systemGray2)` (#636366) | `Color(0xFF374151)` | `#374151` |
| **Hover (Web)** | — | — | `#F3F4F6` bg |
| **Badge** | `Badge()` (красная точка) | `BadgeBox()` (красная точка) | CSS `::after` с красным `border-radius: 50%` |

---

## D-SUP-01 Placement (iOS + Android)

Исходное положение (до правки): строки 28–132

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



