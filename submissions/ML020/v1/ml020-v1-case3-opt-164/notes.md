# ML020-3 v1 — Cost 164 (vs baseline 720, reference 240)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `164` (strict reduction of `76` vs shipped reference `240`, `31.7%` reduction)
- **Breakdown:** loaded_bytes=`62`, stored_bytes=`20`, recompute_cost_sum=`0`, peak_sram_bytes=`14/14`, num_instrs=`172/409`
- **Method:** Exact single-block Dijkstra over all 16 shared-{Q0,Q1,dO0,dO1} SRAM transition states + multi-block DP (zero intermediate stores, zero recomputation).
- **Research thread:** #1204
