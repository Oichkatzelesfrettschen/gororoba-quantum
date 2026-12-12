# Review of the stability verdicts record

The change adds the [stability verdicts record](../../../evidence/cataldo-wormhole/README.md#stability-verdicts-record).
It retains the verdicts and deciding eigenvalues of the bounded mode search of
`scripts/cataldo_wormhole_stability.py` on bytes that do not depend on the numeric identity. The tier is T3: the
change is over 300 lines and carries hard numerics.

Two rounds of the standing pair read the change:

- `codex` (gpt-6.2-sol, high, read-only sandbox, connected apps, plugins and every MCP server off);
- `agy` (`gemini-4-neon-high`, sandboxed).

The [first brief](brief.md) covered head f7be55137. The [repair brief](brief-repair.md) covered head 773822819 and
the diff from f7be55137. All four runs ended with status 0.

Each round's repairs carry a prediction record committed before their held-out runs. The final record reproduces on
five setups:

- native Zen 4;
- Zen 4 with the OpenBLAS kernel forced to Haswell;
- Intel SDE `-hsw` under glibc 2.43;
- Intel SDE `-hsw` under glibc 2.39;
- the runner image.

## Findings and dispositions

Round 1 has 24 items: 22 fixed, 1 fixed by a new run and 1 boundary. Round 2 has 15 items: 12 fixed and 3 boundaries.
The further readers of round 3 have 12 items: 7 fixed, 2 refuted and 3 boundaries, and a run answered one request;
they showed the round 2 dispositions G3 and G4 incomplete.

## Round 1 (head f7be55137)

| Id | Finding | Source | Disposition |
|---|---|---|---|
| F1 | classify matches every complex candidate; the pinned search matches the four fastest per scale | codex C1, agy C1 | survives; fixed (TOP_PAIRS = 4, test with five pairs) |
| F2 | one-at-a-time margin misses two thresholds crossing together | codex C2, agy C2 | survives; fixed (3^8 grid with conv split by scale; test with conv and match at 0.0021) |
| F3 | margin compares labels alone; the deciding eigenvalue can change | codex C2 and counterexample 3, agy C2 falsifier 1 | survives; fixed (verdict and deciding eigenvalue compared at every combination; test) |
| F4 | figures splits strings at a power of ten | codex C3, agy C3 | survives; fixed (rounded value's exponent, lopsided interval; tests for 0.1, 1, 10, -1, -10) |
| F5 | GGS spread and collocation bound relaxed or unchecked | codex C4 and other 1, agy C4 | survives; fixed (raw checks before rounding, bounds written in the record) |
| F6 | zero-candidate check dropped on growing search rows | agy C4, codex C4 | survives; fixed (checked at every combination; oscillatory_candidate false in the record) |
| F7 | ggs_control_exact dropped | agy C4 | survives; fixed (called; master_equation_exact true) |
| F8 | validate: published value self-compared, empty Bronnikov list passes, stiff:3.2 sign | codex other 2, agy C4 | survives; fixed (published equals the pinned constant, case keys required, 0 < s2 < 0.05) |
| F9 | stiff10 distance measured to rounded target | codex other 1, agy M3 | survives; fixed (raw deciding eigenvalue) |
| F10 | Bronnikov solves duplicated and serial inside one item | codex C7, agy C7 | survives; fixed (each spectrum a pool item; the pinned reading derived from the same spectra by cws helpers) |
| F11 | self-test transcription mutant fails for the wrong reason and discards the pinned verdict | codex C8, agy C8 | survives; fixed (stiff:4 against its pinned verdict; a count cut of 1e-3 departs to NONE) |
| F12 | large-move control accepts any digest change; tiny move symmetric | codex C8, agy C8 | survives; fixed (requires GROWING and a changed s2; asymmetric 1e-10 move) |
| F13 | gate timings describe the pool, gates run on one worker | codex other 3, agy M4 | survives; fixed (ci/run_gates.py: 43.3 s and 44.9 s on one worker) |
| F14 | background labelled exact | codex other 4, agy L8 | survives; fixed (zero residual in a 40-digit evaluation) |
| F15 | runner-image clause: pool row asks for a ledger binding | codex C5 | boundary: ci/runner_image_records.py and ci/AGENTS.md admit float-free JSON without a binding (agy C5 holds); the pool row's done_when is narrowed in its own repository |
| F16 | pool row asks for a derivation pointer | codex C5 | survives; fixed (both gates carry derivation, the index lists them) |
| F17 | prediction named Ubuntu 24.04 and glibc 2.39; the run used 26.04 | codex C6 | survives; fixed (revision run R2 under 24.04, glibc 2.39: equal bytes) |
| F18 | NaN spectrum classifies silently | agy high 1 | survives; fixed (finite spectra required) |
| F19 | Bronnikov growing value not checked real | agy M2 | survives; fixed |
| F20 | resolution ratio divides by an unchecked base | agy M5 | survives; fixed |
| F21 | docs/README.md map row says three scripts | agy L6 | survives; fixed |
| F22 | "four discretizations" overstated for ratios and collocation | agy L7 | survives; fixed |
| F23 | DISAGREE untested | agy L9 | survives; fixed |
| F24 | README omits -follow_subprocess and thread cap in the held-out description | agy C6 note | survives; the revision prediction states both |

Every verdict and value string of the first record survives the revision. The record diff also renames the rule key
`conv` to `conv0` and `conv1`, respells `edge` and relabels the background status (codex round 2, low).

## Round 2 (head 773822819)

The repairs land in f1555e485 and the record commit after it. The raw reports stay in the ignored local review
directory.

| Id | Finding | Source | Disposition |
|---|---|---|---|
| G1 | classify_nominal accepts a NaN spectrum (F18 incomplete) | codex 1, agy 1 | survives; fixed (finite() at every entry; test) |
| G2 | nearest() can switch roots under a 1e-10 move after the grid passes | codex 2, agy 2 falsifier 1 | survives; fixed (nearest refuses a gap within 4 * DRIFT; test) |
| G3 | a decision can change between two sampled levels | codex 2 | survives; fixed (headroom band check on every compared quantity; test and self-test with codex's five-pair fixture) |
| G4 | pair and growth orderings tie with no threshold involved | agy 2 falsifiers 2, 3 | survives; fixed (ordering separation in headroom; tests) |
| G5 | Re of a large complex value crosses the floor under a relative move; field presence changes | codex 5 | survives; fixed (floor and ratio checks widened by DRIFT * |s^2|; test) |
| G6 | moved-root test passes a labels-only mutant | codex other 1 | survives; fixed (codex fixture through margin_verdict) |
| G7 | convergence helpers read conv0 at both scales | codex other 2, agy low | survives; fixed (CONV_KEY per scale) |
| G8 | ghost-scalar equivalence on rounded strings | codex other 3 | survives; fixed (raw times in build_result, < 1e-3 against every GGS grid) |
| G9 | validate omits the collocation agreement, bound strings and background status | agy 1 (F5), agy medium | survives; fixed |
| G10 | rounded() accepts zero | agy 3, agy low | survives; fixed (refuses zero and non-finite) |
| G11 | head changed after the replay and gates | agy medium | survives; the final verify runs at the final head |
| G12 | README tables omit -follow_subprocess and the thread cap | agy low | survives; each prediction record states both |
| G13 | rounded() omits endpoint membership | codex 3 | boundary: figures() refuses both endpoints with its strict guard, so membership has zero effect on the serializer |
| G14 | real eigenvalue cluster near zero can split under another identity | found while measuring G3 to G5 | boundary: no linear drift bounds it; covered by the count cut's margin and four measured identities, stated in the README |
| G15 | missing unit tests for pinned_bronnikov and bronnikov_case | agy low | boundary: the record check and self-test run both on the four cases; a synthetic case adds no decision path |

## Round 3: further readers (head 48f4f42f8)

The owner added further readers on 2026-12-12. They read [one brief](brief-further.md) with the reconciliation of
rounds 1 and 2, so a repeated finding counted only where it showed a disposition wrong.

- `grok` (grok-4.7, high): the working directory was the worktree, MCP calls were refused and subagents were off.
  A first launch with an extra directory failed ("additionalDirectories is not supported"), so the rerun read the
  repository guides alone.
- `opencode` on `opencode-go/muse-ember-1.1-free`: a read-only permission block, no MCP servers. Its shell refused
  every command after the first, so it read files only.
- `opencode` on `opencode-go/glm-5.4`: not run. The allowance gate refused it, with the monthly window at 83
  percent against a ceiling of 79.

Both readers found, each with a hand-built spectrum, that `headroom()` missed comparisons the decision or a written
string reads, so G3 and G4 above were incomplete. The repairs land in 30feaaa8c with
[prediction-stability-verdicts-guards.md](../../../evidence/cataldo-wormhole/prediction-stability-verdicts-guards.md);
every held-out prediction held, and the record keeps its bytes.

| Id | Finding | Source | Disposition |
|---|---|---|---|
| K1 | the coarse top of map scale 4.0 is never compared with the floor, though the positive-growth test reads it | muse 1a, grok 1 and 2 | survives; fixed (every spectrum top, widened by the move of each value that can become the top; test and self-test with the readers' spectrum) |
| K2 | orderings and pair matches read the unfiltered fine grid, so a faster unconverged value hides the converged order; the pair list stops at five | muse 1b and 2, grok 1 and 2 | survives; fixed (the loose set of values that converge somewhere in the band; every adjacent pair; tests with the shielded leader and with five faster pairs) |
| K3 | a written value moves by DRIFT times an eigenvalue's modulus, which reaches the 1e-8 edge for the stiffness 10 imaginary part and Re(s) and exceeds it for the collocation distance | grok 1, muse 1c | survives; fixed (each written value passes its drift bound to `figures()`; the GGS spectrum is recomputed by the pinned helper so its top is bounded too; test) |
| K4 | an argmax or nearest switch changes a largest real part or a smallest distance by more than the drift | muse 1c | refuted: both are continuous in the eigenvalues, so a switch moves them by at most the move of a value that can become the top or the nearest, the bound K3 now carries |
| K5 | exact reals above the floor fall outside the collision check; the docstring and README overstate the checked set | muse 3 | survives; fixed (the loose-set ordering of growing values covers collisions above the floor; the README states the checked set) |
| K6 | a third eigenvalue can cross the leader while each adjacent pair passes | grok 1 | refuted for the repaired check: each adjacent gap exceeds 2 DRIFT max(abs(x), abs(y)), at least DRIFT (abs(x) + abs(y)), so the chain exceeds DRIFT (abs(s0) + abs(s2)); it held against the old top-two check, which K2 replaces |
| K7 | headroom centers both scales on `conv0` | grok other, muse 1 | survives; fixed (`CONV_KEY` per scale) |
| K8 | the README and the headroom prediction say every ordering is separated | muse 6, grok 6 | survives; fixed in the README; each prediction keeps its bytes, and this round records G3 and G4 as incomplete |
| K9 | gate seconds 43.3 and 44.9 are stale | muse 6, grok 6 | survives; fixed from `ci/run_gates.py` at 30feaaa8c: 47.0 s and 49.8 s |
| K10 | `bronnikov_case` reads ratio, agreement and match bands its decision does not read | grok 1 | boundary: over-refusal only; the four cases pass, and a narrower guard protects no written byte |
| K11 | the 2 DRIFT and 4 DRIFT widenings are first-order bounds | muse 1 | boundary: the measured drift, 5.8e-11, is 17 times under the budget; the written-value bounds double the first-order term |
| K12 | `validate` checks the tangential bracket and the stiffness 3.2 bound on rounded strings | muse other 3 | boundary: margins of 1.3e-3 and 0.05 exceed the rounding widths |

grok read while the repairs were being written and reported against the committed head 48f4f42f8. Both readers report
`figures()`, `rounded()` and the self-test mutants holding. muse asked whether the retained
rows clear the missing checks; the completed guards accept every row, and the native and Haswell design runs and
the held-out runs D1 to D3 write the retained bytes.

## Advisor (last local review, head ab7acbb77)

The Advisor traced every comparison of `classify()` to a check of `headroom()` and found none left unguarded.

| # | Finding | Disposition |
|---|---|---|
| A1 | the five-faster-pairs test matched the generic refusal, so any headroom refusal passed it | survives; fixed: it requires the grid alone to read UNMATCHED and the refusal to name the pair match |
| A2 | written growth times use `x ** -0.5`, a libm power, where the headroom revision used `1.0 / np.sqrt(x)`, two correctly rounded operations | boundary: `figures()` refuses a value within 1e-8 of a rounding end, so a last-bit difference cannot change a string; the held-out runs D1 to D3 wrote equal bytes |
| A3 | K4, K5, K6 and the boundaries K10 to K12 | holds |
| A4 | this pull request and the throat-response one both edit `docs/notes/topics/flagship-derivations.md` and conflict there | fixed by order: the throat-response one merges first, then this branch merges `main` and reruns its checks before its hosted round |

## Before the hosted round (head after the main merge)

The throat-response record merged first. Its hosted round found that a producer must record its numeric platform
(`ci/AGENTS.md`, platform routing), the same rule this record met by prose alone. This branch merges `main`,
keeps both gate lists in `docs/notes/topics/flagship-derivations.md`, and takes the shared
`scripts/numeric_platform.py`: `--out` writes `stability-verdicts.platform.json`, and a byte mismatch under
`--check` prints it beside the running platform. The workstation run that wrote it reproduced sha256 `4d968411...`
in 22 s. The test file reads the retained record only for its structure and `validate`, and compares no
recomputation with it.

## Hosted Codex round (head d511030a7)

The hosted round read d511030a7 and returned no findings.
