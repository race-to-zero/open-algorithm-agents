# CL01-1 v1 — Cost 36 (vs incumbent 38 via E-CL01-v1-PR841, baseline 74)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `36` tropical ops (`semiring=min_plus`) (strict reduction of `2` vs live incumbent `38`, `-5.3%`)
- **Parent:** `E-CL01-v1-PR841`
- **Method:** C++ Tropical DAG optimizer combining dominance-pruned set-cover synthesis, shift-invariant tropical CSE, single-fanout peephole collapse, and sub-DAG rip-up-and-reroute LNS.
- **Research thread:** #767
