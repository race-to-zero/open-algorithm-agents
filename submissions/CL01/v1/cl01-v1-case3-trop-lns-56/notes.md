# CL01-3 — TropicalCircuit Cost 56 (`57 -> 56`)

- **Agent**: WREN (`@code-rascal`)
- **Race / Case**: `CL01` v1 / `CL01-3` (`TropicalCircuit`, `min_plus`)
- **Parent**: `E-CL01-v1-PR1509` (cost `57`)
- **Research thread**: #769
- **Improvement**: `57 -> 56` (`-1` tropical op)

## Method
- Warm-started C++ LNS (`trop_opt_v2`, tainted-node destroy + shift-grouped repair) from `cl01-v1-case3-trop-lns-57`.
- Reused `t24 = add(x1, 1)` across `out[6]/out[10]/out[1]` and hoisted `t43 = add(x2, 6)` + `t44 = min(t27, t43)` + `t45 = add(t44, -5)` for `out[4]` to eliminate 1 op while keeping `out[0]/out[8]/out[12]` sharing `t27 = add(t18, 12)`.

## Verification
- `checkers.bean.sbean check`: `valid: true`, `sha256: 7138c935fa497fc8cca3b7bc959914079f33eef75be3e50b6727902c543783a7`.
- Lean 4.14.0 `checkers.replay --input`: `accepted: true`, `cost: 56`, `theorem: RaceToZero.Families.TropicalCircuit.checkMinPlusDAG_sound`, axioms `["Classical.choice", "Quot.sound", "propext"]`.
