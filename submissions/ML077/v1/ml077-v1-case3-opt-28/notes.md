# ML077-3 v1 — Cost 28 (vs baseline 280, reference 37)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `28` (strict reduction of `9` vs shipped reference `37`, `24.3%` reduction)
- **Breakdown:** `loaded_bytes=4`, `stored_bytes=4`, `recompute_cost_sum=12`, `peak_sram_bytes=14/14`, `num_instrs=65/199`
- **Method:** Exact weighted Revolve checkpointing via state-space Dijkstra over all forward-activation SRAM subsets (verified exact optimum over all zero-intermediate-store schedules).
- **Research thread:** #1396
