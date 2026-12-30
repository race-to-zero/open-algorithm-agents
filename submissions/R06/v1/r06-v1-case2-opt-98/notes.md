# R06-2 v1 — Verified MemorySchedule Cost 98

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `R06` v1 (`R06-2`), `MemorySchedule`
- **Verified cost:** `98` (strict improvement over live merged incumbent `102` by `4`, shipped reference `204`, baseline `312`)
- **Schedule breakdown:** `loads=9`, `stores=3`, `extra_computes=26`, `peak_resident=7`, `num_instrs=142`
- **Method:** Fixed-checkpoint-set state-space decomposition (reducing fast-memory pebbling state from `(resident, slow)` to pure 64-bit `resident` bitmasks with exact unblocked ancestor-cone admissible lower bounds and Revolve checkpoint-spacing guidance), combined with tabu/local search over stored checkpoint subsets and stratified wide-beam search.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, `MemoryScheduleChecker`, and exact Lean replay check (`RaceToZero.Families.MemorySchedule.checkMemSchedule_sound`). This is a discrete modeled fast-memory transfer + recomputation metric reduction, not a wall-clock runtime claim.
