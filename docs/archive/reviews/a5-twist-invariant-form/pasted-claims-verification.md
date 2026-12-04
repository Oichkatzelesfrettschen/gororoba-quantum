# Verification of four pasted analyses: positron literature, repository mapping, operator bridges

Four analyses by outside language models reached the owner on 2026-12-03: a survey of laser-driven positron
production, a mapping of the gororoba repositories onto that topic, and two copies (one truncated) of fourteen
derivations that link the A_5 left multiplications to operator models of physics. Their text is not retained; each
claim appears here once, paraphrased, with its verdict.

Verdicts: **holds** (checked against the cited source or by proof), **partly** (the stated part holds, the rest is
corrected), **wrong**, **hypothesis** (no check decides it yet), **cannot check** (the source is not held).
Evidence classes: *read* (a page of the cited work), *file* (a line of a repository file), *proof* (a derivation
written here or cited), *exact* (a retained exact computation).

The surviving connection is a shared identifiability test: which parameters of a linear model a given set of
observables can separate. Nothing below is evidence that A_5 changes positron production or models a physical source.

## 1. Literature figures

Each work was resolved by DOI or arXiv identifier and read in the copy named; pages are those of that copy.

| # | Work | Claim | Verdict | Evidence |
|---|---|---|---|---|
| L1 | S. Jiang et al. 2021, Appl. Phys. Lett., doi:10.1063/5.0038222 (read as the Research Square preprint rs-53834 v1) | laser of 500 J and about 700 fs | holds | read, p. 6 |
| L2 | same | about 100% gain in laser-to-positron conversion efficiency | holds | read, p. 3 |
| L3 | same | about 50% more positrons than the flat target | holds | read, p. 8 |
| L4 | same | 10 MeV increase in positron energy | holds | read, p. 3 |
| L5 | Foster et al. 2026, arXiv:2610.23243 v1 | about 9 mJ in the focal spot of a 25 mJ, 14 fs pulse | holds | read, pp. 1 and 3 |
| L6 | same | about 10^3 positrons at 0.8-1.7 MeV over 100 accumulated shots at 10 Hz | holds | read, p. 1 |
| L7 | same | positrons at 1 kHz | partly: the positron measurement ran at 10 Hz; electron acceleration alone is shown at 10 Hz, 100 Hz and 1 kHz | read, p. 1 |
| L8 | same | wakefield electrons through a mm-scale lead converter, a mechanism distinct from direct irradiation of a structured solid | holds | read, p. 1 |
| L9 | Chen et al. 2009, Phys. Rev. Lett. 102, 105001 (OSTI manuscript) | up to 2 x 10^10 positrons per steradian from mm-thick gold | holds | read, p. 3 |
| L10 | Y.-C. Wang et al. 2020, Sci. Rep., doi:10.1038/s41598-020-61964-6 | simulation: about 10^9 positrons from a 6 J femtosecond laser | holds (1.3 x 10^9 in the text) | read, pp. 1 and 2 |
| L11 | Streeter et al. 2024, Sci. Rep., doi:10.1038/s41598-024-56281-1 | at least 10^5 positrons in a 5% bandwidth near 600 MeV | holds | read, p. 1 |
| L12 | Liang et al. 2015, Sci. Rep., doi:10.1038/srep13968 | positron-to-electron ratios up to about 50% (Pt rod) | holds | read, p. 1 |
| L13 | Audet et al. 2021, Phys. Rev. Accel. Beams 24, 073402 | projected operation with a mJ-scale kHz laser for lifetime spectroscopy | holds; a simulation, the experiment gives about 10^3 positrons per shot in a 50 keV slice | read, p. 2 |
| L14 | Gahn et al. 2000, Appl. Phys. Lett. 77, 2662 | early table-top positron source (220 mJ, 130 fs, 10 Hz) | holds | read, pp. 1 and 5 |
| L15 | Sarri et al. 2013, Phys. Rev. Lett. 110, 255002 (arXiv:1304.5379 v1) | collimated ultrarelativistic positron beams from an all-optical setup | holds (divergence about 3 mrad, duration at most 30 fs) | read, p. 1 |
| L16 | S. Jiang et al. 2016, Phys. Rev. Lett. 116, 085002 (arXiv:1509.04951 v1) | Si microwire arrays raise the total and cut-off electron energy | holds | read, p. 1 |
| L17 | Terzani et al. 2023, Phys. Rev. Accel. Beams 26, 113401 (arXiv:2309.01895 v1) | computational scheme for positron capture in a plasma stage | holds | read, p. 1 |
| L18 | Rusby et al. 2025, Phys. Plasmas, doi:10.1063/5.0268549 (read as the DOE accepted manuscript, OSTI record 2585289) | four micro-wire configurations, 10 ps pulses, electron temperature near 6 MeV in every shot | holds | read, p. 1 |
| L19 | same | best shots about double the positron yield; publication date 2025-07-03 | partly: the text gives an enhancement of up to a factor of 2; OpenAlex records the date 2025-07-01, and the manuscript prints no day | read, p. 11; OpenAlex record |
| L20 | F. Jiang et al. 2026, Phys. Plasmas, doi:10.1063/5.0314051 | simulation: 2.67 x 10^10 positrons, 114 MeV cutoff | holds as a simulation result, not a measured yield: a three-dimensional particle-in-cell and Monte Carlo simulation at 5.5 x 10^20 W/cm^2 gives 2.67 x 10^10 positrons with a cutoff energy of 114 MeV | read in the filed publisher copy (gororoba-documents-public, sha256 `d9f78e7cbbfd98ed3517a1ab27c16ec2484ab579173a61f22c375db8390aca42`), p. 1 (abstract) and p. 7 (the Monte Carlo results of Fig. 8 and the conclusion) |
| L21 | same | attributed in the survey to the group of L1 | wrong: the first author is Facan Jiang; L1 is by Sheng Jiang | OpenAlex records of both works |
| L22 | Alexopoulou 2026, Opt. Laser Technol., doi:10.1016/j.optlastec.2026.116439 | fast end-to-end analytical model of laser-driven pair production | holds for existence; content not checked: full text not held after the open-access, publisher, browser, Sci-Hub and Library Genesis routes (last tried 2026-12-04); the citation is kept for a future model | OpenAlex record |
| L23 | ELI-ALPS SYLOS2 specification page | upgrade from 35 mJ to 75 mJ | not checked: the page renders only in a browser; routes tried: the first reader's fetch outside a browser; no browser fetch was run; L5 states 25 mJ for the system as used | - |
| L24 | Yu et al. 2024, Rev. Mod. Plasma Phys.; He et al. 2021, Commun. Phys.; Fedotov et al. 2023, Phys. Rep.; Depies, Smith and Ashburn 2024, J. Algebra | the works exist and treat the stated subjects | holds | read, p. 1 of each |

## 2. Statements about the repositories

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| R1 | gororoba-open names positron transport as a target of its identifiability kernel | holds; a benchmark target, with no measured gain | file: gororoba-open `experiments/identifiability/RESULTS_2026-09-09.md`, line 58 |
| R2 | the C-053 pathion mapping gives every layer the same optical index | holds | file: gororoba-open `crates/materials_core/src/pathion_toy_mapping.rs` |
| R3 | its absorptance column is a transfer-matrix result | wrong: the column is `1 - ((n-1)/(n+1))^2 = 0.925620`, a single-interface transmittance of the lossless index; the transfer-matrix absorptance of the stack at 550 nm is 0.3320 | file: same; gororoba-open pull request 331 |
| R4 | C-010 (nonlocal algebraic metamaterials) is closed as a negative result; C-053 is retained as a toy | holds | file: gororoba-open `registry/claims.toml` |
| R5 | a kernel-checked A_5 Stiefel zero-divisor statement exists | holds | file: gororoba-math `rocq/quantum/StiefelA5ZeroDivisor.v` |
| R6 | scalar mutations have Gram spectrum {1 (twice), t^2 (30 times)} at a basis unit, traces 2 + 30 t^(2k) | holds | exact: [a5-scalar-mutation-identifiability](../../../evidence/a5-scalar-mutation-identifiability/README.md), claim 4 |
| R7 | displayed values 9.5 (trace), 0.03296 (variance) and 0.373961 (ratio) at t = 1/2 | holds: 2 + 30/4, (15/256)(3/4)^2 and 60 (3/4)^2 / (19/2)^2 | proof (arithmetic) |
| R8 | the box-kite fusion channels simulate fermions or antimatter | wrong as physics: the registry records a structural isomorphism of fusion rules with no Hamiltonian, Hilbert space or decoherence model | file: gororoba-open `registry/claims.toml`, claims C-1350 to C-1352 and C-011 |

## 3. The fourteen derivations

Notation: L_x is left multiplication by x in A_k, u is pure (zero real part), L^Q_u is left multiplication in the
twisted product of [a5-twist-invariants](../../../evidence/a5-twist-invariants/README.md).

| # | Claim | Verdict | Smallest reason | Evidence |
|---|---|---|---|---|
| D1 | x -> L_x is a faithful linear embedding into matrices | holds; elementary | L_x 1 = x. The map is linear and injective and is no algebra homomorphism (D2) | proof |
| D2 | the associator is the defect of composition: (L_(xy) - L_x L_y) z = (x, y, z) | holds; a definition unfolded | - | proof |
| D3 | L_u for pure u is skew, so exp(s L_u) is orthogonal and i L_u is Hermitian | holds; known | L_x^T = L_(conj x) | gororoba-math `dot_mul_adjoint`, `toMatrix_mulLeft_neg` (kernel-checked) |
| D4 | the annihilator of u is a stationary sector of that flow | holds; elementary | exp(s L_u) fixes ker L_u pointwise | proof |
| D5 | a positive-definite metric compatible with every twisted pure left multiplication forces a scalar twist | holds, in a stronger form: a nonzero symmetric invariant form exists exactly when Q is scalar, with no positivity premise and for non-symmetric Q. The statement concerns the family over all pure basis units; it excludes no Hermitian representation of one operator | block computation, then step 3 of A5-736 at every unit | exact and proof: [a5-twist-invariant-form](../../../evidence/a5-twist-invariant-form/README.md), ledger row A5-745 |
| D6 | the annihilator of u is the top eigenspace of the alternativity defect D_u = -(L_(uu) - L_u^2) | partly: ker L_u = ker(D_u - \|u\|^2 I) holds for every pure u, and that space is the top eigenspace only when ker L_u is nonzero (a zero divisor); at a basis unit L_u^2 = -I, D_u = 0 and the annihilator is 0 | D_u = \|u\|^2 I + L_u^2 with L_u skew, so D_u has eigenvalues at most \|u\|^2 and ker(D_u - \|u\|^2 I) = ker L_u^2 = ker L_u | proof; ranks in [a5-associator-observables](../../../evidence/a5-associator-observables/README.md) |
| D7 | the Hermitian dilation [[0, A], [A*, 0]] of a square A has twice its nullity | holds; generic linear algebra | nullity A + nullity A* = 2 nullity A | proof; [a5-complex-kernel-map](../../../evidence/a5-complex-kernel-map/README.md) uses the real form [[A, -B], [B, A]] for the same nullities |
| D8 | R(t) = 60 (1 - t^2)^2 / (2 + 30 t^2)^2 is a scale-free discriminator of the scalar mutation | partly: the formula holds and R vanishes exactly at t = +-1, but R is not injective in \|t\|: R(1/sqrt 2) = R(3) = 15/289, and s' = (1 + 7s)/(15s - 7) pairs every s = t^2 > 7/15 other than the fixed point s = 1 with a second magnitude | variance of the Gram spectrum over its squared mean | exact: [a5-twist-invariant-form](../../../evidence/a5-twist-invariant-form/README.md), section F3 |
| D9 | an isometry W with T W = W L_u carries ker L_u onto ker T within im W and preserves the compressed Gram operator | holds; generic | W is injective and W* W = I | proof |
| D10 | with T W = W L_u + E and \|E\| at most eps, the compressed Gram operators differ by at most 2 \|L_u\| eps + eps^2 | holds for an isometry W (W* W = I, as in D9); generic | expand (W L_u + E)* (W L_u + E) and use W* W = I | proof |
| D11 | a pure L_u serves as the coefficient matrix of a quadratic Majorana Hamiltonian; its kernel counts zero modes | holds as a construction: any real skew matrix does, and the real kernel dimension counts Majorana zero modes (half that many complex modes). It gives an encoded model of 16 fermionic modes (Fock dimension 2^16), which is no statement about physical fermions | L_u skew (D3); Pf(K) = 0 exactly when ker K is nonzero in even dimension | proof; gororoba-open claims C-1350 to C-1352 for the boundary |
| D12 | a scattering operator S fixes the total loss I - S* S and leaves its partition among loss channels free | holds; elementary | any C with C* C = I - S* S splits in many ways once two channels exist | proof |
| D13 | a correspondence between A_5 and the QED interaction | hypothesis, with no mechanism stated; the survey itself lists it as open. A lone photon cannot convert to a pair (k^2 = 0 against (p_- + p_+)^2 >= 4 m^2), which the text states correctly | - | - |
| D14 | an algebra-specific enhancement of positron yield | hypothesis, with no mechanism stated; listed as open. D12 shows that a matched scattering operator would not decide it | - | - |

## 4. What the review adds

- One statement with Cayley-Dickson content: D5, recorded with its proof and exact replay as ledger row A5-745.
  Its proof reuses one step of A5-736 (the line kernel of A_(e_i)) at every pure basis unit and drops the definiteness and symmetry premises of that row; the literature search covered the works held here.
- One correction of a retained artifact: R3, repaired in gororoba-open pull request 331.
- One correction to the survey's use of D8: the variance ratio separates selected pairs of twist magnitudes and
  does not identify the magnitude.
- D1 to D4, D6, D7, D9, D10 and D12 are elementary or generic and receive no ledger row.
