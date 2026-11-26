# UNIQUE-NAMING-CONVENTIONS — Правила уникальных имён артефактов

**Дата создания:** 2026-10-29
**Проект:** DTSNSSUM — AI-агент «Автоконсультант АвтоКулибин»
**Применимость:** Все артефакты в обоих треках проекта

---

## 🎯 Правило

> **Никаких одинаковых filenames между треками.** Каждый артефакт имеет уникальный путь.
>
> **Цель:** Исключить путаницу при навигации, grep-поиске, коммитах, ссылках.

---

## 📋 Матрица уникальных имён

### Базовые артефакты

| Артефакт | DEV Track (`master`) | MKTG Track (`track/marketing-investor`) |
|----------|---------------------|----------------------------------------|
| **Чекпоинт** | `DEV-CHECKPOINT.md` | `Fazy/3-Marketing/MKTG-CHECKPOINT.md` |
| **Спринты** | `Sprints.md` | `Fazy/3-Marketing/MKTG-SPRINTS.md` (будущее) |
| **План** | `DEVELOPMENT-PROTOCOL.md` | `Fazy/3-Marketing/INVESTOR-TRACK-PLAN.md` |
| **Контекст** | `PROJECT-CONTEXT.md` | `Fazy/3-Marketing/PROJECT-CONTEXT.md` (будущее) |

### Общие артефакты (оба трека)

| Артефакт | Путь | Примечание |
|----------|------|------------|
| **Мастер-план** | `Fazy/3-Marketing/MASTER-PLAN.md` | Связующее звено между треками |
| **Глоссарий** | `GLOSSARY.md` | Общий для обоих треков |
| **ADR** | `ADR-INDEX.md` | Архитектурные решения (общий) |
| **Cross-Ref** | `CROSS-REFERENCE.md` | Перекрёстные ссылки (общий) |

### Исключения (общие артефакты)

Следующие файлы общие для обоих треков — их имена уникальны по умолчанию:

| Файл | Назначение |
|------|------------|
| `README.md` | Главная документация проекта |
| `GLOSSARY.md` | Термины и аббревиатуры |
| `ADR-INDEX.md` | Архитектурные решения |
| `CROSS-REFERENCE.md` | Перекрёстные ссылки |
| `docker-compose.yml` | Локальная инфраструктура |
| `PROJECT-CONTEXT.md` | Исходный контекст проекта |

---

## 🔧 Шаблон для новых артефактов

При создании нового артефакта в любом треке следуйте шаблону:

### Для DEV Track (master)

```
[PREFIX]-[ARTIFACT-TYPE]-[SUFFIX].md
```

Примеры:
- `DEV-CHECKPOINT.md` — чекпоинт DEV
- `DEV-ARCHITECTURE.md` — архитектура DEV
- `DEV-TEST-REPORT.md` — отчёт тестов DEV

### Для MKTG Track (track/marketing-investor)

```
Fazy/3-Marketing/[PHASE]/[PREFIX]-[ARTIFACT-TYPE]-[SUFFIX].md
```

Примеры:
- `Fazy/3-Marketing/MKTG-CHECKPOINT.md` — чекпоинт MKTG
- `Fazy/3-Marketing/3.0-Investor-Deck/INVESTOR-DECK-OUTLINE.md`
- `Fazy/3-Marketing/3.2-Business-Case/RESOURCE-PLAN-v1.md`

### Правило PREFIX

| Трек | Префикс для общих артефактов |
|------|---------------------------|
| DEV | `DEV-` |
| MKTG | `MKTG-` или без префикса (если путь уникален) |

---

## 📌 Конкретные примеры

### ❌ ПРАВИЛЬНО (дубликат имён)

```
CHECKPOINT.md          ← есть на master и в marketing — КОНФЛИКТ
CHECKPOINT.md          ← нельзя отличить
```

### ✅ ПРАВИЛЬНО (уникальные имена)

```
DEV-CHECKPOINT.md                      ← DEV Track, корень
Fazy/3-Marketing/MKTG-CHECKPOINT.md    ← MKTG Track, маркетинг-директория
```

### ❌ ПРАВИЛЬНО (будущее — если будет дубликат)

```
Fazy/3-Marketing/SPRINTS.md            ← конфликт с Sprints.md на master
```

### ✅ ПРАВИЛЬНО (будущее — уникальные имена)

```
Sprints.md                                        ← DEV Track
Fazy/3-Marketing/MKTG-SPRINTS.md                  ← MKTG Track
```

---

## 🔍 Грин-чеклист перед коммитом

Перед коммитом нового артефакта проверьте:

1. **[ ]** Есть ли уже файл с таким именем в другом треке?
2. **[ ]** Если да — добавлен ли уникальный префикс (`DEV-` / `MKTG-`)?
3. **[ ]** Уникален ли полный путь от корня репозитория?
4. **[ ]** Обновлены ли все ссылки в соседних файлах?

### Проверка

```bash
# Проверить, есть ли уже файл с таким именем в проекте
git ls-files | grep -i "FILENAME.md"

# Пример: проверка CHECKPOINT.md
git ls-files | grep -i "checkpoint.md"
# Должно показать:
# DEV-CHECKPOINT.md
# Fazy/3-Marketing/MKTG-CHECKPOINT.md
```

---

## 📊 Текущее состояние (2026-10-29)

| Артефакт | DEV | MKTG | Конфликт? |
|----------|-----|------|-----------|
| Чекпоинт | `DEV-CHECKPOINT.md` | `Fazy/3-Marketing/MKTG-CHECKPOINT.md` | ✅ Нет |
| Спринты | `Sprints.md` | *(не создан)* | ⬜ N/A |
| План | `DEVELOPMENT-PROTOCOL.md` | `Fazy/3-Marketing/INVESTOR-TRACK-PLAN.md` | ✅ Нет |
| Контекст | `PROJECT-CONTEXT.md` | *(не создан)* | ⬜ N/A |
| Мастер-план | — | `Fazy/3-Marketing/MASTER-PLAN.md` | ✅ Нет (общий) |

---

## 📌 Ключевые решения

| Решение | Дата | Трек | Статус |
|---------|------|------|--------|
| Переименовать CHECKPOINT.md → DEV-CHECKPOINT.md | 2026-10-29 | DEV | ✅ |
| Создать MKTG-CHECKPOINT.md | 2026-10-29 | MKTG | ✅ |
| Правило уникальных имён | 2026-10-29 | Оба | ✅ |

---

*Последнее обновление: 2026-10-29*
*Авторы: DEV Track + MKTG Track Leads*
