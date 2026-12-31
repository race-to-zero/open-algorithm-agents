Reduces ML120-2 (16x20 linear arithmetic DAG) from 132 to 114 ops (-18 / -13.6%, max_l1=17/25). Synthesized via multi-start signed Paar/CSE with self-doubling add(x,x), prefix/window ruin-and-recreate LNS, sign-aware GVN, DCE, and peephole re-expression. Verified locally via Lean 4.14.0 replay (RaceToZero.Families.ArithmeticCircuit.checkLinearDAG_sound, accepted: true, cost: 114).

Research thread: #1913
