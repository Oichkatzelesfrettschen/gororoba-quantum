# Erratum to AMENDMENT-T4-full.md (written 2026-12-22T03:30:22.620Z, before any t4-full score is read)

Line 3 of the amendment gives the pilot's pooled-fraction sd over 8 cores as sqrt(1/(12 x 8)) = 0.10 "whatever the unit count". With one reversed maximum and n exchangeable unit maxima, the number of unit maxima below it is uniform on 0..n. The fraction then has variance (n+2)/(12 n), and the 8-core sd is sqrt((n+2)/(96 n)): 0.125 at the pilot's n = 4 and 0.108 at n = 16. The 0.10 figure is the large-n limit. The conclusion stands: 8 cores cannot decide.

The amended design's thresholds are unchanged. k_c is uniform on 0..4, Var(k_c/4) = 0.125, and the mean over 56 cores has sd 0.047. The result record also reports the between-core correlation of k_c, since neighbouring cores share input margins.
