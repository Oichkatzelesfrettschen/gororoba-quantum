# Review record: the Gram spectrum of Cayley-Dickson left multiplication

Pull request 1208 adds `scripts/cd_left_gram_spectrum.py` and its record: exact third and fourth moments of
M_a = L_a^T L_a, sampled spectra through d = 1024 and edge spectra at 2048 and 4096, with predictions committed
before each of five stages.

The review is tier T3, since the change exceeds 300 lines. Reviewers: `codex` on gpt-daybreak-blue-latest at high
effort and `agy` on gemini-4-neon-high, one brief, reading head 835491144. Offered further readers through the question tool on 2026-12-10, the
owner chose none and sent both pull requests to the hosted Codex round. Raw output stays in the ignored `docs/local/reviews/cd-left-gram/`.

The reviewers' two conjectures became stage-five predictions (E3, E4), committed in fc4edef89 before the rerun.
Every stage-five prediction held. The fixes are in 88e0573ca (code, record, gates, claims) and 98d8a1f5e (README).

| # | Finding | Raised by | Verdict | Evidence or fix |
|---|---|---|---|---|
| 1 | The two-blade spectra, nullity sum and largest nullity duplicate `singular_sector_dynamics.md` (claim `singular-sector-split`) | agy | survives | claim `cd-two-blade-nullity-sector` removed; the README credits the proof and calls the record a reproduction |
| 2 | The fourfold multiplicity and the d = 16 spectrum are BCDI Proposition 3.20 and Corollary 7.3 | codex, agy | survives | README cites both; m_3(16) = 15/8 and m_4(16) = 647/220 derived from Corollary 7.3 by hand |
| 3 | `top_gap` measured noise inside the fourfold top block | agy | survives | replaced by `top_block_spread` (3e-14) and `gap_below_top_block` (0.26, 0.29); E4 held |
| 4 | Gate core-780 recomputes only bounded parts, yet the claims named it a replay gate | codex, agy | survives | core-780 is a regression gate; new gate core-cd-left-gram-full runs `--replay-full` and replays both claims; per-part limits stated in the README and the runner-image exemption |
| 5 | The README gives the d = 16 Kolmogorov distance as 0.42 | agy, codex | survives | record value 0.359; the location of each supremum is now recorded |
| 6 | "Control distance 0.082 at every d" overstates | codex, agy | survives | the README gives 0.072 at d = 16 rising toward about 0.082 |
| 7 | The hard-edge explanation of the Kolmogorov floor is unsupported | agy | survives | removed; the README reports the supremum's location (x = 0.045 at d = 1024) and the BCDI Proposition 3.10 floor |
| 8 | The novelty claim exceeds the search | codex, agy | survives | narrowed to the m_3 closed form, the crossing split and the free-limit approach, bounded by the named OpenAlex and arXiv queries |
| 9 | The q-Gaussian gaps are misquoted, and values past d = 256 are closed-form predictions | codex | survives | gaps 1.3%, 2.1%, 2.2%, 1.5%, 0.8%, 0.2%, with d = 512 and 1024 labeled as predictions |
| 10 | "r_3 tends to 1" is the formal limit of a fitted expression | codex, agy | survives | stated as the formal limit and a conjecture |
| 11 | "Approach" overstates sampled moments | codex, agy | survives | "move toward" |
| 12 | The sign table was checked only implicitly | codex, agy | survives | stage-five sign map: every entry through d = 256, 65536 seeded entries at 512 to 4096 (R2 held) |
| 13 | The dense oracle's control (transposes moved to odd positions) is equal by cyclicity of the trace | found in the rerun | survives | the control now drops the transposes (E tr L_a^6), which differs |
| 14 | `compare` accepted a bool for a number | agy | survives | a bool now matches only a bool; regression test added |
| 15 | `--check` trusted stored verdicts | agy | survives | `--check` requires the stored verdicts to equal those recomputed from the stored values |
| 16 | The sampled rows carry a z against exact m_4 that the gate does not enumerate | found in the rerun | survives | `gate_view` drops a z key beyond its exact limit |
| 17 | Burda and Swiech is cited unread | codex, agy | boundary | the abstract was read on 2026-12-10 and the README says so; the paper body stays unread |
| 18 | The docstring and README disagree on runtime | agy | survives | measured anew: 1144 s on a loaded 32-thread host |

Stage-five verdicts: R1 (stages one to four replay), R2 (sign map), R3 (fourfold blocks), E2 (m_4 at the edge
dimensions in (13.3, 14.5)), E3 (crossing part falls from d = 16 to 64), E4 (isolated top block) all held. The four
earlier failures (F2 at d = 1024, F3 control far from Marchenko-Pastur, H4) stay in the record.

## Advisor

The Advisor read both pull requests last, after the fixes. It required the README's oracle sentence to match the
test: moving the transposes to the odd positions leaves the trace unchanged, so the control drops them. That is fixed
in the commit that adds this section. It also required a fresh-worktree run of `--replay-full` after the `compare`
and `gate_view` changes, recorded in the pull-request body.

## Hosted Codex rounds

| Head | Finding | Verdict | Fix |
|---|---|---|---|
| a2dec4c1f | The dense oracle's word loops run serially, outside `parallel.py` | survives | eb2842471: `dense_oracle` maps one item per pairing and first label |
| eb2842471 | The test pins the retained record's verdicts in the pull-request suite | survives | the test builds a constructed record and checks that each perturbation fails its own verdict; `--check` keeps the retained-record check |
| eb2842471 | The above-edge counts are sample means, not per-sample counts | survives | the README gives 12 +- 1.7 and 25 +- 3.6 per sample on average |
| 29f2fbb8b | none ("Didn't find any major issues") | - | merged after this round with checks green |
