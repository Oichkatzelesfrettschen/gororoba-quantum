# Review record: identically repeated roots of kernel compressions (pull request 1412)

Brief: [brief.md](brief.md); the second reader had the same brief with the dispositions of the first pass. Tier T3: more than 300 changed
lines and a path under `ci/`. Raw reports stay in ignored files. The tree check of the agy launcher ended the first-reader run with exit 5: a line for another branch changed in the shared git configuration while the reader ran. HEAD and `git status` of the reviewed worktree were unchanged, so the report was read without a rerun.

| Reader | Model, effort | Commit read | Outcome |
|---|---|---|---|
| Advisor, first read | advisor tool | e3d5ce080 | no gap in Theorems 1 to 6; asked for more directions in R2 |
| agy | gemini-4-neon-high | 89a2e2733 | 5 findings, 4 conjectures; Theorems 1 to 6 not falsified |
| opencode | opencode-go/deepseek-v4.1-flash#high | d539e42ad | 7 findings, 3 conjectures; theorems and counts not falsified |
| Advisor, last read | advisor tool | 30ae9e9ea | no further finding on the record; asked for a merge of main and this record |

## Findings and dispositions

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | agy 1 | row A5-788 gives a Taylor order that fails at nullity-4 points with Q = G = 0, and calls -w_h^2 a simple root on Iso for every w | Fixed in d539e42ad |
| 2 | agy 2 | `root_key` issues a certificate at multiplicity below 2, `orbit_item` skips a zero of F, `validate` accepts five corrupted records | Fixed in d539e42ad: "no certificate", both zero patterns compared, the table pinned row by row |
| 3 | agy 3 | w1 and w2 are read at one point per class of sign patterns, and the text says every point | Fixed in d539e42ad (README, A5-789, A5-790) |
| 4 | agy 4 | small gaps in the proofs of Theorems 2, 5 and 6; A5-790 lacks the proof-checker caveat | Fixed in d539e42ad |
| 5 | agy 5 | the self-test misses a certificate that reads a basis alone, the index sum 0 and `root_key` | Fixed in d539e42ad with one control each |
| 6 | opencode 1 | that every repeated root is -w_h^2 is stated and not checked | Fixed in 30ae9e9ea: gcd(s, s') is read at both operands of every certified point, and the statement holds |
| 7 | opencode 2 | 179,712 and 8,448 are in no key and no require | Fixed in 30ae9e9ea |
| 8 | opencode 3 | the statement on the 1,344 doubles needs "four-term" and "nullity 4" | Fixed in 30ae9e9ea |
| 9 | opencode 4 | `validate` accepts a direction changed in both lists and unread fields at Iso | Fixed in 30ae9e9ea |
| 10 | opencode 1, 5 of the claims | Phi_n is not shown to be a polynomial; purity, the origin and the principal-Pfaffian fact are unstated | Fixed in 30ae9e9ea |
| 11 | opencode 6 | the double of a double is exact at two operands, and the text calls it exploratory | Fixed in 30ae9e9ea; that D_y vanishes for every w there stays open |
| 12 | opencode 7 | no control on the number of sign classes at (2, 9, 26) | Fixed in 30ae9e9ea |

## Conjectures from the readers

- For M(a) = 0 the m-fold double of a has dim_C M = 2^m - 1 and s a (k/2)-th power of a polynomial of degree 2^(m - 1) (agy, float at m = 1, 2, 3). It would settle item 11. Open.
- The four-term points of A_6 at nullity 8 with a line of scalar squares are the doubles of A_5 points (agy). Proved by inclusion and count in the README.
- At nullity 12 the rank bound is necessary as well (opencode), and no point of A_7 with c >= 64 escapes Theorem 6 (agy). Open.

## Checks

At 30ae9e9ea: `--check`, `--self-test` and 25 tests pass; hosted `lint`, `types`, `contracts` and `spelling` pass. The full test lane is not run.
