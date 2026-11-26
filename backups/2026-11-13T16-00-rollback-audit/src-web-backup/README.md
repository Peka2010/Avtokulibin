# 🌐 AutoKulibin Web

**Версия:** 1.0.0
**Дата:** 2026-11-05
**Проект:** DTSNSSUM — AI-агент «Автоконсультант АвтоКулибин»

---

## Быстрый старт

### Запуск локально

```bash
cd src/web
python3 -m http.server 8080
# Откройте http://localhost:8080
```

### Структура проекта

```
src/web/
├── index.html              ← Главное приложение (SPA с маршрутизацией)
├── css/
│   ├── design-tokens.css   ← CSS variables из дизайн-системы
│   ├── base.css            ← Reset + базовая типографика
│   ├── components.css      ← Кнопки, карточки, чипы, алерты
│   └── layout.css          ← Шапка, сайдбар, адаптив
├── screens/                ← Стенд-олон страницы для скриншотов
│   ├── parts-detail.html
│   └── payment-result.html
├── js/                     ← (Sprint 10 — production mode)
├── assets/
└── docs/
```

## Демо-режим

Все данные захардкожены (mock-first). Для инвесторских презентаций:

1. Откройте `index.html`
2. Введите номер телефона (или нажмите «Получить код» — предзаполнено)
3. Код авторизации (482159) — предзаполнен
4. Навигация через сайдбар или кнопки на экране

### Скриншоты для инвесторов

Рекомендуемое разрешение: **1920×1080**

| Скриншот | URL/Маршрут | Описание |
|----------|-------------|----------|
| 01 | `/` → Login | Экран входа с телефоном |
| 02 | `/dashboard` | Мой гараж — 3 автомобиля |
| 03 | `/diagnosis/input` | Ввод симптомов |
| 04 | `/diagnosis/streaming` | Процесс диагностики (прогресс) |
| 05 | `/diagnosis/result` | Результат с confidence scores |
| 06 | `/parts` | Поиск запчастей |
| 07 | `screens/parts-detail.html` | Детали запчасти + аналоги |
| 08 | `/collections` | Коллекции |
| 09 | `/techcards` | Техкарты |
| 10 | `/billing` | Оплата |
| 11 | `/profile` | Профиль |
| 12 | `/admin` | Панель администратора |

### Как захватить скриншот

```bash
# 1. Запустите сервер
cd src/web && python3 -m http.server 8080

# 2. Откройте в Chrome
open http://localhost:8080

# 3. Откройте DevTools (F12) → Toggle device toolbar
#    Установите: 1920×1080
#    Disable Chrome UI (Cmd+Shift+P → "Disable device mode" если нужно)

# 4. Перейдите на нужный маршрут
# 5. Нажмите Cmd+Shift+S → Full page screenshot

# 6. Сохраните как screenshot-NN-name.png
```

---

## Production Mode (Sprint 10)

В production режиме все данные подтягиваются из FastAPI бэкенда:

```javascript
// js/api.js (будет в Sprint 10)
const API_BASE = 'https://api.autokulibin.ru/api/v1/';

// Тоггл между mock и production:
const USE_MOCK = false; // true = demo mode
```

### Требования для production

- FastAPI backend (Sprint 5.2+)
- JWT auth (SMS → token)
- SSE streaming (diagnosis)
- CORS configured on backend

### Деплой

```bash
# Статический сайт на любом CDN
aws s3 sync src/web/ s3://autokulibin-web/ --delete

# Или GitHub Pages
npx serve src/web -l 3000 &
```

---

## Дизайн-токены

Все CSS variables соответствуют iOS/Android дизайн-системе:

```css
:root {
  --ak-primary: #1A73E8;
  --ak-text-primary: #202124;
  --ak-bg-primary: #FFFFFF;
  --ak-spacing-md: 16px;
  --ak-radius-md: 8px;
  /* ... см. css/design-tokens.css */
}
```

Полный список: `Фазы/1-Design/12-Design-Tokens.md`

---

## Связанные документы

- **ROADMAP-WEB-VERSION.md** — План разработки web-версии
- **FAKE-REGISTRY.md** — Mock-объекты
- **01-API-Contract.yaml** — OpenAPI спецификация бэкенда

---

*Автор: GigaCode Agent*
*Последнее обновление: 2026-11-05*
