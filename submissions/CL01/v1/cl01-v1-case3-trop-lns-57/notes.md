# CL01-3 v1 — Cost 57 (vs incumbent 61 via E-CL01-v1-PR940, baseline 154)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `57` tropical ops (`semiring=min_plus`) (strict reduction of `4` vs live incumbent `61`, `-6.6%`)
- **Parent:** `E-CL01-v1-PR940`
- **Method:** C++ Tropical DAG optimizer combining dominance-pruned set-cover synthesis, shift-invariant tropical CSE, single-fanout peephole collapse, and sub-DAG rip-up-and-reroute LNS.
- **Research thread:** #769
