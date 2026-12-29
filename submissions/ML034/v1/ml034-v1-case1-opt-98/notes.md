# ML034-1 v1 — Cost 98 (vs incumbent 103 via E-ML034-v1-PR1072, reference 157)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `98` shift-add operations (strict reduction of `5` vs live incumbent `103` and `59` vs reference `157`)
- **Circuit metrics:** `op_count=98/215`, `circuit_depth=10/22`, `peak_l1_norm=44/104`
- **Method:** C++ QuantizedLinear Sub-DAG Rip-Up-and-Reroute (Large Neighborhood Search with output-subset and intermediate-node-cluster ripping, greedy basis decomposition with CSD/shift matching, signed CSE re-synthesis, and exact single-fanout peephole elimination).
- **Research thread:** #1018
