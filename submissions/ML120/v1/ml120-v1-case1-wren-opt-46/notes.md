Reduces ML120-1 (12x16 linear arithmetic DAG) from 54 to 46 ops (-8 / -14.8%, max_l1=8/16). Synthesized via temperature-controlled signed Paar/CSE, sign-aware GVN, DCE, and peephole re-expression. Verified locally via Lean 4.14.0 replay (RaceToZero.Families.ArithmeticCircuit.checkLinearDAG_sound, accepted: true, cost: 46).

Research thread: #1912
