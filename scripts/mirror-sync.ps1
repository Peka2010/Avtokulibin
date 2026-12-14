#!/usr/bin/env pwsh
<#
.SYNOPSIS
  E6 (ADR-020): локальная машина — зеркало репозитория + архив резервных копий.
  Создаёт/обновляет bare-зеркало, нарезает bundle, проверяет целостность, готовит к выгрузке в S3,
  и умеет восстанавливать рабочий клон из bundle.
.DESCRIPTION
  Ничего не удаляет и не переписывает историю. Все внешние записи (S3) — только при явно настроенном
  клиенте; иначе режим ToS3 печатает план (без значений секретов).
  Включение расписания в CI (mirror-backup.yaml) — остановочная точка RULE-15.2 (L3-12).
.EXAMPLE
  pwsh -File scripts/mirror-sync.ps1 -Mode All -DryRun
  pwsh -File scripts/mirror-sync.ps1 -Mode Bundle -Name pre-sdd-v2
  pwsh -File scripts/mirror-sync.ps1 -Mode Verify
  pwsh -File scripts/mirror-sync.ps1 -Mode Restore -Bundle C:\mirror\bundles\autokulibin-2026-12-14.bundle -Target D:\restore
#>
[CmdletBinding()]
param(
  [ValidateSet('All', 'Mirror', 'Bundle', 'Verify', 'ToS3', 'Restore')][string]$Mode = 'All',
  [string]$MirrorRoot = 'C:\mirror',
  [string]$Name = '',
  [string]$Bundle = '',
  [string]$Target = '',
  [ValidateSet('main', 'all')][string]$Scope = 'main',
  [switch]$IncludeBackups,
  [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
$repo = (git rev-parse --show-toplevel).Trim()
$remote = (git remote get-url origin).Trim()
$stamp = (Get-Date).ToString('yyyy-MM-dd-HHmm')
if (-not $Name) { $Name = $stamp }

$bareDir = Join-Path $MirrorRoot 'autokulibin.git'
$bundleDir = Join-Path $MirrorRoot 'bundles'
$snapDir = Join-Path $MirrorRoot 'backup-snapshots'

function Invoke-Step {
  param([string]$Label, [string]$Script, [string]$WorkDir = $repo)
  Write-Host ("[{0}] {1}" -f $Label, $Script)
  if ($DryRun) { return 0 }
  if ($WorkDir) { Push-Location $WorkDir }
  try {
    $out = & pwsh -NoProfile -Command $Script 2>&1
    $code = $LASTEXITCODE
    foreach ($line in $out) { Write-Host "    $line" }
    return $code
  }
  finally { if ($WorkDir) { Pop-Location } }
}

function Ensure-Dir([string]$Path) {
  if (-not (Test-Path $Path)) {
    if ($DryRun) { Write-Host "[mkdir] $Path" } else { New-Item -ItemType Directory -Force -Path $Path | Out-Null }
  }
}

Ensure-Dir $MirrorRoot
Ensure-Dir $bundleDir

$results = [System.Collections.Generic.List[string]]::new()

function Step-Mirror {
  if (-not (Test-Path $bareDir)) {
    $code = Invoke-Step 'mirror.clone' "git clone --mirror '$remote' '$bareDir'" $MirrorRoot
  }
  else {
    $code = Invoke-Step 'mirror.update' "git -C '$bareDir' remote update --prune"
  }
  $results.Add("Mirror: exit=$code")
}

function Step-Bundle {
  $file = Join-Path $bundleDir ("autokulibin-{0}.bundle" -f $Name)
  $refset = if ($Scope -eq 'all') { '--all' } else { 'refs/heads/main' }
  $src = if (Test-Path $bareDir) { $bareDir } else { $repo }
  $code = Invoke-Step 'bundle.create' "git -C '$src' bundle create '$file' $refset"
  if ($code -eq 0) { $code = Invoke-Step 'bundle.verify' "git -C '$src' bundle verify '$file'" }
  $results.Add("Bundle: $file exit=$code")
}

function Step-Verify {
  $latest = Get-ChildItem $bundleDir -Filter '*.bundle' -File -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1
  if (-not $latest) { Write-Host 'Verify: bundle не найдены — сначала -Mode Bundle'; $results.Add('Verify: skipped (нет bundle)'); return }
  $code = Invoke-Step 'bundle.verify' "git bundle verify '$($latest.FullName)'"
  if (-not (Test-Path $bareDir)) {
    Write-Host 'Verify: зеркало отсутствует — fsck пропускается (сначала -Mode Mirror)'
    $codeFsck = 'skipped'
  }
  else { $codeFsck = Invoke-Step 'repo.fsck' "git -C '$bareDir' fsck --full" }
  $results.Add("Verify: bundle exit=$code, fsck=$codeFsck, latest=$($latest.Name)")
}

function Step-ToS3 {
  if ($IncludeBackups) {
    Ensure-Dir $snapDir
    if (-not $DryRun) { Copy-Item (Join-Path $repo 'backups') $snapDir -Recurse -Force -ErrorAction SilentlyContinue }
    Write-Output "[s3.copy] backups -> $snapDir"
  }
  if ($env:S3_SYNC_CMD) {
    $code = Invoke-Step 's3.sync' "$($env:S3_SYNC_CMD) '$MirrorRoot' '$($env:S3_URI)'"
    $results.Add("ToS3: exit=$code (клиент из S3_SYNC_CMD)")
  }
  else {
    Write-Output 'ToS3: S3_SYNC_CMD/S3_URI не настроены — выгрузка пропущена. Настройка выполняется на раннере (секреты: infrastructure/SECRETS-REGISTRY.md, без значений в репозитории).'
    $results.Add('ToS3: skipped (нет клиента)')
  }
}

function Step-Restore {
  if (-not $Bundle) { throw 'Restore: нужен -Bundle <путь>' }
  if (-not $Target) { throw 'Restore: нужен -Target <каталог>' }
  if ((Test-Path $Target) -and -not $DryRun) { throw "Restore: $Target уже существует — операция не перезаписывает существующее дерево" }
  $code = Invoke-Step 'restore.bundle' "git bundle verify '$Bundle'"
  # bundle хранит refs/heads/<branch>; без --branch clone может не чекаутить рабочее дерево
  $branchArg = ''
  if ($Scope -eq 'main') { $branchArg = "--branch main" }
  $code = Invoke-Step 'restore.clone' "git clone $branchArg '$Bundle' '$Target'"
  if ($code -eq 0 -and -not (Test-Path (Join-Path $Target 'README.md'))) {
    Write-Host '  restore: рабочее дерево не checkout-нуто — выполняю git checkout'
    $code = Invoke-Step 'restore.checkout' "git -C '$Target' checkout main"
  }
  $results.Add("Restore: exit=$code -> $Target")
}

switch ($Mode) {
  'Mirror'  { Step-Mirror }
  'Bundle'  { Step-Bundle }
  'Verify'  { Step-Verify }
  'ToS3'    { Step-ToS3 }
  'Restore' { Step-Restore }
  'All'     { Step-Mirror; Step-Bundle; Step-Verify; Step-ToS3 }
}

Write-Output '--- итог ---'
$results | ForEach-Object { Write-Output "  $_" }
if ($DryRun) { Write-Output 'Режим DryRun: команды только напечатаны, ничего не изменено.' }
