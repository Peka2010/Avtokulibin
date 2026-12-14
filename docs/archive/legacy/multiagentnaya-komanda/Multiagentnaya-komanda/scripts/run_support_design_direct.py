#!/usr/bin/env python3
"""
Custom Designer Agent для Support Feature (D-SUP-01..D-SUP-04).

Используем прямолинейный подход: генерируем артефакты через GigaChat mock
с правильным prompt, без проблем f-string из оригинального designer_agent.py.

Запуск:
    PYTHONPATH=. Мультиагентная-команда/scripts/run_support_design_direct.py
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
logger = logging.getLogger("autokulibin.support-design-direct")

DESIGN_OUT_PATH = os.path.join(
    os.path.dirname(__file__),
    "..", "..", "Фазы", "1-Design", "Support-Feature-Design.md"
)


async def run_support_design_direct():
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    logger.info("=" * 70)
    logger.info("Custom Designer Agent — Support Feature (D-SUP-01..D-SUP-04)")
    logger.info("=" * 70)

    system_prompt = (
        "Ты — Senior UX/UI дизайнер с 15+ опытом в мобильных приложениях. "
        "Проект: «АвтоКулибин» — AI-диагностика автомобилей. "
        "Текущая задача: спроектировать кнопку/меню поддержки на все 18 экранов. "
        "Платформы: iOS (SwiftUI), Android (Jetpack Compose), Web (CSS/HTML). "
        "Принципы: mobile-first, 375x812 base, WCAG 2.1 AA, consistent across platforms."
    )

    user_prompt = (
        """Спроектируй кнопку «Поддержка» для приложения «АвтоКулибин».

КОНТЕКСТ:
- Приложение имеет 18 экранов (17 + Dashboard) в 9 фазах
- На каждом экране НЕТ кнопки поддержки — это критический UX-разрыв
- Нужно добавить единый паттерн поддержки на все экраны

РЕШЕНИЯ Human PO (2026-11-09):

=== D-SUP-01: Placement (Header справа) ===
Все экраны имеют единый header паттерн:
[Back arrow] [Screen Title] [Support Icon]
- iOS: SwiftUI NavigationBar, HStack { Title; Spacer; SupportButton }
- Android: TopAppBar с actions slot справа
- Web: flex row, flex-end justify

=== D-SUP-02: Button Icon (Универсальная) ===
- НЕ chat иконка (💬), НЕ phone иконка (📞)
- Универсальная абстрактная иконка помощи
- Состояния: Default, Pressed, Badge (красная точка)
- Размер: iOS 44x44pt, Android 48x48dp, Web 44x44px

=== D-SUP-03: Support Menu Screen (После нажатия) ===
После нажатия на иконку — полноэкранное меню выбора способа связи:

Header: ← Назад
Title: "Чем можем помочь?"
Context: "Вы на экране: [Diagnosis]" + ID
Menu Items:
  1. Chat with AI-bot — "Быстрый ответ по текущей задаче"
  2. Call Support — "+7 (XXX) XXX-XX-XX"  
  3. Email — "support@autokulibin.ru"
  4. FAQ — "Часто задаваемые вопросы"
Quick Actions (кнопки внизу):
  [Не точный диагноз] [Оплата не прошла] [Техкарта не скачивается] [Другой вопрос]

=== D-SUP-04: Contextual Tooltip (Long Press) ===
- Trigger: Long press 1.5s на Support Icon
- Position: под кнопкой
- Duration: 3 секунды
- Content: контекстная подсказка + "Нажмите для выбора способа связи"

=== Контекстные подсказки для 9 типов экранов ===
1. Auth (ввод телефона): "Не приходит SMS?"
2. Garage (обзор): "Не добавляется авто?"
3. Diagnosis Input (ввод симптомов): "Не точный диагноз?"
4. Diagnosis Streaming (процесс): "AI не понимает?"
5. Parts (список запчастей): "Не нашли запчасть?"
6. Billing (оплата): "Оплата не прошла?"
7. Profile: "Нужна помощь?"
8. Collections (подборки): "Проблема с подборкой?"
9. TechCard (техкарта): "Техкарта не скачивается?"

---

ЧТО НУЖНО СГЕНЕРИРОВАТЬ:

## 1. Placement Spec (D-SUP-01)
- ASCII wireframe header для каждого из 9 типов экранов
- iOS SwiftUI код (NavigationBar с HStack)
- Android Jetpack Compose код (TopAppBar)
- Web CSS (header row с flex-end)
- Отступы, размеры, z-index

## 2. Support Button Component (D-SUP-02)
- Предлагаемая иконка с обоснованием
- Component spec: Default, Pressed, Badge состояния
- Цвета (соответствуя design tokens — primary, secondary)
- Размеры по платформам

## 3. Support Menu Screen (D-SUP-03)
- Полный ASCII wireframe экрана меню
- Каждый пункт меню с иконкой, текстом, описанием
- Quick Actions секция
- Состояния: Loading, Menu visible, Chat active, Error
- Context display (текущий экран + ID)
- SwiftUI и Compose code snippets

## 4. Contextual Tooltip (D-SUP-04)
- Tooltip component spec
- Поведение: trigger (1.5s long press), dismiss (tap/3s auto)
- 9 контекстных подсказок для всех типов экранов
- Стили: background, text, radius, shadow (соответствуя tokens)

## 5. Quality Gate Checklist
- Все 18 экранов имеют кнопку?
- Единый placement?
- Component spec полный?
- Tooltip для всех типов?
- Тач-цель ≥44pt/48dp?

---

ФОРМАТ ОТВЕТА:
Используй Markdown с ASCII wireframes, кодовыми блоками для SwiftUI/Compose/CSS.
Будь максимально подробным и конкретным. Каждый экран должен иметь полный дизайн."""
    )

    logger.info("Step 1: Generating D-SUP-01 (Placement)...")
    response1 = await client.chat_with_system(system_prompt, user_prompt, max_tokens=16384)
    
    if response1.is_error:
        logger.error(f"  ERROR: {response1.error_message}")
        return

    full_output = (
        "# Support Feature Design — Designer Agent Output\n"
        f"## Date: 2026-11-09\n"
        f"## Quality: {response1.content[:100] if not response1.is_error else 'ERROR'}\n\n"
        "---\n\n"
        f"{response1.content}\n\n"
        "---\n\n"
        f"## Token Usage\n"
        f"- Prompt tokens: {response1.usage.prompt_tokens if response1.usage else 0}\n"
        f"- Completion tokens: {response1.usage.completion_tokens if response1.usage else 0}\n"
        f"- Total tokens: {response1.usage.total_tokens if response1.usage else 0}\n"
        f"- Estimated cost: {response1.usage.estimated_cost_rub if response1.usage else 0} RUB\n"
    )

    # Save to file
    with open(DESIGN_OUT_PATH, "w", encoding="utf-8") as f:
        f.write(full_output)

    logger.info(f"\nStep 2: Output saved: {DESIGN_OUT_PATH}")
    logger.info(f"   Size: {len(full_output)} characters")
    logger.info(f"   Tokens: {response1.usage.total_tokens if response1.usage else 0}")

    # Preview first 3000 chars
    logger.info(f"\nStep 3: Preview ({min(3000, len(response1.content))} chars):")
    logger.info("=" * 70)
    preview = response1.content[:3000]
    logger.info(preview)
    if len(response1.content) > 3000:
        logger.info(f"\n... (ещё {len(response1.content) - 3000} chars)")

    logger.info("\n" + "=" * 70)
    logger.info("Designer Agent — COMPLETED")
    logger.info("=" * 70)


if __name__ == "__main__":
    asyncio.run(run_support_design_direct())
