---
id: G-41
role: SRE-Engineer
sp: 3
priority: high
depends_on: [G-40]
spec: n/a
status: backlog
attempt: 0
---

# G-41 — S3-контур артефактов CI (coverage, junit, preview-APK)

Основание: указание Human PO 2026-12-17 (у GitVerse исторически нет собственного хранения артефактов → выгрузка в S3 отдельным шагом), решение **L3-17**, `infrastructure/DEPLOYMENT-ARCHITECTURE.md` §2.4/§7.

Отличается от **G-37** (режим зеркала): здесь бакет нужен для артефактов джоб, а не для гит-зеркала; бакет гит-зеркала (A7b) остаётся отложенным указанием PO от 2026-12-17.

## Acceptance criteria

- [ ] Проверено машинно: поддерживает ли используемый набор раннеров GitVerse действие `actions/upload-artifact@v4` (результат — в `docs/agent-runs/`); если нет — единственный носитель артефактов S3
- [ ] Создан бакет (имя подтверждает PO; кандидат `avtokulibin-artifacts`) — **платная операция, исполняет только PO по своей команде** (`13-runtime.md` §13.8 п.6)
- [ ] Секреты `S3_*` заведены в «Секреты и переменные» GitVerse, добавлены в `infrastructure/SECRETS-REGISTRY.md` без значений (TD-20)
- [ ] Шаг выгрузки добавлен в `backend-ci`, `mobile-ci`, `mobile-release`, `web-deploy`; путь в бакете — `{job}/{run_id}/…`
- [ ] Публичный (для команды) URL артефакта попадает в отчёт `docs/agent-runs/…` и в комментарий PR; preview-APK доступен QA без доступа к кабинету
- [ ] Политика retention зафиксирована (например 30 дней для артефактов) — правило в `13-runtime.md` §13.6 после подтверждения PO

## Ссылки

`infrastructure/DEPLOYMENT-ARCHITECTURE.md`, `13-runtime.md` §13.6, `50-testing.md` (гейт `artifact-s3`), `20-scope.md` (G-37 — не путать), `scripts/mirror-sync.ps1`
