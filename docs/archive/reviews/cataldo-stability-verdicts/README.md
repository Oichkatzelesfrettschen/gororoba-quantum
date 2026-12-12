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
