# Review: gororoba-quantum PR 1083 (`67e73dac5`)

Ranked by consequence. No builds, Python runs, or tests ran on this host; computational checks list the exact command and confirming/refuting output.

## 1. Wrong Lean theorem name and uncited counts in `adjacent-algebras.md` (Claim 5)
- **Location**: `adjacent-algebras.md` (`docs/notes/packages/adjacent-algebras.md#L116-L121`), `AnticommutatorNullity.lean` (`lean/GororobaMath/CayleyDickson/AnticommutatorNullity.lean#L119-L134`)
- **Status**: **proved** (source inspection)
- **Finding**:
  1. `adjacent-algebras.md:119-120` cites `Tower.sum_sq_anticommEntry` for "eight times the nullity of `e_i + e_j`". In `AnticommutatorNullity.lean:119-120`, `Tower.sum_sq_anticommEntry` equates the sum of squares to `8 * alignedPairCount k i j`. The theorem equating it to `8 * finrank (ker (mulLeft (e i + e j)))` is `Tower.sum_sq_anticommEntry_eq_finrank` (`AnticommutatorNullity.lean:130-134`), which also requires `[Nontrivial R]` and `IsLeftRegular (2 : R)` (holding over `ℝ` or `ℤ`, failing in char 2).
  2. `adjacent-algebras.md:120-121` asserts "an exact integer check gives 0, 42, 294 and 1518 failing pairs at D = 8, 16, 32, 64" with no script or evidence record in this PR or link to one.
- **Fix**: Cite `Tower.sum_sq_anticommEntry_eq_finrank` (noting `2` regular / over `ℝ` or `ℤ`) and link or drop the uncited 0/42/294/1518 count.

## 2. Self-test mutant breaks anti-involution and anticommutativity, not just alternativity (Claim 4)
- **Location**: `cd_derivations_jordan.py` (`docs/evidence/cd-derivations-jordan/cd_derivations_jordan.py#L73-L75`), `cd_derivations_jordan.py` (`docs/evidence/cd-derivations-jordan/cd_derivations_jordan.py#L159-L161`)
- **Status**: **proved** (algebraic derivation)
- **Finding**: Flipping only `(a, b) == (1, 2)` sets `e_1 e_2 = -e_3` while leaving `e_2 e_1 = -e_3`. That breaks `conj(e_1 e_2) = conj(e_2) conj(e_1)` (`+e_3 != -e_3`), so `XY + YX` is no longer even Hermitian (closure of `H_3` fails), and `e_1, e_2` commute instead of anticommuting. The mutant is a valid non-vacuity smoke check for `identity_holds` (and neither `README.md:25-26` nor the docstring claims it isolates alternativity), but it is **falsified** as an alternativity-specific control.

## 3. `derivation_dimension` equation assembly and GF(p) bound (Claim 1)
- **Location**: `cd_derivations_jordan.py` (`docs/evidence/cd-derivations-jordan/cd_derivations_jordan.py#L46-L64`), `cd_core.py` (`gororoba_quantum/cd_core.py#L56-L84`), `result.json` (`docs/evidence/cd-derivations-jordan/result.json#L2-L7`)
- **Status**: **proved** (indexing, signs, and rank inequality); **hypothesis** (recorded numeric values until `--check` runs)
- **Finding**: Writing `d(e_j) = sum_i D_{i,j} e_i` with column `i * dim + j`, the `e_r`-coordinate of `d(e_a e_b) - d(e_a) e_b - e_a d(e_b) = 0` is `cd_sign(a, b) D_{r, a^b} - cd_sign(r^b, b) D_{r^b, a} - cd_sign(a, r^a) D_{r^a, b} = 0`, matching lines 56-60 with `entries` dict accumulation handling index collisions. Since `rank_{GF(p)}(M mod p) <= rank_Q(M)` for prime `p = 1000003`, `dim^2 - rank_{GF(p)}` bounds `dim_Q Der(A_D)` from above (never below).
- **Note on `adjacent-algebras.md:132-133`**: "An exact rank over GF(1000003) extends the dimension to 14 at D = 32" compresses the two-sided argument (GF(p) upper bound + `g2` extension lower bound in `README.md:9-11`); minor wording tightening optional.

## 4. `g2` extension lower bound `>= 14` for `cd_core`'s convention (Claim 2)
- **Location**: `cd_derivations_jordan.py` (`docs/evidence/cd-derivations-jordan/cd_derivations_jordan.py#L5-L7`), `README.md` (`docs/evidence/cd-derivations-jordan/README.md#L10-L11`), `cd_core.py` (`gororoba_quantum/cd_core.py#L5`)
- **Status**: **proved** (algebraic derivation for `cd_core`'s doubling); **hypothesis** (verbatim text of Schafer 1954 not opened on disk)
- **Finding**: Under `cd_core`'s doubling `(a, b)(c, d) = (ac - conj(d) b, d a + b conj(c))`, any derivation `D` of `A` commuting with `conj` (which holds for every derivation of `O`, since `D(1) = 0` and `D(Im O) <= Im O`) extends via `D'(a, b) = (D(a), D(b))` to a derivation of the doubled algebra that again commutes with `conj(a, b) = (conj(a), -b)`. By induction, `dim_Q Der(A_D) >= dim_Q Der(O) = 14` for all `D = 2^n >= 8`. Paired with the GF(p) upper bound `14`, this fixes `dim_Q Der(A_D) = 14` at `D = 16, 32`.

## 5. `identity_holds`, `H_3(A)` family, and magic-square claim (Claims 3 & 5)
- **Location**: `cd_derivations_jordan.py` (`docs/evidence/cd-derivations-jordan/cd_derivations_jordan.py#L67-L135`), `result.json` (`docs/evidence/cd-derivations-jordan/result.json#L8-L38`), `README.md` (`docs/evidence/cd-derivations-jordan/README.md#L16-L21`), `adjacent-algebras.md` (`docs/notes/packages/adjacent-algebras.md#L141-L144`)
- **Status**: **proved** (operator exactness and sufficiency); **hypothesis** (recorded counts until `--check` runs)
- **Finding**: `mul`, `conj`, `hermitian`, `mmul`, and `jordan` compute exact integer arithmetic over `H_3(A)`. Using `X o Y = XY + YX = 2 (X o_J Y)` scales both `(X^2 o Y) o X` and `X^2 o (Y o X)` by `8`, preserving equality over `ℤ`. A single counterexample at `D = 16` refutes `H_3(S)` being Jordan (hence no sedenion row in the standard Tits construction), and `README.md:20-21` properly qualifies the `D <= 8` passes as a finite check.

## Required computational verification (run on compute host)
```sh
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -B -W error docs/evidence/cd-derivations-jordan/cd_derivations_jordan.py --check docs/evidence/cd-derivations-jordan/result.json
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -B -W error docs/evidence/cd-derivations-jordan/cd_derivations_jordan.py --self-test
```
- **Confirming output**: exit 0 with `record matches its recomputation` and `self-test: octonion derivations 14; flipping the sign of e_1 e_2 breaks the H3 Jordan identity at D = 8`.
- **Refuting output**: nonzero exit (`RuntimeError` from `validate` or `require` mismatch against `result.json`).
