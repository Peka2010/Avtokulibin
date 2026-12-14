# Template: Shared Screen Specification

> **Use this as the base spec.** Экран описан один раз в RN-реализации (`src/mobile-rn`, ADR-014); `web/spec.md` — веб-слой, `ios/spec.md` / `android/spec.md` — платформенные оверрайды RN-клиента (только различия).
> **Governing Rule:** RULE-6 in `.gigacode/rules/00-project.md` — Spec-Driven Development

---

## Feature: {feature-name}

| Field | Value |
|-------|-------|
| **Spec** | `{feature-name}` |
| **Version** | 1.0.0 |
| **Status** | approved |
| **Owner** | Designer Agent |
| **Approved By** | Product Owner |
| **Approved Date** | 2026-11-13 |
| **Last Updated** | 2026-11-13 |
| **Platform Status** | RN (iOS + Android): ⏳ Pending — единая база `src/mobile-rn` | Web: ✅ Implemented |
| **Scenarios** | S-{xx}...S-{yy} |
| **Screens** | {list of screen IDs} |

---

## Screens Covered

| # | Screen ID | Screen Title | Wireframe | Fields | Validation | States | Transitions |
|---|-----------|--------------|:---------:|:------:|:----------:|:-------:|:-----------:|
| 1 | {ID} | {Title} | ✅ | ✅ | ✅ | ✅ | ✅ |

---

## Wireframes

### {Screen Title} ({Screen ID})

```
┌─────────────────────────────────────────┐
│  ← Back          [Screen Title]  [⚙️]  │
│                                          │
│  (Wireframe content...)                  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  Field placeholder                │  │
│  └────────────────────────────────────┘  │
│                                          │
│  [Primary Action Button]                 │
└─────────────────────────────────────────┘
```

---

## Fields

| Field | Type | Required | Max Length | Validation | Placeholder |
|-------|------|:--------:|:----------:|-----------|-------------|
| `{field_name}` | `{type}` | ✅/❌ | `{max}` | `{rules}` | `{placeholder}` |

---

## Validation Rules

| Rule | Condition | Error Message | Trigger |
|------|-----------|---------------|---------|
| `{rule_name}` | `{condition}` | `{message}` | on_blur / on_submit / onChange |

---

## States

| State | Description | UI |
|-------|-------------|-----|
| **Default** | Normal state | Standard layout |
| **Loading** | Data fetching in progress | Skeleton/spinner |
| **Empty** | No data to display | Empty state + action button |
| **Error** | Error occurred | Error banner + retry button |
| **Success** | Action completed | Success confirmation |
| **Offline** | No network connection | Cached data + offline badge |

---

## Transitions

| Action | From | To | Trigger |
|--------|------|-----|---------|
| {action} | {Screen ID} | {Target Screen ID} | tap/click/swipe |

---

## API Mapping

| Action | Endpoint | Method | Request Body | Response |
|--------|----------|--------|--------------|----------|
| {action} | `/api/v1/{path}` | `{METHOD}` | `{json}` | `{json}` |

---

## Support Button

Per [Support-Feature-Design.md](../../Support-Feature-Design.md), ALL screens MUST include the `[⚙️]` support button in the header.

| Element | Placement | Icon | Action |
|---------|-----------|------|--------|
| Header support button | Top-right of header row | `⚙️` (gearshape) | Opens Support Menu (D-SUP-03) |

---

## RN-реализация (единая кодовая база)

> Стек: React Native + TypeScript, Expo SDK (Managed), expo-router (ADR-014).

### Компоненты

| Компонент | Экран | Примечание |
|-----------|-------|------------|
| `{Component}` | {ID} | {роль, состояние} |

### Состояния

| Состояние | Реализация |
|-----------|-----------|
| loading / empty / content / error | единый хук состояния экрана в `src/mobile-rn` |

### API mapping

| Действие | Метод клиента | Endpoint |
|----------|---------------|----------|
| {action} | `api.{feature}.{method}()` | `POST /api/v1/{path}` |

> Streaming-диагностика — SSE по ADR-013; токены — `expo-secure-store`.

---

## Platform-Specific Files

Base-секции этого файла общие; платформенные файлы — оверрайды RN-клиента (только различия iOS/Android):

| Platform | File | Роль |
|----------|------|------|
| **Web** | `web/spec.md` | слой SPA (Vanilla JS) |
| **iOS** | `ios/spec.md` | RN overlay: различия iOS |
| **Android** | `android/spec.md` | RN overlay: различия Android |
