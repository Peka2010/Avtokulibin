[CmdletBinding()]
param(
    [string]$SpecsRoot = (Join-Path $PSScriptRoot '..\specs'),   # носитель нормы — main (ADR-017, E4); worktree specs-rn удалён 2026-12-15 (B-BUG-58)
    [string[]]$Screens = @(),
    [ValidateSet('all', 'ios', 'android')][string]$Platform = 'all',
    [string]$Date = (Get-Date -Format 'yyyy-MM-dd'),
    [switch]$IncludeShared,
    [string]$NotesFile = '',
    [switch]$Apply
)

$ErrorActionPreference = 'Stop'

# ADR-014 / RULE-6 (редакция ADR-014): ios|android/spec.md = платформенный оверрайд RN-клиента.
# Конвертер убирает нативные implementation-секции, переводит frontmatter и вставляет
# каркас оверрайда. По умолчанию — dry-run (печать плана без записи). -Apply = запись LF без BOM.

$MARKER = 'ADR-014: natives implementation sections replaced with RN platform overlay'

$nativeHeading = '^(SwiftUI View|Composable Screen|ViewModel|Data Models|Component Mapping|Navigation|Navigation Patterns|Accessibility|Bottom Navigation|Component: Bottom Navigation|Design Tokens \(iOS\)|Design Tokens \(Android\)|Implementation Checklist|Test Coverage)$'

$rnKeys = @{
    ios     = @(
        'rn_overlay: true',
        'client_repo: "src/mobile-rn"',
        'stack: "React Native 0.7x + TypeScript, Expo SDK (Managed), expo-router, EAS"',
        'min_os_version: "iOS 15.1"'
    )
    android = @(
        'rn_overlay: true',
        'client_repo: "src/mobile-rn"',
        'stack: "React Native 0.7x + TypeScript, Expo SDK (Managed), expo-router, EAS"',
        'min_os_version: "Android 8.0 (API 26)"'
    )
}

function Write-Utf8Lf {
    param([string]$Path, [string]$Text)
    $clean = ($Text -replace "`r`n", "`n") -replace "`r", "`n"
    [System.IO.File]::WriteAllText($Path, $clean, (New-Object System.Text.UTF8Encoding($false)))
}

function Split-Frontmatter {
    param([string]$Text)
    $text = ($Text -replace "`r`n", "`n")
    if (-not $text.StartsWith('---')) { return $null }
    $lines = $text -split "`n"
    $end = -1
    for ($i = 1; $i -lt $lines.Count; $i++) {
        if ($lines[$i] -match '^---\s*$') { $end = $i; break }
    }
    if ($end -lt 0) { return $null }
    return [pscustomobject]@{
        Fm   = @($lines[1..($end - 1)])
        Body = @($lines[($end + 1)..($lines.Count - 1)])
    }
}

function Update-SpecFrontmatter {
    param([string[]]$Fm, [string]$Platform, [string]$Date, [string]$Owner)

    if ($Fm -join "`n" -match [regex]::Escape($MARKER)) { return $null }

    $ver = '1.1.0'
    foreach ($l in $Fm) {
        if ($l -match '^version:\s*"?(\d+)\.(\d+)\.(\d+)"?\s*$') {
            $ver = '{0}.{1}.0' -f [int]$Matches[1], ([int]$Matches[2] + 1)
        }
    }

    $q = [char]34
    $out = New-Object System.Collections.Generic.List[string]
    foreach ($l in $Fm) {
        if ($l -match '^(file_location|swiftui_version|navigation_pattern|icon_system|implementation_status|compose_version):') { continue }
        if ($l -match '^owner:')        { $out.Add('owner: ' + $q + $Owner + $q); continue }
        if ($l -match '^version:')      { $out.Add('version: ' + $q + $ver + $q); continue }
        if ($l -match '^last_updated:') { $out.Add('last_updated: ' + $q + $Date + $q); continue }
        $out.Add($l)
        if ($l -match '^platform:\s*(ios|android)\s*$') {
            foreach ($k in $rnKeys[$Platform]) { $out.Add($k) }
        }
    }

    $idx = $out.IndexOf('change_log:')
    $entry = @(
        ('  - date: ' + $q + $Date + $q),
        ('    version: ' + $q + $ver + $q),
        ('    description: ' + $q + $MARKER + $q)
    )
    if ($idx -lt 0) { $out.Add('change_log:'); $idx = $out.Count - 1; $entry[0] = $entry[0] }
    $tail = $idx + 1
    while ($tail -lt $out.Count -and $out[$tail] -match '^(\s{2,}-|\s{4,})') { $tail++ }
    $out.InsertRange($tail, [string[]]$entry)

    return [pscustomobject]@{ Lines = $out; Version = $ver }
}

function Get-OverlayStub {
    param([string]$Platform)
    if ($Platform -eq 'ios') {
        return @(
            '| Аспект | RN base (../spec.md) | iOS overlay |',
            '|--------|--------------------|-------------|',
            '| Safe area / status bar | SafeAreaView, expo-status-bar | style light; отступ под вырез/остров |',
            '| Жесты назад | expo-router stack | swipe-back активен; на модалках gestureEnabled false |',
            '| Клавиатура | KeyboardAvoidingView | behavior padding |',
            '| Deep link | expo-linking, URI-схема прежняя | Universal Links + AASA на домене |',
            '| Push | expo-notifications | APNs через EAS |',
            '| Биометрия / токены | expo-local-authentication, expo-secure-store | Face ID / Touch ID |',
            '| Файлы (DOCX, фото) | expo-file-system, expo-sharing | Share Sheet |',
            '| Иконки | @expo/vector-icons | Ionicons |',
            '| Accessibility | accessibilityLabel / accessibilityRole | VoiceOver (hint, rotor) |',
            '',
            '<!-- TODO(rn): убрать неприменимые строки и уточнить значения по экрану -->'
        )
    }
    return @(
        '| Аспект | RN base (../spec.md) | Android overlay |',
        '|--------|--------------------|-----------------|',
        '| Safe area / status bar | SafeAreaView, expo-status-bar | edge-to-edge; прозрачный статус-бар |',
        '| Жесты назад | expo-router stack | predictive back (Android 14+); аппаратная кнопка |',
        '| Клавиатура | KeyboardAvoidingView | behavior height + windowSoftInputMode adjustResize |',
        '| Deep link | expo-linking, URI-схема прежняя | Intent Filters + assetlinks.json |',
        '| Push | expo-notifications | FCM через EAS |',
        '| Биометрия / токены | expo-local-authentication, expo-secure-store | BiometricPrompt |',
        '| Файлы (DOCX, фото) | expo-file-system, expo-sharing | Storage Access Framework |',
        '| Иконки | @expo/vector-icons | MaterialIcons |',
        '| Accessibility | accessibilityLabel / accessibilityRole | TalkBack (liveRegion) |',
        '',
        '<!-- TODO(rn): убрать неприменимые строки и уточнить значения по экрану -->'
    )
}

function Get-ClosingBlocks {
    param([string]$Platform)
    $rows = @(
        '## Implementation Checklist (RN-оверрайд)',
        '',
        '- [ ] Экран реализован один раз в единой RN-базе src/mobile-rn (см. ../spec.md, раздел RN-реализация)',
        '- [ ] Платформенные различия закрыты Platform.select и секциями этого оверрайда',
        '- [ ] Токены/секреты только через expo-secure-store; deep link — та же URI-схема, что в web'
    )
    if ($Platform -eq 'ios') {
        $rows += @(
            '- [ ] Safe area + expo-status-bar (style light); swipe-back не ломается на модалках',
            '- [ ] KeyboardAvoidingView behavior padding',
            '- [ ] Universal Links + AASA на домене; Push: APNs через EAS',
            '- [ ] Face ID / Touch ID; иконки Ionicons; VoiceOver labels + hints',
            '- [ ] EAS build profile (ios) собирается; Maestro flow maestro/{feature}-ios.yaml зелёный'
        )
    }
    else {
        $rows += @(
            '- [ ] edge-to-edge + статус-бар; predictive back и аппаратная кнопка обработаны',
            '- [ ] KeyboardAvoidingView behavior height + windowSoftInputMode adjustResize',
            '- [ ] Intent Filters + assetlinks.json; Push: FCM через EAS',
            '- [ ] BiometricPrompt; иконки MaterialIcons; TalkBack liveRegion',
            '- [ ] EAS build profile (android) собирается; Maestro flow maestro/{feature}-android.yaml зелёный'
        )
    }
    $rows += @(
        '',
        '## Test Coverage',
        '',
        '| Слой | Инструмент | Файл | Status |',
        '|------|-----------|------|:------:|',
        '| Логика и компоненты экрана | Jest + @testing-library/react-native | src/mobile-rn/**/__tests__/{feature}-*.test.tsx | ⏳ |',
        ('| Платформенный сценарий | Maestro | maestro/{feature}-' + $Platform + '.yaml | ⏳ |'),
        '',
        '> Порог покрытия ≥80% не менялся (50-testing.md); инструменты — RN (ADR-014, L3-7).'
    )
    return $rows
}

function Convert-PlatformSpec {
    param([string]$Path, [string]$Platform, [string]$Date)

    $platLabel = if ($Platform -eq 'ios') { 'iOS' } else { 'Android' }
    $text = ((Get-Content -Raw -Encoding UTF8 $Path) -replace "`r`n", "`n")
    $parts = Split-Frontmatter $text
    if (-not $parts) { return [pscustomobject]@{ Path = $Path; Status = 'skip: no frontmatter' } }

    $fm = Update-SpecFrontmatter -Fm $parts.Fm -Platform $Platform -Date $Date -Owner 'RN-Frontend Agent (AGENT-RN-018)'
    if (-not $fm) { return [pscustomobject]@{ Path = $Path; Status = 'skip: already converted' } }

    $body = Remove-NativeFences -Lines $parts.Body
    $out = New-Object System.Collections.Generic.List[string]
    $removed = New-Object System.Collections.Generic.List[string]
    $i = 0
    while ($i -lt $body.Count) {
        $line = $body[$i]
        if ($line -match '^(#{1,6})\s+(.+?)\s*$') {
            $lvl = $Matches[1].Length
            $title = $Matches[2]
            if ($title -match $nativeHeading) {
                $removed.Add($title)
                $i++
                while ($i -lt $body.Count) {
                    if ($body[$i] -match '^(#{1,6})\s' -and $Matches[1].Length -le $lvl) { break }
                    $i++
                }
                continue
            }
            if ($lvl -eq 1 -and $title -match '^(.+?) — (iOS|Android) Platform Extension$') {
                $out.Add('# ' + $Matches[1] + ' — ' + $platLabel + ' RN Overlay')
                $i++; continue
            }
            if ($title -match '^(.+?) — (iOS|Android) Platform$') {
                $out.Add('### ' + $Matches[1])
                $out.Add('')
                foreach ($r in (Get-OverlayStub -Platform $Platform)) { $out.Add($r) }
                $out.Add('')
                $i++; continue
            }
            if ($title -eq 'Screen Implementation') {
                $out.Add('## Screen Overlays (' + $platLabel + ')')
                $out.Add('')
                $out.Add('> Только различия платформы RN-клиента. Общее — в `../spec.md` (ADR-014).')
                $out.Add('')
                $i++; continue
            }
            $out.Add($line)
            $i++
            continue
        }
        $out.Add((Rewrite-NativeLine -Line $line -Plat $platLabel))
        $i++
    }

    foreach ($r in (Get-ClosingBlocks -Platform $Platform)) { $out.Add($r) }
    $out.Add('')
    $out.Add('## Out of Scope (removed sections)')
    $out.Add('')
    $out.Add('> Нативные implementation-секции удалены (ADR-014): единая реализация — `../spec.md` + код `src/mobile-rn`. Откат: тег `specs-pre-rn`.')

    $new = '---' + "`n" + ($fm.Lines -join "`n") + "`n---`n" + ($out -join "`n")
    if ($Apply) { Write-Utf8Lf -Path $Path -Text $new }
    return [pscustomobject]@{
        Path    = $Path
        Status  = 'converted'
        Version = $fm.Version
        Removed = (($removed | Sort-Object -Unique) -join ', ')
    }
}

function Remove-NativeFences {
    param([string[]]$Lines)
    $out = New-Object System.Collections.Generic.List[string]
    $skip = $false
    foreach ($l in $Lines) {
        if ($skip) {
            if ($l -match '^\s*```\s*$') { $skip = $false }
            continue
        }
        if ($l -match '^\s*```\s*(swift|kotlin|objc|java|gradle)\b') { $skip = $true; continue }
        $out.Add($l)
    }
    return $out
}

function Rewrite-NativeLine {
    param([string]$Line, [string]$Plat)
    if ($Line -match '^>\s*\*\*Platform:\*\*') {
        return '> **Платформа:** ' + $Plat + ' — RN-оверрайд (ADR-014): только различия, не отдельная реализация.'
    }
    if ($Line -match 'GIGACODE\.md') {
        return $Line -replace 'GIGACODE\.md', '.gigacode/rules/00-project.md'
    }
    if ($Line -match '^\|\s*\*\*(Platform|File Location|SwiftUI Version|Compose Version|Navigation Pattern|Icon System)\*\*\s*\|') {
        switch -Regex ($Line) {
            'File Location'      { return '| **Код** | `src/mobile-rn` (единая RN-база) |' }
            'Version\*\*'        { return ('| **Мин. версия ОС** | ' + $(if ($Plat -eq 'iOS') { 'iOS 15.1 (Expo SDK)' } else { 'Android 8.0 (API 26)' }) + ' |') }
            'Navigation Pattern' { return '| **Навигация** | `expo-router` (общая) — различия в этом файле |' }
            'Icon System'        { return ('| **Иконки** | `@expo/vector-icons` (' + $(if ($Plat -eq 'iOS') { 'Ionicons' } else { 'MaterialIcons' }) + ') |') }
            default              { return '| **Platform** | ' + $Plat + ' (RN overlay) |' }
        }
    }
    return $Line
}

function Convert-SharedSpec {
    param([string]$Path, [string]$Date)

    $text = ((Get-Content -Raw -Encoding UTF8 $Path) -replace "`r`n", "`n")
    $parts = Split-Frontmatter $text
    if (-not $parts) { return [pscustomobject]@{ Path = $Path; Status = 'skip: no frontmatter' } }

    $fm = Update-SpecFrontmatter -Fm $parts.Fm -Platform 'ios' -Date $Date -Owner 'Designer Agent'
    if (-not $fm) { return [pscustomobject]@{ Path = $Path; Status = 'skip: already converted' } }

    $rnSection = @(
        '## RN-реализация (единая кодовая база)',
        '',
        '> Стек: React Native + TypeScript, Expo SDK (Managed), expo-router (ADR-014).',
        '> Платформенные различия — в `ios/spec.md` / `android/spec.md` (оверрайды), не отдельные реализации.',
        '',
        '### Компоненты',
        '| Компонент | Экран | Примечание |',
        '|-----------|-------|------------|',
        '<!-- TODO(rn): список RN-компонентов экрана -->',
        '',
        '### Состояния',
        '| Состояние | Реализация |',
        '|-----------|-----------|',
        '| loading / empty / content / error | единый хук состояния экрана в `src/mobile-rn` |',
        '',
        '### API mapping',
        '| Действие | Метод клиента | Endpoint |',
        '|----------|---------------|----------|',
        '<!-- TODO(rn): сопоставить с api-client; streaming — SSE по ADR-013 -->',
        ''
    )

    $out = New-Object System.Collections.Generic.List[string]
    $inserted = $false
    foreach ($l in $parts.Body) {
        if (-not $inserted -and $l -match '^##\s+Support Button — Every Screen\s*$') {
            foreach ($r in $rnSection) { $out.Add($r) }
            $inserted = $true
        }
        $out.Add($l)
    }
    if (-not $inserted) { $out.Add(''); foreach ($r in $rnSection) { $out.Add($r) } }

    $new = '---' + "`n" + ($fm.Lines -join "`n") + "`n---`n" + ($out -join "`n")
    if ($Apply) { Write-Utf8Lf -Path $Path -Text $new }
    return [pscustomobject]@{ Path = $Path; Status = 'shared: +RN section'; Version = $fm.Version }
}

function Insert-Notes {
    param([string]$Path, [string[]]$Lines, [string]$AfterRegex, [string]$Marker)
    if (-not (Test-Path $Path)) { return 'skip: no file' }
    $t = ((Get-Content -Raw -Encoding UTF8 $Path) -replace "`r`n", "`n")
    if ($t.Contains($Marker)) { return 'skip: notes present' }
    $idx = $t.IndexOf($AfterRegex)
    if ($idx -lt 0) { return ('skip: anchor not found in ' + (Split-Path -Leaf $Path)) }
    $cut = $t.IndexOf("`n", $idx) + 1
    $block = "`n" + ($Lines -join "`n") + "`n"
    $new = $t.Substring(0, $cut) + $block + $t.Substring($cut)
    if ($Apply) { Write-Utf8Lf -Path $Path -Text $new }
    return 'notes: ' + $Path.Replace((Split-Path -Parent $Path), '')
}

if ($NotesFile) {
    $notes = Get-Content $NotesFile -Raw -Encoding UTF8
    $blocks = @{}
    $cur = $null
    foreach ($ln in ($notes -replace "`r`n", "`n" -split "`n")) {
        if ($ln -match '^###\s*(\S+)\s*$') { $cur = $Matches[1]; $blocks[$cur] = @(); continue }
        if ($cur) { $blocks[$cur] += $ln }
    }
    $rootN = (Resolve-Path $SpecsRoot).Path.TrimEnd('\')
    $res = @()
    foreach ($key in ($blocks.Keys | Sort-Object)) {
        $body = $blocks[$key] | Where-Object { $_ -ne '' } | ForEach-Object { $_ }
        if (-not $body) { continue }
        if ($key -match '^([a-z]+)/shared:(components|api)$') {
            $sh = Join-Path $rootN ('screens\' + $Matches[1] + '\spec.md')
            $anchor = if ($Matches[2] -eq 'components') { '### Компоненты' } else { '### API mapping' }
            $t = ((Get-Content -Raw -Encoding UTF8 $sh) -replace "`r`n", "`n")
            $marker = '<!-- TODO(rn): список RN-компонентов экрана -->'
            if ($Matches[2] -eq 'api') { $marker = '<!-- TODO(rn): сопоставить с api-client; streaming — SSE по ADR-013 -->' }
            if ($t.Contains($marker)) {
                $t2 = $t.Replace($marker, ($body -join "`n"))
                if ($Apply) { Write-Utf8Lf -Path $sh -Text $t2 }
                $res += ('shared/' + $Matches[2] + ' filled: ' + $Matches[1])
            } else { $res += ('shared/' + $Matches[2] + ' skip (no marker): ' + $Matches[1]) }
            continue
        }
        if ($key -notmatch '^([a-z]+)/(ios|android)$') { continue }
        $f = Join-Path $rootN ('screens\' + $Matches[1] + '\' + $Matches[2] + '\spec.md')
        $head = '## Feature Notes (' + $Matches[1] + ' — ' + $(if ($Matches[2] -eq 'ios') { 'iOS' } else { 'Android' }) + ')'
        $lines = @($head, '') + $body + @('')
        $res += Insert-Notes -Path $f -Lines $lines -AfterRegex '> Только различия платформы RN-клиента' -Marker $head
    }
    Write-Host ('=' * 70)
    foreach ($r in $res) { Write-Host ('  ' + $r) }
    Write-Host ('итого записей: ' + $res.Count + ' | режим: ' + $(if ($Apply) { 'APPLY' } else { 'DRY-RUN' }))
    return
}

if (-not (Test-Path $SpecsRoot)) {
    throw ('нет каталога ' + $SpecsRoot + ' — specs живёт в main с этапа E4 (ADR-017); для работы в трек-ветке specs создать worktree: git worktree add .worktrees/specs-rn specs')
}

$screens = if ($Screens.Count -gt 0) { @($Screens -join ',' -split ',' | ForEach-Object { $_.Trim() } | Where-Object { $_ }) } else {
    @(Get-ChildItem -Directory (Join-Path $SpecsRoot 'screens') | Where-Object { Test-Path (Join-Path $_.FullName 'spec.md') } | ForEach-Object { $_.Name })
}
$plats = if ($Platform -eq 'all') { @('ios', 'android') } else { @($Platform) }
$root = (Resolve-Path $SpecsRoot).Path.TrimEnd('\')
$report = @()

foreach ($s in $screens) {
    foreach ($p in $plats) {
        $f = Join-Path $root ('screens\' + $s + '\' + $p + '\spec.md')
        if (Test-Path $f) { $report += Convert-PlatformSpec -Path $f -Platform $p -Date $Date }
    }
    if ($IncludeShared) {
        $sh = Join-Path $root ('screens\' + $s + '\spec.md')
        if (Test-Path $sh) { $report += Convert-SharedSpec -Path $sh -Date $Date }
    }
}

Write-Host ('=' * 70)
Write-Host ('specs: ' + $root)
Write-Host ('screens: ' + ($screens -join ', ') + ' | platforms: ' + ($plats -join ', ') + ' | shared: ' + $IncludeShared)
Write-Host ('-' * 70)
foreach ($r in $report) {
    Write-Host ($r.Status.PadRight(22) + ' ' + $r.Path.Replace($root, ''))
    if ($r.Removed) { Write-Host ('   снято секций: ' + $r.Removed) }
}
Write-Host ('-' * 70)
Write-Host ('итого файлов: ' + $report.Count + ' | режим: ' + $(if ($Apply) { 'APPLY (записано)' } else { 'DRY-RUN (без записи; добавь -Apply)' }))
