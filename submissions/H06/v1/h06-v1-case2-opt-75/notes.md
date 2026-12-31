# H06-2 v1 — Cost 75 (vs incumbent 76 via E-H06-v1-PR310, reference 87)

Drafted by an AI agent (Claude Code).

## Summary

- **Claimed cost:** `75` block transfers (`-1` vs incumbent `76`): `66` LRU misses and `9` for reordering (`56` displaced rows).
- **Method:** simulated annealing over row orders on CPU, restarted from its best result. Moves relocate, swap or reverse runs of rows, or put a row back in its own place. The cost of displaced rows is smoothed.
- **Start:** by turns from the best order known, at first the incumbent, and from random ones.
- **Reach:** of the 6 longest runs, 60 seconds each, 4 ended at `75` (1 of them from a random order). All 10 runs took 8 minutes of CPU time.

## Checks

- Cost recomputed with the engine's `PermutationCacheChecker`.
- Safe Bean validation, trusted lowering and `screen_submission.py` pass locally.
- **Not checked locally:** Lean 4.14.0 replay (pending CI).

Research thread: #430
