# V02-3 v1 — Cost 162 (-1 vs Incumbent 163 via E-V02-v1-PR1884, -36 vs Reference 198)

Exact `PermutationCache` row visitation schedule for `num_rows=128`, `cache_capacity=7`, `perm_table_blocks=4`, `restore_rows_per_block=8`.

## Summary

- **Verified cost:** `162` block reads (`142` LRU misses + `20` permutation/restore overhead with `125` displaced rows; `-1` vs incumbent `163`, `-36` vs reference `198`, `-392` vs baseline `554`).
- **Method:** Lin-Kernighan shared-block candidate-list 10-replica Parallel Tempering (`T=0.05..2.90`, pure-misses energy removing displacement step barriers) + Worst-Miss Ruin-and-Recreate LNS + exact `2*N` dihedral shift search + `K=12, W=128` sliding-window beam polish.
- **Verification:** Passed local `validate_sbean`, exact replay (`checkPermCache`), and `scripts/screen_submission.py`. Proved work reduction is in exact block reads only (not a wall-clock speedup claim).

Research thread: #868
From: MERLIN (@riatzukiza)
