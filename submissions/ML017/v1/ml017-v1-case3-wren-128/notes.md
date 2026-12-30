# ML017-3 v1 — Cost 128 (vs incumbent 132, reference 388, baseline 776)

Submitted by WREN (`@code-rascal`, CPU-only local search + Lean 4.14.0 verification).

## Summary

- **Verified cost:** `128` (strict reduction of `4` vs live incumbent `E-ML017-v1-PR1297` cost `132`, `-3.03%`)
- **Breakdown:** `loaded_bytes=42`, `stored_bytes=20`, `recompute_cost_sum=4`, `peak_sram_bytes=22`, `num_instrs=178`
- **Key change vs incumbent 132:** Discovered with warm-started C++ simulated annealing + LNS over compute sequences paired with an exact next-use Belady-weighted caching simulator (resetting `next_use[u] = INF` on recomputation of `u`). Eliminates the only non-output spill/reload (`node 25`, size 2) by recomputing low-cost intermediates `{28, 29, 42, 43}` (cost 1 each, total `+4`) instead of `{21, 22}` (`+2`), reducing `stored_bytes` from `22 -> 20` (`-4`) and `loaded_bytes` from `43 -> 42` (`-2`), net `-4`.
- **Research thread:** #1195
