# Review record: proved bounds in the three-plane module docstring

Change: the module docstring of `gororoba_quantum/modular_echelon_gpu.py`; the syntax tree without the docstring equals
that of `main` at ec016efc5. Tier T1 (`workspace/review_tier.py`: 18 changed lines in one Python file). No file of
`main` pins the previous sha256 of the module (`git grep 34babdf7`).

## The pair (head 654c8bdb9)

One brief with five claims: the digit range and its first failure at 32514, the accumulator bound, the intermediate
bounds of `combine3_k`, the attribution of each Lean theorem, and the unchanged code. Readers: agy on
gemini-4-neon-low, and opencode `nemotron-3.5-lightning-free` through `workspace/opencode-redteam.sh` (five Zen free
rows before it refused with a spent free limit).

| Reader | Finding | Disposition |
|---|---|---|
| agy | All five claims hold; the theorem list omits `kernel_product`, `int8_iff` and `update_int32` | survives in part: the docstring names `kernel_product` and `int8_iff` in place of `combine_eq`; `update_int32` stays unnamed, since the docstring states no bound on the mode updates |
| opencode | Claims 1, 2, 3 and 5 hold; claim 4 unproven, since its sandbox could not open the Lean source | boundary: agy read each theorem statement in that source, and the author compared the hypotheses again |
| opencode | Bounds the weighted sum as 129 (p - 1) | refuted: the kernel adds (hh W14) mod p as well, which gives 130 (p - 1) |

The run script reported a changed tree for the agy run: the change is the reader's own report file, which the checkout
did not ignore, and `git status` shows no other.

## Citation

The docstring cites the merge commit of gororoba-math pull request 380, `eef190f10`, whose Lean source has the stated
sha256. The full Lean gate (`sh ci/check.sh`) passed on the same tree and is posted there as `lean-full-gate`; this pull
request merges after the `rocq` run of that commit is green, which makes it a fully gated commit of `main`.

## Hosted round (head 68625870f)

One finding: this record had no inbound link, which the guide's "Documents" section requires. Survives: the review
index now links it, and links `gpu-batched-reduce/record.md`, which lacked one too.
