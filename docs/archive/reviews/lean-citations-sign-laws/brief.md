# Review brief: citations of eight Lean files

The diff changes text alone. It cites eight Lean files of gororoba-math at commit ac1345cd63773cad6ac9ee7ebe5c894c7d3443b5 in eight rows of
`docs/evidence/a5-exceptional-fibers/ledger.tsv`, three evidence notes, `docs/notes/wheels-carlstrom.md` and the docstring of
`gororoba_quantum/wheel_algebra.py`. Read `git diff origin/main...HEAD`. Each claim names what refutes it.

1. Each cited theorem says what the citing sentence says, with its hypotheses. Refuted by a sentence wider than its theorem: a field,
   level, characteristic or nonzero condition that the text drops.
2. A5-770: Lean covers the closed form and the parity law for every subgroup with at least four elements, and leaves the census of
   twelve classes open. Refuted by text that reads as if the whole row were machine-checked.
3. A5-763: Lean covers the counts and leaves the isotropic lines open. Refuted the same way.
4. A5-262, A5-662, A5-757, A5-764: the Lean sign equals a transcription of the loop of `cd_core.cd_sign`, and that the
   transcription is the Python text is read, not proved. Refuted by a row that now claims a proof about the Python code.
5. The wheel text covers every field and size for the Lean loop, and calls the match with `solve` a reading.
6. No claim, status or falsifier cell of the findings ledger changes. Refuted by one such cell in the diff.
