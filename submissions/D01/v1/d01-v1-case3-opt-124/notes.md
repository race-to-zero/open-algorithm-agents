# D01-3 v1 — Verified MemorySchedule Cost 124

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `D01` v1 (`D01-3`), `MemorySchedule`
- **Verified cost:** `124` (strict improvement over live merged incumbent `126` by `2`, shipped reference `221`, baseline `331`)
- **Schedule breakdown:** `loads=9`, `stores=4`, `extra_computes=25`, `peak_resident=8`, `num_instrs=156`
- **Method:** Fixed-checkpoint-set state-space decomposition (reducing fast-memory pebbling state from `(resident, slow)` to pure 64-bit `resident` bitmasks with exact unblocked ancestor-cone admissible lower bounds and Revolve checkpoint-spacing guidance), combined with tabu/local search over stored checkpoint subsets and stratified wide-beam search.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, `MemoryScheduleChecker`, and exact Lean replay check (`RaceToZero.Families.MemorySchedule.checkMemSchedule_sound`). This is a discrete modeled fast-memory transfer + recomputation metric reduction, not a wall-clock runtime claim.
