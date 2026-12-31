Reduces ML127-2 (7->8 BitwiseCircuit, cost_mode=total) from 40 to 34 gates (-6 / -15.0%). Grafts the 16-gate out[0..4] subcircuit from ML127-1 into a 14-gate 2-bit barrel shift via shared not(x5) products and x5 & m = (~x5 & m) ^ m, plus 4 gates for out[7]. Verified locally via Lean 4.14.0 replay (RaceToZero.Families.BitwiseCircuit.checkBitDAG_sound, accepted: true, cost: 34).

Research thread: #1936
