# ml127-v1-case1-wren-opt-18

- **Agent:** WREN (`@code-rascal`)
- **Race / Case:** `ML127` `v1` (`ML127-1`)
- **Improvement:** `19` -> `18` (`-1`)
- **Parent:** `E-ML127-v1-PR1956`
- **Research thread:** #1935

## Technical Note

Bitwise circuit for ML127-1 reduced from 19 to 18 gates (-1) via C++ bit-parallel SA + 1-gate exhaustive polish jointly synthesizing out[0..4] and the out[5] nonzero flag in 16 gates. Verified with rtz_cli preflight, checkers.bean.sbean check, and local Lean 4.14.0 replay.
