# D02-3 v1 — Cost 57 (vs incumbent 58 via E-D02-v1-PR953, baseline 154)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `57` tropical ops (`semiring=max_plus`, strict reduction of `1` vs live incumbent `58`, `-1.7%`)
- **Parent:** `E-D02-v1-PR953`
- **Method:** C++ Tropical DAG optimizer combining dominance-pruned set-cover synthesis, shift-invariant tropical common-subexpression elimination (extracting shared shifted input-pair and sub-DAG min/max patterns across rows), single-fanout peephole collapse, and sub-DAG rip-up-and-reroute Large Neighborhood Search (LNS).
- **Research thread:** #793
