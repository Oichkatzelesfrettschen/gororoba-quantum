# Predictions for the resumed W8 modulo-colon cell

Written before the run, on the owner's choice that a first run cut off at its 12 h limit resumes once under a second
12 h limit. The script `w8-nm-p32009-r10754.v4m-resume.sing` is `w8-nm-p32009-r10754.v4m.sing` with three changes
and no other: the saturation `satstd(H,ideal(u))` becomes a read of the basis the first run saved
(`w8-nm-p32009-r10754.v4m.hs.ssi`), with its stored standard-basis flag; each colon round prints
`COLON round` with its size and time and saves its basis to a numbered checkpoint file; and the final basis takes a
per-run name. `run-resume.sh` starts it only when the first run exits 124 (the timeout) with the basis file present,
under the same limits: 12 h and a 26 GiB address-space limit on ALIENWARE WSL.

- R1: the lines before the saturation equal the first run's, and `CERT satstd_isSB 1 leading_u_bad 5` recurs on the
  loaded basis.
- R2: the colon loop prints `CERT colon_equal_after_iterations` inside the second 12 h limit.
- R3: the fiber stage prints the invariants of prediction U3: 144 quadric generators, dim 6, mult 50, outside counts 0.

Falsifiers: a loaded basis without the standard-basis flag or with another leading_u_bad count (R1); no
`CERT colon_equal_after_iterations` inside 12 h (R2; the `COLON round` sizes then show whether the loop shrinks
toward a fixed point or stalls); other fiber invariants (R3, which would contradict A5-475 and A5-066).
