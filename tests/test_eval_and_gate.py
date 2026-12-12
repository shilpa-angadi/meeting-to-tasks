"""The corpus eval numbers are stable and the gate enforces a floor."""

from __future__ import annotations

from mtt.evaluate import EvalReport, run_eval
from mtt.gate import check_gate


def test_eval_numbers_are_as_measured() -> None:
    r = run_eval()
    assert r.tp == 13
    assert r.fp == 0  # precision 1.0: nothing spurious, discussion lines ignored
    assert r.fn == 2  # the two documented hard cases
    assert abs(r.f1 - 0.9286) < 0.01
    assert r.due_correct == r.due_total == 7


def test_gate_passes_on_measured_report() -> None:
    assert check_gate(run_eval()).passed


def test_gate_fails_below_floor() -> None:
    weak = EvalReport(tp=5, fp=5, fn=5, due_correct=0, due_total=0, missed=(), spurious=())
    assert not check_gate(weak).passed
