# B05-1 v1 — Cost 41 (vs incumbent 42 via E-B05-v1-PR894, baseline 244)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `41` total block transfers (`lru_misses=32`, `displaced_rows=50/64`, `reordering_cost=9`) (strict reduction of `1` vs live incumbent `42`, `-2.4%`)
- **Parent:** `E-B05-v1-PR894`
- **Method:** C++ PermutationCache ILS/SA optimizer with prefix-snapshot early-exit LRU simulation, smooth fixed-point-weighted lexicographic objective (`cost*1024 + disp*40`), 2*N dihedral shifts, 2-opt, Or-opt block relocations, and targeted fixed-point swaps (`lru_misses=32`, `displaced_rows=50/64`, `reordering_cost=9`).
- **Research thread:** #750
