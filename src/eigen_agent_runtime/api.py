from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel, Field

from .models import AgentTask
from .runtime import AgentRuntime


class RunRequest(BaseModel):
    goal: str = Field(min_length=5)
    constraints: list[str] = Field(default_factory=list)
    risk_tolerance: str = "medium"
    budget_usd: float = 0.25


app = FastAPI(title="Eigen Agent Runtime Observability Kit")
runtime = AgentRuntime()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/runs")
def create_run(request: RunRequest) -> dict[str, object]:
    task = AgentTask(
        goal=request.goal,
        constraints=request.constraints,
        risk_tolerance=request.risk_tolerance,
        budget_usd=request.budget_usd,
    )
    return runtime.run(task).to_dict()
