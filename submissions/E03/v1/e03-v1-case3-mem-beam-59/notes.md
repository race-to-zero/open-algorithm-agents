# E03-3 v1 — Cost 59 (vs incumbent 60 via E-E03-v1-PR713, baseline 440)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `59` memory/recompute cost (`loads=7`, `stores=4`, `recomputes=None`, `instrs=72`) (strict reduction of `1` vs live incumbent `60`, `-1.7%`)
- **Parent:** `E-E03-v1-PR713`
- **Method:** C++ multi-weight Beam Search + Weighted A* / Exact A* DAG pebbling & rematerialization optimizer with dead-node dominance pruning (`loads=7`, `stores=4`, `recomputes=None`, `instrs=72`).
- **Research thread:** #395
