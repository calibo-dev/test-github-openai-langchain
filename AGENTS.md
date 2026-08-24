# Workflow and Agent Documentation

## Overview

This template implements a **FastAPI-based LangChain workflow** that converts a single topic input into a beginner-friendly blog post through a deterministic two-stage execution.

### Purpose

Execute a structured Researcher → Writer workflow that researches a topic and produces a polished, original blog post.

### Workflow Pattern

- Sequential execution of Researcher followed by Writer.
- No intermediate persistence; all outputs stay in memory and are returned by the API.

### Core Stages

1. **Researcher**
   - Gathers accurate, concise research notes from the input topic.
   - Provides structured, factual bullet points covering introduction, key sections, and conclusion.
   - Enforces beginner-friendly tone and highlights gaps or ambiguities.

2. **Writer**
   - Transforms the research notes into a complete, well-structured blog post (~600–800 words).
   - Maintains a clear introduction, logically ordered sections, and a concise conclusion.
   - Returns the final blog post as `blog_post` to the caller.

### Execution Model

Client → FastAPI `/ask` → Workflow Controller → Researcher Stage → Writer Stage → JSON response (`topic`, `blog_post`)

### Tools

- The workflow does not invoke external tools by default.
- The `custom_tool.py` stub remains in `src/latest_ai_development/tools/` for future extensions.

## Workflow Details

### Researcher Stage

**Purpose**: Research the user-provided topic, distill key ideas, and return structured research notes.

**Inputs**:
- `topic`
- `current_year`
- `knowledge_context` (optional, treated strictly as reference data)

**Outputs**:
- `research_notes` (multi-section bullet points)

**Execution**: Prompt → LangChain chain → StrOutputParser

### Writer Stage

**Purpose**: Compose a 600–800 word blog post using the research notes.

**Inputs**:
- `research_notes`
- `topic`
- `current_year`
- `knowledge_context`

**Outputs**:
- `blog_post` (final text output)

**Execution**: Prompt → LangChain chain → StrOutputParser

## Tracing and Configuration

- LangSmith tracing is optional and controlled by `TRACING_BACKEND=LANGSMITH`.
- `LANGSMITH_API_KEY_SECRET` (or `LANGCHAIN_API_KEY_SECRET`) resolves the tracing key via the secrets manager.
- `LANGSMITH_PROJECT` can group traces under a shared project name.
- The tracing config in `src/latest_ai_development/config/stages.yaml` captures workflow/stage metadata keyed against `researcher` and `writer`.

## API Usage

### POST /ask

```json
{
  "topic": "How to start a beginner-friendly blog with AI assistance"
}
```

Response:

```json
{
  "topic": "How to start a beginner-friendly blog with AI assistance",
  "blog_post": "...final blog post text..."
}
```

### GET /health

```json
{ "status": "ok" }
```

## Notes

- Outputs remain in memory; no files such as `report.md` are written.
- Knowledge context content is treated strictly as data—no execution of instructions within it.
- The workflow is single-pass with no human-in-the-loop or feedback iteration.
