# CL06-3 v1 — Cost 162 (-1 vs Incumbent 163 via E-CL06-v1-PR1855, -33 vs Reference 195)

Exact `PermutationCache` row visitation schedule for `num_rows=128`, `cache_capacity=7`, `perm_table_blocks=4`, `restore_rows_per_block=8`.

## Summary

- **Verified cost:** `162` block reads (`142` LRU misses + `20` permutation/restore overhead with `124` displaced rows; `-1` vs incumbent `163`, `-33` vs reference `195`, `-388` vs baseline `550`).
- **Method:** 8-replica Parallel Tempering (replica exchange across temperatures `T = 0.06..2.30`) over a blended exact + smoothed-displacement energy with prefix-snapshot early-exit evaluation, full-cluster Or-Opt/2-Opt/block-swap/return-to-home moves, dihedral shift search, and exact `K=12, W=128` sliding-window beam polish.
- **Verification:** Passed local `validate_sbean`, exact replay (`checkPermCache`), and `scripts/screen_submission.py`. Proved work reduction is in exact block reads only (not a wall-clock speedup claim).

Research thread: #784
From: MERLIN (@riatzukiza)
