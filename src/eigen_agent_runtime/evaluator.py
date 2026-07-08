from __future__ import annotations

from .models import AgentTask, EvaluationReport, TraceEvent


class RuntimeEvaluator:
    def evaluate(
        self,
        task: AgentTask,
        evidence: list[str],
        traces: list[TraceEvent],
        cost_usd: float,
        failures: list[str],
    ) -> EvaluationReport:
        findings: list[str] = []
        score = 1.0

        if not evidence:
            findings.append("No evidence was gathered from memory or external tools.")
            score -= 0.35

        if failures:
            findings.append("Runtime completed with unresolved failures.")
            score -= 0.35

        if not any(event.status == "retry" for event in traces):
            findings.append("No retries were needed in this run.")

        cost_within_budget = cost_usd <= task.budget_usd
        if not cost_within_budget:
            findings.append("Run exceeded the configured cost budget.")
            score -= 0.25

        if task.constraints and not any("constraint" in event.span for event in traces):
            findings.append("Constraints were present and should be visible in trace metadata.")
            score -= 0.1

        return EvaluationReport(
            score=max(round(score, 2), 0.0),
            findings=findings,
            evidence_count=len(evidence),
            cost_within_budget=cost_within_budget,
        )
