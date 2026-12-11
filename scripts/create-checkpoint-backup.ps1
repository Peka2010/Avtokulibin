# create-checkpoint-backup.ps1 — snapshot PROJECT-CHECKPOINT.md + token CSV
#
# Usage:
#   pwsh -File scripts/create-checkpoint-backup.ps1 -Session session-83
#   (без -Session имя возьмётся из последней строки окна чекпоинта или будет session-unknown)
#
# Создаёт: backups/{yyyy-MM-ddTHH-mm}-{Session}-checkpoint/

param([string]$Session = "")

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path

if (-not $Session) {
    # авто-определение: последняя «Session N» в заголовках git
    $last = git -C $RepoRoot log -1 --pretty=%s | Select-String -Pattern "Session (\d+)"
    if ($last) { $Session = "session-$($last.Matches[0].Groups[1].Value)" } else { $Session = "session-unknown" }
}

$ts = Get-Date -Format "yyyy-MM-dd'T'HH-mm"
$backupDir = Join-Path $RepoRoot "backups" "$ts-$Session-checkpoint"
New-Item -ItemType Directory -Path $backupDir -Force | Out-Null
Copy-Item (Join-Path $RepoRoot "PROJECT-CHECKPOINT.md") (Join-Path $backupDir "PROJECT-CHECKPOINT.md") -Force
Copy-Item (Join-Path $RepoRoot "logs" "token-consumption.csv") (Join-Path $backupDir "token-consumption.csv") -Force
Write-Host "Backup created: $backupDir"
