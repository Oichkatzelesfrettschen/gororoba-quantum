# Review: one exact rank and kernel helper

Pull request 1689, tier T3. The brief held seven claims with their falsifiers: the echelon form over Q(i), ranks and kernels
modulo every prime below 2^64, equal results in the changed scripts, a comparison test that fails on a wrong helper, a reason
for every copy that stays, docs/PYTHON.md, and the two prose additions. Readers: agy (gemini-4-neon-high) on 4d0ac2695, fix
first; then, on 4b7f1a2c0, vibe (mistral-5-0-flash, max), fix first, OpenCode (auto-t3, deepseek-v4.1-flash), fix first, and
Andorra (Qwen 4 35B), proceed. Three readers compared the helper with eliminations of their own on 300 to 2,000 matrices and at primes up
to 2^64 - 59, without a difference.

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | agy | Every comparison matrix has full column rank, so a constant rank passes | Fixed: rank 4 matrices and all transposes |
| 2 | agy | `a5_char0_rank_gate.py` is an unpinned copy | Fixed: it calls the helper. A dated survey in gororoba-infrastructure names its former sha256; no check recomputes that survey |
| 3 | agy | docs/PYTHON.md names a rank over Q and more compared copies than seven | Fixed |
| 4 | agy | The pairing check of `gaussian_rref` cannot fail | Fixed: it compares the partner pivot |
| 5 | agy, OpenCode | A wrong width or a ragged matrix passes silently | Fixed: ValueError |
| 6 | vibe | The branch deletes the rule of `ci/layout-and-gates.md` | Rejected: the branch was behind main, which added it; main is merged |
| 7 | vibe, OpenCode | Rational-rank eliminations stay in six scripts | Kept: the helper has no rank over Q, which lies outside this change |
| 8 | Andorra | `abs(value) % prime` in `rank_mod` passes the comparison test | Kept: the self-test fails on it, and CI runs it |
| 9 | OpenCode | The test passes a rank capped at 6, wrong echelon rows at full column rank, a fixed prime, and truncated fractions | Fixed: a matrix of rank 10, the echelon form against a pinned copy, a second prime with a matrix singular at one of the two, and fractional rows |
| 10 | OpenCode | `rank_locus_rotation_composite.py`, `wheel_zero_divisors.py` and `gaussian_certificates.py` keep copies | Kept: its FLINT echelon form stays and the code after it only reads off a basis over Q; a realified matrix handed to the pinned `moreno_stiefel_nullity.rank_mod` as the second route of its check; and row choices and determinants of a certificate |
| 11 | OpenCode | The clause in `ci/AGENTS.md` omits the limits of the rule | Fixed: "outside the forms listed there" |
| 12 | agy | The runbook count ignored the bot's thumbs-up | Read since: GitHub keeps one reaction a pull request, so the 159 reactions reach the last request of each alone; they change no count, and the row calls its counts upper bounds |
| 13 | agy | The row's byte bound, its place beside an older sample, and the numbers it skips | Fixed: 13.05 MiB, "a second sample", and the replies left out |
| 14 | vibe | The prediction names the numbers 590 to 930, the row 590 to 929 | Kept: the query asked for 930, which is no pull request; the row states the data |
| 15 | OpenCode | docs/PYTHON.md accounts for the pinned copies alone | Kept: it states what the test compares; rows 7 and 10 hold the others |
| 16 | OpenCode | "Certifies nothing over the rationals" is too absolute beside the rank bound | Kept: the sentence is older than this change and speaks of a null space, and the bound stands beside `rank_mod` |

Seven mutants of the helper each fail `tests/scripts/test_exact_rank_copies.py`: an empty kernel, conjugated rows, the width as
rank, a kernel sign, a rank capped at 6, reordered rows at full column rank, and a fixed prime. `arcs_num.py iso 32009` prints
the bytes of main in the modes basic and adapted. Nine
mutants of the copies, patched in a scratch process, fail it too: a width as rank in each of the seven, truncated fractions and
a fixed prime.

The Advisor read last. It upheld rows 6, 7, 8 and 10, asked for the reason now in row 10, and asked about
`gororoba_quantum/complex_skew.py`. That module keeps an elimination of its own: `kernel_chart` takes pivot columns from a SymPy
echelon form over Q(i) and builds a kernel frame, and `_rational_pfaffian` eliminates too. It stays because 17 tracked files pin
its bytes, and `tests/scripts/test_exact_rank_copies.py` does not compare it.

One hosted Codex round read ac4909acb: the comparison loops ran outside `parallel.py`. Fixed: each comparison is a worker under
`parallel.ordered_map`, and the seven mutants of the helper still fail. The test session gives each test one worker, where
the three maps take 1.8 s, 0.9 s and 0.1 s.
