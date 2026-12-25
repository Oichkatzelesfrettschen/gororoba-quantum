# Norms of nested sedenion products, and the octonion factorization of the Laplacian

## Products of n unit sedenions

**Theorem.** The largest norm of a product of n unit sedenions, over all factors and all placements of the brackets, is sqrt(2)^(n - 1). Left-nested
products (...((p_1 p_2) p_3)...) p_n reach it for every n.

*Upper bound.* It is enough that |xy| <= sqrt(2) |x| |y|, since a product of n factors holds n - 1 multiplications. For x = (a, b) and y = (c, d) with octonions a, b, c, d,

    |ac - d* b|^2 + |da + b c*|^2 <= (|a||c| + |b||d|)^2 + (|a||d| + |b||c|)^2 = |x|^2 |y|^2 + 4 |a||b||c||d| <= 2 |x|^2 |y|^2,

by 2|a||b| <= |x|^2 and 2|c||d| <= |y|^2. The bound is published: by Corollary 4.8 of Biss, Christensen, Dugger and Isaksen (*Eigentheory of Cayley-Dickson
algebras*, Forum Mathematicum, 2009, arXiv 0905.2987) the eigenvalues of L_a* L_a at a unit vector a of A_n lie in [0, 2^(n-3)], so |xy| <= 2^((n-3)/2) |x| |y|, and by
their Theorem 8.3 every value occurs. For right-nested products p_1 (p_2 (... p_n)) the bound is proved in Lean: `Tower.dot_nestedProduct_le_sedenion` in gororoba-math
`lean/GororobaMath/CayleyDickson/NestedProductNorm.lean`, sha256 `6090400e5ecb9402af175a3a05341488333b324c3f6daaf31e31d445ba9febea`, commit ed6d8973a, which also states 2^((n-3)(m-1)) for m units at every level n >= 3.

*Attained.* Let Z be the set of the 168 elements (+-e_a +- e_b)/sqrt(2), a < 8 < b, that lie in a zero product of two such elements. For each p in Z there is a q in Z with
p q = sqrt(2) r and r in Z, by a check of all 168. Start at p_1 in Z and take p_(k+1) as the partner of the unit multiple of the product so far. Each step
multiplies the norm by sqrt(2). QED.

So the elements that kill some units stretch others by the most.

## conj(D) D

Let D F = sum_i e_i dF/dx_i on functions from R^N to A_n, N = 2^n. Then

    conj(D) (D F) = sum_i d^2F/dx_i^2 + sum_(i < j) (e_i* (e_j F_ij) + e_j* (e_i F_ij)),    F_ij = d^2F/(dx_i dx_j).

This is the Laplacian of F for every F exactly when e_i* (e_j f) + e_j* (e_i f) = 0 for i != j, which is the polarized form of x* (x f) = N(x) f. That identity is the
left alternative law. It holds for n <= 3 and fails for n >= 4, since x* (x f) = 0 != N(x) f at a zero product x f = 0. The number of failing basis cases is 0 at dimensions 1, 2, 4
and 8, 672 of 4,096 at dimension 16 and 10,080 of 32,768 at dimension 32.

The octonion case belongs to the function theory of Dentoni and Sce (1973), cited from memory and not opened.

## Checks

[`scripts/sedenion_product_norm.py`](../../../scripts/sedenion_product_norm.py) works in integers: the 168 elements and their partners, a chain of twelve factors
with the squared norms 1, 2, 4, ..., 2048, and the basis cases ([result.json](result.json)).

    "$PYTHON" -B -W error scripts/sedenion_product_norm.py --check docs/evidence/sedenion-product-norm/result.json

## Novelty bound

The bound and its sharpness are published. The statement on n factors follows from them by a short argument. It was not searched for beyond the paper above and a query for
norms of sedenion products in OpenAlex.
