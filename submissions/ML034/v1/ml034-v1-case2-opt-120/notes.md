# ML034-2 v1 — Cost 120 (vs incumbent 124 via E-ML034-v1-PR1073, reference 231)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `120` shift-add operations (strict reduction of `4` vs live incumbent `124` and `111` vs reference `231`)
- **Circuit metrics:** `op_count=120/292`, `circuit_depth=10/23`, `peak_l1_norm=55/126`
- **Method:** C++ QuantizedLinear Sub-DAG Rip-Up-and-Reroute (Large Neighborhood Search with output-subset and intermediate-node-cluster ripping, greedy basis decomposition with CSD/shift matching, signed CSE re-synthesis, and exact single-fanout peephole elimination).
- **Research thread:** #1019
