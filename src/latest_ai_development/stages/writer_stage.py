from __future__ import annotations

import logging
import time
from datetime import datetime
from typing import Any

from latest_ai_development.chains.writer_chain_builder import build_writer_chain
from latest_ai_development.stages.base_stage import BaseStage

logger = logging.getLogger(__name__)


class WriterStage(BaseStage):
    component_name = "writer_chain"

    def __init__(self) -> None:
        self.chain = build_writer_chain()

    def invoke(self, inputs: dict[str, Any]) -> dict[str, Any]:
        flow_run_id = str(inputs.get("flow_run_id") or "unknown").strip() or "unknown"
        research_notes = inputs.get("research_notes")

        if not research_notes:
            logger.error(
                "Writer stage validation failed | flow_run_id=%s | component=%s | missing=research_notes",
                flow_run_id,
                self.component_name,
            )
            raise ValueError("Missing required input: research_notes")

        topic = inputs.get("topic") or ""
        current_year = inputs.get("current_year")
        if current_year is None:
            current_year = datetime.now().year

        knowledge_context = inputs.get("knowledge_context", "") or ""

        logger.debug(
            "Writer stage started | flow_run_id=%s | component=%s | topic=%s",
            flow_run_id,
            self.component_name,
            topic or "<unspecified>",
        )

        started_at = time.perf_counter()
        try:
            blog_post = self.chain.invoke(
                {
                    "topic": topic,
                    "research_notes": research_notes,
                    "current_year": current_year,
                    "knowledge_context": knowledge_context,
                }
            )
        except Exception:
            logger.exception(
                "Writer stage execution failed | flow_run_id=%s | component=%s | topic=%s | elapsed=%.2fs",
                flow_run_id,
                self.component_name,
                topic or "<unspecified>",
                time.perf_counter() - started_at,
            )
            raise

        if not isinstance(blog_post, str):
            blog_post = str(blog_post or "")

        if not blog_post:
            logger.warning(
                "Writer stage produced empty blog post | flow_run_id=%s | component=%s | topic=%s",
                flow_run_id,
                self.component_name,
                topic or "<unspecified>",
            )

        logger.debug(
            "Writer stage completed | flow_run_id=%s | component=%s | topic=%s | blog_chars=%d | elapsed=%.2fs",
            flow_run_id,
            self.component_name,
            topic or "<unspecified>",
            len(blog_post),
            time.perf_counter() - started_at,
        )

        return {
            "topic": topic,
            "blog_post": blog_post,
        }
