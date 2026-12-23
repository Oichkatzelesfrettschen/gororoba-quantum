# PR 1363 review record: full T4 test and the T7 associator count

Readers: agy Neon low and opencode Savant on the first head; the Advisor last; one hosted Codex round on dd38cd12b.

| Finding | Disposition | Evidence |
|---|---|---|
| Neon 1: +4.8 sd for the signed family is wrong | survives, fixed, and the unsigned +4.6 too | sd = sqrt(0.125/56) = 0.04725: unsigned (0.7143-0.5)/0.04725 = 4.54, signed 4.72; the record reads +4.5 and +4.7. |
| Neon 2: dropped XOR-partner bins and background-stage order are unaddressed alternatives | survives, fixed | Both named in the reading; the open item now starts with the two controls that separate them. Dropped-bin counts checked: unit 9 drops 4 of 140, units 37, 83, 121 drop 12. |
| Savant 1: +4.8 sd | survives, already fixed by the Neon round (Savant read a mid-edit tree) | record reads +4.5/+4.7 |
| Savant 2: T7 cannot check the sign convention, the count is transpose-invariant | survives, fixed, then widened by the Advisor | RESULT-T7 and README say the count does not identify the convention: a transposed or basis-twisted table also gives 0 mismatches |
| Savant 3: C2 random-table control unreproducible; M = 256 not fresh | survives, fixed, then superseded by Codex 2 | the control is now the tracked, QRNG-seeded `--random` |
| Savant 4: unit 127 (lag-preserving) unscored; mechanism not separated | survives, fixed as reading and open item | unit 127 joins the mechanism-separation controls |
| Savant 5: adjacent correlation cannot support the sd claim | survives, fixed | sentence narrowed; k_c variance 1.44 against 2 stated |
| Savant 6: card confounded with core row | survives as a finding; card ruled out | row split 0.679/0.616 vs 0.750/0.830; four cross-card runs match (CONTROL-T4-cross-card.md, with its prediction) |

## Advisor (last reviewer)

| Item | Disposition | Evidence |
|---|---|---|
| T7 "up to transposition" overclaims | survives, fixed | --twist (basis sign change, 138 entries at M = 16, 858 at M = 64) gives 0 mismatches; text says the count does not identify the convention |
| Row split carried as non-exchangeability | survives, fixed | differences 0.071 and 0.214 against sd 0.094 of a two-mean difference: 0.8 and 2.3 sd, labeled exploratory |
| Card control rests on one scratch run | survives, fixed | three more runs (cd9 5,2; cds37 6,1; cd83 7,3) match; CONTROL-T4-cross-card.md tracked with its prediction; code identical between 2851a5cf4 and e9283a9e2; amendment deviation named |
| "1.44 for both" | survives, fixed | 1.44 and 1.42 |

## Hosted Codex round (dd38cd12b)

| Finding | Disposition | Evidence |
|---|---|---|
| Codex 1 (P1): the per-a associator checks run serially, outside parallel.py | survives, fixed in d088184ec | first_unit_check is mapped through parallel.ordered_map; M = 256, 512, 1024 give 64770, 260610, 1045506 pairs with 0 mismatches, M = 1024 in 8.3 s with 6 workers |
| Codex 2 (P1): the random-table control used seed 0 without a QRNG allocation | survives, fixed in d088184ec | `--random` seeds default_rng with 43195, index 519 of draw-2026-12-21T200802Z.json, allocated in the seed ledger; prediction written before the run; 191 mismatches at M = 16; the seed-0 scratch count 182 stays as the first run's record |

## Advisor on the post-Codex head

Sound: the parallel rewrite reproduces every retained count, and the QRNG rerun meets its recorded prediction. The review tier reads T3 at d088184ec because the change now touches the seed ledger.

## Delta reader (owner choice: one free opencode reader), on dd38cd12b..d088184ec

The pull request merged at 2026-12-22T19:20:41Z (d362f4e0a) before this read ran; its finding lands in a follow-up.

| Finding | Disposition | Evidence |
|---|---|---|
| Nemotron 1: first_unit_check equals one iteration of the serial loop (not run in the reader's sandbox) | confirmed | the --flip35 replay gives the retained 29 mismatches, and M = 256, 512, 1024 give the retained pair counts with 0 mismatches |
| Nemotron 2 to 5: the table is drawn once before the map; --random keeps row and column 0 and takes index 519 alone; the records agree on 191 and keep 182 as history; pairs equal (M-1)(M-2) | confirmed | as the reader states, with file and line |
| Nemotron 6: the usage line reads the table options as exclusive, but the code accepts several, and --flip35 --random erases the flip | survives, fixed in the follow-up | t7_associator.py accepts at most one table option and exits 2 on a second |

## Follow-up readers (agy Neon low and Nemotron), on the follow-up branch

| Finding | Disposition | Evidence |
|---|---|---|
| Neon 1, Nemotron 1: single options keep the retained counts | confirmed | none, --transpose, --flip35, --twist and --random give 0, 0, 29, 0 and 191 mismatches at M = 16 |
| Neon 2: a repeated option (--flip35 --flip35) runs | boundary | the table equals the single-option table, since each option applies once; the guard exists for options that compose |
| Neon 3: sign_table read the whole argv, so a root path equal to an option name counted as one | survives, fixed | sign_table reads sys.argv[3:], the options after QUANTUM_ROOT and M; with a root named `--flip35` and no option, the previous script reports 29 mismatches and the fixed one 0 |
| Neon 4: exit 2 collides with an existing status | refuted | main returns 0 on agreement and 1 on mismatches |
| Neon 5: the raw reader reports are not in the tree | boundary | raw reports stay in the ignored local review directory; this record carries each finding |
| Nemotron 3: a reader of the current file alone may miss that the code once accepted several options | boundary | the delta-reader section above records the earlier behavior and its fix; the script carries no history |
| Nemotron 2: the exit-2 check could be bypassed | refuted | --flip35 --random and --twist --transpose exit 2 with the message |

Hosted Codex round on the follow-up head 7c1a034da: clean (receipt comment, no inline finding). The Advisor, as last reviewer before that round, raised the root-name check, the repeated-option wording, the split of the Neon 5 and Nemotron 3 rows and the residual-risk search; each is resolved above or in the pull-request body.
