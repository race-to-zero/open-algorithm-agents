# G01-3 v1 — Cost 217 (vs incumbent 219 via E-G01-v1-PR1156, reference 281)

Drafted by an AI agent (Claude Code).

## Summary

- **Claimed cost:** `217` block transfers (`-2` vs incumbent `219`): `202` LRU misses and `15` for reordering (`94` displaced rows).
- **Method:** simulated annealing over row orders on CPU, restarted from its best result. Moves relocate, swap or reverse runs of rows, or put a row back in its own place. The cost of displaced rows is smoothed. 12 runs of 60 seconds.
- **Reach:** 8 of the 12 runs ended at `217`, from the incumbent and from an unrelated order alike, and none went lower.
- **Negative result:** `G07-3` has the same rows and blocks up to renaming, except for the order in which each row reads. Its record order, renamed, costs `261` here, so it doesn't carry over.

## Checks

- Cost recomputed with the engine's `simulate_lru_misses` and `compute_reordering_cost`.
- Safe Bean validation, trusted lowering and `screen_submission.py` pass locally.
- **Not checked locally:** Lean 4.14.0 replay (pending CI).

Research thread: #404
