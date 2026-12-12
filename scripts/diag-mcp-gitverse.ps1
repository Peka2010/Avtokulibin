# diag-mcp-gitverse.ps1 — диагностика MCP-контура gitverse (B-BUG-56)
# Запуск: pwsh -NoProfile -File scripts/diag-mcp-gitverse.ps1
# Секреты не выводятся: печатаются только имена полей/статусы.
param([string]$Step = "all")

# Read-Host работает только на терминале. Агент запускает pwsh с -NonInteractive и перенаправленным
# stdin -> интерактивные шаги 4 и 8 пропускаются, а не блокируют выполнение до таймаута.
$canPrompt = -not [Console]::IsInputRedirected

function Section($n, $t) { Write-Host ("`n=== Шаг $n : $t ===") -ForegroundColor Cyan }
$cfgPath = Join-Path $env:USERPROFILE ".gigacode\settings.json"

# --- 1. Конфиг валиден (прецедент: settings.json был испорчен 2026-12-04) ---
Section 1 "settings.json: существование и валидность JSON"
if (-not (Test-Path $cfgPath)) {
    Write-Host "FAIL: файл не найден: $cfgPath" -ForegroundColor Red
    exit 1
}
Write-Host "OK: файл найден, LastWrite=$((Get-Item $cfgPath).LastWriteTime)"
try {
    $j = Get-Content $cfgPath -Raw | ConvertFrom-Json
    Write-Host "OK: JSON валиден"
} catch {
    Write-Host "FAIL: JSON битый -> $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Проверьте бэкапы: $($cfgPath).bak-20261212 / $($cfgPath).corrupted"
    exit 1
}

# --- 2. Сервер gitverse объявлен в mcpServers ---
Section 2 "mcpServers: наличие и описание gitverse"
$servers = $j.mcpServers.PSObject.Properties.Name
if (-not $servers) { Write-Host "FAIL: секция mcpServers пуста/отсутствует" -ForegroundColor Red; exit 1 }
Write-Host ("Серверы в конфиге: " + ($servers -join ", "))
if ($servers -notcontains "gitverse") {
    Write-Host "FAIL: gitverse НЕ объявлен -> причина отсутствия инструмента" -ForegroundColor Red
    exit 1
}
$g = $j.mcpServers.gitverse
Write-Host ("gitverse поля: " + ($g.PSObject.Properties.Name -join ", "))
if ($g.command) { Write-Host ("command: " + $g.command) }
if ($g.args)   { Write-Host ("args:    " + ($g.args -join " ")) }
if ($g.url)    { Write-Host ("url:     " + $g.url) }
if ($g.headers) { Write-Host ("headers (имена): " + ($g.headers.PSObject.Properties.Name -join ", ")) }
# проверка: Authorization — ссылка $secret, а не plaintext
$authVal = if ($g.headers) { $g.headers.Authorization } else { $null }
if ($authVal -like '$secret:*') { Write-Host "OK: Authorization — ссылка на secret-storage" }
elseif ([string]::IsNullOrEmpty($authVal)) { Write-Host "WARN: Authorization не задан" -ForegroundColor Yellow }
else { Write-Host "WARN: Authorization — literal (значение не печатаю)" -ForegroundColor Yellow }
if ($Step -eq "1" -or $Step -eq "2") { exit 0 }

# --- 3. Достижимость MCP-эндпоинта (единственный верный контур) ---
Section 3 "Сеть: mcp.gitverse.ru:443 + анонимный initialize"
$tcp = Test-NetConnection mcp.gitverse.ru -Port 443 -WarningAction SilentlyContinue
Write-Host ("TCP 443 (mcp.gitverse.ru): " + $(if ($tcp.TcpTestSucceeded) { "OK" } else { "FAIL" }))
$initBody = '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{"roots":{"listChanged":true},"sampling":{}},"clientInfo":{"name":"diag","version":"1.0"}}}'
$r3 = Invoke-WebRequest "https://mcp.gitverse.ru/" -Method POST -Body $initBody -ContentType "application/json" `
     -Headers @{ "Accept" = "application/json, text/event-stream" } -UseBasicParsing -SkipHttpErrorCheck -TimeoutSec 30
Write-Host ("initialize без Authorization -> HTTP " + $r3.StatusCode + " (ожидаем 401: по доку MCP требует аутентификацию)")
if ($r3.Headers["Mcp-Session-Id"]) { Write-Host "session-id выдан даже без токена — уточнить на сервере" -ForegroundColor Yellow }
Write-Host "NOTE: REST gitverse.ru/api/* для проб НЕ использовать: v4 -> 429 (WAF), v3/v6 -> 404 (нет таких путей)."
if ($Step -eq "3") { exit 0 }

# --- 4. Токен валиден (ручной ввод, значение не попадает в лог/историю) ---
if (($Step -notin @("all", "4")) -or -not $canPrompt) {
    Section 4 "Проверка токена — ПРОПУЩЕН (запустите: pwsh -File scripts/diag-mcp-gitverse.ps1 -Step 4)"
    if (-not $canPrompt) { Write-Host "stdin не терминал: ручной ввод токена невозможен — шаг 4 выполняется только в интерактивной консоли." -ForegroundColor Yellow }
} else {
Write-Host "Токен MCP = токен Публичного API GitVerse (docs/ai/mcp: 'использует тот же токен авторизации')."
Write-Host "Вставьте НОВЫЙ personal access token (вводится локально, не в чат):"
$tok = (Read-Host "Token").Trim()
if (-not $tok) { Write-Host "SKIP: пусто" -ForegroundColor Yellow; exit 0 }
Write-Host "--- 4a. MCP-контур (главный): initialize c Authorization ---"
$r4 = Invoke-WebRequest "https://mcp.gitverse.ru/" -Method POST -Body $initBody -ContentType "application/json" `
     -Headers @{ "Authorization" = "Bearer $tok"; "Accept" = "application/json, text/event-stream" } `
     -UseBasicParsing -SkipHttpErrorCheck -TimeoutSec 30
switch ($r4.StatusCode) {
    200 { Write-Host "OK: 200, токен жив (serverInfo в теле ниже)" -ForegroundColor Green }
    401 { Write-Host "FAIL: 401 — токен отозван или отсутствует префикс 'Bearer ' (raw -> 401, см. S86)" -ForegroundColor Red }
    default { Write-Host ("HTTP {0}" -f $r4.StatusCode) -ForegroundColor Yellow }
}
if ($r4.Content) { Write-Host ($r4.Content.Substring(0, [Math]::Min(300, $r4.Content.Length))) }
Write-Host "--- 4b. Публичный API (вторично; WAF может давать 429 — не критично) ---"
foreach ($variant in @(
    @{ n = "Authorization: Bearer"; h = @{ "Authorization" = "Bearer $tok" } },
    @{ n = "Authorization: <raw>";  h = @{ "Authorization" = $tok } },
    @{ n = "PRIVATE-TOKEN";         h = @{ "PRIVATE-TOKEN" = $tok } })) {
    $r = Invoke-WebRequest "https://gitverse.ru/api/v4/user" -Headers $variant.h -UseBasicParsing -SkipHttpErrorCheck -TimeoutSec 30
    if ($r.StatusCode -eq 200) {
        $login = ($r.Content | ConvertFrom-Json).username
        Write-Host "OK: $($variant.n) -> 200, username=$login" -ForegroundColor Green
        break
    } else {
        Write-Host ("{0} -> HTTP {1}" -f $variant.n, $r.StatusCode)
    }
}
Write-Host "Скоупы: токен создаётся с отмеченными сущностями (Репозитории, Задачи, ...); read-only требует Чтения."
Write-Host "Проверка скоупов — шаг 8 (403 на отдельных инструментах = не отмечены сущности, токен при этом валиден)."
if ($Step -eq "4") { exit 0 }
}

# --- 5. Credential Manager: старая учётка git:https://gitverse.ru ---
Section 5 "Windows Credential Manager"
$cm = cmdkey /list 2>$null | Select-String -Pattern "gitverse"
if ($cm) { Write-Host "НАЙДЕНО (требует обновления/удаления при ротации):"; $cm | ForEach-Object { Write-Host "  $_" } }
else     { Write-Host "OK: записей gitverse нет" }
if ($Step -eq "5") { exit 0 }

# --- 6. Git-доступ к репозиторию (SSH) ---
Section 6 "Git: remote и ls-remote"
$repo = "C:\Users\user\Avtokulibin"
$env:GIT_TERMINAL_PROMPT = '0'
$env:GIT_SSH_COMMAND = 'ssh -o BatchMode=yes -o ConnectTimeout=10'
git -C $repo remote -v
git -C $repo ls-remote --heads origin 2>&1 | Select-Object -First 3 | ForEach-Object { Write-Host $_ }
if ($Step -eq "6") { exit 0 }

# --- 7. Secret storage (шаг 8 зависит от наличия storage) ---
Section 7 "состояние .protected-storage"
$ps = Join-Path $env:USERPROFILE ".gigacode\.protected-storage"
if (Test-Path $ps) {
    Get-ChildItem $ps -Force | Select-Object Name, Length, LastWriteTime | Format-Table -AutoSize
    if (Test-Path (Join-Path $ps "mcp-secrets-v2.bin")) { Write-Host "OK: mcp-secrets-v2.bin присутствует" }
    else { Write-Host "FAIL: mcp-secrets-v2.bin отсутствует -> `$secret-ссылка не разрешится" -ForegroundColor Red }
} else { Write-Host "FAIL: каталог не найден" -ForegroundColor Red }

# --- 8. Ручной хендшейк по docs/ai/mcp: initialize -> notifications/initialized -> tools/list -> tools/call ---
if (($Step -notin @("all", "8")) -or -not $canPrompt) {
    Section 8 "Хендшейк MCP — ПРОПУЩЕН (запустите: pwsh -File scripts/diag-mcp-gitverse.ps1 -Step 8)"
    if (-not $canPrompt) { Write-Host "stdin не терминал: ручной ввод токена невозможен — шаг 8 выполняется только в интерактивной консоли." -ForegroundColor Yellow }
} else {
Section 8 "Хендшейк MCP (по https://gitverse.ru/docs/ai/mcp/)"
$tok8 = (Read-Host "Token").Trim()
if (-not $tok8) { Write-Host "SKIP: пусто" -ForegroundColor Yellow; exit 0 }
$base = "https://mcp.gitverse.ru/"
$hdr = @{ "Authorization" = "Bearer $tok8"; "Accept" = "application/json, text/event-stream" }
$session = $null

$r8 = Invoke-WebRequest $base -Method POST -Body $initBody -ContentType "application/json" -Headers $hdr -UseBasicParsing -SkipHttpErrorCheck -TimeoutSec 30
Write-Host ("1) initialize -> HTTP " + $r8.StatusCode)
if ($r8.StatusCode -ne 200) { Write-Host "STOP: сервер не принял токен (401 = отозван/неверен)" -ForegroundColor Red; exit 1 }
$session = $r8.Headers["Mcp-Session-Id"]
Write-Host ("   Mcp-Session-Id: " + $(if ($session) { $session } else { "НЕ ВЫДАН" }))

$notif = '{"jsonrpc":"2.0","method":"notifications/initialized","params":{}}'
$r8b = Invoke-WebRequest $base -Method POST -Body $notif -ContentType "application/json" `
       -Headers (@{ "Authorization" = "Bearer $tok8"; "Accept" = "application/json, text/event-stream"; "Mcp-Session-Id" = $session }) `
       -UseBasicParsing -SkipHttpErrorCheck -TimeoutSec 30
Write-Host ("2) notifications/initialized -> HTTP " + $r8b.StatusCode)

$toolsBody = '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{"cursor":null}}'
$r8c = Invoke-WebRequest $base -Method POST -Body $toolsBody -ContentType "application/json" `
       -Headers (@{ "Authorization" = "Bearer $tok8"; "Accept" = "application/json, text/event-stream"; "Mcp-Session-Id" = $session }) `
       -UseBasicParsing -SkipHttpErrorCheck -TimeoutSec 60
$json = $null
try { $json = $r8c.Content | ConvertFrom-Json } catch { Write-Host "WARN: ответ не JSON (возможно SSE-поток)" -ForegroundColor Yellow }
$toolNames = @()
if ($json -and $json.result.tools) { $toolNames = @($json.result.tools | ForEach-Object { $_.name }) }
Write-Host ("3) tools/list -> HTTP " + $r8c.StatusCode + ", инструментов: " + $toolNames.Count)
if ($toolNames.Count -gt 0) {
    Write-Host ("   выборка: " + (($toolNames | Select-Object -First 8) -join ", "))
    Write-Host "   (док от апреля 2026 заявляет 61 инструмент; сверьте фактический список — сервер мог обновиться)"
}

foreach ($probe in @("get_my_user_info", "list_repositories")) {
    $callBody = '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"' + $probe + '","arguments":{}}}'
    $r8d = Invoke-WebRequest $base -Method POST -Body $callBody -ContentType "application/json" `
           -Headers (@{ "Authorization" = "Bearer $tok8"; "Accept" = "application/json, text/event-stream"; "Mcp-Session-Id" = $session }) `
           -UseBasicParsing -SkipHttpErrorCheck -TimeoutSec 60
    $line = "4) tools/call $probe -> HTTP $($r8d.StatusCode)"
    if ($r8d.StatusCode -eq 200) {
        try {
            $c = ($r8d.Content | ConvertFrom-Json).result.content[0].text
            $parsed = $c | ConvertFrom-Json
            $line += "  Result: " + (($parsed.PSObject.Properties.Name | Select-Object -First 1))
            if ($parsed.Result.login) { $line += " login=" + $parsed.Result.login }
            Write-Host $line -ForegroundColor Green
        } catch { Write-Host ($line + "  (не разобрал result.content[0].text)") -ForegroundColor Yellow }
    } elseif ($r8d.StatusCode -eq 403) {
        Write-Host ($line + "  СКОУПЫ: у токена не отмечена сущность — выпустить токен с нужными чекбоксами") -ForegroundColor Red
    } else {
        Write-Host $line -ForegroundColor Yellow
    }
}
Write-Host "Диагностика хендшейка завершена. 401 = токен мёртв; 403 на инструменте = скоупы; 200+login = контур живой, ищем клиентский флаг."
}

Write-Host "`nИтог: если шаги 1-3, 7-8 зелёные, а инструмента нет в чате — клиентский флаг, а не конфиг и не токен."
Write-Host "Проверить IDE-конфиг (именно он определяет регистрацию инструментов):"
Write-Host ("  Get-Content " + (Join-Path $env:APPDATA 'GIGAIDE\GIGAIDE-2026.1\options\gigacode.mcp.xml') + " | Select-String 'enabled|name'")
Write-Host "значение enabled=false сохраняется CliMcpSyncService при импорте из settings.json (userEditing=false) -> включать toggle'ом в UI GigaCode."
Write-Host "Затем: новая сессия чата и вызов get_my_user_info."
