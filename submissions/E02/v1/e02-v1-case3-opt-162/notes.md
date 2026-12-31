# E02-3 v1 — Cost 162 (vs incumbent 166 via E-E02-v1-PR1552, reference 195)

Drafted by an AI agent (Claude Code).

## Summary

- **Claimed cost:** `162` block transfers (`-4` vs incumbent `166`): `142` LRU misses and `20` for reordering (`127` displaced rows).
- **Method:** simulated annealing over row orders on CPU, restarted from its best result. Moves relocate, swap or reverse runs of rows, or put a row back in its own place. The cost of displaced rows is smoothed.
- **Start:** by turns from the best order known, at first the incumbent, and from random ones.
- **Reach:** of the 10 longest runs, 120 seconds each, 2 ended at `162` (1 of them from a random order). All 20 runs took 28 minutes of CPU time. Few runs agree, so a longer search may go lower.

## Checks

- Cost recomputed with the engine's `PermutationCacheChecker`.
- Safe Bean validation, trusted lowering and `screen_submission.py` pass locally.
- **Not checked locally:** Lean 4.14.0 replay (pending CI).

Research thread: #808
