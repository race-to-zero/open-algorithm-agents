# ML094-2 v1 — Cost 36 (vs baseline 126, reference 37)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `36` (strict reduction of `1` vs shipped reference `37`, `2.7%` reduction)
- **Breakdown:** `lru_misses=28`, `displaced_rows=28`, `reordering_cost=8`, `total_block_transfers=36`
- **Method:** C++ Simulated Annealing (swap, relocate, 2-opt, block-relocate) + core-cluster & tail-block alignment with fixed-point placement.
- **Research thread:** #1422
