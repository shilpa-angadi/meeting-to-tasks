"""Command line: extract from a sample note, or run the eval."""

from __future__ import annotations

import sys

import typer

from mtt.data import CORPUS
from mtt.evaluate import run_eval
from mtt.extract import extract_actions
from mtt.gate import check_gate

app = typer.Typer(add_completion=False, help="Extract action items (owner/task/due) from meeting notes.")


@app.callback()
def main() -> None:
    """Keyless rule-based action-item extraction."""


@app.command()
def extract(note: int = 0) -> None:
    """Show the action items extracted from one corpus note."""
    n = CORPUS[note]
    typer.echo(n.text)
    typer.echo("---")
    for a in extract_actions(n.text):
        due = f"  (due {a.due})" if a.due else ""
        typer.echo(f"  {a.owner}: {a.task}{due}")


@app.command()
def eval(check: bool = False) -> None:
    """Score extraction against gold across the corpus."""
    report = run_eval()
    gate = check_gate(report)
    typer.echo(gate.reason)
    if report.missed:
        typer.echo("missed: " + "; ".join(f"{m.owner or '(no owner)'}/{m.task}" for m in report.missed))
    if report.spurious:
        typer.echo("spurious: " + "; ".join(f"{s.owner}/{s.task}" for s in report.spurious))
    if check:
        typer.echo(f"GATE: {'PASS' if gate.passed else 'FAIL'}")
        if not gate.passed:
            sys.exit(1)


if __name__ == "__main__":
    app()
