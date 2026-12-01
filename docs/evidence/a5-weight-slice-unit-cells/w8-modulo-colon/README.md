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
`1148de98ba2ee68b65bad8be61fac76b201e1d1e0386bc8b1c9dc578ff58da8f`) is kept on the compute workstation under
`~/archive/gororoba-quantum/a5-w8-modulo-colon-bases/` and is not retained here; it is attributable to this cell alone, unlike the shared file of A5-713.

## Resume

`run-resume.sh` waited for the first run's exit file and started `w8-nm-p32009-r10754.v4m-resume.sing` on exit 124
with the basis present. The resume script reads that basis in place of the saturation, prints `COLON round` with the
size and time of each colon round and saves each round's basis to a numbered checkpoint. It started within 60 s of
the first run's exit (2026-11-30T17:02Z, the time of the first run's `.exit` file; the start itself is not
recorded) under a second 12 h limit and exited 124 at 43,200 s, with a peak resident set of 1,127,368 KB.

- R1 holds. The output before the saturation equals the first run's apart from the timer values, and the loaded basis
  prints `STAGE basis_loaded size 1524` at 20 s and `CERT satstd_isSB 1 leading_u_bad 5`.
- R2 fails. The first colon round (one modulo colon and one standard basis of the quotient) ends at 27,249 s and prints
  `COLON round 1 size 1522`: the colon HS : u is strictly larger than HS, since the loop did not stop, and its basis
  has 2 generators fewer. The second round runs the remaining 15,951 s (4.4 h) without ending.
- R3 is not reached.

| Round | Basis generators | Ends at (s from resume start) | Wall of the round |
|---|---|---|---|
| 0 (saturated basis, loaded) | 1,524 | 20 | 20,609 s of satstd in the first run (timer 20,629 s at its end, 20 s of it before the saturation) |
| 1 | 1,522 | 27,249 | 27,229 s |
| 2 | not reached | cut off at 43,200 | more than 15,951 s, which includes writing the round-1 checkpoint |

The first run's 22,570 s in the colon is shorter than the 27,229 s round 1 takes here, so the first run was most
likely cut off inside its first round; this is an inference across two processes, since the first run prints no
per-round line. One round costs about 7.6 h on this host, and the record does not show how many rounds remain:
a shrink of 2 generators per round bounds nothing, because the loop ends when a round adds no new element, not when the
basis reaches a size. The round-1 basis `w8-nm-p32009-r10754.v4m-resume.colon-1.ssi` (55,334,061 bytes, sha256
`0fa9cf26f4e4ed1efe9757a01cd1605ebf26d145268617c615337d96dbab538e`) is kept beside the saturated basis; a further resume would start from it.

The direct Rees route with the modulo colon therefore does not finish the colon iteration in two 12 h runs of one
process here (the resume restarts the colon from the saved basis, so the distinct colon work is the resume's 43,180 s, about
12.0 h),
and the fiber cone stays decided by A5-066, A5-475, A5-608 and A5-609.

## Fiber of the partial colons

The red-team review evaluated the fiber stage on the two saved bases after both runs, and the computation was
reproduced on the compute workstation; no prediction preceded it, so it is post hoc. Each script is the resume script with its colon loop removed and its read pointed at a link to one saved
basis (`w8-nm-p32009-r10754.v4m-fiber-hs.sing` reads the saturated basis, `-fiber-colon-1.sing` the round-1 basis);
each finishes in about 150 s.

| Basis | FIBER minimal generators, dim, mult | outside_K | K_outside_fiber |
|---|---|---|---|
| saturated (1,524) | 136, 6, 50 | 0 | 28 |
| round 1 (1,522) | 144, 6, 50 | 0 | 0 |

Every generator has degree 2. `K_outside_fiber` counts elements of the reduced standard basis of K (193 elements, 49
of them above degree 2), not quadrics: the fiber image of the saturated basis spans 136 of the 144 dimensions of K in
degree 2, and 24 of K's 144 minimal quadrics lie outside it (a rerun of the fiber stage on the saturated basis with
`size(reduce(minbase(KQ), sLD))` printed; post hoc). K is the quadric relation ideal the script computes before the
saturation. The fiber map is a ring map, so it carries an ideal between H and its saturation H : u^infinity into the
fiber ideal L of the saturation: fib(HS) ⊆ fib(C1) ⊆ L. One colon round therefore lifts the fiber image from a proper
part of K to all of K and to nothing outside it. Equality with L needs the complete saturation, which neither run
reaches; L = K rests on A5-475 and A5-066.

Hypothesis, not tested: the round-1 basis is already saturated with respect to u, and round 2 was the closing check
(falsifier: a nonzero `reduce(QU, C1)` for the colon of the round-1 basis; cheapest test: one resume from the round-1
basis that prints the timer after `modulo`). The red-team review also names a single saturation of the homogenized
ideal, with a new variable ordered before u, as the route that removes the colon loop; The `satstd` help text in Singular 4.4.1's
`customstd.lib` reads: "The result is a standard basis of a partially saturated ideal wrt. the the variables in J.
If the I is homogeneous and the ordering dp, the result is completely saturated wrt. to the last variable". The cell's
ring has a `wp` ordering, and 6 of the 280 generators of H are homogeneous for its weights (printed by a rerun of
the script stage that builds H). That run is not made here.

`SHA256SUMS` lists the files of this directory.

Ledger row: A5-728.
