# E8-bar -> VB along the boost: plan and chart probe

Written before `boost_chart_probe.py` exists or runs (owner, 2026-12-01: "Plan + one probe", report before any long
job). Two questions stay open after A5-600 (twelve sampled w, one normal form modulo 32029; the function-field run
stopped at 4 h) and A5-602/A5-607 (the E8-bar pair is not stable under the boost derivation):

- **Constancy along the orbit:** is the slice fiber cone of E8-bar -> VB the same at every boosted basepoint g_w z0?
- **Ambient exclusion with the boost live:** do extra limits appear when the boost varies with the approach (the
  owner's framing: "boost variable kept live until after graph closure")?

## Probe (this change)

`boost_chart_probe.py` truncates the generic script of `boost_family.py` (the boosted point over F_32029(w), the
retained pivot) after the pivot Pfaffian and prints its value at the slice origin, a rational function P(w); it then
factors numerator and denominator over F_32029. A root of the numerator is a value of w where the retained chart of
A5-600 fails; a fiber question at such a value needs another pivot.

Predictions:

- B1: P(w) is a nonzero, non-constant rational function; its denominator is a power of w (the boost has 1/(2w)).
- B2: none of the twelve sampled values of A5-600 is a root of the numerator (each log reads
  `pivot_pfaffian_at_origin_nonzero 1`), and P(1) equals the pivot value of the retained script at w = 1.
- B3 (hypothesis from the retained logs): the frame scalars of A5-600 agree at w and -w (3 and -3) and at 1 and
  9115 (a root of -1); if P carries the same symmetry, P(w) is a function of w^2, or of w^4.
- The root set itself is unknown before the run.

Falsifiers: P identically zero or constant; a sampled value among the roots; P(1) different from the retained value.

## Probe result (2026-12-01, compute workstation, 3.8 s, 95 MB)

[boost-chart-probe.json](boost-chart-probe.json): modulo 32029, P(w) = (-10951 w^4 + 2342) / w^2 = 2342 (9 w^4 + 1) / w^2.

- B1 held: P is non-constant, with denominator w^2.
- B2 held: P(1) = 23420 equals the value of the point script at w = 1, and none of the twelve sampled values is a root.
- B3 held: P is even in w (P(iw) = -P(w), consistent with the equal frame scalars at 1 and 9115).
- The numerator has no root in F_32029: w^4 = -1/9 has no solution there. Read in characteristic 0 (a rational
  reconstruction of one modular result, a hypothesis until a second prime or Q(i) confirms it), the retained chart of
  A5-600 fails exactly at the four complex values w^4 = -1/9 (|w| = 3^(-1/2), arguments pi/4 + k pi/2) and at w = 0, so
  no real boost w > 0 leaves the chart; step B is needed only at those four complex values.

## Exact check (predictions written before it runs)

`boost_chart_probe.py` also builds the boosted basepoint exactly over Q(i)(w) from the same construction (the
retained split point, the boost u -> c u + s v, v -> s u + c v with c = (w^2 + 1) / (2w), s = (w^2 - 1) / (2w), the C
basis and phases of `weight_slice_fiber_relations`, the retained pivot) and computes the pivot Pfaffian at the slice
origin with SymPy.

- B4 (committed in 4ecc4e43a, before the exact run): over Q(i), P(w) = kappa (9 w^4 + 1) / w^2 for one nonzero constant kappa in Q(i), and its reduction with
  i = 9115 modulo 32029 equals the modular P(w) above. Falsifier: another numerator factor, or a reduction that differs.

Result: B4 held. Over Q(i), P(w) = -27 i (w^2 - i/3)(w^2 + i/3) / (2 w^2) = -(3i/2)(9 w^4 + 1) / w^2, and its
reduction with i = 9115 equals the modular P(w) up to the scalar (`B4_reduction_matches`). So the Schur coordinates of
A5-600 on the retained pivot are defined exactly for every w with w != 0 and 9 w^4 + 1 != 0, every real boost w > 0
included (4.4 s, 95 MB). Slice transversality at the boosted point and the 10-generator selection also vary with w and
are not computed here. The probe says those coordinates stay defined; it says nothing about whether the fiber cone stays the same, and the
factor 9 w^4 + 1 governs the chart, not necessarily the fiber (owner, 2026-12-01).

## Plan after the probe (not run here)

Owner order (2026-12-01): the live-boost question first: a redundancy and transversality check of the boost direction
at w = 1, a few coupled arcs (w - 1 paired with the transverse approach at several orders) as pilots, graph closure
before setting w = 1 with the source-stratum conditions kept, kernel planes compared in one ambient coordinate system,
and the ninth-coordinate run once only if those do not decide; a few fixed-boost point checks for an early
counterexample, not a full interpolation campaign.

| Step | Claim it decides | Cost from retained timings | Falsifier |
|---|---|---|---|
| A. Exceptional values | the chart of A5-600 at the roots of P | the probe, seconds | none needed |
| B. Second pivot at the roots | the fiber cone at an exceptional w, on a pivot nonzero there, calibrated at w = 1 against 21 quadrics, dimension 4, multiplicity 7, primes of degree 3 and 4 | 11 s a point (A5-600) | a calibration that misses the retained invariants |
| C. Interpolation in w | constancy of the degree-2 relations for general w, from point runs at enough values to bound the degree in w of each normal-form coefficient (status note T2) | 11 s a point times the degree bound | a coefficient whose interpolant fails at a fresh point |
| D. Boost as a ninth slice coordinate | ambient exclusion with the boost live: the fiber cone of the pair on a slice that contains the boost direction, at w = 1 | like A5-597, about 6 to 10 min at 1.4 GB | a transversality determinant of zero, or a fiber cone that differs from K2 in a way the boost can explain |
| E. Controls | W8, Iso, X+, X- through the same pipeline, which A5-603 shows constant along the boost | as each step | a control that varies |

The owner chose the live-boost question for the next step (order above).
