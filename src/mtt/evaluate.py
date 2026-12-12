"""Score extracted action items against gold: precision, recall, F1 on (owner, task).

Due dates are scored separately, over the items that match on (owner, task).
"""

from __future__ import annotations

from dataclasses import dataclass

from mtt.data import CORPUS
from mtt.extract import extract_actions
from mtt.model import ActionItem


@dataclass(frozen=True)
class EvalReport:
    tp: int
    fp: int
    fn: int
    due_correct: int
    due_total: int
    missed: tuple[ActionItem, ...]
    spurious: tuple[ActionItem, ...]

    @property
    def precision(self) -> float:
        d = self.tp + self.fp
        return self.tp / d if d else 1.0

    @property
    def recall(self) -> float:
        d = self.tp + self.fn
        return self.tp / d if d else 1.0

    @property
    def f1(self) -> float:
        p, r = self.precision, self.recall
        return 2 * p * r / (p + r) if (p + r) else 0.0

    @property
    def due_accuracy(self) -> float:
        return self.due_correct / self.due_total if self.due_total else 1.0


def run_eval() -> EvalReport:
    tp = fp = fn = due_correct = due_total = 0
    missed: list[ActionItem] = []
    spurious: list[ActionItem] = []

    for note in CORPUS:
        gold = {g.key(): g for g in note.gold}
        pred = {p.key(): p for p in extract_actions(note.text)}
        for key, g in gold.items():
            if key in pred:
                tp += 1
                if g.due is not None:
                    due_total += 1
                    if (pred[key].due or "").strip().lower() == g.due.strip().lower():
                        due_correct += 1
            else:
                fn += 1
                missed.append(g)
        for key, p in pred.items():
            if key not in gold:
                fp += 1
                spurious.append(p)

    return EvalReport(tp, fp, fn, due_correct, due_total, tuple(missed), tuple(spurious))
