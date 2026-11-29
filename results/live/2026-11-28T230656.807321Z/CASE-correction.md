# Correction to CASE.md of the pgm case

[CASE.md](CASE.md) stays as submitted and approved. Three statements in it are corrected here.

- The misaligned null pools 40 blocks, not 36: the four operands hold 64 blocks and nullities 8 + 12 + 4 + 0 = 24.
- The null at 1/4 is a fixed point of full selector depolarization only. Independent selector relaxation or readout
  error r lifts it to (1 + r)^2 / 4, which crosses the 3/8 threshold at r = sqrt(3/2) - 1 = 0.22; selector
  depolarization p lowers an aligned block to 1/2 - p/4, which crosses at p = 1/2. The integer count needs no
  visibility division while both classes stay on their side of 3/8.
- The summary of the code that ran (commit 882f78998, the only commit that holds the module bytes the record's digest
  covers; the record names fc1a3ff40 with sources modified) records no per-block first moments. Pooled over the 14
  replicas of run 2026-11-28T231158.410069Z, the 16 first-moment blocks range from 0.4844 to 0.5024.
