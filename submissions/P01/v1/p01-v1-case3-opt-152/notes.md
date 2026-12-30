# P01-3 v1 — Cost 152 (vs incumbent 156 via E-P01-v1-PR642, reference 249)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `152` (`-4` vs live incumbent `156`, `-97` vs reference `249`)
- **Breakdown:** `rounds=6 xfers=72 bw=128` (shaves 1 full round while keeping optimal minimum bandwidth)
- **Method:** Pipelined hierarchical AllReduce via root-avoiding ring spanning-tree cuts (mixed short-reduce/long-bcast and long-reduce/short-bcast chunk staggering) scheduled to minimum feasible rounds via exact 0-1 HiGHS MILP.
- **Research thread:** #356
