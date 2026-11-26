# GigaChat API — Официальная спецификация (OpenAPI 3.1.1)

**Источник:** `/Users/16699948/.gigacode-desktop/uploads/1790771850989-REST_api_GigaChat.yml`
**Дата создания:** 2026-09-30
**Дата обновления:** 2026-09-30

---

## 1. Аутентификация

### 1.1. Получение Access Token

**Endpoint:**
```
POST https://ngw.devices.sberbank.ru:9443/api/v2/oauth
```

**Заголовки:**
| Header | Значение | Обязательный | Описание |
|--------|----------|--------------|----------|
| `Content-Type` | `application/x-www-form-urlencoded` | Да | Формат body |
| `Accept` | `application/json` | Да | Ожидаемый формат ответа |
| `Authorization` | `Basic <base64(client_id:client_secret)>` | Да | Basic auth, клиентский ключ авторизации |
| `RqUID` | `<uuid4>` | Да | Уникальный ID запроса (генерируется клиентом) |

**Body:**
```
scope=GIGACHAT_API_PERS
```

**Возможные значения scope:**
| Значение | Описание |
|----------|----------|
| `GIGACHAT_API_PERS` | Доступ для физических лиц |
| `GIGACHAT_API_B2B` | Доступ для ИП и юридических лиц по платным пакетам |
| `GIGACHAT_API_CORP` | Доступ для ИП и юридических лиц по схеме pay-as-you-go |

**Пример cURL:**
```bash
curl -L -X POST 'https://ngw.devices.sberbank.ru:9443/api/v2/oauth' \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  -H 'Accept: application/json' \
  -H 'RqUID: 6f0b1291-c7f3-43c6-bb2e-9f3efb2dc98e' \
  -H 'Authorization: Basic <ключ_авторизации>' \
  --data-urlencode 'scope=GIGACHAT_API_PERS'
```

**Ответ (200 OK):**
```json
{
  "access_token": "eyJhbGci...",
  "expires_at": 1739784663483
}
```

**Время жизни токена:** 30 минут (1800 секунд)
**expires_at:** Unix timestamp в миллисекундах
**Лимит запросов:** до 10 раз в секунду

### 1.2. Формат Authorization Key

Формат: `base64(client_id:client_secret)`

```python
import base64
client_id = "01a0f214-e049-7fd7-8205-bd7e634a84c1"
client_secret = "51718eba-43e2-47b1-8002-11a7b3515adf"
auth_key = base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()
# Authorization: Basic <auth_key>
```

### 1.3. Доступ к API

Базовый URL: `https://api.giga.chat/`
Версия: `https://api.giga.chat/v1`

Все запросы к API авторизуются через заголовок:
```
Authorization: Bearer <ACCESS_TOKEN>
```

### 1.4. Дополнительные заголовки (опционально)

| Header | Описание |
|--------|----------|
| `X-Client-ID` | Идентификатор клиента |
| `X-Request-ID` | Идентификатор запроса |
| `X-Session-ID` | Идентификатор сессии |
| `User-Agent` | Информация о клиенте |

---

## 2. Список моделей

**Endpoint:**
```
GET https://api.giga.chat/v1/models
```

**Пример cURL:**
```bash
curl -L -X GET 'https://api.giga.chat/v1/models' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer <токен_доступа>'
```

**Ответ (200 OK):**
```json
{
  "data": [
    {
      "id": "GigaChat",
      "object": "model",
      "owned_by": "sber"
    },
    {
      "id": "GigaChat-Pro",
      "object": "model",
      "owned_by": "sber"
    },
    {
      "id": "GigaChat-2-Max",
      "object": "model",
      "owned_by": "sber"
    },
    {
      "id": "GigaChat-3-Ultra",
      "object": "model",
      "owned_by": "sber"
    }
  ],
  "object": "list"
}
```

---

## 3. Chat Completions (V1)

**Endpoint:**
```
POST https://api.giga.chat/v1/chat/completions
```

**Заголовки:**
| Header | Значение |
|--------|----------|
| `Content-Type` | `application/json` |
| `Accept` | `application/json` или `text/event-stream` (для stream) |
| `Authorization` | `Bearer <ACCESS_TOKEN>` |

**Body:**
```json
{
  "model": "GigaChat",
  "messages": [
    {"role": "system", "content": "Ты профессиональный переводчик на английский язык."},
    {"role": "user", "content": "GigaChat — это сервис для диалога."}
  ],
  "stream": false,
  "update_interval": 0
}
```

**Обязательные поля:**
- `model` — название модели (обязательно)
- `messages` — массив сообщений (обязательно)

**Опциональные поля:**
- `stream` — потоковый режим (по умолчанию `false`)
- `update_interval` — интервал отправки токенов в секундах

**Доступные модели:**
| Модель | Назначение |
|--------|------------|
| `GigaChat` | Базовая модель |
| `GigaChat-Pro` | Высокая точность |
| `GigaChat-2-Max` | Расширенные возможности |
| `GigaChat-3-Ultra` | Физические лица, freemium |

**Ответ (non-stream):**
```json
{
  "id": "chatcmpl-<uuid>",
  "model": "GigaChat",
  "created_at": 1739784663483,
  "messages": [
    {
      "role": "assistant",
      "content": "GigaChat is a service for dialogue."
    }
  ],
  "finish_reason": "stop",
  "usage": {
    "input_tokens": 45,
    "input_tokens_details": {
      "cached_tokens": 10
    },
    "output_tokens": 20,
    "total_tokens": 65
  }
}
```

**Ответ (stream):**
```
event: response.message.delta
data: {"model":"GigaChat","created_at":"167890456789","delta":{"content":"Стук"},"finish_reason":null}

event: response.message.done
data: {"model":"GigaChat","created_at":"167890456789","finish_reason":"stop","usage":{"input_tokens":45,"output_tokens":20,"total_tokens":65}}
```

**Типы событий в потоке:**
| Событие | Описание |
|---------|----------|
| `response.message.delta` | Дельта изменений сообщения |
| `response.message.done` | Последнее сообщение в потоке |
| `response.tool.in_progress` | Данные о выполнении инструмента |
| `response.tool.completed` | Завершение выполнения инструмента |

---

## 4. Chat Completions V2

**Endpoint:**
```
POST https://api.giga.chat/v1/chat/completions (V2)
```

**Улучшения V2:**
- Поддержка `assistant_id` для персонализированных чатов
- `tool_config` для управления функциями и инструментами
- `ranker_options` для ранжирования инструментов
- `user_info` для дополнительной информации о клиенте
- `model_options` для расширенных параметров модели

**Расширенные параметры (V2):**

```json
{
  "model": "GigaChat-2-Max",
  "messages": [
    {"role": "system", "content": "Ты диагност автомобилей."},
    {"role": "user", "content": "Какие причины стука при торможении?"}
  ],
  "stream": false,
  "model_options": {
    "temperature": 0.7,
    "top_p": 0.95,
    "max_tokens": 30,
    "repetition_penalty": 1.0,
    "update_interval": 0,
    "unnormalized_history": false,
    "response_format": {
      "type": "json_schema",
      "schema": {
        "type": "object",
        "properties": {
          "diagnosis": {"type": "string"},
          "confidence": {"type": "number"}
        },
        "required": ["diagnosis"]
      },
      "strict": true
    }
  },
  "tool_config": {
    "mode": "auto",
    "tool_name": "weather_forecast"
  },
  "tools": [
    {
      "name": "weather_forecast",
      "description": "Возвращает температуру на заданный период",
      "parameters": {
        "type": "object",
        "properties": {
          "location": {"type": "string"},
          "format": {"enum": ["celsius", "fahrenheit"]},
          "num_days": {"type": "integer"}
        },
        "required": ["location", "num_days"]
      },
      "few_shot_examples": [
        {
          "request": "Какая погода в Москве?",
          "params": {"location": "Moscow", "num_days": 3}
        }
      ]
    }
  ],
  "disable_filter": false,
  "user_info": {
    "timezone": "Europe/Moscow"
  }
}
```

**model_options:**
| Параметр | Тип | Описание |
|----------|-----|----------|
| `temperature` | float | Случайность ответов (0.001 — строгий контроль, >2 — беспорядочная) |
| `top_p` | float | Вероятностная масса токенов (0-1) |
| `max_tokens` | int32 | Максимальное количество токенов в ответе |
| `repetition_penalty` | float | Наказание за повторение слов (1.0 — нейтрально, >1 — не повторять) |
| `update_interval` | number | Интервал отправки токенов в потоковом режиме |
| `unnormalized_history` | boolean | Выключить нормализацию истории сообщений |
| `response_format` | object | Формат ответа (text или json_schema) |

**finish_reason:**
| Значение | Описание |
|----------|----------|
| `stop` | Модель завершила ответ |
| `length` | Достигнут лимит токенов |
| `function_call` | Использован инструмент/функция |
| `function_call_error` | Невалидные аргументы функции |
| `blacklist` | Запрос попал под тематические ограничения |
| `request_blacklist` | Запрос под ограничения |
| `request_whitelist` | Запрос содержит слова с заданным ответом |
| `request_filter` | Запрос под ограничения модели цензора |
| `response_blacklist` | Ответ под ограничения |

---

## 5. Embeddings

**Endpoint:**
```
POST https://api.giga.chat/v1/embeddings
```

**Заголовки:**
| Header | Значение |
|--------|----------|
| `Content-Type` | `application/json` |
| `Authorization` | `Bearer <ACCESS_TOKEN>` |

**Body:**
```json
{
  "model": "Embeddings",
  "input": ["Текст для эмбеддинга"]
}
```

**Модели для embeddings:**
| Модель | Описание |
|--------|----------|
| `Embeddings` | Базовая, доступна по умолчанию |
| `Embeddings-2` | Улучшенная версия |
| `EmbeddingsGigaR` | Продвинутая, большой контекст |

**Ответ (200 OK):**
```json
{
  "object": "list",
  "data": [
    {
      "object": "embedding",
      "embedding": [0.123, -0.456, ...],
      "index": 0,
      "usage": {
        "prompt_tokens": 6
      }
    }
  ],
  "model": "Embeddings"
}
```

**Размерность вектора:** Зависит от модели (обычно 1536 для pgvector)

---

## 6. Мониторинг потребления токенов

### 6.1. Подсчёт токенов

**Endpoint:**
```
POST https://api.giga.chat/v1/tokens/count
```

**Body:**
```json
{
  "model": "GigaChat",
  "input": ["12345"]
}
```

**Ответ (200 OK):**
```json
[
  {
    "object": "tokens",
    "tokens": 7,
    "characters": 36
  }
]
```

### 6.2. Остаток токенов

**Endpoint:**
```
GET https://api.giga.chat/v1/balance
```

**Ответ (200 OK):**
```json
{
  "GigaChat": {
    "tokens": 10000
  }
}
```

**Доступно только при покупке пакетов токенов.**
Для pay-as-you-go возвращает ошибку `403 Permission Denied`.

---

## 7. Хранилище файлов

### 7.1. Загрузка файла

**Endpoint:**
```
POST https://api.giga.chat/v1/files
```

**Ограничения по размеру:**
| Тип | Максимальный размер |
|-----|---------------------|
| Аудиофайл | 35 Мб |
| Изображение | 15 Мб |
| Текстовый файл | 40 Мб |

**Поддерживаемые форматы:**

**Текстовые:**
| Формат | MIME-тип |
|--------|----------|
| txt | text/plain |
| doc | application/msword |
| docx | application/vnd.openxmlformats-officedocument.wordprocessingml.document |
| pdf | application/pdf |
| epub | application/epub |
| ppt | application/ppt |
| pptx | application/pptx |
| xlsx | application/vnd.ms-excel |

**Изображения:**
| Формат | MIME-тип |
|--------|----------|
| jpeg | image/jpeg |
| png | image/png |
| tiff | image/tiff |
| bmp | image/bmp |

**Аудио:**
| Формат | MIME-тип |
|--------|----------|
| mp4 | audio/mp4 |
| mp3 | audio/mp3 |
| m4a | audio/x-m4a |
| wav | audio/x-wav |
| weba | audio/webm |
| ogg | audio/x-ogg |
| opus | audio/opus |

### 7.2. Список файлов

**Endpoint:**
```
GET https://api.giga.chat/v1/files
```

### 7.3. Информация о файле

**Endpoint:**
```
GET https://api.giga.chat/v1/files/<file_id>
```

### 7.4. Скачивание файла

**Endpoint:**
```
GET https://api.giga.chat/v1/files/<file_id>/content
```

### 7.5. Удаление файла

**Endpoint:**
```
POST https://api.giga.chat/v1/files/<file_id>/delete
```

---

## 8. AI Check (Проверка текста на ИИ)

**Endpoint:**
```
POST https://api.giga.chat/v1/ai-check
```

**Описание:** Проверяет текст на русском языке на наличие сгенерированного нейросетевыми моделями контента.

**Ограничения:** Минимальная длина текста — 20 слов.

**Доступ:** Только для юридических лиц (pay-as-you-go).

---

## 9. Пакетная обработка (Batches)

**Endpoint:**
```
GET https://api.giga.chat/v1/batches?batch_id=<id>
POST https://api.giga.chat/v1/batches
```

**Описание:** Асинхронная обработка большого объема данных.

**Подходит для:**
- Разметка или классификация массивов данных
- Расчет эмбеддингов для крупных наборов данных

**Формат входного файла:** JSONL (каждая строка — валидный JSON)

**Доступ:** Только ИП и юридические лица (pay-as-you-go).

---

## 10. Функции (Functions)

**Endpoint:**
```
POST https://api.giga.chat/v1/functions/validate
```

**Описание:** Валидация пользовательских функций.

**Режимы tool_config:**
| Режим | Описание |
|-------|----------|
| `auto` | Автоматический (по умолчанию) |
| `none` | Отключение инструментов/функций |
| `forced` | Принудительный вызов (нужен `tool_name` или `function_name`) |

**Структура функции:**
```json
{
  "name": "weather_forecast",
  "description": "Возвращает температуру",
  "parameters": {
    "type": "object",
    "properties": {
      "location": {"type": "string", "description": "Город"},
      "num_days": {"type": "integer", "description": "Количество дней"}
    },
    "required": ["location", "num_days"]
  },
  "few_shot_examples": [
    {
      "request": "Погода в Москве?",
      "params": {"location": "Moscow", "num_days": 3}
    }
  ],
  "return_parameters": {
    "type": "object",
    "properties": {
      "location": {"type": "string"},
      "temperature": {"type": "integer"},
      "error": {"type": "string"}
    }
  }
}
```

---

## 11. SDK

**Официальный Python SDK:** `gigachat>=0.2.3`
```bash
pip install gigachat
```

**Пример использования SDK:**
```python
from gigachat import GigaChat

giga = GigaChat(
    credentials="<ключ_авторизации>",
    base_url="https://api.giga.chat/v1",
)

# Получить токен
response = giga.get_token()
print(response)

# Чат
response = giga.chat("Расскажи про себя")
print(response)

# Embeddings
response = giga.embeddings(["Hello world!"])
print(response)

# Подсчёт токенов
response = giga.tokens_count(["Привет! Расскажи о себе"])
print(response.tokens[0].tokens)

# Баланс
response = giga.get_balance()
print(response)
```

---

## 12. Ошибки

| HTTP Status | Описание |
|-------------|----------|
| 400 | Bad Request — неверный формат запроса |
| 401 | Unauthorized — невалидные credentials / истёк токен |
| 403 | Forbidden — нет доступа (баланс/tokens) |
| 404 | Not Found — ресурс не найден |
| 422 | Unprocessable Entity — файл превышает контекст модели |
| 429 | Too Many Requests — превышен rate limit |
| 500 | Internal Server Error |
| 502 | Bad Gateway |
| 503 | Service Unavailable |

---

## 13. Rate Limits

| Endpoint | Лимит |
|----------|-------|
| OAuth Token | до 10 запросов в секунду |
| Chat Completions | Настраивается (по умолчанию 60 RPM) |
| Embeddings | Настраивается |

---

## 14. Наше текущее состояние

| Компонент | Статус | Соответствие спецификации |
|-----------|--------|---------------------------|
| **OAuth2** | ✅ Реализован | Соответствует `/oauth` |
| **Basic auth** | ✅ Base64(client_id:client_secret) | Соответствует spec |
| **RqUID** | ⚠️ Нужно добавить | `uuid4` в заголовке |
| **Token refresh** | ✅ Auto-refresh on 401 | Соответствует spec |
| **Chat Completions V1** | ✅ Non-streaming + SSE | `/v1/chat/completions` |
| **Chat Completions V2** | ❌ Не реализован | `tool_config`, `ranker_options`, `user_info` |
| **Embeddings** | ✅ 1536 dims | `/v1/embeddings` |
| **Files Storage** | ❌ Не реализовано | Загрузка/скачивание файлов |
| **Tokens Count** | ❌ Не реализовано | `/v1/tokens/count` |
| **Balance** | ❌ Не реализовано | `/v1/balance` |
| **AI Check** | ❌ Не реализовано | `/v1/ai-check` |
| **Batches** | ❌ Не реализовано | `/v1/batches` |
| **Functions** | ❌ Не реализовано | `/v1/functions/validate` |

---

## 15. Kill-Switch (Budget Control)

```yaml
# dev.yaml
MOCK_GIGACHAT: "true"   # Mock (без расходов)

# ift.yaml
MOCK_GIGACHAT: "false"  # Real GigaChat

# prod.yaml
MOCK_GIGACHAT: "false"  # Real GigaChat
```

Для переключения на mock (бюджет исчерпан):
```bash
sed -i '' 's/MOCK_GIGACHAT: "false"/MOCK_GIGACHAT: "true"/' infrastructure/helm/autokulibin/values/ift.yaml
helm upgrade autokulibin infrastructure/helm/autokulibin --values infrastructure/helm/autokulibin/values/ift.yaml
```

---

## 16. Firewall / Network

**Требуемые endpoints:**
| Host | Port | Protocol | Назначение |
|------|------|----------|------------|
| `ngw.devices.sberbank.ru` | `9443` | HTTPS | OAuth2 Token |
| `api.giga.chat` | `443` | HTTPS | GigaChat API |

**Возможные ошибки сети:**
- `curl: (35) Recv failure: Connection reset by peer` — Firewall блокирует порт 9443
- `curl: (7) Failed to connect` — DNS не резолвится или порт закрыт

**Решение:** Запросить whitelist IP у сетевого администратора или использовать прокси/VPN.

---

## 17. Roadmap реализации

### ✅ Реализовано сейчас
- OAuth2 token fetch
- Basic auth (client_id:client_secret)
- Token refresh (401)
- Chat completions (V1) — non-streaming + streaming (SSE)
- Embeddings
- Rate limiting (token bucket)
- Retry policy (3 retries, exponential backoff)

### ⚠️ Требует доработки
- Добавить `RqUID` header в OAuth запрос
- Перейти на Chat Completions V2 (tool_config, ranker_options, user_info)

### ❌ Будущие фичи
- Files Storage (загрузка/скачивание/удаление файлов)
- Tokens Count (подсчёт токенов)
- Balance (мониторинг остатка)
- AI Check (проверка на ИИ)
- Batches (пакетная обработка)
- Functions (валидация пользовательских функций)

---

**Создано:** 2026-09-30
**Источники:**
- https://developers.sber.ru/docs/ru/gigachat/guides/main
- OpenAPI spec: `1790771850989-REST_api_GigaChat.yml` (3428 строк)
