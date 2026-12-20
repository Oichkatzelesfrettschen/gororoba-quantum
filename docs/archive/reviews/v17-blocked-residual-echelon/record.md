# Review record: blocked residual echelon for the v17 fiber-rank engine (PR 1312)

Tier T3 (`workspace/review_tier.py` in gororoba-infrastructure: 35 files and 15,091 added lines, most of them
evidence records). Readers on one brief (docs/local/briefs/v17-blocked/brief.md, ignored) at head 397c28ad8: agy
on gemini-4-neon-low through the adversarial-review script, and the free opencode chain `auto-free` on a public brief.
Muse, DeepSeek, flint, hy4 and mimo refused with free-limit or "Variant unavailable", and
opencode/nemotron-3.5-lightning-free answered. The hosted Codex round is omitted (owner, 2026-12-18; Codex usage spent
until 2026-12-21). The Advisor reads last.

| Reader | Finding | Disposition |
|---|---|---|
| agy | `v1-residual-calls.jsonl` holds 92 calls, and README.md and PREDICTION.md say 73 | survives: both now say 92 (all 92 `same: true`, read with a JSONL parse) |
| agy | `batched_insert_bytes` bills 96 bytes per entry, the flint bound, when the blocked backend needs 32 | boundary: the bound is an upper one, so admission stays safe; a tighter bound waits for the N=16 run, where it could admit larger batches |
| agy, Nemotron | Claims 1 to 6 hold; the default backend changes no earlier record | holds: agy read the files and recomputed the budget (34,342 at p = 32009, panel 256) and the digit bound |
| Nemotron | Batched peaks "1.48/1.39" disagree with `peak_kB` 1461172 and 1551568 | refuted: the `subject` field of each record in `w8-nm-d4-n12-v17-batched/a5-run-peaks.jsonl` names its run, v17-b8t1w at 1.39 GiB and v17-b2t4w at 1.48 GiB, as the table rows say |
| Nemotron | The N=16 d=5 acceptance ran, at about 16 GiB | refuted as a v17 claim: `w8-n16-acceptance.json` records engine v14 (`fiber_rank_v14.py` among its launch inputs), 7,218 s at 5.03 GiB sampled RSS under a 16 GiB `MemoryMax`; v17 has no N=16 record |
| Nemotron | Grades every claim "proved" | boundary: the claims are computed and measured, as the brief marks them; tests and records are no proofs |
| agy | N=16 d=5 at about 1.3 hours and 5 to 6 GiB on the CPU (hypothesis, from the N=12 closure ratio) | open: the v17 N=16 acceptance run |
| agy | GPU route: resident basis panels avoid the copies that take 83 % of a skinny product; column-major B and the 3-product int8 form are unimplemented | open: the GPU reduce route |
| Advisor (on the earlier head) | prior-work-modular-gemm.md still said "kept as it returned" after the quotes were removed | survives: the header now says the parent removed the quotes and kept the rest |
| Advisor | The PR workflow failed on 397c28ad8: `modgemm_bench.py` declared `--seed` by `add_argument` | survives: the flag goes through `qrng_seeds.add_seed_argument`; the recorded run's hand-picked seed reruns as `repro:20261220`; nothing pins the earlier sha256 in gororoba-quantum or gororoba-open (`git grep`) |
| Advisor | `DEFAULT_MODULE` named a session worktree path | survives: it resolves from the script's own location |
