# Critical supports and compressed twists

[Predictions](predictions.md) precede the [exact record](record.json).
Run from the repository root with two workers and one BLAS thread.

```sh
"$PYTHON" -B -W error scripts/cd_critical_supports.py --self-test
"$PYTHON" -B -W error scripts/cd_critical_supports.py --check docs/evidence/cd-critical-supports/record.json
```

## Gram moment

Write M = L(x)ᵀL(x), F = tr(M²), u = |x|² and R = F/u².
The signed basis permutations give tr M = d u, so R - d equals
the squared Frobenius norm of M - u I divided by u². At x = 1 + t v
with v imaginary, the linear term in M vanishes because each pure
generator acts by a skew matrix. The script checks all 15 matrices at
dimension 16. Thus R - 16 is O(t⁴) in every tangent direction. The
identity is a minimum below 24 with zero Hessian. This refutes the
claim that every critical point below the maximum is a strict saddle.

The gradient test uses u grad(F)/4 - F x. For a tangent direction v,
the reported curvature is the coefficient of t² in R(x + t v) times
u³. It equals u times the quadratic coefficient of F minus 2 F |v|².
The source e₁ + e₁₀ at dimension 32 has R = 48 and curvatures of
both signs. Take i = e₁₆, the newest doubling unit, acting on the left.
The point (x, i x) has R = 184 = 4 R(x) - 8. Homogeneity removes
the common normalization. Both gradients vanish. At the image e₀
gives -3840 and e₁₈ - e₂₅ gives 5120. The mixed test averages the
quartic at t = ±1 and subtracts the constant and fourth-order terms.
This is one saddle pair. With i = e₁ the value is 92 and the maximum
absolute gradient numerator is 448.

Among all 1,820 four-element supports in dimension 16, fix the first
sign positive. Of the eight sign choices, 210 supports attain 24
for all eight, 21 for four, and 1,589 for zero. On each of the 42
lift supports in dimension 32, exactly the four choices with sign
product -1 attain 88. These counts concern equal magnitudes.

## Coordinate compression

For left multiplication by each of e₁ and e₂, retain both rows and
columns with one selected bit fixed. The bit values 16 and 8 give the
contiguous halves and the two control cosets respectively. For the
compressed matrix B put G = BᵀB and S = tr G + tr(B²). Compute V as
the variance of the Gram eigenvalues after removing two unit anchors
on slices containing e₀. Use all 16 eigenvalues on the other slices.
The record retains each S and V and sums S + V² over the two units.

Removing cross-block entries from the twist leaves every tested
compressed matrix unchanged. The lower J agrees with the leading
level-four twist. The definite half twist has full J = 6272/625 and
zero on both halves. For I + (E₂,₁₀ + E₁₀,₂)/5 the full and lower J
are positive while both control cosets give zero. Thus these traces
can lose separation on coordinate slices. The tests concern the named
twists and partitions only.
