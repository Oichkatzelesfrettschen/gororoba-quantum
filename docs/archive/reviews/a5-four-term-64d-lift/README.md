# Four-term A_5 blocks lifted to A_6 (PR 1174, MATH-332, A5-754): local review

The owner chose the reviewers on 2026-12-05: codex on `gpt-daybreak-blue-latest` at low effort, and agy on
`gemini-4-neon-low` as red team. Both read one brief at head 38ab5a2e1 and worked read-only. Neither ran Python, since
the review host takes no jobs, and `git status` was clean after both runs. Codex could not reach GitHub, so it did not
read the pull-request body. Both called the finite computation sound. The Advisor read last.

| Finding | Reviewer | Disposition |
|---|---|---|
| The documentation-map row sat above the title of `docs/README.md`, outside its table | codex, agy | fixed: the row sits in the evidence table after the four-term block row |
| The map row called the 8 x 8 blocks signed copies and named the ambient fold index 2^32 | codex | fixed: the row names signed copies on (O, 0) and (0, O) only, the doubled Gram spectrum on (O, +-O), and the kernel index 2^(r/2) |
| `kernel_reconstructed` stayed true when no signed equivalence was found, and L3 omitted the signed-equivalence flag; the census lacked an (O, 0) signed-equivalence count | agy | fixed: a block without a signed copy fails the kernel check, L3 requires the flag, and the census counts L1 signed equivalence (1085) |
| The L6 control exercised only the (O, 0) half of the coefficient-2 mutant | codex | fixed: the self-test scales (O, 0), (O, O) and (O, -O), and requires that a block with one doubled entry is not read as a signed copy |
| The module docstring named only L1 to L6 | agy | fixed |
| The four lifts may share one kernel, which would place the 2^(r/2) index on one lattice | agy | tested as L9, written before its run (95dfe7971): held on all 1085 operands; the index derivation from it stays open |
| The 2^(r/2) index may come from a decomposition K_1 (+) K_1 | codex | open: recorded as a hypothesis in the record's README; not tested |
| The pull request carries link repairs of the merged chart-route review | codex | boundary: the repairs make `scripts/check_markdown_links.py` pass on main, and a separate pull request would cost its own hosted round |
| The Evidence section of the body omits `docs/README.md` | agy | fixed in the body |
| The prediction table and the 64D operator share the `cd_sign` recursion | codex | boundary: the four doubling cases were derived by hand from `cd_core.py` by both reviewers, which narrows a shared defect to the product convention itself |

After the review, the compiled-cost half of MATH-332 was added as an exploratory record
(`docs/evidence/a5-four-term-64d-lift/compiled-cost/`), with its predictions written before any transpile.
