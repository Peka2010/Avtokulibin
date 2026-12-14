#!/usr/bin/env python3
"""
Тестовый запуск полного пайплайна «АвтоКулибин» — 12 агентов.

Использует Mock GigaChat API для разработки.

Пайплайн:
    PM -> Architect -> Security -> Designer -> Backend -> DB -> iOS -> Android -> DevOps -> AI -> BusTester -> FinalGate

Запуск:
    PYTHONPATH=. python main.py
"""

import asyncio
import json
import logging

from orchestrator.graph_builder import build_pipeline
from orchestrator.checkpointers import get_checkpointer_dev

# Настройка логирования
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s")
logger = logging.getLogger("autokulibin")

# Включаем логирование LangGraph для отладки
logging.getLogger("langgraph").setLevel(logging.WARNING)


async def run_pipeline():
    """Запускает полный пайплайн: 12 агентов команды разработки."""
    logger.info("=" * 60)
    logger.info("АвтоКулибин — Полный пайплайн (12 агентов)")
    logger.info("Фича: AI-диагностика автомобилей (Mock GigaChat)")
    logger.info("=" * 60)

    logger.info("\n[Step 1] Сборка StateGraph (MemorySaver)...")
    pipeline = build_pipeline(checkpointer=get_checkpointer_dev())

    epic = "Реализовать AI-диагностику автомобилей: пользователь описывает проблему -> AI диагностирует -> подбирает запчасти -> генерирует техкарту"
    deadline = "2026-12-01"
    project_id = "DIAG-001"

    logger.info(f"\n[Step 2] Входные данные:")
    logger.info(f"  Epic: {epic}")
    logger.info(f"  Deadline: {deadline}")
    logger.info(f"  Project: {project_id}")
    logger.info(f"  Agents: PM, Architect, Security, Designer, Backend, DB, iOS, Android, DevOps, AI, BusTester")

    logger.info("\n[Step 3] Запуск pipeline...")
    try:
        config = {"configurable": {"thread_id": "test-thread-012"}}
        initial_state = {
            "epic_description": epic,
            "deadline": deadline,
            "project_id": project_id,
            # Phase 0: Analysis
            "pm_status": None, "pm_output": None, "pm_quality": None, "pm_blockers": None,
            # Phase 1: Design
            "architect_status": None, "architect_output": None, "architect_quality": None,
            "security_status": None, "security_output": None, "security_quality": None,
            "designer_status": None, "designer_output": None, "designer_quality": None,
            # Phase 2: Implementation
            "backend_status": None, "backend_output": None, "backend_quality": None,
            "db_status": None, "db_output": None, "db_quality": None,
            "ios_status": None, "ios_output": None, "ios_quality": None,
            "android_status": None, "android_output": None, "android_quality": None,
            "devops_status": None, "devops_output": None, "devops_quality": None,
            # Phase 3: AI
            "ai_status": None, "ai_output": None, "ai_quality": None,
            # Phase 4: Validation
            "bustester_status": None, "bustester_output": None, "bustester_quality": None,
            # Final
            "final_quality": None,
            "final_confidence": 0.0,
            "approval_received": None,
            "pipeline_status": None,
        }

        result = await pipeline.ainvoke(initial_state, config=config)

        logger.info("\n" + "=" * 60)
        logger.info("РЕЗУЛЬТАТЫ ПАПЛАЙНА (12 АГЕНТОВ)")
        logger.info("=" * 60)

        agents = [
            ("PM", result.get("pm_status"), result.get("pm_quality"), result.get("pm_output")),
            ("Architect", result.get("architect_status"), result.get("architect_quality"), result.get("architect_output")),
            ("Security", result.get("security_status"), result.get("security_quality"), result.get("security_output")),
            ("Designer", result.get("designer_status"), result.get("designer_quality"), result.get("designer_output")),
            ("Backend", result.get("backend_status"), result.get("backend_quality"), result.get("backend_output")),
            ("DB", result.get("db_status"), result.get("db_quality"), result.get("db_output")),
            ("iOS", result.get("ios_status"), result.get("ios_quality"), result.get("ios_output")),
            ("Android", result.get("android_status"), result.get("android_quality"), result.get("android_output")),
            ("DevOps", result.get("devops_status"), result.get("devops_quality"), result.get("devops_output")),
            ("AI", result.get("ai_status"), result.get("ai_quality"), result.get("ai_output")),
            ("BusTester", result.get("bustester_status"), result.get("bustester_quality"), result.get("bustester_output")),
        ]

        working = 0
        for name, status, quality, output in agents:
            icon = "✅" if status == "working" and quality not in ("failed",) else "❌"
            logger.info(f"\n{icon} [{name}] Status: {status} | Quality: {quality}")
            if output:
                if isinstance(output, dict):
                    for k, v in output.items():
                        if isinstance(v, str) and len(v) > 0:
                            logger.info(f"    {k}: {v[:100]}...")
                        elif isinstance(v, (list, int, float, bool)):
                            logger.info(f"    {k}: {v}")
                elif isinstance(output, str):
                    logger.info(f"    Output: {output[:100]}...")

        logger.info(f"\n{'='*60}")
        logger.info(f"[Финальный Quality Gate]")
        logger.info(f"  Final quality: {result.get('final_quality')}")
        logger.info(f"  Confidence: {result.get('final_confidence', 0)}")
        logger.info(f"  Pipeline status: {result.get('pipeline_status')}")
        logger.info(f"{'='*60}")

        if result.get("pipeline_status") == "completed":
            logger.info("\n✅ Полный пайплайн завершён успешно (Mock)!")
            logger.info("   12/12 агентов прошли Quality Gate.")
        else:
            logger.info(f"\n⚠️  Пайплайн завершился: {result.get('pipeline_status')}")

    except Exception as e:
        logger.error(f"❌ Ошибка запуска пайплайна: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(run_pipeline())
