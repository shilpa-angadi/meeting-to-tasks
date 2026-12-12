# Results — action-item extraction on a labelled corpus

**Extractor:** `mtt.extract.extract_actions` (regex rules + stop-list, keyless). **Corpus:** 8 hand-written
meeting notes (`mtt.data.CORPUS`); gold is the true action set, authored independently of the rules.
**Scored on** (owner, normalised task); due dates scored separately on matched items. Deterministic.

| metric | value |
|--------|-------|
| F1 | 0.929 |
| precision | 1.000 (0 false positives) |
| recall | 0.867 (2 missed of 15) |
| due-date accuracy | 7/7 |

## The two misses (documented, not tuned away)

1. **compound owner** — "Peggy and Trent will co-author the spec" → the rules capture one owner, not both.
2. **no named owner** — "Send the final numbers to Yolanda by EOD" is an imperative with no assignee.

Both are inherent to a rule-based approach. Precision is 1.0 because the rules never fire on discussion
lines ("We discussed…", "The release is on track", "No blockers") — the stop-list and the required
assignment verbs keep them silent.

## Gate

`mtt eval --check` requires F1 >= 0.80 and precision >= 0.90 — floors set below the measured 0.929 / 1.000
to catch regressions, not to flatter. Current: PASS.
