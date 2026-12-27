# Reconciliation: adversarial reads of the CCD 4 program

Five readers attacked the results, the questions and the next plan on 2026-12-27: agy (`gemini-4-neon-high`), grok (4.7), vibe (Mistral 5 Flash), and two free opencode models (Iceman, Nemotron 3.5 Lightning). None broke the reality of the body. Every finding was checked against the source or by a run.

| Finding | Reader | Disposition |
|---|---|---|
| The 60 resonance orbits come from a narrow sample; most miss Pan-STARRS1 | agy, grok, Iceman | accepted. The one-season sample with the repaired sampler, run wide, keeps the resonance in 125 of 200 orbits, so one season does not settle it. The orbit of eight seasons is run in its place |
| Tail probabilities of 1e-8 to 1e-20 cannot rest on 46 to 80 null cells | agy, grok | accepted. The rank bounds are 1 in 47 to 1 in 81 a test; the texts now give them, and the fitted tail is called an extrapolation |
| The half-chain test cannot see a poor tail | grok | accepted: the repaired one-season run showed it. The new orbit comes from a least-squares fit to measured places, with one season left out at a time |
| The point-source width compares a stamp with its own filter | grok, Iceman | confirmed: 55 to 61 percent of null cells pass the 25 percent limit. The width is no evidence for the body; its width of 2.26 against the far peak loses little, since that peak fails on S |
| The far peak's expected brightness rests on a flux read on a wrong track | agy | refuted by measurement: 1.058e-6 on the true orbit against 1.10e-6, 0.04 mag |
| The far peak's test leaves 45 to 72 au, a gap in rate and r 22.2 unsearched | agy | boundary: the result names the search box and its faint end; a wider search is open work |
| Injected bodies change neighboring null cells | agy | boundary: the bars come from stacks without injections, so the verdicts do not use the changed cells |
| Null cells lack a weight floor and overlap in Pan-STARRS1 | agy | boundary: the home cells exceed the largest null cells 3.6 and 4.9 times |
| A place from injected bodies hides errors that real sources carry | agy, vibe | accepted: a known body was read by the same code (0.14 by 0.12 arcsec), and the fit carries a floor of 0.10 arcsec |
| Measure 2021 to 2025 from a start that Pan-STARRS1 also allows; read g and r apart | agy | done, as an addition to the record before any map; both tests fail as written and are reported |
| The catalog check leaves out short arcs under 20 au and 55,682 unread lines | agy | checked: of 216,797 objects of one opposition or a short arc, none within 3 degrees of the body on its last night moves like it (within 1.5 arcsec an hour). All 55,682 lines are positions of spacecraft and hold no observation of a body |
| The Pan-STARRS1 color error is too small | grok | the text already gives the change of 0.26 on leaving out a night beside the error of 0.23; the larger is now named as the error |
| Circular use of the orbit, season drift, reference subtraction | vibe | refuted in the main: places are read in two dimensions with 10 arcsec of freedom, and halves of each season agree. The reference image remains a named limit |
| No completeness curve | Nemotron | open work |
| The null maxima of single seasons say more than a tail probability | Iceman | accepted: the five new seasons are reported that way |
| Pan-STARRS1 numbers disagree; no half-step resonance run exists | Nemotron | refuted: the numbers belong to 2018 PO175, and the half-step run is in the repository |
