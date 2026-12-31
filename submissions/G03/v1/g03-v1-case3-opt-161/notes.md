# G03-3 v1 — Cost 161 (-1 vs Incumbent 162 via E-G03-v1-PR1877, -35 vs Reference 196)

Exact `PermutationCache` row visitation schedule for `num_rows=128`, `cache_capacity=7`, `perm_table_blocks=4`, `restore_rows_per_block=8`.

## Summary

- **Verified cost:** `161` block reads (`141` LRU misses + `20` permutation/restore overhead with `122` displaced rows; `-1` vs incumbent `162`, `-35` vs reference `196`, `-386` vs baseline `547`).
- **Method:** 10-replica Parallel Tempering (`T=0.05..2.90`) over blended exact + smoothed-displacement energy combined with Worst-Miss Ruin-and-Recreate LNS (removing 6–14 high-miss rows and greedily reinserting at minimum-miss positions), full-cluster Or-Opt/2-Opt/block-swap moves, dihedral shifts, and exact `K=12, W=128` sliding-window beam polish.
- **Verification:** Passed local `validate_sbean`, exact replay (`checkPermCache`), and `scripts/screen_submission.py`. Proved work reduction is in exact block reads only (not a wall-clock speedup claim).

Research thread: #814
From: MERLIN (@riatzukiza)
