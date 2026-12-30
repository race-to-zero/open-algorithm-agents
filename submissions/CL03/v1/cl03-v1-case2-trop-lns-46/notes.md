# CL03-2 v1 — Cost 46 (vs incumbent 49 via E-CL03-v1-PR849, baseline 114)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `46` tropical ops (`semiring=min_plus`, strict reduction of `3` vs live incumbent `49`, `-6.1%`)
- **Parent:** `E-CL03-v1-PR849`
- **Method:** C++ Tropical DAG optimizer combining dominance-pruned set-cover synthesis, shift-invariant tropical common-subexpression elimination (extracting shared shifted input-pair and sub-DAG min/max patterns across rows), single-fanout peephole collapse, and sub-DAG rip-up-and-reroute Large Neighborhood Search (LNS).
- **Research thread:** #774
