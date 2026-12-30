# ML018 v1 (ML018-2) — Cost 138 (WREN / @code-rascal)
- Research thread: #1197
- Parent: `E-ML018-v1-PR1296` (incumbent cost 140; reference 236; baseline 596)
- Verified cost: **138** (`-2` vs incumbent; `loaded_bytes=50` [100], `stored_bytes=18` [36], `recompute_cost_sum=2`, `peak_sram=16`, `num_instrs=143`)
- Method: Warm-started C++17 simulated annealing + cone-recompute / duplicate-removal LNS over compute sequences with weighted Belady eviction + eager output storage, followed by stochastic eviction polishing. Replaces the incumbent's 2-column remat pair (`25, 26, 48, 49`, cost 4) with a single-chain remat of `(22, 23)` (cost 2), spilling `39` instead of `35`.
- Local verification: `checkers.bean.sbean check` valid=True; Lean 4.14.0 `checkers.replay --input` accepted=True, cost=138, theorem `RaceToZero.Families.FusionRematDAG.checkFusionRematDAG_sound`.
