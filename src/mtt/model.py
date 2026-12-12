"""The action item and its normalisation for scoring."""

from __future__ import annotations

import re
from dataclasses import dataclass

_WS = re.compile(r"\s+")


def norm_task(task: str) -> str:
    t = task.strip().lower()
    t = t.removeprefix("to ")
    t = _WS.sub(" ", t)
    return t.rstrip(" .;,")


@dataclass(frozen=True)
class ActionItem:
    owner: str
    task: str
    due: str | None = None

    def key(self) -> tuple[str, str]:
        """Identity for scoring: owner + normalised task (due scored separately)."""
        return (self.owner.strip().lower(), norm_task(self.task))
