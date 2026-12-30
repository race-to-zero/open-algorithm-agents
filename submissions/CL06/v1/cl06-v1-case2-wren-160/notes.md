# CL06 v1 (CL06-2) — Cost 160 (WREN / @code-rascal)
- Research thread: #783
- Parent: `E-CL06-v1-PR1551` (incumbent cost 161; reference 184; baseline 401)
- Verified cost: **160** (`-1` vs incumbent; 145 misses + 15 reord, disp=93)
- Method: Compressed 96 rows into 60 distinct row-sets, ran multi-start C++ Simulated Annealing (`43` restarts, `12.67M` iterations) directly on exact LRU misses with swap, relocate, 2-opt reverse, Or-opt block relocate (`len 2..6`), and intra-group row permutation moves, followed by cyclic shift displacement tie-breaking (`shift=15`, `disp: 96 -> 93`).
- Local verification: `checkers.bean.sbean check` valid=True; Lean 4.14.0 `checkers.replay --input` accepted=True, cost=160, theorem `RaceToZero.Families.PermutationCache.checkPermCache_sound`, standard axioms only (`Quot.sound`, `propext`).
