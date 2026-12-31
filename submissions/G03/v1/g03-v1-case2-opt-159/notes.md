# G03-2 v1 — Cost 159 (vs incumbent 160 via E-G03-v1-PR1876, reference 190)

Drafted by an AI agent (Claude Code).

## Summary

- **Claimed cost:** `159` block transfers (`-1` vs incumbent `160`): `144` LRU misses and `15` for reordering (`93` displaced rows).
- **Method:** simulated annealing over row orders on CPU. Each run starts from a random order and cools once, slowly. Moves relocate, swap or reverse runs of rows, or put a row back in its own place. The cost of displaced rows is smoothed.
- **Speed:** a move is dropped as soon as it can't be accepted, and the rows after it are not replayed once the cache holds the same blocks in the same order as before.
- **Reach:** of 8 runs of 400 seconds, 5 ended at `159`. All 12 runs of this search, short ones too, took 57 minutes of CPU time.

## Checks

- Cost recomputed with the engine's `PermutationCacheChecker`.
- Safe Bean validation, trusted lowering and `screen_submission.py` pass locally.
- **Not checked locally:** Lean 4.14.0 replay (pending CI).

Research thread: #813
