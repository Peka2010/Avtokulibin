---
id: G-42
role: RN-Frontend
sp: 3
priority: medium
depends_on: [G-31]
spec: n/a
status: backlog
attempt: 0
---

# G-42 — OTA-каналы EAS Update + RuStore в релизном контуре

Основание: указание Human PO 2026-12-17 (OTA резко ускоряет выпуск мелких правок интерфейса минуя магазины; каналы dev/stage должны указывать на stage-API), решение **L3-17**; дополняет критерии **G-29** (EAS Build/Submit конвейер).

## Acceptance criteria

- [ ] В `src/mobile-rn/eas.json` зафиксированы профили `development` / `preview` / `production` с каналами (`channel`), `autoIncrement` для production
- [ ] Добавлен пайплайн `mobile-ota.yaml`: `eas update --branch <channel>` только для JS-изменений, отдельный от сборки бинарника; запрет OTA для изменений нативных модулей (правило фиксируется в `docs/why/`)
- [ ] Мобильный клиент в dev/preview ходит на **stage-API** (переменная окружения профиля), а не на прод — защита тестеров от продовой базы
- [ ] `eas submit` настроен для Google Play (сервисный ключ) и App Store (App Store Connect API key); **RuStore** — отдельный шаг публикации APK (из G-41-артефакта), статус модерации фиксируется в `docs/agent-runs/`
- [ ] `APP-STORE-*-PREP.md` пополнены секцией RuStore (или заведён `RUSTORE-PREP.md` — решает Release-Manager, фиксируется в RULE-7)
- [ ] Документирован релизный чек-лист: build → submit → OTA-канал → проверка на устройствах; откат OTA (возврат на предыдущий канал)

## Ссылки

`ADR-INDEX.md` (ADR-014), `20-scope.md` (G-26…G-29, G-31), `infrastructure/DEPLOYMENT-ARCHITECTURE.md` §2.4, `specs/screens/*/ios/spec.md`, `specs/screens/*/android/spec.md`, `APP-STORE-IOS-PREP.md`, `APP-STORE-ANDROID-PREP.md`
