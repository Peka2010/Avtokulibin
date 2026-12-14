#!/usr/bin/env pwsh
<#
.SYNOPSIS
  Возврат задачи из claimed/ в backlog (13-runtime.md §13.1): джоба не смогла продолжить
  (зависимость, отсутствие approvals, превышение попыток).
.EXAMPLE
  pwsh -File scripts/queue-release.ps1 -Id G-36 -Reason "ждёт гейт 0.8 (L3-9)"
#>
[CmdletBinding()]
param(
  [Parameter(Mandatory = $true)][string]$Id,
  [string]$Reason = '',
  [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
$root = (git rev-parse --show-toplevel).Trim()
$dir = Join-Path $root 'docs/agent-queue'
$src = Get-ChildItem (Join-Path $dir 'claimed') -Filter "$Id*.md" -File | Select-Object -First 1
if (-not $src) { Write-Output "SKIP: $Id не найдена в claimed/"; exit 0 }

$dst = Join-Path $dir "backlog/$($src.Name)"
$enc = New-Object System.Text.UTF8Encoding($false)
$text = [System.IO.File]::ReadAllText($src.FullName)
$text = [regex]::Replace($text, '(?m)^status:.*$', 'status: backlog')
if ($Reason) {
  if ($text -match '(?m)^block_reason:') { $text = [regex]::Replace($text, '(?m)^block_reason:.*$', "block_reason: `"$Reason`"") }
  else { $text = $text -replace '(?m)^(status:.*)$', "`$1`nblock_reason: `"$Reason`"" }
}

if ($DryRun) { Write-Output "DRY-RUN: $($src.Name) -> backlog/ (status: backlog)"; exit 0 }

git mv $src.FullName $dst
if ($LASTEXITCODE -ne 0) { Write-Output "FAIL: git mv не удался"; exit 1 }
[System.IO.File]::WriteAllText($dst, $text, $enc)
git add docs/agent-queue
$msg = "chore(queue): release $Id"
if ($Reason) { $msg += "`n`nBlock-Reason: $Reason" }
git commit -q -m $msg -- docs/agent-queue
Write-Output "RELEASED: $Id -> backlog/"
