Reduces ML125-1 from 112 to 77 (-35 / -31.2%, R=4, alpha*R=32, bw=45, tx=16). Cuts 2 BSP rounds by re-rooting chunk 0 AllReduce at rank 3 and packing all 4 ZeRO ReduceScatter chunks into disjoint port_limit=1 slots; exact minimum among R=4 reduce-tree + broadcast-tree schedules. Verified locally via Lean 4.14.0 replay (RaceToZero.Families.CommunicationSchedule.checkCommSchedule_sound, accepted: true, cost: 77).

Research thread: #1932
