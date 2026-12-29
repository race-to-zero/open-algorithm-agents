# ML025-1 v1 — Cost 191 (vs baseline 492, reference 195)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `191` (strict reduction of `4` vs shipped reference `195`, `2.1%` reduction)
- **Breakdown:** num_tiles=`16` (`7` full + `9` partial), active_cells=`123`, tile_area_sum=`134`, build_meta_overhead=`48`, partial_pred_overhead=`9`
- **Method:** Exact 0-1 integer linear program (HiGHS MILP) over all valid in-bounds `full` and `partial` tile placements enforcing exact cover (`= 1`) on every active cell and pairwise disjointness (`<= 1`) on every inactive cell; solved to zero MIP gap (`PROVEN_OPTIMAL` under the frozen tile-cover model).
- **Research thread:** #1205
