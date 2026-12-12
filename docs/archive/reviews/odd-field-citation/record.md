# Odd-field count citation

The T2 review covers the A5-662 ledger entry and its evidence and companion
notes. The acting reviewer and Neon high independently compare the theorem
types and source digest at gororoba-math 9bb2ec911 against the citation.
The brief asks whether a formula, assumption or counted set differs, or
whether any statement extends the Lean proof to the Python implementation.

At 6fb995787 the ledger points indirectly to the proof. At 7b6e232ab it
carries the full citation and preserves the date of the last status change.
The companion notes now point to the proved count. At b6f0ca95f the heading
identifies the Lean tower. The design note distinguishes the two sets.
The last read confirms the theorem names, hypotheses, exponents and digest.
The wording fixes at f21d5250d qualify the source path and identify both
sets in the status table. The seven `nil2` values in `result.json` include
zero. The evidence page now separates those totals from the nonzero counts.

The following commands pass with the replay interpreter.

```sh
git diff --check 6fa740c8b HEAD
"$PYTHON" -B docs/evidence/a5-exceptional-fibers/ledger.py --check
"$PYTHON" -B -W error scripts/a5_nilpotent_idempotent_counts.py --self-test
"$PYTHON" -B -W error scripts/a5_nilpotent_idempotent_counts.py --check docs/evidence/a5-nilpotent-idempotent-counts/result.json
```

The self-test checks four paired controls. The recomputation matches all
seven cases. The Lean and Rocq workflows pass on the cited math commit.
The Python enumeration supplies finite evidence only.
