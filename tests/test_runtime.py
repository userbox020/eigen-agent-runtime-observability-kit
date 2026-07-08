from eigen_agent_runtime import AgentRuntime, AgentTask, Tool, ToolExecutionError, ToolRegistry, ToolResult, default_registry


def test_runtime_builds_observable_agent_report() -> None:
    task = AgentTask(
        goal="Design a production agent runtime for open science coordination with verifiable compute checks",
        constraints=["trace every tool call", "stay under budget", "support external APIs"],
        budget_usd=0.25,
    )

    report = AgentRuntime().run(task)

    assert report.status == "ready"
    assert report.cost_usd <= task.budget_usd
    assert report.evaluation.evidence_count >= 3
    assert "traceable execution" in report.answer
    assert any(event.span == "verify_compute_path" for event in report.traces)
    assert report.state["verify_compute_path"]["requires_attestation"] is True


def test_runtime_retries_transient_tool_failure() -> None:
    registry = default_registry()
    calls = {"count": 0}

    def flaky_external_context(payload: dict[str, object]) -> ToolResult:
        calls["count"] += 1
        if calls["count"] == 1:
            raise ToolExecutionError("transient provider timeout")
        return ToolResult(
            output={"context": {"provider": "recovered"}},
            cost_usd=0.01,
            evidence=["Recovered external context after retry."],
        )

    registry.register(Tool("external_context", 0.01, flaky_external_context))
    report = AgentRuntime(registry=registry).run(AgentTask(goal="Build a reliable multi-agent API runtime"))

    assert report.status == "ready"
    assert calls["count"] == 2
    assert any(event.status == "retry" for event in report.traces)


def test_runtime_blocks_when_budget_is_too_low() -> None:
    report = AgentRuntime().run(
        AgentTask(goal="Build a cost-aware agent runtime", budget_usd=0.005)
    )

    assert report.status == "blocked"
    assert report.failures == ["budget blocked step retrieve_memory"]
    assert report.evaluation.cost_within_budget is True


def test_runtime_surfaces_unresolved_tool_failure() -> None:
    registry = ToolRegistry()
    registry.register(Tool("memory_search", 0.01, lambda payload: ToolResult(output={}, evidence=[])))
    registry.register(Tool("external_context", 0.01, lambda payload: ToolResult(output={}, evidence=[])))
    registry.register(Tool("verifiable_compute_guard", 0.01, lambda payload: ToolResult(output={}, evidence=[])))

    def broken_synthesis(payload: dict[str, object]) -> ToolResult:
        raise ToolExecutionError("synthesis model unavailable")

    registry.register(Tool("synthesize", 0.01, broken_synthesis))
    report = AgentRuntime(registry=registry).run(AgentTask(goal="Debug a failed agent workflow"))

    assert report.status == "blocked"
    assert "tool failed after retries: synthesize" in report.failures
    assert report.evaluation.score < 0.75
