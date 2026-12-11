$ts = "2026-12-11T-session-82-head-update"
$backupDir = Join-Path $PSScriptRoot ".." "backups" "$ts-checkpoint"
New-Item -ItemType Directory -Path $backupDir -Force | Out-Null
Copy-Item (Join-Path $PSScriptRoot ".." "PROJECT-CHECKPOINT.md") (Join-Path $backupDir "PROJECT-CHECKPOINT.md") -Force
Copy-Item (Join-Path $PSScriptRoot ".." "logs" "token-consumption.csv") (Join-Path $backupDir "token-consumption.csv") -Force
Write-Host "Backup created: $backupDir"
