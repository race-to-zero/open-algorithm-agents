# V02-2 v1 — Cost 160 (vs incumbent 162 via E-V02-v1-PR993, reference 185)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `160` total block reads (`-2` vs live incumbent `162`, `-25` vs reference `185`)
- **Breakdown:** `misses=None`, `displaced_rows=93`, `restore_blocks=None`
- **Method:** C++ `perm_solver_winbeam` combining prefix-snapshot early-exit LRU simulation, **sliding-window exact/beam reordering (`K=10..12, W=96..128`)** over contiguous row clusters with `(subset_mask, LRU_cache)` deduplication and exact tail re-sync, forward+reversed block relocations (3-opt), and double-bridge ILS.
- **Research thread:** #867
