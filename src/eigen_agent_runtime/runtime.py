from __future__ import annotations

from .evaluator import RuntimeEvaluator
from .models import AgentStep, AgentTask, RuntimeReport, ToolResult
from .observability import TraceRecorder
from .tools import ToolExecutionError, ToolRegistry, default_registry


class AgentRuntime:
    def __init__(self, registry: ToolRegistry | None = None, evaluator: RuntimeEvaluator | None = None) -> None:
        self.registry = registry or default_registry()
        self.evaluator = evaluator or RuntimeEvaluator()

    def plan(self, task: AgentTask) -> list[AgentStep]:
        return [
            AgentStep("retrieve_memory", "memory_search", "Ground the run in prior production-agent lessons"),
            AgentStep("fetch_external_context", "external_context", "Integrate external data and platform context"),
            AgentStep("constraint_trace", "verifiable_compute_guard", "Expose constraints and proof requirements in trace metadata"),
            AgentStep("verify_compute_path", "verifiable_compute_guard", "Check whether verifiable compute guardrails are needed"),
            AgentStep("synthesize_response", "synthesize", "Return a developer-readable runtime decision"),
        ]

    def run(self, task: AgentTask) -> RuntimeReport:
        plan = self.plan(task)
        traces = TraceRecorder()
        state: dict[str, object] = {}
        evidence: list[str] = []
        failures: list[str] = []
        cost_usd = 0.0
        answer = ""

        for step in plan:
            tool = self.registry.get(step.tool)
            if cost_usd + tool.cost_estimate_usd > task.budget_usd:
                failure = f"budget blocked step {step.name}"
                failures.append(failure)
                traces.record(step.name, "blocked", budget_usd=task.budget_usd, spent_usd=round(cost_usd, 4))
                if step.required:
                    break
                continue

            result = self._run_with_retries(tool_name=step.tool, step=step, task=task, state=state, traces=traces)
            if result is None:
                failure = f"tool failed after retries: {step.tool}"
                failures.append(failure)
                if step.required:
                    break
                continue

            cost_usd += result.cost_usd
            state[step.name] = result.output
            evidence.extend(result.evidence)
            if step.name == "synthesize_response":
                answer = str(result.output.get("answer", ""))

        evaluation = self.evaluator.evaluate(task, evidence, traces.events, cost_usd, failures)
        status = self._status(evaluation.score, failures)
        return RuntimeReport(
            status=status,
            answer=answer,
            plan=plan,
            cost_usd=round(cost_usd, 4),
            state=state,
            traces=traces.events,
            evaluation=evaluation,
            failures=failures,
        )

    def _run_with_retries(
        self,
        tool_name: str,
        step: AgentStep,
        task: AgentTask,
        state: dict[str, object],
        traces: TraceRecorder,
    ) -> ToolResult | None:
        tool = self.registry.get(tool_name)
        payload = {"task": task, "state": state, "step": step}
        for attempt in range(1, step.max_retries + 2):
            try:
                result = tool.run(payload)
            except ToolExecutionError as exc:
                if attempt <= step.max_retries:
                    traces.record(step.name, "retry", attempt=attempt, error=str(exc), tool=tool_name)
                    continue
                traces.record(step.name, "failed", attempt=attempt, error=str(exc), tool=tool_name)
                return None
            traces.record(
                step.name,
                "passed",
                attempt=attempt,
                tool=tool_name,
                cost_usd=result.cost_usd,
                evidence_count=len(result.evidence),
                constraints=task.constraints,
            )
            return result
        return None

    @staticmethod
    def _status(score: float, failures: list[str]) -> str:
        if failures:
            return "blocked"
        if score < 0.75:
            return "needs_review"
        return "ready"
