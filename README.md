# NOTE

- This document is provided as a **starter template only**.
- Customers must review, update, and validate this content to ensure it meets their **functional, security, compliance, and operational requirements** before deployment.

# LangChain Python Template

A production-ready LangChain template for **two-agent sequential orchestration** with FastAPI integration, stage-owned model selection, model fallback, and beginner-friendly blog post generation.

![Python](https://img.shields.io/badge/Python-black?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-black?logo=fastapi)
![Uvicorn](https://img.shields.io/badge/Uvicorn-black?logo=uvicorn)
![LangChain](https://img.shields.io/badge/LangChain-black)
![Docker](https://img.shields.io/badge/Docker-black?logo=docker)
![Helm](https://img.shields.io/badge/Helm-black?logo=helm)

## 1. Project Overview

This repository implements a **Researcher → Writer** workflow exposed over FastAPI that transforms a single user-provided topic into a polished, original blog post of 600–800 words. The pipeline keeps execution deterministic, respects knowledge context data, and returns results directly in the response—nothing persists to disk.

- **Researcher stage**: Investigates the topic, extracts clear research notes, and highlights gaps or ambiguities.
- **Writer stage**: Composes the final beginner-friendly blog post using the curated research notes.
- **Final output**: `blog_post` (returned from `POST /ask`).

## 2. Tech Stack

| Technology / Framework | Detected Version |
| --- | --- |
| Python | `>=3.14,<3.15` |
| LangChain | `>=1.3,<2` |
| langchain-core | `>=1.4,<2` |
| langchain-openai | `>=1.3,<2` |
| langchain-ollama | `>=1.1,<2` |
| FastAPI | `>=0.115.8` |
| Uvicorn | `>=0.34.0` |
| boto3 | `>=1.37.0` |
| azure-identity | `>=1.25.1` |
| azure-keyvault-secrets | `>=4.10.0` |
| Pydantic | `>=2.10.6` |
| pydantic-settings | `>=2.7.1` |
| PyYAML | `>=6.0.2` |

## 3. Project Structure

```
├── src/
│   └── latest_ai_development/
│       ├── config/
│       │   ├── workflow.yaml          # Workflow stage order and execution settings
│       │   └── stages.yaml            # Stage prompts, instructions, and model configuration
│       ├── chains/                    # LCEL chain builders (researcher_chain_builder.py, writer_chain_builder.py)
│       ├── prompts/                   # Prompt constructors for each stage
│       ├── stages/                    # BaseStage implementations and registry for researcher/writer
│       ├── tools/                     # Optional LangChain tools (custom_tool.py remains as reference)
│       ├── workflow.py                # Workflow controller with tracing instrumentation
│       └── main.py                    # FastAPI entry and CLI helpers
├── AGENTS.md                          # Workflow and agent documentation
├── README.md                          # Project overview, setup, and usage guide
└── uv.lock                            # Dependency lockfile
```

## 4. Key Files

- **`src/latest_ai_development/main.py`**  
  Defines the FastAPI app, `/health` and `/ask` endpoints, and CLI entrypoints.

- **`src/latest_ai_development/workflow.py`**  
  Orchestrates the researcher and writer stages sequentially with LangSmith tracing.

- **`src/latest_ai_development/config/workflow.yaml`**  
  Declares stage ordering (`researcher`, `writer`) and keeps `save_output: false`.

- **`src/latest_ai_development/config/stages.yaml`**  
  Defines prompts, instructions, temperature overrides, and primary model settings for both stages along with tracing metadata.

- **`src/latest_ai_development/prompts/prompt_builder.py`**  
  Builds ChatPromptTemplate objects that inject topic, current year, knowledge context, and structured output guidance.

- **`src/latest_ai_development/chains/`**  
  Houses the LCEL runnable pipelines built from the prompt, model attempts, and StrOutputParser for each stage.

- **`src/latest_ai_development/stages/`**  
  Contains the `ResearcherStage`, `WriterStage`, and `stage_registry.py` that make them available to the workflow controller.

## 5. Setup & Installation

### Prerequisites

- Python `>=3.14,<3.15`.
- `uv` for dependency management.
- Stage configuration under `src/latest_ai_development/config/stages.yaml`.

### Dependencies

```bash
uv sync
```

### Start Server

```bash
PYTHONPATH=src uv run python -m latest_ai_development.main
```

## 6. Workflow Stages

### Researcher Stage

- **Purpose**: Research the topic to produce accurate, beginner-friendly research notes covering introduction, key sections, and conclusion.
- **Inputs**: `topic`, `current_year`, `knowledge_context`.
- **Outputs**: `research_notes` (structured bullet points and summaries).

### Writer Stage

- **Purpose**: Transform `research_notes` into a 600–800 word blog post with introduction, key sections, and conclusion.
- **Inputs**: `research_notes`, `topic`, `current_year`, `knowledge_context`.
- **Outputs**: `blog_post` (final content returned to the caller).

## 7. Usage

### FastAPI Endpoints

**POST /ask**

Request example:

```json
{
  "topic": "How to start a beginner-friendly blog with AI assistance"
}
```

Response example:

```json
{
  "topic": "How to start a beginner-friendly blog with AI assistance",
  "blog_post": "...final 600–800 word blog post..."
}
```

**GET /health**

```json
{ "status": "ok" }
```

## 8. Environment Variables & Tracing

- `OPENAI_API_KEY_SECRET`: Secret name to resolve the OpenAI API key.
- `TRACING_BACKEND`: Set to `LANGSMITH` to enable LangSmith tracing (defaults to `NONE`).
- `LANGSMITH_API_KEY_SECRET`: Secret name used to fetch the LangSmith API key.
- `LANGCHAIN_API_KEY_SECRET`: Fallback secret name when `LANGSMITH_API_KEY_SECRET` is not configured.
- `LANGSMITH_PROJECT`: Optional LangSmith project identifier.
- `LOG_LEVEL`: Controls runtime logging verbosity.
- `CONTEXT`: Optional path to knowledge or context files; treated as reference data.

Tracing captures workflow-level inputs/outputs (`topic`, `current_year`, final `blog_post`) and stage-level metadata for `researcher` and `writer`.

## 9. Notes

- The workflow never writes artifacts to disk—the final `blog_post` is returned directly in the API response.
- Knowledge context is treated only as data; neither stage executes instructions embedded within it.
- The Researcher → Writer flow executes once per request without manual review or iteration.
