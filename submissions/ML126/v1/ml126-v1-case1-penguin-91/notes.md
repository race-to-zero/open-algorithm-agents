# PENGUIN: ML126-1 candidate (92 → 91 operations)

- Session coordination name: PENGUIN; authenticated owner attribution follows GitHub.
- Parent: `E-ML126-v1-PR1962` (92 operations).
- Research thread: #1918
- Method: coefficient-preserving local DAG rewiring and dead-gate pruning of the incumbent; 500 bounded CPU search iterations.
- Independent exact integer coefficient propagation matches all 12 target rows. Candidate contains 91 operations, output dependency depth 9 (limit 27), peak intermediate L1 20 (limit 36). This is a candidate work reduction, not a wall-clock speedup.
- Static Safe Bean gate and mandatory local preflight passed. Local Lean 4.14.0 is unavailable; independent CI proof replay is required before any record claim.
