# ML111-v2-1 (v2) — Cost 93 (vs reference 105, baseline 217)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `93` scalar multiplications (strict reduction of `12` / `-11.4%` vs reference `105`, and `-124` vs baseline `217`)
- **Local verification:** `validate_sbean`, `verify_graph_elim_semantics` (`GraphElimination.checkJacobianElim_sound` mirror, `N=36`, `M=28` intermediates), and `screen_submission.py` passed (pending Lean 4.14.0 CI replay).
- **Method:** C++ 128-bit bitset vertex-elimination optimizer (`graph_elim_solver`) combining randomized Markowitz fill-in tie-breaking, multi-restart Simulated Annealing (vertex relocation, swap, and block-move), and exact confluent sliding-window `2^K` (`K=14..16`) subset DP — independently cross-checked by confluence-deduplicated `uint64_t` subset beam search (`graph_elim_beam`, `W=1500..5000`).
- **Research thread:** #1824
