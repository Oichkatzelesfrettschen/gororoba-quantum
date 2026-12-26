# Neutral home folders in the retained contract archive

Tier T2. The change writes the home folder of four build logs in
`docs/evidence/formal_certificates/observable-contracts.tar.gz` as `/home/worker`, updates the digest records, and removes
one compiled Python file with its digest line.

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | Gemini 4 Neon, on 5723d643e | The record says that the change removes owner names, but the earlier archive holds none; the repacked archive adds PAX headers for 95 long paths | Fixed in the next commit: the record names the PAX headers and claims nothing on owner names |
| 2 | OpenCode Iceman, on the corrected head | Six claims on members, digests, citations and wording hold | No change |
| 3 | OpenCode Nemotron 3.5 Lightning, on the corrected head | The same six claims hold | No change |
| 4 | Advisor | The archive is pinned by digest and changes in place, where a pinned file otherwise gets a successor | Boundary: a successor beside the archive keeps the earlier logs in the tree. Every record of the digest is in the same directory and changes with it, and three sibling repositories cite none of the retired digests |

Checks on the corrected head: `sha256sum -c SHA256SUMS` (17 files), the member list over the extracted archive (257 members), `sha256sum -c sha256.txt` in the run directory pass. Gate `core-behavior-01`: 300 pass and
`test_retained_qrng_references_match_the_runtime_ledger` fails; it fails on main at ab6ca6806 without this change as well,
on a reference in `results/live/2026-12-26T012736.461313Z/case_meta.json`.
