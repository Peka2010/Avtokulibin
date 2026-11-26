# Security: Non-Blocking SAST & Dependency Scanning

**Дата:** 2026-09-29
**Фаза:** Sprint 1 (1.23)
**Статус:** 📝 Documentation Only

---

## 1. Текущее состояние

### CI/CD Pipeline (.github/workflows/pipeline.yml)

| Сканирование | Стадия | Статус | Обозначение |
|-------------|--------|--------|-------------|
| **ruff** (lint/format) | pr-validation | ⚠️ Non-blocking (`|| true`) | Будет blocking в Sprint 2+ |
| **bandit** (SAST Python) | pr-validation | ⚠️ Non-blocking (`continue-on-error: true`) | **Blocking в Sprint 2+** |
| **safety** (dependency vuln) | pr-validation | ⚠️ Non-blocking (`|| true`) | **Blocking в Sprint 2+** |
| **trivy** (container CVE) | security-scan | ✅ Blocking (`exit-code: 1`) | Already blocking |

### Почему non-blocking в Sprint 0-1?

1. **Mock-first архитектура** — большая часть кода — заглушки, false positives от bandit высоки
2. **Быстрые итерации** — спринты 0-1 активная разработка, block CI = блокировка потока
3. **Не настроены snyk/sonarqube** — partial scanning даёт частичную картину
4. **Trivy уже блокирующий** — container-level CVE критичен с самого начала

---

## 2. План перехода к blocking (Sprint 2+)

### Sprint 2: Blocking Lint + Format
```yaml
# .github/workflows/pipeline.yml
- name: Lint (ruff)
  run: |
    cd src/backend
    ruff check .
    ruff format --check .
```
Убрать `|| true`. **Impact:** Любая ошибка линтера ломает CI.

### Sprint 3: Blocking SAST (bandit)
```yaml
- name: SAST Scan (bandit)
  run: |
    cd src/backend
    bandit -r src/ -f json -o bandit-report.json
    bandit -r src/ -ll --summary
  continue-on-error: false  # ← CHANGE
```
**Impact:** HIGH/MEDIUM findings от bandit будут ломать CI.
**Mitigation:** `# noqa: Bxxxx` для false positives.

### Sprint 4: Blocking Safety (dependency scan)
```yaml
- name: Safety check (dependencies)
  run: |
    cd src/backend
    safety check -r requirements.txt
    # Убрать || true
```
**Impact:** Known CVE в зависимостях сломает CI.
**Mitigation:** Обновлять зависимости каждые 2 недели.

### Sprint 6: Blocking Snyk + SonarQube (полный стек)
- Snyk: `snyk container test ...` — расширенный анализ контейнеров
- SonarQube: комплексный code quality + security gate
- **Blocking при:**
  - Security Hotspots > 0 unresolved
  - Code Smells > 50
  - Duplication > 3%
  - Coverage < 80%

---

## 3. Рекомендации по настройке bandit

### .bandit config (src/backend/.bandit)
```ini
[bandit]
skips: B101,B102
exclude_dirs: tests,migrations

[[tests]]
severity: MEDIUM
confidence: LOW
```

**Пропуски:**
- `B101` — `assert_used` (assert в тестах OK)
- `B102` — `exec_used` (alembic migrations используют op.execute)

### .safetyrc.yml
```yaml
ignore:
  - id: 70612  # Пример: известный false positive в зависимости
    reason: "False positive — affected function not used"
```

---

## 4. Чеклист перед переключением на blocking

| # | Критерий | Sprint | Status |
|---|----------|--------|--------|
| 1 | Нет HIGH/MEDIUM findings от bandit | Sprint 2 | ⬜ |
| 2 | Нет known CVE с severity HIGH+ | Sprint 3 | ⬜ |
| 3 | `safety check` проходит без игнорирований | Sprint 3 | ⬜ |
| 4 | ruff pass 100% | Sprint 2 | ⬜ |
| 5 | Команда готова к разбору false positives | Sprint 2 | ⬜ |
| 6 | Настроен auto-fix через ruff --fix | Sprint 2 | ⬜ |

---

## 5. Ссылки

- [Bandit docs](https://bandit.readthedocs.io/)
- [Safety DB](https://data.safelypython.com/)
- [Trivy docs](https://aquasecurity.github.io/trivy/)
- [Snyk CLI](https://github.com/snyk/cli)
