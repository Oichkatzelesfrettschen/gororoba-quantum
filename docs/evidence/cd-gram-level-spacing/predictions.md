# Predictions: the level-spacing ratio of A = L_x^T L_x and the folding of its spectrum

Written 2026-12-25 UTC, committed before the ANU draw of the seeds and before the producer
`scripts/cd_gram_level_spacing.py` exists. Exploratory runs with literal seeds, outside any record, found the
mechanism below and sized every window; the record tests the windows on fresh seeds. The record succeeds
[the moment-levels record](../cd-gram-moment-levels/README.md), which measured the plateau near 0.584 and left its cause
open.

## Objects

t = 2^(n-1), h = 2^(n-2), J = L_t, and x' is the operand x without its coefficients at 0 and t. J anticommutes with
L_x', so with J as the imaginary unit L_x' v = M conj(v) for a complex antisymmetric matrix M of size t, and
A = (x_0^2 + x_t^2) I + L_x'^T L_x'. The unit e_0 and the vector x span the level |x|^2 (multiplicity 4). B_n(x) is the
compression of M to the complement of e_0, of odd size t - 1. The half units are h and t + h. The folded operands of level
n - 1, from the quarters a1, a2, b1, b2 of x (indices below h, h to t, t to t + h, above), are y+ = (a1 - b2, a2 + b1) and
y- = (a1 + b2, b1 - a2). The ratio r of a spectrum is the mean of min / max over adjacent gaps of its distinct
levels. The published values are those of Atas, Bogomolny, Giraud and Roux, Phys. Rev. Lett. 110, 084101 (2013), Table I:
0.5307(1), 0.5996(1) and 0.6744(1) for the orthogonal, unitary and symplectic ensembles. Every ratio below is the mean over samples, one ratio per sample.

## Part X: exact, one integer check per basis unit, n = 4 to 8

Each identity is linear in x, so the check on the 2^n - 2 units covers every real operand of that level.

- X1. J L_p = -L_p J for every p other than 0 and t, and L_p equals the antilinear map of an antisymmetric M_p.
  Falsifier: one unit.
- X2. For every p outside {0, h, t, t + h}, in the basis f(u) = e_u -+ i L_h e_u, 1 <= u < h, of level n - 1, the blocks of
  M_p between the two signs vanish and the diagonal blocks are 2 B_(n-1)(y+) and 2 B_(n-1)(y-). So B_n(x) is the direct
  sum of B_(n-1)(y+) and B_(n-1)(y-) with one border row, that of e_h, for every x without half units. Falsifier: one unit.
- X3. For p = h and t + h the diagonal blocks vanish, so a half unit acts between the two sectors alone. Falsifier: one block.

## Part C: the sectors of the letter commutant, exact

The operators that commute with every letter L_p^T L_q of a support have dimension mu
([the fixed-space record](../cd-gram-fixed-space/README.md)). At mu = 2 they are the span of I and J, the complex numbers, so
the letters give no sector beyond the complex structure and the sector ratio of the row is the pooled ratio. mu is counted here
by propagating the signs of a commuting signed translation along the letters; the self-test compares that count with the
group route and with the commutant solved over the integers at small n.

- C1. mu = 2 on at least 95 percent of the first 200, 100 and 40 unit supports at n = 8, 9 and 10. Falsifier: one level below.

## Part S: float singular values, fresh seeds, n = 8, 9, 10 with 600, 400 and 200 samples per family

| family | operand or matrix |
|---|---|
| unit | 2n distinct units, uniform, coefficient 1, the plateau of the levels record |
| split | the same with the two half units excluded from the draw |
| sector, union | the two folded blocks of each split sample: mean ratio of the two, and the ratio of their merged levels |
| gauss | all 2^n coefficients standard normal |
| gauss-1 | the gauss operand of the same sample with its two half-unit coefficients set to zero |
| gauss-all | the same with the half units and their folding preimages set to zero through depth n - 5 |
| unit-on | 2n units plus normal coefficients on the half units and preimages of depth 1 to 4, squared weight 2n per depth |
| DIII | a complex antisymmetric Gaussian matrix of size t - 1 |
| nested d | depth 0 is a DIII block of unit mean row norm; depth d joins two independent depth d - 1 matrices of half the size by one Gaussian border row of unit norm; d = 0 to n - 4 |
| three-row | two DIII blocks of size t / 2 - 2 joined by three independent Gaussian border rows: the wrong border |

Every operand family reads the levels of B_n, so the level |x|^2 is absent; the record also gives unit with it included.

Conventions. The singular values of a matrix of odd size are sorted downward, the last (the zero of odd antisymmetry) is
dropped, and the first of each following pair is squared: one level per pair. Levels closer than 1e-9 of the largest count as
one. Integer levels of the unit family stay in. One ANU value S seeds everything: sample i of family number f at level n
reads numpy.random.default_rng(SeedSequence(S, spawn_key=(f, n, i))). The sector and union values come from the split
sample, and gauss, gauss-1 and gauss-all from one operand; every other family, and every depth of nested, draws its own.

S6 reads nested at depth n - 5. That depth was chosen after the exploratory runs below, where the mean falls by about 0.015
from depth 1 to depth n - 4, so the nested matrix has one chosen integer; the record reports every depth.

Exploratory means, literal seeds, same sample counts (standard errors 0.0011 to 0.0020):

| n | unit | split | sector | union | gauss | gauss-1 | gauss-all | unit-on | DIII | three-row |
|---|---|---|---|---|---|---|---|---|---|---|
| 8 | 0.5848 | 0.5769 | 0.5898, 0.5879 | 0.4173 | 0.6273 | 0.5865 | 0.5797 | 0.6627 | 0.6709 | 0.6493 |
| 9 | 0.5886 | 0.5808 | 0.5885, 0.5844 | 0.4237 | 0.6315 | 0.5905 | 0.5821 | 0.6680 | 0.6706 | 0.6525 |
| 10 | 0.5883 | 0.5865 | 0.5900, 0.5858 | 0.4294 | 0.6339 | 0.5919 | 0.5849 | 0.6706 | 0.6722 | 0.6541 |

Nested, depth 1 up: 0.5953, 0.5861, 0.5842, 0.5814 at n = 8; 0.5941, 0.5902, 0.5895, 0.5871, 0.5813 at n = 9; 0.5959, 0.5931,
0.5925, 0.5936, 0.5890, 0.5832 at n = 10. A second run at depth n - 5 read 0.5849, 0.5872 and 0.5901.

- S1. The DIII mean lies within 0.012 of 0.6744, the published large-N value of the symplectic ensemble, at each n.
- S2. The unit mean lies in [0.574, 0.600] and at least 0.06 below the DIII mean at each n.
- S3. The unit mean differs from each published value 0.5307 (orthogonal), 0.5996 (unitary) and 0.6744 (symplectic) by more
  than 3 standard errors at each n: no Wigner-Dyson class fits.
- S4. Removing two coefficients of 2^n lowers the ratio: the paired mean of gauss minus gauss-1 is at least 0.025 at each n.
- S5. Restoring the coupling restores the class: the unit-on mean is at least 0.65 and within 0.02 of the DIII mean at each n.
- S6. The nested matrix at depth n - 5 gives the plateau: |unit - nested| <= 0.010 and |gauss-all - nested| <= 0.012 at each
  n, while the three-row matrix, the wrong border, lies at least 0.03 above unit at each n.
  Exploratory: gauss-all lies about 0.005 below nested at each n, so the border is not exactly an independent Gaussian row.
- S7. The folded sectors carry no Wigner-Dyson class either: the sector mean lies in [0.574, 0.605] and differs from 0.5307,
  0.5996 and 0.6744 by more than 3 standard errors at each n, and the union mean is at most 0.45.
- S8. On every split sample the levels of B_n interlace the merged levels of the two sectors, one zero added (tolerance 1e-9
  of the largest level). This is Cauchy's theorem for one border row, so it controls the decomposition code and adds no
  evidence for the mechanism.

The falsifier of each S item is one level n, or for S8 one sample, outside the stated range.

## The antiunitary symmetry

L_x' is antilinear over J and L_x'^2 = -(A - x_0^2 - x_t^2), so on each eigenspace of a nonzero shifted level mu the map
L_x' / sqrt(mu) commutes with A, is antiunitary and squares to -1. The record exhibits it and checks J L_x' = -L_x' J and
L_x'^T = -L_x' through X1; it depends on the operand.

## What the record does not decide

The limit of the plateau as n grows, a closed form of the ratio of the nested matrix, and the size of the correlation
between the border row and the blocks.
