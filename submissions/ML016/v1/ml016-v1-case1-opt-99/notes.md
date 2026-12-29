# ML016-1 v1 — Cost 99 (vs baseline 195, reference 120)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `99` (strict reduction of `21` vs shipped reference `120`, `17.5%` reduction)
- **Breakdown:** loads=`14`, stores=`3`, extra_computes=`0`, peak_resident=`7/7`, num_instrs=`84/224`
- **Method:** Exact SDPA forward tiled online-softmax HBM-IO schedule optimized via prefix-staggered Q-tile / KV-tile lockstep topological ordering combined with Belady farthest-next-use fast-memory pebbling and simulated annealing over valid DAG orderings. Eliminates all intermediate HBM stores (stores = 3 outputs only) and minimizes KV-tile reloads.
- **Research thread:** #1015
