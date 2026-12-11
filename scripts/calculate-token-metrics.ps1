# calculate-token-metrics.ps1 — Calculate token metrics M1-M10 from CSV
#
# Source: TOKEN-METRICS.md
# Input: logs/token-consumption.csv
# Output: logs/token-metrics-calculation.csv, logs/session-task-map.csv (audit)
#
# Метрики (10 штук):
# M1::TOTAL_LIFETIME_TOKENS — общее потребление с начала проекта
# M2::TOKENS_PER_SESSION — потребление за одну сессию
# M3::TOKENS_PER_STORY_POINT — токены на один SP (git-auto-extraction, B-BUG-54 follow-up)
# M4::TOKENS_PER_AGENT_ROLE_PER_SP[role] — токены ролью на SP
# M5::AVG_TOKENS_PER_AGENT_PER_SP — среднее на агента на SP
# M6::TOKENS_PER_TASK — токены на одну задачу (git-auto-extraction)
# M7::TOKENS_PER_HOUR — токены проекта в час
# M8::TOKENS_PER_DIAGNOSIS_REQUEST — токены на запрос диагностики
# M9::TOKENS_PER_DIAGNOSIS_WITH_KB_CACHE — токены диагностики с KB
# M10::DATA_VOLUME_PER_DIAGNOSIS — объём данных на диагностику
#
# M3/M6 привязка сессия→задача→SP (решение PO 2026-12-11, "авто-извлечение из git"):
#   1. Для каждой строки CSV берётся календарный день сессии.
#   2. git log main за этот день; из сообщений извлекаются ID задач:
#      FE/BE/IOS/AND/QA/DEVOPS-XX-YY, G-NN, TD-NN, B-BUG-NNN.
#   3. SP берутся из маппингов репозитория: 20-scope.md (G-*),
#      70-techdebt.md (TD-*), 60-defects.md (SP Estimate у B-BUG-*).
#   4. M3 = sum(total_tokens сессий с SP>0) / sum(SP уникальных задач за весь период).
#      M6 = sum(total_tokens) / count(уникальных task_id). Если задач нет —
#      fallback на старый расчёт (сессия=задача) с предупреждением.
#   Аудит: logs/session-task-map.csv — по каждой сессии: task_ids, sp_total, коммиты.
#   Правило тегирования коммитов: TOKEN-METRICS.md §Связь сессия→задача→SP.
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
$uniqueRoles = @($data.role | Where-Object { $_ -ne "" } | Select-Object -Unique)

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

# ---------- 2. Сессия → задачи из git log ----------
$taskRegex = "(?:FE|BE|IOS|AND|QA|DEVOPS|UI)-\d{2}-\d{2}|G-\d{1,2}\b|TD-\d{1,2}\b|B-BUG-\d{1,3}\b"
$allTasks = New-Object System.Collections.Generic.HashSet[string]
$mapRows = @()
$taggedTokens = 0
$taggedSP = 0
$seenSP = @{}

foreach ($row in $data) {
    $day = $row.date.Substring(0, 10)
    $commits = @()
    $ids = @()
    if (Test-Path (Join-Path $RepoRoot ".git")) {
        $out = git -C $RepoRoot log main --since="$day 00:00:00" --until="$day 23:59:59" --pretty=format:"%h %s" 2>$null
        $commits = @($out | Where-Object { $_ })
        foreach ($c in $commits) {
            foreach ($m in [regex]::Matches($c, $taskRegex)) { $ids += $m.Value }
        }
    }
    $ids = @($ids | Select-Object -Unique)
    $sp = 0
    foreach ($id in $ids) { if ($spMap.ContainsKey($id)) { $sp += $spMap[$id] } }

    $tokens = [long]$row.total_tokens
    if ($sp -gt 0) {
        $taggedTokens += $tokens
        foreach ($id in $ids) {
            if ($spMap.ContainsKey($id) -and -not $seenSP.ContainsKey($id)) {
                $seenSP[$id] = $spMap[$id]
                $taggedSP += $spMap[$id]
            }
        }
    }
    foreach ($id in $ids) { [void]$allTasks.Add($id) }

    $mapRows += "$day,$($row.task_id),$($ids -join ';'),$sp,$tokens,$($commits.Count)"
}

"session_date,giga_session_id,task_ids,sp_total,total_tokens,commits_in_window" |
    Set-Content -Path $MapFile -Encoding UTF8
foreach ($mr in $mapRows) { Add-Content -Path $MapFile -Value $mr -Encoding UTF8 }

# ---------- 3. Метрики ----------
$m1 = $totalTokens

$m2 = if ($sessionCount -gt 0) { [math]::Round($totalTokens / $sessionCount, 2) } else { 0 }

# M3: токены тегированных сессий / суммарный SP уникальных тегированных задач
$m3 = if ($taggedSP -gt 0) { [math]::Round($taggedTokens / $taggedSP, 2) } else { 0 }

# M4: tokens per role per SP (роль из CSV; SP пока нет → 0, закрытие — следующий шаг PO)
$roleMetrics = @{}
foreach ($role in $uniqueRoles) {
    $roleData = $data | Where-Object { $_.role -eq $role }
    $roleTokens = ($roleData | Measure-Object -Property total_tokens -Sum).Sum
    $roleSP = 0
    if ($roleSP -gt 0) { $roleMetrics[$role] = [math]::Round($roleTokens / $roleSP, 2) }
    else { $roleMetrics[$role] = 0 }
}

# M5
$avgTokensPerAgent = if ($uniqueRoles.Count -gt 0) { [math]::Round($m1 / $uniqueRoles.Count, 2) } else { 0 }

# M6: токены на уникальную задачу; fallback: сессия=задача
$uniqueTasks = @($allTasks | Where-Object { $_ -ne "" })
if ($uniqueTasks.Count -gt 0) {
    $m6 = [math]::Round($totalTokens / $uniqueTasks.Count, 2)
} else {
    $m6 = if ($sessionCount -gt 0) { [math]::Round($totalTokens / $sessionCount, 2) } else { 0 }
    Write-Warning "M6: task IDs not found in commit messages; fallback = tokens per session."
}

# M7
$dates = $data.date | Where-Object { $_ -ne "" } | Sort-Object
if ($dates.Count -gt 1) {
    $firstDate = [DateTime]::Parse($dates[0])
    $lastDate = [DateTime]::Parse($dates[-1])
    $hours = [math]::Max(($lastDate - $firstDate).TotalHours, 1)
    $m7 = [math]::Round($totalTokens / $hours, 2)
} else {
    $m7 = $totalTokens
}

# M8-M10: Placeholder (require diagnosis-specific data)
$m8 = "N/A (requires diagnosis-specific logging)"
$m9 = "N/A (requires KB cache logging)"
$m10 = "N/A (requires data volume logging)"

# ---------- 4. Запись результатов ----------
"metric_id,metric_name,value,unit" | Set-Content -Path $OutputFile -Encoding UTF8
"M1::TOTAL_LIFETIME_TOKENS,$m1,tokens" | Add-Content -Path $OutputFile -Encoding UTF8
"M2::TOKENS_PER_SESSION,$m2,tokens/session" | Add-Content -Path $OutputFile -Encoding UTF8
"M3::TOKENS_PER_STORY_POINT,$m3,tokens/SP" | Add-Content -Path $OutputFile -Encoding UTF8
foreach ($role in $uniqueRoles) {
    "M4::TOKENS_PER_AGENT_ROLE_PER_SP[$role],$($roleMetrics[$role]),tokens/role/SP" | Add-Content -Path $OutputFile -Encoding UTF8
}
"M5::AVG_TOKENS_PER_AGENT_PER_SP,$avgTokensPerAgent,tokens/agent/SP" | Add-Content -Path $OutputFile -Encoding UTF8
"M6::TOKENS_PER_TASK,$m6,tokens/task" | Add-Content -Path $OutputFile -Encoding UTF8
"M7::TOKENS_PER_HOUR,$m7,tokens/hour" | Add-Content -Path $OutputFile -Encoding UTF8
"M8::TOKENS_PER_DIAGNOSIS_REQUEST,$m8,tokens/req" | Add-Content -Path $OutputFile -Encoding UTF8
"M9::TOKENS_PER_DIAGNOSIS_WITH_KB_CACHE,$m9,tokens/req" | Add-Content -Path $OutputFile -Encoding UTF8
"M10::DATA_VOLUME_PER_DIAGNOSIS,$m10,bytes/req" | Add-Content -Path $OutputFile -Encoding UTF8

# ---------- 5. Отчёт покрытия ----------
$taggedSessions = @($mapRows | Where-Object { (($_ -split ",")[2] -ne "") }).Count
Write-Host "Session→task coverage: $taggedSessions / $sessionCount sessions have task IDs in commits"

Write-Host "Metrics calculated: $OutputFile"
Write-Host "  M1 (Total): $m1 tokens"
Write-Host "  M2 (Per session): $m2 tokens"
Write-Host "  M3 (Per SP): $m3 tokens/SP  [tagged tokens=$taggedTokens, tagged SP=$taggedSP]"
Write-Host "  M6 (Per task): $m6 tokens (unique tasks: $($uniqueTasks.Count))"
Write-Host "  M7 (Per hour): $m7 tokens"
Write-Host "Audit map: $MapFile"
Write-Host "  ID→SP map loaded: $($spMap.Count) entries"
