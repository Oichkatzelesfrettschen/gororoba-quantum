# Review of the plate-realism record

The change adds the [plate-realism record](../../../evidence/cataldo-plate-realism/README.md): zero-temperature
Lifshitz factors of plasma-model gold, Drude-model gold and silicon, the energy-to-mass gain of a coated-disk
perforated sheet on two sheet models, and the literature inputs of the engineering budget beside their sources, after
a [prediction record](../../../evidence/cataldo-plate-realism/prediction.md) committed before the script existed. Its
tier is T3: the tier script reads 1922 changed lines and a gate file, and the change declares hard numerics. The
standing pair read [one brief](brief.md) on head 319981306: `codex` (gpt-6.2-sol, high, read-only sandbox,
connected apps, plugins and every MCP server off) and `agy` (`gemini-4-neon-high`, sandboxed), both limited to
reading and hand algebra, with computations requested from the orchestrator. `codex` ended with status 0. The `agy`
run script ended with status 5 because another session created the worktree `finite-ledger-checks` during the run,
which wrote one `config.worktree` file and nothing else (the state file lists that file and its stat line); the
run was not repeated, and the worktree under review stayed clean at 319981306.

Both reviewers confirmed by hand the Lifshitz kernels and their substitution, the half-space and sheet amplitudes
from the boundary conditions, the unit conversions of the three plate models against their pages, the coated-disk
algebra, the break-even exponent and its limits, every E2 range cell, and every E7 page value. Neither moved a
written string; `--check` passes on the repaired script against the unchanged factors.json.

## Findings and dispositions

The eight ranked findings of `codex`, the five of `agy`, their missing controls, conjectures and requests map onto
39 items: 34 fixed or confirmed, 2 boundaries, 1 refuted in part, 1 needing no change and 1 open.

| # | Finding | Reader | Disposition |
|---|---|---|---|
| 1 | Homogenization stated as a property of a physical sheet: the static coated-disk value carries over only under screening and small-curl conditions (`c_max` far below `a / max(1, W)`), TE modes of a weak sheet are unscreened, and the coated-disk arrangement has no single period, so no bound of order period over gap follows | codex, agy | fixed: README E3 geometry and Scope, script docstring |
| 2 | The `fill_for_conductance` mutant is called the independent-patch limit; in that limit registered masks keep the gain at 1 and independently placed masks give `f` | codex | fixed: README Scope, note row E3 |
| 3 | The largest plasma-sheet gain is set against the graphene deficit, though each gain multiplies its own model baseline | codex | fixed: README E3 verdict, note row E3 |
| 4 | "Both rules enclose its gain under 1" encloses the finite quadrature sums, not the integral | codex | fixed: wording; the independent float integrator test puts the gain at 0.9999905 and requires it in (0.99999, 1) |
| 5 | The cut at K = 33 is left unbounded in the text | codex, agy | fixed: with every `|r_p|` at most 1 the omitted parts lie below 5e-26 and 1.1e-24 (hand derivation, arithmetic rechecked), stated in the README and the docstring |
| 6 | The script docstring infers processor-independent bytes from the absence of floats | codex | fixed: sentence removed; the Replay section names each platform measured |
| 7 | `ideal_over_sheet` bypasses the two-rule agreement | codex, agy | fixed: written through `both_derived`; the string is unchanged |
| 8 | The Drude TE branch point approaches s = 0 with K; an independent integration should vary the endpoint treatment | codex | fixed: agy bounded the strip `[0, 2^-20]` below 1e-10, and the float integrator in `s = u^3` reproduces every string (test) |
| 9 | Appendix B values 0.55, 0.60 and 0.49 at 0.1 um read as gold | codex | refuted in part: appendix B and table B1 treat copper (Lambrecht and Reynaud p. 8, "APPENDIX B: THE CASE OF COPPER"); the surviving point, a spread of up to 10 percent between optical-data treatments, now stands in the README |
| 10 | The interband attribution is stated as the explanation, the sign is extrapolated to 10 and 30 nm, and a real-frequency reflectivity sentence lacks a sign rule | codex | fixed: inference and hypothesis labels, the fixed-response condition, and the real-frequency sentence rewritten |
| 11 | The constant conductance is said to cover gaps above 66 nm, though the integral samples every frequency | codex | fixed: README and note call the factor a constant-conductance model value and the 5.9e19 a model estimate |
| 12 | Lee et al. are cited to the published abstract while the `[P]` legend and the plan criterion say opened page | codex, agy | fixed: on the owner's instruction the article was fetched (Sci-Hub step of the documents route, publisher PDF, sha256 50b9ab52890f), and the values stand beside pp. 386 and 388 |
| 13 | The 130 GPa needs its thickness convention | codex | fixed: p. 388 gives the 130 GPa at the effective thickness 0.335 nm, which p. 386 takes as the graphite spacing; the E7 row says so |
| 14 | `validate` accepts empty or repeated gold lists and repeated rows, and leaves the controls, rule, inputs, `ideal_over_sheet`, the break-even string, the graphene pair of factors and the gain-exponent consistency unchecked | codex, agy | fixed: each gets a `require`; 11 new refusal cases in the test file |
| 15 | A rounded exponent that ties the rounded break-even exponent would mask a side of 1 | agy | fixed: a tie is refused |
| 16 | The dip message names W = 0.1 and 10 while the minimum sits at W = 1 for three fill fractions | agy | fixed: the message states the compared cells |
| 17 | The outcome table omits the magnitude miss of the Drude rows at 3.0 um (0.0126, 0.0125 against 0.01) | codex, agy | fixed |
| 18 | The predicted force-weight mutant ran as a copy of the finished force factor | codex | fixed: mutant `energy_weight` (`K^3` in the energy integral) added; both run |
| 19 | "0.008 too high" and "breaks even from below" | codex | fixed: 0.0076 above the lower end; "falls just below break-even" |
| 20 | Subject of commit 927d1c95c runs to 75 characters and its body opens without a subject | codex, agy | boundary: history keeps its bytes, since a rewrite needs a forced push; every body line meets the 72-column rule |
| 21 | The body of commit 319981306 overstates the reconciliation and the Lee citation and carries no evidence sentence | codex, agy | boundary: the tracked text is corrected and this record carries the correction |
| 22 | The E2 verdict needs its model qualifier | codex | fixed |
| 23 | The map row says opened pages for every input | codex | fixed: "opened pages and one published abstract" |
| 24 | The half-space amplitude test at `s = 1` separates neither channel nor the power of `s`, and checks containment alone | codex, agy | fixed: `eps = 13`, `s = 1/2`, values 1/9 and 121/225, and a width check |
| 25 | The README describes the tests as refusals of each mutant | codex | fixed: the Replay section lists what the 36 tests hold |
| 26 | The `no_te` branch of the half-space is dead in the self-test | codex, agy | fixed: `no_te` also runs on a constant permittivity |
| 27 | A missing `2 pi` or unit error in the Drude rate or the silicon resonance passes the self-test | codex, agy | fixed: a test evaluates each permittivity at its own frequency, formed apart from `plate_spec` |
| 28 | The plasma-sheet code path has no analytic control | agy | fixed: `eta_F / eta_E` within 1e-3 of 5/6 at W = 0.001, refusing mutant `conductance_without_s` |
| 29 | A panel-by-panel moment check would catch swapped panel weights | codex | fixed by another route: the float integrator on global rules fails on any panel error that moves a written string |
| 30 | "Strings and booleans" omits the integers of the rule block | agy | fixed |
| 31 | "`p` rises above 1/2 between W = 0.01 and W = 1" is false at W = 1, f = 0.9 | agy | fixed: the README states each strength, and `validate` requires each side |
| 32 | The note says "77 percent (gold)" and extends the upper bound to the 1 nm and 0.335 nm rows | agy | fixed |
| 33 | Self-reference in README lines 70 and 119 and the script docstring | agy | fixed; prediction.md keeps its bytes (boundary) |
| 34 | Conjecture: the TM slope lies below 1/2 at every W and the TE turn-on lifts `p` above 1/2 | codex, agy | confirmed: float integrator at W = 0.1 against 9W/11, TM 0.4799, TE 1.650; README mechanism paragraph and a test |
| 35 | Conjecture: a positive sheet under constant rescaling has slope in (0, 2), so gains lie in `(f / (2 - f)^2, 1 / f)` | codex, agy | stated as a hand derivation; the oscillator sheet reaches 3.994 between lambda = 1e-3 and 5e-4 (test) |
| 36 | Conjecture: relaxation `S = W / (Omega + Gamma)` turns the gain into a loss once Gamma reaches `sqrt(W)` | agy | held on the tested cells (probe below); one README sentence; no record holds a relaxed sheet |
| 37 | Request: an independent quadrature | codex, agy | run under the prediction below; I1 to I5 held; kept as a bounded test |
| 38 | Request: a replay with tabulated optical data of gold | codex, agy | open: needs a licensed optical table and declared extrapolations, a new probe outside the acceptance of this step |
| 39 | Request: an arm64 replay | codex, agy | run under emulation (prediction below); bytes equal; native arm64 stays with the hosted arm lanes |

## Predictions recorded before the follow-up runs

### Independent float integrator

Recorded 2026-12-11T21:22:16Z, before the run. The integrator is the one the first local reviewer requested: NumPy and SciPy
floats, global Gauss-Legendre rules of 192, 384 and 768 nodes in the coordinates K = t^2/(1 - t) and s = u^3, an
unbounded K range, and no code shared with scripts/cataldo_plate_realism.py.

- Claim under test: each written digit of docs/evidence/cataldo-plate-realism/factors.json is right for its stated
  model, and the plasma-sheet gain at W = 0.1 and fill 9/10 lies below 1.
- Baseline: the record at sha256 02c08c0f463f18604453064c1ed5e745b7574cb52444804016efc4fa5cd45dd6.
- I1. For each of the 14 distinct half-space models (gold plasma and gold Drude at 10, 30, 100, 300, 500 and 3000 nm,
  silicon at 10, 30, 100 and 300 nm... the count is whatever the record lists), eta_E and eta_F at 768 nodes print
  the record's four-digit string, and the 384- and 768-node values differ by less than 1e-7 relative.
- I2. The gain at W = 0.1 and fill 9/10 is 0.99999 at five decimals at all three orders, and it moves by less than
  1e-7 between 384 and 768 nodes.
- I3. At W = 0.1 against 9W/11 the TM secant lies below 0.5 and the TE secant lies between 1.5 and 2.
- I4. The graphene sheet gives 5.383e-03 for both factors at 768 nodes.
- I5. A sheet of strength S = lambda Omega/(1 + Omega^2) gives an energy ratio between 3.9 and 4.0 for lambda 1e-3
  against 5e-4, a slope near 2 (the reviewer's example against a slope bound of 1).
- Counts against: a half-space string that differs, a gain at or above 1, a gain that moves by more than 1e-7, a TM
  secant at or above 0.5.
- Scope if it holds: one independent float integrator agrees at the written digits; it is an estimate, and no bound.

Outcome: I1 to I5 held. All 16 half-space models print the record's strings at 768 nodes, with a largest move of
1.37e-13 between 384 and 768 nodes; the gain at W = 0.1 and `f = 9/10` is 0.99999048 at all three orders, moving by
1.6e-15; the TM and TE slopes are 0.4799 and 1.650; graphene gives 5.383e-03 for both factors; the oscillator ratio
is 3.9938. The prediction's I1 counted 14 models where the record holds 16; the outcome reads all 16. The test file
keeps the integrator at 192 and 384 nodes.

### Emulated arm64 replay

Recorded 2026-12-11T21:05:42Z, before the run.

- Claim under test: the bytes of docs/evidence/cataldo-plate-realism/factors.json do not depend on the processor.
- Inputs: head 319981306 of branch cataldo-plate-realism-probes; linux/aarch64 under QEMU user emulation
  (qemu-aarch64 10.0.13, -cpu neoverse-n1) over the python:3.14.7-slim arm64 root file system; python-flint 0.9.0
  from its aarch64 manylinux wheel; one worker.
- Baseline: the x86-64 record, sha256 02c08c0f463f18604453064c1ed5e745b7574cb52444804016efc4fa5cd45dd6.
- Predicted: `--check` exits 0 and `--out` writes the same sha256.
- Counts against: a byte mismatch, a refused string (an enclosure across a rounding end or a rule disagreement), or
  a failed control.
- Scope if it holds: emulated aarch64 (QEMU softfloat and its integer paths); Apple silicon stays unread.

Outcome: held. `--self-test` passed in 256 s and `--out` wrote sha256
02c08c0f463f18604453064c1ed5e745b7574cb52444804016efc4fa5cd45dd6 in 1478 s, byte-equal to the retained record.

## Probe of the relaxed plasma sheet

An exploratory float probe of the third `agy` conjecture, outside the record: `S = W / (Omega + Gamma)` at W = 0.01,
gain `eta_E(g S) / (f eta_E(S))` on a 384-node global rule.

| Gamma | f = 0.9 | f = 0.5 | f = 0.1 |
|---|---|---|---|
| 0 | 1.0047 | 1.1534 | 2.2909 |
| 0.01 | 0.9976 | 1.0990 | 1.8709 |
| 0.1 | 0.9632 | 0.8871 | 0.9545 |
| 1 | 0.9174 | 0.6928 | 0.5607 |

Every tested cell with Gamma at or above `sqrt(W)` = 0.1 loses, so the gain of the lossless plasma sheet needs a
relaxation rate below the square root of its strength. A retained record of relaxed sheets would carry the claim.

## Hosted round

The hosted Codex round on head acbf9b969 raised one finding: the independent float integrator of the test file ran its
16 plate models at each order in a serial loop, which the repository guide rejects for independent CPU-bound items.
Fixed in 01ba137bb: the 32 cases run as module-level workers through `parallel.ordered_map`, and the test
takes `forced_pool` and requires one map of 32 items on a two-worker pool.

## Open item

A replay of the gold rows with tabulated optical data decides the inference of section E2. It needs an optical table
whose license permits use, its low-frequency extrapolation and its high-energy tail declared before the run, and the
dispersion relation of Lambrecht and Reynaud eq. 18.
