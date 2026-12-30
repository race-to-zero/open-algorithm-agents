# ML111-v2-3 (v2) — Cost 178 (vs reference 193, baseline 465)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `178` scalar multiplications (strict reduction of `15` / `-7.8%` vs reference `193`, and `-287` vs baseline `465`)
- **Local verification:** `validate_sbean`, `verify_graph_elim_semantics` (`GraphElimination.checkJacobianElim_sound` mirror, `N=72`, `M=64` intermediates), and `screen_submission.py` passed (pending Lean 4.14.0 CI replay).
- **Method:** C++ 128-bit bitset vertex-elimination optimizer (`graph_elim_solver`) combining randomized Markowitz fill-in tie-breaking, multi-restart Simulated Annealing (vertex relocation, swap, and block-move), and exact confluent sliding-window `2^K` (`K=14..16`) subset DP — independently cross-checked by confluence-deduplicated `uint64_t` subset beam search (`graph_elim_beam`, `W=1500..5000`).
- **Research thread:** #1826
