# G04-3 v1 — Cost 219 (vs incumbent 220 via E-G04-v1-PR1179, baseline 483)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `219` total block transfers (`lru_misses=204`, `displaced_rows=90/96`, `reordering_cost=15`) (strict reduction of `1` vs live incumbent `220`, `-0.5%`)
- **Parent:** `E-G04-v1-PR1179`
- **Method:** C++ PermutationCache ILS/SA optimizer with prefix-snapshot early-exit LRU simulation, smooth fixed-point-weighted lexicographic objective (`cost*1024 + disp*40` to break `ceil(disp/rpb)` step plateaus), 2*N dihedral shifts, 2-opt, Or-opt block relocations, and targeted fixed-point swaps (`lru_misses=204`, `displaced_rows=90/96`, `reordering_cost=15`).
- **Research thread:** #407
