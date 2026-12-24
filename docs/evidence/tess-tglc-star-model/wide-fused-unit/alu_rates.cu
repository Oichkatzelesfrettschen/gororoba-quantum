/* SPDX-License-Identifier: MIT */
/* Peak issue rate of each SIMT ALU class: every thread runs CHAINS independent dependency chains in registers, so the
 * scheduler can issue one chain while the others wait on latency. Prints one JSON object a line. */
#include <cuda_bf16.h>
#include <cuda_fp16.h>
#include <cuda_runtime.h>

#include <algorithm>
#include <cstdio>
#include <cstring>
#include <vector>

#define CHAINS 8
#define THREADS 256

#define KERNEL(NAME, T, INIT, STEP, FOLD)                                                            \
    __global__ void NAME(float *out, T b, T c, long long iters) {                                    \
        T a[CHAINS];                                                                                 \
        _Pragma("unroll") for (int i = 0; i < CHAINS; i++) a[i] = INIT;                              \
        for (long long n = 0; n < iters; n++) {                                                      \
            _Pragma("unroll") for (int i = 0; i < CHAINS; i++) a[i] = STEP;                          \
        }                                                                                            \
        float s = 0.0f;                                                                              \
        _Pragma("unroll") for (int i = 0; i < CHAINS; i++) s += FOLD;                                \
        out[blockIdx.x * blockDim.x + threadIdx.x] = s;                                              \
    }

KERNEL(k_fp32, float, 1e-3f * (threadIdx.x + i), fmaf(a[i], b, c), a[i])

/* FP32 with both operands in registers: an FFMA that reads the constant bank is compared with one that does not. The
 * launch width is a runtime value, so adding (blockDim.x - THREADS), which is zero, keeps ptxas from folding c back. */
__global__ void k_fp32r(float *out, float b, float c, long long iters) {
    float br, cr, a[CHAINS];
    br = b + (float)(int)(blockDim.x - THREADS);
    cr = c + (float)(int)(blockDim.x - THREADS);
#pragma unroll
    for (int i = 0; i < CHAINS; i++) a[i] = 1e-3f * (threadIdx.x + i);
    /* Four schedulers issue one warp instruction a clock and 128 lanes take an FFMA in each slot, so the loop
     * control's slots come out of the FFMA rate; an eightfold unroll spreads them over 64 FFMAs a chain set. */
#pragma unroll 8
    for (long long n = 0; n < iters; n++) {
#pragma unroll
        for (int i = 0; i < CHAINS; i++) a[i] = fmaf(a[i], br, cr);
    }
    float s = 0.0f;
#pragma unroll
    for (int i = 0; i < CHAINS; i++) s += a[i];
    out[blockIdx.x * blockDim.x + threadIdx.x] = s;
}
KERNEL(k_fp64, double, 1e-3 * (threadIdx.x + i), fma(a[i], b, c), (float)a[i])
KERNEL(k_fp16x2, __half2, __float2half2_rn(1e-3f * (threadIdx.x + i)), __hfma2(a[i], b, c), __low2float(a[i]))
KERNEL(k_bf16x2, __nv_bfloat162, __float2bfloat162_rn(1e-3f * (threadIdx.x + i)), __hfma2(a[i], b, c),
       __low2float(a[i]))
KERNEL(k_int32, int, (int)threadIdx.x + i, a[i] * b + c, (float)a[i])
KERNEL(k_sfu_sin, float, 1e-3f * (threadIdx.x + i), __sinf(a[i]) * b + c, a[i])

struct Op {
    const char *name;
    double ops_per_step; /* arithmetic operations of one chain step (an FMA counts two) */
    const char *unit;
};

template <typename T, typename K>
static double seconds(K kernel, int blocks, float *out, T b, T c, long long iters) {
    cudaEvent_t e0, e1;
    cudaEventCreate(&e0);
    cudaEventCreate(&e1);
    cudaEventRecord(e0);
    kernel<<<blocks, THREADS>>>(out, b, c, iters);
    cudaEventRecord(e1);
    cudaEventSynchronize(e1);
    float ms = 0.0f;
    cudaEventElapsedTime(&ms, e0, e1);
    cudaEventDestroy(e0);
    cudaEventDestroy(e1);
    return ms * 1e-3;
}

template <typename T, typename K>
static void measure(const Op &op, K kernel, int blocks, float *out, T b, T c, double target_s, int runs) {
    long long iters = 1 << 10;
    seconds(kernel, blocks, out, b, c, iters); /* warm-up and clock ramp */
    double t = seconds(kernel, blocks, out, b, c, iters);
    while (t < 0.02) {
        iters *= 4;
        t = seconds(kernel, blocks, out, b, c, iters);
    }
    iters = (long long)(iters * target_s / t);
    std::vector<double> s;
    for (int r = 0; r < runs; r++) s.push_back(seconds(kernel, blocks, out, b, c, iters));
    std::sort(s.begin(), s.end());
    double work = (double)blocks * THREADS * CHAINS * (double)iters * op.ops_per_step;
    printf("{\"op\": \"%s\", \"unit\": \"%s\", \"per_s_median\": %.6e, \"per_s_min\": %.6e, \"per_s_max\": %.6e, "
           "\"seconds_median\": %.6f, \"iters\": %lld, \"blocks\": %d, \"threads\": %d, \"chains\": %d, \"runs\": %d}\n",
           op.name, op.unit, work / s[runs / 2], work / s[runs - 1], work / s[0], s[runs / 2], iters, blocks, THREADS,
           CHAINS, runs);
    fflush(stdout);
}

int main(int argc, char **argv) {
    double target_s = argc > 1 ? atof(argv[1]) : 0.25;
    int runs = argc > 2 ? atoi(argv[2]) : 5;
    const char *only = argc > 3 ? argv[3] : "all"; /* one class a process lets the caller sample its clock */
    cudaDeviceProp p;
    cudaGetDeviceProperties(&p, 0);
    int blocks = p.multiProcessorCount * (p.maxThreadsPerMultiProcessor / THREADS) * 4;
    float *out;
    cudaMalloc(&out, sizeof(float) * blocks * THREADS);
    /* Raise the SM clock from idle before the first timed class: about one second of FP32 chains. */
    for (double spun = 0.0; spun < 1.0;) spun += seconds(k_fp32, blocks, out, 0.9999f, 1e-6f, 1LL << 16);
    printf("{\"device\": \"%s\", \"sms\": %d, \"blocks\": %d}\n", p.name, p.multiProcessorCount, blocks);
    auto want = [&](const char *name) { return !strcmp(only, "all") || !strcmp(only, name); };
    if (want("fp32_fma")) measure(Op{"fp32_fma", 2.0, "flop"}, k_fp32, blocks, out, 0.9999f, 1e-6f, target_s, runs);
    if (want("fp32_fma_reg")) measure(Op{"fp32_fma_reg", 2.0, "flop"}, k_fp32r, blocks, out, 0.9999f, 1e-6f, target_s, runs);
    if (want("fp64_fma")) measure(Op{"fp64_fma", 2.0, "flop"}, k_fp64, blocks, out, 0.9999, 1e-9, target_s, runs);
    if (want("fp16x2_fma"))
        measure(Op{"fp16x2_fma", 4.0, "flop"}, k_fp16x2, blocks, out, __float2half2_rn(0.999f),
                __float2half2_rn(1e-4f), target_s, runs);
    if (want("bf16x2_fma"))
        measure(Op{"bf16x2_fma", 4.0, "flop"}, k_bf16x2, blocks, out, __float2bfloat162_rn(0.999f),
                __float2bfloat162_rn(1e-4f), target_s, runs);
    if (want("int32_imad")) measure(Op{"int32_imad", 1.0, "multiply-add"}, k_int32, blocks, out, 3, 7, target_s, runs);
    if (want("sfu_sin")) measure(Op{"sfu_sin", 1.0, "sine"}, k_sfu_sin, blocks, out, 0.999f, 1e-4f, target_s, runs);
    cudaError_t err = cudaGetLastError();
    cudaFree(out);
    if (err != cudaSuccess) {
        fprintf(stderr, "%s\n", cudaGetErrorString(err));
        return 1;
    }
    return 0;
}
