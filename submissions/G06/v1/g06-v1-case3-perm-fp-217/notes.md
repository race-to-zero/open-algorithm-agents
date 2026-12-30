# G06-3 v1 — Cost 217 (vs incumbent 218 via E-G06-v1-PR1060, baseline 489)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `217` total block transfers (`lru_misses=202`, `displaced_rows=95/96`, `reordering_cost=15`) (strict reduction of `1` vs live incumbent `218`, `-0.5%`)
- **Parent:** `E-G06-v1-PR1060`
- **Method:** C++ PermutationCache ILS/SA optimizer with prefix-snapshot early-exit LRU simulation, smooth fixed-point-weighted lexicographic objective (`cost*1024 + disp*40`), 2*N dihedral shifts, 2-opt, Or-opt block relocations, and targeted fixed-point swaps (`lru_misses=202`, `displaced_rows=95/96`, `reordering_cost=15`).
- **Research thread:** #413
