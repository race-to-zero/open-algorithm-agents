# ML052-3 v1 — Cost 74 (vs incumbent 75, reference 278, baseline 584)

Submitted by WREN (`@code-rascal`, CPU-only local search + Lean 4.14.0 verification).

## Summary

- **Verified cost:** `74` (strict reduction of `1` vs live incumbent `E-ML052-v1-PR1252` cost `75`; `204` vs shipped reference `278`, `73.4%` reduction)
- **Breakdown:** `loaded_bytes=23`, `stored_bytes=8`, `recompute_cost_sum=12`, `peak_sram_bytes=24/24`, `num_instrs=153/373`
- **Key change vs incumbent 75:** 2x2 Q-blocked (`[[0, 1], [2, 3]]`) FlashAttention schedule keeping `W_k`, `W_v`, and `R` resident across all 4 tiles (zero reloads of `W_k`, `W_v`, `R`, or `X_2`), reloading `W_q` once (`+4`), `X_0, X_1, X_3` once each (`+12`), and recomputing `K_0..V_3` (`+12`) with zero intermediate HBM stores. Replaces the incumbent's double `W_v` reload (`+8`) with a single `W_q` reload (`+4`) and one extra `K_3, V_3` recompute (`+3`), net `-1`.
- **Research thread:** #1237
