# Numerical extraction of the kappa^2 ln kappa outer coefficient (PR 1197): local review

The standing reviewer pair read one brief at head cc4a0509a: codex `gpt-daybreak-blue-latest` at medium, and agy
`gemini-4-neon-medium` as red team. Neither changed a tracked file.
- Both confirmed the Wronskian identity Im(B/A) = -q / (2 mu |A|^2), the three recursions and the finite-radius
  factor c2 = -rho0 (rho0 + 2 a) / (2 mu).
- Both confirmed that every prediction sits in fe6d41a4a and that the tables match the JSON.
- agy recomputed all eight post-hoc Wigner rows from continuation.json.

The fixes landed in 36b555ae2 and 506a0d06d. A rerun with the fixed gates reproduces the retained record byte for byte.
The Advisor read last.

| Finding | Reviewer | Disposition |
|---|---|---|
| The asymptotic series stops at its first small term, the pattern fixed in the zero-energy series. A zero coefficient (d_1 = 0 at V2 = 0, or at mu = 1/2 or 3/2) drops later terms | codex (blocking), agy (nit) | fixed in 36b555ae2: four consecutive quiet terms. Neither mu of the record has a zero coefficient; codex measured endpoint changes of at most 5.4e-39 under a halved step and a start at 80/q |
| The Taylor step returns after four quiet coefficients, but u_(n+2) depends on u_(n-2) to u_(n+1); rho^4 u'' = (rho - 1)^4 u at rho = 1 loses its h^6 term | codex (blocking) | fixed in 36b555ae2: eight quiet terms. The rerun reproduces kappa2-log-extraction.json byte for byte |
| P5 cannot test an a^2 ln k term, since R divides by the b3 = b4 = 0 run at the same a | codex (nit) | fixed: a correction section under Results states that P5 tests only the absence of an a b3^2 cross term and that the exact Whittaker ratio excludes the a^2 term; the pre-run rule stays as committed |
| "To six or more digits" exceeds the largest fit spread, 1.1e-4 | codex (nit) | fixed in 506a0d06d: the primary fit agrees to 1e-6 and the spread is stated |
| The next mixing orders after q^(2 mu + 2) are q^(2 mu + 3) (a != 0) and q^(2 mu + 4), not q^(4 mu); adding them drops the control residuals to 1e-19 and 1e-22 | agy (nit) | fixed in 36b555ae2 (docstring) and in the correction section of the note |
| 506a0d06d rewrote three pre-run passages (the P5 rule and two Control 0 sentences) after the run; the pull-request body named only the b0ee37437 run; this record said the Advisor read last and carried no Advisor row | Advisor | fixed: the three passages are restored verbatim from fe6d41a4a with the corrections in their own section, the body names the gate fix, the byte-identical rerun (script sha256 339fbe71...) and this record, and this row is added |
| `kappa2_log_extraction.py:221` runs the independent amplitude integrations serially, against the repository rule for CPU-bound items | hosted Codex (head 083dc5f5e) | fixed in 1bf23b121: the integrations run through `parallel.ordered_map`; the rerun is byte-identical |
