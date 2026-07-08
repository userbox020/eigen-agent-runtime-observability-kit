from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from .memory import MemoryStore
from .models import ToolResult


class ToolExecutionError(RuntimeError):
    pass


ToolHandler = Callable[[dict[str, Any]], ToolResult]


@dataclass(frozen=True)
class Tool:
    name: str
    cost_estimate_usd: float
    handler: ToolHandler

    def run(self, payload: dict[str, Any]) -> ToolResult:
        return self.handler(payload)


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        self._tools[tool.name] = tool

    def get(self, name: str) -> Tool:
        try:
            return self._tools[name]
        except KeyError as exc:
            raise ToolExecutionError(f"tool not registered: {name}") from exc


def default_registry(memory: MemoryStore | None = None) -> ToolRegistry:
    memory_store = memory or MemoryStore()
    registry = ToolRegistry()

    def search_memory(payload: dict[str, Any]) -> ToolResult:
        task = payload["task"]
        records = memory_store.search(" ".join([task.goal, *task.constraints]))
        evidence = [f"{record.topic}: {record.text}" for record in records]
        return ToolResult(
            output={"records": evidence, "count": len(evidence)},
            cost_usd=0.01,
            evidence=evidence,
            metadata={"store": "in_memory", "query": task.goal},
        )

    def external_context(payload: dict[str, Any]) -> ToolResult:
        task = payload["task"]
        context = {
            "agentic_infrastructure": "Use explicit plans, bounded tools, durable state, and evaluation before user-visible actions.",
            "open_networks": "Open coordination systems need inspectable execution and reproducible evidence.",
            "developer_platform": "Expose traces, extension points, and replayable reports for debugging agent behavior.",
        }
        return ToolResult(
            output={"context": context, "requested_goal": task.goal},
            cost_usd=0.03,
            evidence=list(context.values()),
            metadata={"adapter": "deterministic_external_context"},
        )

    def verifiable_compute_guard(payload: dict[str, Any]) -> ToolResult:
        task = payload["task"]
        needs_proof = any(
            keyword in task.goal.lower()
            for keyword in ["verifiable", "proof", "compute", "distributed", "crypto"]
        )
        recommendation = "Attach proof metadata or attestation before high-trust claims." if needs_proof else "No proof requirement detected."
        return ToolResult(
            output={"requires_attestation": needs_proof, "recommendation": recommendation},
            cost_usd=0.02,
            evidence=[recommendation],
            metadata={"guard": "verifiable_compute"},
        )

    def synthesize(payload: dict[str, Any]) -> ToolResult:
        task = payload["task"]
        state = payload["state"]
        memory_count = state.get("retrieve_memory", {}).get("count", 0)
        proof = state.get("verify_compute_path", {}).get("recommendation", "No proof check was run.")
        answer = (
            f"Build a runtime for '{task.goal}' with explicit planning, bounded tools, "
            f"state checkpoints, traceable execution, cost gates, and evaluation. "
            f"Memory evidence count: {memory_count}. Verifiable compute note: {proof}"
        )
        return ToolResult(
            output={"answer": answer},
            cost_usd=0.04,
            evidence=[answer],
            metadata={"synthesizer": "deterministic"},
        )

    registry.register(Tool("memory_search", 0.01, search_memory))
    registry.register(Tool("external_context", 0.03, external_context))
    registry.register(Tool("verifiable_compute_guard", 0.02, verifiable_compute_guard))
    registry.register(Tool("synthesize", 0.04, synthesize))
    return registry
