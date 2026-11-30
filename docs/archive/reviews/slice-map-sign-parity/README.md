# Review of the sign-parity law of the induced slice maps

The change adds [the sign-parity run](../../../evidence/a5-exceptional-fibers/working/runs/slice-map-sign-parity/README.md),
ledger row A5-732 (A5-729 while reviewed; the briefs keep that number, and main took it for another row before the merge), a status-note result row, two map rows of the evidence README and two gates (pull request 1110).

The owner selected `codex` on gpt-daybreak-blue-latest at high effort and `grok` as reviewers and `agy` on
gemini-4-neon-high as red-teamer. All three read head ee69b0d1c on the briefs [brief-review.md](brief-review.md) and
[brief-redteam.md](brief-redteam.md), MCP servers off (codex kept arxiv and zbmath; grok ran with `--deny "mcp__*"`),
and left the tree clean. `grok` reached its 80-turn cap mid-audit; resumed in its own session with no new commands,
it printed its report from the checks it had run on ee69b0d1c. Fixes are in the commits after ee69b0d1c.

## Findings and dispositions

| Finding | Disposition |
|---|---|
| codex 1 and Neon 2: control 3 never reached Q3 (it broke Q1 first) | fixed: one entry of both lifts times 1 + i keeps Q1 and Q2 and must fail the conjugation law; the keys must be present |
| Neon 2: G+ -> -G+ passed Q2, both lifts times i passed the conjugation law, and a non-factorizable sign passed Q1 | fixed: Q2 and the common law require sign +1, Q1 solves a diagonal pair block by block, and three controls cover the tampers |
| codex 4: a selection longer than the map passed | fixed: rows, widths, ranges and distinctness are checked, with a control |
| codex 2 and Neon 3: the predicted uniqueness of Q1 failed but the record said Q1 held | fixed: Q1 is reported as existence held, predicted uniqueness failed, signs unique block by block |
| codex 3 and Neon 1: the 32 common pairs are not explained by the unused coordinate and the complements | fixed: the record computes a five-dimensional affine space; three directions are evident, two are frame gradings the red team computed |
| Neon 1: {4, 8, 9} fits Iso only because no Iso header quadruple contains coordinate 5 | adopted in the README and A5-732 |
| Neon 4: A5-732 called them "the four induced slice maps" while the parent rows stay certified | fixed: "the four retained lifts" |
| Neon 4: dead `parity()` and no map row in the evidence README | fixed |
| codex and Neon, mechanism: the A5-013 involution acts diagonally on both kernel frames and forces the transport law; conj with a phase forces the conjugation law | recorded as the red team's computation and a hypothesis for this record, with its cheapest test |
| codex, coordinates: the sets index the kernel frame, not s1..s9 | adopted in the README |
| grok 1, 2, 4: the 32-pair explanation, the vacuous control 3, and "induced" in A5-732 | the same defects as above; fixed there |
| grok 3: the popcount form of the A5-013 action in `doubling_split_action.py` does not carry z(N-) to z(N+); the sign diagonal +1 on e1..e7, -1 on e8..e15 conjugates C(N-) to C(N+) and forces the header factor p_{1,2,3} | adopted: the README names that diagonal and records the dispute over whether it is the A5-013 action; the weight factor rests on the red team's computation |
| grok: nothing checked singles {1,3,7} out of the fitting weight masks; {2,4,8} fails | adopted as part of the five-dimensional affine space |

| Hosted Codex round on head 884e216cf: one thread, the four fiber records loaded serially against the rule that independent CPU-bound work uses `parallel.py` | fixed in 36cc75108: the loads run through `parallel.ordered_map`; record and self-test reproduce on the compute workstation |

## Advisor verdict

The Advisor confirmed the code dispositions and asked for: the example pair written in (S_W, S_H) order (fixed), the
pull-request body's stale counts and the status-note wording "induced slice maps" (fixed: "retained lifts"), and a
resumed grok session before a replacement (done; its report is above). It also found that the heavy runs of this
round ran on the build host against the owner's standing order; later runs moved to the compute workstation.

## Open

- A check of the frame-congruence mechanism in this record.
