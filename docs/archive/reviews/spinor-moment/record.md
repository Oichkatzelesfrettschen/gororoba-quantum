# Review record: the sharp spinor-moment inequality of openai/math family 381

Pull request 1209 checks Theorem 3.1 of "Polynomial monopole degrees and infinitely many exotic four-spheres" on its
finite-dimensional statement and files a paper note for the family.

The review is tier T3, since the change exceeds 300 lines. Reviewers: `codex` on gpt-daybreak-blue-latest at high
effort and `agy` on gemini-4-neon-high, one brief, reading head 82377b673; the owner declined further readers. Raw
output stays in the ignored `docs/local/reviews/spinor-moment/`.

The corrections to the preregistered text were committed in 1410c0768, before the second run. The fixes are in
a38517745 (code, record, gate, claim) and d165f7255 (README, note, registry).

| # | Finding | Raised by | Verdict | Evidence or fix |
|---|---|---|---|---|
| 1 | P2 in PREDICTIONS.md has a degree-8 term, and the claim states the unit-sphere form at nonunit points | codex, agy | survives | PREDICTIONS.md keeps the original and adds the homogeneous form the script checked; claim restated |
| 2 | (4/7)^32 assumes independent uniform draws, not one seeded stream | codex | survives | README and claim give the bound for the ideal sampler and call the run a deterministic finite test |
| 3 | The reading copy belongs in the private documents repository | codex | refuted | gororoba-documents-public's README admits the Apache License 2.0, which covers the repository's files; the rights record now says so |
| 4 | The three Khovanov-route PDFs and the comparator configuration lack registry entries | codex, agy | survives | four web-source entries added, the PDFs with a search-only reading scope |
| 5 | Serial loops over independent fits break the `parallel.py` rule | codex, agy | survives | inputs drawn first in the first run's order, then mapped; gate gets `"workers": "all"`; 5 s in place of 20 |
| 6 | C2 as run differs from the preregistered sharpness example and shares the D generators | codex, agy | survives | C2 now builds the sharpness spinor (error at most 1.7e-16 at every rank); the old check is C3; the pairing builds its own D generators |
| 7 | C1 cannot separate Theta from -Theta | codex, agy | survives | coordinate fixtures C4 in the self-test, and a test showing -Theta passes the identity |
| 8 | `main` writes and checks a record with failed verdicts | agy | survives | a failed verdict stops both |
| 9 | `real_dimension` counted eigenvalues of an invertible matrix | agy | survives | Theta checked as an integer involution; dimension is the column count of the basis, checked orthonormal and fixed by Theta |
| 10 | "Every minimizer" exceeds 64 samples | codex, agy | survives | "all 64 returned minimizers" |
| 11 | The note says the 57-page PDF was read in full | codex, agy | survives | "read through page 9 (Sections 1 to 3)" |
| 12 | 18 text files, not 17 | agy | survives | 17 text files and the PDF, from `git ls-files` at 231fff3d |
| 13 | Proposition 3.2 transcribed without its range, scale and orientation | agy | survives | 1 <= r <= 4, sqrt r X_a, oriented frames |
| 14 | "Cayley" count in the Khovanov papers | agy | survives | three of the four papers that use Khovanov homology, each hit "Cayley-Hamilton" |
| 15 | The rank-three hardware lead implies native qutrit hardware | codex | survives | D fits a three-dimensional subspace of two qubits |
| 16 | Rounding: 1.6e-8, 4e-16, 0.04166666670 | agy | survives | 1.7e-8, 4.4e-16, 0.0416666667 |
| 17 | QRNG index 25 skipped | agy | boundary | index 25 is allocated to `scripts/cd_left_gram_spectrum.py` on pull request 1208; whichever lands second takes a trivial merge |
| 18 | Conjecture: the sedenion quartic moment is a purity defect, and its maximum follows top zero divisors | agy, codex | survives as a lead | at d = 16, (1/16) tr M_a^2 - 1 = tr(G)^2 - tr(G^2) for the Gram matrix of (u, v), by hand from BCDI Corollary 7.3; the d = 32 maximum hypothesis is in the note with its test |
