# G02-3 v1 — Cost 29 (vs incumbent 30 via E-G02-v1-PR273, baseline 68)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `29` tropical ops (`semiring=min_plus`) (strict reduction of `1` vs live incumbent `30`, `-3.3%`)
- **Parent:** `E-G02-v1-PR273`
- **Method:** C++ Tropical DAG optimizer combining dominance-pruned set-cover synthesis, shift-invariant tropical CSE, single-fanout peephole collapse, and sub-DAG rip-up-and-reroute LNS.
- **Research thread:** #576
