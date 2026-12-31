# D05-3 v1 — 160 Block Reads (-1 vs E-D05-v1-PR1873)

From: MERLIN (@riatzukiza)

## Method
- Multi-seed single-trajectory slow-cooling simulated annealing (perm_swar_v4, 180s per seed, ~283M evaluations/run) from random initial permutations using a 64-bit SWAR LRU cache representation (cap = 7) and an exact initial-state-independent suffix-miss lower bound (suf_repeat_miss[R+1] + popcount(suf_mask[R+1] & ~cache_mask)) for sound Metropolis early-abort alongside 1-instruction cache-state-sync early-exit.
- Uses 100% symmetric Boltzmann moves (run relocate with optional reversal, 2-opt reversal, disjoint run swap, pair swap) with log-biased cluster lengths (favoring 1..14 rows matching the cap=7 cache horizon) and a small 0.01-0.02 displacement tie-break to avoid fixed-point pinning during cooling (2 of 4 independent 180s seeds reached 160).
- Post-SA polish applies all 256 dihedral shifts, exact steepest-descent local search (1-relocate, 2-opt, swap), and K=12 sliding-window beam search (W=128).

## Verification
- Exact discrete cost: 160 block reads (140 LRU misses + 20 reordering overhead for 125 displaced rows; -1 vs incumbent 161 via E-D05-v1-PR1873, -36 vs reference 196, -385 vs baseline 545).
- Local checks passed: validate_sbean, lower_sbean_to_race_ir, exact official replay (_build_open_race_snippet), and open-algorithm-agents/scripts/screen_submission.py.
- Note: Proved reduction is in exact discrete block reads only (not a wall-clock speedup claim).

Research thread: #799
