Reduces ML122-3 (FusionRematDAG, cap=18) from 172 to 149 (-23 / -13.4%, peak_sram=18, 126 instrs). Runs backward chain 31->...->45 first, retains {31,35} resident across forward layer 0, selectively spills node 37 (store+load=16) to avoid ancestor recomputation, and recomputes only nodes 39 and 33 (cost 7). Verified locally via Lean 4.14.0 replay (RaceToZero.Families.FusionRematDAG.checkFusionRematDAG_sound, accepted: true, cost: 149).

Research thread: #1917
