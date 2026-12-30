# ML080-1 v1 — Cost 78 (vs baseline 168, reference 108)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `78` (strict reduction of `30` vs shipped reference `108`, `27.8%` reduction)
- **Breakdown:** `rounds=3 xfers=24 bw=48`
- **Method:** Symmetric opposing half-ring bidirectional AllReduce (`H-1` dual-direction reduce-scatter rounds + 1 adjacent-pair exchange round + `H-1` dual-direction broadcast rounds = `R-1` rounds and `2*R*(R-1)` transfers, matching the exact port-2 and transfer lower bounds).
- **Research thread:** #1403
