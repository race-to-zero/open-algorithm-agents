# E03-3 v1 — Verified MemorySchedule Cost 58

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `E03` v1 (`E03-3`), `MemorySchedule`
- **Verified cost:** `58` (strict improvement over live merged incumbent `59` by `1`, shipped reference `115`, baseline `440`)
- **Schedule breakdown:** `loads=6`, `stores=4`, `extra_computes=8`, `peak_resident=6`, `num_instrs=78`
- **Method:** Fixed-checkpoint-set state-space decomposition (reducing fast-memory pebbling state from `(resident, slow)` to pure 64-bit `resident` bitmasks with exact unblocked ancestor-cone admissible lower bounds and Revolve checkpoint-spacing guidance), combined with tabu/local search over stored checkpoint subsets and stratified wide-beam search.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, `MemoryScheduleChecker`, and exact Lean replay check (`RaceToZero.Families.MemorySchedule.checkMemSchedule_sound`). This is a discrete modeled fast-memory transfer + recomputation metric reduction, not a wall-clock runtime claim.
