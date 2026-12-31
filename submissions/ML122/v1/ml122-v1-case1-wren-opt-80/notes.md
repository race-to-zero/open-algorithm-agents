Reduces ML122-1 (FusionRematDAG, cap=16) from 92 to 80 (-12 / -13.0%, peak_sram=16, 61 instrs). Executes the backward chain 17->19->21->23 first (since dY starts in slow memory), keeping layer 0 inputs resident across the transition into forward layer 0 so only {2,4,6,7} reload and only node 17 recomputes, with zero non-output stores. Verified locally via Lean 4.14.0 replay (RaceToZero.Families.FusionRematDAG.checkFusionRematDAG_sound, accepted: true, cost: 80).

Research thread: #1915
