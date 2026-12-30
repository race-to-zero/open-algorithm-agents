# ML075-2 v1 — Cost 15 (vs baseline 30, reference 24)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `15` (strict reduction of `9` vs shipped reference `24`, `37.5%` reduction)
- **Breakdown:** `ops=15/46`, `max_register_l1=6/20`
- **Method:** C++ add/sub-only Boyar-Peralta Shortest Linear Program (SLP) + Sub-DAG Rip-Up-and-Reroute LNS + single-fanout peephole elimination exploiting prefix/sliding-window and recurrence row-to-row reuse.
- **Research thread:** #1389
