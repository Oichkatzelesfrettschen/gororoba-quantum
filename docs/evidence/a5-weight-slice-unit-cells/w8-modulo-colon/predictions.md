# Predictions for the W8 unit-replacement cell with the modulo colon

Written before the run. The cell is W8 -> N- at (32009, 10754), the script `../w8-12h/w8-Nm-10754.sing` of ledger row
A5-713 with two changes and no other: the colon `QU=quotient(HS,ideal(u));` becomes
`module MQ=modulo(ideal(u),HS); QU=ideal(matrix(MQ)); kill MQ;`, the modulo colon of the E8-bar v4 runs
(`../../a5-exceptional-fibers/working/runs/e8-rees-fibers-v3-open-cells/README.md`, "Modulo colon"), which computes the
same ideal HS : u for the principal ideal (u); and the two checkpoint files take per-cell names. The cell runs alone on
the compute workstation (ALIENWARE WSL, 32 hardware threads, 54 GiB visible) under a 12 h timeout and a 26 GiB
address-space limit, the limits of A5-713.

- U1: every line before the saturation (REL, GEN, UNIT, CERT unit_identity_bad, K quadrics, CERT pivot) equals the
  retained `../w8-12h/w8-Nm-10754.out`, and `CERT satstd_isSB 1 leading_u_bad 5` recurs, with 1,524 generators.
- U2: the colon iteration ends inside the limit and prints `CERT colon_equal_after_iterations`.
- U3: the fiber stage prints `FIBER bound 0 minimal generators 144 dim 6 mult 50`, 144 generator degrees equal to 2
  and `FIBER outside_K 0 K_outside_fiber 0`: L = K, as A5-475 proves over Q(i) on the weight slice and A5-066 modulo
  32009 on the header slice.

Estimate: the satstd stage took 19,377 s in A5-713 (four cells at once on a 16-vCPU VM); the modulo colon took 4 h 42
min to 7 h 22 min on the E8-bar cells. The deadline is 12 h.

Falsifiers: a pre-saturation line that differs from the retained output (U1); no `CERT colon_equal_after_iterations`
inside 12 h (U2, and then the modulo colon does not rescue this cell); a FIBER line with other invariants or a nonzero
outside count (U3, which would contradict A5-475 and A5-066 and needs a separate investigation before any claim).
