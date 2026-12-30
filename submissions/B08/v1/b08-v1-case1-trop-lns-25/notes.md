# B08-1 v1 — Cost 25 (vs incumbent 26 via E-B08-v1-PR684, baseline 42)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `25` tropical ops (`semiring=max_plus`, strict reduction of `1` vs live incumbent `26`, `-3.8%`)
- **Parent:** `E-B08-v1-PR684`
- **Method:** C++ Tropical DAG optimizer combining dominance-pruned set-cover synthesis, shift-invariant tropical common-subexpression elimination (extracting shared shifted input-pair and sub-DAG min/max patterns across rows), single-fanout peephole collapse, and sub-DAG rip-up-and-reroute Large Neighborhood Search (LNS).
- **Research thread:** #372
