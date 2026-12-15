<#
.SYNOPSIS
    Машинный контроль целостности указателей и навигации (TD-22, зона Z2 трека SDD v2.1.0).

.DESCRIPTION
    Читает нормативные и индексные носители, извлекает пути-кандидаты и классифицирует каждый:
      ok        — путь существует в рабочем дереве main
      planned   — заранее объявленный носитель будущего этапа (allowlist)
      track     — путь живёт в трек-ветке (печатается ветка)
      moved     — файл найден по имени в main (то есть переехал — нужен новый путь)
      dangling  — не найдено нигде (нарушение)
      external  — вне-репозиторный путь (~/, %VAR%, C:\, http) — не проверяется

    Допустительно:
      -Hub      — проверка наличия и обязательных разделов NAVIGACIYA.md
      -Dup      — проверка, что таблица «где живёт информация» не продублирована (RULE-7)
      -Baseline — сравнение dangling с зафиксированным снимком; рост = ненулевой exit

.PARAMETER FailOnLiveDangling
    Режим CI-гейта `nav-audit`: выход 2 при любом dangling в сканируемых носителях.
#>
[CmdletBinding()]
param(
    [string[]]$Scan = @(),
    [string]$Root = (Split-Path -Parent $PSScriptRoot),
    [string]$Baseline = '',
    [switch]$Hub,
    [switch]$Dup,
    [switch]$FailOnLiveDangling,
    [switch]$Quiet
)

$ErrorActionPreference = 'Stop'

# --- сканируемые носители -----------------------------------------------------
if (-not $Scan) {
    $Scan = @(
        (Join-Path $Root 'README.md'),
        (Join-Path $Root 'ADR-INDEX.md'),
        (Join-Path $Root 'specs/INDEX.md'),
        (Join-Path $Root 'NAVIGACIYA.md'),
        (Join-Path $Root '.gigacode/framework.md')
    )
    $Scan += @(Get-ChildItem -Path (Join-Path $Root '.gigacode/rules') -Filter *.md | ForEach-Object FullName)
}

$trackBranches = @('specs', 'src/backend', 'src/web', 'src/mobile', 'track/marketing-investor')

# --- allowlist: носители, объявленные как плановые (framework.md §Проверка) -----
$planned = @(
    '^NAVIGACIYA\.md$',
    '^docs/agent-runs(/.*)?$',
    '^docs/escalations(/.*)?$',
    '^skills(/.*)?$',
    '^scripts/collect-usage\.ps1$',
    '^logs/sources(/.*)?$',
    '^src/mobile-rn(/.*)?$',
    '^docs/archive/legacy/navigators-2026-11(/.*)?$',
    '^docs/archive/design-native-impl/.*$',
    '^specs/changes(/.*)?$',
    '^\.gigacode/plans/.*\.plan\.md$',
    '^infrastructure/SECRETS-REGISTRY\.md$',
    '^logs/session-task-registry\.csv$',
    '^logs/session-task-map\.csv$',
    '^\.gitverse(/.*)?$',
    '^docs/why/unified-navigation-hub\.md$',
    '^docs/archive/reorg-2026-12/navigators-move\.md$',
    '^src/backend(/.*)?$',
    '^src/web(/.*)?$',
    '^infrastructure(/.*)?$',
    '^(spec|web/spec|ios/spec|android/spec)\.md$',
    '^(SKILL|passport|tests|contract)\.md$',
    '^ADR-NNN',                                    # конвенция именования ADR (плейсхолдер)
    '^templates/ADR-template\.md$',                # «если будет создан» — не норма
    '^\.?markdownlint',                            # конфиг внешнего линтера в примере команды
    '^Бизнес-требования_'                         # иллюстративный пример RULE-2
)

$ext = 'md|yaml|yml|json|jsonl|csv|ps1|psm1|py|sh|txt|html|pptx|docx|xlsx|puml|bin|properties'
$rxToken = [regex]("(?<![\w./-])(?:\.\/)?\.?[\p{L}\p{N}][\p{L}\p{N}._-]*(?:/[\p{L}\p{N}._-]+)*\.(?:$ext)")
$rxExternal = [regex]'^(~|%|[A-Za-z]:[\\/]|https?://|\$)'
# вне-репозиторные файлы клиента/IDE (их существование в репозитории не проверяется)
$rxKnownExternal = [regex]'^(usage_record\.jsonl?|settings\.json(\..*)?|mcp-secrets-v2\.bin|gigaide\.properties|device_id|tip_history\.json|output-language\.md|audit\.log)$'
# ASCII-дерева и иллюстративные строки — не нормативные пути
$rxTreeLine = [regex]'[\u2502\u251C\u2514\u2500]'

# кэш индекса main и трек-веток (по одному git-вызову на носитель)
$mainFiles = @(git -C $Root ls-files)
$leafMap = @{}
foreach ($f in $mainFiles) {
    $leaf = ($f -split '/')[-1]
    if (-not $leafMap.ContainsKey($leaf)) { $leafMap[$leaf] = $f }
}
$branchTrees = @{}
foreach ($b in $trackBranches) {
    $branchTrees[$b] = [System.Collections.Generic.HashSet[string]]::new()
    foreach ($f in @(git -C $Root ls-tree -r --name-only $b 2>$null)) { [void]$branchTrees[$b].Add($f) }
}

$result = [ordered]@{ ok = 0; planned = 0; track = 0; moved = 0; shortref = 0; dangling = 0; external = 0 }
$lists  = @{ track = @(); moved = @(); shortref = @(); dangling = @() }
$seen   = @{}

foreach ($file in $Scan) {
    if (-not (Test-Path -LiteralPath $file)) { continue }
    $lines = Get-Content -LiteralPath $file -Encoding UTF8
    if (-not $lines) { continue }
    $relFile = ($file -replace ([regex]::Escape($Root + [IO.Path]::DirectorySeparatorChar)), '') -replace '\\', '/'
    $dirFile = Split-Path -Path $file -Parent

    foreach ($line in $lines) {
        if ($line -match $rxTreeLine) { continue }   # дерево каталога в листинге
        if ($line -match '❌') { continue }        # иллюстративные примеры (RULE-2)
        foreach ($m in $rxToken.Matches($line)) {
            $cand = $m.Value.Trim().TrimEnd('.')
            if ($cand -match '^\./') { $cand = $cand.Substring(2) }   # относительный префикс убираем, ведущую точку каталога — нет
            if ($cand -match '^https?://') { continue }
            if ($cand -match '^-') { continue }                       # фрагменты вида -ios.yaml
            if ($cand -match '^\.[^/]*$') { continue }                # dot-file без каталога (.markdownlint-cli2.yaml)
            if ($cand -match '^[\d._-]+\.md$') { continue }   # «001…018.md» — разрыв диапазона
            if ($cand -match '[*?<>]') { continue }           # шаблоны и глобы
            $key = "$relFile|$cand"
            if ($seen.ContainsKey($key)) { continue }
            $seen[$key] = $true

            if ($cand -match $rxExternal) { $result.external++; continue }
            $leafOnly = ($cand -split '/')[-1]
            if ($rxKnownExternal.IsMatch($leafOnly)) { $result.external++; continue }
            $rel = ($cand -replace '^\./', '')

            $isPlanned = $false
            foreach ($p in $planned) { if ($rel -match $p) { $isPlanned = $true; break } }
            if ($isPlanned) { $result.planned++; continue }

            if (Test-Path -LiteralPath (Join-Path $Root ($rel -replace '/', [IO.Path]::DirectorySeparatorChar))) {
                $result.ok++; continue
            }
            # ссылается на соседа по каталогу (норма: пути внутри .gigacode/rules пишутся именем файла)
            if (Test-Path -LiteralPath (Join-Path $dirFile $leafOnly)) { $result.ok++; continue }

            $found = $null
            foreach ($b in $trackBranches) {
                if ($branchTrees[$b].Contains($rel) -or $branchTrees[$b].Contains($leafOnly)) { $found = $b; break }
            }
            if ($found) { $result.track++; $lists.track += "$relFile :: $rel [$found]"; continue }

            if ($leafMap.ContainsKey($leafOnly)) {
                $target = $leafMap[$leafOnly]
                $archived = $target -match '^(backups|docs/archive)/'
                $hasDir = $rel -match '/'
                if (-not $hasDir -and -not $archived) {
                    $result.shortref++; $lists.shortref += "$relFile :: $rel -> $target"; continue
                }
                $result.moved++; $lists.moved += "$relFile :: $rel -> $target"; continue
            }

            $result.dangling++; $lists.dangling += "$relFile :: $rel"
        }
    }
}

# --- -Hub: хаб навигации и его обязательные разделы ---------------------------
$hubStatus = 'skipped'
$hubSections = @('Старт здесь', 'Ярусы', 'Частотность', 'Тематические', 'Каталог',
                 'Ветки', 'Реестр переносов', 'Чем проверяется', 'Что не читать')
if ($Hub -or (Test-Path -LiteralPath (Join-Path $Root 'NAVIGACIYA.md'))) {
    $hubPath = Join-Path $Root 'NAVIGACIYA.md'
    if (-not (Test-Path -LiteralPath $hubPath)) {
        $hubStatus = 'absent(planned Z3)'
    } else {
        $hubText = Get-Content -LiteralPath $hubPath -Raw -Encoding UTF8
        $missing = @($hubSections | Where-Object { $hubText -notlike "*$_*" })
        $hubStatus = if ($missing.Count -eq 0) { 'ok' } else { "missing=$($missing -join ', ')" }
    }
}

# --- -Dup: единственный источник карты носителей (RULE-7) ---------------------
$dupCarriers = @()
foreach ($f in $Scan) {
    if (-not (Test-Path -LiteralPath $f)) { continue }
    $t = Get-Content -LiteralPath $f -Encoding UTF8
    # нормативная карта = заголовок раздела «Где живёт информация» либо таблица «Артефакт | Путь | Владелец»
    $isHeadingMap = @($t | Where-Object { $_ -match '^#{1,6}\s.*[\u0413г]де жив\u0451т информация' }).Count
    $isTableMap   = @($t | Where-Object { $_ -match '^\|\s*Артефакт\s*\|\s*Путь\s*\|\s*Владелец\s*\|' }).Count
    if ($isHeadingMap -gt 0 -or $isTableMap -gt 0) {
        $dupCarriers += (($f -replace ([regex]::Escape($Root + [IO.Path]::DirectorySeparatorChar)), '') -replace '\\', '/')
    }
}
$dupStatus = "carrier-maps=$($dupCarriers.Count) [$($dupCarriers -join ', ')]"

# --- вывод --------------------------------------------------------------------
$sum = "SUMMARY scanned=$($Scan.Count) ok=$($result.ok) planned=$($result.planned) track=$($result.track) moved=$($result.moved) shortref=$($result.shortref) dangling=$($result.dangling) external=$($result.external) hub=$hubStatus $dupStatus"
if (-not $Quiet) {
    if ($lists.dangling.Count) { "`nDANGLING (нарушение):"; $lists.dangling | ForEach-Object { "  $_" } }
    if ($lists.moved.Count)    { "`nMOVED (путь с каталогом перестал существовать — обновить):"; $lists.moved | ForEach-Object { "  $_" } }
    if ($lists.shortref.Count) { "`nSHORTREF (ссылка именем файла без каталога — работает, но не точная):"; $lists.shortref | ForEach-Object { "  $_" } }
    if ($lists.track.Count)    { "`nTRACK (живёт в трек-ветке — допустимо с указанием носителя):"; $lists.track | ForEach-Object { "  $_" } }
}
$sum

$exit = 0
if ($FailOnLiveDangling -and $result.dangling -gt 0) { $exit = 2 }
if ($dupCarriers.Count -gt 1) { $exit = 4 }
if ($hubStatus -like 'missing=*') { if ($exit -eq 0) { $exit = 3 } }

if ($Baseline) {
    if (Test-Path -LiteralPath $Baseline) {
        $prev = (Select-String -LiteralPath $Baseline -Pattern '^dangling=(\d+)' | Select-Object -Last 1)
        if ($prev) {
            $prevN = [int]$prev.Matches[0].Groups[1].Value
            if ($result.dangling -gt $prevN) {
                Write-Host "BASELINE REGRESSION: dangling $prevN -> $($result.dangling)"
                $exit = 2
            } else {
                Write-Host "BASELINE OK: dangling $prevN -> $($result.dangling)"
            }
        }
    } else {
        Set-Content -LiteralPath $Baseline -Value "dangling=$($result.dangling) moved=$($result.moved) track=$($result.track) planned=$($result.planned) ok=$($result.ok)" -Encoding utf8
        Write-Host "BASELINE written: $Baseline"
    }
}

exit $exit
