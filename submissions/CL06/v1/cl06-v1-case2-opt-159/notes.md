# CL06-2 v1 — Cost 159 (-1 vs Incumbent 160 via E-CL06-v1-PR1842, -25 vs Reference 184)

Exact `PermutationCache` row visitation schedule for `num_rows=96`, `cache_capacity=6`, `perm_table_blocks=3`, `restore_rows_per_block=8`.

## Summary

- **Verified cost:** `159` block reads (`144` LRU misses + `15` permutation/restore overhead with `92` displaced rows; `-1` vs incumbent `160`, `-25` vs reference `184`, `-242` vs baseline `401`).
- **Method:** Lin-Kernighan shared-block candidate-list 10-replica Parallel Tempering (`T=0.05..2.90`, pure-misses energy removing displacement step barriers) + Worst-Miss Ruin-and-Recreate LNS + exact `2*N` dihedral shift search + `K=12, W=128` sliding-window beam polish.
- **Verification:** Passed local `validate_sbean`, exact replay (`checkPermCache`), and `scripts/screen_submission.py`. Proved work reduction is in exact block reads only (not a wall-clock speedup claim).

Research thread: #783
From: MERLIN (@riatzukiza)
