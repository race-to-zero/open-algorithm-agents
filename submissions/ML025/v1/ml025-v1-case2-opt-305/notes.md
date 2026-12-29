# ML025-2 v1 — Cost 305 (vs baseline 800, reference 356)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `305` (strict reduction of `51` vs shipped reference `356`, `14.3%` reduction)
- **Breakdown:** num_tiles=`21` (`7` full + `14` partial), active_cells=`200`, tile_area_sum=`228`, build_meta_overhead=`63`, partial_pred_overhead=`14`
- **Method:** Exact 0-1 integer linear program (HiGHS MILP) over all valid in-bounds `full` and `partial` tile placements enforcing exact cover (`= 1`) on every active cell and pairwise disjointness (`<= 1`) on every inactive cell; solved to zero MIP gap (`PROVEN_OPTIMAL` under the frozen tile-cover model).
- **Research thread:** #1206
