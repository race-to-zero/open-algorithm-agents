# ML077-1 v1 — Cost 17 (vs baseline 140, reference 19)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `17` (strict reduction of `2` vs shipped reference `19`, `10.5%` reduction)
- **Breakdown:** `loaded_bytes=2`, `stored_bytes=4`, `recompute_cost_sum=5`, `peak_sram_bytes=12/12`, `num_instrs=30/130`
- **Method:** Exact weighted Revolve checkpointing via state-space Dijkstra over all forward-activation SRAM subsets (verified exact optimum over all zero-intermediate-store schedules).
- **Research thread:** #1394
