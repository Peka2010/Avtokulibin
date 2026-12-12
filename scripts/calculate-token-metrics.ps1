# calculate-token-metrics.ps1 — Calculate token metrics M1-M10 from CSV
#
# Source: TOKEN-METRICS.md
# Input: logs/token-consumption.csv
# Output: logs/token-metrics-calculation.csv, logs/session-task-map.csv (audit)
#
# Метрики (10 штук):
# M1::TOTAL_LIFETIME_TOKENS — общее потребление с начала проекта
# M2::TOKENS_PER_SESSION — потребление за одну сессию
# M3::TOKENS_PER_STORY_POINT — токены на один SP (git-auto-extraction)
# M4::TOKENS_PER_AGENT_ROLE_PER_SP[role] — токены ролью на SP (role = scope-маппинг коммитов, решение PO 2026-12-11)
# M5::AVG_TOKENS_PER_AGENT_PER_SP — среднее по ненулевым ролям M4
# M6::TOKENS_PER_TASK — токены на одну задачу (git-auto-extraction)
# M7::TOKENS_PER_HOUR — токены проекта в час
# M8/M9/M10 — N/A до запуска Backend-логирования (PLAN-TRIGGER-01)
#
# Привязка сессия→задача→роль→SP:
#   1. День строки CSV; коммиты main за день.
#   2. Роль коммита: префикс task-ID > type(scope) > Unassigned (таблицы ниже,
#      синхронизированы с 10-roles.md; изменение таблиц — правка здесь И в TOKEN-METRICS.md).
#   3. Токены сессии делятся между ролями пропорционально числу коммитов роли в окне.
#   4. Задача (ID) закрепляется за ролью первого коммита, упомянувшего ID (--reverse).
#   5. M3 = токены тегированных сессий / SP уникальных задач;
#      M4[role] = токены роли / SP задач роли; M5 = среднее ненулевых M4;
#      M6 = токены / уникальные задачи.
#   Аудит: logs/session-task-map.csv.
#
# Usage: pwsh -File scripts/calculate-token-metrics.ps1

$ErrorActionPreference = "Stop"

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$CsvFile = Join-Path $RepoRoot "logs/token-consumption.csv"
$OutputDir = Join-Path $RepoRoot "logs"
$OutputFile = Join-Path $OutputDir "token-metrics-calculation.csv"
$MapFile = Join-Path $OutputDir "session-task-map.csv"

if (-not (Test-Path $CsvFile)) {
    Write-Warning "CSV file not found: $CsvFile. Creating empty metrics file."
    "metric_id,metric_name,value,unit" | Set-Content -Path $OutputFile -Encoding UTF8
    Write-Host "Created empty metrics file: $OutputFile"
    exit 0
}

$data = Import-Csv -Path $CsvFile

$totalTokens = ($data | Measure-Object -Property total_tokens -Sum).Sum
$sessionCount = $data.Count

# ---------- 1. ID → SP маппинги из репозитория ----------
$spMap = @{}

$scopeFile = Join-Path $RepoRoot ".gigacode/rules/20-scope.md"
if (Test-Path $scopeFile) {
    foreach ($line in Get-Content $scopeFile) {
        if ($line -match "^\|\s*(G-\d+)\s*\|") {
            $fields = $line.Split("|")
            if ($fields.Count -ge 5 -and $fields[4].Trim() -match "^\d+$") {
                $spMap[$fields[1].Trim()] = [int]$fields[4].Trim()
            }
        }
    }
}

$tdFile = Join-Path $RepoRoot ".gigacode/rules/70-techdebt.md"
if (Test-Path $tdFile) {
    foreach ($line in Get-Content $tdFile) {
        if ($line -match "^\|\s*(TD-\d+)\s*\|") {
            $fields = $line.Split("|")
            if ($fields.Count -ge 5 -and $fields[4].Trim() -match "^\d+$") {
                $spMap[$fields[1].Trim()] = [int]$fields[4].Trim()
            }
        }
    }
}

$bugsFile = Join-Path $RepoRoot ".gigacode/rules/60-defects.md"
if (Test-Path $bugsFile) {
    $currentBug = $null
    foreach ($line in Get-Content $bugsFile) {
        if ($line -match "^###\s+(B-BUG-\d+)") { $currentBug = $Matches[1] }
        if ($currentBug -and $line -match "SP Estimate:\*\*\s*(\d+)\s*SP") {
            $spMap[$currentBug] = [int]$Matches[1]
            $currentBug = $null
        }
    }
}

# ---------- 2. Маппинг задача/коммит → роль (10-roles.md) ----------
$prefixRole = @{
    "FE"    = "Web-Frontend"
    "BE"    = "Implementer"
    "IOS"   = "Implementer"
    "AND"   = "Implementer"
    "QA"    = "Tester"
    "DEVOPS" = "SRE-Engineer"
    "DB"    = "Data-Engineer"
    "DATA"  = "Data-Engineer"
    "G"     = "Implementer"
    "TD"    = "TechDebt-Owner"
    "B-BUG" = "Defect-Owner"
    "PLAN"  = "Planner"
}
$scopeRole = @{
    "checkpoint" = "Process-Owner"; "repo" = "Process-Owner"; "metrics" = "Process-Owner"
    "retro" = "Process-Owner"; "process" = "Process-Owner"
    "rules" = "Architect"; "specs" = "Architect"; "api" = "Architect"; "data-model" = "Architect"
    "planning" = "Planner"; "scope" = "Planner"; "sprint" = "Planner"; "backlog" = "Planner"
    "backend" = "Implementer"; "be" = "Implementer"; "src/backend" = "Implementer"
    "web" = "Web-Frontend"; "ui" = "Web-Frontend"; "frontend" = "Web-Frontend"; "src/web" = "Web-Frontend"
    "mobile" = "Implementer"; "ios" = "Implementer"; "android" = "Implementer"
    "test" = "Tester"; "tests" = "Tester"; "qa" = "Tester"; "defects" = "Tester"
    "techdebt" = "TechDebt-Owner"; "debt" = "TechDebt-Owner"
    "infra" = "SRE-Engineer"; "ci" = "SRE-Engineer"; "deploy" = "SRE-Engineer"
    "scripts" = "SRE-Engineer"; "config" = "SRE-Engineer"
    "release" = "Release-Manager"; "perf" = "Performance-Engineer"
    "data" = "Data-Engineer"; "migration" = "Data-Engineer"; "kb" = "Data-Engineer"
}

$taskRegex = "(?:FE|BE|IOS|AND|QA|DEVOPS|DB|DATA)-\d{2}-\d{2}|G-\d{1,2}\b|TD-\d{1,2}\b|B-BUG-\d{1,3}\b|PLAN-[A-Z]+-\d{2}\b"

function Get-CommitRole([string]$msg) {
    if ($msg -match "^(?:[a-f0-9]{7,40}\s+)?\w+!?(?:\(([^)]*)\))?") { $scope = $Matches[1] } else { $scope = $null }
    if ($scope -and $scopeRole.ContainsKey($scope)) { return $scopeRole[$scope] }
    $m = [regex]::Match($msg, $taskRegex)
    if ($m.Success) {
        $p = ($m.Value -split "-")[0]
        if ($p -eq "B") { $p = "B-BUG" }
        if ($prefixRole.ContainsKey($p)) { return $prefixRole[$p] }
    }
    return "Unassigned"
}

# ---------- 3. Проход по сессиям ----------
# Реестр сессия→задачи (B-BUG-55): второй источник привязки, когда ID нет в сообщениях коммитов
$registry = @{}
$regFile = Join-Path $OutputDir "session-task-registry.csv"
if (Test-Path $regFile) {
    foreach ($rr in (Import-Csv -Path $regFile)) {
        $d = ($rr.session_date -as [string]).Substring(0, 10)
        foreach ($tid in ($rr.task_ids -split ";")) {
            $t = $tid.Trim()
            if ($t -and $t -match $taskRegex) {
                if (-not $registry.ContainsKey($d)) { $registry[$d] = @() }
                $registry[$d] += $t
            }
        }
    }
}

$allTasks = New-Object System.Collections.Generic.HashSet[string]
$taskSP = @{}
$roleTokens = @{}
$roleTaskSP = @{}
$mapRows = @()
$taggedTokens = 0

foreach ($row in $data) {
    $day = $row.date.Substring(0, 10)
    $commits = @()
    if (Test-Path (Join-Path $RepoRoot ".git")) {
        $out = git -C $RepoRoot log main --reverse --since="$day 00:00:00" --until="$day 23:59:59" --pretty=format:"%h %s" 2>$null
        $commits = @($out | Where-Object { $_ })
    }
    $tokens = [long]$row.total_tokens

    $ids = @(); $roleCount = @{}
    foreach ($c in $commits) {
        $role = Get-CommitRole $c
        if (-not $roleCount.ContainsKey($role)) { $roleCount[$role] = 0 }
        $roleCount[$role]++
        foreach ($m in [regex]::Matches($c, $taskRegex)) {
            $ids += $m.Value
            if (-not $taskSP.ContainsKey($m.Value)) {
                $taskSP[$m.Value] = $role           # задача за ролью первого упоминания
                if ($spMap.ContainsKey($m.Value)) {
                    if (-not $roleTaskSP.ContainsKey($role)) { $roleTaskSP[$role] = 0 }
                    $roleTaskSP[$role] += $spMap[$m.Value]
                }
            }
        }
    }
    if ($commits.Count -gt 0) {
        foreach ($role in $roleCount.Keys) {
            if (-not $roleTokens.ContainsKey($role)) { $roleTokens[$role] = 0 }
            $roleTokens[$role] += [math]::Round($tokens * $roleCount[$role] / $commits.Count, 2)
        }
    }

    # Registry: add task IDs for this date (role by prefix mapping, SP into roleTaskSP)
    if ($registry.ContainsKey($day)) {
        foreach ($rid in $registry[$day]) {
            if ($ids -notcontains $rid) { $ids += $rid }
            if (-not $taskSP.ContainsKey($rid)) {
                $p = ($rid -split "-")[0]; if ($p -eq "B") { $p = "B-BUG" }
                $rRole = if ($prefixRole.ContainsKey($p)) { $prefixRole[$p] } else { "Unassigned" }
                $taskSP[$rid] = $rRole
                if ($spMap.ContainsKey($rid)) {
                    if (-not $roleTaskSP.ContainsKey($rRole)) { $roleTaskSP[$rRole] = 0 }
                    $roleTaskSP[$rRole] += $spMap[$rid]
                }
            }
        }
    }

    $ids = @($ids | Select-Object -Unique)
    $sp = 0
    foreach ($id in $ids) { if ($spMap.ContainsKey($id)) { $sp += $spMap[$id] } }
    if ($sp -gt 0) { $taggedTokens += $tokens }
    foreach ($id in $ids) { [void]$allTasks.Add($id) }

    $rolesDesc = ($roleCount.Keys | Sort-Object | ForEach-Object { "$($_):$($roleCount[$_])" }) -join "+"
    $mapRows += "$day,$($row.task_id),$($ids -join ';'),$sp,$tokens,$($commits.Count),`"$rolesDesc`""
}

"session_date,giga_session_id,task_ids,sp_total,total_tokens,commits_in_window,role_split" |
    Set-Content -Path $MapFile -Encoding UTF8
foreach ($mr in $mapRows) { Add-Content -Path $MapFile -Value $mr -Encoding UTF8 }

# ---------- 4. Метрики ----------
$m1 = $totalTokens
$m2 = if ($sessionCount -gt 0) { [math]::Round($totalTokens / $sessionCount, 2) } else { 0 }

$totalSP = 0
foreach ($t in $allTasks) { if ($spMap.ContainsKey($t)) { $totalSP += $spMap[$t] } }
$m3 = if ($totalSP -gt 0) { [math]::Round($taggedTokens / $totalSP, 2) } else { 0 }

# M4 per role (роль из git-атрибуции)
$m4 = @{}
foreach ($role in $roleTokens.Keys) {
    if ($role -eq "Unassigned") { continue }
    $rSP = if ($roleTaskSP.ContainsKey($role)) { $roleTaskSP[$role] } else { 0 }
    $m4[$role] = if ($rSP -gt 0) { [math]::Round($roleTokens[$role] / $rSP, 2) } else { 0 }
}
$nonZero = @($m4.Values | Where-Object { $_ -gt 0 })
$m5 = if ($nonZero.Count -gt 0) { [math]::Round(($nonZero | Measure-Object -Average).Average, 2) } else { 0 }

$uniqueTasks = @($allTasks | Where-Object { $_ -ne "" })
if ($uniqueTasks.Count -gt 0) {
    $m6 = [math]::Round($totalTokens / $uniqueTasks.Count, 2)
} else {
    $m6 = $m2
    Write-Warning "M6: task IDs not found in commit messages; fallback = tokens per session."
}

$dates = $data.date | Where-Object { $_ -ne "" } | Sort-Object
if ($dates.Count -gt 1) {
    $firstDate = [DateTime]::Parse($dates[0])
    $lastDate = [DateTime]::Parse($dates[-1])
    $hours = [math]::Max(($lastDate - $firstDate).TotalHours, 1)
    $m7 = [math]::Round($totalTokens / $hours, 2)
} else {
    $m7 = $totalTokens
}

$m8 = "N/A (requires diagnosis-specific logging)"
$m9 = "N/A (requires KB cache logging)"
$m10 = "N/A (requires data volume logging)"

# ---------- 5. Финансовый контур (₽) — logs/pricing.csv ----------
$pricingFile = Join-Path $OutputDir "pricing.csv"
$priceBySource = @{}
$priceNote = @()
if (Test-Path $pricingFile) {
    $pricing = Import-Csv -Path $pricingFile
    foreach ($srcName in @("GigaChat", "GigaCode")) {
        $rows = @($pricing | Where-Object { $_.source -eq $srcName -and $_.kind -eq "generation" -and $_.price_rub_per_1k_tokens -ne "TBD" })
        $d = @($rows | Where-Object { $_.note -like "default=1*" }) | Select-Object -First 1
        if (-not $d -and $rows.Count -gt 0) { $d = $rows[0] }
        if ($d) {
            $priceBySource[$srcName] = [double]$d.price_rub_per_1k_tokens
            $priceNote += "$($srcName)=$($d.price_rub_per_1k_tokens) RUB/1K ($($d.model))"
        } else {
            $priceNote += "$srcName=TBD"
        }
    }
}
# Тарифы единые за токен (prompt/completion не различаются).
$costBackend = 0.0
$costGigaCode = 0.0
foreach ($row in $data) {
    $src = if ($row.source -eq "Backend") { "GigaChat" } elseif ($row.source -eq "GigaCode") { "GigaCode" } else { $null }
    if ($src -and $priceBySource.ContainsKey($src)) {
        $c = ([long]$row.total_tokens / 1000.0) * $priceBySource[$src]
        if ($src -eq "GigaChat") { $costBackend += $c } else { $costGigaCode += $c }
    }
}
$c1  = [math]::Round($costBackend + $costGigaCode, 2)
$c1a = [math]::Round($costGigaCode, 2)
$c1b = [math]::Round($costBackend, 2)

# ---------- 6. Запись результатов ----------
"metric_id,metric_name,value,unit" | Set-Content -Path $OutputFile -Encoding UTF8
"M1::TOTAL_LIFETIME_TOKENS,$m1,tokens" | Add-Content -Path $OutputFile -Encoding UTF8
"M2::TOKENS_PER_SESSION,$m2,tokens/session" | Add-Content -Path $OutputFile -Encoding UTF8
"M3::TOKENS_PER_STORY_POINT,$m3,tokens/SP" | Add-Content -Path $OutputFile -Encoding UTF8
foreach ($role in ($m4.Keys | Sort-Object)) {
    "M4::TOKENS_PER_AGENT_ROLE_PER_SP[$role],$($m4[$role]),tokens/role/SP" | Add-Content -Path $OutputFile -Encoding UTF8
}
"M5::AVG_TOKENS_PER_AGENT_PER_SP,$m5,tokens/agent/SP" | Add-Content -Path $OutputFile -Encoding UTF8
"M6::TOKENS_PER_TASK,$m6,tokens/task" | Add-Content -Path $OutputFile -Encoding UTF8
"M7::TOKENS_PER_HOUR,$m7,tokens/hour" | Add-Content -Path $OutputFile -Encoding UTF8
"M8::TOKENS_PER_DIAGNOSIS_REQUEST,$m8,tokens/req" | Add-Content -Path $OutputFile -Encoding UTF8
"M9::TOKENS_PER_DIAGNOSIS_WITH_KB_CACHE,$m9,tokens/req" | Add-Content -Path $OutputFile -Encoding UTF8
"M10::DATA_VOLUME_PER_DIAGNOSIS,$m10,bytes/req" | Add-Content -Path $OutputFile -Encoding UTF8
"C1::LIFETIME_COST_RUB,$c1,₽ ($($priceNote -join '; '))" | Add-Content -Path $OutputFile -Encoding UTF8
"C1a::COST_GIGACODE_RUB,$c1a,₽" | Add-Content -Path $OutputFile -Encoding UTF8
"C1b::COST_BACKEND_RUB,$c1b,₽" | Add-Content -Path $OutputFile -Encoding UTF8

# ---------- 7. Отчёт ----------
$taggedSessions = @($mapRows | Where-Object { (($_ -split ",")[2] -ne "" ) }).Count
Write-Host "Metrics calculated: $OutputFile"
Write-Host "  M1 (Total): $m1 tokens"
Write-Host "  M2 (Per session): $m2 tokens"
Write-Host "  M3 (Per SP): $m3 tokens/SP  [tagged tokens=$taggedTokens, total SP=$totalSP]"
Write-Host "  M4 (by role): $($m4.Count) roles attributed"
foreach ($role in ($m4.Keys | Sort-Object)) { Write-Host "      $role = $($m4[$role]) tokens/SP (tokens=$($roleTokens[$role]))" }
Write-Host "  M5 (avg by role): $m5 tokens/agent/SP"
Write-Host "  M6 (Per task): $m6 tokens (unique tasks: $($uniqueTasks.Count))"
Write-Host "  M7 (Per hour): $m7 tokens"
Write-Host "Audit map: $MapFile  [ID→SP: $($spMap.Count), coverage: $taggedSessions/$sessionCount sessions]"
Write-Host "  C1 (₽): $c1  [$c1a GigaCode + $c1b Backend]  ($($priceNote -join '; '))"
