#requires -Version 7.0
<#
.SYNOPSIS
    Health-check канала БЯМ (Foundation Models, cloud.ru) — задача A9 плана G-39.
.DESCRIPTION
    Проверяет, что действующий API-ключ сервисного аккаунта принимается сервисом
    БЯМ: генерация (chat/completions) и эмбеддинги (embeddings). Каталог моделей
    (/models) публичен и доступен БЕЗ ключа, поэтому он НЕ считается подтверждением
    доступа — только списком того, что вообще есть в сервисе.

    Значение ключа не выводится ни в одном сценарии, включая ошибки
    (13-runtime.md §13.8 п.2; прецеденты B-BUG-56, B-BUG-59).

    Режим -WriteKey записывает новое значение файла скрытым вводом. Его выполняет
    Human PO в СВОЁМ терминале (RULE-15.2: выпуск/ввод секретов — только PO).
.EXAMPLE
    pwsh -File scripts/cloudru-fm-health.ps1                     # проверка живости
    pwsh -File scripts/cloudru-fm-health.ps1 -WriteKey           # PO: скрытый ввод нового ключа
    pwsh -File scripts/cloudru-fm-health.ps1 -SkipEmbeddings     # только генерация
.NOTES
    Коды выхода: 0 = OK; 1 = есть failures; 2 = нет файла ключа; 3 = каталог недоступен;
    4 = ключ не принят сервисом (нужна перезапись значения PO).
#>
[CmdletBinding()]
param(
    [string] $KeyPath = (Join-Path $env:USERPROFILE '.cloudru\fm-api.key'),
    [string] $BaseUrl = 'https://foundation-models.api.cloud.ru/v1',
    [string] $ChatModel = 'GigaChat/GigaChat-4-708B-A41',
    [string] $EmbedModel = 'ai-sage/Giga-Embeddings-instruct-3B',
    [switch] $SkipEmbeddings,
    [switch] $SkipChat,
    [switch] $WriteKey
)

$ErrorActionPreference = 'Stop'

function Write-Step([string] $name, [string] $status, [string] $detail) {
    '{0,-14} {1,-7} {2}' -f $name, $status, $detail
}

function Invoke-Fm([string] $method, [string] $uri, $headers, $body) {
    $p = @{ Uri = $uri; Method = $method; Headers = $headers; TimeoutSec = 90 }
    if ($null -ne $body) {
        $p.ContentType = 'application/json; charset=utf-8'
        $p.Body = ($body | ConvertTo-Json -Depth 8 -Compress)
    }
    Invoke-RestMethod @p
}

# --- режим записи ключа (только Human PO, в своём терминале) ---------------
if ($WriteKey) {
    $sec = Read-Host 'Новый API-ключ Foundation Models (ввод скрыт)' -AsSecureString
    $plain = [Net.NetworkCredential]::new('', $sec).Password
    if ($plain.Length -lt 8) { throw 'значение слишком короткое — ввод не состоялся' }
    $dir = Split-Path $KeyPath -Parent
    if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
    Set-Content -Path $KeyPath -Value $plain -Encoding utf8 -NoNewline
    $acl = Get-Acl $KeyPath
    $acl.AddAccessRule([System.Security.AccessControl.FileSystemAccessRule]::new(
        "$env:USERDOMAIN\$env:USERNAME", 'FullControl', 'Allow'))
    # Снятие наследования требует SeSecurityPrivilege (падает на обычной учётке);
    # файл в профиле пользователя и так наследует права только владельца — поэтому
    # Set-Acl выполняется best-effort и не отменяет запись ключа.
    $aclNote = 'ACL — только пользователь'
    try { Set-Acl -Path $KeyPath -AclObject $acl } catch {
        $aclNote = 'ACL не переустановлена (нет SeSecurityPrivilege), проверь: Get-Acl ' + $KeyPath
    }
    $plain = $null; $sec = $null
    Write-Step 'write-key' 'OK' "$KeyPath перезаписан (значение скрыто; $aclNote)"
    Write-Step 'next' 'info' 'pwsh -File scripts/cloudru-fm-health.ps1'
    exit 0
}

# --- 0. наличие ключа ------------------------------------------------------
if (-not (Test-Path $KeyPath)) {
    Write-Step 'key' 'FAIL' "нет файла $KeyPath — PO выполняет: pwsh -File scripts/cloudru-fm-health.ps1 -WriteKey"
    exit 2
}
$key = (Get-Content -Path $KeyPath -Raw).Trim()
if ($key.Length -lt 8) {
    Write-Step 'key' 'FAIL' "файл слишком короткий ($($key.Length) симв.) — похоже, не ключ"
    exit 2
}
Write-Step 'key' 'info' "источник $KeyPath ($($key.Length) симв., значение не показывается)"

$headers = @{ Authorization = "Bearer $key" }
$fail = 0
$keyRejected = $false

# --- 1. каталог моделей (публичный — НЕ проверка ключа) --------------------
try {
    $ids = @((Invoke-Fm GET "$BaseUrl/models" $null $null).data | ForEach-Object { $_.id })
    Write-Step 'catalog' 'OK' "$($ids.Count) моделей; каталог публичный — доступ по ключу проверяется шагами 2–3"
}
catch {
    Write-Step 'catalog' 'FAIL' "$($_.Exception.Message)"
    exit 3
}

function Get-FmError([System.Management.Automation.ErrorRecord] $e) {
    $body = if ($e.ErrorDetails.Message) { $e.ErrorDetails.Message } else { $e.Exception.Message }
    $code = if ($e.Exception.Response) { $e.Exception.Response.StatusCode.value__ } else { '?' }
    return "HTTP $code :: $body"
}

# --- 2. генерация = настоящая проверка ключа -------------------------------
if (-not $SkipChat) {
    if ($ids -notcontains $ChatModel) {
        Write-Step 'chat' 'SKIP' "модели '$ChatModel' нет в каталоге"
    }
    else {
        try {
            $sw = [System.Diagnostics.Stopwatch]::StartNew()
            $r = Invoke-Fm POST "$BaseUrl/chat/completions" $headers @{
                model       = $ChatModel
                messages    = @(@{ role = 'user'; content = 'Ответь ровно одно слово: OK' })
                max_tokens  = 8
                temperature = 0
                stream      = $false
            }
            $sw.Stop()
            $text = [string]$r.choices[0].message.content
            $preview = if ($text.Length -gt 60) { $text.Substring(0, 60) + '…' } else { $text }
            Write-Step 'chat' 'OK' "$ChatModel | $($sw.ElapsedMilliseconds) мс | finish=$($r.choices[0].finish_reason) | prompt=$($r.usage.prompt_tokens) gen=$($r.usage.completion_tokens) | «$preview»"
        }
        catch {
            $err = Get-FmError $_
            Write-Step 'chat' 'FAIL' $err
            if ($err -match 'invalid api key secret') {
                $keyRejected = $true
                Write-Step '  вывод' 'info' 'ключ не принят БЯМ: в файле старое (отозванное) или чужое значение — перезаписать PO (-WriteKey)'
            }
            $fail++
        }
    }
}

# --- 3. эмбеддинги ---------------------------------------------------------
if (-not $SkipEmbeddings) {
    if ($ids -notcontains $EmbedModel) {
        Write-Step 'embeddings' 'SKIP' "модели '$EmbedModel' нет в каталоге"
    }
    else {
        try {
            $e = Invoke-Fm POST "$BaseUrl/embeddings" $headers @{
                model = $EmbedModel
                input = 'диагностика автомобиля стук при торможении'
            }
            Write-Step 'embeddings' 'OK' "$EmbedModel | размерность=$($e.data[0].embedding.Count)"
        }
        catch {
            $err = Get-FmError $_
            Write-Step 'embeddings' 'FAIL' $err
            if ($err -match 'invalid api key secret') { $keyRejected = $true }
            $fail++
        }
    }
}

if ($keyRejected) { Write-Step 'RESULT' 'NOKEY' 'канал БЯМ достигнут, но ключ не принят — нужен перезапуск после ввода действующего значения'; exit 4 }
if ($fail -eq 0) {
    $what = @()
    if (-not $SkipChat) { $what += 'генерация' }
    if (-not $SkipEmbeddings) { $what += 'эмбеддинги' }
    $scope = if ($what.Count) { $what -join ' и ' } else { 'каталог' }
    Write-Step 'RESULT' 'OK' "канал БЯМ жив: проверено — $scope"
    exit 0
}
Write-Step 'RESULT' 'FAIL' "проблемных шагов: $fail"
exit 1
