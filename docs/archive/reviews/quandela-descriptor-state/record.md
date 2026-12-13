# Quandela submission state

## Brief

Inspect the provider client, its Ascella predecessor tests and the diff at
`d2faeb0ae`. Check whether both descriptor spellings share the conventional
token's lock and attempts, whether custom files retain their locations,
whether a copy can retry, and whether a job request can precede durable
state. Trace aliases, permissions, failures, interleavings and test doubles.
Report source locations, counterexamples and the cheapest distinguishing test.

## Reconciliation

T3 covers concurrency, the provider client and permissions. The acting
review and an independent static Muse Ember read inspect the same head.
The acting read finds that the exclusive attempt and checkpoint precede
the job request. The independent read identifies three limits.

1. `submission_directory` creates ancestors without syncing their directory
   entries. A crash could lose the attempt namespace. Require a provisioned
   private directory. The missing-directory test fails on the reviewed head.
2. A different custom token location has separate history. Preserve existing
   file locations and state the boundary in the operating guide. Moving
   those files automatically would strand historical attempts.
3. `token` reads the environment again. Document the stable environment
   requirement. Run concurrent clients with different credentials in
   separate processes.

The offline recorder checks replay across transports for a reviewed case.
It supplies the plan and usage reads. The test makes no provider request.
