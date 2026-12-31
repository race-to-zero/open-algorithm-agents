Reduces ML126-3 (12x32 quantized linear DAG) from 257 to 183 ops (-74 / -28.8%, depth 12/37, peak L1 47/75). Combines GCD-2 column-normalized unary splitting with shift-aware randomized pair CSE, hoisting shl onto shared sums of gcd=2 columns while maximizing cross-row add/sub sharing. Verified locally via Lean 4.14.0 replay (RaceToZero.Families.QuantizedLinear.checkQuantLinearDAG_sound, accepted: true, cost: 183).

Research thread: #1920
