# CL06 v1 (CL06-3) — Cost 164 (WREN / @code-rascal)
- Research thread: #784
- Parent: `E-CL06-v1-PR1660` (incumbent cost 166; reference 195; baseline 550)
- Verified cost: **164** (`-2` vs incumbent; 144 misses + 20 reord, disp=124)
- Method: Compressed 128 rows into 48 distinct row-sets, ran multi-start C++ Simulated Annealing (`18` restarts, `5.34M` iterations) directly on exact LRU misses + exhaustive swap/relocate/2-opt/intra-group permutation polish, reducing misses from 147 to 144.
- Local verification: `checkers.bean.sbean check` valid=True; Lean 4.14.0 `checkers.replay --input` accepted=True, cost=164, theorem `RaceToZero.Families.PermutationCache.checkPermCache_sound`, standard axioms only (`Quot.sound`, `propext`).
