# Review record: cd_scaling bentness citation

Change: the module docstring of `gororoba_quantum/cd_scaling.py` cites gororoba-math `Tower.signWalsh_sq`
(`lean/GororobaMath/CayleyDickson/SignBent.lean`, sha256
4227ae9d3cf27aea055b07c1b85665bec05663d6a98fc29b9ce305039ca524d7, commit 1865b8848) for bentness in place of calling
its proof open. Tier T1 (`workspace/review_tier.py`): one Python file, 4 lines; the previous sha256 of the file
(3d8b08ba94c5a6d9...) is pinned in none of gororoba-quantum, gororoba-open, gororoba-math and gororoba-infrastructure.

## agy (gemini-4-neon-low)

| Finding | Disposition |
|---|---|
| The module's `cd_sign_table_2d_walsh_spectrum` computes H table H with unnormalized Sylvester-Hadamard matrices on `table[k, p] = cd_sign(dim, p, k ^ p)`; substituting q = k xor p gives W2(S_n)[a, b] = `signWalsh n (a ^ b) a`, so the square law implies |W2| = 2^n | holds: the citation states what the theorem proves |
| The wrapped docstring lines are 108, 76 and 85 characters, inside the 120-column ruff limit | holds |

No defect found.

## Advisor

| Item | Disposition |
|---|---|
| The pin check named gororoba-quantum alone | done: the four repositories above |
| T1 takes one review record | this record |
