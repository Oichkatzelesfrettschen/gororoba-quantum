# Review of the elimination kind theorem of wheel_algebra.solve

The change (pull request 1313, branch `wheel-algebra/elimination-kinds`) rewrites the `solve` paragraph of
`gororoba_quantum/wheel_algebra.py` and adds an exhaustive check to its self-test. The docstring now states the
output kinds of natural-order wheel elimination for every square rational matrix: all components finite exactly
when every leading principal minor is nonzero, no finite component otherwise. On symmetric positive semidefinite
input it splits the non-finite case on the index k of the first zero pivot: k < n - 1 gives bottom everywhere, and
k = n - 1 gives bottom for a consistent right side and infinity in the last component for an inconsistent one.
It also bounds the verdict to exact rationals. Two external reviewers' items prompted it; the pull-request body
reconciles each of those items.

`workspace/review_tier.py` read tier T2: 189 changed lines, and the file's bytes before the change appear by sha256
in a whole-tree transport snapshot (`docs/evidence/a5-exceptional-fibers/scratch-runs/closure-windows/transport-manifest.json`).
No gate reads that snapshot, and 68 of its 479 entries already differ from main.
The T2 pair read [the brief](brief.md) at head 3a29d14e3:

- agy on `gemini-4-neon-low`: [review-agy.md](review-agy.md), local links made repository-relative. It confirmed all
  five claims and raised F1 and F2.
- opencode through `workspace/opencode-redteam.sh` ([attempts](opencode-attempts.tsv)): `opencode/muse-ember-1.1-free`
  failed on the shared free-usage limit; `opencode-go/subq-savant-1.4-free` answered ([review-opencode.md](review-opencode.md)).
  Its session refused shell execution, so it read the file by hand. It confirmed claims 1 to 4 and raised F3 to F5.

The owner chose the last reviewer through the question tool on 2026-12-19: a session counsel, grok in the review
sandbox, on a `verdict` packet built by `consult-session-counsel` from this session's transcript with the findings
below and the diff attached. The hosted Codex round is skipped under the owner's ruling of 2026-12-18, which keeps
Codex usage off until 2026-12-21. The owner answered "merge when green" for this pull request on 2026-12-19.

## Findings and dispositions

| Finding | Disposition |
|---|---|
| F1, agy: the [[1, 2], [2, 1]] example named no right side, while [[1, 0], [0, 0]] did | fixed in 8c7dcff4f: right side [1, 1] named, and [[0, 1], [1, 0]] returns bottom for every right side |
| F2, agy: a solve that swaps bottom and infinity on non-PSD input with a zero leading minor passes the kind check | boundary: the docstring makes no bottom-versus-infinity claim outside symmetric positive semidefinite input, and the check asserts "no finite component" there |
| F3, savant: "nonzero leading minors are weaker than invertibility" is backwards, since D_n = det | fixed in 5dc69fe45: "stronger than invertibility (D_n = det) and weaker than positive definiteness", with the indefinite finite case and the invertible case whose D_1 is 0 |
| F4, savant: the 40-trial Gram loop drew from the shared generator and solved serially | the loop predates the change; fixed in 5dc69fe45: every system is drawn in trial order first, then mapped through `parallel.ordered_map(solve_system, ...)`; a check rebuilt main's 40 systems from `SELF_TEST_SEED`: identical |
| F5, savant (plausible): the rounded c3 = c1 + c2 fixture rests on float values not recomputed by hand | executed check: the self-test first requires that rounding occurred, then that every component is finite; both pass in normal and `-O` modes |
| F6, brief (known boundary), confirmed by savant: in the inconsistent last-pivot case the kind check asserts only "last component infinity, no finite", so a wheel with infinity + infinity = infinity passes it | boundary: measured 0 kind failures for that mutant; axiom (3) at (infinity, infinity, infinity) and the x - x = 0x^2 check reject it |

## Validation

On the compute workstation (CachyOS WSL, Python 3.14), in a scratch clone with the branch's commits applied to
bbf3273a7:

- `python3 -W error gororoba_quantum/wheel_algebra.py --self-test` and the same under `-O`: pass. The kind check
  holds on 35370 systems (1364 matrices, every right side over {-1, 0, 1}).
- Mutation calibration of the kind check: /0 = 0 fails 21870 systems, bottom collapsed to 0 under + fails 17971, and
  the standard wheel fails 0.
- `ci/pinned_tool.py` ruff format --check, ruff check and mypy: clean.
- The prediction for the exhaustive run (statements T1 to T4, the wheel-free control and the falsifier) was written
  and timestamped before the run; every statement held.

## Counsel

counsel (grok in the review sandbox, `workspace/grok-review.sh`, xAI model as configured there) read head 5dc69fe45
with a `verdict` packet of 308037 bytes (sha256 9c3fab4559e2ae11c3c46e98eea9d8d9c4fd3d1fe6bd5b957fcefb0cf410cb25,
259 entries; redaction removed 164 home paths, 8 IPv4 addresses, 2 email strings and 92 listed literals) with the
diff and F1 to F6 attached, and the tree readable: [counsel-grok.md](counsel-grok.md). It ruled F1 to F6 confirmed
and named no new finding; its `VERDICT: proceed` stands on the last line, not the first, the form deviation its
calibration row records. `check-verdicts.py` passed on the report (one ruling per finding, each with evidence), and
each cited line (axiom (3) at 244-246, the kind branches at 392-403, x - x at 467, the drawn-then-mapped Gram trials at
476-482, the rounded fixture at 524-528) reads as cited at 5dc69fe45. The first launch wrote nothing, because its
output directory already existed; the rerun is the one recorded.

## Open

- The exhaustive domain stops at n = 3 with entries in {-1, 0, 1}; the general statements rest on the proof in the
  docstring and on the 40 seeded Gram systems up to n = 5.
- No machine-checked proof of the theorem exists; one would live in gororoba-math.
