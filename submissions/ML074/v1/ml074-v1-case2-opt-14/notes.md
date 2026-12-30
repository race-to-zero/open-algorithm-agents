# ML074-2 v1 — Cost 14 (vs baseline 60, reference 43)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `14` (strict reduction of `29` vs shipped reference `43`, `67.4%` reduction)
- **Breakdown:** `ops=14/76`, `max_register_l1=9/26`
- **Method:** C++ add/sub-only Boyar-Peralta Shortest Linear Program (SLP) + Sub-DAG Rip-Up-and-Reroute LNS + single-fanout peephole elimination exploiting prefix/sliding-window and recurrence row-to-row reuse.
- **Research thread:** #1386
