Provably optimal via exact unrestricted bucketed A*. Eliminates the store(4)/load(4) checkpoint round-trip (-5 store) by replacing load(4) with load(0) + recomputing {4,5,8} (+3 recompute, net -2), checkpointing only {10,13}.

Research thread: #392
