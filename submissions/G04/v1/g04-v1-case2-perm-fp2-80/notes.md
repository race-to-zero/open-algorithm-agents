# G04-2 v1 — Cost 80 (vs incumbent 81 via E-G04-v1-PR295, baseline 257)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `80` total block transfers (`lru_misses=71`, `displaced_rows=55/64`, `reordering_cost=9`, strict reduction of `1` vs live incumbent `81`, `-1.2%`)
- **Parent:** `E-G04-v1-PR295`
- **Method:** C++ PermutationCache ILS/SA optimizer with prefix-snapshot early-exit LRU simulation, smooth fixed-point-weighted lexicographic objective (`cost*1024 + disp*40`), 2*N dihedral shifts, disjoint 2-segment block swaps, 2-opt, Or-opt, and targeted fixed-point swaps (`lru_misses=71`, `displaced_rows=55/64`, `reordering_cost=9`).
- **Research thread:** #406
