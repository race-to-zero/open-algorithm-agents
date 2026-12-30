# G06-1 v1 — Cost 44 (vs incumbent 45 via E-G06-v1-PR297, baseline 126)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `44` total block transfers (`lru_misses=40`, `displaced_rows=24/32`, `reordering_cost=4`) (strict reduction of `1` vs live incumbent `45`, `-2.2%`)
- **Parent:** `E-G06-v1-PR297`
- **Method:** C++ PermutationCache ILS/SA optimizer with prefix-snapshot early-exit LRU simulation, smooth fixed-point-weighted lexicographic objective (`cost*1024 + disp*40` to break `ceil(disp/rpb)` step plateaus), 2*N dihedral shifts, 2-opt, Or-opt block relocations, and targeted fixed-point swaps (`lru_misses=40`, `displaced_rows=24/32`, `reordering_cost=4`).
- **Research thread:** #411
