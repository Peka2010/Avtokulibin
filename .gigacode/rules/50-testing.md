# 50 — Testing: порог качества и регресс

**Дата создания:** 2026-12-11 (Session 2612111)
**Источник:** DEVELOPMENT-PROTOCOL.md (корень, §7 Testing Protocol) как базовый протокол; Quality Gate definitions (Fazy/0-Analiz/07-Quality-Gate-Definition.md, Fazy/1-Design/06-Quality-Gate-Validation.md, Fazy/1-Design/17-Quality-Gate-Validation-Designer.md) как детализация QG-критериев для тестирования.

---

## Порог качества

- **Минимальное покрытие:** ≥ 80% (Backend: pytest-cov; Mobile RN (iOS+Android): **Jest + @testing-library/react-native** (coverage-istanbul), порог прежний — ADR-014; Xcode Coverage/JaCoCo — легаси нативного стека, не применяются).
- **Tester меряет и пишет результат:** после каждого шага 4 (Тестирование) tester запускает coverage-отчёт, фиксирует результат в `BUG-TRACKER.md` (для fail) и в коммите указывает coverage %.
- **CI не принимает коммит reviewer ниже порога:** если coverage < 80% — CI gate FAIL, reviewer не мержит.

## Типы тестов

### Юнит-тесты на бизнес-логику (из 60-defects.md)
- Каждый дефект B-BUG-XXX → юнит-тест, проверяющий исправление.
- Бизнес-логика из 60-defects.md (root cause analysis, acceptance criteria) → тест-кейсы.

### Интеграционные тесты на стыках
- **Мобильное ↔ Веб ↔ Бэкенд:** каждый API-контракт (из 00-project.md) → интеграционный тест для RN-клиента (сборки iOS/Android) и Web.
- Конгруэнтные изменения (DEVELOPMENT-PROTOCOL.md §1.4.1, ред. ADR-014) → единая RN-реализация прогоняется на обеих платформах (эмулятор/устройство); E2E — **Maestro** (опция Detox), требует stage-среды (G-32).
- Cross-platform bug testing (§1.4.2) → баг, найденный в RN на iOS, проверяется на Android и наоборот (платформенные оверрайды).

## Что tester НЕ пишет

- **Дизайн-чеки:** дизайн-валидация (D-QG-1…D-QG-14 из Fazy/1-Design/17-Quality-Gate-Validation-Designer.md) — это зона Designer Agent, не Tester.
- **UI-пиксель-перфект:** проверка соответствия wireframes — Designer Agent (шаг 1 проектирования).
- **Security-аудит:** STRIDE, OWASP, 152-ФЗ — Security Agent (шаг 2 проектирования).

---

**Владелец:** QA Agent (Tester)
**Связанные файлы:** `00-project.md`, `40-workflow.md`, `60-defects.md`, DEVELOPMENT-PROTOCOL.md (§7), `ADR-INDEX.md` (ADR-014), `docs/why/react-native-mobile-stack.md`
