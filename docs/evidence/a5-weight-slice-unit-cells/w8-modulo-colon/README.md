# W8 unit-replacement cell with the modulo colon

The cell W8 -> N- at the root 10754 of -1 modulo 32009, the script `../w8-12h/w8-Nm-10754.sing` of ledger row A5-713
with two changes: the colon `QU=quotient(HS,ideal(u));` becomes the modulo colon of the E8-bar v4 runs,
`module MQ=modulo(ideal(u),HS); QU=ideal(matrix(MQ)); kill MQ;`
([E8-bar v3 open cells](../../a5-exceptional-fibers/working/runs/e8-rees-fibers-v3-open-cells/README.md)), which
computes the same ideal HS : u; and the checkpoint files take per-cell names. The four A5-713 cells are two
computations ([w8-12h](../w8-12h/README.md)), so one cell tests the method. The fiber cone of W8 is already decided
(A5-066, A5-475, A5-608, A5-609), and this record tests only whether the modulo colon finishes the direct Rees route.

Predictions came before each run: [predictions.md](predictions.md) for the first run,
[predictions-resume.md](predictions-resume.md) for the resume. Each run ran alone on the compute workstation
(ALIENWARE WSL, 32 hardware threads, 54 GiB visible) with Singular 4.4.1 under a 12 h timeout and a 26 GiB
address-space limit, the limits of A5-713.

## First run

`run.sh` started 2026-11-30T05:02:46Z (`started.utc`) and exited 124 at 43,200 s (`.time`, `.exit`), with a peak
resident set of 1,129,248 KB.

- U1 holds. Every line before the saturation equals `../w8-12h/w8-Nm-10754.out` apart from the timer values, and the
  saturation prints `STAGE rees_std_done size 1524` at 20,629 s and `CERT satstd_isSB 1 leading_u_bad 5`.
- U2 fails. The colon iteration ran the remaining 22,570 s (6.3 h) without printing
  `CERT colon_equal_after_iterations`. The modulo colon does not finish this cell inside the A5-713 limit, as the
  quotient colon did not.
- U3 is not reached.

The saturated basis `w8-nm-p32009-r10754.v4m.hs.ssi` (55,343,989 bytes, sha256
`1148de98ba2ee68b65bad8be61fac76b201e1d1e0386bc8b1c9dc578ff58da8f`) stays on the compute workstation and is not
retained here; it is attributable to this cell alone, unlike the shared file of A5-713.

## Resume

`run-resume.sh` waited for the first run's exit file and started `w8-nm-p32009-r10754.v4m-resume.sing` on exit 124
with the basis present. The resume script reads that basis in place of the saturation, prints `COLON round` with the
size and time of each colon round and saves each round's basis to a numbered checkpoint. It started at
2026-11-30T17:03Z under a second 12 h limit.

- R1 holds. The output before the saturation equals the first run's apart from the timer values, and the loaded basis
  prints `STAGE basis_loaded size 1524` at 20 s and `CERT satstd_isSB 1 leading_u_bad 5`.
- R2 and R3: running.

Ledger row: A5-728.
