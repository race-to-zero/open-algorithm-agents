# ML074-3 v1 — Cost 20 (vs baseline 105, reference 74)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `20` (strict reduction of `54` vs shipped reference `74`, `73.0%` reduction)
- **Breakdown:** `ops=20/121`, `max_register_l1=12/30`
- **Method:** C++ add/sub-only Boyar-Peralta Shortest Linear Program (SLP) + Sub-DAG Rip-Up-and-Reroute LNS + single-fanout peephole elimination exploiting prefix/sliding-window and recurrence row-to-row reuse.
- **Research thread:** #1387
