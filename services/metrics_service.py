# ─────────────────────────────────────────────────────────────────────────────
# metrics_service.py
#
# Responsibilities:
#   • Track application counters and timing metrics
#   • Render Prometheus-compatible plaintext
#   • Provide hooks for HTTP, safety, and LLM usage metrics
# ─────────────────────────────────────────────────────────────────────────────

from collections import defaultdict
from threading import Lock
from typing import Any


class MetricsService:
    """
    Lightweight in-memory metrics registry.
    """

    def __init__(self) -> None:
        self._counters: dict[tuple[str, tuple[tuple[str, str], ...]], float] = defaultdict(float)
        self._histograms: dict[tuple[str, tuple[tuple[str, str], ...]], list[float]] = defaultdict(list)
        self._lock = Lock()

    def increment(
        self,
        name: str,
        amount: float = 1,
        labels: dict[str, Any] | None = None,
    ) -> None:
        """Increment a named counter."""
        with self._lock:
            self._counters[(name, self._labels_key(labels))] += amount

    def observe(
        self,
        name: str,
        value: float,
        labels: dict[str, Any] | None = None,
    ) -> None:
        """Record a timing or distribution value."""
        with self._lock:
            self._histograms[(name, self._labels_key(labels))].append(value)

    def render_prometheus(self) -> str:
        """Render metrics in Prometheus text exposition format."""
        lines: list[str] = []

        with self._lock:
            counters = dict(self._counters)
            histograms = {
                key: list(values)
                for key, values in self._histograms.items()
            }

        for (name, labels), value in sorted(counters.items()):
            lines.append(f"# TYPE {name} counter")
            lines.append(f"{name}{self._format_labels(labels)} {value:g}")

        for (name, labels), values in sorted(histograms.items()):
            count = len(values)
            total = sum(values)
            average = total / count if count else 0
            lines.append(f"# TYPE {name} summary")
            lines.append(f"{name}_count{self._format_labels(labels)} {count}")
            lines.append(f"{name}_sum{self._format_labels(labels)} {total:.6f}")
            lines.append(f"{name}_avg{self._format_labels(labels)} {average:.6f}")

        return "\n".join(lines) + "\n"

    def snapshot(self) -> dict[str, Any]:
        """Return structured counters and histogram summaries."""
        with self._lock:
            counters = dict(self._counters)
            histograms = {
                key: list(values)
                for key, values in self._histograms.items()
            }

        return {
            "counters": [
                {
                    "name": name,
                    "labels": dict(labels),
                    "value": value,
                }
                for (name, labels), value in sorted(counters.items())
            ],
            "histograms": [
                {
                    "name": name,
                    "labels": dict(labels),
                    "count": len(values),
                    "sum": sum(values),
                    "avg": sum(values) / len(values) if values else 0,
                }
                for (name, labels), values in sorted(histograms.items())
            ],
        }

    def reset(self) -> None:
        """Clear metrics, primarily for tests."""
        with self._lock:
            self._counters.clear()
            self._histograms.clear()

    def _labels_key(
        self,
        labels: dict[str, Any] | None,
    ) -> tuple[tuple[str, str], ...]:
        if not labels:
            return ()
        return tuple(sorted((key, str(value)) for key, value in labels.items()))

    def _format_labels(self, labels: tuple[tuple[str, str], ...]) -> str:
        if not labels:
            return ""
        rendered = ",".join(
            f'{key}="{value}"'
            for key, value in labels
        )
        return f"{{{rendered}}}"


metrics_service = MetricsService()
