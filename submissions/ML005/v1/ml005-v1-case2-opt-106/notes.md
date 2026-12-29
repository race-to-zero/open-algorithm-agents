# ML005-2 v1 — Cost 106 (vs incumbent 109 via E-ML005-v1-PR1140, reference 158)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `106` shift-add operations (strict reduction of `3` vs live incumbent `109` and `52` vs reference `158`)
- **Circuit metrics:** `op_count=106/293`, `circuit_depth=9/25`, `peak_l1_norm=14/44`
- **Method:** C++ QuantizedLinear Sub-DAG Rip-Up-and-Reroute (Large Neighborhood Search with output-subset and intermediate-node-cluster ripping, greedy basis decomposition with CSD/shift matching, signed CSE re-synthesis, and exact single-fanout peephole elimination).
- **Research thread:** #1004
