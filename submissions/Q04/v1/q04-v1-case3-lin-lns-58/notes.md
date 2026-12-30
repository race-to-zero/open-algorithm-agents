# Q04-3 v1 — Cost 58 (vs incumbent 59 via E-Q04-v1-PR1306, baseline 108)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `58` add/sub ops (`ops=58`, `max_register_l1=8`) (strict reduction of `1` vs live incumbent `59`, `-1.7%`)
- **Parent:** `E-Q04-v1-PR1306`
- **Method:** C++ seeded LinearDAG optimizer combining MFFC exact 1/2-op Meet-in-the-Middle rewriting with sub-DAG rip-up-and-reroute LNS and L1-bounded add/sub synthesis.
- **Research thread:** #835
