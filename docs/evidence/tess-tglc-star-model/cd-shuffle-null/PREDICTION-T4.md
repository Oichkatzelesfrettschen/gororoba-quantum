# Prediction: Cayley-Dickson shuffle nulls against the reversed pass, CCD 3 V4 (T4)

Written 2026-12-22T01:50:06.109Z before any shuffle run on data. Code: branch tess/cd-shuffle-null at 8ca81b5b3 (modes cdP and cdsP of blind_search_ccd.py search3; the shuffle acts on the per-bin score images after the V4 background).

Inputs: sector 19 camera 1 CCD 3, V4 background, the 140-bin cube on the build host. Cores: the diagonal (0,0) to (7,7), 8 cores. Units: p = 63 + 4m for m = 1 to 16 (67 to 127), each unsigned (cdP) and signed (cdsP): 256 core-runs. Timing runs on core 3,4 only, outside the test set.
Reference: the rank-1 snr of each core in blind-s19-ccd3/V4/peaks-reverse.tsv.gz (the accepted null) and peaks-forward.tsv.gz.
Statistic: for each core and family, the fraction of the 16 realization maxima below that core's reversed maximum; pooled over the 8 cores (128 comparisons per family).

Predictions:
- Unsigned (cdP): pooled fraction between 0.35 and 0.65, so the unsigned shuffle behaves as the reversed pass does (both keep static residuals). Against: outside that band.
- Signed (cdsP): pooled fraction at or above 0.75, since sign flips cancel the static residual part the reversed pass keeps, so the signed null runs lower. Against: a pooled fraction in 0.35 to 0.65 makes the signed family exchangeable with the reversed pass and a direct larger null; below 0.35 means the signed shuffle adds structure (sign flips correlated with a systematic).
Sampling: 8 cores, 16 units per family; the per-core fractions share the core's reversed maximum, so the 128 comparisons per family carry 8 independent reference draws. A pooled fraction carries roughly +-0.17 at 95 percent from the reference draws alone; a result inside 0.1 of a band edge counts as inconclusive.
