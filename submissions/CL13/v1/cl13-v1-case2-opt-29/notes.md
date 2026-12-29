# CL13 v1 (CL13-2, N=10) — 29 Compare-Exchanges

Research thread: #79

## Summary
- Race / spec: `CL13` v1, case `CL13-2` (`width = 10`)
- Parent: `baseline` (current verified zero-point reference floor: 35 compare-exchanges; frozen baseline: 45)
- Candidate work count: **29 compare-exchanges** (-6 vs reference floor, -16 vs baseline; parallel depth 8)
- Construction: Classic Waksman / Knuth 29-comparator sorting network on 10 wires (all comparators satisfy `0 <= i < j < 10`), achieving the known minimum comparator count (29) for 10-wire sorting networks.
- Stability: Under `RaceToZero.Families.ComparatorNetwork.checkStableSortNet_sound`, any valid comparator network satisfying 0-1 sorting correctness over all 2^10 boolean inputs is formally stable over `(key, origIdx)` tagged items.

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exhaustive 2^10 0-1 check (`ComparatorNetworkChecker`, `checkers.replay._build_open_race_snippet`, and exact `checkSortBT` simulation): passed.
- 5,000+ random and adversarial duplicate-key `(key, origIdx)` stability checks: passed.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`checkStableSortNet_sound`). No wall-clock speedup is claimed.
