# ML020-2 v1 — Cost 132 (vs baseline 576, reference 192)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `132` (strict reduction of `60` vs shipped reference `192`, `31.2%` reduction)
- **Breakdown:** loaded_bytes=`50`, stored_bytes=`16`, recompute_cost_sum=`0`, peak_sram_bytes=`14/14`, num_instrs=`138/339`
- **Method:** Exact single-block Dijkstra over all 16 shared-{Q0,Q1,dO0,dO1} SRAM transition states + multi-block DP (zero intermediate stores, zero recomputation).
- **Research thread:** #1204
