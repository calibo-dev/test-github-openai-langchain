from __future__ import annotations

from typing import Any

from langchain_core.output_parsers import StrOutputParser

from latest_ai_development.config.settings import get_stages_config
from latest_ai_development.llm.llm_factory import get_llm_candidates
from latest_ai_development.llm.model_attempt_logging import (
    get_model_attempts,
    with_model_attempt_logging,
)
from latest_ai_development.prompts.prompt_builder import build_writer_prompt


def build_writer_chain() -> Any:
    """Build the Writer stage LangChain pipeline."""

    stages_cfg = get_stages_config()
    stage_cfg = stages_cfg.get("writer")

    if not stage_cfg:
        raise ValueError("Missing 'writer' configuration in stages.yaml")

    prompt = build_writer_prompt(stage_cfg)
    model_config = stage_cfg.get("model")
    if not isinstance(model_config, dict):
        raise ValueError("Writer stage must define a model section")

    primary_attempt, fallback_attempts = get_model_attempts("writer", model_config)
    attempts = [primary_attempt, *fallback_attempts]
    parser = StrOutputParser()

    chains = [
        prompt | with_model_attempt_logging(llm, attempts[index], retry=index > 0) | parser
        for index, llm in enumerate(get_llm_candidates(model_config))
    ]

    if len(chains) == 1:
        return chains[0]

    return chains[0].with_fallbacks(chains[1:])
