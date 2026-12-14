#!/usr/bin/env pwsh
<#
.ZONА
  Зона 9 плана RN-миграции (ADR-014): аудит остаточных упоминаний нативного стека
  в LIVE-артефактах репозитория. Запускается на финализации спринта/сессии.

.ИСКЛЮЧЕНИЯ (классы, где упоминание легитимно)
  1. История/архив: Sprints.md, backups/, docs/archive/, Multiagentnaya-komanda/,
     Fazy/2-Implementation/, Fazy/1-Design/18-*, *.bak.
  2. Дельта «было → стало»: change-logs v14.2/v15.0/v16.0, ADR-INDEX, Izmeneniya-v3-*,
     docs/why/, docs/agent-profiles/ (строки Retired).
  3. Нормативные оговорки «архив/легаси не применяются»: .gigacode/rules/ (00, 50, 80).
  4. Планы-график как артефакты исполненных з��н: .gigacode/plans/.
  5. Собственные grep-паттерны инструментов: scripts/*.ps1 (конвертер, валидатор, этот скрипт).
  GLOSSARY.md исключён частично: упоминания допустимы только в строках с пометкой archived/Legacy.

.ВЫХОД
  0 — live-нарушений нет; 1 — найдены нарушения (печатает file:line).
#>
param(
  [string]$Pattern = 'SwiftUI|Jetpack Compose|Xcode Coverage|JaCoCo|swift5|ktlint',
  [switch]$ShowExcluded
)

$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
Push-Location $repoRoot
try {
  $excluded = @(
    ':!Sprints.md'
    ':!backups/**'
    ':!docs/archive/**'
    ':!Multiagentnaya-komanda/**'
    ':!Fazy/2-Implementation/**'
    ':!Fazy/1-Design/18-*'
    ':!*.bak'
    ':!docs/why/**'
    ':!docs/sessions/**'
    ':!docs/agent-profiles/**'
    ':!Izmeneniya-v3-k-*.md'
    ':!*.md.bak'
    ':!scripts/audit-rn-native-mentions.ps1'
    ':!scripts/convert-specs-to-rn-overlay.ps1'
    ':!scripts/validate-spec-metadata.ps1'
    ':!scripts/diag-mcp-gitverse.ps1'
  )
  $deltaDocs = @(
    'ADR-INDEX.md'
    'Fazy/1-Design/07-Architecture-Change-Log-v14.2.md'
    'Fazy/1-Design/07-Architecture-Change-Log-v15.0.md'
    'Fazy/1-Design/07-Architecture-Change-Log-v16.0.md'
    '.gigacode/plans/*'
    '.gigacode/rules/00-project.md'
    '.gigacode/rules/50-testing.md'
    '.gigacode/rules/80-escalation.md'
  )

  $raw = git grep -n -I -E $Pattern -- @excluded
  if (-not $raw) { $raw = @() }

  $violations = [System.Collections.Generic.List[string]]::new()
  $legitDelta = [System.Collections.Generic.List[string]]::new()

  foreach ($line in $raw) {
    $file = ($line -split ':', 2)[0]
    $isDelta = $false
    foreach ($d in $deltaDocs) { if ($file -like $d) { $isDelta = $true; break } }
    if ($isDelta) { $legitDelta.Add($line); continue }
    if ($file -eq 'GLOSSARY.md') {
      if ($line -match 'archived|Legacy') { $legitDelta.Add($line); continue }
    }
    $violations.Add($line)
  }

  if ($ShowExcluded) {
    Write-Output '--- Легитимные упоминания (дельта/архив/оговорки) ---'
    $legitDelta | ForEach-Object { Write-Output "  $_" }
  }

  if ($violations.Count -gt 0) {
    Write-Output '--- НАРУШЕНИЯ: нативные упоминания в live-артефактах ---'
    $violations | ForEach-Object { Write-Output "  $_" }
    Write-Output "ИТОГ: violations=$($violations.Count) legit=$($legitDelta.Count)"
    exit 1
  }

  Write-Output "OK: live-нарушений нет (pattern='$Pattern', легитимных упоминаний=$($legitDelta.Count))"
  exit 0
}
finally {
  Pop-Location
}
