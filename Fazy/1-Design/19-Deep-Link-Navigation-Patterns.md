# Deep Link Navigation Patterns — AutoKulibin

**Sprint 2.2-19** — iOS + Android deep link implementation

> **Ред. v16.0 (ADR-014):** URI-схемы не меняются; реализация — **expo-linking / Linking API** в едином RN-клиенте `src/mobile-rn` (Sprint 24, G-26/G-28). AASA (iOS) / assetlinks.json (Android) — на стороне домена, без изменений. Секции ниже описывают архивный нативный трек `src/mobile` (reference-only) и остаются валидными как контракт URL/маршрутов.

---

## URL Schemes

| Scheme | Purpose | Example |
|--------|---------|---------|
| `autokulibin://` | Custom URL scheme (iOS + Android) | `autokulibin://diagnosis/{id}` |
| `https://autokulibin.com/` | Universal Links (iOS) / App Links (Android) | `https://autokulibin.com/diagnosis/{id}` |

---

## Supported Routes

| Route | Custom URL Scheme | Universal Link | Destination |
|-------|-------------------|----------------|-------------|
| Diagnosis detail | `autokulibin://diagnosis/{id}` | `https://autokulibin.com/diagnosis/{id}` | DiagnosisDetailView |
| Parts detail | `autokulibin://parts/{id}` | `https://autokulibin.com/parts/{id}` | PartsDetailView |
| Tech card detail | `autokulibin://techcard/{id}` | `https://autokulibin.com/techcard/{id}` | TechCardDetailView |

---

## iOS Implementation

### Files Modified
- `src/mobile/ios/Shared/Models/NavigationRoutes.swift` — Enhanced `NavigationRoute.from(url:)` with Universal Links support
- `src/mobile/ios/AutoKulibin/App/MainTabView.swift` — NavigationPath-based navigation, deep link handlers

### Key Patterns

1. **NavigationPath per tab** — Each `NavigationStack` has its own path (`$diagnosisPath`, `$partsPath`, etc.)
2. **`onOpenURL`** — Handles URLs received while app is in foreground
3. **`onContinueUserActivity`** — Handles Universal Links from Spotlight/Safari
4. **`task` onAppear** — Handles URLs received at app launch (background → foreground)

```swift
// Deep link flow:
// 1. Parse URL → NavigationRoute
// 2. Switch to target tab (selectedTab)
// 3. Append route to the tab's NavigationPath
// 4. navigationDestination(for:) pushes the detail view
```

### Info.plist Configuration

```xml
<key>CFBundleURLTypes</key>
<array>
    <dict>
        <key>CFBundleTypeRole</key>
        <string>Editor</string>
        <key>CFBundleURLSchemes</key>
        <array>
            <string>autokulibin</string>
        </array>
    </dict>
</array>

<key>LSApplicationQueriesSchemes</key>
<array>
    <string>autokulibin</string>
</array>
```

### Associated Domains (App Site Associations)

```json
{
    "applinks": {
        "apps": [],
        "details": [{
            "appID": "TEAM_ID.com.autokulibin.app",
            "components": [
                "/diagnosis/{id}",
                "/parts/{id}",
                "/techcard/{id}"
            ]
        }]
    }
}
```

---

## Android Implementation

### Files Modified
- `src/mobile/android/app/src/main/java/ru/autokulibin/App.kt` — Deep link extraction from Intent, NavHost navigation
- `src/mobile/android/app/src/main/java/ru/autokulibin/core/navigation/NavigationRoutes.kt` — NavRoute enum

### Key Patterns

1. **Intent data extraction** — `intent?.data` in `MainActivity.onCreate()`
2. **NavHost with named routes** — `"diagnosis/{id}"`, `"parts/{id}"`, `"techcard/{id}"`
3. **`LaunchedEffect`** — Handles deep link on first composition
4. **Tab switching + push** — Navigate to tab route first, then push the detail route

```kotlin
// Deep link flow:
// 1. Parse Uri → NavRoute
// 2. Navigate to target tab (popUpTo + launchSingleTop)
// 3. Navigate to detail route
```

### AndroidManifest.xml Configuration

```xml
<activity
    android:name=".MainActivity"
    android:exported="true">
    <intent-filter>
        <action android:name="android.intent.action.MAIN" />
        <category android:name="android.intent.category.LAUNCHER" />
    </intent-filter>

    <!-- Custom URL scheme -->
    <intent-filter android:autoVerify="true">
        <action android:name="android.intent.action.VIEW" />
        <category android:name="android.intent.category.DEFAULT" />
        <category android:name="android.intent.category.BROWSABLE" />
        <data android:scheme="autokulibin" />
    </intent-filter>

    <!-- App Links (HTTPS) -->
    <intent-filter android:autoVerify="true">
        <action android:name="android.intent.action.VIEW" />
        <category android:name="android.intent.category.DEFAULT" />
        <category android:name="android.intent.category.BROWSABLE" />
        <data
            android:scheme="https"
            android:host="autokulibin.com"
            android:pathPrefix="/diagnosis/" />
        <data
            android:scheme="https"
            android:host="autokulibin.com"
            android:pathPrefix="/parts/" />
        <data
            android:scheme="https"
            android:host="autokulibin.com"
            android:pathPrefix="/techcard/" />
    </intent-filter>
</activity>
```

---

## Navigation State Management

### iOS State Flow

```
App Launch with deepLink URL
  → AutoKulibinApp.body: Group (switch authState)
    → MainTabView(deepLink: deepLink)
      → .task { if let url = deepLink { handleDeepLink(url) } }
        → selectedTab = .diagnosis
        → diagnosisPath.append(route)
          → NavigationStack pushes DiagnosisDetailView
```

### Android State Flow

```
MainActivity.onCreate()
  → deepLink = intent?.data
  → AutoKulibinApp(deepLink = deepLink)
    → LaunchedEffect(deepLink) { navigateFromDeepLink(navController, uri) }
      → navController.navigate(BottomNavItem.Diagnosis.route) { popUpTo... }
      → navController.navigate("diagnosis/{id}")
        → DiagnosisDetailNav(id)
```

---

## Testing Deep Links

### iOS Simulator

```bash
# Custom URL scheme
xcrun simctl openurl booted "autokulibin://diagnosis/550e8400-e29b-41d4-a716-446655440000"

# Universal Link (requires AASA file)
xcrun simctl openurl booted "https://autokulibin.com/diagnosis/550e8400-e29b-41d4-a716-446655440000"
```

### Android Emulator

```bash
# Custom URL scheme
adb shell am start -W -a android.intent.action.VIEW -d "autokulibin://diagnosis/550e8400-e29b-41d4-a716-446655440000"

# App Link
adb shell am start -W -a android.intent.action.VIEW -d "https://autokulibin.com/diagnosis/550e8400-e29b-41d4-a716-446655440000"
```

---

## Security Considerations

1. **All deep link routes require JWT auth** — The auth state check happens before navigation
2. **Ownership validation on API side** — All car/diagnosis/parts endpoints verify `user_id == JWT user_id`
3. **No sensitive data in URL** — Only resource IDs are passed; actual data is fetched via authenticated API calls
4. **URL scheme validation** — iOS: `CFBundleURLTypes` restricts who can open the app; Android: `android:host` restricts domains
