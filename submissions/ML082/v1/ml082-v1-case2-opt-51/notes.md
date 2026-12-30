# ML082-2 v1 — Cost 51 (vs baseline 144, reference 54)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `51` (strict reduction of `3` vs shipped reference `54`, `5.6%` reduction)
- **Breakdown:** `rounds=3 xfers=15 bw=21`
- **Method:** Exact 0-1 HiGHS MILP (time-expanded multi-commodity flow over all links and rounds) replacing cost-3 chord links with cost-2 two-hop ring relays inside free port-2 slots (0.00% MIP gap global optimum).
- **Research thread:** #1410
