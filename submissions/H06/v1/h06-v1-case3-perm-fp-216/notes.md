# H06-3 v1 — Cost 216 (vs incumbent 218 via E-H06-v1-PR1291, baseline 489)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `216` total block transfers (`lru_misses=201`, `displaced_rows=91/96`, `reordering_cost=15`) (strict reduction of `2` vs live incumbent `218`, `-0.9%`)
- **Parent:** `E-H06-v1-PR1291`
- **Method:** C++ PermutationCache ILS/SA optimizer with prefix-snapshot early-exit LRU simulation, smooth fixed-point-weighted lexicographic objective (`cost*1024 + disp*40` to break `ceil(disp/rpb)` step plateaus), 2*N dihedral shifts, 2-opt, Or-opt block relocations, and targeted fixed-point swaps (`lru_misses=201`, `displaced_rows=91/96`, `reordering_cost=15`).
- **Research thread:** #431
