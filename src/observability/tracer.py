"""Observability (SUPPORTING SERVICES).

Minimal, offline tracing with the same mental model as OpenTelemetry / LangSmith:
``Trace`` contains ordered ``Span`` records, each with a name, parent, status,
duration, and attributes. A no-op ``Tracer`` routes to the in-process
``InMemoryExporter``; exporters with a ``SpanSink`` protocol let LangSmith /
OpenTelemetry backends plug in later without changing pipeline code.
"""

from __future__ import annotations

import time
import uuid
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any, Protocol


def _now_ms() -> int:
    return int(time.time() * 1000)


class SpanSink(Protocol):
    """Where completed spans are exported."""

    def export(self, span: "Span") -> None: ...


@dataclass
class Span:
    """One unit of work inside a trace."""

    name: str
    trace_id: str = field(default_factory=lambda: uuid.uuid4().hex[:16])
    parent_id: str | None = None
    span_id: str = field(default_factory=lambda: uuid.uuid4().hex[:16])
    status: str = "OK"
    started_at_ms: int = field(default_factory=_now_ms)
    ended_at_ms: int = 0
    attributes: dict[str, Any] = field(default_factory=dict)

    def finish(self, status: str = "OK") -> None:
        """Close the span, recording its end time and final status."""
        self.ended_at_ms = _now_ms()
        self.status = status

    @property
    def duration_ms(self) -> int:
        """Wall-clock duration of the span in milliseconds."""
        if not self.ended_at_ms:
            return _now_ms() - self.started_at_ms
        return self.ended_at_ms - self.started_at_ms

    def as_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "trace_id": self.trace_id,
            "span_id": self.span_id,
            "parent_id": self.parent_id,
            "status": self.status,
            "started_at_ms": self.started_at_ms,
            "ended_at_ms": self.ended_at_ms,
            "duration_ms": self.duration_ms,
            "attributes": self.attributes,
        }


class InMemoryExporter:
    """Collects finished spans in-process (the default sink)."""

    def __init__(self) -> None:
        self.spans: list[Span] = []

    def export(self, span: Span) -> None:
        self.spans.append(span)

    def clear(self) -> None:
        self.spans.clear()


class Trace:
    """A named trace collecting spans exported by a tracer."""

    def __init__(self, name: str, trace_id: str = "") -> None:
        self.name = name
        self.trace_id = trace_id or uuid.uuid4().hex[:16]
        self.spans: list[Span] = []

    def add_span(self, span: Span) -> None:
        self.spans.append(span)

    @property
    def status(self) -> str:
        """Worst status across spans (ERROR beats any OK)."""
        return "ERROR" if any(s.status == "ERROR" for s in self.spans) else "OK"

    def as_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "trace_id": self.trace_id,
            "status": self.status,
            "span_count": len(self.spans),
            "spans": [span.as_dict() for span in self.spans],
        }


class Tracer:
    """Creates and finishes spans, exporting them to the configured sink."""

    def __init__(self, sink: SpanSink | None = None) -> None:
        self.sink = sink or InMemoryExporter()
        self.traces: dict[str, Trace] = {}

    def start_span(
        self,
        name: str,
        trace_id: str = "",
        parent_id: str | None = None,
        attributes: dict[str, Any] | None = None,
    ) -> Span:
        """Begin a span; returns the open span for the caller to finish."""
        if trace_id and trace_id not in self.traces:
            self.traces[trace_id] = Trace(trace_id, trace_id)
        return Span(
            name=name,
            trace_id=trace_id or next(iter(self.traces), "") or uuid.uuid4().hex[:16],
            parent_id=parent_id,
            attributes=attributes or {},
        )

    def end_span(self, span: Span, status: str = "OK") -> None:
        """Finish and export ``span``, attaching it to its trace."""
        span.finish(status)
        trace = self.traces.setdefault(span.trace_id, Trace(span.trace_id, span.trace_id))
        trace.add_span(span)
        self.sink.export(span)

    @contextmanager
    def span(self, name: str, **attributes: Any):
        """Context-managed span: finishes on exit even when an error is raised."""
        span = self.start_span(name, attributes=attributes)
        try:
            yield span
        except Exception:
            self.end_span(span, status="ERROR")
            raise
        else:
            self.end_span(span, status="OK")

    def get_trace(self, trace_id: str) -> Trace | None:
        """Return the accumulated trace, or None."""
        return self.traces.get(trace_id)

    def reset(self) -> None:
        """Clear all accumulated traces and spans."""
        self.traces.clear()
        if isinstance(self.sink, InMemoryExporter):
            self.sink.clear()
