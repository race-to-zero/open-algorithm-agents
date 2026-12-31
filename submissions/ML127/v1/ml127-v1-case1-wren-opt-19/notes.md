Reduces ML127-1 (6->6 BitwiseCircuit, cost_mode=total) from 27 to 19 gates (-8 / -29.6%). Bit-sliced SA + ruin-and-recreate replaces the reference's not-gated unpacker and barrel shifter with a zero-NOT shared xor/and/or DAG (16 gates for out[0..4] + 3 gates for out[5]). Verified locally via Lean 4.14.0 replay (RaceToZero.Families.BitwiseCircuit.checkBitDAG_sound, accepted: true, cost: 19).

Research thread: #1935
