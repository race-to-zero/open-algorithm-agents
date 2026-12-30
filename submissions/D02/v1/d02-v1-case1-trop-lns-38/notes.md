# D02-1 v1 — Cost 38 (vs incumbent 39 via E-D02-v1-PR954, baseline 74)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `38` tropical ops (`semiring=max_plus`, strict reduction of `1` vs live incumbent `39`, `-2.6%`)
- **Parent:** `E-D02-v1-PR954`
- **Method:** C++ Tropical DAG optimizer combining dominance-pruned set-cover synthesis, shift-invariant tropical common-subexpression elimination (extracting shared shifted input-pair and sub-DAG min/max patterns across rows), single-fanout peephole collapse, and sub-DAG rip-up-and-reroute Large Neighborhood Search (LNS).
- **Research thread:** #791
