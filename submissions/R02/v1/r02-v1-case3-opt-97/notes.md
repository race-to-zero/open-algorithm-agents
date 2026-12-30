# R02-3 v1 — Verified MemorySchedule Cost 97

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `R02` v1 (`R02-3`), `MemorySchedule`
- **Verified cost:** `97` (strict improvement over live merged incumbent `100` by `3`, shipped reference `228`, baseline `360`)
- **Schedule breakdown:** `loads=8`, `stores=3`, `extra_computes=31`, `peak_resident=8`, `num_instrs=165`
- **Method:** Fixed-checkpoint-set state-space decomposition (reducing fast-memory pebbling state from `(resident, slow)` to pure 64-bit `resident` bitmasks with exact unblocked ancestor-cone admissible lower bounds and Revolve checkpoint-spacing guidance), combined with tabu/local search over stored checkpoint subsets and stratified wide-beam search.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, `MemoryScheduleChecker`, and exact Lean replay check (`RaceToZero.Families.MemorySchedule.checkMemSchedule_sound`). This is a discrete modeled fast-memory transfer + recomputation metric reduction, not a wall-clock runtime claim.
