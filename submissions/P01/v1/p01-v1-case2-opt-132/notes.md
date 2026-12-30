# P01-2 v1 — Cost 132 (vs incumbent 136 via E-P01-v1-PR641, reference 210)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `132` (`-4` vs live incumbent `136`, `-78` vs reference `210`)
- **Breakdown:** `rounds=5 xfers=56 bw=112` (shaves 1 full round while keeping optimal minimum bandwidth)
- **Method:** Pipelined hierarchical AllReduce via root-avoiding ring spanning-tree cuts (mixed short-reduce/long-bcast and long-reduce/short-bcast chunk staggering) scheduled to minimum feasible rounds via exact 0-1 HiGHS MILP.
- **Research thread:** #355
