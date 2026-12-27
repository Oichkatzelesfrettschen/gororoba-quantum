# Review brief: mission synthesis status and conclusions (pull request 1414)

The reader works read-only in a worktree of the branch: it changes no file, starts no provider call, job or cloud
resource and spawns no agent. It may run `python3 -B scripts/mission_algebraic_synthesis.py --out FILE` and the tests
of `tests/scripts/test_mission_algebraic_synthesis.py`.

Target: `git diff origin/main...HEAD`, three files: `scripts/mission_algebraic_synthesis.py`, its test, and the
regenerated record `results/quandela/cases/mission_algebraic_synthesis.json`.

Claims, each with its falsifier:

1. Mission 2 status. The generator reads the job's `qd-collection-v1` record and reports CANCELED with 0 samples for
   job 4c4f0273. Falsifier: the collection record says otherwise, a wrong record passes the schema, job id and status
   checks, or a missing or malformed record yields a status that reads as a result.
2. Conclusions are derived. Each entry of `synthesis_conclusions` comes from a computed value under its evidence
   class. Falsifier: a constant entry, an exact entry that rests on a device or simulated value, or a count (168, 336,
   84) computed over a set other than the one its key names.
3. Mission 1 values. The regenerated bootstrap (1.997447 with standard error 0.000368, seed 47034) is what the
   generator on `main` already produces. Falsifier: a hunk that changes `bootstrap_draws`, `bootstrap_means`,
   `bootstrap_mean_contrast`, the seed or the replicate count.
4. Seed provenance. The record drops the draw file's spelling from `qrng_provenance` and gains a `seed_source` entry
   with sources `["default"]`. Falsifier: the seed ledger or its checker requires the draw spelling in a record.
5. Schema `mission-algebraic-synthesis-v2`. Falsifier: a reader of the record pinned to v1 or to a removed key.
6. The tests can fail. Falsifier: a new test that passes on the generator of `main` or on a planted defect of the kind
   it names.

The second and third readers received the same claims with the earlier findings and their dispositions, a known-good
control (the collection reader accepts all 185 retained `qd-collection-v1` records) and one added claim: a defect that
no claim covers.
