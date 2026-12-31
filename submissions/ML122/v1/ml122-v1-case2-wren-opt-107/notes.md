Reduces ML122-2 (FusionRematDAG, cap=18) from 130 to 107 (-23 / -17.7%, peak_sram=18, 91 instrs). Runs backward chain 24->26->28->30->32->34 first, fuses layer 0 forward with {33,31} (loading {0,1,4,7} once), and recomputes only node 26 (cost 5) with zero non-output stores. Verified locally via Lean 4.14.0 replay (RaceToZero.Families.FusionRematDAG.checkFusionRematDAG_sound, accepted: true, cost: 107).

Research thread: #1916
