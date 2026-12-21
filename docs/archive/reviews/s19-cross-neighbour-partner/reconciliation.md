# Reconciliation: neighbor rule of the cross-sector orbit family (PR 1331)

Reviewed head 827e8ed1a, tier T2 (`workspace/review_tier.py`: 166 changed lines in 4 files). Readers on the brief
beside this file: agy on gemini-4-neon-low (exit 0), and the NVIDIA route (`opencode-redteam.sh` with
`nvidia-api/auto`; nemotron-3-ultra answered 404, nemotron-3.5-super-vl-120b answered) on a copy of the brief that
carries the diff inline, since that route has no file tools. The free OpenCode rows were spent the same hour: eight
attempts on the PR 1332 brief ended on free limits or missing variants.

| Finding | Reader | Disposition |
|---|---|---|
| `neighbour_ok` accepts `partner[i] == i` as a zero-gap match | agy | survives: the partner test now requires `partner[i] != i`; `test_a_member_is_never_its_own_partner` passes with the guard and fails (one failure) when run against `blind_s19_cross_data.py` of 827e8ed1a, the head before the guard. `build_family` never builds a self partner, so the stored family and its counts are unaffected |
| The search-alone test passes on origin/main | agy, NVIDIA | survives as wording: the two partner tests are the regression checks (they fail on the old check); the record now says the search-alone test records the old behavior |
| "about 494 px" where the table gives 493.9 to 504.4 px; cube bounds and the 0.897 px maximum are not in the table | agy, NVIDIA | survives: the record gives 494 to 504 px and marks the cube bounds and the 0.897 px maximum as workstation measurements from family.npz |
| Companion masks reuse the parent member's mask | agy | boundary: unchanged by this change and outside its scope; a pair's gap is the same at every bin whichever mask selects it, and the 1.5 px cutout border is the only place the two masks can differ. A rebuild, should the owner order one, is where a companion's own mask would enter |
| The anchor-search fallback can mark a member True on unmasked anchor bins | NVIDIA | refuted: the tree only proposes candidates; `ok[own[pick]] \|= worst_gap(...)` then checks the gap on every bin of the member's mask |
| provenance.json still says 57 failing | NVIDIA | boundary: the record keeps the build's output as written and names the rebuild that would rewrite it; whether to rebuild (about 45 minutes under the workstation lease) is an owner decision |
| The 1 px masked-bin rule is a pairwise criterion, not a covering criterion (58 percent of envelope orbits within 1 px) | agy, NVIDIA | boundary: the record already states the covering result; the density question belongs to the joint-stack design of a later search |

## Advisor

| Finding | Disposition |
|---|---|
| "fails without the guard" was stated without a run | survives: the test was run against the module at 827e8ed1a and fails there (one failure); the row cites it (34b82a7a7) |
| The PR body still said the local reviewer tier had not run | survives: body rewritten with the review route and the rebuild as the owner's call |
| Rebuild-or-keep for the recorded 57 | boundary: the owner chose to keep the recorded counts with the correction note, then one hosted Codex round and merge |

## Hosted Codex round

One round on 2a08c618c.

| Finding | Disposition |
|---|---|
| P1: the new companion-test loop runs its chunks serially, against the CPU-loop rule | survives: `partner_ok` dispatches index chunks through `parallel.ordered_map`; workers memory-map the tracks from a temporary directory under the cutout root (3b8663f19), with a pool-versus-one-chunk test |

## Post-Codex read

agy on gemini-4-neon-low read 2a08c618c..b5c3c54ca (exit 0): claims 1 to 5 confirmed (pool equivalence, index-only
items, the temporary directory under the cutout root, prose-only respell, 5 tests passing).

| Finding | Disposition |
|---|---|
| `PartnerPoolTest` seeds `np.random.default_rng(7)`, which the seed-provenance gate rejects and the file's seed-free docstring contradicts | survives: a deterministic sine pattern replaces the draw; `ci/seed_provenance.py --check` passes |
