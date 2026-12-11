# Review record: cd-falsifier-records

The change retains three small checks, each with a prediction written before its run, a replay mode and a gate:

1. [cd-alternativity-hessian-law](../../../evidence/cd-alternativity-hessian-law/README.md): at the L-BFGS maximizers
   of R(a) = tr M_a^2 / |a|^4 the lowest tangent Hessian eigenvalue equals -4 (R - 8) at d = 128 and 256, with tangent
   nullity 11; two doubling lifts of maximizers are exploratory and leave the doubling lead untested.
2. [a5-twist-invariant-form, Hermitian section](../../../evidence/a5-twist-invariant-form/README.md): exact ranks at
   k = 3 give dim H(Q) = 1 at Q = I and 3 I and 0 at four other complex diagonal twists, in agreement with A5-745 when
   scalar reads as real scalar.
3. [cd-astro-nulling, predicate section](../../../evidence/cd-astro-nulling/README.md): on 12000 integer sedenions the
   left nullity is 4 exactly when Re p = Re q = 0, |p| = |q| and <p, q> = 0 and 0 otherwise, and the right nullity
   equals the left.
4. The retained records replay from their scripts, the predictions precede the runs they test, and the neighbor
   `cd-alternativity-moment-max/record.json` keeps its bytes.

- Tier: T3 by `workspace/review_tier.py` (over 300 changed lines; QRNG ledger and gate entries).
- Readers: `codex` (gpt-6.2-sol, medium) and `agy` (Gemini 4 Neon, medium), on one brief with the four claims,
  read-only. Their reports reproduced the replays on the pinned interpreter.
- Fixing commit of every accepted finding: 980ff0c9a.

| # | Reader | Finding | Verdict | Disposition |
|---|---|---|---|---|
| 1 | codex, agy | The sedenion script's seed literal had no entry in the QRNG ledger; `ci/seed_provenance.py --check` failed with "0 accounted" | accepted | the seed is the value of index 301 of the ANU draw of 2026-11-28, allocated in `allocations.json`; the derived streams use `SeedSequence` spawn keys; the record was regenerated; the checker reports every literal accounted (980ff0c9a) |
| 2 | agy | The Hessian script reused the neighbor's seed constant through an attribute, which the literal scan misses, though d = 128 and 256 are a new job that needs its own draw | accepted | the seed is the value of index 300 of the same draw, allocated; PREDICTIONS.md states the change (980ff0c9a) |
| 3 | agy | `--check` failed on the gate command: `top_max`, a near-zero termination residual, was compared within 1e-6 absolute, and numpy was imported before the single-thread defaults | accepted | the residual-like numbers moved under `observed` and enter the record as flags (`excess_within_cap`, `law_within_tol`, `top_within_tol`) that the replay compares exactly; the thread defaults are set before the numpy import; the replay passes (980ff0c9a) |
| 4 | codex | The replay accepted `observed: null`, a law deviation of 9.99e-7 in place of 2e-11, and had no criterion for the near-critical first lift | accepted | `observed` and `platform` are compared by shape (keys, list lengths, scalar kinds); the deviation is a flag; `e_d_critical` counts the first lift's tangent gradient norm at most 1e-4; the self-test rejects a flipped flag, a nulled observation, a missing key and a drifted prediction, and accepts changed observations (980ff0c9a) |
| 5 | codex, agy | The prediction history overclaimed: the scratch prediction held neither H4 nor the 1e-9 cap, the reach and nullity tolerances, and both scratch lift predictions (R = 4 R - 8) failed on maximizer inputs; the map row said "predictions committed first" while prediction and record share a commit | accepted | PREDICTIONS.md separates what the scratch prediction held from what the record added, states that both lift predictions failed, and says "written before the run"; the map row now reads "predictions written before the retained run". Git cannot date the first inspection (980ff0c9a) |
| 6 | agy | PREDICTIONS.md named a pool row of the private infrastructure repository | accepted | the sentence names the lead and the maps tested (980ff0c9a) |
| 7 | codex | The Hermitian prediction asserted the block reduction a (Q A_u - A_u conj(Q)^T) without deriving it for the Hermitian form | accepted | the text calls the expectation a hypothesis from the real case, states what the scalar equation forces, and leaves the exact ranks to decide each case (980ff0c9a) |
| 8 | codex, agy | The Hermitian verdicts passed with a case or a whole group missing, and their ids disagreed with G1 to G4 of the prediction | accepted | verdicts G1 to G5 follow the prediction and require exactly the six named cases; the self-test fails on an empty record, on each dropped case and on four mutated rows; the record was regenerated (980ff0c9a) |
| 9 | codex | The sedenion class verdict checked the total and the predicate class only, so a short or misclassified violation class passed; the prose omitted the 0.55 zero mask and the zero-vector rejection | accepted | each class stores how many samples hold each condition, and K4 requires the exact pattern per class and 2000 samples; the self-test fails on an empty record, a short class and a swapped class; the prediction and README state the mask (980ff0c9a) |
| 10 | codex | The float record named no producing platform though the exemption blames the BLAS | accepted | the record carries `platform` (CPU model, numpy dispatch targets, OpenBLAS core), shape-compared (980ff0c9a) |
| 11 | codex | The claim said "excess at most 1.8e-12" below the retained 1.8189894e-12 | accepted | the regenerated record gives 3.6e-12, and the claim says "at most 3.7e-12" (980ff0c9a) |
| 12 | agy | The unescaped `|p|` and `|q|` split a Markdown table row | accepted | the pipes are escaped (980ff0c9a) |

## Summary

Twelve findings, all accepted, none refuted. Findings 1 to 4 and 8 to 10 were weaknesses of the checks themselves: a
seed outside the ledger, a replay that failed on a noise float and accepted corrupted observations, and verdicts that
passed with missing cases. Each of those got a fix and a self-test case that fails on the broken input. Findings 5 to 7,
11 and 12 corrected text to what ran. The scientific verdicts survived the regeneration: the law -4 (R - 8), the nullity 11, the six Hermitian dimensions and
the 12000 sedenion nullities came out unchanged. The exploratory lift measurements and the noise-level numbers changed with
the seed and carry no cross-seed tolerance (the first d = 16 value of R(q) / R(a) for the second lift moved from 2.22 to 2.05).

## Conventions of neighbor records (second round)

The coordinator asked whether a new result under an existing record gets its own findings-ledger row, and whether neighbor
scripts carry pytest files or self-test gates. The source answers:

- **Ledger rows.** `docs/evidence/a5-exceptional-fibers/ledger.tsv` holds one row per claim of the A_5 fiber program.
  The commit that added a new finding of the twist family (`205127221`, the phase reference) added a row, a gate pair,
  a README, a result and a pytest file together. Commits that only confirmed or sharpened a row (`d4f02ba4e`,
  `5bb84561c`) edited the existing row (`ledger.tsv | 2 +-`). Row A5-753 already states the Hermitian criterion over
  C at k >= 3, so the six-case exact check confirms it and enters that row's basis and evidence columns; a new row would
  restate A5-753. `ledger.py --check` (exit 0) requires each evidence path to exist, which both new paths do. The
  Hessian law and the sedenion predicate belong to the `cd-*` records, which no ledger row cites (zero rows mention
  `cd-alternativity` or `cd-astro-nulling`), so they carry research-state claims only, as their neighbors do.
- **Pytest files.** Every neighbor record script has one: `test_cd_alternativity_moment_max.py`,
  `test_cd_alternativity_four_block.py`, `test_cd_astro_nulling.py`, `test_a5_twist_invariant_form.py` and
  `test_a5_twist_phase_reference.py`. The branch adds `test_cd_alternativity_hessian_law.py`,
  `test_cd_sedenion_nullity_predicate.py` (both under `tests/scripts`) and `test_a5_twist_hermitian_form.py` (under
  `tests/gororoba_quantum`, with its twist neighbors), on bounded fixtures: controls, mutated verdicts, the comparator.
- **Self-test gates.** The a5 twist scripts carry a gate that runs `--self-test` plain and under `-O`
  (`core-a5-twist-invariant-form-self-test`, `core-a5-twist-phase-reference-self-test`); the Hermitian script gets
  `core-a5-twist-hermitian-form-self-test`. The `cd-*` scripts take no own gate: `tests/test_cli_self_tests.py` lists
  `cd_astro_nulling.py` and its extension in group 9, whose gate `core-self-test-09` batches self-tests that no claim
  cites and whose command is plain `--self-test`; the Hessian and sedenion scripts join group 9.
- **Pinned ledger bytes.** The sha256 of `ledger.tsv` in `observation.json` and in the plan contracts differs from the
  digest of the file on main, so no live check binds those bytes and the row edit breaks none.

## Gate runs

The three replay gates and the new self-test gate ran through `sh ci/pr_checks.sh gates --gates ...` on the pinned
interpreter in the capped scope (runner exit 0, four of four passed); gate `core-self-test-09` passed with the two new
rows. The three new test files passed under `sh ci/pr_checks.sh tests` (27 passed); the default lane selects
`-m "not audit"`, so it deselected `tests/ci/test_self_test_gates.py`, which the second round ran under `-m audit`.
The full test suites and a second-platform replay of the float record did not run on the build host.

## Second read

- Readers: `codex` (gpt-6.2-sol, high) and `agy` (Gemini 4 Neon, high), read-only, at head `6fb9b453e`.
- The first read ran at medium because the tier was read late; the second read at high covers the T3 tier.
- Fixing commit of every accepted finding: ffb121482.

| # | Reader | Finding | Verdict | Disposition |
|---|---|---|---|---|
| 13 | codex, agy | The Hessian replay compared `observed` by shape only and checked the stored verdicts from the stored flags alone, so `max_law_deviation = 1.0` with `law_within_tol` true, or a lift gradient against its count, replayed with exit 0; a nan passed the shape check, a bool passed for a number, and a record without d = 256 passed the verdicts | accepted | `consistency()` recomputes every flag and lift count from the stored observations, for the stored and the fresh record, and requires finite numbers; `same_shape` separates bool, str and finite numbers; the verdicts require exactly the levels of `HESSIAN_DIMS`; the self-test and the pytest file carry seven contradiction cases, six replay cases and two level cases that fail without the check (ffb121482) |
| 14 | agy | The argument order of `compare` in the self-test reverses the replay | refuted | `compare(new, old)` takes the fresh record first in `main` and the mutated record as `new` in the self-test; the contradiction that matters, a corrupted stored record, is the new `consistency(stored)` case |
| 15 | codex, agy | The sedenion self-test spliced each mutated class at index 2, so three mutations dropped `re_q_nonzero` and failed K4 for that reason; K2 and K3 passed an empty record; a repeated class and `predicate_true = 0` in the predicate class passed | accepted | each mutation replaces its class by name; the verdicts require the classes to equal `CLASSES` in order, and K4 requires 2000 predicate-true samples in the predicate class and none in the violation classes; ten mutations fail in the self-test and nine parametrized cases in the pytest file (ffb121482) |
| 16 | codex, agy | The Hermitian verdict accepted a rank of 64 beside dimension 1 | accepted | G4 requires `rank + dimension = unknowns`, and the case list must equal the six names in order; the self-test and the pytest file mutate the rank in range (ffb121482) |
| 17 | codex | The README called the search end points maximizers of an 11-dimensional family, though the record stores neither termination status nor the end points' tangent gradient | accepted | the README calls them end points, labels the family identification a hypothesis and lists what the record does not store (ffb121482) |
| 18 | codex, agy | The prediction histories gave the scratch predictions a wider scope: the Hessian scratch held the law and nullity at d = 256 and the law at d = 128 only; the sedenion scratch marked the right nullity exploratory; the Hermitian scratch named other non-scalar twists and had already computed the six cases | accepted | the three prediction files and the ledger row say what the scratch prediction held, what entered when the retained record was written, and that the six Hermitian cases were first computed in scratch (ffb121482) |
| 19 | codex, agy | This record credited `tests/ci/test_self_test_gates.py` to a lane that deselects it | accepted | corrected above; the second round ran it under `-m audit` (2 passed) |
| 20 | codex | The review effort sat below the declared T3 tier | accepted | the second read at high above; the first read at medium is stated as such |
| 21 | codex, agy | The lift tolerance 1e-6 was stated on R(q) instead of on the ratio R(q) / R(a) | accepted | PREDICTIONS.md states the tolerance on the ratio (ffb121482) |
| 22 | codex | The summary said every regenerated number moved within the stated tolerances | accepted | the summary now separates the verdicts that survived from the exploratory numbers that changed (ffb121482) |
| 23 | agy | The runner-image entry described only the lift observations as shape-compared | accepted | it now names the `observed` numbers, the `platform` block and the recomputation of the flags (ffb121482) |

## Second-round checks

Self-test and check of the three scripts (exit 0 each, capped scope); the three new test files through
`sh ci/pr_checks.sh tests tests/scripts/test_cd_alternativity_hessian_law.py tests/scripts/test_cd_sedenion_nullity_predicate.py tests/gororoba_quantum/test_a5_twist_hermitian_form.py`
(selector: the default `-m "not audit"`; 50 passed, exit 0) and `sh ci/pr_checks.sh tests -m audit tests/ci/test_self_test_gates.py`
(2 passed, exit 0); gates `core-cd-alternativity-hessian-law`, `core-a5-twist-hermitian-form`,
`core-a5-twist-hermitian-form-self-test`, `core-cd-sedenion-nullity-predicate` and `core-self-test-09` through
`sh ci/pr_checks.sh gates` (exit 0, five of five).

## Advisor

Reader: Advisor (`advisor` tool), reviewed last, on the reconciled findings of both rounds. Verdict: dispositions accepted.

| # | Reader | Finding | Verdict | Disposition |
|---|---|---|---|---|
| a | Advisor | The three gates ran through the runner before the hosted round, since hosted `pr.yml` never executes `ci/gates.json` | accepted | done: `sh ci/pr_checks.sh gates` ran the three replay gates, the Hermitian self-test gate and `core-self-test-09`, exit 0 |
| b | Advisor | The refutation of finding 14 holds at the call sites: `main` calls `compare(record, stored)` and the self-test calls `compare(mutated, base)`, the same order, and `consistency()` covers a corrupted stored record | accepted | the refutation stands |
| c | Advisor | The Hermitian result replays the existing findings row A5-753, which already states the criterion at real scalar Q; it enters that row's basis as agreement and is no new finding | accepted | already so: the row's basis and evidence columns carry it, and no new row exists |

## Hosted round

| # | Reader | Finding | Verdict | Disposition |
|---|---|---|---|---|
| 24 | Codex (hosted) | P1: the three control L-BFGS optimizations and Hessian eigensolves of the self-test ran serially on every invocation, against the rule that CPU-bound independent items run through `parallel.py` | accepted | the control inputs are drawn first and `hessian_item` maps through `parallel.ordered_map(..., min_items=1)` before the rows are validated; the record kept its sha256, and the self-test, the replay, the pytest file and the gate pass (acb8b75f8) |
