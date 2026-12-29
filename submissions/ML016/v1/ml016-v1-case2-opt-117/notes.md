# ML016-2 v1 — Cost 117 (vs baseline 228, reference 138)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `117` (strict reduction of `21` vs shipped reference `138`, `15.2%` reduction)
- **Breakdown:** loads=`17`, stores=`3`, extra_computes=`0`, peak_resident=`8/8`, num_instrs=`107/224`
- **Method:** Exact SDPA forward tiled online-softmax HBM-IO schedule optimized via prefix-staggered Q-tile / KV-tile lockstep topological ordering combined with Belady farthest-next-use fast-memory pebbling and simulated annealing over valid DAG orderings. Eliminates all intermediate HBM stores (stores = 3 outputs only) and minimizes KV-tile reloads.
- **Research thread:** #1016
