# Review record: Lean citations of the left-table census

The change names the Lean files that prove statements 1 and 2 of the [left-table census](../../../evidence/a5-left-table-census/README.md) and finding A5-762. Tier T2.

## Readers

| Reader | Commit read | Findings |
|---|---|---|
| agy, gemini-4-neon-low | f695f4b61 | 0; it fetched the three Lean files and confirmed the digests, names, hypotheses and level ranges |
| opencode, subq-savant-1.4-free (Go), high | f695f4b61 | 1; it could not fetch the Lean files and marked the digests unverified |

## Findings

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | Savant | The README calls the instance K = F_p the theorem of Zhou and Zhou for every n >= 3, while its only stated bridge between the products is a sign comparison at levels 3 to 6 | Fixed in ba1333bb2. The conclusion stands and the reason was missing: the Lean multiplication (`Basic.lean`, `instance : Mul (CayleyDickson A)`) is the doubling (a, b)(c, d) = (ac - d* b, da + b c*) at every level, and `Tower.toMatrix_mulLeft_e` identifies the left tables with it |

The brief asked both readers to falsify five claims: the theorem table, the F_p sentence, the ledger row's shape, the link and consistency of the README, and the limits of what Lean proves.

## Advisor

The Advisor read the diff after both readers and confirmed finding 1 and its disposition against `Basic.lean`.
