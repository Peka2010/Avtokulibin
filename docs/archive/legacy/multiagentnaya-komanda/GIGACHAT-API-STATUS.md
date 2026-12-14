# GigaChat API — Ограничение доступа

**Дата:** 2026-09-28
**Статус:** ⚠️ GigaChat API недоступен из внутренней сети
**Resolution:** Используется Mock-клиент для разработки

## Проблема

GigaChat API (внешние серверы Sber) недоступен из корпоративной сети по причинам сетевой безопасности.
Внешние API вызовы блокируются firewall / proxy настройками.

## Текущее решение

Подключён **Mock GigaChat Client** (`clients/gigachat_mock.py`), который:
- ✅ Возвращает те же атрибуты: `content`, `usage`, `estimated_cost_rub`
- ✅ Имитирует задержку сети (0.5 сек + random jitter)
- ✅ Генерирует контекстно-зависимые ответы для разных агентов
- ✅ Считает токены и стоимость для биллинга
- ✅ Полностью совместим с `clients/gigachat_client.py` API

## Файлы

| Файл | Назначение |
|---|---|
| `clients/gigachat_client.py` | Production client (GigaChat SDK 0.2.3+, retry, rate-limit) |
| `clients/gigachat_mock.py` | Mock client для разработки и тестирования |
| `scripts/setup_credentials.py` | Настройка credentials (подключить реальный endpoint) |
| `scripts/setup_gigachat.py` | Legacy setup script |

## Переключение режимов

### Mock (текущий — для разработки)
```python
from clients.gigachat_mock import MockGigaChatClient

client = MockGigaChatClient()
response = await client.chat_with_system("system prompt", "user query")
```

### Production (после подключения внутреннего endpoint)
```python
from clients.gigachat_client import GigaChatClient
from config.settings import settings

client = GigaChatClient(
    credentials=settings.gigachat_credentials,
    model=settings.default_model,
)
response = await client.chat_with_system("system prompt", "user query")
```

## Чек-лист подключения GigaChat API

- [ ] Запросить внутренний endpoint у сетевого архитектора
- [ ] Протестировать доступ: `curl -v https://<internal-gigachat-endpoint>`
- [ ] Обновить `.env`: `GIGACHAT_INTERNAL_ENDPOINT=https://...`
- [ ] Обновить `clients/gigachat_client.py` для использования внутреннего endpoint
- [ ] Запустить тест: `PYTHONPATH=. python scripts/setup_credentials.py --test`
- [ ] Переключиться с Mock на production client
- [ ] Запустить полный pipeline

## Mock responses

Mock возвращает разные ответы в зависимости от ключевых слов в запросе:

| Ключевое слово | Тип ответа |
|---|---|
| `эпик`, `spri` | JSON sprint backlog (PM) |
| `api`, `contract` | OpenAPI YAML (Architect) |
| `data`, `model` | Mermaid ERD (Architect) |
| `prompt`, `diagnos` | System prompt (AI) |
| `kb`, `knowledge` | SQL schema (AI) |
| остальное | Generic response |

## Next Steps

1. Запросить внутренний endpoint GigaChat API
2. Протестировать доступ из внутренней сети
3. Заменить Mock на production client
4. Запустить pipeline на реальной фиче
