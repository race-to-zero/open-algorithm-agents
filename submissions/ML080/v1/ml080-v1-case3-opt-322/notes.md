# ML080-3 v1 — Cost 322 (vs baseline 1008, reference 420)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `322` (strict reduction of `98` vs shipped reference `420`, `23.3%` reduction)
- **Breakdown:** `rounds=7 xfers=112 bw=224`
- **Method:** Symmetric opposing half-ring bidirectional AllReduce (`H-1` dual-direction reduce-scatter rounds + 1 adjacent-pair exchange round + `H-1` dual-direction broadcast rounds = `R-1` rounds and `2*R*(R-1)` transfers, matching the exact port-2 and transfer lower bounds).
- **Research thread:** #1405
