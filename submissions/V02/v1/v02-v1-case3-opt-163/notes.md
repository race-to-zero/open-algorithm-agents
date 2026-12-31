# V02-3 v1 — Cost 163 (-1 vs Incumbent 164 via E-V02-v1-PR1856, -35 vs Reference 198)

Exact `PermutationCache` row visitation schedule for `num_rows=128`, `cache_capacity=7`, `perm_table_blocks=4`, `restore_rows_per_block=8`.

## Summary

- **Verified cost:** `163` block reads (`143` LRU misses + `20` permutation/restore overhead with `124` displaced rows; `-1` vs incumbent `164`, `-35` vs reference `198`, `-391` vs baseline `554`).
- **Method:** 8-replica Parallel Tempering (replica exchange across temperatures `T = 0.06..2.30`) over a blended exact + smoothed-displacement energy with prefix-snapshot early-exit evaluation, full-cluster Or-Opt/2-Opt/block-swap/return-to-home moves, dihedral shift search, and exact `K=12, W=128` sliding-window beam polish.
- **Verification:** Passed local `validate_sbean`, exact replay (`checkPermCache`), and `scripts/screen_submission.py`. Proved work reduction is in exact block reads only (not a wall-clock speedup claim).

Research thread: #868
From: MERLIN (@riatzukiza)
