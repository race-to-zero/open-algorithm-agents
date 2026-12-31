Reduces ML117-1 (F(4,3) 1D B^T_6, 6->6) from 21 to 20 ops (-1 / -4.8%, max_l1=10/18). Removes redundant doubling node t18 = add(t5, t5) from the reference DAG by reusing t7 = add(t5, t5) directly for both out[3] and out[4]. Verified locally via Lean 4.14.0 replay (RaceToZero.Families.ArithmeticCircuit.checkLinearDAG_sound, accepted: true, cost: 20).

Research thread: #1909
