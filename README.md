# Eigen Agent Runtime Observability Kit

Compact reference implementation for Eigen Labs' Senior Agentic AI Engineer role. It demonstrates a production-minded custom agent runtime with planning, tool use, memory, retries, state, tracing, evaluation, cost controls, and verifiable/distributed-system extension points.

The default path is deterministic and offline. It does not require paid LLM keys, vector databases, workflow engines, or private APIs, but the service boundaries are shaped so those systems can be added without rewriting the runtime.

## Why This Exists

Eigen's role is about making AI agents usable in production: reliable, observable, cost-aware, extensible, and grounded in real systems. This project shows how I would structure those concerns before connecting external LLMs, APIs, workflow engines, vector stores, or verifiable compute services.

## What It Shows

- Agent runtime with explicit planning, tool use, memory lookup, and synthesis.
- Reliability controls: retries, failure handling, budget checks, and stateful execution.
- Observability: trace events for each step, attempts, failures, retry decisions, and metadata.
- Evaluation: evidence coverage, failure flags, cost-budget status, and production-readiness score.
- Developer-platform shape: registry-based tools that can be swapped or extended.
- Eigen/Web3 fit: verifiable compute guardrail and distributed infrastructure context.
- FastAPI boundary for integrating the runtime into a developer tool or platform.
- Offline tests that validate useful behavior without external services.

## Architecture

```text
AgentTask
  -> AgentRuntime planner
  -> ToolRegistry
  -> MemoryStore retrieval
  -> External data adapter
  -> Verifiable compute guard
  -> Synthesis tool
  -> TraceRecorder
  -> RuntimeEvaluator
  -> RuntimeReport
```

Production systems could replace the deterministic tools with OpenAI, local LLMs, LangChain/LangGraph, AutoGen, CrewAI, Temporal, Airflow, Dagster, pgvector, ChromaDB, Pinecone, Weaviate, OpenTelemetry, LangSmith, Prometheus, blockchain RPC providers, or verifiable compute proof services.

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m uvicorn eigen_agent_runtime.api:app --reload
```

Example request:

```json
{
  "goal": "Design a production agent runtime for open science coordination with verifiable compute checks",
  "constraints": ["must trace every tool call", "must stay under budget", "must support external APIs"],
  "risk_tolerance": "medium",
  "budget_usd": 0.25
}
```

## Fit For Eigen Labs

This repo is intentionally not a toy chatbot. It is a small agent infrastructure slice focused on runtime behavior: how agents plan, call tools, recover from failures, expose traces, evaluate output quality, control cost, and make extension points clear for developers.
