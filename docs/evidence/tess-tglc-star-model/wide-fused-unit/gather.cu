// Fused bin-sum gather of the cross-sector scorer: the raw robust score of each member (one thread) at TS rigid shifts
// (one block row), summing the stacked (u, w) images over the member's covered bins. A bin off the strip carries the
// pad index and reads nothing; a covered bin lies at least STRIP_MARGIN px inside, so a shift stays on its row and bin.
// In lattice-key order adjacent members' tracks differ by at most LATTICE_STEP_PX at every bin, so a warp's reads fall
// on nearby pixels.
#include <cuda_runtime.h>
#include <math.h>
#define TS 32
extern "C" __global__ void gather_scores(const float2* __restrict__ uw, int pad, const int* __restrict__ base,
    int M, int nb, const int* __restrict__ off, int S, float min_cover, float rsk, float* __restrict__ X)
{
    int m = blockIdx.x * blockDim.x + threadIdx.x;
    int j0 = blockIdx.y * TS;
    __shared__ int so[TS];
    if (threadIdx.x < TS) so[threadIdx.x] = (j0 + threadIdx.x < S) ? off[j0 + threadIdx.x] : 0;
    __syncthreads();
    if (m >= M) return;
    float su[TS], sw[TS], cn[TS];
    #pragma unroll
    for (int t = 0; t < TS; ++t) { su[t] = 0.f; sw[t] = 0.f; cn[t] = 0.f; }
    for (int b = 0; b < nb; ++b) {
        int bi = base[(size_t)b * M + m];
        if (bi == pad) continue;
        #pragma unroll
        for (int t = 0; t < TS; ++t) {
            float2 v = __ldg(uw + bi + so[t]);
            su[t] += v.x; sw[t] += v.y; cn[t] += (v.y > 0.f) ? 1.f : 0.f;
        }
    }
    #pragma unroll
    for (int t = 0; t < TS; ++t) {
        int j = j0 + t;
        if (j < S) {
            bool ok = (cn[t] >= min_cover) && (sw[t] > 0.f);
            X[(size_t)m * S + j] = ok ? su[t] * rsk * rsqrtf(sw[t]) : __int_as_float(0x7fc00000);
        }
    }
}
extern "C" int launch_gather(const void* uw, int pad, const void* base, int M, int nb, const void* off, int S,
    float min_cover, float rsk, void* X)
{
    dim3 block(128), grid((M + 127) / 128, (S + TS - 1) / TS);
    gather_scores<<<grid, block>>>((const float2*)uw, pad, (const int*)base, M, nb, (const int*)off, S, min_cover, rsk,
        (float*)X);
    return (int)cudaGetLastError();
}
