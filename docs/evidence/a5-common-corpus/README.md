# Common corpus and pinned evidence bundle for independent reproductions

`corpus.json` is the output of [`scripts/a5_common_corpus.py`](../../../scripts/a5_common_corpus.py) `--out`;
`--check` recomputes it and compares bytes, and `--self-test` pairs five properties with a mutant on which each
fails and feeds `validate` five tampered records, in normal and `-O` modes. [predictions.md](predictions.md) holds C1
to C6 and entered git before the producer.

The record serves reproductions outside this repository (a Rust implementation, a proof assistant, a replay host).
Each of them reads this one bundle by digest and keeps no second copy of the atlas.

## Corpus

| Part | Content | Prediction | Outcome |
|---|---|---|---|
| `a5_sign_rows`, `a6_sign_rows` | sign tables of A_5 and A_6, one hexadecimal row per left index | C1 | held: 496 and 2,016 entries equal to -1 |
| `operands` | seven operands with left and right nullity and a reduced integer kernel basis | C2, C3 | held: nullities 0, 0, 4, 8, 12, 16, 8; every kernel product is zero in A_5 and in A_6 |
| `products` | eight signed products of sparse integer operands, four in A_5 and four in A_6 | none | recorded for comparison |
| `twin` | scalar mutations t = 1/2 and t = 2: kernel sameness and Gram traces | C4 | held: one kernel at each pure zero divisor; traces 19, 64, 244 at e_1 + e_10 and 19/2, 32, 122 at e_1 |
| `twin`, cell `e1+e10 t=indefinite` | the twist -1 on e_10 | C5 | held: the left kernel moves; its Gram trace stays 64 |
| `mutant_e1e10_sign_left_nullity` | the sign of e_1 e_10 negated | C6 | held: the nullity leaves 8. The hypothesis that it drops failed: it is 9 |

The conventions (basis order, sign rows, left matrix, mutation, twist, the factor 2 of the Lean `mutMul`) are the
`conventions` object of the record. The coefficient field is Q throughout.

The indefinite twist keeps the Gram trace 64 of A_5 at e_1 + e_10 while it moves the kernel, so in this pair the
kernel separates what the trace does not; the twin pair is the converse. Row A5-729 states the general fact behind the
first half (an indefinite involution has an isotropic Gram form).

## Bundle manifest

One row per pinned input. In-repository files are pinned by [source_hashes.sha256](source_hashes.sha256)
(`sha256sum -c` from the repository root); the digests are those of commit
`4fccd7372` (the merge of the Iso -> N- induced map) for every file this change does not add.

| Entry | Files (sha256 prefix) | Ledger rows | Field | Expected result | Rejecting control |
|---|---|---|---|---|---|
| Common corpus | `corpus.json` (818120f5ea6e), producer (0ce9bc46be4a) | A5-747 (instances of A5-684, A5-688, A5-690) | Q | C1 to C6 above | sign mutant; indefinite twist; five tampered records |
| Product specification | `gororoba_quantum/cd_core.py` (3ca79d18217b) | every row | Q | e_p e_q = cd_sign e_(p XOR q) | C1 counts; reversed product in the self-test |
| Scalar mutations | `a5-scalar-mutation/result.json` (5ecc6a427a34), producer (a0c019ce7239) | A5-684 to A5-695 | Q, Q(i), F_32009, F_32029 | same real kernels; isomorphic exactly when s^2 = t^2 | conjugation with the parameter kept fails on 930 pairs |
| Identifiability check | `a5-scalar-mutation-identifiability/result.json` (64fa72c602cd), producer (bd7eaa07e941) | A5-720 | Q, Q(i) | eleven claims confirmed by a second implementation | fourteen self-test controls |
| Twist moments | `a5-twist-moments/result.json` (87d89f451b19), producer (015e7b805b85) | A5-729, A5-730, A5-735 | Q | the Gram form determines Q^2; rank 496 | kernel mutant at rank 303 |
| Twist invariant | `a5-twist-invariants/result.json` (04d3f3601cc8) | A5-736 | Q | J = 0 exactly at B_t among definite twists | J > 0 on the non-scalar test twists; the indefinite diagonal at k >= 3 |
| W8 -> N- real limits | `w8-nm-real-limits/result.json` (1fe47e0444f3), producer (41d4fddb5c33) | A5-741 | Q(i), real arcs | the limit set is the fiber Gamma_0 cut by z_0-perp | moved limits leave V(K) |
| W8 -> N+ transport | `w8-np-chi8-transport/result.json` (be10a654b4ef), producer (a3f1ae05bbcb) | A5-742 (proved) | Q(i) | the retained record reproduces under `--check`; transversality at z_0(N+): tangent rank 6, joint rank 15 | the record's self-test; a joint rank below 15 |
| Iso -> N- induced map | `iso-nm-induced-map/result.json` (03635c4f4285), producer (de331260575d) | A5-743 (survives) | Q(i) | Lm = c SC^T M with c = -1/16384, under the germ hypothesis and steps U and L of its `theorem.md` | an entry of Lm that differs from c SC^T M |
| Iso -> N- germ equality | `iso-nm-germ-equality/result.json` (8db2f614845d), producer (088c2795ca21) | A5-744 (proved) | Q(i) | the ideal of the Iso closure on the weight slice at z_0(N-) equals J0, as ideals | a germ other than V(J0) |
| Iso lift column certificate | `iso-lift-column-certificate/column-1.txt` (5b78ab597e09), `unit.txt` (01c6f726160d), `check_column.py` (3d343b251cd0); `iso-induced-slice-map/map-im-qi.sing` (a6a586164e71), `induced-im.json` (1d77a20dc519) | A5-731 | Q(i) | `check_column.py` accepts the retained column-1 certificate of the induced slice map (the statement is row A5-731); the certificate is a finite exact check, and the germ hypothesis of the Iso -> N- identification is the statement of row A5-744 | the five inputs that the gororoba-math generator `ci/quantum-sources/iso_qi_column.py` requires at these digests; a changed byte stops the generator |
| Lean scalar mutation | gororoba-math `lean/GororobaMath/CayleyDickson/ScalarMutation.lean`, sha256 `04d414bb707ef9659484031aba3765bce931ff7a2d8713cd5da74420016658df` at commit `2ea0758909e2f58125ac35516b1117504074b6da` | A5-684 to A5-688 | ordered domains; fields with 2 != 0 | `mutMul_eq_zero_iff`, `exists_mutMul_equiv_iff`, `sum_dot_mutMul_e_self` | exact level-5 instances in the module |

A digest of a branch head is not a pin: every row above names bytes on `main`. Row A5-743 keeps status `survives`:
its statement is conditional on steps U and L of `theorem.md`, which no proof assistant has checked, while its germ
hypothesis is row A5-744.

## Replay

    "$PYTHON" -B -W error scripts/a5_common_corpus.py --check docs/evidence/a5-common-corpus/corpus.json
    "$PYTHON" -B -W error scripts/a5_common_corpus.py --self-test
    "$PYTHON" -B -W error -O scripts/a5_common_corpus.py --self-test
    sha256sum -c docs/evidence/a5-common-corpus/source_hashes.sha256

The record takes 3.5 seconds of wall time and 36 MB on the compute workstation, under Python 3.14 with python-flint
0.9. Certificate replay (`--check`, `sha256sum -c`) reads retained bytes and needs no computer-algebra system;
regeneration (`--out`) rewrites the record and changes the digest that reproductions pin.
