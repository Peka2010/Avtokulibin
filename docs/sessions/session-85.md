# Session 85 — детали (2026-12-12)

**Темы:** обращение к чекпоинту (синхронен) · план RN-миграции: зоны 3, 4, 5, 5I, 5I-C+7 · замечание PO по метрикам → B-BUG-55 (заморозка источника) + ADR-016 (Accepted) · финализация.

## RULE-13: инициализация метрик (старт S85)

Парсер: `logs/token-consumption.csv` — 2 строки (окна S83/S84 закрытые); строки S84–S85 появятся в jsonl после закрытия окон (прецедент S83→S84), пересчёт — на старте S86.

| Метрика | Значение | Примечание |
|---------|----------|------------|
| M1 | 27 505 226 | без изменений с финализации S84 |
| M2 | 13 752 613 | 2 строки CSV |
| M3/M4/M5 | 0 | tagged tokens=0 — ожидает закрытия окон |
| M6 | 13 752 613 | WARNING fallback (task IDs нет в коммитах) |
| M7 | 611 185.74 | |
| M8–M10 | N/A | TD-14 / PLAN-TRIGGER-02 |
| C1 | 178 783.97 ₽ | GigaCode 6,5 ₽/1K (ставка PO) |

## Зоны плана RN-миграции (`.gigacode/plans/1797073988139-tidy-moon.plan.md`)

| Зона | Коммиты | Содержание |
|------|---------|------------|
| 3 | `8fac7bc`, `f008324` | DEVELOPMENT-PROTOCOL v1.1 (§1.2/1.4/2.4/3.1/6/7 RN), README (Architecture RN), GLOSSARY v1.1 (§3.1 RN / §3.2 Legacy, §6 инструменты) |
| 4 | `282e397` | Аддендумы V3 BT/ST (6+9 строк было→стало), RTM v2.1 (BRD-10/EP-09 RN-оверрайды) |
| 5 | `3cf4b35` | 05-System-Architecture v3.0 (v16.0), changelog v16.0 (ACR-16.1–16.9, M1–M6), точечно 04/09/12/13/14/15/16/19 + QG 07-Definition (QG-2.8–2.13 RN, FG-7/8), 17 |
| 5I | `b89aa45` | `infrastructure/ENVIRONMENTS.md` (матрица сред, каналы, 152-ФЗ, финансы→0.8), `INTEGRATIONS.md` (стыки I-1…I-7), риски R-36…R-41 (R-41 Mac — Mitigated), Resource-Allocation, Roadmap |
| 5I-C+7 | `feb2ede` | ENVIRONMENT-GUIDE v2.0 (§4/§5 → RN+Expo, winget, EAS), APP-STORE-*-PREP → eas build/submit |
| 8–процесс | `e674387` | B-BUG-54 VERIFIED, PLAN-TASK-01 → findings, этот файл |

**Grep-аудит (элементы 1–7 зоны 9):** live-остатки `SwiftUI|Jetpack Compose|Xcode Coverage|JaCoCo|swift5|ktlint` = 0 в изменённых артефактах (только Legacy-секция GLOSSARY и отрицания); счётчики 20-scope = факт; binding RN-роли в матрице (S84). Полный прогон зоны 9 — на финализации S86 при закрытии плана.

## Метрики: B-BUG-55 + ADR-016 (волны S85.2–S85.3, по замечанию PO)

**Root causes:** ① `usage_record.jsonl` пишет только CLI; с 04.12 работа в GIGAIDE, который токены не логирует (проверены agent-chats/events/OTel/options); ② 04.12 15:50 `~/.gigacode/settings.json` испорчен CMD-записью — восстановлен (бэкап `.bak-20261212`); ③ ложная гипотеза «строки по закрытии окон» — опровергнута, зафиксирована в why. **Токены S80–S85 невосстановимы → N/A (data loss).**
**Сделано:** парсер — дедуп sessionId + `SOURCE FROZEN`; калькулятор — `logs/session-task-registry.csv` (S83→B-BUG-54 2SP, S85→B-BUG-55 3SP); конвенция task-ID в коммитах (40-workflow; нарушалась 2/24); RULE-13 — контроль живости; `docs/why/metrics-pipeline-2026-12.md`. Коммиты: `9957178` → `65b9456` → `79bf9fb`.
**ADR-016 (Accepted PO):** IDE-независимый учёт — адаптеры `logs/sources/` + `collect-usage.ps1`, methods exact/approx/billing, раздельные M1-exact/M1-approx; отклонены MITM-прокси и браузерное расширение. Реализация — **TD-16 (3 SP, Sprint 23)**.

## Очередь Session 86

1. **TD-16** — коллектор + адаптеры + M1-exact/approx (ADR-016); калибровка approx по первой живой CLI-сессии.
2. Зона 6 (BLOCKED): «перенеси в ветку specs» — тег `specs-pre-rn`, шаблоны/спеки → RN-оверрайд семантика (L3-8).
3. Гейты: 0.3 (specs), 0.5 (G-23/G-24 PENDING — подтверждено фактом), **0.8 (ADR-015 Accepted + бюджет L3-9 — ждёт PO)**.
4. Метрики: верификация M3/M4-тегирования по закрытым окнам S84–S85.
5. Открытый риск: GigaChat остановлен — миграция LLM cloud.ru закреплена архитектурно (ADR-015 Proposed).

## Наблюдения

1. **Парсер не видит окна S84/S85** — объяснено в волне S85.2: источник CLI-only, не «задержка закрытия»; пункт наблюдений S83→S84 был ложным.
2. **Инцидент финализации:** findings сессии были ошибочно дописаны в корневой `90-retrospective.md` (дубль против RULE-7); перенесено в `.gigacode/rules/90-retrospective.md`, корневой файл удалён (не был в git).
3. **Stop&resume:** пользователь ставил паузу на середине финализации; второй перенос findings выполнен с корректным экранированием.
