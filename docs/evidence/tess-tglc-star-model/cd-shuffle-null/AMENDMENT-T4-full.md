# Amendment: full T4 on fresh cores (written 2026-12-22T03:00:37.683Z, before any t4-full score is read)

Reason (design defect, found in review of the pilot design): each core contributes one reversed maximum R_c, so the pooled fraction over units converges to the mean of F(R_c) over the cores, not to 0.5. Under exchangeability that mean over 8 cores has sd sqrt(1/(12 x 8)) = 0.10 whatever the unit count, so the 0.35 to 0.65 band of PREDICTION-T4.md is about +-1.5 sd and the 8 diagonal cores cannot decide. The 32 runs that started under t4-full.sh (units 67 and 71, both families, the 8 diagonal cores) stay as logs and are not scored; their scores were not read before this record.

Design:
- Cores: the 56 off-diagonal cores (i, j), i != j, of CCD 3 V4, which no pilot run used; reference R_c is the rank-1 snr of that core in blind-s19-ccd3/V4/peaks-reverse.tsv.gz.
- Units: p in {9, 37, 83, 121}, unsigned (cdP) and signed (cdsP): 56 x 4 x 2 = 448 runs, one at a time on the RTX 4070 Ti. The claim covers these four units only; the other units stay untested.
- Statistic per family: the count k_c of the 4 null maxima below R_c, pooled as the mean of k_c / 4 over the 56 cores. Under exchangeability of the 5 maxima at a core, k_c is uniform on 0 to 4, so the pooled mean is 0.5 with sd sqrt(0.125 / 56) = 0.047.
- Bands: exchangeable (holds) if the pooled mean lies in 0.5 +- 0.094 (2 sd); not exchangeable (fails) outside 0.5 +- 0.141 (3 sd); inconclusive between. Above 0.5 reads as null maxima running lower than the reversed pass, below 0.5 as higher. A second reading, reported and not scored: the histogram of k_c against the uniform 11.2 per bin.

Revised hypotheses (the pilot's signed prediction, at or above 0.75, failed at 0.562 and stays failed):
- H-u: the unsigned family is exchangeable with the reversed pass (holds band).
- H-s: the signed family is exchangeable with the reversed pass (holds band). Against: a pooled mean in the fails band, in either direction.

Scope of use: a family that holds supplies at most 127 units at 140 bins (units p >= 128 leave at most 24 of 140 bins and are refused), 127 x 64 = 8,128 null core maxima per CCD-level test: 64/(64 + 8,128) = 1/128 per test, 0.0625 over 8 tests, short of 0.05. Both families together give 0.031 only if their maxima are exchangeable with each other as well, which this design does not test.
