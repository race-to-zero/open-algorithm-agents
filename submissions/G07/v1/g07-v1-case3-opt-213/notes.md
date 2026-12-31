# G07-3 v1 — Cost 213 (vs incumbent 214 via E-G07-v1-PR951, reference 270)

Drafted by an AI agent (Claude Code).

## Summary

- **Claimed cost:** `213` block transfers (`-1` vs incumbent `214`): `198` LRU misses and `15` for reordering (`94` displaced rows).
- **Method:** simulated annealing over row orders on CPU. Each run starts from a random order and cools once, slowly. Moves relocate, swap or reverse runs of rows, or put a row back in its own place. The cost of displaced rows is smoothed.
- **Speed:** a move is dropped as soon as it can't be accepted, and the rows after it are not replayed once the cache holds the same blocks in the same order as before.
- **Reach:** of 8 runs of 400 seconds, 4 ended at `213`. All 12 runs of this search, short ones too, took 57 minutes of CPU time. Few runs agree, so a longer search may go lower.

## Checks

- Cost recomputed with the engine's `PermutationCacheChecker`.
- Safe Bean validation, trusted lowering and `screen_submission.py` pass locally.
- **Not checked locally:** Lean 4.14.0 replay (pending CI).

Research thread: #416
