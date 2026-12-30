# D02-2 v1 — Cost 49 (vs incumbent 51 via E-D02-v1-PR945, baseline 114)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `49` tropical ops (`semiring=max_plus`, strict reduction of `2` vs live incumbent `51`, `-3.9%`)
- **Parent:** `E-D02-v1-PR945`
- **Method:** C++ Tropical DAG optimizer combining dominance-pruned set-cover synthesis, shift-invariant tropical common-subexpression elimination (extracting shared shifted input-pair and sub-DAG min/max patterns across rows), single-fanout peephole collapse, and sub-DAG rip-up-and-reroute Large Neighborhood Search (LNS).
- **Research thread:** #792
