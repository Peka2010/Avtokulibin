# parse-gigacode-to-csv.ps1 — Parse GigaCode usage_record.jsonl to CSV
#
# Source: TOKEN-METRICS.md
# Output: logs/token-consumption.csv
#
# CSV format (10 columns):
# date,source,task_id,sp,role,prompt_tokens,completion_tokens,total_tokens,cached_tokens,call_count
#
# Usage: pwsh -File scripts/parse-gigacode-to-csv.ps1

$ErrorActionPreference = "Stop"

$GigaCodeDir = Join-Path $env:USERPROFILE ".gigacode"
$InputFile = Join-Path $GigaCodeDir "usage_record.jsonl"
$OutputDir = Join-Path $PSScriptRoot ".." "logs"
$OutputFile = Join-Path $OutputDir "token-consumption.csv"

if (-not (Test-Path $InputFile)) {
    Write-Error "ERROR: $InputFile not found"
    exit 1
}

New-Item -ItemType Directory -Path $OutputDir -Force | Out-Null

# Write CSV header
"date,source,task_id,sp,role,prompt_tokens,completion_tokens,total_tokens,cached_tokens,call_count" |
    Set-Content -Path $OutputFile -Encoding UTF8

$sessions = @()
Get-Content $InputFile | ForEach-Object {
    $sessions += $_ | ConvertFrom-Json
}

$lineCount = 0
foreach ($session in $sessions) {
    $date = [DateTimeOffset]::FromUnixTimeMilliseconds($session.timestamp).UtcDateTime.ToString("yyyy-MM-ddTHH:mm:ss")
    $sid = $session.sessionId
    $cc = $session.models.CodeChat

    $row = "$date,GigaCode,$sid,,CodeChat,$($cc.inputTokens),$($cc.outputTokens),$($cc.totalTokens),$($cc.cachedTokens),$($cc.requests)"
    Add-Content -Path $OutputFile -Value $row -Encoding UTF8
    $lineCount++
}

Write-Host "Parsed $($sessions.Count) sessions → $OutputFile ($lineCount data rows written)"
