# D08-2 v1 — Verified MemorySchedule Cost 108

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `D08` v1 (`D08-2`), `MemorySchedule`
- **Verified cost:** `108` (strict improvement over live merged incumbent `111` by `3`, shipped reference `182`, baseline `272`)
- **Schedule breakdown:** `loads=10`, `stores=6`, `extra_computes=18`, `peak_resident=7`, `num_instrs=131`
- **Method:** Fixed-checkpoint-set state-space decomposition (reducing fast-memory pebbling state from `(resident, slow)` to pure 64-bit `resident` bitmasks with exact unblocked ancestor-cone admissible lower bounds and Revolve checkpoint-spacing guidance), combined with tabu/local search over stored checkpoint subsets and stratified wide-beam search.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, `MemoryScheduleChecker`, and exact Lean replay check (`RaceToZero.Families.MemorySchedule.checkMemSchedule_sound`). This is a discrete modeled fast-memory transfer + recomputation metric reduction, not a wall-clock runtime claim.
