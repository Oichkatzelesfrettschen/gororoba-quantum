# Prediction: the cross-path bounds on unread numeric paths

Written before the runs it names. `scripts/qet_chain_cross_path.py` compares the record with a recomputation on another
CPU's numeric path. Its bounds follow from one number, a correlator error of 1e-14, propagated to each field.

Exploratory, and no test of the bounds: the OpenBLAS Haswell core with numpy's X86_V3 target, on the AVX2 build host and
forced by hand on a Zen 4 CPU. Its 447 changed fields were read before the bounds were set, and it passes them.

Inputs: the retained `record.json`, written with the OpenBLAS SkylakeX core and numpy's X86_V3, X86_V4 and AVX512_ICL
targets. Each run recomputes it on one Zen 4 CPU with a kernel forced by hand, which the native-path rule permits
outside every lane, gate and record writer:

- P1: OpenBLAS core Sandybridge, numpy native.
- P2: OpenBLAS core Nehalem, numpy native.
- P3: OpenBLAS core Nehalem, numpy with X86_V3, X86_V4 and AVX512_ICL disabled.
- P4 (control): the native path, which must take the byte rule and match.

Predicted: P1 to P3 differ from the record in bytes and pass every rule. P4 matches byte for byte.

Falsifier: a field of P1, P2 or P3 outside its bound, or a decision within its bound of an edge. Then the propagated error
1e-14 is wrong for that field, and its bound needs a new derivation. A path that returns the record's bytes tests
nothing and is reported as such.
