# Source pointer and seed scan review

The T3 brief challenges four claims. The order-finding probe reads its
sources at their present paths. The fetch script checks out a commit
that the public history of the companion repository holds, while the
identity pin that retained manifests compare keeps its bytes. The seed
scan counts a starred range value by value. The 20 added seed rows are
the values that scan finds and no others.

## First independent pass

Gemini Neon high reads 4313c4dea. Its worktree remains clean. It
replays the fetch, the materialization and `verify.py` end to end with
exit 0, and finds `registry/data/project_csv` and `proofs/verified`
identical at the two commits. The dispositions refer to 2d232cb59.

| Finding | Disposition and evidence |
|---|---|
| F1, guide byte budget | Fixed. The added sentence took the `ci/AGENTS.md` chain to 32887 bytes and the `lint` job failed. The sentence folds into its neighbor and the chain reads 32768, the limit. `sh ci/pr_checks.sh lint` passes. Zero headroom remains. |
| F2, module constant bound | Fixed. The starred branch passes the module constants to `range_bounds`, so `N = 3` with `(*range(N),)` counts 0, 1 and 2, and a rebound name raises as before. A test holds the case. |
| F3, boundary test passes on the base | Boundary. The test pins the run-time bound refusal, which the base already held. The constant case and the `reversed` case carry the regression signal. |
| F4, negative fetch test too broad | Fixed. The absent-commit test requires a status outside 0 and 2 and the pin on stderr. A further test requires the committed fetch pin to be 40 lowercase hex digits and a newline. |
| F5a, nested stars | Boundary. `(*(*range(3),),)` and a starred tuple literal yield nothing. No tracked file holds either form. |
| F5b, freeze reads the identity pin | Boundary. `scripts/algebra_device_conjectures.py --freeze` stamps the identity pin, which names a commit outside the public history. The retained manifests compare that value and keep their bytes. A new freeze needs a successor rule first. |

## Second independent pass

DeepSeek V4.1 Flash high reads 2d232cb59 and returns `proceed`. It
confirms the three gates of the probe, the two fetch tests failing on
the base script, equal tree ids for the bound subtrees at both
commits, and one changed file under the base scanner,
`scripts/qd_belenos_mesh.py`, whose delta equals the 20 added rows and
the two raised counts. The dispositions refer to ce1d187af.

| Finding | Disposition and evidence |
|---|---|
| S1, freeze reads the identity pin | Boundary, as F5b. |
| S2, replay note names the identity pin as the fetched commit | Fixed. `docs/evidence/rocq_kaggle_replay/README.md` names `ci/open_gororoba.fetch-pin`. |
| S3, committed pin test checks form only | Boundary. An offline admission test cannot resolve a commit of another repository. The fetch fails closed when the commit is absent. |
| S4, absent-commit test accepts any other failure | Boundary. The fixture has one failure route, and the base script returns 0 there. |
| S5, guide chain at its limit | Boundary, as F1. |
| S6, probe source list is unchecked | Boundary. `check_probe.py` compares results and never the snapshot paths, so a wrong path that exists passes. The defect predates this change. |
| S7, rebinding, stepped and negative forms lack tests | Boundary. The reader measured each form correct. |

## Last review

The last reviewer finds that the sentence corrected under S2 still
names a `proofs.yml` job, and `.github/workflows` holds no such file.
Boundary: seven evidence notes carry the same sentence, and
`docs/runbooks/rocq-replay-route.md` records that the replay runs on
demand. The correction belongs to one change over all seven.

Three commit bodies of the branch exceed 72 columns. No gate reads
the width, and a rewrite of pushed commits needs a forced push.

## Validation

- `sh ci/pr_checks.sh tests tests/ci/test_fetch_open_gororoba.py
  tests/ci/test_seed_provenance.py -n 2`: 88 passed at 2d232cb59.
- `sh ci/pr_checks.sh lint`: pass at 2d232cb59.
- `ci/seed_provenance.py --shrink`: exit 0.
- Gates core-010, core-011 and core-native-predicate-current: 3 passed.
- `scripts/check_markdown_links.py`: exit 0 at ce1d187af.
- A `--check` pass over every record under `results/`: not run.
