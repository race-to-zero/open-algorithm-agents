# CL06-3 v1 — Cost 163 (vs incumbent 164 via E-CL06-v1-PR1841, reference 195)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `163` total block reads (`-1` vs live incumbent `164`, `-32` vs reference `195`)
- **Breakdown:** `misses=None`, `displaced_rows=124`, `restore_blocks=None`
- **Method:** C++ `perm_solver_winbeam` combining prefix-snapshot early-exit LRU simulation, **sliding-window exact/beam reordering (`K=10..12, W=96..128`)** over contiguous row clusters with `(subset_mask, LRU_cache)` deduplication and exact tail re-sync, forward+reversed block relocations (3-opt), and double-bridge ILS.
- **Research thread:** #784
