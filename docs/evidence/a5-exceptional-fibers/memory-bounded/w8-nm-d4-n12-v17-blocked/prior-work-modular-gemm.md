# Prior work: exact modular products and echelon forms on CPU and GPU

A literature survey for the v17 closure engine (p = 32009), written by a research agent on 2026-12-20. The parent
removed the agent's verbatim quotes, since it opened none of the quoted pages, and kept the rest as returned. Parent
checks of 2026-12-20:
- the base-128 digit split, exhaustively over all 32,009 centered residues: |h| <= 126, |l| <= 127, |h+l| <= 126;
- the int32 bounds that follow: K <= 135,266 for the HH and S planes and K <= 133,144 for the LL plane;
- every cited identifier: the 36 DOIs resolve exactly in OpenAlex, and the 28 arXiv records exist with the cited authors.

Every reading of a work's content and every throughput figure is the agent's, unchecked by the parent. The GPU
ranks are peak-derived; nothing in this file was measured.

In the engine, `COMPACT_INNER` = 4096 tiles the inner dimension of the reduce products. The exact float64 limit at
p = 32009 is K <= 8,791,696, so the cap is conservative by about 2,000 times. At W8 N=12 every basis rank is below
2,800, so each product already runs as one tile, and raising the cap changes nothing there. It matters at N = 16 and
beyond.

---

STATUS: partial

Scope: read-only research; no repository file changed, no job started, no benchmark run. Light tools (curl, pdftotext, rg) and short arithmetic ran on the session host; one read-only `nvidia-smi` query ran on the workstation (RTX 4090 Laptop, 16376 MiB, 0 MiB used). Network use: OpenAlex and arXiv records, arXiv/NVIDIA/FLINT/GitHub documents, Europe PMC. HAL and PMC served bot-check pages, which were not bypassed. "partial" because 10 works stay unopened (section 7) and the laptop, 4070 Ti and T4-FP64 peaks are derived, not vendor-quoted. Quotes are verbatim, with only ligatures, hyphens, spacing, subscripts and superscripts restored from PDF or OpenAlex extraction (for example "integerentries", "segmentfusion"). "abs" = only the abstract was opened; "not extracted" = a figure the opened text may hold but I did not read out.

## 0. Findings that change engine decisions
1. The float64 cap K<=4096 sits about 2000x below the exactness limit for p=32009. 4096*(p-1)^2 = 2^41.93, 0.047% of 2^53. Exact limits [derived from DGP08 eq. (1) and the FLINT rule]: K <= 8,791,696 with residues in [0,p-1]; K <= 35,166,786 with centered residues. The brief's rule gives 4096 only for p near 2^20.5. K = 2,500-5,100 needs one block.
2. int8 needs 3 GEMMs, not 4. Karatsuba on two limbs works at p=32009 once the digits are redundant (|l| may exceed B/2). Positional rule, base 128: centered x >= 0 gives h = ceil(x/128), l = x - 128h in [-127,0]; x < 0 gives h = floor(x/128), l in [0,127]. Over all 32,009 residues max |h| = 126, max |l| = 127, max |h+l| = 126 (exhaustive), so the planes Ah, Al, Ah+Al (and the B planes) fit int8. Then A*B = 2^14*HH + 2^7*(S-HH-LL) + LL with S = (Ah+Al)*(Bh+Bl): 3 int8 GEMMs, int32 accumulation, exact for K <= 133,144 per block. BigInt reference matched on 300 random dot products (K <= 3000) and on an all-(l=-127) case at K=133,144 (LL = 2,147,479,576 < 2^31-1). A free weight (w=23931, 64 KB table) shrinks the radius to 105 (K <= 194,783 int8; 1,521 fp16) and cannot exceed the hexagon count p = 48,769; base 128 covers centered abs(x) <= 16,256 (p <= 32,513), base 129 covers up to 16,383 (p <= 32,767), both exhaustive; balanced digits (|l| <= 64) stop at p <= 16,191 (Kouya26).
3. Predicted rank on RTX 4090 Laptop, RTX 4070 Ti and T4: int8 > fp16 = bf16 > tf32 = fp32 > fp64; on P100 fp64 > fp32 limbs (no tensor cores, no dp4a). Peak ratio int8:fp16 is 4:1 on Ada GeForce and 2:1 on T4. All GPU ranks are peak-derived; nothing was benchmarked.
4. No tensor-core PLUQ or RREF over a prime field turned up. Nearest: Linac (CUDA cores, bandwidth-bound RREF), BGLM (GPU modular GEMM in fp64), Mazumder et al. and Kouya (residue and Karatsuba GEMM counts, no echelon form), TensorFHE (8-bit segments). The claim is bounded by a few dozen arXiv and OpenAlex queries (count not logged) plus citation-graph reads of DGP08 and BGLM23 (38 and 4 citing works since 2019).
5. For a 2048x4096x1024 tile the 3-GEMM int8 form needs 5.15e10 int8 ops, 0.16 ms at 317.5 TOPS; moving 29.4 MB of uint16 operands at an assumed 25 GB/s takes 1.2 ms [derived; bandwidth assumed]. Conversion and residency dominate the format choice.

## 1. Table of works
### 1a. CPU: delayed reduction, echelon forms (CPU rows: no tensor cores)
| Work | Precision / limb scheme | Measured speed | Exactness bound |
|---|---|---|---|
| DGP08: Dumas, Giorgi, Pernet, ACM TOMS 35(3), 2008, doi 10.1145/1391989.1391992, arXiv cs/0601133 | fp64 (and fp32) BLAS on Z/pZ, 1 GEMM, centered residues | 10,000x10,000 triangularization mod 65521 in about 2 min, 3.6 GHz Xeon, 5% slower than numerical | lambda(p-1)^2 < 2^gamma <= (lambda+1)(p-1)^2, gamma=53; centered doubles lambda |
| FFLAS02: Dumas, Gautier, Pernet, ISSAC 2002, doi 10.1145/780506.780515 (abs) | fp BLAS, delayed reduction | not stated (abs) | not stated (abs) |
| FFPACK04: Dumas, Giorgi, Pernet, ISSAC 2004, doi 10.1145/1005285.1005304 (abs) | LSP/PLUQ over BLAS | not stated (abs) | not stated (abs) |
| Dot04: Dumas, arXiv cs/0404008 | fp, table, Montgomery, delayed modulus dot products | not extracted from opened text | per-representation word-size limits |
| Handbook13: Dumas, Pernet, Handbook of Finite Fields, arXiv 1204.3735 | fgemm Alg. 1.5, centered residues, Strassen-Winograd | 10,000x10,000 over F_(2^19-1), single 2.8 GHz core, Winograd variant 37% faster, "in less than 10 49" as printed | n(p-1)^2 < 2^(beta+1) |
| BDPZ09: Boyer, Dumas, Pernet, Zhou, ISSAC 2009, arXiv 0707.2347 | Strassen-Winograd schedules, in place | not extracted from opened text | schedule memory, not bit width |
| BD16: Boyer, Dumas, ACM TOMS 2016, doi 10.1145/2829947 (abs) | approximate-formula matmul mod p | not stated (abs) | not stated (abs) |
| JPS13: Jeannerod, Pernet, Storjohann, J. Symb. Comput. 2013, doi 10.1016/j.jsc.2013.04.004, arXiv 1112.5717 | CUP/PLUQ, O(m n r^(w-2)), in place | not extracted from opened text | field-independent |
| DPS13: Dumas, Pernet, Sultan, ISSAC 2013, doi 10.1145/2465506.2465517, arXiv 1301.4438 | PLUQ with rank-profile pivoting | not extracted from opened text | field-independent |
| DPS15: same authors, ISSAC 2015, doi 10.1145/2755996.2756682, arXiv 1501.05239 | Crout / left-looking PLUQ base case | n=200: left-looking 2.14x, Crout 3.15x over right-looking (fewer modular reductions); thresholds 200 and 70 | field-independent |
| FLINT docs 3.7.0-dev (page says parts are LLM-generated; medium confidence), nmod_mat_mul_blas, nmod_mat_rref | lift to abs(x)<=floor(n/2); sgemm if h<2^24, dgemm if h<2^53, else up to 12 CRT moduli | not stated | h = k*floor(n/2)^2 |
| msolve21: Berthomieu, Eder, Safey El Din, ISSAC 2021, doi 10.1145/3452143.3465545, arXiv 2104.03572 | 30-31 bit primes, uint32 AVX2 lanes, int64 accumulators, sparse/hybrid rows, no BLAS | AVX2 gives a speed-up close to 3 | 64-bit accumulator delay |
| GBLA16: Boyer, Eder, Faugere, Lachartre, Martani, ISSAC 2016, doi 10.1145/2930889.2930914, arXiv 1602.06097 | sparse/dense blocks mod 16-bit and 32-bit primes | up to 40% faster than GB reduction or Magma sequentially | not stated |
| FL10: Faugere, Lachartre, PASCO 2010, doi 10.1145/1837210.1837225 (abs) | p < 2^16, sparse triangular and hybrid blocks | Katsura 15: 849.7 s on 8 cores, 88x faster than Magma | not stated (abs) |
| LNN25: Linton, Nebe, Niemeyer, J. Algebra 2025, doi 10.1016/j.jalgebra.2025.11.009 (abs) | blocked parallel elimination over finite fields, CPU | not stated (abs) | not stated (abs) |
| M4RI10: Albrecht, Bard, Hart, ACM TOMS 2010, doi 10.1145/1644001.1644010, arXiv 0811.1714 | GF(2) bit packing, Method of Four Russians; not usable for F_p | not extracted from opened text | not applicable |
| ABP11: Albrecht, Bard, Pernet, arXiv 1111.6549 | GF(2) PLE decomposition | not extracted from opened text | not applicable |
| M4RIE12: Albrecht, ISSAC 2012, doi 10.1145/2442829.2442838, arXiv 1111.6900 | GF(2^e) via products over GF(2); not usable for F_p | not extracted from opened text | not applicable |
| FFLAS-FFPACK README (github.com/linbox-team/fflas-ffpack; no LinBox paper opened) | library over fp BLAS | not stated | not stated |

### 1b. Tensor-core and low-precision exact products
| Work | Precision / limb scheme | Measured speed | Exactness bound |
|---|---|---|---|
| OOY24: Ootomo, Ozaki, Yokota, IJHPCA 38, 2024, doi 10.1177/10943420241239588, arXiv 2306.11975 | Ozaki I, int8 slices, int32 accumulate; Table 2: FP16-FP32 l_in=11, l_acc=24; INT8-INT32 l_in=7, l_acc=31 | INT8x9 beats cuBLAS DGEMM on consumer GPUs; circuit simulation 4.33x | bits per slice = min(floor((l_acc - log2 k)/2), l_in) |
| UOI25: Uchino, Ozaki, Imamura, IJHPCA 39, 2025, doi 10.1177/10943420241313064, arXiv 2409.13313 | fewer slice products | RTX 4090: all variants faster than or comparable to FP64 matmul for n >= 1024 (paper text) | same family |
| OUI26: Ozaki, Uchino, Imamura, Ozaki scheme II, IJHPCA 2026, doi 10.1177/10943420261467787, arXiv 2504.08009 | CRT, one int8 GEMM per coprime modulus <= 256 | RTX 4090 7.4-9.8 TFLOPS FP64-equivalent; GH200 56.6-80.2 | per-modulus int32 bound |
| Kouya26: Kouya, arXiv 2609.27831 (2026; venue not in the record; PDF opened) | CPU Intel AMX INT8 x INT8 -> INT32 tile products plus CRT; moduli up to 16191 use a Karatsuba channel, centered residues in balanced base 128, abs(r0) <= 64, abs(r1) <= 63 | up to 167x over a naive MPFR product and 9-78x over Ozaki I, 32-core Xeon Gold 6526Y | int32 tile accumulation; Karatsuba limited to balanced digits (m <= 16191) |
| UOI25b: Uchino, Ozaki, Imamura, SC'25, doi 10.1145/3731599.3767539 (abs) | int8 emulation of DGEMM | 1.4x speed-up over native DGEMM, GH200 | not stated (abs) |
| Mazumder26: Mazumder, Calotoiu, Hoefler, arXiv 2609.37693 v1 (preliminary; PDF opened) | per-modulus "channels" of 1-2+ limbs, Karatsuba-form rank 2l-1, free tuple per residue class; INT8, FP8, FP6, FP4 | up to 83x over native FP64 on B300 (abs) | channel with limbs within r_m has m <= abs(S_r)^l |
| AWE26: Hayashi et al., arXiv 2609.24519 (FP4) | free per-modulus weights, fewer GEMMs | not extracted from opened text | modulus-dependent |
| Uch26: Uchino, Ozaki, Imamura, Ozaki-II with FP8, arXiv 2603.10634 (abs) | Ozaki II on FP8 | not stated (abs) | not stated (abs) |
| Muk25: Mukunoki, arXiv 2508.00441 | FP16-based DGEMM emulation, blocked inner dimension | not extracted from opened text | k-blocking for the accumulator |
| Schwarz26: Schwarz et al. (11 authors), HPC Asia 2026, doi 10.1145/3773656.3773670 (abs) | unsigned integer slices | 2.3x (GB200) and 13.2x (RTX Pro 6000 Blackwell) over native FP64, 55-bit mantissa | slice count from an exponent-span estimate |
| OY22: Ootomo, Yokota, IJHPCA 2022, doi 10.1177/10943420221090256, arXiv 2203.03341 | fp16/tf32 splits with error correction | 51 TFlop/s (FP16 TC), 33 TFlop/s (TF32), A100 | accuracy, not exact integers |
| FHM21: Fasi, Higham, Mikaitis, Pranesh, PeerJ CS 7:e330, doi 10.7717/peerj-cs.330 (Europe PMC text) | probes of V100, T4, A100 tensor cores | not applicable | products exact, additions truncate, >= 2 extra carry bits; Ada not measured |
| FHL23: Fasi, Higham, Lopez, SIAM J. Sci. Comput. 2023, doi 10.1137/21m1465032 (abs) | multiword blocked summation | not stated (abs) | error analysis |
| ADF26: Abdelfattah, Dongarra, Fasi, SIAM J. Sci. Comput. 2026, doi 10.1137/25m1768539 (abs) | float matmul through integer units | not stated (abs) | error analysis |
| PN25: Pogue, Nicolici, IEEE Trans. Comput. 2025, doi 10.1109/TC.2025.3525606, arXiv 2501.08889 | matrix Karatsuba, 3 half-width products | hardware designs, not GPU | integer-exact |
| TFHE22: Fan, Wang, Xu, Hou, Meng, Zhang, arXiv 2212.14191 (venue unverified) | 32-bit residue cut into four u8 matrices, int8 TC | NTT 913 KOPS on A100, 2.61x over prior FHE | segment sums fit int32 |
| TC22: Lee, Seo, Zhang, Hwang, TensorCrypto, IEEE Access 2022, doi 10.1109/ACCESS.2022.3152217 (abs) | tensor-core polynomial convolution, small modulus | at least 2x over integer units; up to 793,651 NTRU encapsulations/s on RTX 2060 | limb scheme not stated (abs) |
| vdHM26: van der Hoeven, Mezzarobba, HAL 2026, OpenAlex W7221581850, no DOI or arXiv id in the record (abs) | multi-limb integer matmul on CPU AMX and AVX512-IFMA | not stated (abs) | not stated (abs) |

### 1c. GPU linear algebra over finite fields
| Work | Precision / limb scheme | Measured speed | Exactness bound |
|---|---|---|---|
| BGLM23: Berthomieu, Graillat, Lesnoff, Mary, ACM CCA 57(2), doi 10.1145/3614408.3614411 (abs) | fp64 cuBLAS + mod kernels | near hardware peak (abs) | not stated (abs) |
| BGLM26: same authors, arXiv 2601.07508 v3 | fp64 words, multiword for large p; lambda = 2^t/(p-1)^2 | A100: (1,1)-product plateau 16,000 of ~19,000 Gflops/s; (u,v)-product about that value / (u*v) | floor reduction exact for x <= 2^(t-2) p |
| BDG10: Boyer, Dumas, Giorgi, PASCO 2010, doi 10.1145/1837210.1837224, arXiv 1004.3719 | sparse matrix-vector, GPU, CPU | not extracted from opened text (sparse, not dense) | not extracted from opened text |
| Linac26: De Laurentis, Franklin, arXiv 2605.25863 | CUDA-core dense RREF, partial pivoting, compile-time prime | 2000x2000 in 0.23 s on a laptop RTX 4070 (CPU fit 18.5 s); 70-90% of peak memory bandwidth | field arithmetic in-register |
Search record: no paper found for tensor-core PLUQ or RREF over F_p (absence claim bounded by the queries run; falsifier: one counter-citation).

## 2. Formats for p=32009 (centered residues |x| <= 16004) with predicted rank
Limb counts and bounds are derived (REPL enumeration); K bound = largest inner dimension per accumulation block. Rates = peak / limb GEMMs, TFLOPS or TOPS, peak-limited and unmeasured.
| Format (accumulator) | Split | Max K per block | Limb GEMMs | 4090 Laptop | 4070 Ti | T4 | P100 |
|---|---|---|---|---|---|---|---|
| int8 (int32), Karatsuba, positional base 128, ceil digits | x = 128h + l, abs(h) <= 126, abs(l) <= 127, abs(h+l) <= 126; shifts and subtracts, no table | 133,144 | 3 | 105.8 (rank 1) | 106.9 (1) | 43.4 (1) | none |
| int8 (int32), Karatsuba, free weight | x = 23931h + l, radius 105, 64 KB table | 194,783 | 3 | 105.8 (rank 1) | 106.9 (1) | 43.4 (1) | none |
| int8 (int32), balanced base 128, plain | abs(h) <= 125, abs(l) <= 64, fused middle term (3 launches) | 134,217 | 4 | 79.4 | 80.2 | 32.6 | none |
| fp16 (fp32), Karatsuba | positional radius 127 or free weight radius 105 | 1,040 or 1,521 | 3 | 26.5 (rank 2) | 26.7 (2) | 21.7 (2) | inexact (fp16 accumulate) |
| fp16 (fp32), plain | B=179, abs(h),abs(l) <= 89 | 2,118 | 4 | 19.8 | 20.0 | 16.3 | inexact |
| bf16 (fp32) | same limbs as fp16 (all <= 256) | 1,040 or 1,521 / 2,118 | 3 / 4 | 26.5 / 19.8 (rank 2, tie with fp16) | 26.7 / 20.0 | not available | not available |
| tf32 (fp32) | same limbs (11-bit significand) | 1,040 or 1,521 / 2,118 | 3 / 4 | 13.2 / 9.9 (rank 3) | 13.4 / 10.0 | not available | not available |
| fp32 CUDA cores (fp32) | same limbs; single limb impossible, (p-1)^2 > 2^24 | 1,040 or 1,521 / 2,118 | 3 / 4 | 13.2 / 9.9 (rank 3, tie with tf32) | 13.4 / 10.0 | 2.7 / 2.0 (rank 3) | 3.1 / 2.3 (rank 2) |
| fp64 (fp64) | 1 limb | 35,166,786 centered; 8,791,696 unsigned | 1 | 0.62 (rank 4) | 0.63 (4) | 0.25 (4) | 4.7 (rank 1) |
| int8 + CRT (Ozaki II) | moduli 256, 255, 253, 251, 247, 239 | 134,217 per modulus | 5 (K <= 1024), 6 (K up to 5100) | below int8 Karatsuba | same | same | none |
Notes: (a) Two-limb Karatsuba needs |h|, |l| and |h+l| inside the format's exact range (int8: 127). Balanced digits (|l| <= B/2) stop at p <= 16,191 (Kouya26); redundant digits (l in [-127,127]) cover centered |x| <= 16,256 at base 128 (p <= 32,513) and |x| <= 16,383 at base 129 (p <= 32,767), exhaustive; a free weight cannot exceed the hexagon count 48,769. (b) fp16 and bf16 rows hold if tensor-core accumulation of exact products below 2^24 stays exact; FHM21 measured V100/T4/A100 only, so Ada needs a max-pattern probe. int8/int32 is exact integer arithmetic. (c) On a CPU, 3 SGEMMs at twice the DGEMM flop rate cost 1.5 DGEMM, so float64 stays best there [inference; assumes fp32:fp64 = 2:1 SIMD]. (d) int4 (1321.2 TOPS dense, 2x int8, Ada whitepaper RTX 4090 column): four nibble limbs take 7 products at the Toom form, 3.5 int8-equivalents (the minimum was not searched; Mazumder26 and AWE26 address it), above 3. fp8 (660.6 TFLOPS dense in the same column, equal to int8; accumulator width not stated in that row): a 4-bit significand also needs four limbs, 7 products at the Toom form, 7 int8-equivalents [derived; limb schemes not searched].
Rank confidence: int8 first on sm_75/sm_89 and fp64 first on sm_60: high (2x or more at peak). Order of fp16/bf16 versus tf32/fp32: medium (2x at peak; achieved utilization unmeasured). BGLM26 supports the peak/GEMM-count model on A100.

## 3. Peak dense throughput by device (TFLOPS or TOPS, no sparsity)
Vendor documents opened: NVIDIA Ada GPU Architecture whitepaper (Appendix A RTX 4090 column, Appendix B AD103 = RTX 4080 16 GB: 76 SMs, 2505 MHz; INT8 389.9, FP16 with FP32 accumulate 97.5, BF16 97.5, TF32 48.7, FP32 48.7); Ada text "The FP64 TFLOP rate is 1/64th the TFLOP rate of FP32 operations."; NVIDIA laptop compare page (RTX 4090 Laptop: 9728 cores, boost 1455-2040 MHz, 80-150 W, 686 AI TOPS, cc 8.9); NVIDIA 4070 family page (RTX 4070 Ti: 7680 cores, 2.61 GHz, 641 AI TOPS); Turing whitepaper Table 5 and T4 datasheet (Mar19: FP32 8.1, FP16/FP32 65, INT8 130; Turing "The FP64 TFLOP rate is 1/32nd the TFLOP rate of FP32 operations."); P100 PCIe datasheet (Oct16: FP64 4.7, FP32 9.3, FP16 18.7); PTX ISA ("Requires sm_61 or higher." for dp4a); CUDA Programming Guide Table 36 (no tensor-core row below cc 7.5; column mapping read from flattened text).
| Device | INT8 | FP16 or BF16 (FP32 acc) | TF32 | FP32 | FP64 | Basis |
|---|---|---|---|---|---|---|
| RTX 4090 Laptop (76 SMs) | 317.5 at 2040 MHz; 343 from NVIDIA's 686 AI TOPS / 2 | 79.4 - 85.8 | 39.7 - 42.9 | 39.7 - 42.9 | 0.62 | derived: SMs x clock x per-SM rate (2048 / 512 / 256 / 256 / 4 per clock); sustained clock inside 80-150 W is lower and unmeasured |
| RTX 4070 Ti (60 SMs) | 320.7 at 2.61 GHz | 80.2 | 40.1 | 40.1 | 0.63 | derived; 60 x 2.61e9 x 4096 = 641 matches the NVIDIA figure |
| Tesla T4 (40 SMs) | 130 | 65 | none | 8.1 | 0.25 | INT8, FP16, FP32 vendor; FP64 = 8.1/32 derived; 70 W, base clock 585 MHz |
| Tesla P100 PCIe | none | none | none | 9.3 | 4.7 | vendor; Kaggle variant assumed PCIe (SXM2: 10.6 / 5.3) |
Check: 76 x 2.505 GHz x 2048 = 389.9 TOPS reproduces the AD103 row. The 686 AI TOPS implies about 2.2 GHz, above the listed 2040 MHz boost, so the laptop range is 317.5-343 and ranks do not change.

## 4. Why small echelon steps are conversion- or latency-bound, and the remedies
| Source | Finding | Remedy |
|---|---|---|
| OUI26 (Ozaki II) | kernel launch and float-to-int8 conversion dominate | fused conversion, fewer slices |
| OOY24 | below m=2^11 the accumulation kernel underuses the GPU; at m >= 2^12 it reaches about 90% of memory bandwidth | larger tiles, fused accumulation |
| Ren26: Ren, "You Only Convert Twice" (arXiv 2610.05059, abs) | repeated float-residue conversion in chained products | keep operands in residue form; convert at chain ends |
| Dong14: Dong, Haidar, Luszczek, Harris, Tomov, Dongarra (HPCC 2014, doi 10.1109/HPCC.2014.30, abs) | row pivoting on GPU: divergence, uncoalesced access | multi-level blocked right-looking LU, up to 2.5x over CUBLAS (K40c) |
| Abdelfattah19: Abdelfattah, Tomov, Dongarra (IPDPS 2019, doi 10.1109/IPDPS.2019.00022, abs) | tiny matrices underfill tensor cores | batched kernels: 1.2-10x for sizes up to 100, 1.8-26x for the smallest, V100 |
| Lopez-Mary23: Lopez, Mary (IJHPCA 2023, doi 10.1177/10943420221136848, abs) | single-precision storage costs data movement | half-precision storage with single-precision buffers: 2x (V100), 3.5x (A100) |
| Linac26 | host-device transfer and bandwidth bound elimination | residency; compile-time constant prime lets the compiler optimise % |
| DGP08 | BLAS wrapping loses on very small matrices | direct field arithmetic for tiny blocks |
| DPS15 | modular reductions dominate small LU | left-looking / Crout base case near n=200 |

## 5. Ranked recommendations for this engine (each with its falsifier; ranked by expected end-to-end effect, residency and conversion first per section 0, item 5)
1. Replace the float64 cap K<=4096 with the p-specific limit (8,791,696; centered 35,166,786). One block and one np.mod pass for K up to 5,100. Falsifier: any mismatch against an integer reference with all entries p-1 at K=5100, or under 3% gain on K > 4096 products.
2. Keep matrices and limb planes GPU-resident across trailing updates; fuse the digit split and the mod epilogue into the update kernels. The tile moves 29.4 MB in about 1.2 ms (assumed 25 GB/s) against 0.16 ms of int8 GEMM. Falsifier: Nsight shows split, epilogue and transfer under 30% of tile time.
3. On the GPU int8 path, split each centered residue into base-128 ceil digits (x >= 0: h = ceil(x/128), l = x - 128h; x < 0: h = floor(x/128)) and run 3 int8 GEMMs (HH, LL, S = (Ah+Al)(Bh+Bl)) instead of 4 limb products: 25% fewer int8 MMA operations, no lookup table. Epilogue per output in int64: T = 2^14*HH + 2^7*(S-HH-LL) + LL, then one compile-time-constant mod p; each int32 plane is exact for K <= 133,144. Keep the free-weight table (radius 105) only if a fp16 path or p > 32,513 needs smaller limbs. Falsifier: any mismatch against an int64 reference on extreme-limb inputs at K=5100, or an end-to-end tile speed-up under 10% (epilogue- or bandwidth-bound).
4. Dispatch by compute capability: sm_75 and sm_89 take int8 Karatsuba; sm_60 (P100) takes float64 DGEMM with one centered block. Falsifier: on P100 the fp32 3-limb path beats DGEMM (predicted 3.1 vs 4.7), or on Ada the fp16 Karatsuba path reaches over half of the int8 path's rate (predicted 1/4).
5. Keep FLINT nmod_mat_rref on the CPU for matrices up to a measured crossover (guess n about 256-512, unmeasured); use the GPU for trailing GEMM updates above it. Linac's 0.23 s for 2000x2000 on a laptop RTX 4070 is the CUDA-core reference. Falsifier: the in-repo GPU PLUQ with int8 trailing updates beats FLINT at n=512 end to end.
6. Use a Crout or left-looking base case below n about 200 in any in-repo PLUQ (DPS15: 2.14x and 3.15x). Falsifier: microbenchmark gain under 1.5x.
7. Replace float64 np.mod by multiply-floor reduction (BGLM26 exactness x <= 2^(t-2) p) or a compile-time-constant reduction; inference, no benchmark here. Falsifier: a 2048x1024 microbenchmark within 10% of np.mod.
8. Probe tensor-core exactness on Ada only if the fp16 path is adopted (max-limb patterns at K = 1,040 positional or 1,521 free weight, 2,118 plain). Falsifier: any mismatch. Not recommended: CRT/Ozaki II (5-6 GEMMs), fp8/int4 (3.5 to 7 int8-equivalents at the Toom form, minimum not searched), CPU fp32 Karatsuba (1.5 DGEMM).

## 6. Evidence classes and gaps
Paper and vendor statements: sections 1, 3 (quotes removed by the parent). Derived (REPL arithmetic, not run on hardware): sections 0, 2, 3 cells marked, tile times (fp64 27.7 ms on the laptop GPU). Verified in the REPL by exhaustive enumeration over all 32,009 residues and a BigInt reference: the base-128 ceil-digit split (limb ranges), the radius-105 cover, and the Karatsuba composition with its extreme-limb case; int8 IMMA exactness itself rests on integer arithmetic and was not run on hardware. Novelty: the Karatsuba channel with a free tuple per residue class is the "form of rank 2l-1" of Mazumder26, which cites Kouya26 (section 4.3) for a multiple-precision INT8 scheme that already takes it at two limbs with balanced digits (m <= 16191, CPU). The extension to redundant digits at p = 32009 and its use in GEMM or PLUQ was not found in the text read (Mazumder26 and Kouya26 PDFs grepped, not read in full). 2026 papers post-date my training data and were read through arXiv and OpenAlex records and PDFs. Not measured: any GPU throughput, utilization or tensor-core exactness on Ada, Turing or Pascal; each needs one a5-run GPU test under a workstation lease.

## 7. Unopened (no weight)
Ozaki, Ogita, Oishi, Numer. Algorithms 59 (2012), doi 10.1007/s11075-011-9478-1 (Springer redirect, no OpenAlex abstract; known only through OOY24); Mukunoki, Ozaki, Ogita, Imamura, ISC 2020, doi 10.1007/978-3-030-50743-5_12 (PMC and Springer blocked); Dumas, Gautier, Pernet, Euro-Par 2014, doi 10.1007/978-3-319-09873-9_42; Dumas, Pernet, Sultan, J. Symb. Comput. 2017, doi 10.1016/j.jsc.2016.11.011; Zamarashkin and Zheltkov GPU block Lanczos over prime fields (2017, 2018; titles only); Jhurani and Mullowney, J. Parallel Distrib. Comput. 2015, doi 10.1016/j.jpdc.2014.09.003; K3-surface GPU paper arXiv 2502.12428 (cites BGLM23; summary has no GPU linear algebra detail); Bae et al., Fast Homomorphic Linear Algebra with BLAS, J. Cryptology 2026, doi 10.1007/s00145-026-09580-x (no abstract). Dumas, Gautier, Pernet, LinBox founding scope allocation, parallel building blocks, and separate compilation, Lecture Notes in Computer Science 2010, doi 10.1007/978-3-642-15582-6_16 (no abstract).
