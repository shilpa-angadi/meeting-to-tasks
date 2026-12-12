"""Extraction rules: owners, verbs, due dates, markers, and what must be ignored."""

from __future__ import annotations

from mtt.extract import extract_actions
from mtt.model import norm_task


def _one(text: str):
    items = extract_actions(text)
    assert len(items) == 1, items
    return items[0]


def test_name_will_task_with_due() -> None:
    a = _one("Alice will send the revised budget by Friday.")
    assert a.owner == "Alice"
    assert norm_task(a.task) == "send the revised budget"
    assert a.due == "Friday"


def test_name_to_task() -> None:
    a = _one("Bob to update the onboarding deck.")
    assert a.owner == "Bob"
    assert norm_task(a.task) == "update the onboarding deck"
    assert a.due is None


def test_marker_and_at_owner() -> None:
    a = _one("TODO: @dave fix the login bug by Monday.")
    assert a.owner == "dave"
    assert norm_task(a.task) == "fix the login bug"
    assert a.due == "Monday"


def test_checkbox_bullet_is_stripped() -> None:
    a = _one("- [ ] @mallory write the postmortem by Wednesday")
    assert a.owner == "mallory"
    assert norm_task(a.task) == "write the postmortem"


def test_discussion_lines_are_ignored() -> None:
    assert extract_actions("We discussed the Q2 roadmap.\nThe release is on track.\nNo blockers.") == []


def test_compound_owner_is_a_known_limitation() -> None:
    # "Peggy and Trent will co-author" — the rules capture only one owner.
    items = extract_actions("Peggy and Trent will co-author the spec.")
    assert len(items) == 1
