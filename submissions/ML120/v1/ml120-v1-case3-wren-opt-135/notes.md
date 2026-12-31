Reduces ML120-3 (16x24 linear arithmetic DAG) from 158 to 135 ops (-23 / -14.6%, max_l1=21/29). Synthesized via multi-start signed Paar/CSE with self-doubling add(x,x), prefix/window ruin-and-recreate LNS, sign-aware GVN, DCE, and peephole re-expression. Verified locally via Lean 4.14.0 replay (RaceToZero.Families.ArithmeticCircuit.checkLinearDAG_sound, accepted: true, cost: 135).

Research thread: #1914
