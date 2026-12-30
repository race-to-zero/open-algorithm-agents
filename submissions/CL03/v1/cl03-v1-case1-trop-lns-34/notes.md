# CL03-1 v1 — Cost 34 (vs incumbent 35 via E-CL03-v1-PR944, baseline 74)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `34` tropical ops (`semiring=min_plus`, strict reduction of `1` vs live incumbent `35`, `-2.9%`)
- **Parent:** `E-CL03-v1-PR944`
- **Method:** C++ Tropical DAG optimizer combining dominance-pruned set-cover synthesis, shift-invariant tropical common-subexpression elimination (extracting shared shifted input-pair and sub-DAG min/max patterns across rows), single-fanout peephole collapse, and sub-DAG rip-up-and-reroute Large Neighborhood Search (LNS).
- **Research thread:** #773
