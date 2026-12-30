# What does a coherent transit search actually cost?

## Predictions before execution

This is an offline noise-model check. Use a synthetic two-cycle flux
series in integer units with an intercept and unit independent errors.
The eight phases use the first and second rows below, one entry per cycle.

~~~text
4 5 3 4 1 2 5 5
4 3 6 7 4 4 3 4
~~~

The mean is four. Mark a deficit when the two-sample sum is at most
three. Use three address bits, three data bits and four accumulator bits.
Build the mark from raw words, add them reversibly and uncompute.
Check the internal sum, phase and clean workspace at every address.

- Phase four alone should pass. Two Grover rounds should give it
  probability 121/128 within 1e-10. A cyclic shift by one must move
  the peak to five. Reversing the residual sign should select three.
- A constant series should remain uniform. Reject a constant template
  before division. Leaving out uncomputation should leave dirty workspace.
- At global depolarization 0.001 per logical primitive, two-round success
  should be below ideal and above uniform. Count loading, inverse and
  diffusion separately. Compare the classical work with one verified
  returned phase and with the complete bank. No speedup is predicted.

## Original failure and follow-up prediction

The first fixture in 155f005c3482 fails the positive prediction. Phase
four sums to five. No phase passes. A JavaScript signed-zero assertion
was corrected to accept either zero representation, then the independent
score returned an empty set as did the reversible mark. Keep those words
as a negative control. Their reversal and rotation should also mark none.

Before running the following separate positive control, change four
words to give the intended contrast while preserving the mean.

~~~text
4 5 1 6 1 2 5 5
4 3 6 7 2 6 3 4
~~~

Predict the original phase, rotation, reversal, workspace and noise tests
above will hold on these words. No threshold or circuit rule changes.

## Which information survives the detector?

A [TESS target pixel file](https://heasarc.gsfc.nasa.gov/docs/tess/HowToFindAnExoplanet-UserVersion.html)
contains classical measurements. For independent ideal photoelectron
counts with expectation N, shot variance is N. A fractional dip d has
signal d N against shot noise sqrt(N) for a known baseline. Unknown
background, comparison noise and stellar variability change that budget.
Coefficient 6 of the [quantum hardware bounds](solar-system-quantum-bounds.md#1-first-principles-six-coefficient-decomposition)
states why encoding the recorded numbers in qubits recovers no photon phase.
It supplies no second independent exposure either. Classical postprocessing
can use correlations and external observations, as can a quantum algorithm.
[Tsang's optical imaging limits](https://doi.org/10.1103/PhysRevA.99.012305)
motivate changing the measurement, for example separating spatial modes
before counting. Such optics would require an instrument experiment.
This argument requires no theory of quantum gravity.

For flux y with Gaussian covariance C fixed independently of the trial,
write W for a whitener and R for the orthogonal projector away from the
columns of WX, where X contains the nuisance trends. Put u = R W y and
v = R W h for transit template h. A positive depth d contributes -d h.
With the trends profiled out, the log likelihood at trial depth d relative
to zero depth is

~~~text
d A - d^2 I / 2,    A = -v^T u,    I = v^T v.
~~~

Its maximum over d of either sign is A^2/(2 I). Thus A and I suffice for
this depth comparison. The signed statistic
is A/sqrt(I). At I = 0 the template is unobservable. An unrestricted
baseline that contains the signal can erase it, exactly as an identical
dip in every comparison cancels in a difference. No solver can distinguish
two inputs identified by that observation map without new constraints.
The [classical reference](https://github.com/Oichkatzelesfrettschen/gororoba-quantum/blob/d22b4ff1fff3c8efa186c55a3df099c583f24c53/docs/evidence/tess-tglc-star-model/box-prefix.md)
already avoids scanning every sample at each phase. Under its specified
correlated model, the cached scan took 13.94 versus 134.60 ms, a ratio of
about 9.65. This is a classical timing on a different bank and no quantum
timing baseline in gate units. The reference belongs to an unmerged branch.

## A threshold oracle from flux words

For this fixture W is identity and X is the intercept. Every phase
selects two observations, so I = 2 - 4/16 = 1.75. With known total
64, A = 8 minus the selected sum. The strict cutoff 4.5/sqrt(1.75)
leaves a half-unit margin in A. Three-bit nonnegative words sum to at
most 14, so the upper two bits of a four-bit sum are both zero exactly
for a hit. The two-word shortcut depends on this normalization. In a
general bank, compare A > 0 and A squared > threshold squared times I
for a positive threshold, after excluding zero information. Squaring
alone loses the sign.

The two cycles occupy separate tables. Address-controlled XOR loads
one value into a clean register. For each set bit k add 2^k into the
accumulator by descending controlled carry flips. Undo the load before
reading the next table. Mark with a phase flip and reverse the entire
arithmetic before reflecting the address. No winning address or score
array enters the gate generator. The independent classical reference
checks the mark but does not drive it. The uniform input requires three
Hadamards. The reflection differs from inversion about the mean by an
irrelevant global sign.

### Results and exact logical cost

The second prediction in fc4bd7859fec passes. All eight basis inputs
match the independent residual score and return clean work bits. Before
the inverse, nonzero sums leave dirty work bits. The original control,
its cyclic shift and its reversal, and a flat series give a uniform output.
In the corrected example the peak moves from four to five on rotation
and to three on reversal. A constant template is rejected.

The following controls were added after review, without a prior prediction.
Every pair of three-bit words runs at each of the eight phases, so the
mark is checked on every sum from 0 to 14. Two full rounds without
uncomputation leave weight 31/32 on dirty workspace and lower the chance of
the intended phase to 147/512. The prediction named only the dirty workspace.
Banks with two, three and four hits test the round count. A mark that does
nothing passes every uniform control and fails each bank with a hit. The
other noise values and the hardware section below also follow the review.

The commits fix the order of the text. The program and its output enter
together after both predictions, so the history does not show when the
program first ran.

| Positive fixture component | Logical operations | Single-qubit | CNOT | Toffoli |
|---|---:|---:|---:|---:|
| First load | 36 | 24 | 0 | 36 |
| Second load | 38 | 24 | 0 | 42 |
| One controlled addition | 9 | 0 | 3 | 14 |
| Forward, including load inverses | 166 | 96 | 6 | 184 |
| Threshold phase | 5 | 6 | 1 | 0 |
| Forward, phase and inverse | 337 | 198 | 13 | 368 |
| One reflection | 13 | 14 | 0 | 1 |
| Preparation and two rounds | 703 | 427 | 26 | 738 |

Rows are nested. The first column counts each multi-control gate once.
The other columns give a separate compilation estimate using 2c-3
Toffolis for c controls at c >= 2, at most two clean scratch bits and
Hadamard conjugation for controlled Z. Ten simulated bits become twelve
with that expansion. The simulation executes ideal logical permutations
and real amplitudes. It does not transpile or estimate device runtime.
The table counts this construction exactly and is no lower bound. A loader
that shares address products between the tables needs fewer gates. The
counts also follow the set bits of the words, so another bank changes them.
Two rounds use 16 table loads including inverses, 592 of 703 operations.
The input is compiled from 16 words. Classically one pass over those
words gives all eight pair sums with eight additions and eight tests
once the baseline is known. For a fresh target both methods must read
the input and determine its baseline. Here compiling the tables already
visits enough data to solve the classical problem.

With one hit, sin squared of five times arcsin(1/sqrt(8)) gives 121/128.
Under a deliberately simple global channel replacing the ten-bit state
by the maximally mixed state with probability 0.001 after each logical
operation, the ideal component has weight 0.999^703. Unitary invariance
of the mixed component gives address success 0.530992 versus ideal
0.9453125. This is an analytic noise calculation on the simulated circuit.
The value depends on the counting unit. The same rate on each of the
1191 gates of the other three columns gives 0.374159 and ten trials. On
the 4454 two-qubit gates counted below alone it gives 0.134521 and 32 trials.
It is neither a local error model nor a hardware forecast. Zero shots
were taken. Independent repeats with classical verification need two
ideal or seven noisy trials for at least 99 percent chance of one correct
return, costing 1406 or 4921 logical operations plus up to two or seven
pair checks. The verification assumes one hit exists. A null result in
a finite run cannot certify absence. These probabilities say nothing
about astrophysical false alarms.

### Some hit counts look like none

Two rounds suit one hit. With K hits the ideal chance of returning any hit
after r rounds is sin squared of (2r+1) times arcsin(sqrt(K/8)). Banks with
total 64 allow at most four hits, since a hit sums to at most three and
any other pair to at most 14.

| Hits K | One round, any hit | Two rounds, any hit | Two rounds, each hit | Two rounds, each other phase |
|---:|---:|---:|---:|---:|
| 1 | 25/32 | 121/128 | 121/128 | 1/128 |
| 2 | 1 | 1/4 | 1/8 | 1/8 |
| 3 | 27/32 | 3/128 | 1/128 | 25/128 |
| 4 | 1/2 | 1/2 | 1/8 | 1/8 |

Two hits return the output of a bank without a hit, and three hits are
suppressed. At K = 4 the output is uniform after every number of rounds, so
no choice of rounds shows those hits by contrast. Checking each returned
phase classically does. The runner confirms the two-round columns. A dip
wider than one phase bin may mark neighboring phases, which this record does
not test. A search with an unknown number of hits needs a schedule that this
record does not supply.

### This circuit is no hardware candidate

At six two-qubit gates per Toffoli, two rounds take 738 x 6 + 26 = 4454
two-qubit gates before routing, or 2227 per round. The lowest median CZ
error of the three Heron processors in the
[retained snapshot](../heron_platform/targets-v2.json) is 0.00190, on
ibm_kingston in the calibration of 2026-11-28 UTC. At that error on every
gate the weight free of two-qubit faults is 0.0145 after one round and
0.00021 after two, so the second round loses signal. Single-qubit faults,
readout, routing and decoherence lower both.

The [routing table](../../notes/machine-routing.md#routing-table) sends an exact ideal
distribution to local exact code. The simulation above is exact, and
one classical pass answers the same question. An
[exploratory compile](../../archive/reviews/reversible-box/reconciliation.md#exploratory-compile-against-the-retained-heron-snapshot),
unseeded and outside this record, suggests that a 15-qubit circuit with
shared address products passes the noise test. The same row of the table
still excludes it.

## Beyond this bank

[Gao et al.](https://arxiv.org/abs/2109.01535) search a gravitational-wave
template bank. [Miyamoto et al.](https://arxiv.org/abs/2205.05966) combine
quantum Monte Carlo integration and amplitude amplification.
[Veske et al.](https://arxiv.org/abs/2204.04159) demonstrate a different
sampling approach on small quantum devices. Their signal and access
models do not establish an advantage for these TESS data.

For M templates and K known hits the ideal amplification angle is
arcsin(sqrt(K/M)). Each iteration costs two forward evaluations plus
mark and reflection. Finding one hit takes order sqrt(M/K) queries in
the sparse regime. Unknown counts require an adaptive schedule or
counting. [Minimum finding](https://arxiv.org/abs/quant-ph/9607014),
applied to negated scores, needs order sqrt(M) comparisons for one maximum at
constant success.
Repeated search excluding found hits costs order sqrt(M K) queries
for K hits with known count before reliability and exclusion overhead.
Writing all M scores costs at least M outputs. The present literal
lookup visits every address per table and scales poorly. A credible
advantage requires a cheap coherent data structure, including its build,
updates, precision, repeated access and inverse, compared with classical
prefix sums and the same output requirement.

For normalized real overlaps, interference with a reference branch
gives probability p = (1 + inner product)/2. Multiply 2p - 1 by minus the
norm of u to obtain the signed score.
A zero norm needs a separate branch. If the nearest threshold distance
is g, probability error below g/(2 times the norm of u) suffices with
exact state preparation. [Amplitude estimation](https://arxiv.org/abs/quant-ph/0005055)
requires order inverse error coherent calls at fixed confidence, each
including the preparation and its inverse as applicable. Allocate error
also to normalizations and whitening. For bounded errors eA and eI in A
and I, a sufficient condition is I > eI and

~~~text
eA/sqrt(I-eI) + abs(A) eI / (2 (I-eI)^(3/2)) < g.
~~~

Near-null templates and near-ties can erase a query advantage. Retain
a classical fallback at an unresolved margin. A structured
[singular-value transform](https://arxiv.org/abs/1806.01838) could
approximate inverse square roots with a cheap block encoding, controlled
spectrum, success normalization and a scalar output. Compare with
classical gap-aware innovations and low-rank corrections first. Reading
back an entire denoised time series removes any sublinear output claim.
No such transform, real-data recovery improvement or speedup was measured.

## Replay

From the root in Bash with Node 22 or 24. The first version ran on 24.24.0 and
this one on 22.24.0 and 24.22.1. No network, random draws,
provider, credentials or shot sampling. The 1024-entry state occupies
8192 bytes. The basis checks follow one basis state through the permutation
gates, and the dense state runs the full circuits. On Node 22.24.0 and
24.22.1, eight runs on a loaded host took 37 to 66 ms for the ten fixture
banks and 25 to 31 ms for the 512 word-pair banks, both serial. The 10
second timeout is a guard for this fixed input.

~~~sh
set -o pipefail
awk '/^~~~js/{p=1;next} p && /^~~~/{exit} p' docs/evidence/tess-tglc-star-model/reversible-box.md | timeout 10 node -
~~~

~~~js
"use strict";
const assert = require("node:assert/strict");
const y = [4,5,1,6,1,2,5,5,4,3,6,7,2,6,3,4];
const original = [4,5,3,4,1,2,5,5,4,3,6,7,4,4,3,4];
const address = [0,1,2], data = [3,4,5], acc = [6,7,8,9];
const X = (i,...c) => ["X",i,c];
const H = i => ["H",i,[]];
const Z = (i,...c) => ["Z",i,c];
const invert = a => a.slice().reverse();
const adj = a => a.map(i=>X(i));
function load(row) {
  const gates = [];
  row.forEach((value,j)=>{
    const flip = adj(address.filter(b=>!(j & (1<<b))));
    gates.push(...flip);
    data.forEach((b,k)=>{ if(value & (1<<k)) gates.push(X(b,...address)); });
    gates.push(...invert(flip));
  });
  return gates;
}
const add = [];
data.forEach((bit,k)=>{
  for(let i=3;i>=k;--i) add.push(X(acc[i],bit,...acc.slice(k,i)));
});
const mark = [X(8),X(9),Z(9,8),X(9),X(8)];
const surround = [...address.map(H),...adj(address)];
const diffuse = [...surround,Z(2,0,1),...invert(surround)];
function run(v,gates) {
  for(const [op,t,c] of gates) {
    const m = c.reduce((a,b)=>a|(1<<b),0), b = 1<<t;
    for(let j=0;j<v.length;j++) {
      if((j&b) || (j&m)!==m) continue;
      const k = j|b, x = v[j], z = v[k];
      if(op==="Z") v[k] = -z;
      else if(op==="X") {v[j]=z; v[k]=x;}
      else {assert(op==="H" && !c.length); v[j]=(x+z)*Math.SQRT1_2; v[k]=(x-z)*Math.SQRT1_2;}
    }
  }
}
function follow(k,gates) {
  let sign = 1;
  for(const [op,t,c] of gates) {
    assert(op!=="H");
    if(!c.every(b=>k&(1<<b))) continue;
    if(op==="X") k ^= 1<<t;
    else if(k&(1<<t)) sign = -sign;
  }
  return [k,sign];
}
function cost(gates) {
  let single=0,cx=0,ccx=0,aux=0;
  for(const [op,t,c] of gates) {
    if(op==="H" || !c.length) single++;
    else {
      if(op==="Z") single+=2;
      if(c.length===1) cx++;
      else {ccx+=2*c.length-3; aux=Math.max(aux,c.length-2);}
    }
  }
  return {logical:gates.length,single,cx,ccx,aux};
}
function reference(a,j,width=1) {
  const h = a.map((_,k)=>Number(((k-j+8)%8)<width));
  const avg = h.reduce((s,x)=>s+x,0)/a.length;
  const I = h.reduce((s,x)=>s+(x-avg)**2,0);
  if(I===0) return null;
  return -h.reduce((s,x,k)=>s+(x-avg)*a[k],0)/Math.sqrt(I);
}
let banks = 0;
function simulate(a,expected,report=false,only=null) {
  banks++;
  assert(a.length===16 && a.every(x=>Number.isInteger(x)&&x>=0&&x<=7));
  assert.equal(a.reduce((s,x)=>s+x),64);
  const loads = [load(a.slice(0,8)),load(a.slice(8))];
  const forward = loads.flatMap(l=>[...l,...add,...invert(l)]);
  const oracle = [...forward,...mark,...invert(forward)];
  const init = address.map(H);
  const circuit = [...init,...oracle,...diffuse,...oracle,...diffuse];
  const v = new Float64Array(1024);
  const hits = [];
  for(let j=0;j<8;j++) {
    if(only!==null && j!==only) continue;
    const sum = a[j]+a[j+8];
    assert.deepEqual(follow(j,forward),[j+(sum<<6),1]);
    assert(Math.abs(reference(a,j)-(8-sum)/Math.sqrt(1.75))<1e-12);
    const hit = reference(a,j)>4.5/Math.sqrt(1.75);
    if(hit) hits.push(j);
    assert.deepEqual(follow(j,oracle),[j,hit?-1:1]);
  }
  assert.deepEqual(hits,expected);
  if(only!==null) return;
  v.fill(0); v[0]=1;
  run(v,circuit);
  assert(v.slice(8).every(x=>Math.abs(x)<1e-10));
  const p = Array.from(v.slice(0,8),x=>x*x);
  const K = hits.length, any = Math.sin(5*Math.asin(Math.sqrt(K/8)))**2;
  p.forEach((x,j)=>assert(Math.abs(x-(hits.includes(j)?any/K:(1-any)/(8-K)))<1e-10));
  if(report) {
    const mixed = n=>.999**n*(p[hits[0]]-1/8)+1/8;
    const near = (x,want,tol)=>assert(Math.abs(x-want)<tol);
    const rows = [loads[0],loads[1],add,forward,mark,oracle,diffuse,circuit].map(cost);
    assert.deepEqual(rows.map(r=>Object.values(r)),[[36,24,0,36,1],[38,24,0,42,1],[9,0,3,14,2],
      [166,96,6,184,2],[5,6,1,0,0],[337,198,13,368,2],[13,14,0,1,0],[703,427,26,738,2]]);
    const total = rows[7], expanded = total.single+total.cx+total.ccx;
    const pairs = 6*total.ccx+total.cx;
    assert.equal(pairs,4454);
    near(.9981**(pairs/2),.0145,5e-5);
    near(.9981**pairs,.00021,5e-6);
    const dirty = [...forward,...mark,...diffuse];
    v.fill(0); v[0]=1;
    run(v,[...init,...dirty,...dirty]);
    const work = v.slice(8).reduce((s,x)=>s+x*x,0);
    const kept = v.reduce((s,x,j)=>s+((j&7)===hits[0]?x*x:0),0);
    near(work,31/32,1e-10);
    near(kept,147/512,1e-10);
    console.log({rows,p,work,kept});
    for(const [probability,gates,value,count] of [[p[hits[0]],total.logical,.9453125,2],
      [mixed(total.logical),total.logical,.530992,7],[mixed(expanded),expanded,.374159,10],
      [mixed(pairs),pairs,.134521,32]]) {
      near(probability,value,1e-6);
      const trials = Math.ceil(Math.log(.01)/Math.log1p(-probability));
      assert.equal(trials,count);
      console.log({gates,probability,trials,gatesForAllTrials:trials*gates});
    }
  }
}
assert.equal(reference(y,0,8),null);
assert(Math.abs(reference(y,4,2)-5/Math.sqrt(3))<1e-12);
const a = original;
simulate(a,[]);
simulate([a[7],...a.slice(0,7),a[15],...a.slice(8,15)],[]);
simulate(a.map(x=>8-x),[]);
simulate(y,[4],true);
simulate([y[7],...y.slice(0,7),y[15],...y.slice(8,15)],[5]);
simulate(y.map(x=>8-x),[3]);
simulate(Array(16).fill(4),[]);
simulate([1,1,5,5,5,5,5,5,1,2,5,5,5,5,4,5],[0,1]);
simulate([1,1,1,5,5,6,6,6,2,2,2,5,5,5,6,6],[0,1,2]);
simulate([1,1,1,1,6,6,6,6,2,2,2,2,7,7,7,7],[0,1,2,3]);
for(let k=0;k<512;k++) {
  const j = k>>6, bank = Array(16).fill(4);
  bank[j] = k&7; bank[j+8] = (k>>3)&7;
  let rest = 64-bank.reduce((s,x)=>s+x);
  for(let i=0;rest;i++) if((i&7)!==j) {bank[i]+=Math.sign(rest); rest-=Math.sign(rest);}
  simulate(bank,bank[j]+bank[j+8]<=3?[j]:[],false,j);
}
assert.equal(banks,522);
console.log("controls pass");
~~~
