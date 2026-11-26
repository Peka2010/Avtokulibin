# AutoKulibin Mobile Projects

This directory contains the source code and project scaffolding for the AutoKulibin iOS and Android applications.

---

## iOS Project

### Structure

```
src/mobile/ios/
├── AutoKulibin.xcodeproj/          ← Xcode project file (GENERATED)
├── AutoKulibin/
│   ├── App/
│   │   ├── AutoKulibinApp.swift    ← @main entry point
│   │   └── MainTabView.swift       ← 5-tab navigation
│   ├── Screens/
│   │   ├── Auth/                   ← Login, SMS verification
│   │   ├── Diagnosis/              ← Start, Input, Streaming, Result, History
│   │   ├── Garage/                 ← List, Add Car
│   │   ├── Parts/                  ← Search, Detail, Collections
│   │   ├── TechCards/              ← List, Detail
│   │   ├── Billing/                ← Payment flow, result
│   │   └── Profile/                ← User settings
│   ├── Shared/
│   │   ├── CoreData/               ← PersistentStore, OfflineSync, cached entities
│   │   ├── Design/                 ← AKColors, AKSpacing, AKTypography, AKRadius
│   │   ├── Models/                 ← NavigationRoutes
│   │   └── Network/                ← APIClient, TokenRefresher, KeychainTokenStore
│   ├── Info.plist                  ← Bundle ID, permissions, deep links
│   ├── AutoKulibin.entitlements    ← Keychain access group
│   └── Assets.xcassets/            ← App icons, accent color
└── AutoKulibinUITests/             ← UI test fixtures
```

### Prerequisites

- **Xcode 15.2+**
- **iOS 17.0+** (deployment target)
- **Swift 5.9+**
- **Apple Developer Account** ($99/year)

### Build Steps (iOS)

```bash
# 1. Open the Xcode project
open src/mobile/ios/AutoKulibin.xcodeproj

# 2. In Xcode:
#    a. Select the AutoKulibin scheme
#    b. Choose a target device/simulator
#    c. Update signing settings:
#       - Project > AutoKulibin > Signing & Capabilities
#       - Set your Team (from Apple Developer account)
#       - Change Bundle Identifier to your team's domain (e.g., com.yourteam.autokulibin)
#       - Add the "Keychain Sharing" capability if needed

# 3. Build and run
#    - Command + B (build)
#    - Command + R (run on simulator)
```

### Key Configuration

| Setting | Value |
|---------|-------|
| Bundle ID | `ru.autokulibin.app` (update for your team) |
| Deployment Target | iOS 17.0 |
| API Base URL | `https://api.autokulibin.ru` |
| Deep Link Scheme | `autokulibin` |
| Keychain Group | `group.ru.autokulibin.app` |

---

## Android Project

### Structure

```
src/mobile/android/
├── build.gradle.kts                ← Project-level build file (GENERATED)
├── settings.gradle.kts             ← Gradle settings (GENERATED)
├── gradle.properties               ← Gradle properties (GENERATED)
├── local.properties.example        ← SDK path template
├── gradle/
│   ├── libs.versions.toml          ← Version catalog (GENERATED)
│   └── wrapper/
│       └── gradle-wrapper.properties
└── app/
    ├── build.gradle.kts            ← App-level build file (GENERATED)
    ├── proguard-rules.pro          ← R8/ProGuard rules (GENERATED)
    └── src/
        ├── main/
        │   ├── AndroidManifest.xml ← Package manifest (GENERATED)
        │   ├── java/ru/autokulibin/
        │   │   ├── App.kt          ← Application class + MainActivity + NavHost
        │   │   ├── core/
        │   │   │   ├── database/   ← Room: AppDatabase, DAOs, Entities
        │   │   │   ├── designsystem/ ← Theme, colors, typography
        │   │   │   ├── models/     ← Data models (CarItem, DiagnosisResult, etc.)
        │   │   │   ├── navigation/ ← BottomNavItem, NavRoute
        │   │   │   ├── network/    ← ApiClient, TokenRefresher
        │   │   │   ├── repository/ ← OfflineRepository
        │   │   │   └── sync/       ← OfflineSyncWorker
        │   │   └── screens/        ← All Compose screens (auth, diagnosis, parts, etc.)
        │   └── res/
        │       ├── values/         ← strings.xml, themes.xml
        │       ├── xml/            ← backup_rules.xml, data_extraction_rules.xml
        │       └── mipmap-*/       ← App icons (placeholders)
        └── androidTest/            ← Instrumented tests
```

### Prerequisites

- **Android Studio Hedgehog (2023.1.1) or newer**
- **Android SDK 35** (compile/target SDK)
- **Minimum SDK 26** (Android 8.0)
- **JDK 17**
- **Google Play Developer Account** ($25 one-time)

### Build Steps (Android)

```bash
# 1. Set up local.properties
cp src/mobile/android/local.properties.example src/mobile/android/local.properties
# Edit local.properties and set sdk.dir to your Android SDK path

# 2. Open in Android Studio
open src/mobile/android

# 3. Sync Gradle files
#    - Android Studio will prompt to sync automatically
#    - Or: File > Sync Project with Gradle Files

# 4. Build and run
#    - Build > Make Project (Ctrl+F9)
#    - Run > Run 'app' (Shift+F10) — selects a connected device or emulator

# Or from command line:
cd src/mobile/android
./gradlew assembleDebug    # Build debug APK
./gradlew assembleRelease  # Build release AAB

# Install debug APK:
adb install app/build/outputs/apk/debug/app-debug.apk
```

### Key Configuration

| Setting | Value |
|---------|-------|
| Package Name | `ru.autokulibin` |
| Compile SDK | 35 |
| Target SDK | 35 |
| Min SDK | 26 |
| JDK Version | 17 |
| Kotlin Version | 2.0.20 |
| Compose BOM | 2024.09.00 |
| API Base URL | `https://api.autokulibin.ru` (set in build.gradle.kts) |
| Deep Link Scheme | `autokulibin://` |
| Universal Links | `https://autokulibin.com/` |

### Dependencies Used

| Category | Library |
|----------|---------|
| **UI** | Jetpack Compose, Material 3, Navigation Compose |
| **DI** | Hilt (Dagger) |
| **Database** | Room (SQLite) |
| **Network** | OkHttp (SSE streaming), kotlinx-serialization |
| **Async** | Kotlin Coroutines |
| **Sync** | WorkManager (background sync) |
| **Security** | AndroidX Security Crypto (Keystore) |
| **Images** | Coil |

---

## Next Steps

### Before First Build (Both Platforms)

1. **iOS**: Update `DEVELOPMENT_TEAM` and `PRODUCT_BUNDLE_IDENTIFIER` in `project.pbxproj`
2. **Android**: Set `sdk.dir` in `local.properties`
3. **Both**: Generate real app icons (replace placeholder assets)
4. **Backend**: Connect to a running backend instance (update base URL)

### After First Build

1. **Test on real devices** (simulators/emulators may not cover all edge cases)
2. **Add CI/CD** for mobile builds (GitHub Actions, Bitrise, Codemagic)
3. **Create store accounts** (Apple $99/yr, Google $25 one-time)
4. **Prepare store listings** (screenshots, descriptions, privacy policy)

---

## Architecture Notes

- Both platforms follow **MVVM pattern** with ViewModel for state management
- **Offline-first**: Core Data (iOS) / Room (Android) with sync coordinator
- **SSE streaming** for real-time diagnosis results (OkHttp on Android, native URLSession on iOS)
- **Token management**: Keychain (iOS) / Keystore (Android) with automatic refresh on 401
- **Design system**: Shared tokens (colors, spacing, typography) implemented per-platform
