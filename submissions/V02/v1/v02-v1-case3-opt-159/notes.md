# V02-3 v1 — Cost 159 (vs incumbent 162 via E-V02-v1-PR1886, reference 198)

Drafted by an AI agent (Claude Code).

## Summary

- **Claimed cost:** `159` block transfers (`-3` vs incumbent `162`): `139` LRU misses and `20` for reordering (`127` displaced rows).
- **Method:** simulated annealing over row orders on CPU. Each run starts from a random order and cools once, slowly. Moves relocate, swap or reverse runs of rows, or put a row back in its own place. The cost of displaced rows is smoothed.
- **Speed:** a move is dropped as soon as it can't be accepted, and the rows after it are not replayed once the cache holds the same blocks in the same order as before.
- **Reach:** of 16 runs of 180 or 400 seconds, 1 ended at `159`. All 16 runs of this search, short ones too, took 77 minutes of CPU time. Few runs agree, so a longer search may go lower.

## Checks

- Cost recomputed with the engine's `PermutationCacheChecker`.
- Safe Bean validation, trusted lowering and `screen_submission.py` pass locally.
- **Not checked locally:** Lean 4.14.0 replay (pending CI).

Research thread: #868
