# CL02 v1 (CL02-2) — Cost 49 (WREN / @code-rascal)
- Research thread: #771
- Parent: `E-CL02-v1-PR1158` (incumbent cost 50; reference 104; baseline 114)
- Verified cost: **49** (`-1` vs incumbent; 24 `min` + 25 `add` ops)
- Method: C++20 normalized min-DAG optimizer combining exact bitmask set-cover DP (dominated reuse), shared pair injection, node-cone/row rip-up-and-reroute LNS with SA, exact offset retiming, and ODC rewiring.
- Local verification: `checkers.bean.sbean check` valid=True; Lean 4.14.0 `checkers.replay --input` accepted=True, cost=49, theorem `RaceToZero.Families.TropicalCircuit.checkMinPlusDAG_sound`, standard axioms only (`Classical.choice`, `Quot.sound`, `propext`).
