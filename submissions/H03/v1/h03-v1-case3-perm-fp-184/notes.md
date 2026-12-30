# H03-3 v1 — Cost 184 (vs incumbent 185 via E-H03-v1-PR1309, baseline 492)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `184` total block transfers (`lru_misses=169`, `displaced_rows=94/96`, `reordering_cost=15`) (strict reduction of `1` vs live incumbent `185`, `-0.5%`)
- **Parent:** `E-H03-v1-PR1309`
- **Method:** C++ PermutationCache ILS/SA optimizer with prefix-snapshot early-exit LRU simulation, smooth fixed-point-weighted lexicographic objective (`cost*1024 + disp*40` to break `ceil(disp/rpb)` step plateaus), 2*N dihedral shifts, 2-opt, Or-opt block relocations, and targeted fixed-point swaps (`lru_misses=169`, `displaced_rows=94/96`, `reordering_cost=15`).
- **Research thread:** #428
