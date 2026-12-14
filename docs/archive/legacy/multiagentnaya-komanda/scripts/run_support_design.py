#!/usr/bin/env python3
"""
Запуск Designer Agent для задачи поддержки (D-SUP-01..D-SUP-04).

Генерирует дизайн-артефакты для кнопки «Поддержка» на всех экранах.
Результаты сохраняются в Фазы/1-Design/Support-Feature-Design.md

Запуск:
    PYTHONPATH=. Мультиагентная-команда/scripts/run_support_design.py
"""

import asyncio
import json
import logging
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
)
logger = logging.getLogger("autokulibin.support-design")

DESIGN_OUT_PATH = os.path.join(
    os.path.dirname(__file__),
    "..", "..", "Фазы", "1-Design", "Support-Feature-Design.md"
)


async def run_support_design():
    from agents.designer_agent import DesignerAgent

    logger.info("=" * 70)
    logger.info("Designer Agent — Задача поддержки (D-SUP-01..D-SUP-04)")
    logger.info("=" * 70)

    # feature_description БЕЗ сырых hex-цветов (f-string issue)
    feature_description = """Добавить кнопку 'Поддержка' на все 18 экранов мобильного приложения и Web SPA.

РЕШЕНИЯ Human PO (2026-11-09):

1. Placement (D-SUP-01): Header справа от заголовка экрана. Единый паттерн для iOS/Android/Web.
   Каждый экран: [Back] [Заголовок экрана] [SupportIcon]
   - iOS SwiftUI: HStack в NavigationBar
   - Android Compose: TopAppBar actions slot
   - Web: flex-end header row

2. Icon (D-SUP-02): Универсальная абстрактная иконка, НЕ отражает способ связи.
   Не использовать chat или phone иконки. Дизайнер предложит вариант.

3. Support Menu (D-SUP-03): После нажатия на кнопку — экранная форма с меню выбора способа связи.
   Пункты меню:
   - Chat with AI-bot (встроенный чат, предзаполненный контекст)
   - Call support (tel link)
   - Email support (mailto link)
   - FAQ / Help
   Быстрые сценарии внизу: 'Не точный диагноз?', 'Оплата не прошла?', 'Техкарта не скачивается?', 'Другой вопрос'
   Меню показывает контекст текущего экрана + ID диагноза/авто.

4. Contextual Tooltip (D-SUP-04): Long press 1.5s на кнопку поддержки -> tooltip с контекстным текстом.
   Duration: 3 секунды.
   Контекстные подсказки для 9 типов экранов:
   - Ввод телефона: 'Не приходит SMS?'
   - Обзор гаража: 'Не добавляется авто?'
   - Ввод симптомов: 'Не точный диагноз?'
   - Процесс диагностики: 'AI не понимает?'
   - Список запчастей: 'Не нашли запчасть?'
   - Оплата: 'Оплата не прошла?'
   - Профиль: 'Нужна помощь?'
   - Подборки: 'Проблема с подборкой?'
   - Техкарта: 'Техкарта не скачивается?'

Требования к дизайну:
- iOS: 44x44pt touch target (Apple HIG), SwiftUI NavigationBar
- Android: 48x48dp touch target (Material 3), TopAppBar
- Web: min 44x44px (WCAG 2.1 AA)
- Состояния: Default, Active/Pressed, Badge/Notification (красная точка)
- Цвет: secondary color (не primary CTA)
- Не конфликтует с Bottom Navigation
- Все 18 экранов имеют единый паттерн placement"""

    logger.info("Step 1: Запуск Designer Agent...")

    designer = DesignerAgent(name="SupportFeatureDesigner", mock=True)

    result = await designer.design(
        feature_description=feature_description,
        user_segments=["с ЛК", "без ЛК"],
        platforms=["iOS", "Android", "Web"],
        project_id="SUPPORT-001",
        sprint_id="Sprint-9",
    )

    logger.info(f"\nStep 2: Результат агента:")
    logger.info(f"  Status: {result.status.value}")
    logger.info(f"  Quality: {result.quality_grade.value}")
    logger.info(f"  Confidence: {result.confidence}")
    if result.error_message:
        logger.info(f"  Error: {result.error_message}")

    if result.output and isinstance(result.output, str):
        # Сохраняем полный вывод
        with open(DESIGN_OUT_PATH, "w", encoding="utf-8") as f:
            f.write("# Support Feature Design — Designer Agent Output\n")
            f.write(f"## Date: Sprint-9\n")
            f.write(f"## Quality: {result.quality_grade.value}\n")
            f.write(f"## Confidence: {result.confidence}\n\n")
            f.write("---\n\n")
            f.write(result.output)

        logger.info(f"\nStep 3: Полный вывод сохранён: {DESIGN_OUT_PATH}")
        logger.info(f"   Размер: {len(result.output)} символов")

        # Показываем превью
        preview = result.output[:2000]
        logger.info(f"\nStep 4: Превью ({len(preview)} символов):")
        logger.info("-" * 70)
        logger.info(preview)
        if len(result.output) > 2000:
            logger.info(f"\n... (ещё {len(result.output) - 2000} символов)")

    else:
        logger.warning("  Вывод агента пуст!")

    logger.info("\n" + "=" * 70)
    logger.info("Designer Agent — Завершён")
    logger.info("=" * 70)


if __name__ == "__main__":
    asyncio.run(run_support_design())
