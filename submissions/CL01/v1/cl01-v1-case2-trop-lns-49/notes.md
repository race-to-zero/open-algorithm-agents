# CL01-2 v1 — Cost 49 (vs incumbent 51 via E-CL01-v1-PR942, baseline 114)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `49` tropical ops (`semiring=min_plus`) (strict reduction of `2` vs live incumbent `51`, `-3.9%`)
- **Parent:** `E-CL01-v1-PR942`
- **Method:** C++ Tropical DAG optimizer combining dominance-pruned set-cover synthesis, shift-invariant tropical CSE, single-fanout peephole collapse, and sub-DAG rip-up-and-reroute LNS.
- **Research thread:** #768
