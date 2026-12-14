#!/usr/bin/env pwsh
<#
.SYNOPSIS
  Проверка целостности реестра задач headless-агентов (13-runtime.md §13.1, ADR-019).
.DESCRIPTION
  Инварианты:
  1) один Id не может лежать в двух каталогах одновременно;
  2) claimed/ => status: claimed + непустой claimed_by;
  3) done/ => status: done + result_commit + grade ∈ {excellent, good};
  4) backlog/ => статус backlog, есть role/sp/priority, spec либо путь либо явный "n/a";
  5) frontmatter открывается и закрывается «---».
  Выход: 0 — нарушения отсутствуют; 1 — печатает список нарушений.
.EXAMPLE
  pwsh -File scripts/audit-agent-queue.ps1
#>
param([string]$QueueRoot = '')

$ErrorActionPreference = 'Stop'
$root = (git rev-parse --show-toplevel).Trim()
if (-not $QueueRoot) { $QueueRoot = Join-Path $root 'docs/agent-queue' }

$violations = [System.Collections.Generic.List[string]]::new()
if (-not (Test-Path $QueueRoot)) {
  Write-Output "OK: каталог очереди не создан (ожидается до этапа E5) — проверять нечего"
  exit 0
}

$dirs = @('backlog', 'claimed', 'blocked', 'done')
$seen = @{}
foreach ($d in $dirs) {
  $path = Join-Path $QueueRoot $d
  if (-not (Test-Path $path)) { $violations.Add("нет каталога $d/"); continue }
  foreach ($f in (Get-ChildItem $path -Filter '*.md' -File)) {
    if ($f.Name -eq 'README.md' -or $f.Name.StartsWith('.')) { continue }
    $id = ($f.BaseName -split '-')[0..1] -join '-'
    if ($seen.ContainsKey($id)) { $violations.Add("${id}: дубликат в $($seen[$id]) и $d/") }
    else { $seen[$id] = $d }

    $lines = [System.IO.File]::ReadAllLines($f.FullName)
    $text = $lines -join "`n"
    if ($lines[0].Trim() -ne '---') { $violations.Add("$($f.Name): нет открывающего frontmatter"); continue }
    $closeIdx = -1
    for ($i = 1; $i -lt $lines.Count; $i++) { if ($lines[$i].Trim() -eq '---') { $closeIdx = $i; break } }
    if ($closeIdx -lt 0) { $violations.Add("$($f.Name): frontmatter не закрыт"); continue }

    $status = ''
    if ($text -match '(?m)^status:\s*(.+)$') { $status = $Matches[1].Trim() }

    switch ($d) {
      'backlog' {
        if ($status -ne 'backlog') { $violations.Add("$($f.Name): status=$status (ожидается backlog)") }
        foreach ($key in @('id', 'role', 'sp', 'priority')) {
          if ($text -notmatch "(?m)^$key`:") { $violations.Add("$($f.Name): нет поля $key") }
        }
        if ($text -match '(?m)^spec:\s*(.*)$') {
          $spec = $Matches[1].Trim().Trim('"')
          if ($spec -and $spec -ne 'n/a' -and -not (Test-Path (Join-Path $root $spec))) {
            $violations.Add("$($f.Name): spec не найден: $spec")
          }
        } else { $violations.Add("$($f.Name): нет поля spec (укажи путь или n/a)") }
      }
      'claimed' {
        if ($status -ne 'claimed') { $violations.Add("$($f.Name): status=$status (ожидается claimed)") }
        if ($text -notmatch '(?m)^claimed_by:\s*"?[A-Za-zА-Яа-я]') { $violations.Add("$($f.Name): пустой claimed_by (гейт 13.2)") }
      }
      'blocked' {
        if ($text -notmatch '(?m)^block_reason:\s*"?[^"\s]') { $violations.Add("$($f.Name): blocked без block_reason") }
      }
      'done' {
        if ($status -ne 'done') { $violations.Add("$($f.Name): status=$status (ожидается done)") }
        if ($text -notmatch '(?m)^result_commit:\s*"?[0-9a-f]{6,}') { $violations.Add("$($f.Name): нет result_commit (гейт 13.5)") }
        if ($text -match '(?m)^grade:\s*"?([a-z_]+)') {
          if ($Matches[1] -notin @('excellent', 'good')) { $violations.Add("$($f.Name): grade=$($Matches[1]) не позволяет закрыть (гейт 13.3)") }
        } else { $violations.Add("$($f.Name): нет grade") }
      }
    }
  }
}

if ($violations.Count -gt 0) {
  Write-Output '--- НАРУШЕНИЯ ЦЕЛОСТНОСТИ ОЧЕРЕДИ ---'
  $violations | ForEach-Object { Write-Output "  $_" }
  Write-Output "ИТОГ: violations=$($violations.Count)"
  exit 1
}

Write-Output "OK: очередь согласована (файлов с Id: $($seen.Count), каталоги: $($dirs -join ', '))"
exit 0
