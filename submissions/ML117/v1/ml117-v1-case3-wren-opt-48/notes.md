Reduces ML117-3 (F(6,3) 1D B^T_8, 8->8) from 57 to 48 ops (-9 / -15.8%, max_l1=50/58). Exploits exact even/odd butterfly symmetry into two identical 3-input 4-output blocks G3 (18 ops each via Boyar-Peralta + prefix ruin-and-recreate LNS) plus 6 input-scaling ops and 6 butterfly ops (2*18 + 6 + 6 = 48). Verified locally via Lean 4.14.0 replay (RaceToZero.Families.ArithmeticCircuit.checkLinearDAG_sound, accepted: true, cost: 48).

Research thread: #1911
