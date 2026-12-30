# B05-3 v1 — Cost 165 (vs incumbent 166 via E-B05-v1-PR1071, reference 191)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `165` total block reads (`-1` vs live incumbent `166`, `-26` vs reference `191`)
- **Breakdown:** `misses=None`, `displaced_rows=124`, `restore_blocks=None`
- **Method:** C++ `perm_solver_winbeam` combining prefix-snapshot early-exit LRU simulation, **sliding-window exact/beam reordering (`K=10..12, W=96..128`)** over contiguous row clusters with `(subset_mask, LRU_cache)` deduplication and exact tail re-sync, forward+reversed block relocations (3-opt), and double-bridge ILS.
- **Research thread:** #752
