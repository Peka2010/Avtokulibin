#!/usr/bin/env pwsh
<#
.SYNOPSIS
  Гейт перед удалением live-копий легаси (ADR-021, этап E7): сверяет MANIFEST.csv
  с фактическим содержимым источников и архивных копий.
.DESCRIPTION
  Проверяет для каждой строки docs/archive/legacy/MANIFEST.csv:
   - существование источника и цели;
   - совпадение SHA256 источника с зафиксированным в манифесте (источник не менялся с момента копирования);
   - совпадение SHA256 архивной копии с манифестом (копия не повреждена).
  Выход 0 — перенос полон, удаление live-копий допустимо; 1 — есть расхождения, E7 запрещён.
.EXAMPLE
  pwsh -File scripts/verify-legacy-archive.ps1
#>
param(
  [string]$Manifest = 'docs/archive/legacy/MANIFEST.csv',
  [switch]$PostDat,
  [switch]$Navigators
)

$ErrorActionPreference = 'Stop'
$repo = (git rev-parse --show-toplevel).Trim()
$path = Join-Path $repo ($Manifest -replace '/', [IO.Path]::DirectorySeparatorChar)
if (-not (Test-Path $path)) { Write-Output "FAIL: манифест не найден: $Manifest"; exit 1 }

$rows = Import-Csv -Path $path
$problems = [System.Collections.Generic.List[string]]::new()
$ok = 0

# -Navigators: сверка перемещённых корневых навигаторов (зона Z6, трек SDD v2.1.0).
# Семантика отличается от DaT-режима: файл не копируется, а перемещается (git mv),
# поэтому проверяется (а) хеш архивной копии = манифест, (б) live-источник отсутствует.
if ($Navigators) {
  $nav = @($rows | Where-Object { $_.target -like 'docs/archive/legacy/navigators-2026-11/*' })
  if ($nav.Count -eq 0) { Write-Output 'FAIL: в манифесте нет строк navigators-2026-11'; exit 1 }
  $navOk = 0
  foreach ($r in $nav) {
    $dst = Join-Path $repo ($r.target -replace '/', [IO.Path]::DirectorySeparatorChar)
    $src = Join-Path $repo ($r.source -replace '/', [IO.Path]::DirectorySeparatorChar)
    if (-not (Test-Path $dst)) { $problems.Add("нет архивного файла: $($r.target)"); continue }
    if (Test-Path $src) { $problems.Add("live-копия всё ещё существует: $($r.source)") }
    $dstHash = (Get-FileHash -Algorithm SHA256 -Path $dst).Hash.ToLower()
    if ($dstHash -ne $r.sha256) { $problems.Add("хеш архива не совпадает с манифестом: $($r.target)") }
    else { $navOk++ }
  }
  Write-Output ("навигаторы: {0}/{1} sha256 OK, live-копий нет" -f $navOk, $nav.Count)
  if ($problems.Count -gt 0) {
    Write-Output '--- РАСХОЖДЕНИЯ ---'
    $problems | ForEach-Object { Write-Output "  $_" }
    exit 1
  }
  Write-Output 'OK: перенос навигаторов полон (ценность в NAVIGACIYA.md, сверка — docs/archive/reorg-2026-12/navigators-move.md)'
  exit 0
}

foreach ($r in $rows) {
  $src = Join-Path $repo ($r.source -replace '/', [IO.Path]::DirectorySeparatorChar)
  $dst = Join-Path $repo ($r.target -replace '/', [IO.Path]::DirectorySeparatorChar)
  if (-not (Test-Path $dst)) { $problems.Add("нет архивной копии: $($r.target)"); continue }

  $dstHash = (Get-FileHash -Algorithm SHA256 -Path $dst).Hash.ToLower()
  if ($PostDat) {
    # live-копии уже удалены (E7): проверяем только неизменность архива
    if ($dstHash -ne $r.sha256) { $problems.Add("архивная копия изменена после копирования: $($r.target)") }
    if ($dstHash -eq $r.sha256) { $ok++ }
    continue
  }

  if (-not (Test-Path $src)) { $problems.Add("нет источника: $($r.source)"); continue }
  $srcHash = (Get-FileHash -Algorithm SHA256 -Path $src).Hash.ToLower()
  if ($srcHash -ne $r.sha256) { $problems.Add("источник изменился после копирования: $($r.source)") }
  if ($dstHash -ne $r.sha256) { $problems.Add("архивная копия не совпадает: $($r.target)") }
  if ($srcHash -ne $dstHash) { $problems.Add("расхождение источника и копии: $($r.source)") }
  if ($srcHash -eq $dstHash -and $dstHash -eq $r.sha256) { $ok++ }
}

Write-Output ("проверено строк: {0}; совпадений (источник = копия = манифест): {1}" -f $rows.Count, $ok)
if ($problems.Count -gt 0) {
  Write-Output '--- РАСХОЖДЕНИЯ ---'
  $problems | ForEach-Object { Write-Output "  $_" }
  exit 1
}
if ($PostDat) {
  Write-Output 'OK: архив не повреждён (live-копии удалены, сверка по хешам манифеста)'
  exit 0
}
Write-Output 'OK: перенос полон — live-копии можно удалять по команде PO (RULE-15.2, L3-11)'
exit 0
