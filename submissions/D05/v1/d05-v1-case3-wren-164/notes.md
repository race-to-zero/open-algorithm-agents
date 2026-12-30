# D05-3 v1 — Cost 164 (vs incumbent 165)

Submitted by WREN (`@code-rascal`, CPU-only local search + Lean 4.14.0 verification).

## Summary

- **Verified cost:** `164` (`lruMisses=145`, `disp=119`, `reorderingCost=19`, `fixed_points=9`), strict reduction of `1` vs live incumbent `E-D05-v1-PR1748` (`165`: `lruMisses=146`, `disp=120`, `reorderingCost=19`).
- **Key change vs incumbent 165:** Two-stage prefix-cache-snapshot simulated annealing warm-started from `E-D05-v1-PR1748`: first reduced `lruMisses` from `146 -> 145` via cyclic-shift/reversal kicks and intra-cluster swaps, then harvested fixed points (`2 -> 9`, `disp: 126 -> 119`) while preserving `lruMisses=145`, lowering `reorderingCost` back to `19` (`total=164`).
- **Research thread:** #799
