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
11 and 12 corrected text to what ran. Every regenerated number moved within the stated tolerances, and the law
-4 (R - 8), the nullity 11, the six Hermitian dimensions and the 12000 sedenion nullities came out unchanged.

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
rows. The new test files and `tests/ci/test_self_test_gates.py` passed under `sh ci/pr_checks.sh tests` (27 passed).
The full test suites and a second-platform replay of the float record did not run on the build host.
