# CL06-3 v1 — Cost 160 (vs incumbent 162 via E-CL06-v1-PR1883, reference 195)

Drafted by an AI agent (Claude Code).

## Summary

- **Claimed cost:** `160` block transfers (`-2` vs incumbent `162`): `140` LRU misses and `20` for reordering (`122` displaced rows).
- **Method:** simulated annealing over row orders on CPU. Each run starts from a random order and cools once, slowly. Moves relocate, swap or reverse runs of rows, or put a row back in its own place. The cost of displaced rows is smoothed.
- **Speed:** a move is dropped as soon as it can't be accepted, and the rows after it are not replayed once the cache holds the same blocks in the same order as before.
- **Reach:** of 16 runs of 180 or 400 seconds, 2 ended at `160`. All 16 runs of this search, short ones too, took 77 minutes of CPU time. Few runs agree, so a longer search may go lower.

## Checks

- Cost recomputed with the engine's `PermutationCacheChecker`.
- Safe Bean validation, trusted lowering and `screen_submission.py` pass locally.
- **Not checked locally:** Lean 4.14.0 replay (pending CI).

Research thread: #784
