# ML077-2 v1 — Cost 25 (vs baseline 212, reference 29)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `25` (strict reduction of `4` vs shipped reference `29`, `13.8%` reduction)
- **Breakdown:** `loaded_bytes=4`, `stored_bytes=4`, `recompute_cost_sum=9`, `peak_sram_bytes=12/13`, `num_instrs=48/166`
- **Method:** Exact weighted Revolve checkpointing via state-space Dijkstra over all forward-activation SRAM subsets (verified exact optimum over all zero-intermediate-store schedules).
- **Research thread:** #1395
