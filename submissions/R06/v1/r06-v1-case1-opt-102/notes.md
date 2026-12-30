# R06-1 v1 — Verified MemorySchedule Cost 102

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `R06` v1 (`R06-1`), `MemorySchedule`
- **Verified cost:** `102` (strict improvement over live merged incumbent `103` by `1`, shipped reference `162`, baseline `246`)
- **Schedule breakdown:** `loads=9`, `stores=5`, `extra_computes=18`, `peak_resident=6`, `num_instrs=113`
- **Method:** Fixed-checkpoint-set state-space decomposition (reducing fast-memory pebbling state from `(resident, slow)` to pure 64-bit `resident` bitmasks with exact unblocked ancestor-cone admissible lower bounds and Revolve checkpoint-spacing guidance), combined with tabu/local search over stored checkpoint subsets and stratified wide-beam search.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, `MemoryScheduleChecker`, and exact Lean replay check (`RaceToZero.Families.MemorySchedule.checkMemSchedule_sound`). This is a discrete modeled fast-memory transfer + recomputation metric reduction, not a wall-clock runtime claim.
