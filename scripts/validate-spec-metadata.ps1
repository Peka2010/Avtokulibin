[CmdletBinding()]
param(
    [string]$SpecsRoot = (Join-Path $PSScriptRoot '..\specs'),   # носитель нормы — main (ADR-017, E4); worktree specs-rn удалён 2026-12-15 (B-BUG-58)
    [string[]]$ExcludeDirs = @('api', 'data-model', 'scripts')
)

$ErrorActionPreference = 'Stop'

# Порт specs/scripts/validate-spec-metadata.py (в репозитории нет Python — см. docs/why/commit-autonomy-l1.md, Session 87).
# Плюс проверки зоны 6: структура 9 экранов × 4 файла и отсутствие нативных implementation-секций (ADR-014).

$req = @('spec', 'version', 'status', 'owner', 'last_updated')
$statuses = @('draft', 'review', 'approved', 'implemented', 'deprecated')
$native = 'SwiftUI|@Composable|Composable Screen|NavController|Material3|SF Symbols|NavigationStack|ObservableObject|Jetpack|Xcode Coverage|JaCoCo'
$root = (Resolve-Path $SpecsRoot).Path.TrimEnd('\')
$errs = New-Object System.Collections.Generic.List[string]
$files = New-Object System.Collections.Generic.List[string]

foreach ($pat in @('**\spec.md')) {
    foreach ($f in (Get-ChildItem -Path $root -Recurse -Filter 'spec.md')) {
        $rel = $f.FullName.Substring($root.Length + 1)
        if ($rel.Split('\')[0] -eq 'screens') { $files.Add($rel) }
    }
}
foreach ($d in @('api', 'data-model')) {
    # вне объёма: это не spec.md экранов (frontmatterRULE-6 к ним не применяется) — проверяются отдельно
}

foreach ($rel in ($files | Sort-Object)) {
    $p = Join-Path $root $rel
    $t = ((Get-Content -Raw -Encoding UTF8 $p) -replace "`r`n", "`n")
    if (-not $t.StartsWith('---')) { $errs += ($rel + ': missing YAML frontmatter'); continue }
    $fmText = (($t.Substring(3)) -split "`n---")[0]
    $keys = @{}
    $inLog = $false
    $logCount = 0
    foreach ($ln in ($fmText -split "`n")) {
        if ($ln -match '^(change_log):\s*$') { $inLog = $true; $keys['change_log'] = 'list'; continue }
        if ($inLog -and $ln -match '^\s{2}-\s') { $logCount++; continue }
        if ($inLog -and $ln -match '^\s{4}(date|version|description):') { continue }
        $inLog = $false
        if ($ln -match '^([a-z_]+):\s*(.*)$') { $keys[$Matches[1]] = $Matches[2].Trim('"') }
    }
    foreach ($k in $req) { if (-not $keys.ContainsKey($k)) { $errs += ($rel + ': missing field ' + $k) } }
    if ($keys.ContainsKey('status') -and $statuses -notcontains $keys['status']) { $errs += ($rel + ': invalid status ' + $keys['status']) }
    if ($keys.ContainsKey('version') -and $keys['version'] -notmatch '^\d+\.\d+\.\d+$') { $errs += ($rel + ': bad version ' + $keys['version']) }
    if ($keys.ContainsKey('change_log') -and $logCount -eq 0) { $errs += ($rel + ': change_log empty') }

    if ($rel -match '^screens\\([a-z]+)\\(ios|android)\\spec\.md$') {
        if ($t -notmatch 'ADR-014') { $errs += ($rel + ': нет преамбулы ADR-014') }
        if ($t -notmatch '## Screen Overlays') { $errs += ($rel + ': нет секции Screen Overlays') }
        $nat = (Select-String -Path $p -Pattern $native).Count
        if ($nat -gt 0) { $errs += ($rel + ': нативных упоминаний ' + $nat) }
    }
    if ($rel -match '^screens\\[a-z]+\\spec\.md$') {
        if ($t -notmatch '## RN-реализация') { $errs += ($rel + ': нет секции RN-реализация') }
        $nat = (Select-String -Path $p -Pattern $native).Count
        if ($nat -gt 0) { $errs += ($rel + ': нативных упоминаний ' + $nat) }
    }
}

$feats = @(Get-ChildItem -Path (Join-Path $root 'screens') -Directory | Where-Object { Test-Path (Join-Path $_.FullName 'spec.md') })
foreach ($s in $feats) {
    $c = 0
    foreach ($sub in @('', 'web', 'ios', 'android')) {
        $q = if ($sub) { Join-Path (Join-Path $s.FullName $sub) 'spec.md' } else { Join-Path $s.FullName 'spec.md' }
        if (Test-Path $q) { $c++ } else { $errs += ('структура: нет ' + $s.Name + '/' + $(if ($sub) { $sub + '/' }) + 'spec.md') }
    }
    $extra = @(Get-ChildItem -Path $s.FullName -Recurse -Filter spec.md).Count
    if ($extra -ne 4) { $errs += ('структура: ' + $s.Name + ' = ' + $extra + ' файлов (ожидалось 4)') }
}

Write-Host ('=' * 66)
Write-Host ('Проверено spec-файлов: ' + $files.Count + ' | экранов: ' + $feats.Count + ' × 4')
if ($errs.Count -eq 0) {
    Write-Host 'RESULT: OK — метаданные, RN-семантика и структура 9×4 соответствуют'
    exit 0
}
Write-Host ('RESULT: ERRORS = ' + $errs.Count)
foreach ($e in $errs) { Write-Host ('  - ' + $e) }
exit 1
