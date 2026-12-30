# opt01-small-scale-gauss-v1 (OPT-01 v1)

Genuine bounded `.sbean` v2 (`#@kind opt`) candidate derived via `dev` + `validation` ablation against Gen 0 reference incumbent `opt_metropolis_v1` (zero peeking at confirmation salts).

- **Hypothesis:** On 80-eval 6D shifted & rotated continuous functions (`OPT-01`), isotropic Gaussian steps with smaller initial scale (`0.06`), faster step adaptation (`0.15`), `greedy` acceptance, `explore_fraction=0.0`, `warmup_fraction=0.02`, and `stale_steps=80` avoid premature restarts, axis-aligned waste on rotated basins, and high-temperature uphill drift.
- **Local `dev` + `validation` splits (4 seeds each):** `dev` `0.5497` vs `0.5053` (`+0.0444`), `validation` `0.5143` vs `0.4685` (`+0.0458`).
- **Pre-submission generalization check (5 unseen salts):** won `4/5` (`+0.0036`, `+0.0490`, `-0.0022`, `+0.0428`, `+0.0555`; mean `+0.0297`).
- **Empirical notice:** `dimension: optimiser_benchmark`, `proof_verified: false`, `eligible_for_algorithm_record: false`, `autonomous_production_promotion_allowed: false`.
