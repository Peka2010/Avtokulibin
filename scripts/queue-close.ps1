#!/usr/bin/env pwsh
<#
.SYNOPSIS
  Закрытие задачи очереди: claimed/ -> done/ с обязательными коммитом и Quality Grade
  (40-workflow.md шаг 7, 13-runtime.md §13.3, гейт 13.5).
.EXAMPLE
  pwsh -File scripts/queue-close.ps1 -Id G-36 -Commit 8193465 -Grade good -Run 1234
#>
[CmdletBinding()]
param(
  [Parameter(Mandatory = $true)][string]$Id,
  [Parameter(Mandatory = $true)][string]$Commit,
  [Parameter(Mandatory = $true)][ValidateSet('excellent', 'good', 'needs_revision', 'failed')][string]$Grade,
  [string]$Run = '',
  [string]$Report = '',
  [switch]$DryRun
)

$ErrorActionPreference = 'Stop'

if ($Grade -in @('needs_revision', 'failed')) {
  Write-Output "REFUSED: Grade=$Grade не закрывает задачу — используй queue-release.ps1 (гейт 13.3)"
  exit 1
}

$root = (git rev-parse --show-toplevel).Trim()
$dir = Join-Path $root 'docs/agent-queue'
$src = Get-ChildItem (Join-Path $dir 'claimed') -Filter "$Id*.md" -File | Select-Object -First 1
if (-not $src) {
  $src = Get-ChildItem (Join-Path $dir 'backlog') -Filter "$Id*.md" -File | Select-Object -First 1
}
if (-not $src) { Write-Output "SKIP: задача $Id не найдена в claimed/ или backlog/"; exit 0 }

$dst = Join-Path $dir "done/$($src.Name)"
$enc = New-Object System.Text.UTF8Encoding($false)
$text = [System.IO.File]::ReadAllText($src.FullName)
$stamp = (Get-Date).ToString('yyyy-MM-dd HH:mm')

$text = [regex]::Replace($text, '(?m)^status:.*$', 'status: done')
foreach ($kv in @(
      @('closed_at', "`"$stamp`""),
      @('result_commit', "`"$Commit`""),
      @('grade', "`"$Grade`""),
      @('run_id', "`"$Run`""),
      @('report', "`"$Report`""))) {
  $key = $kv[0]; $val = $kv[1]
  if ($text -match "(?m)^$key`:") { $text = [regex]::Replace($text, "(?m)^$key`:.*$", "$key`: $val") }
  else { $text = $text -replace '(?m)^(status: done.*)$', "`$1`n$key`: $val" }
}

if ($DryRun) { Write-Output "DRY-RUN: $($src.Name) -> done/ (grade=$Grade, commit=$Commit)"; exit 0 }

git mv $src.FullName $dst
if ($LASTEXITCODE -ne 0) { Write-Output "FAIL: git mv не удался"; exit 1 }
[System.IO.File]::WriteAllText($dst, $text, $enc)
git add docs/agent-queue
git commit -q -m "chore(queue): close $Id (grade: $Grade)`n`nResult-Commit: $Commit`nAgent-Run: $Run" -- docs/agent-queue
Write-Output "CLOSED: $Id -> done/$($src.Name)"
