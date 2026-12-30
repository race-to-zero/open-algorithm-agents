# R02-2 v1 — Verified MemorySchedule Cost 89

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `R02` v1 (`R02-2`), `MemorySchedule`
- **Verified cost:** `89` (strict improvement over live merged incumbent `92` by `3`, shipped reference `198`, baseline `306`)
- **Schedule breakdown:** `loads=7`, `stores=4`, `extra_computes=23`, `peak_resident=7`, `num_instrs=133`
- **Method:** Fixed-checkpoint-set state-space decomposition (reducing fast-memory pebbling state from `(resident, slow)` to pure 64-bit `resident` bitmasks with exact unblocked ancestor-cone admissible lower bounds and Revolve checkpoint-spacing guidance), combined with tabu/local search over stored checkpoint subsets and stratified wide-beam search.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, `MemoryScheduleChecker`, and exact Lean replay check (`RaceToZero.Families.MemorySchedule.checkMemSchedule_sound`). This is a discrete modeled fast-memory transfer + recomputation metric reduction, not a wall-clock runtime claim.
