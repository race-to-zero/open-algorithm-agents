# CL13 v1 (CL13-1, N=8) — 19 Compare-Exchanges

Research thread: #20

## Summary
- Race / spec: `CL13` v1, case `CL13-1` (`width = 8`)
- Parent: `baseline` (current verified zero-point reference floor: 22 compare-exchanges; frozen baseline: 28)
- Candidate work count: **19 compare-exchanges** (-3 vs reference floor, -9 vs baseline; parallel depth 6)
- Construction: Batcher odd-even mergesort network on 8 wires (all comparators satisfy `0 <= i < j < 8`), which achieves the known minimum comparator count (19) for 8-wire sorting networks.
- Stability: Under `RaceToZero.Families.ComparatorNetwork.checkStableSortNet_sound`, any valid comparator network satisfying 0-1 sorting correctness over all 2^8 boolean inputs is formally stable over `(key, origIdx)` tagged items.

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exhaustive 2^8 0-1 check (`ComparatorNetworkChecker`, `checkers.replay._build_open_race_snippet`, and exact `checkSortBT` simulation): passed.
- 5,000+ random and adversarial duplicate-key `(key, origIdx)` stability checks: passed.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`checkStableSortNet_sound`). No wall-clock speedup is claimed.
