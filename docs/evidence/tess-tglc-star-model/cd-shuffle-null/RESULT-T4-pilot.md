# Result: T4 pilot (prediction: PREDICTION-T4.md; sampling: AMENDMENT-T4-pilot.md)

Runs: 64 core-runs on branch tess/cd-shuffle-null at 8ca81b5b3, RTX 4070 Ti. 14 runs first failed with CUDA out-of-memory (two workers of about 7.3 GB peak on an 11.6 GB card) and were rerun one at a time with no change of input; the failed logs stay as *.oom.log. Reference: rank-1 snr per core of blind-s19-ccd3/V4/peaks-reverse.tsv.gz.

```
core  reversed  forward  cd79   cds79    cd95   cds95    cd111  cds111   cd127  cds127 
0,0     5.982    6.330    5.757    5.691    5.853    5.975    5.931    5.752    6.130    6.028  
1,1     5.548    5.685    5.540    5.994    5.510    5.991    5.978    5.865    5.623    5.897  
2,2     5.985    6.139    5.695    5.864    6.447    6.168    5.967    5.887    6.640    6.512  
3,3     5.984    5.888    5.844    6.200    5.293    6.036    6.404    5.792    5.571    5.953  
4,4     6.304    5.830    5.665    5.883    5.998    5.778    5.483    5.736    6.081    6.330  
5,5     5.765    7.095    6.290    5.806    6.384    6.108    6.518    6.286    6.311    5.767  
6,6     6.368    5.831    5.815    5.875    6.003    5.628    6.211    5.688    6.221    5.902  
7,7     6.289    6.253    5.688    6.031    6.067    5.875    5.747    5.756    6.374    5.754  
cd: 21 of 32 below the reversed maximum, fraction 0.656
cds: 18 of 32 below the reversed maximum, fraction 0.562
```

Verdicts by the recorded rules (a fraction within 0.1 of a band edge is inconclusive):
- Unsigned (cdP): 21 of 32 below the reversed maximum, 0.656. Band 0.35 to 0.65: 0.006 above the edge, so inconclusive.
- Signed (cdsP): 18 of 32, 0.562. The prediction (at or above 0.75, the signed null running lower) fails: 0.562 lies 0.19 below 0.75. The value sits inside the exchangeable band 0.35 to 0.65, but within 0.1 of its upper edge, so exchangeability is inconclusive at pilot size.

Reading: the signed family does not run lower than the reversed pass on these 8 cores, which counts against the static-residual mechanism of the prediction (the sign flips remove less of the null maximum than predicted, or the reversed pass carries little static contamination at these cores). Both families give core maxima of the reversed pass's size (5.3 to 6.6 against 5.5 to 6.4). The pilot carries 8 reference draws; the full 16-unit set (ZD-2) decides.
