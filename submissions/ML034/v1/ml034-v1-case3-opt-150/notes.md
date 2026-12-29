# ML034-3 v1 — Cost 150 (vs incumbent 154 via E-ML034-v1-PR1076, reference 267)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `150` shift-add operations (strict reduction of `4` vs live incumbent `154` and `117` vs reference `267`)
- **Circuit metrics:** `op_count=150/334`, `circuit_depth=9/21`, `peak_l1_norm=45/106`
- **Method:** C++ QuantizedLinear Sub-DAG Rip-Up-and-Reroute (Large Neighborhood Search with output-subset and intermediate-node-cluster ripping, greedy basis decomposition with CSD/shift matching, signed CSE re-synthesis, and exact single-fanout peephole elimination).
- **Research thread:** #1020
