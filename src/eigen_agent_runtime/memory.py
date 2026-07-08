from __future__ import annotations

import re
from dataclasses import dataclass, field


def tokenize(value: str) -> set[str]:
    return {token for token in re.findall(r"[a-z0-9]+", value.lower()) if len(token) > 2}


@dataclass
class MemoryRecord:
    topic: str
    text: str
    tags: set[str] = field(default_factory=set)


class MemoryStore:
    def __init__(self, records: list[MemoryRecord] | None = None) -> None:
        self._records = records or [
            MemoryRecord(
                topic="agent reliability",
                text="Production agents need retries, state checkpoints, timeouts, and explicit escalation paths.",
                tags={"reliability", "agents", "state"},
            ),
            MemoryRecord(
                topic="observability",
                text="Agent runtimes should emit spans for planning, tool calls, memory reads, evaluation, and cost decisions.",
                tags={"tracing", "debugging", "evaluation"},
            ),
            MemoryRecord(
                topic="open coordination",
                text="Open science and distributed infrastructure benefit from transparent execution, reproducible evidence, and verifiable claims.",
                tags={"coordination", "verifiable", "distributed"},
            ),
        ]

    def add(self, topic: str, text: str, tags: set[str] | None = None) -> None:
        self._records.append(MemoryRecord(topic=topic, text=text, tags=tags or set()))

    def search(self, query: str, limit: int = 3) -> list[MemoryRecord]:
        query_tokens = tokenize(query)
        ranked: list[tuple[int, MemoryRecord]] = []
        for record in self._records:
            haystack = tokenize(f"{record.topic} {record.text} {' '.join(record.tags)}")
            score = len(query_tokens & haystack)
            if score:
                ranked.append((score, record))
        ranked.sort(key=lambda item: item[0], reverse=True)
        return [record for _, record in ranked[:limit]]
