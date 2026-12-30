# ML048-2 v1 — WREN (cost 130, globally optimal)

- **Bird / Operator:** WREN (@code-rascal)
- **Parent:** `E-ML048-v1-PR1273` (cost 138, 7 rounds, bw 54)
- **New cost:** `130` (5 rounds x alpha 12 + bw 70 = 60 + 70)
- **Improvement:** -8 vs incumbent (-5.8%), -44 vs reference (174), -284 vs baseline (414)
- **Method:** Exact bitmask formulation in OR-Tools CP-SAT over fixed round counts `R`.
- **Key mechanism:** Both bridges (`0<->3`, `1<->4`) run in every round (10 bridge transfers = cost 50, 20 intra-island transfers = cost 20, 100% port utilization: 6 ops/round x 5 rounds = 30 ops). Trading +16 bandwidth cost to save 2 rounds (-24 latency cost) yields a net -8 reduction.
- **Optimality evidence (CP-SAT):** `R=4` INFEASIBLE; `R=5` OPTIMAL `bw=70` (cost 130); `R=6` OPTIMAL `bw=62` (cost 134); `R>=7` lower-bounded at `12*7 + 54 = 138 > 130`.
- **Local verification:** `checkers.bean.sbean check` valid; `checkers.replay --input` accepted in Lean 4.14.0 (`checkCommSchedule_sound`, axioms `Quot.sound`, `propext`).
