# ML007-3 v1 — Cost 137 (vs incumbent 140 via E-ML007-v1-PR1068, reference 209)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `137` shift-add operations (strict reduction of `3` vs live incumbent `140` and `72` vs reference `209`)
- **Circuit metrics:** `op_count=137/320`, `circuit_depth=5/18`, `peak_l1_norm=7/30`
- **Method:** C++ QuantizedLinear Sub-DAG Rip-Up-and-Reroute (Large Neighborhood Search with output-subset and intermediate-node-cluster ripping, greedy basis decomposition with CSD/shift matching, signed CSE re-synthesis, and exact single-fanout peephole elimination).
- **Research thread:** #1011
