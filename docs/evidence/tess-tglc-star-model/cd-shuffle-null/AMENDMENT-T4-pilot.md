# Amendment to PREDICTION-T4.md: pilot sample (sampling only)

Written 2026-12-22T01:52:41.785Z, after the timing run of core 3,4 (cds67: 128 s wall, 3.5 GB resident on the RTX 4070 Ti; core 3,4 is outside the test set) and before any test-set run. Bands and statistics stay as PREDICTION-T4.md states them.

Pilot: the same 8 diagonal cores, units m = 4, 8, 12, 16 (p = 79, 95, 111, 127), unsigned and signed: 64 core-runs, two workers of 3 threads. Pooled comparisons: 32 per family over 8 reference draws. The full 16-unit set runs after the narrow null frees the GPU; the pilot verdict stands as a pilot, and the full set decides.
Note: unsigned p = 127 reverses the first 128 bins (XOR with 2^7 - 1), the closest unit to the reversed pass.
