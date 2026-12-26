# Review reconciliation: sampled pattern-class census of the wide family

Tier T3 (`workspace/review_tier.py`). Readers on a3d043cc8 and 647228822: agy `gemini-4-neon-low` (A) and Savant on the
OpenCode Go free route (S), from the brief beside this file. The owner chose no further reader on 2026-12-23. Savant's shell was refused, so it read files only. Raw
reports stay in the ignored `docs/local/reviews/wide-pattern-census/`.

| Finding | Disposition |
|---|---|
| A1, S2: slab 6's NaN prefilter model reads as an empty slab in the output | survives; 647228822 adds require_finite_model, which refuses a slab with a non-finite model, with a test on NaN and infinite inputs. The retained wide output keeps its bytes, and the record names slab 6 unsampled and states that the output predates the refusal |
| A2: QRNG index 6 seeds two tests | survives; 647228822 gives the host-device parity test index 15 |
| A3: a sample with no colliding class returns the interval [1, 1, 1] | survives; 647228822 reports no upper end for it, with a test of both bootstrap paths |
| A4: device parity is quoted for one strip | survives; 647228822 retains the parity output and quotes both strips (relative differences 2.5e-16 and 1.7e-16) |
| A5: the bound's convexity is attributed to the concave class cost | survives; 647228822 attributes it to the per-member cost k* / (k + k*) in the script and the record |
| A6, S4: pair inclusion within a slab is multinomial, not independent | survives; S4's magnitude holds on expansion (pi_ab about M(M - 1) q^2, a relative deficit of 1/M), and A6's M q^2 is the absolute term; 8a6450f38 states the 1/M bias, at most 3.0e-7 in the wide slabs and 3.2e-6 in the calibration |
| S1: no ledger row covers the two QRNG draws the census used | survives; 8a6450f38 adds 22 reserved rows naming the results record, which lists each index, value and use; `ci/seed_provenance.py --check` (whose whole-tree run checks reserved rows) passes |
| S3: the bootstrap cannot see a large class sampled once or not at all | survives as a stated limit; 8a6450f38 says so in the record, with the decision margin: the neighborhood bound reaches 125 only at K_w = 2,063, 17 times the largest upper end |
| S5: "no pattern-stack scorer" is wider than the bound | survives; 8a6450f38 narrows the verdict to a mix of one image per shift-normalized pattern and per-member gathers, and names per-bin partial sums as outside it |
| S6: the generator check compares two calls of one function | survives as a statement; 8a6450f38 names the exact pass against the retained census as the independent calibration evidence |
| S (unverified): amendment order | settled by A: every commit of the prediction record precedes the results commit, read from `git log` |
| S (unretained): the slab 6 Halton check and sizing.json | survives as a label; 8a6450f38 marks both unretained |

Validation at 8a6450f38: `python3 -m pytest -q -p no:cacheprovider tests/test_tess_blind_s19_ccd3_pattern_census.py`, 10
passed; ruff format, ruff check and mypy clean on the new files; `ci/seed_provenance.py --check` and `--runtime` pass;
`scripts/check_markdown_links.py` and `ci/check_us_spelling.py origin/main` pass.

## Last reviewer

The Advisor read the reconciled head 46362b81e with every finding above.

| Finding | Disposition |
|---|---|
| The verdict covers slab 6, which the census never sampled, on the word of an unretained sizing file | survives; the verdict covers slabs 1 to 5, the slabs the current scorer builds; sizing.json is retained, and the record gives its slab 6 reading (0 of 3,822 admitted Halton points reach sector 73) with a worst-case K_w of about 460 under the 2,063 line |
| The pairless-interval test seeds its generator outside the seed gate | survives; it takes index 6 of the 065801Z draw, with a reserved row |
| The device-parity output was committed without a local-path check | checked; a search for home folders, account names and host names over the four outputs finds nothing |
| The margin is stated only at the census member count, and the README and commit quote different bounds | survives; the record adds the margin against the pre-registered 780 (6.4 times), and the README quotes 8.3 |
| Calling sizing.json the likelier error ignores the coarse wide lattice | survives; the record gives per-slab ratios of 1.04 to 3.45 against agreement on the narrow family, and states the coarse-lattice hypothesis with the check that separates it |
| The retained outputs name no producing commit or command | survives; the record's Replay table gives both, and the head's wide replay names slabs 1 to 5 |
| Mismatches: 1,898 s against 1,904 s, four amendments against five entries, three outputs against four | survives; each corrected |
| CI on the head unread | read: contracts, lint, spelling and types pass; the test shards start at `gh pr ready` |

## Hosted Codex round

One round on ba1786365, requested 2026-12-23T07:50:44Z: a clean result (verdict clean-comment at 07:56:37Z), no inline
finding.
