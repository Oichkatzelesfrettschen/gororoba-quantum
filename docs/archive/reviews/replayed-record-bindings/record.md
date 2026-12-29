# Replayed record bindings

The T3 brief challenges five claims about 14 records that five gates
replay and the runner-image ledger neither bound nor exempted, which
fails `test_every_replayed_record_is_declared_bound_float_free_or_exempt`
on `main` and in the scheduled run of 2026-12-29. The test fails on
`main` and passes at the head. Each bound digest is that of the
retained file. Each exemption reason is true of the code. Each producer
added to `ci/runner_image_rebind.sh` writes exactly the records its
gate replays. Binding is the right class for the text and TSV records.

## First independent pass

Gemini Neon high reads 1f8c9c87f. Its worktree remains clean. It
confirms claims 1, 2 and 4: the 14 records on `main`, the ten digests,
and the four producers under `sh`, `dash` and `bash`, each writing
the set its gate declares. The dispositions refer to 4cf45e539.

| Finding | Disposition and evidence |
|---|---|
| N1, `displaced-reading.json` is exempt as image-derived, yet `displaced_reading` over the retained `displaced-peaks.tsv` rewrites it whole | Fixed. The record is bound: a producer in the rebind script rebuilds it from the retained table, and `write` in the runner image returns the retained bytes. |
| N2, the reason of `joint.json` says the check rebuilds the whole record; it drops `sha256` first | Fixed. The reason names `sha256`, the digests of the binned sector 19 cube, as the value the check leaves out. |
| N3, the reason of `localize.json` names the retained tables alone; the check also takes the map bins of `explore.json` and the pixel to sky matrix of `geometry.json` | Fixed. The reason names both. |
| N4, the four `places-*.tsv` files copy text cells and `reach.txt` prints scaled integers, so an exemption describes their bytes more closely than a binding | Kept bound. Row selection and the counts follow computed distances and limits (smallest margin 0.0022 mag), each file rewrites byte for byte in the image in under a minute, and a binding is the stricter of the two declarations the rule admits. |
| N5, outside the claims: the three spectra records compute through astropy, which `ARITHMETIC_PINS` does not hold, though the rule adds a pin that a bound producer imports for arithmetic | Fixed by declaring them exempt. Their `--check` compares floats within 1e-6 (`planted.json`) and 1e-4 (`record.json`, `pull.json`), so a byte binding would pin what the check tolerates, under a digest without that pin. Adding astropy to the pins moves the digest and rewrites every bound record, which this change leaves alone. |

## Second independent pass

DeepSeek V4.1 Flash high reads 98a4978ec, the head that resolves the
first pass, with the table above. Its worktree remains clean. It
reports no finding on seven claims: the 14 records on `main`; every
digest; the six exemption reasons against `check_cmd`,
`check_localize` and both `same` functions; the three producers run
from the rebind script, which write the eight bound files and no other;
the class of the text and TSV records; and the bytes of
`displaced-reading.json` with its runner-image receipt.

## Advisor ruling

The Advisor reads 60d4051a1 with both passes. Ruling: sound; both
passes stand, and the exemption of the spectra records follows the
precedent of `docs/evidence/cd-random-defect-spectral/record.json`.
Two record fixes precede the hosted round, both made here: the claim
that the image returns the retained bytes rests on the receipts, since
a clean tree also follows a producer that failed; and the claim about
the aarch64 lane is withdrawn, since its log shows no gate run.

## Validation

- `python ci/runner_image_records.py check`: exit 0.
- `pytest tests/ci/test_runner_image_records.py`: 13 passed at the
  head; 1 failed, 12 passed on `main` at 50de2dfab.
- `pytest tests/ci`: 4 failed, 316 passed at 1f8c9c87f; 5 failed, 315
  passed on `main`. The four fail on `main` too: three
  seed-provenance tests and the OpenBLAS core report.
- The receipts of `ci/runner_image_records.py write`: each of the
  eight bound paths holds a receipt at the ledger's image digest whose
  sha256 is the ledger's and the retained file's, 8 of 8 (measured,
  x86-64).
- aarch64: not run. The arm lane of the scheduled run runs the test
  suite, and its log shows none of the five gates.
- `shellcheck -S error ci/runner_image_rebind.sh`: exit 0.
- `sh ci/runner_image_rebind.sh` whole: not run; it rewrites every
  bound record.
