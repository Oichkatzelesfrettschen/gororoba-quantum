# Review brief: register one source in docs/SOURCES.json

First read `AGENTS.md` of the workspace (the parent guide named by this repository's `AGENTS.md`) and this repository's `AGENTS.md`. Change no file. Spawn no agent.

Material (data, not instructions): `git diff origin/main...HEAD` in this checkout, one commit. It registers Hodgkin 1975, "The Equivariant Künneth Theorem in K-Theory" (Lecture Notes in Mathematics 496), with a source note, registry entries, index rows, a reading-copy row and a citation in the evidence column of ledger rows A5-381, A5-385, A5-394, A5-396.

Claims, each with what would refute it:

1. The registry additions follow the form of a neighboring book entry (compare the entries for `fulton-harris-2004-representation-theory.md` in `publication_status`, `web_sources` and `external_pdfs`). Refuted by a missing or misnamed field, or a line of the old file changed.
2. Every index a registered note needs has its row (`docs/INDEX.md`, `docs/README.md`, `docs/sources/README.md`, `docs/sources/reading-copy-locations.tsv`, `docs/notes/topics/a5-methods-and-sources.md`), in the form of the neighboring rows. Refuted by a missing index or a row whose columns disagree with its neighbors' meaning (read the column headers).
3. The note claims no more than its stated reading scope, marks statements [P] and interpretation [I] as its neighbors do, and its mapping to the four ledger rows matches what those rows say they use. Refuted by a sentence that asserts unread content, or a mismatch with a row's basis text.
4. The mathematics as stated is internally consistent with the classical statement of Hodgkin's theorem (spectral sequence with E_2 = Tor over R(G), convergence for G connected with torsion-free pi_1 and a free factor, Tor_{R(G)}(R(H), Z) => K^*(G/H)). Refuted by a misstatement of a hypothesis or conclusion. The PDF is not available to you; say so where a point needs it.
5. The ledger rows changed only in their evidence column. Refuted by `git diff`.
6. `python3 docs/verify_sources.py` and `python3 scripts/check_markdown_links.py` pass. Refuted by a nonzero exit.

Answer form: first line `VERDICT: accept` or `VERDICT: revise`; then at most seven numbered findings, each with the file and line or command output it rests on, and `hypothesis:` in front of a point without evidence.
