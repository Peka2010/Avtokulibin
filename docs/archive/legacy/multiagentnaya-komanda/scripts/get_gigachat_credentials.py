"""
Получение GigaChat credentials из Sber Developer Portal.

Инструкция:
==========
1. Откройте https://developers.sber.ru/
2. Авторизуйтесь в Личном кабинете Сбера
3. Перейдите в "Портфолио" → "Приложения"
4. Создайте новое приложение "АвтоКулибин" или откройте существующее
5. В разделе "API" → "GigaChat" скопируйте:
   - CREDENTIALS (login:password)
   - Или API Key

Получение через curl (если есть доступ к API):
===============================================

# Шаг 1: Получить токен
export GIGACHAT_CRED="login:password"
TOKEN=$(curl -s -X POST https://ngw.api.sber.ru/api/v1/auth/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials" \
  --user "$GIGACHAT_CRED" | jq -r '.access_token')

# Шаг 2: Проверить доступ
curl -s -X POST https://gigachat.devices.sber.ru/api/v1/chat/messages \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "GPT-3.5-Chat",
    "messages": [{"role": "system", "content": "Hi"}],
    "max_tokens": 10
  }'

Для .env файла нужен формат CREDENTIALS = "login:password"
"""

import os
import sys
import getpass
from pathlib import Path

project_root = Path(__file__).parent.parent
env_path = project_root / ".env"


def backup_env():
    """Создаёт бэкап .env если существует."""
    if env_path.exists():
        backup = env_path.with_suffix(".env.backup")
        import shutil
        shutil.copy(env_path, backup)
        print(f"Бэкап создан: {backup}")


def set_gigachat_credentials():
    """Получает credentials от пользователя и записывает в .env."""
    print("\n" + "=" * 60)
    print("  GigaChat Credentials Setup")
    print("=" * 60)
    print()
    print("Шаги получения credentials:")
    print("  1. Откройте https://developers.sber.ru/portfolios/apps")
    print("  2. Войдите в ЛК Сбера")
    print("  3. Выберите приложение 'АвтоКулибин' или создайте новое")
    print("  4. Скопируйте CREDENTIALS (формат: login:password)")
    print()

    # Проверяем есть ли credentials в environment
    existing = os.environ.get("GIGACHAT_CREDENTIALS", "")
    if existing:
        print("ℹ️  GIGACHAT_CREDENTIALS найден в environment variables")
        use_env = input("Использовать? [Y/n]: ").strip().lower()
        if use_env != "n":
            credentials = existing

    # Спрашиваем credentials
    if 'credentials' not in locals():
        credentials = getpass.getpass("Введите GIGACHAT_CREDENTIALS: ")

    if not credentials or ":" not in credentials:
        print("❌ CREDENTIALS должны иметь формат 'login:password'")
        sys.exit(1)

    # Спрашиваем модель
    model = input("GIGACHAT_MODEL [GPT-3.5-Chat]: ").strip() or "GPT-3.5-Chat"

    # Записываем в .env
    backup_env()

    if env_path.exists():
        content = env_path.read_text(encoding="utf-8")
        # Обновляем существующие значения
        import re
        content = re.sub(
            r'^(GIGACHAT_CREDENTIALS=).*',
            f'GIGACHAT_CREDENTIALS={credentials}',
            content,
            flags=re.MULTILINE
        )
        content = re.sub(
            r'^(GIGACHAT_MODEL=).*',
            f'GIGACHAT_MODEL={model}',
            content,
            flags=re.MULTILINE
        )
    else:
        content = f"""# GigaChat Configuration
GIGACHAT_CREDENTIALS={credentials}
GIGACHAT_MODEL={model}

# Runtime settings
GIGACHAT_MAX_RPM=60
GIGACHAT_REQUEST_TIMEOUT=30
GIGACHAT_MAX_RETRIES=3
GIGACHAT_RETRY_BASE_DELAY=2

# Models
DEFAULT_MODEL=GPT-3.5-Chat
PRECISION_MODEL=GPT-3.5-Chat
FAST_MODEL=GPT-3.5-Chat

# Logging
LOG_LEVEL=INFO

# PostgreSQL
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=autokulibin
POSTGRES_USER=autokulibin
POSTGRES_PASSWORD=changeme
"""

    env_path.write_text(content, encoding="utf-8")
    print(f"\n✅ .env обновлён: {env_path}")
    print("\nСледующий шаг:")
    print("  python scripts/setup_gigachat.py  # тест подключения")


if __name__ == "__main__":
    set_gigachat_credentials()
