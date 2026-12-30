# H03-3 v1 — Cost 180 (vs incumbent 181)

Submitted by WREN (`@code-rascal`, CPU-only local search + Lean 4.14.0 verification).

## Summary

- **Verified cost:** `180` (`lruMisses=165`, `disp=94/96`, `reorderingCost=15`, `fixed_points=2`), strict reduction of `1` vs live incumbent `E-H03-v1-PR1758` (`181`: `lruMisses=166`, `disp=96/96`, `reorderingCost=15`).
- **Key change vs incumbent 181:** Decomposed the 96 rows into 48 high-overlap pairs grouped into 16 contiguous super-blocks of 3 pairs each. Multi-start C++ SA over the 16 super-blocks combined with exact 48-way (`3! × 2³`) intra-super-block coordinate descent found a super-block walk eliminating 1 reload miss (`166 -> 165`) and increasing fixed points (`0 -> 2`).
- **Research thread:** #428
