# W3 rules: the read of the whole 3 sigma region of (2015 AB309)

Written 2026-12-26T20:01:14Z, before any value of the region outside the box already read exists. The parent reviews them and orders the read.

## The pass

- One run: `python3 -I -B scripts/go.py <task>/scripts w3.py --arm-region`, from the task directory, under nice 10, two threads. Without the flag the script stops before any pixel.
- Code and inputs are the files of the digest list below. A changed digest voids these rules until they are re-issued.
- The pass removes the region mask. Controls are recomputed in the same pass.
- Family: 922,317 tracks over |z| <= 3. Coverage rule: a track needs 0.8 of the weight; a control translate needs 0.9 of its tracks.

## Rehearsal

`w3.py --rehearse` runs the whole script with the mask on, an even control translate standing for the region and an injected source standing for the known hit (rehearsal-w3.json, result.md).

## Bars

- Bar 1: the largest family maximum over the admitted odd translates of this pass (14 translates; 5.102 in the masked W2 pass). A change of more than 0.5 from 5.102 is stated with the result.
- Bar 2: the largest family maximum of 200 whole-night permutations of the family at zero offset (seed 50013), with every sample within 6 arcsec of the known-hit track's own place in that frame dropped, so the known source does not set the bar. On source-free control translates the same permutations give 6.44 and 5.49.
- A value stands only above both bars. The maximum of question 1 is compared with the same two bars.
- Level: 1 in 15 for the whole region, from the 14 odd translates. A region with no source gives some value above bar 1 about 7 percent of the time. Bar 2 carries no calibrated level.

## Known hit

Seen in W2: no family track inside the earlier blank box stands above member 543008 (33,727 tracks, 951 of which leave the extent of the earlier Lr family). Question 1 therefore asks about the tracks outside that box.

The known-hit track is family member 543008 (the member nearest clone 15909, W2 positive control, 16.61).

- Question 1, "does the wide family return the known hit as its maximum": yes if the maximum of the region lies within 3 arcsec of track 543008 (largest miss over the 221 frames) and stands above both bars. Otherwise no; both the maximum and the value on track 543008 are reported.

## Other places

1. Every sample within 6 arcsec of track 543008 is dropped from every track, and the family is scored again. A track that crosses the known source for part of the span therefore cannot borrow its flux.
2. While the largest value left is above bar 1: that track is listed as a place, the samples within 6 arcsec of it are dropped too (with those of all places before it), and the family is scored again. At most 40 places are listed; the largest value left and the number of tracks above bar 1 after step 1 are stated.
3. A place away from the known hit is a listed place.

Vetting lines, each on the frames left after the drops made before the place was listed (per-frame clip 5 sigma):

- the score without its two largest frames is above bar 1;
- the score without its largest night is above bar 1;
- the first and second half of the frames by date are both positive;
- g alone and r alone are both positive;
- no Gaia DR3 star of G < 19.5 lies within 2 arcsec in the five largest frames (weak: those stars are masked);
- the share of the weighted sum from samples with under 3 references is 0.6 or less;
- reported beside them: nights positive of nights sampled, frames used.

After the run, each listed place that passes is checked against the JPL small-body identification service at its five largest frames.

## Classes and what each states

| Class | Condition | States | Does not state |
|---|---|---|---|
| none | no place above bar 1 | no other track of the family stands above the controls, where injected sources are recovered at the rates of result.md | that no other source exists: nothing outside |z| <= 3, nothing fainter than the recovery limit, nothing with other motions |
| below bar 2 | a place above bar 1, not above bar 2 | listed, unconfirmed | a detection |
| failed vetting | above both bars, a line fails | listed with the failed line, unconfirmed | a detection |
| known body | passes, and the service lists a body with the track's motion there | the catalogued body by name | anything about (2015 AB309) |
| second source | passes, value 6.0 to 38, no known body | a second TNO-rate moving source in the region; the identification of the known hit as (2015 AB309) is open again if its value comes within 2 of the known hit's | identity or an orbit |
| bright | passes, value above 38, no known body | a source brighter than the catalogued body; the per-frame clip has acted on it, so the value is a lower bound | that it is (2015 AB309) |
| low | passes, value under 6.0 | listed, unconfirmed until an independent frame set shows it | a detection |

- If question 1 is answered "no" and the maximum passes vetting, the identification of the known hit is contested, and both tracks are reported.
- A place within 1 of bar 1 is consistent with the 1 in 15 chance level and is stated as such.
- Any report outside the workspace is the owner's decision.

The first form of step 2 (places separated by 10 arcsec, one drop only) let tracks crossing a bright injected source pass as places on a control translate. The form above lists every injected source above bar 1 once and nothing else on two control translates (rehearsal.json).

## Digests (sha256)

```
8433649d0c9b55809ab0920cf0b634ffd21d9f59df02283bb66a301f400b1fea  scripts/wenv.py
61bc6d73df7c3e2bfe7eee79c35e0f67ae4a58e261736a2d88a1687f7a48f4c8  scripts/go.py
a0bc01daa33eddd810bbae5205fd69810e05b97dcabd8c985d38c6fc3cbf32ef  scripts/clones.py
3083e66b8c55dadf2c029a8f9e32bf87813e1dec27364b688b4b7dd6602c1064  scripts/prop.py
285f29c85809e430af24c8769755f1e20edb4c2cf1547dcd380383092dba4380  scripts/wroute.py
f148d4bb06777d2bbb7d35f3dd37cbc90c19edcd85b38425b46c7f3a8b3f3fab  scripts/w2.py
0fd21de120268afaecb64d928abbd51a0291d80d30f7847e4f604f4698c0a94c  scripts/w3.py
682894494f982883a3e57e0e5b583b9527df503962ace4d0684db0a9fee80d05  scripts/w3lib.py
f229b6ec4a80273ab3381b994ad9d728115cb7e37a8a2f24dc3fca59d423da5c  work/family-rel.npy
fff180721d165c93f7870a7c12e64f1f2cbe52b5aba2ff92cfbd927ab6718afd  work/family-y.npz
5abb504c2f9a2860cf7375b631944fd5a8f788b2da508fb3b4b345504f169db9  work/geom.npz
aeecc6d8edf625dce62f2cc154dad97eaed32abfe870b01972898f411bfad40b  work/ellipse.npy
4e7385a9177a4a492601a52870bfe2c27739d852e65da8aaed2bf69be1000332  work/gaia-wide.npy
ce7428d9ecb9e5bbb3d6d8717de2e952eaea3e9a7ca19f7c4878269ee866d257  work/plan.json
924ca299f8092e96b8fbcb8ba32f0a8472ad8b1c13c101e60a651b7073e1084e  manifest.json
d56e4b1a723f86591252edf831e8c3aa142af15fe3ea033a55fb6def33fdd72e  fetch-log.jsonl
c254d958ebfd8742366c83d04e030c6631a8ef4a75d97bb38c2580fd96f9d8c2  clean.json
f0ac91f0cfd74c319481090518c60da45c6aa7a91a30e65924b47830a2aa8724  ../ztf/manifest.json
8632276565ca09099af92d60faf4a379360cc87b247900007e9fcc3ec2db7f30  ../ztf/work/family-offsets.npy
7fb9bfd81a823753dc0123c64aa9f2ef379985c31893700337f1b80fd5728b45  rehearsal-w3.json```
