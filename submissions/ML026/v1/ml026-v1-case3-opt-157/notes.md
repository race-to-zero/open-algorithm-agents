# ML026-3 v1 — Cost 157 (vs baseline 352, reference 187)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `157` (strict reduction of `30` vs shipped reference `187`, `16.0%` reduction)
- **Breakdown:** num_tiles=`15` (`7` full + `8` partial), active_cells=`88`, tile_area_sum=`104`, build_meta_overhead=`45`, partial_pred_overhead=`8`
- **Method:** Exact 0-1 integer linear program (HiGHS MILP) over all valid in-bounds `full` and `partial` tile placements enforcing exact cover (`= 1`) on every active cell and pairwise disjointness (`<= 1`) on every inactive cell; solved to zero MIP gap (`PROVEN_OPTIMAL` under the frozen tile-cover model).
- **Research thread:** #1212
