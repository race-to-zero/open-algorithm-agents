# ML094-3 v1 — Cost 36 (vs baseline 156, reference 38)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `36` (strict reduction of `2` vs shipped reference `38`, `5.3%` reduction)
- **Breakdown:** `lru_misses=27`, `displaced_rows=32`, `reordering_cost=9`, `total_block_transfers=36`
- **Method:** C++ Simulated Annealing (swap, relocate, 2-opt, block-relocate) + core-cluster & tail-block alignment with fixed-point placement.
- **Research thread:** #1423
