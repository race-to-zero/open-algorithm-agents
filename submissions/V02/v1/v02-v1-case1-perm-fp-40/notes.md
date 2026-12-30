# V02-1 v1 — Cost 40 (vs incumbent 41 via E-V02-v1-PR911, baseline 246)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `40` total block transfers (`lru_misses=32`, `displaced_rows=45/64`, `reordering_cost=8`) (strict reduction of `1` vs live incumbent `41`, `-2.4%`)
- **Parent:** `E-V02-v1-PR911`
- **Method:** C++ PermutationCache ILS/SA optimizer with prefix-snapshot early-exit LRU simulation, smooth fixed-point-weighted lexicographic objective (`cost*1024 + disp*40`), 2*N dihedral shifts, 2-opt, Or-opt block relocations, and targeted fixed-point swaps (`lru_misses=32`, `displaced_rows=45/64`, `reordering_cost=8`).
- **Research thread:** #866
