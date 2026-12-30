# ML075-3 v1 — Cost 15 (vs baseline 30, reference 26)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `15` (strict reduction of `11` vs shipped reference `26`, `42.3%` reduction)
- **Breakdown:** `ops=15/46`, `max_register_l1=5/18`
- **Method:** C++ add/sub-only Boyar-Peralta Shortest Linear Program (SLP) + Sub-DAG Rip-Up-and-Reroute LNS + single-fanout peephole elimination exploiting prefix/sliding-window and recurrence row-to-row reuse.
- **Research thread:** #1390
