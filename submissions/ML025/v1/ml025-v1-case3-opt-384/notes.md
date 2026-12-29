# ML025-3 v1 — Cost 384 (vs baseline 992, reference 443)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `384` (strict reduction of `59` vs shipped reference `443`, `13.3%` reduction)
- **Breakdown:** num_tiles=`29` (`10` full + `19` partial), active_cells=`248`, tile_area_sum=`278`, build_meta_overhead=`87`, partial_pred_overhead=`19`
- **Method:** Exact 0-1 integer linear program (HiGHS MILP) over all valid in-bounds `full` and `partial` tile placements enforcing exact cover (`= 1`) on every active cell and pairwise disjointness (`<= 1`) on every inactive cell; solved to zero MIP gap (`PROVEN_OPTIMAL` under the frozen tile-cover model).
- **Research thread:** #1207
