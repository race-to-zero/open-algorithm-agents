# L04-2 v1 — Cost 75 (vs incumbent 76 via E-L04-v1-PR316, baseline 256)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `75` total block transfers (`lru_misses=66`, `displaced_rows=56/64`, `reordering_cost=9`) (strict reduction of `1` vs live incumbent `76`, `-1.3%`)
- **Parent:** `E-L04-v1-PR316`
- **Method:** C++ PermutationCache ILS/SA optimizer with prefix-snapshot early-exit LRU simulation, smooth fixed-point-weighted lexicographic objective (`cost*1024 + disp*40`), 2*N dihedral shifts, 2-opt, Or-opt block relocations, and targeted fixed-point swaps (`lru_misses=66`, `displaced_rows=56/64`, `reordering_cost=9`).
- **Research thread:** #457
