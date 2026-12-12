"""The eval gate. The floor sits below the measured F1 to guard against regression,
not at a flattering round number — NL extraction with rules is not perfect and the
gate should not pretend it is."""

from __future__ import annotations

from dataclasses import dataclass

from mtt.evaluate import EvalReport

MIN_F1 = 0.80
MIN_PRECISION = 0.90


@dataclass(frozen=True)
class GateResult:
    passed: bool
    reason: str


def check_gate(report: EvalReport, *, min_f1: float = MIN_F1, min_precision: float = MIN_PRECISION) -> GateResult:
    passed = report.f1 >= min_f1 and report.precision >= min_precision
    reason = (
        f"f1 {report.f1:.3f} (P {report.precision:.3f}, R {report.recall:.3f}); "
        f"tp={report.tp} fp={report.fp} fn={report.fn}; "
        f"due {report.due_correct}/{report.due_total}"
    )
    return GateResult(passed=passed, reason=reason)
