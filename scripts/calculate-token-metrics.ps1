# calculate-token-metrics.ps1 — Calculate token metrics M1-M10 from CSV
#
# Source: TOKEN-METRICS.md
# Input: logs/token-consumption.csv
# Output: logs/token-metrics-calculation.csv
#
# Метрики (10 штук):
# M1::TOTAL_LIFETIME_TOKENS — общее потребление с начала проекта
# M2::TOKENS_PER_SESSION — потребление за одну сессию
# M3::TOKENS_PER_STORY_POINT — токены на один SP
# M4::TOKENS_PER_AGENT_ROLE_PER_SP[role] — токены ролью на SP
# M5::AVG_TOKENS_PER_AGENT_PER_SP — среднее на агента на SP
# M6::TOKENS_PER_TASK — токены на одну задачу
# M7::TOKENS_PER_HOUR — токены проекта в час
# M8::TOKENS_PER_DIAGNOSIS_REQUEST — токены на запрос диагностики
# M9::TOKENS_PER_DIAGNOSIS_WITH_KB_CACHE — токены диагностики с KB
# M10::DATA_VOLUME_PER_DIAGNOSIS — объём данных на диагностику
#
# Usage: pwsh -File scripts/calculate-token-metrics.ps1

$ErrorActionPreference = "Stop"

$CsvFile = Join-Path $PSScriptRoot ".." "logs" "token-consumption.csv"
$OutputDir = Join-Path $PSScriptRoot ".." "logs"
$OutputFile = Join-Path $OutputDir "token-metrics-calculation.csv"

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
$uniqueTasks = @($data.task_id | Where-Object { $_ -ne "" } | Select-Object -Unique)
$uniqueSPs = @($data.sp | Where-Object { $_ -ne "" } | Select-Object -Unique)

# M1: Total lifetime tokens
$m1 = $totalTokens

# M2: Tokens per session
$m2 = if ($sessionCount -gt 0) { [math]::Round($totalTokens / $sessionCount, 2) } else { 0 }

# M3: Tokens per SP
$totalSP = ($data.sp | Where-Object { $_ -ne "" } | Measure-Object -Sum).Sum
$m3 = if ($totalSP -gt 0) { [math]::Round($totalTokens / $totalSP, 2) } else { 0 }

# M4: Tokens per role per SP
$roleMetrics = @{}
foreach ($role in $uniqueRoles) {
    $roleData = $data | Where-Object { $_.role -eq $role }
    $roleTokens = ($roleData | Measure-Object -Property total_tokens -Sum).Sum
    $roleSP = ($roleData.sp | Where-Object { $_ -ne "" } | Measure-Object -Sum).Sum
    if ($roleSP -gt 0) {
        $roleMetrics[$role] = [math]::Round($roleTokens / $roleSP, 2)
    } else {
        $roleMetrics[$role] = 0
    }
}

# M5: Average tokens per agent per SP
$avgTokensPerAgent = if ($uniqueRoles.Count -gt 0) { [math]::Round($m1 / $uniqueRoles.Count, 2) } else { 0 }

# M6: Tokens per task
$m6 = if ($uniqueTasks.Count -gt 0) { [math]::Round($totalTokens / $uniqueTasks.Count, 2) } else { 0 }

# M7: Tokens per hour (approximate, based on date range)
$dates = $data.date | Where-Object { $_ -ne "" } | Sort-Object
if ($dates.Count -gt 1) {
    $firstDate = [DateTime]::Parse($dates[0])
    $lastDate = [DateTime]::Parse($dates[-1])
    $hours = [math]::Max(($lastDate - $firstDate).TotalHours, 1)
    $m7 = [math]::Round($totalTokens / $hours, 2)
} else {
    $m7 = $totalTokens  # Single date, assume 1 hour
}

# M8-M10: Placeholder (require diagnosis-specific data)
$m8 = "N/A (requires diagnosis-specific logging)"
$m9 = "N/A (requires KB cache logging)"
$m10 = "N/A (requires data volume logging)"

# Write results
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

Write-Host "Metrics calculated: $OutputFile"
Write-Host "  M1 (Total): $m1 tokens"
Write-Host "  M2 (Per session): $m2 tokens"
Write-Host "  M3 (Per SP): $m3 tokens"
Write-Host "  M6 (Per task): $m6 tokens"
Write-Host "  M7 (Per hour): $m7 tokens"
