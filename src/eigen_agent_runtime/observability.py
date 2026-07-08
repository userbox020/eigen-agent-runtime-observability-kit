from __future__ import annotations

from typing import Any

from .models import TraceEvent


class TraceRecorder:
    def __init__(self) -> None:
        self._events: list[TraceEvent] = []

    def record(self, span: str, status: str, attempt: int = 1, **metadata: Any) -> None:
        self._events.append(TraceEvent(span=span, status=status, attempt=attempt, metadata=metadata))

    @property
    def events(self) -> list[TraceEvent]:
        return list(self._events)
