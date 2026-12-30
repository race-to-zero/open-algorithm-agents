# ML074-1 v1 — Cost 12 (vs baseline 39, reference 28)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `12` (strict reduction of `16` vs shipped reference `28`, `57.1%` reduction)
- **Breakdown:** `ops=12/55`, `max_register_l1=7/22`
- **Method:** C++ add/sub-only Boyar-Peralta Shortest Linear Program (SLP) + Sub-DAG Rip-Up-and-Reroute LNS + single-fanout peephole elimination exploiting prefix/sliding-window and recurrence row-to-row reuse.
- **Research thread:** #1385
