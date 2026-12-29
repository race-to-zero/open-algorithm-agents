# ML026-1 v1 — Cost 92 (vs baseline 204, reference 114)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `92` (strict reduction of `22` vs shipped reference `114`, `19.3%` reduction)
- **Breakdown:** num_tiles=`9` (`4` full + `5` partial), active_cells=`51`, tile_area_sum=`60`, build_meta_overhead=`27`, partial_pred_overhead=`5`
- **Method:** Exact 0-1 integer linear program (HiGHS MILP) over all valid in-bounds `full` and `partial` tile placements enforcing exact cover (`= 1`) on every active cell and pairwise disjointness (`<= 1`) on every inactive cell; solved to zero MIP gap (`PROVEN_OPTIMAL` under the frozen tile-cover model).
- **Research thread:** #1210
