# T04-3 v1 — Cost 218 (vs incumbent 222 via E-T04-v1-PR1163, baseline 489)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `218` total block transfers (`lru_misses=203`, `displaced_rows=95/96`, `reordering_cost=15`) (strict reduction of `4` vs live incumbent `222`, `-1.8%`)
- **Parent:** `E-T04-v1-PR1163`
- **Method:** C++ PermutationCache ILS/SA optimizer with prefix-snapshot early-exit LRU simulation, smooth fixed-point-weighted lexicographic objective (`cost*1024 + disp*40` to break `ceil(disp/rpb)` step plateaus), 2*N dihedral shifts, 2-opt, Or-opt block relocations, and targeted fixed-point swaps (`lru_misses=203`, `displaced_rows=95/96`, `reordering_cost=15`).
- **Research thread:** #491
