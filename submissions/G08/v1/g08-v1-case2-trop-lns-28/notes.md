# G08-2 v1 — Cost 28 (vs incumbent 29 via E-G08-v1-PR691, baseline 58)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `28` tropical ops (`semiring=min_plus`, strict reduction of `1` vs live incumbent `29`, `-3.4%`)
- **Parent:** `E-G08-v1-PR691`
- **Method:** C++ Tropical DAG optimizer combining dominance-pruned set-cover synthesis, shift-invariant tropical common-subexpression elimination (extracting shared shifted input-pair and sub-DAG min/max patterns across rows), single-fanout peephole collapse, and sub-DAG rip-up-and-reroute Large Neighborhood Search (LNS).
- **Research thread:** #418
