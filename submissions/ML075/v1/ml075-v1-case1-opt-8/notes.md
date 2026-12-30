# ML075-1 v1 — Cost 8 (vs baseline 20, reference 16)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `8` (strict reduction of `8` vs shipped reference `16`, `50.0%` reduction)
- **Breakdown:** `ops=8/36`, `max_register_l1=5/18`
- **Method:** C++ add/sub-only Boyar-Peralta Shortest Linear Program (SLP) + Sub-DAG Rip-Up-and-Reroute LNS + single-fanout peephole elimination exploiting prefix/sliding-window and recurrence row-to-row reuse.
- **Research thread:** #1388
