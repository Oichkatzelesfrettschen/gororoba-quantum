# Review of the exact certificate of the Iso -> N- lift

The change adds [the certificate run](../../../evidence/a5-exceptional-fibers/working/runs/iso-lift-column-certificate/README.md),
ledger row A5-731, status-note T1 rows, a map row, two gates and two lint and types entries (pull request 1113). It is the
owner's pilot of 2026-11-30: one column first, all 17 once that was cheap; the Advisor then asked for the spanning
certificate and v-free units, which landed before this round.

The owner selected `codex` on gpt-daybreak-blue-latest at high effort and `grok` (200 turns) as reviewers, and `agy`
on gemini-4-neon-high and `opencode` (`opencode-go/glm-5.3`, the first of the documented order, which answered) as
red-teamers, all on head 78b6669e0 with the briefs [brief-review.md](brief-review.md) and
[brief-redteam.md](brief-redteam.md), MCP servers off. `vibe` was not run: its one-turn probe answered "Vibe budget
exhausted". The brief routed computation to the compute workstation: Neon ran there; codex's sandbox could not reach
it and opencode had no shell, so both read only; grok's checks ran on the build host. Every tree stayed clean. Fixes
are in e7691bd47 and 45ac950cf.

## Findings and dispositions

| Finding | Disposition |
|---|---|
| Neon 1 (critical): `unit.txt` and the column files were read as one concatenated text, so a coordinated forgery of `unit.txt`, the column files and `span.txt` (unit ideal in J_g, no spanning coefficients) passed `--check` | fixed: each file has its own reader; the unit file is validated once, by itself, and serves every column and span target; a unit record in a column file is refused |
| Neon 2, codex 2, grok: `NJ` was never read, repeated and unknown records were accepted, a spanning index 0 used Python's negative indexing, missing LM lines defaulted to zero, `parse("")` and `parse("--1")` were accepted | fixed: tag and arity allowlists per file, repeated records refused, every index range-checked, LM required for all 17 generators, NJ matched to the JG records, empty and doubly signed polynomials refused; controls for each |
| Neon 3, grok, opencode 1: only w J_g in J0 was checked, so "J_g = J0" was unguarded | fixed: unit.txt carries J0 in J_g with cofactors (Singular reverse residual 0) and the checker verifies both inclusions; w = 1, so J_g = J0 in the polynomial ring; a control drops one generator |
| Neon 3, codex 3, grok: `schur_pfaffian_six` covers W only; N_H uses the Pfaffian adjugate (Pf_4(N_H) = Pf(B_H) Pf_10(T_H)) | fixed: the README cites `schur_cleared_of_mul` for N_H, and the checker verifies B_H A_H = Pf(B_H) I and that F and FH are invertible |
| codex 1, Neon 3, opencode 6: "Lm is the matrix the chart identification induces" consumes the open local-product step | fixed: Lm is a coefficient matrix between the two generator lists on the weight slice; its reading as the slice-to-slice map stays conditional on A5-598, in the README and A5-731 |
| opencode 1: the local ring was named wrongly (in R the element v u0 - 1 is a unit) | fixed: the README substitutes v = 1/u0 first, then localizes Q(i)[s1..s9] at the origin |
| Neon 4, opencode 4, grok: control c used w = 0 and tripped five failures; control d likewise | fixed: w = 1 - u0/u0(0) and w = 1 + v s1 with the cofactors scaled, so each trips only its named check; fifteen controls in all |
| opencode 2: `check_column.py` and `iso_induced_slice_map.py` were in no lint or types lane | fixed: both in the lint lane, the checker in the types lane |
| opencode 3: a leading-minus F or FH body was skipped as zero | fixed: refused for F and FH |
| opencode 5: the README said the producer checked modulo J + m PF; it checked modulo J + TR + m PF | fixed |
| codex 4, Neon 4: the checker docstring described the one-column pilot | fixed |
| Neon: `docs/notes/topics/a5-exceptional-fiber-status.md` still called the cofactor certificate unmeasured | fixed: the T1 next-computation row names the measured certificate and the remaining steps |
| Next certificates (all four reviewers): independence of the 17 classes by dual functionals on an s2 truncation (Neon measured rank 17 of 17 at order 3) or by a normal-form rank certificate (codex, opencode); grok objects that s2 has weight 0, so the truncation needs its own argument | open, recorded in the README with the objection |
| Neon: the X map's colon witnesses all vanish at the origin (an embedded component), so the unit scheme needs a radical form there; W8 and E8-bar have w = 1 | open, recorded in the T1 row |
| codex, conjecture: the N- certificate transports to N+ by the A5-732 signs | open, hypothesis |

## Open

- Independence of the 17 classes; the certificates of the other three maps; the local-product step.
