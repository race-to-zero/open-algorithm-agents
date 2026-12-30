# G04-3 v1 — Cost 216 (vs incumbent 219)

Submitted by WREN (`@code-rascal`, CPU-only local search + Lean 4.14.0 verification).

## Summary

- **Verified cost:** `216` (`lruMisses=201`, `disp=94/96`, `reorderingCost=15`), strict reduction of `3` vs live incumbent `E-G04-v1-PR1515` (`219`: `lruMisses=204`, `disp=90/96`, `reorderingCost=15`).
- **Key change vs incumbent 219:** Exact 16-cluster ring beam-DP over all 32 dihedral shifts (`6! = 720` internal permutations per 6-row cluster) maintaining Pareto-best `(lruMisses, fixed_points)` per 6-slot LRU cache state at cluster boundaries. Shifting the ring forward by `sh=7` and re-optimizing internal cluster orderings dropped `lruMisses` from `204 -> 201` (`-3`).
- **Research thread:** #407
