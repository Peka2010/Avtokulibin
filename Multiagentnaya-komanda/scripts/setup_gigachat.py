"""
Скрипт настройки и тестирования подключения к GigaChat API.

Запуск:
    python scripts/setup_gigachat.py
    
Требования:
1. Создать приложение на https://developers.sber.ru/portfolios/apps
2. Скопировать CREDENTIALS (login:password)
3. Заполнить .env файл
4. Запустить этот скрипт для проверки подключения
"""

import asyncio
import os
import sys
from pathlib import Path

# Добавляем корень проекта в sys.path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config.settings import Settings


def print_header(title: str):
    """Печатает заголовок."""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")


def print_step(num: int, text: str):
    """Печатает шаг."""
    print(f"\n[Step {num}] {text}")


def print_success(text: str):
    """Печатает успешный результат."""
    print(f"  ✅ {text}")


def print_error(text: str):
    """Печатает ошибку."""
    print(f"  ❌ {text}")


def print_info(text: str):
    """Печатает информацию."""
    print(f"  ℹ️  {text}")


def print_warning(text: str):
    """Печатает предупреждение."""
    print(f"  ⚠️  {text}")


# ============================================================
# Step 1: Проверка .env файла
# ============================================================

def step1_check_env() -> tuple:
    """Проверяет наличие и структуру .env файла."""
    print_header("Step 1: Проверка .env файла")

    env_path = project_root / ".env"
    env_example_path = project_root / ".env.example"

    if not env_example_path.exists():
        print_error(f".env.example не найден: {env_example_path}")
        sys.exit(1)

    if not env_path.exists():
        print_warning(".env не найден. Копирую из .env.example...")
        import shutil
        shutil.copy(env_example_path, env_path)
        print_info(f"Создан {env_path}")
        print_info("Откройте .env и заполните GIGACHAT_CREDENTIALS")
        print_warning("Для продолжения заполните .env перед повторным запуском.")
        return None, None

    # Читаем .env
    settings = Settings(_env_file=str(env_path))

    if not settings.gigachat_credentials:
        print_error("GIGACHAT_CREDENTIALS не установлен в .env")
        print_info("Откройте .env и заполните поле GIGACHAT_CREDENTIALS")
        return None, settings

    if ":" not in settings.gigachat_credentials:
        print_error("GIGACHAT_CREDENTIALS должен иметь формат 'login:password'")
        return None, settings

    print_success(f"GIGACHAT_CREDENTIALS: {'*' * 10}{settings.gigachat_credentials[-4:]}")
    print_info(f"GIGACHAT_MODEL: {settings.gigachat_model or 'GPT-3.5-Chat'}")

    return settings, settings


# ============================================================
# Step 2: Проверка подключения к GigaChat
# ============================================================

async def step2_test_connection(settings: Settings) -> bool:
    """Проверяет подключение к GigaChat API."""
    print_header("Step 2: Проверка подключения к GigaChat API")

    try:
        print_info("Инициализация GigaChat client...")

        from clients.gigachat_client import GigaChatClient

        client = GigaChatClient(
            credentials=settings.gigachat_credentials,
            model=settings.gigachat_model,
            max_rpm=settings.gigachat_max_rpm,
            request_timeout=settings.gigachat_request_timeout,
            max_retries=settings.gigachat_max_retries,
            retry_base_delay=settings.gigachat_retry_base_delay,
        )

        # Простой test запрос
        print_info("Отправка test-запроса...")
        response = await client.chat_with_system(
            system_prompt="Ты — тестовый агент. Ответь одним словом 'OK'.",
            user_prompt="Привет, это тест подключения к GigaChat API.",
            max_tokens=10,
            temperature=0.1,
        )

        await client.close()

        if response.is_error:
            print_error(f"Ошибка подключения: {response.error_message}")
            if response.error_type:
                print_info(f"Тип ошибки: {response.error_type.value}")
            return False

        print_success("Подключение успешно!")
        print_info(f"Ответ: {response.content[:100]}")
        if response.usage:
            print_info(f"Токены: prompt={response.usage.prompt_tokens}, "
                      f"completion={response.usage.completion_tokens}, "
                      f"total={response.usage.total_tokens}")

        return True

    except ImportError as e:
        print_error(f"Модуль не найден: {e}")
        print_info("Установите зависимости: pip install -r requirements.txt")
        return False

    except Exception as e:
        print_error(f"Неожиданная ошибка: {e}")
        import traceback
        traceback.print_exc()
        return False


# ============================================================
# Step 3: Тест GigaChat-клиента
# ============================================================

async def step3_test_client(settings: Settings):
    """Запускает тестовый запрос с проверкой токенов."""
    print_header("Step 3: Тест GigaChat-клиента")

    try:
        from clients.gigachat_client import GigaChatClient

        client = GigaChatClient(
            credentials=settings.gigachat_credentials,
            model=settings.gigachat_model,
            max_rpm=settings.gigachat_max_rpm,
        )

        # Тест: генерация JSON
        prompt = """
Сгенерируй минимальный JSON для задачи спринта.
Поля: task_id, title, priority.
Верни только JSON, без markdown.
"""
        print_info("Генерация тестового JSON через GigaChat...")
        response = await client.chat_with_system(
            system_prompt="Ты — ассистент. Возвращай только JSON.",
            user_prompt=prompt,
            max_tokens=200,
            temperature=0.5,
        )

        if response.is_error:
            print_error(f"Ошибка: {response.error_message}")
            return

        print_success("Ответ получен:")
        print(f"\n  {response.content}")

        if response.usage:
            cost = response.usage.estimated_cost_rub
            print_info(f"Стоимость запроса: ~{cost:.4f}₽")
            print_info(f"Всего вызовов: {client.stats['total_calls']}")
            print_info(f"Всего токенов: {client.stats['total_tokens']}")
            print_info(f"Общая стоимость: ~{client.stats['estimated_cost_rub']:.4f}₽")

        await client.close()

    except Exception as e:
        print_error(f"Ошибка теста клиента: {e}")
        import traceback
        traceback.print_exc()


# ============================================================
# Step 4: Настройка GigaChat (инструкция)
# ============================================================

def step4_setup_guide():
    """Показывает инструкцию по получению GigaChat credentials."""
    print_header("Step 4: Инструкция по получению GigaChat credentials")

    guide = """
1. Откройте https://developers.sber.ru/
2. Войдите в личный кабинет Сбера
3. Перейдите в "Портфолио приложений" (https://developers.sber.ru/portfolios/apps)
4. Нажмите "Создать приложение"
5. Заполните:
   - Название: "АвтоКулибин"
   - Описание: "AI-консультант для автосервиса"
   - Платформа: "Веб-приложение"
6. В настройках приложения найдите CREDENTIALS
7. Скопируйте значение (формат: login:password)
8. Вставьте в .env:
   
   GIGACHAT_CREDENTIALS=<your_copied_credentials>
   
9. Сохраните .env файл

Примечание:
- CREDENTIALS — это строка вида "login:password" (не JSON!)
- Для production используйте Service Account
- Лимит free-tier: ~1M токенов/день
"""
    print(guide)


# ============================================================
# Main
# ============================================================

async def main():
    """Главная функция."""
    print_header("АвтоКулибин — GigaChat Setup & Test")
    print_info(f"Проект: {project_root}")

    # Step 1: Проверка .env
    settings, _ = step1_check_env()
    if settings is None:
        print("\nДля продолжения:")
        print("  1. Откройте .env")
        print("  2. Заполните GIGACHAT_CREDENTIALS")
        print("  3. Запустите: python scripts/setup_gigachat.py")
        step4_setup_guide()
        return

    # Step 2: Проверка подключения
    connected = await step2_test_connection(settings)
    if not connected:
        print("\nНе удалось подключиться к GigaChat API.")
        print("Попробуйте:")
        print("  - Проверить правильность CREDENTIALS")
        print("  - Проверить интернет-соединение")
        print("  - Запустить инструкцию: python scripts/setup_gigachat.py --guide")
        return

    # Step 3: Тест клиента
    await step3_test_client(settings)

    # Итог
    print_header("Настройка завершена!")
    print_success("GigaChat API подключен и протестирован.")
    print_info("Теперь агенты могут использовать GigaChat для генерации.")
    print_info("Запуск: python -m main")

    return True


if __name__ == "__main__":
    # Парсинг аргументов
    if "--guide" in sys.argv:
        step4_setup_guide()
        sys.exit(0)

    asyncio.run(main())
