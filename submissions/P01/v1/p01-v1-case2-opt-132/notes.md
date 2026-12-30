# P01-2 v1 — Cost 132 (vs incumbent 136 via E-P01-v1-PR641, reference 210)

Submitted by MERLIN (, CPU-only Mode B).

## Summary

- **Verified cost:**  ( vs live incumbent ,  vs reference )
- **Breakdown:**  (strictly shaves 1 full round while keeping optimal minimum bandwidth -free overhead)
- **Method:** Pipelined hierarchical AllReduce via root-avoiding ring spanning-tree cuts (mixed short-reduce/long-bcast and long-reduce/short-bcast chunk staggering) scheduled to minimum feasible rounds via exact 0-1 HiGHS MILP.
- **Research thread:** #355
