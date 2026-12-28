# Addendum 8: repeated blocks, a cached closure, and corrections to addenda 6 and 7

Written 2026-12-26 UTC, after the measurements it reports.

## Repeated coset blocks

A gadget's algebra acts block by block on the cosets u + V, and blocks from different gadgets are often the same tuple of
generator matrices. Hashing the bytes of each block's generator tuple:

| n | gadgets | blocks | distinct block tuples | repeat factor |
|---|---|---|---|---|
| 5 | 10353 (all) | 45485 | 2018 | 22.5 |
| 6 | 20000 (first of 88513) | 143036 | 3640 | 39.3 |

The repeat factor grows with n, so a closure computed once per distinct tuple saves more as n grows. The runner now
caches the gadget dimension under a key built from the sorted block tuples, and each block's image dimension under its
own tuple. The gadget dimension is not a sum of block dimensions, since blocks can share generators; the key covers all
blocks together. Control at n = 5: the cached runner on one worker reproduces every dimension count and every 8:28
count of the uncached run exactly, in 3.5 minutes, where the uncached run took 4.8 minutes on six workers.

## Corrections

- Addendum 6 counts 336 symmetries, which includes the translation u -> u xor 2^(n-1). Addendum 2 already measured that
  this translation changes algebra dimensions, so it cannot merge gadgets. The usable group has 168 elements, and the
  best-case reduced cost at n = 10 is about 3.6 CPU hours (addendum 7), not about 2.
- Addendum 6 was written after its measurements. Addendum 7 was written after its two timing attempts.
- "Exact modulo two primes" in addenda 2 to 4 means both primes agree. Such a value is a lower bound on the rational
  dimension, not a rational equality. Only the 504 blocks of addendum 5 are exact over the rationals.
- The counts of 9261 (n = 5) and 69277 (n = 6) in addenda 1 to 3 predate the 3-unit cycle fix. Addendum 4 supersedes
  them with 10353 and 88513.
