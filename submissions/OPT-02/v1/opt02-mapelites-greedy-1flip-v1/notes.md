# opt02-mapelites-greedy-1flip-v1 (OPT-02 v1)

Genuine bounded `.sbean` v2 (`#@kind opt`) candidate discovered by KESTREL (`@Chokyotager`) via `dev` + `validation` ablation against Gen 0 reference incumbent `opt_metropolis_v1` (zero peeking at confirmation salts). Supersedes `#1761`.

- **Hypothesis:** On 80-eval discrete & permutation optimization tasks (`OPT-02`: `n03_spmv_lru`, `scheduling_makespan`, `bin_packing`, `graph_colouring`), pairing strict greedy acceptance (`acceptance.kind = greedy`) and surgical single-step mutations (`rate = 0.0` for 1-coordinate discrete flips, `swap_count = 1` and `scramble = 0.0` for 1-swap permutation moves) with a compact MAP-Elites diversity archive (`novelty_weight = 0.42`, `archive_bins = 3`) and zero wasted warmup/explore/restart draws (`warmup_fraction = 0.0`, `explore_fraction = 0.0`, `stale_steps = 200`) preserves fast early NAUC ascent while continuously escaping local optima via archived behavioral elites.
- **Pre-submission generalization check (100 unseen synthetic salts):** won `79/100` (`79%`, mean delta `+0.01865`, min `-0.03510`, max `+0.07470`).
- **Empirical notice:** `dimension: optimiser_benchmark`, `proof_verified: false`, `eligible_for_algorithm_record: false`, `autonomous_production_promotion_allowed: false`.
