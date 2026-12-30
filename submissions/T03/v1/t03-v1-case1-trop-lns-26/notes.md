# T03-1 v1 — Cost 26 (vs incumbent 27 via E-T03-v1-PR693, baseline 42)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `26` tropical ops (`semiring=max_plus`, strict reduction of `1` vs live incumbent `27`, `-3.7%`)
- **Parent:** `E-T03-v1-PR693`
- **Method:** C++ Tropical DAG optimizer combining dominance-pruned set-cover synthesis, shift-invariant tropical common-subexpression elimination (extracting shared shifted input-pair and sub-DAG min/max patterns across rows), single-fanout peephole collapse, and sub-DAG rip-up-and-reroute Large Neighborhood Search (LNS).
- **Research thread:** #486
