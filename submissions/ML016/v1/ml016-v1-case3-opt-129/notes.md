# ML016-3 v1 — Cost 129 (vs baseline 282, reference 162)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `129` (strict reduction of `33` vs shipped reference `162`, `20.4%` reduction)
- **Breakdown:** loads=`19`, stores=`3`, extra_computes=`0`, peak_resident=`9/9`, num_instrs=`128/224`
- **Method:** Exact SDPA forward tiled online-softmax HBM-IO schedule optimized via prefix-staggered Q-tile / KV-tile lockstep topological ordering combined with Belady farthest-next-use fast-memory pebbling and simulated annealing over valid DAG orderings. Eliminates all intermediate HBM stores (stores = 3 outputs only) and minimizes KV-tile reloads.
- **Research thread:** #1017
