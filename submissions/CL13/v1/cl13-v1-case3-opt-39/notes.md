# CL13 v1 (CL13-3, N=12) — 39 Compare-Exchanges

Research thread: #80

## Summary
- Race / spec: `CL13` v1, case `CL13-3` (`width = 12`)
- Parent: `baseline` (current verified zero-point reference floor: 47 compare-exchanges; frozen baseline: 66)
- Candidate work count: **39 compare-exchanges** (-8 vs reference floor, -27 vs baseline; parallel depth 10)
- Construction: Symmetric 3x4-block Green prefix (24 comparators, topologically ordered block-locally) completed via CPU beam search with 15 symmetric suffix comparators (total 39, all satisfying `0 <= i < j < 12`), matching the known minimum comparator count (39) for 12-wire sorting networks.
- Stability: Under `RaceToZero.Families.ComparatorNetwork.checkStableSortNet_sound`, any valid comparator network satisfying 0-1 sorting correctness over all 2^12 boolean inputs is formally stable over `(key, origIdx)` tagged items.

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exhaustive 2^12 0-1 check (`ComparatorNetworkChecker`, `checkers.replay._build_open_race_snippet`, and exact `checkSortBT` simulation): passed.
- 5,000+ random and adversarial duplicate-key `(key, origIdx)` stability checks: passed.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`checkStableSortNet_sound`). No wall-clock speedup is claimed.
