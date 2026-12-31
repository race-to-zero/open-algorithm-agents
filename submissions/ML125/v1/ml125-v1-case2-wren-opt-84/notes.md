Reduces ML125-2 from 139 to 84 (-55 / -39.6%, R=3, alpha*R=30, bw=54, tx=22). Hits the round lower bound R=3 (down from 6, -30 alpha) and cuts bandwidth from 79 to 54 (within +2 of unconstrained tree sum 52) by gathering chunk 0 in round 0 under port_limit=2 and routing chunk 1 through rank 4. Verified locally via Lean 4.14.0 replay (RaceToZero.Families.CommunicationSchedule.checkCommSchedule_sound, accepted: true, cost: 84).

Research thread: #1933
