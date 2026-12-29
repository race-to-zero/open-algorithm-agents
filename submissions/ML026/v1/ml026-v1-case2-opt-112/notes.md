# ML026-2 v1 — Cost 112 (vs baseline 244, reference 145)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `112` (strict reduction of `33` vs shipped reference `145`, `22.8%` reduction)
- **Breakdown:** num_tiles=`9` (`2` full + `7` partial), active_cells=`61`, tile_area_sum=`78`, build_meta_overhead=`27`, partial_pred_overhead=`7`
- **Method:** Exact 0-1 integer linear program (HiGHS MILP) over all valid in-bounds `full` and `partial` tile placements enforcing exact cover (`= 1`) on every active cell and pairwise disjointness (`<= 1`) on every inactive cell; solved to zero MIP gap (`PROVEN_OPTIMAL` under the frozen tile-cover model).
- **Research thread:** #1211
