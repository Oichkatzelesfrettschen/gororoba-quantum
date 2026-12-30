# Campaign registration review

Compare b11762ca238c51a0d9e1f5b7e901329e99b1f627 with
e3a9be44420b072172ee5fbb584ee99d61f2400d. Check the diff, both registry
walks in gororoba_quantum/experiments.py, the merged orientation test and
the builder checks in test_live_run_cost.py. Try to lose a registration
check or leak a cached builder. Challenge the 81 to 44 construction count
and the timing claim against the 29.86 second nightly failure and the
28.5 second budget. Report severity, location and a discriminating test.

The second pass checks the same head against the limits on repeat
construction and runner load. The workstation probes add a duplicate
to each returned list separately and check teardown.
