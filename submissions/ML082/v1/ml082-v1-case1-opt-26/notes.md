# ML082-1 v1 — Cost 26 (vs baseline 76, reference 28)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `26` (strict reduction of `2` vs shipped reference `28`, `7.1%` reduction)
- **Breakdown:** `rounds=2 xfers=10 bw=10`
- **Method:** Exact 0-1 HiGHS MILP (time-expanded multi-commodity flow over all links and rounds) replacing cost-3 chord links with cost-2 two-hop ring relays inside free port-2 slots (0.00% MIP gap global optimum).
- **Research thread:** #1409
