# TESS full-arc admission review

Tier T3 applies to the concurrent range acquisition and the diff size.

## First pass

Gemini Neon High reviews ef5f502e2 and reproduces the retained sector
111 decisions from archived input. The pass finds seven groups of
issues. The resolved driver verifies FITS card types and native shape,
validates the exact MAST reply, checks the donor before S3 acquisition,
and records the driver and replay-source identities. The archived tests
check malformed FITS and MAST inputs plus donor rejection before S3.
The checked output preserves the four original cutoffs and all prior
plant and flag decisions.

The sector assertion validates a primary or image SECTOR card when
present. Real sector 111 SPOC Camera 1 CCD 4 headers omit both cards.
The calibrated MAST record and exact versioned S3 key supply sector
identity for those files. Complete FITS headers end at the data
boundary. The range transport assumes the archive serves a stable
object for the same versioned key within a run.

## Second pass

Free OpenCode Go Beam Contributor High reviews e7370cb16, the
post-reconciliation code and tests. The report finds zero concrete
defects and returns the proceed verdict. The review worktree remains
clean. Earlier free routes encounter a quota limit, unavailable
reasoning variant, or deadline before a complete report. The later
documentation commit uses the CADC acronym to pass the spelling check.

## Validation

- Nine admission tests pass with Python warnings as errors.
- Pinned Ruff 0.17.4 and mypy 2.4.1 pass on the two changed Python files.
- The archived sector 111 pixel replay reproduces plant and flag
  decisions within numerical tolerance.
- A real archived sector 111 FITS header and a live sector 110 MAST
  observation exercise positive controls. Sector 112 exercises the
  live missing-observation rejection before S3.
- The spelling checker passes its 45 self-tests and the added lines.

Fresh full-arc scoring awaits a calibrated group with the frozen
detector support. Sector 111 remains an opened control.
