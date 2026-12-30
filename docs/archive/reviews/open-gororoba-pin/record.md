# Review record: the gororoba-open fetch pin at d0f876321

Subject: `ci/open_gororoba.fetch-pin`, the proof lookup of `gororoba_quantum/verify.py` and the texts that name them.

| Reader | Head | Finding | Disposition |
|---|---|---|---|
| agy (Gemini Neon) | abeb99d40 | Four sentences omit the gororoba-math checkout | Corrected |
| Codex, hosted | abeb99d40 | None | Later commits change text only |
| vibe (Mistral 5 Flash) | fdd84ed16 | The replay scripts of `c881_exhaustive` and `stiefel_witness` read `proofs/`, which the new pin lacks | Their digests bind the scripts, so the bytes stay; the gate reasons and the replay route name what a commit must hold. `folding_proofs` reads the same directory and is named too |
| vibe | fdd84ed16 | The setup block of README runs `verify.py` with no word on its two variables | A comment names them |
| vibe, opencode | both | An open plan quotes a fetch of `proofs` | Kept: the plan quotes an earlier acceptance text |
| opencode (DeepSeek v4.1 Flash) | 3c2d2c91e | Inherited git variables can make the head check read another repository, and a link is followed | Not changed: the sha256 binds the bytes that are read, whatever their route |
| opencode | 3c2d2c91e | One commit named as the only one is too narrow, and a crate file of `folding_proofs` differs at the new pin | Corrected |
| opencode | 3c2d2c91e | `data/csv` is tracked, the bridge compares constants, README speaks of one table, and a Kaggle replay record describes a job that is gone | Corrected |
| Advisor | f589c242a | Consumers in gororoba-math, digests of the edited texts and the last scheduled run were unread | Read: `ci/replay_quantum_bundles.sh` there takes its checkout from the caller and reads no fetch pin; no live gate or test binds an edited file; the scheduled run of 2026-12-30 passed |

Measured: the default run of `scripts/materialize_gororoba_csv.py` exits 0 at the new pin with a clean tree and 1 at the
old one, on four records; `verify.py` exits 0 with both checkouts and 1 without `GOROROBA_MATH`.
