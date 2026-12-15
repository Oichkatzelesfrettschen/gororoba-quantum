# Selector parity replay

The T3 review examines b4c43a22b0a5c43ef3a46ae47aa47ee24c7fc414.
The acquisition at 9de2ff947 precedes the measured claim at bafce24b5.
The [brief](brief.md) limits the readers to static inspection.

## Independent arithmetic

A direct string recount uses the third and seventh characters from
the right. Integer convolution of paired differences reproduces all
nine sign tails. A second pass computes XOR from unequal characters,
compares it to the prepared XOR and uses rational products of the
single-bit counts. All 384 pair rows and 48 directional losses agree.
Both report commands reproduce their JSON byte for byte.

## Challenges

- Muse questions the timing and carryover assumptions. The single
  reported window cannot establish execution order. The report names
  both failure modes and keeps randomization inference conditional.
  The assignment draws condition on the omitted arm and exchange
  both mirrors together. The two copies supply one draw per word.
- Muse identifies sign and endianness blind spots in zero-score
  tests. The new signed fixture separates all four cells and forces
  an interaction of 11. A raw sentinel at bit 2 rejects a reversed
  histogram. The raw recount also checks both selectors.
- Muse and Neon challenge assignment health. The registered statistic
  compares endpoint words. An additional check pairs words differing
  only at the measured bit on the target or corresponding bits on both
  tiles. The minimum of 576 differences is 14345/16384 on wire 58 in
  joint baseline copy zero, words 3 and 7. This diagnostic leaves the
  registered endpoint statistic unchanged.
- Neon questions circuit identity. The case digest binds the submitted
  archive and the checker compares replicas. A new audit also compares
  each distinct compiled phase state on the eight mapped wires to the
  ideal circuit up to global phase. This tests the prepared state,
  with no claim of operator equivalence on arbitrary inputs.
- Neon flags the readout screen and the eight-bit lag calculation.
  The calibration screen concerns provider estimates at placement.
  The observed end-to-end error includes preparation. The written
  case uses prepared-bit success and assignment for acquired data.
  The adjacency function masks bit 2 after shifting. Upper bits
  therefore contribute zero to the target lag.
- Muse challenges the earlier denominator. Both acquisitions now
  appear at the same exposure. The copy offsets and failed reverse
  comparison preclude a general decoder gain. A copy difference
  alone supplies neither time order nor a causal drift estimate.
- The four raw signed totals have a direct audit regression that reads
  the archived strings and applies the parity predicate without the
  Walsh table. The historical comparison below uses the earlier
  acquisition as a retrospective check. Neither check supplies a
  second calibration for the matched-duration contrast.

## Earlier calibration

The retrospective forecast at 2026-12-15 16:53:50 UTC predicts
positive product excess on mask 5 exceeding mask 9 in both contexts
and both arms. Each row covers 262144 shots. The baseline and XX
pairs of excess counts are (384.69, 58.48) and (409.85, 11.92) in
isolation, (318.95, 34.94) and (395.60, 36.50) jointly. The ordering
survives the comparison. The older job informs this experiment's
design, so the comparison offers descriptive evidence only.

Run the following from the repository root with the pinned interpreter.

```sh
"$PYTHON" - <<'PY'
import hashlib
import json
from collections import Counter
from pathlib import Path

run = Path("results/live/2026-12-14T172745.680044Z")
raw = run / "raw" / "dcg2eblorb1c73901fa0"
files = json.loads((raw / "acquisition-index.json").read_bytes())["files"]
pubs = json.loads((run / "record.json").read_bytes())["execution_pubs"]
names = {pub["components"][0]["member"]: i for i, pub in enumerate(pubs)}
for view in ("target", "joint"):
    for prefix in ("", "xx_"):
        excess = Counter()
        for j in range(16):
            word = {0: "gram_readout_0", 15: "gram_readout_1"}.get(j, f"gram_prepare_{j}")
            index = names[view + "_" + prefix + word]
            name = f"pub_{index:02}.json"
            blob = (raw / name).read_bytes()
            if hashlib.sha256(blob).hexdigest() != files[name]:
                raise ValueError(name)
            shots = json.loads(blob)["registers"]["g0_r0_c"]["bitstrings"]
            if len(shots) != 16384:
                raise ValueError("exposure")
            counts = Counter(int(s[-4:], 2) ^ j for s in shots)
            for bit in (4, 8):
                a, b, c = [sum(n for x, n in counts.items() if x & m == m) for m in (1, bit, 1 + bit)]
                excess[bit] += 2 * (16384 * c - a * b)
        print(view, prefix or "baseline", excess[4] / 16384, excess[8] / 16384)
PY
```

## Coverage

The acting review, Neon high and free Muse high return the findings
above. DeepSeek Flash, HY4 and Nemotron reach free limits. Sonnet
reaches its quota and Savant times out. The scope excludes paid
replacements. All primary numerical claims retain their original
decision rule. No additional provider run enters the analysis.

Vibe GLM Flash returns a zero-cap fallback review. Its byte mismatch
concerns the static excerpt. The brief explicitly omits windows and
lag rows. The committed report retains 288 windows and 192 lag rows,
and the byte replay passes. The four cell labels, the additional
endpoint diagnostic and the role of scheduling appear in the report.
For a rate contrast the signed bit score has coefficient magnitude
1/64 on each of 64 circuit means, including the factor 1/2 converting
sign to error. Thus the squared norm is 64 × (1/64)² = 1/64.
The loss identity separates arithmetic terms only. It cannot identify
drift or its direction. Proctor page 7 refers to the published article.
The historical ordering forecast and the copy-loss forecast test
different predictions on different acquisitions.
