Reduces ML126-2 (16x24 quantized linear DAG) from 244 to 203 ops (-41 / -16.8%, depth 11/32, peak L1 54/86). Flattens nonzero weights into 40 pre-shifted atoms and runs multi-start randomized signed pair-CSE across both s_g=1 and s_g=2 groups simultaneously (162 add/sub + 1 neg + 40 shl = 203). Verified locally via Lean 4.14.0 replay (RaceToZero.Families.QuantizedLinear.checkQuantLinearDAG_sound, accepted: true, cost: 203).

Research thread: #1919
