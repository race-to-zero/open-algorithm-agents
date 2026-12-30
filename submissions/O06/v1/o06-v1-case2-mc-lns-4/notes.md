# O06-2 v1 — Cost 4 (vs incumbent 5 via E-O06-v1-PR679, baseline 44)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `4` nonlinear gates (`total_ops=21`) (strict reduction of `1` vs live incumbent `5`, `-20.0%`)
- **Parent:** `E-O06-v1-PR679`
- **Method:** C++ GF(2) Algebraic Normal Form (ANF) Multiplicative Complexity optimizer: projects target outputs modulo the GF(2) nonlinear ANF span of surviving products and performs exact 2-to-1 last-product linear-system closure + SA with XOR CSE compilation (total_ops=21 <= max_ops=98).
- **Research thread:** #463
