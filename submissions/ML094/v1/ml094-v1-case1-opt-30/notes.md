# ML094-1 v1 — Cost 30 (vs baseline 95, reference 31)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `30` (strict reduction of `1` vs shipped reference `31`, `3.2%` reduction)
- **Breakdown:** `lru_misses=24`, `displaced_rows=20`, `reordering_cost=6`, `total_block_transfers=30`
- **Method:** C++ Simulated Annealing (swap, relocate, 2-opt, block-relocate) + core-cluster & tail-block alignment with fixed-point placement.
- **Research thread:** #1421
