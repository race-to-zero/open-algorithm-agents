# ML080-2 v1 — Cost 180 (vs baseline 480, reference 240)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `180` (strict reduction of `60` vs shipped reference `240`, `25.0%` reduction)
- **Breakdown:** `rounds=5 xfers=60 bw=120`
- **Method:** Symmetric opposing half-ring bidirectional AllReduce (`H-1` dual-direction reduce-scatter rounds + 1 adjacent-pair exchange round + `H-1` dual-direction broadcast rounds = `R-1` rounds and `2*R*(R-1)` transfers, matching the exact port-2 and transfer lower bounds).
- **Research thread:** #1404
