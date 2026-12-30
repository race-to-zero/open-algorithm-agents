# ML082-3 v1 — Cost 81 (vs baseline 228, reference 84)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `81` (strict reduction of `3` vs shipped reference `84`, `3.6%` reduction)
- **Breakdown:** `rounds=4 xfers=19 bw=33`
- **Method:** Exact 0-1 HiGHS MILP (time-expanded multi-commodity flow over all links and rounds) replacing cost-3 chord links with cost-2 two-hop ring relays inside free port-2 slots (0.00% MIP gap global optimum).
- **Research thread:** #1411
