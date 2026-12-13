# meeting-to-tasks

[![CI](https://github.com/shilpa-angadi/meeting-to-tasks/actions/workflows/ci.yml/badge.svg)](https://github.com/shilpa-angadi/meeting-to-tasks/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

A **keyless** extractor that turns meeting notes into structured action items — **owner**, **task**, and
**due date** — using regex rules and a stop-list, no model and no API keys. Measured by **F1 on a
labelled corpus**, with the misses written down rather than tuned away.

## Demo

<img src="assets/demo.svg" alt="meeting-to-tasks demo" width="720">

```console
$ uv run mtt extract --note 0
Standup
Alice will send the revised budget by Friday.
Bob to update the onboarding deck.
We discussed the Q2 roadmap and will revisit next week.
---
  Alice: send the revised budget  (due Friday)
  Bob: update the onboarding deck.
```

Action items (owner, task, due) pulled from a meeting note; discussion lines are ignored.


## How it works

Each line yields at most one action, via the first rule that matches:

1. a **marker** line — `Action:`, `TODO:`, `AI:`, or a `- [ ]` checkbox — then owner + task from the rest;
2. an **inline** assignment — `<Name> will / to / should / needs to / is going to <task>`;
3. an **@owner** or trailing `(owner)`.

Due dates are split off on `by` / `before` / `due`. Owners that are pronouns or sentence-glue words
(`we`, `the`, `please`, `team`, …) are rejected, so plain discussion produces nothing.

## Results

Labelled corpus of 8 notes, measured with `uv run mtt eval`:

| metric | value |
|--------|-------|
| **F1** (on owner + task) | **0.929** |
| precision | **1.000** (0 false positives) |
| recall | 0.867 (2 missed of 15) |
| due-date accuracy (on matched items) | **7/7** |

**Precision is 1.0** — nothing spurious, and every pure-discussion line is correctly ignored.
**Recall is 0.867**, and both misses are honest, documented limits of a rule-based approach:

1. **compound owner** — "Peggy *and* Trent will co-author the spec" yields one owner, not two;
2. **no named owner** — an imperative like "Send the final numbers to Yolanda by EOD" has no assignee
   for the rules to latch onto.

Neither is faked away; they are the reason the gate floor is **F1 ≥ 0.80 / precision ≥ 0.90**, below the
measured numbers, to guard against regression without pretending rule-based NL extraction is perfect.

## Run it

```bash
uv sync
uv run mtt extract --note 0   # show items extracted from a sample note
uv run mtt eval               # F1/precision/recall + the specific misses
uv run mtt eval --check       # the CI gate
```

## Scope and honesty

- **Rule-based, not a model.** The two misses above are exactly what a small LLM would fix, at the cost
  of keys and non-determinism — deliberately out of scope here.
- **Synthetic corpus.** Hand-written notes; the gold is the true action set, authored independently of
  the rules. The F1 reflects the rules on *this* corpus, not arbitrary real meetings.
- **owner + task** is the scored identity; due dates are scored separately over matched items.
