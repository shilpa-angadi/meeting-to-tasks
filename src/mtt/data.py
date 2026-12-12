"""A small labelled corpus of meeting notes and their true action items.

Synthetic but realistic. Gold is the *true* set of action items, written by hand
independently of the extractor — including a few cases the rules are expected to
miss (a compound owner; an imperative task with no named owner), so the F1 is an
honest number with documented failures rather than a tuned 1.0.
"""

from __future__ import annotations

from dataclasses import dataclass

from mtt.model import ActionItem


@dataclass(frozen=True)
class Note:
    text: str
    gold: tuple[ActionItem, ...]


CORPUS: tuple[Note, ...] = (
    Note(
        "Standup\n"
        "Alice will send the revised budget by Friday.\n"
        "Bob to update the onboarding deck.\n"
        "We discussed the Q2 roadmap and will revisit next week.",
        (
            ActionItem("Alice", "send the revised budget", "Friday"),
            ActionItem("Bob", "update the onboarding deck"),
        ),
    ),
    Note(
        "Client sync\n"
        "Action: Carol to prepare the demo before the client call.\n"
        "TODO: @dave fix the login bug by Monday.\n"
        "The demo last week went well.",
        (
            ActionItem("Carol", "prepare the demo", "the client call"),
            ActionItem("Dave", "fix the login bug", "Monday"),
        ),
    ),
    Note(
        "Planning\n"
        "Grace is going to draft the proposal by end of day.\n"
        "Heidi will follow up on the vendor contract.\n"
        "The budget looks healthy this quarter.",
        (
            ActionItem("Grace", "draft the proposal", "end of day"),
            ActionItem("Heidi", "follow up on the vendor contract"),
        ),
    ),
    Note(
        "Retro\n"
        "- [ ] @mallory write the postmortem by Wednesday\n"
        "- [ ] Niaj to automate the deploy\n"
        "Great work everyone on the launch.",
        (
            ActionItem("Mallory", "write the postmortem", "Wednesday"),
            ActionItem("Niaj", "automate the deploy"),
        ),
    ),
    Note(
        "Spec kickoff\nPeggy and Trent will co-author the spec.\nVictor to review the security section by Friday.",
        (
            # compound owner — the rules capture only one of the two (documented miss)
            ActionItem("Peggy", "co-author the spec"),
            ActionItem("Trent", "co-author the spec"),
            ActionItem("Victor", "review the security section", "Friday"),
        ),
    ),
    Note(
        "FYI\nThe release is on track.\nQ3 planning starts next month.\nNo blockers reported.",
        (),  # pure discussion — nothing to extract (precision test)
    ),
    Note(
        "1:1\n"
        "Wendy should schedule the perf reviews.\n"
        "Xavier will email the client before the weekend.\n"
        "It was a productive chat.",
        (
            ActionItem("Wendy", "schedule the perf reviews"),
            ActionItem("Xavier", "email the client", "the weekend"),
        ),
    ),
    Note(
        "Notes\nSend the final numbers to Yolanda by EOD.\nZach to book the venue.",
        (
            # imperative, no named owner — not captured by the rules (documented miss)
            ActionItem("", "send the final numbers to yolanda", "EOD"),
            ActionItem("Zach", "book the venue"),
        ),
    ),
)


def all_gold() -> list[ActionItem]:
    return [g for note in CORPUS for g in note.gold]
