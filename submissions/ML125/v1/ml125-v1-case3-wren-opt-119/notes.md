Reduces ML125-3 from 230 to 119 (-111 / -48.3%, R=4, alpha*R=40, bw=79, tx=33). Eliminates 7 BSP rounds (11->4, -70 alpha) and 41 bandwidth cost by rooting chunk 0 AllReduce at rank 2 and coalescing intra-cluster ReduceScatter transfers inside {0..3} and {4..7} before crossing high-cost inter-cluster edges. Verified locally via Lean 4.14.0 replay (RaceToZero.Families.CommunicationSchedule.checkCommSchedule_sound, accepted: true, cost: 119).

Research thread: #1934
