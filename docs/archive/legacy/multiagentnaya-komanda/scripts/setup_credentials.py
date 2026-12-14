"""
Неинтерактивный setup GigaChat credentials.

Использование (выберите один вариант):

  Вариант A — через переменную окружения:
    export GIGACHAT_CREDENTIALS="login:password"
    python scripts/setup_credentials.py

  Вариант B — через файл:
    echo "login:password" > /tmp/gigachat_cred.txt
    python scripts/setup_credentials.py --from-file /tmp/gigachat_cred.txt

  Вариант C — интерактивный (только в терминале с TTY):
    python scripts/setup_credentials.py --interactive

После setup:
    python scripts/setup_credentials.py --test
"""

import argparse
import asyncio
import os
import sys
import getpass
from pathlib import Path

project_root = Path(__file__).parent.parent


def write_env(creds: str, model: str = "GPT-3.5-Chat"):
    """Записывает credentials в .env."""
    env_path = project_root / ".env"
    
    if env_path.exists():
        content = env_path.read_text(encoding="utf-8")
        import re
        content = re.sub(
            r'^(GIGACHAT_CREDENTIALS=).*',
            f'GIGACHAT_CREDENTIALS={creds}',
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
GIGACHAT_CREDENTIALS={creds}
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
    return env_path


def step1_setup(args):
    """Шаг 1: Получение и запись credentials."""
    creds = None
    
    # Вариант A: переменная окружения
    if args.env_var:
        creds = args.env_var
    
    # Вариант B: из файла
    elif args.from_file:
        file_path = Path(args.from_file)
        if not file_path.exists():
            print(f"❌ Файл не найден: {file_path}")
            print("Создайте файл: echo 'login:password' > /tmp/gigachat_cred.txt")
            sys.exit(1)
        creds = file_path.read_text().strip()
    
    # Вариант C: переменная окружения GIGACHAT_CREDENTIALS
    elif "GIGACHAT_CREDENTIALS" in os.environ:
        creds = os.environ["GIGACHAT_CREDENTIALS"]
    
    # Вариант D: интерактивный
    elif args.interactive:
        print("\nГде взять credentials:")
        print("  1. https://developers.sber.ru/portfolios/apps")
        print("  2. Выберите приложение 'АвтоКулибин'")
        print("  3. Скопируйте CREDENTIALS (login:password)")
        print()
        try:
            creds = getpass.getpass("Введите GIGACHAT_CREDENTIALS: ")
        except Exception:
            # Fallback если TTY недоступен
            creds = input("Введите GIGACHAT_CREDENTIALS (будет видно): ")
    
    if not creds:
        print("❌ Credentials не указаны.")
        print("Используйте: --env-var 'login:password' или --from-file path/to/file")
        sys.exit(1)
    
    if ":" not in creds:
        print("❌ CREDENTIALS должны иметь формат 'login:password'")
        sys.exit(1)
    
    model = "GPT-3.5-Chat"  # Default
    
    env_path = write_env(creds, model)
    masked = creds[:2] + "*" * 8 + creds[-4:] if len(creds) > 10 else "****"
    print(f"✅ GIGACHAT_CREDENTIALS записаны в {env_path}")
    print(f"   Значение: {masked}")
    print(f"   Модель: {model}")


async def step2_test(args):
    """Шаг 2: Тест подключения к GigaChat."""
    from config.settings import Settings
    
    settings = Settings(_env_file=str(project_root / ".env"))
    
    if not settings.gigachat_credentials:
        print("❌ GIGACHAT_CREDENTIALS не найдены в .env")
        print("Сначала выполните: python scripts/setup_credentials.py --env-var 'login:password'")
        sys.exit(1)
    
    print(f"\n🔗 Тест подключения (creds: {settings.gigachat_credentials[:2]}****)")
    print(f"   Модель: {settings.gigachat_model}")
    print()
    
    try:
        from clients.gigachat_client import GigaChatClient

        client = GigaChatClient(
            credentials=settings.gigachat_credentials,
            model=settings.gigachat_model,
            max_rpm=settings.gigachat_max_rpm,
            request_timeout=settings.gigachat_request_timeout,
            max_retries=settings.gigachat_max_retries,
            retry_base_delay=settings.gigachat_retry_base_delay,
        )

        print("   Отправка test-запроса...")
        response = await client.chat_with_system(
            system_prompt="Ты — тестовый агент. Ответь 'CONNECTED_OK'.",
            user_prompt="Тест подключения к GigaChat API.",
            max_tokens=20,
            temperature=0.1,
        )

        await client.close()

        if response.is_error:
            print(f"\n❌ Ошибка подключения: {response.error_message}")
            if response.error_type:
                print(f"   Тип: {response.error_type.value}")
                if response.error_type.value == "auth_error":
                    print("\n   💡 Проверьте:")
                    print("      1. Правильность login:password")
                    print("      2. Активность приложения в Sber Developer Portal")
                    print("      3. Не истёк ли срок действия credentials")
            return False

        print(f"\n✅ Подключение успешно!")
        print(f"   Ответ: {response.content[:80]}")
        if response.usage:
            print(f"   Токены: prompt={response.usage.prompt_tokens} + completion={response.usage.completion_tokens} = {response.usage.total_tokens}")
        
        print("\n🎉 GigaChat API подключен и готов к работе!")
        return True

    except ImportError as e:
        print(f"❌ Зависимости не установлены: {e}")
        print("   Запустите: pip install -r requirements.txt")
        return False
    except Exception as e:
        print(f"❌ Неожиданная ошибка: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    parser = argparse.ArgumentParser(description="GigaChat Credentials Setup")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--env-var", help="Credentials в формате 'login:password'")
    group.add_argument("--from-file", help="Файл с credentials (одна строка)")
    group.add_argument("--interactive", action="store_true", help="Интерактивный режим (требует TTY)")
    parser.add_argument("--test", action="store_true", help="Тест подключения после setup")
    
    args = parser.parse_args()
    
    if args.test:
        asyncio.run(step2_test(args))
        return
    
    print("=" * 50)
    print("  GigaChat Credentials Setup (АвтоКулибин)")
    print("=" * 50)
    print()
    
    step1_setup(args)
    
    print("\n" + "-" * 50)
    print("Готово. Для теста подключения:")
    print("  python scripts/setup_credentials.py --test")
    print("-" * 50)


if __name__ == "__main__":
    main()
