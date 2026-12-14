#!/usr/bin/env pwsh
<#
.SYNOPSIS
  Захват задачи из очереди headless-агента (13-runtime.md §13.1, ADR-019).
.DESCRIPTION
  Перемещает docs/agent-queue/backlog/<Id>*.md в claimed/ и делает коммит-лок.
  Лок = факт коммита: параллельная джоба, не сумевшая сделать `git mv`, отступает.
  Идемпотентность: нет задачи или она уже claim-нута => выход 0 со SKIP (не инцидент).
.EXAMPLE
  pwsh -File scripts/queue-claim.ps1 -Id G-36 -Role SRE-Engineer
  pwsh -File scripts/queue-claim.ps1 -Id TD-20 -DryRun
#>
[CmdletBinding()]
param(
  [Parameter(Mandatory = $true)][string]$Id,
  [string]$Role = '',
  [string]$Run = '',
  [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
$root = (git rev-parse --show-toplevel).Trim()
$dir = Join-Path $root 'docs/agent-queue'
$backlog = Join-Path $dir 'backlog'
$claimed = Join-Path $dir 'claimed'

if (-not (Test-Path $backlog)) { Write-Output "SKIP: нет каталога $backlog"; exit 0 }

$src = Get-ChildItem $backlog -Filter "$Id*.md" -File | Select-Object -First 1
if (-not $src) { Write-Output "SKIP: задача $Id не найдена в backlog"; exit 0 }

$dst = Join-Path $claimed $src.Name
if (Test-Path $dst) { Write-Output "SKIP: $Id уже claim-нута ($($src.Name))"; exit 0 }

$enc = New-Object System.Text.UTF8Encoding($false)
$text = [System.IO.File]::ReadAllText($src.FullName)

$attempt = 0
if ($text -match '(?m)^attempt:\s*(\d+)') { $attempt = [int]$Matches[1] }
$text = [regex]::Replace($text, '(?m)^attempt:.*$', "attempt: $($attempt + 1)")
$text = [regex]::Replace($text, '(?m)^status:.*$', 'status: claimed')
$stamp = (Get-Date).ToString('yyyy-MM-dd HH:mm')

if ($text -match '(?m)^claimed_by:') { $text = [regex]::Replace($text, '(?m)^claimed_by:.*$', "claimed_by: `"$Role`"") }
else { $text = $text -replace '(?m)^(status:.*)$', "`$1`nclaimed_by: `"$Role`"" }
if ($text -match '(?m)^claimed_at:') { $text = [regex]::Replace($text, '(?m)^claimed_at:.*$', "claimed_at: `"$stamp`"") }
else { $text = $text -replace '(?m)^(claimed_by:.*)$', "`$1`nclaimed_at: `"$stamp`"" }
if ($Run) {
  if ($text -match '(?m)^run_id:') { $text = [regex]::Replace($text, '(?m)^run_id:.*$', "run_id: `"$Run`"") }
  else { $text = $text -replace '(?m)^(claimed_at:.*)$', "`$1`nrun_id: `"$Run`"" }
}

if ($DryRun) {
  Write-Output "DRY-RUN: $($src.Name) -> claimed/$($src.Name), attempt=$($attempt + 1), role=$Role"
  exit 0
}

git mv $src.FullName $dst
if ($LASTEXITCODE -ne 0) { Write-Output "SKIP: git mv не удался (конкурентный claim)"; exit 0 }
[System.IO.File]::WriteAllText($dst, $text, $enc)
git add docs/agent-queue

$msg = "chore(queue): claim $Id"
if ($Role) { $msg += " by $Role" }
$msg += "`n`nAgent-Role: $Role`nAgent-Run: $Run"
git commit -q -m $msg -- docs/agent-queue
if ($LASTEXITCODE -ne 0) { Write-Output "FAIL: коммит-лок не создан; изменения claim остаются незакоммиченными — откати вручную (git restore --staged claimed) или повтори claim"; exit 1 }

Write-Output "CLAIMED: $Id -> claimed/$($src.Name) (attempt $($attempt + 1))"
