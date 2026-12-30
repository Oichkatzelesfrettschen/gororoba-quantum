# Review record: GPU batched reduce of engine v18

Change: `GpuBatchedEchelon` in `gororoba_quantum/modular_echelon_gpu.py` (the reduce and rebuild products on the
device through the three-plane INT8 product, uint16 uploads, int16 downloads), engine
`fiber_rank_v18.py` (`--reduce-device`, the corrected memory terms, stage peaks and the RSS split), the device
tests, and the evidence under `docs/evidence/a5-exceptional-fibers/memory-bounded/gpu-batched-reduce`. Tier T3 (`workspace/review_tier.py`: over 300 lines).

Readers on one brief (`docs/local/briefs/gpu-batched-reduce.md`, six claims), head 59bb52f39:
- agy gemini-4-neon-low: claims 1, 2, 3 and 5 held; 4 held with two record defects; 6 held with a stale comment.
- opencode nemotron-3.5-lightning-free (auto-free): claims 1, 2, 3 and 5 held; it marked claim 4 falsified.

Dispositions:
1. agy: `paired/order.log` is ignored (a global `*.log` rule) though the README cites it. Survives: renamed
   `paired/order.txt`, now tracked.
2. agy: the interfering job started at 18:25:07Z, 77 s into run 4 (18:23:50Z to 18:26:49Z), not between runs 3 and 4.
   Survives: README-paired.md corrected.
3. agy: the `device_staging` comment names int32 host staging, while the transfers now stage two bytes per entry.
   Survives in part: the comment now states the two-byte transfers and that the four-byte term is an upper bound
   kept so the retained records' preflight values reproduce; the term itself is unchanged for that reason.
4. agy: the batched-echelon equivalence ran only at p = 32009 and never on an empty insert. Survives: one of its two
   cases now runs at 32507, the largest admitted prime, and both insert an empty block; the device suite passes
   (30 passed, RTX 4070 Ti; `review-tests.txt` in the evidence directory). The modulus rejection it also named is already covered by `test_modulus_guard`
   (32531, 32749, 2, 9); the flint residual is boundary, since the engine's GPU route runs the blocked residual.
5. opencode: claim 4 falsified because P3, T3, T5 and the paired control failed. Refuted: the claim is that each
   README verdict matches its prediction and records, and each of those failures is scored as failed.
6. opencode: "P2 held on its order despite bound failure" read as a rescue. Refuted: README.md line 22 states that P2
   failed on its bound and reports the order separately.

agy's two conjectures (the host residual echelon as the N = 16 bottleneck; synchronous pageable transfers limiting
reduce and rebuild) stay open as hypotheses with their cheapest tests in agy's report.

Further readers: the owner chose none (2026-12-21), on head 1df125a4a.

Advisor (last reader, head 92f554694): no code defect. Four record items, all fixed: no README or record cites the
engine or test digest that the comment edit changed (git grep of both sha256 values at 59bb52f39 finds none); the
load attribution of README-transfer.md now covers the whole ledger window and is stated as a hypothesis, with the N = 12
products slowdown unexplained; README-paired.md states that arm B's code equals that of the commit its prediction
names; the suite output at the changed test is retained.

Hosted round: one Codex round through `scripts/codex_review_request.sh` on head 55a1aa363, with CI green on that
head; it completed with no findings (`codex-review-state:v1`, status completed, has_any_findings false).
