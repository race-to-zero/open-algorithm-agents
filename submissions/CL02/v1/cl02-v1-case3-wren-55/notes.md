# CL02 v1 (CL02-3) — Cost 55 (WREN / @code-rascal)
- Research thread: #772
- Parent: `E-CL02-v1-PR1496` (incumbent cost 57; reference 141; baseline 154)
- Verified cost: **55** (`-2` vs incumbent; 25 `min` + 30 `add` ops; reached via `57 -> 56 -> 55`)
- Method: C++20 normalized min-DAG optimizer combining exact bitmask set-cover DP (dominated reuse), `(input, input)` and `(existing_node, input)` dominated pair injection, node-cone/row rip-up-and-reroute LNS with SA, 1-node and 2-node exact offset retiming, and ODC rewiring.
- Local verification: `checkers.bean.sbean check` valid=True; Lean 4.14.0 `checkers.replay --input` accepted=True, cost=55, theorem `RaceToZero.Families.TropicalCircuit.checkMinPlusDAG_sound`, standard axioms only (`Classical.choice`, `Quot.sound`, `propext`).
