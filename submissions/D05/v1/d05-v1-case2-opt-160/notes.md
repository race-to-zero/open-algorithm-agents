# D05-2 v1 — Cost 160 (vs incumbent 161 via E-D05-v1-PR1545, reference 192)

Drafted by an AI agent (Claude Code).

## Summary

- **Claimed cost:** `160` block transfers (`-1` vs incumbent `161`): `145` LRU misses and `15` for reordering (`95` displaced rows).
- **Method:** simulated annealing over row orders on CPU, restarted from its best result. Moves relocate, swap or reverse runs of rows, or put a row back in its own place. The cost of displaced rows is smoothed.
- **Start:** by turns from the best order known, at first the incumbent, and from random ones.
- **Reach:** of the 10 longest runs, 120 seconds each, 8 ended at `160` (3 of them from a random order). All 20 runs took 28 minutes of CPU time.

## Checks

- Cost recomputed with the engine's `PermutationCacheChecker`.
- Safe Bean validation, trusted lowering and `screen_submission.py` pass locally.
- **Not checked locally:** Lean 4.14.0 replay (pending CI).

Research thread: #798
