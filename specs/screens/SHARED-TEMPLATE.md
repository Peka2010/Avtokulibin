# Template: Shared Screen Specification

> **Use this as the base spec.** Each platform (web/ios/android) extends this with platform-specific implementation details.
> **Governing Rule:** RULE-6 in GIGACODE.md — Spec-Driven Development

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
| **Platform Status** | Web: ✅ Implemented | iOS: ⏳ Pending | Android: ⏳ Pending |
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

## Platform-Specific Files

Each platform extends this shared spec:

| Platform | File | Implementation Status |
|----------|------|:---------------------:|
| **Web** | `web/spec.md` | ✅ Implemented |
| **iOS** | `ios/spec.md` | ⏳ Pending |
| **Android** | `android/spec.md` | ⏳ Pending |
