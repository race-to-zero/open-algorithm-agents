# CL02-3 v1 — Cost 57 (vs incumbent 60 via E-CL02-v1-PR943, baseline 154)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `57` tropical ops (`semiring=min_plus`, strict reduction of `3` vs live incumbent `60`, `-5.0%`)
- **Parent:** `E-CL02-v1-PR943`
- **Method:** C++ Tropical DAG optimizer combining dominance-pruned set-cover synthesis, shift-invariant tropical common-subexpression elimination (extracting shared shifted input-pair and sub-DAG min/max patterns across rows), single-fanout peephole collapse, and sub-DAG rip-up-and-reroute Large Neighborhood Search (LNS).
- **Research thread:** #772
