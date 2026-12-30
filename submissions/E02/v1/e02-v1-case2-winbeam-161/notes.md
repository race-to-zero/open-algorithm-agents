# E02-2 v1 — Cost 161 (vs incumbent 163 via E-E02-v1-PR989, reference 187)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `161` total block reads (`-2` vs live incumbent `163`, `-26` vs reference `187`)
- **Breakdown:** `misses=None`, `displaced_rows=94`, `restore_blocks=None`
- **Method:** C++ `perm_solver_winbeam` combining prefix-snapshot early-exit LRU simulation, **sliding-window exact/beam reordering (`K=10..12, W=96..128`)** over contiguous row clusters with `(subset_mask, LRU_cache)` deduplication and exact tail re-sync, forward+reversed block relocations (3-opt), and double-bridge ILS.
- **Research thread:** #807
