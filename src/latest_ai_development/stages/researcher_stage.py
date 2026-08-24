from __future__ import annotations

import logging
import time
from datetime import datetime
from typing import Any

from latest_ai_development.chains.researcher_chain_builder import build_researcher_chain
from latest_ai_development.stages.base_stage import BaseStage

logger = logging.getLogger(__name__)


class ResearcherStage(BaseStage):
    component_name = "researcher_chain"

    def __init__(self) -> None:
        self.chain = build_researcher_chain()

    def invoke(self, inputs: dict[str, Any]) -> dict[str, Any]:
        flow_run_id = str(inputs.get("flow_run_id") or "unknown").strip() or "unknown"
        topic = inputs.get("topic")

        if not topic:
            logger.error(
                "Researcher stage validation failed | flow_run_id=%s | component=%s | missing=topic",
                flow_run_id,
                self.component_name,
            )
            raise ValueError("Missing required input: topic")

        current_year = inputs.get("current_year")
        if current_year is None:
            current_year = datetime.now().year

        knowledge_context = inputs.get("knowledge_context", "") or ""

        logger.debug(
            "Researcher stage started | flow_run_id=%s | component=%s | topic=%s",
            flow_run_id,
            self.component_name,
            topic,
        )

        started_at = time.perf_counter()
        try:
            research_notes = self.chain.invoke(
                {
                    "topic": topic,
                    "current_year": current_year,
                    "knowledge_context": knowledge_context,
                }
            )
        except Exception:
            logger.exception(
                "Researcher stage execution failed | flow_run_id=%s | component=%s | topic=%s | elapsed=%.2fs",
                flow_run_id,
                self.component_name,
                topic,
                time.perf_counter() - started_at,
            )
            raise

        if not isinstance(research_notes, str):
            research_notes = str(research_notes or "")

        if not research_notes:
            logger.warning(
                "Researcher stage produced empty research notes | flow_run_id=%s | component=%s | topic=%s",
                flow_run_id,
                self.component_name,
                topic,
            )

        logger.debug(
            "Researcher stage completed | flow_run_id=%s | component=%s | topic=%s | notes_chars=%d | elapsed=%.2fs",
            flow_run_id,
            self.component_name,
            topic,
            len(research_notes),
            time.perf_counter() - started_at,
        )

        return {
            "topic": topic,
            "research_notes": research_notes,
        }
