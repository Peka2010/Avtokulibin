# Session 86 (2026-12-12 → 2026-12-13 00:14) — MCP GitVerse рабочий контур, B-BUG-56 VERIFIED

**Ветка:** `main` · **Чекпоинт:** v2.5 · **Тег:** `session-86-final` · **Anchor HEAD:** `6522d5c` (chore(backup))

---

## Метрики (RULE-13)

- Парсер: `SOURCE FROZEN` — новейшая запись `usage_record.jsonl` от 2026-12-04 (8,4 дня). Токены S86 = **N/A (data loss)**, по правилу B-BUG-55 (не предыдущие значения).
- Расчёт без diff (CSV не изменился) — коммит `chore(metrics)` не создавался.
- M1=27 505 226 · C1=178 783,97 ₽ — lifetime, заморожены.
- Привязка SP: `logs/session-task-registry.csv` → строка `2026-12-13 = B-BUG-56, TD-17, TD-18`.

## Итоги по задачам

### B-BUG-56 → VERIFIED (P2, 1 SP)

Закрытие по команде PO «закрывай B-BUG-56» (2026-12-12). Ротация токена завершена Human PO:
шаг 1 — отзыв старого + выпуск нового (подтверждено PO); шаг 2 — учётка Windows
`git:https://gitverse.ru` удалена (`cmdkey`, проверка `-Step 5`); шаг 3–4 — новый токен в
`.protected-storage` (22:21), IDE toggle `Enabled` + новая сессия; шаг 5 — проверка.

Проверка закрытия (60-defects, по 50-testing) — пройдена в финальной сессии:
1. `get_my_user_info` → `login: Peka2010` (id 329278) — 200;
2. read-only к разным сущностям без 403: `list_issues(Peka2010/Avtokulibin)` → 200,
   `actions_list(list_workflow_runs)` → 200 — скоупы токена подтверждены;
3. факт отзыва старого токена подтверждён PO (агент не извлекает секрет из хранилища
   для прогона 401; контур проверки — `scripts/diag-mcp-gitverse.ps1 -Step 8` на будущих ротациях).

Коммит закрытия: `9905209`.

### MCP GitVerse — истинный корень «нет инструментов в чате»

Не токен и не CLI-конфиг, а **`enabled=false`** в IDE-конфиге
`%APPDATA%\GIGAIDE\GIGAIDE-2026.1\options\gigacode.mcp.xml` (`HttpMcpConfiguration gitverse`,
`fromCli=true`); `CliMcpSyncService` при импорте из `settings.json` сохраняет IDE-флаг →
правки конфига и рестарты не давали инструментов. Лечение: toggle в UI
Settings → Tools → GigaCode → MCP Servers → gitverse → Enabled, затем **новая сессия чата**
(список инструментов фиксируется на старте сессии). Подтверждено в финальной сессии S86.

Гипотеза начала S86 «конфиг читается на старте сессии» — не подтверждена как корень
(зафиксировано в 60-defects.md до уточнения).

### Диагностика и разбор документации

- `scripts/diag-mcp-gitverse.ps1` — послойная диагностика (settings.json → объявление сервера →
  сеть → эндпоинт → токен → WinCred → SSH → storage), неинтерактивный пропуск шагов 4/8
  (гард `$canPrompt`, `827e47c`); `scripts/diag-mcp-endpoint.ps1` — initialize с Bearer/raw.
- Ловушка: `gitverse.ru/api/*` — v4 → 429 (WAF), v3/v6 → 404; проверки токена — только через
  `mcp.gitverse.ru` (ручной хендшейк: `initialize → notifications/initialized → tools/list →
  tools/call`, данные в `result.content[0].text`).
- Официальный рецепт (gitverse.ru/docs/ai/mcp) — generic-шаблон, схеме GigaCode не соответствует
  (`servers`/`type`/`url`/`${input:}`/env не применимы); рабочий конфиг **не менялся**.
  Расхождение доков: заявлено 61 инструмент, `tools/list` → 68.

### Tech Debt (добавлено в `70-techdebt.md`, Sprint 23 → 25 SP)

- **TD-17** (2 SP): хук RULE-5 Level-1 не установлен (`core.hooksPath` пуст, pre-commit нет) —
  защита protected-файлов только на git-истории и ручных бэкапах.
- **TD-18** (1 SP, частично): `.gigaide/` → `.gitignore` + `git rm --cached` (убран timestamp-шум
  `6dcd2c1`); остаток — ревизия прочих не-проектных файлов в индексе.
- Коммиты: `34be230` (gitignore/untrack + TD-записи).

## Коммиты сессии

`f94372f` (docs B-BUG-56: rationale+диагностика) → `ec5e58d` (diag-скрипты) → `31cb129`
(fix: корень enabled=false) → `34be230` (chore TD-17/TD-18) → `827e47c` (fix diag неинтерактив)
→ `16f6c35` (docs шаг 2 ротации) → `9905209` (docs B-BUG-56 VERIFIED) → `6522d5c`
(chore backup) → коммит чекпоинта v2.5 + тег `session-86-final`.

## Переносы / открытое

- План RN: **зона 6** (specs-ветка, гейт 0.3 — ожидает команды PO «перенеси в ветку specs», L3-8);
  **grep-аудит зоны 9** — перенесён.
- **B-BUG-55 VERIFIED** — ожидает первую CLI-сессию с живым `usage_record.jsonl`.
- **TD-15** — ₽/час ролей: данные вносит только PO.
- Гейт 0.8 (ADR-015 Accepted + бюджет L3-9) — открыт.
