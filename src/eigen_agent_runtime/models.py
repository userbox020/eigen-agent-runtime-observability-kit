from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class AgentTask:
    goal: str
    constraints: list[str] = field(default_factory=list)
    risk_tolerance: str = "medium"
    budget_usd: float = 0.25
    external_context: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class AgentStep:
    name: str
    tool: str
    purpose: str
    max_retries: int = 2
    required: bool = True


@dataclass(frozen=True)
class ToolResult:
    output: dict[str, Any]
    cost_usd: float = 0.0
    evidence: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class TraceEvent:
    span: str
    status: str
    attempt: int
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class EvaluationReport:
    score: float
    findings: list[str]
    evidence_count: int
    cost_within_budget: bool


@dataclass(frozen=True)
class RuntimeReport:
    status: str
    answer: str
    plan: list[AgentStep]
    cost_usd: float
    state: dict[str, Any]
    traces: list[TraceEvent]
    evaluation: EvaluationReport
    failures: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
