"""Rule-based action-item extraction. No model, no keys — regex and a stop-list.

Each line yields at most one action, via the first rule that matches:
  1. a marker line ("Action:", "TODO:", "AI:", "- [ ]") with an owner, or
  2. an inline "<Name> will / to / should / needs to <task>".
Owners that are pronouns or sentence-glue words are rejected, so plain discussion
("We discussed the budget", "The demo went well") produces nothing.
"""

from __future__ import annotations

import re

from mtt.model import ActionItem

# Owners that are not real assignees (vague / group / sentence glue).
STOP_OWNERS = {
    "we",
    "i",
    "they",
    "it",
    "this",
    "that",
    "the",
    "there",
    "let",
    "our",
    "next",
    "also",
    "then",
    "please",
    "everyone",
    "team",
    "he",
    "she",
    "you",
}

_MARKER = re.compile(r"^(?:action item|action|todo|ai|task)\s*[:\-]\s*(.*)$", re.I)
_BULLET = re.compile(r"^\s*[-*]\s*(?:\[[ xX]\]\s*)?(.*)$")
_AT_OWNER = re.compile(r"^@([A-Za-z][A-Za-z.\-]*)\s+(.*)$")
_NAME_VERB = re.compile(r"\b([A-Z][a-z]+)\s+(?:will|’ll|'ll|to|should|needs to|is going to|must)\s+(.+)$")
_PAREN_OWNER = re.compile(r"^(.*?)\s*\(([A-Za-z][A-Za-z.\-]*)\)\s*$")
_DUE = re.compile(r"\b(by|before|due)\s+(.+)$", re.I)


def _split_due(task: str) -> tuple[str, str | None]:
    m = _DUE.search(task)
    if not m:
        return task.strip(), None
    task_head = task[: m.start()].strip()
    return task_head, m.group(2).strip().rstrip(" .;,")


def _owner_task_from(content: str) -> tuple[str, str] | None:
    content = content.strip()
    at = _AT_OWNER.match(content)
    if at:
        return at.group(1), at.group(2)
    paren = _PAREN_OWNER.match(content)
    if paren and paren.group(1):
        return paren.group(2), paren.group(1)
    nv = _NAME_VERB.search(content)
    if nv and nv.group(1).lower() not in STOP_OWNERS:
        return nv.group(1), nv.group(2)
    return None


def _from_line(line: str) -> ActionItem | None:
    content = line.strip()
    bullet = _BULLET.match(content)
    if bullet:
        content = bullet.group(1).strip()
    marker = _MARKER.match(content)
    if marker:
        content = marker.group(1).strip()
    ot = _owner_task_from(content)
    if ot is None:
        return None
    owner, raw_task = ot
    if owner.lower() in STOP_OWNERS:
        return None
    task, due = _split_due(raw_task)
    if not task:
        return None
    return ActionItem(owner=owner, task=task, due=due)


def extract_actions(text: str) -> list[ActionItem]:
    items: list[ActionItem] = []
    seen: set[tuple[str, str]] = set()
    for line in text.splitlines():
        item = _from_line(line)
        if item is not None and item.key() not in seen:
            seen.add(item.key())
            items.append(item)
    return items
