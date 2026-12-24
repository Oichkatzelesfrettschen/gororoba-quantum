// TorchTracker in two passes: the universal-variable Kepler solution at the interpolation nodes (one thread a member and
// node), then the cubic Lagrange interpolation to the bins, the TESS offset and the TAN plus SIP map (one thread a member
// and bin). Admission mode reduces each member's largest pixel distance from the reference track instead of writing it.
// The convergence flag tests each finite node, where TorchTracker tests the batch maximum, which a NaN node turns NaN;
// a non-finite state gives NaN pixels and a rejected admission in both.
#include <cuda_runtime.h>
#define MAXT 32
struct Geo { double t[3], e[3], n[3], cdi[4], off[2], gm; int nt, iters; int ti[MAXT], tj[MAXT]; double ta[MAXT], tb[MAXT]; };
__constant__ Geo cg;

__device__ void stumpff(double z, double* c, double* s)
{
    double cc = 0.0, ss = 0.0, tc = 0.5, ts = 1.0 / 6.0;
    // The unrolled loop folds each reciprocal denominator to a constant, so the series runs without FP64 division.
#pragma unroll
    for (int k = 0; k < 8; ++k) {
        cc += tc; ss += ts;
        tc = -tc * z * (1.0 / ((2 * k + 3) * (2 * k + 4)));
        ts = -ts * z * (1.0 / ((2 * k + 4) * (2 * k + 5)));
    }
    *c = cc; *s = ss;
}

extern "C" __global__ void kepler_nodes(const double* __restrict__ r0, const double* __restrict__ v0, int M,
    const double* __restrict__ dt, int nn, double* __restrict__ body, int* __restrict__ bad)
{
    long long k = (long long)blockIdx.x * blockDim.x + threadIdx.x;
    if (k >= (long long)M * nn) return;
    int m = (int)(k / nn), j = (int)(k % nn);
    double rx = r0[3 * m], ry = r0[3 * m + 1], rz = r0[3 * m + 2];
    double vx = v0[3 * m], vy = v0[3 * m + 1], vz = v0[3 * m + 2];
    double sm = sqrt(cg.gm);
    double r0n = sqrt(rx * rx + ry * ry + rz * rz);
    double alpha = 2.0 / r0n - (vx * vx + vy * vy + vz * vz) / cg.gm;
    double sigma = (rx * vx + ry * vy + rz * vz) / sm;
    double target = sm * dt[j];
    double chi = target / r0n, z, c, s, f;
    for (int it = 0; it < 6; ++it) {
        z = alpha * chi * chi;
        stumpff(z, &c, &s);
        f = sigma * chi * chi * c + (1.0 - alpha * r0n) * chi * chi * chi * s + r0n * chi - target;
        double slope = sigma * chi * (1.0 - z * s) + (1.0 - alpha * r0n) * chi * chi * c + r0n;
        chi = chi - f / slope;
    }
    z = alpha * chi * chi;
    stumpff(z, &c, &s);
    f = sigma * chi * chi * c + (1.0 - alpha * r0n) * chi * chi * chi * s + r0n * chi - target;
    if (fabs(z) > 4.0 || fabs(f) > 1e-9) atomicOr(bad, 1);
    double a = 1.0 - chi * chi * c / r0n, b = dt[j] - chi * chi * chi * s / sm;
    body[3 * k] = a * rx + b * vx;
    body[3 * k + 1] = a * ry + b * vy;
    body[3 * k + 2] = a * rz + b * vz;
}

__device__ void to_pixel(double px, double py, double pz, double* x, double* y)
{
    double pt = px * cg.t[0] + py * cg.t[1] + pz * cg.t[2];
    const double deg = 57.29577951308232;
    double xi = (px * cg.e[0] + py * cg.e[1] + pz * cg.e[2]) / pt * deg;
    double eta = (px * cg.n[0] + py * cg.n[1] + pz * cg.n[2]) / pt * deg;
    double U = cg.cdi[0] * xi + cg.cdi[1] * eta, V = cg.cdi[2] * xi + cg.cdi[3] * eta;
    double u = U, v = V;
    for (int it = 0; it < cg.iters; ++it) {
        double up[8], vp[8];
        up[0] = 1.0; vp[0] = 1.0;
        for (int q = 1; q < 8; ++q) { up[q] = up[q - 1] * u; vp[q] = vp[q - 1] * v; }
        double du = 0.0, dv = 0.0;
        for (int q = 0; q < cg.nt; ++q) { double w = up[cg.ti[q]] * vp[cg.tj[q]]; du += cg.ta[q] * w; dv += cg.tb[q] * w; }
        u = U - du; v = V - dv;
    }
    *x = u + cg.off[0];
    *y = v + cg.off[1];
}

extern "C" __global__ void interp_project(const double* __restrict__ body, int M, int nn, int nb,
    const int* __restrict__ index, const double* __restrict__ weight, const double* __restrict__ tess,
    const double* __restrict__ ref, double* __restrict__ xy, unsigned long long* __restrict__ worst)
{
    long long k = (long long)blockIdx.x * blockDim.x + threadIdx.x;
    if (k >= (long long)M * nb) return;
    int m = (int)(k / nb), b = (int)(k % nb);
    const double* bm = body + (size_t)m * nn * 3;
    double p[3];
    for (int d = 0; d < 3; ++d) {
        double acc = weight[b] * bm[3 * index[b] + d];
        for (int q = 1; q < 4; ++q) acc = acc + weight[q * nb + b] * bm[3 * index[q * nb + b] + d];
        p[d] = acc - tess[3 * b + d];
    }
    double x, y;
    to_pixel(p[0], p[1], p[2], &x, &y);
    if (worst) {
        double dx = x - ref[2 * b], dy = y - ref[2 * b + 1];
        double r = sqrt(dx * dx + dy * dy);
        if (!(r == r)) r = 1e300;
        atomicMax(worst + m, (unsigned long long)__double_as_longlong(r));
    } else {
        xy[2 * k] = x;
        xy[2 * k + 1] = y;
    }
}

extern "C" int set_geo(const double* t, const double* e, const double* n, const double* cdi, const double* off, double gm,
    int nt, const int* ti, const int* tj, const double* ta, const double* tb, int iters)
{
    Geo h;
    for (int q = 0; q < 3; ++q) { h.t[q] = t[q]; h.e[q] = e[q]; h.n[q] = n[q]; }
    for (int q = 0; q < 4; ++q) h.cdi[q] = cdi[q];
    h.off[0] = off[0]; h.off[1] = off[1]; h.gm = gm;
    if (nt < 0 || nt > MAXT) return -1;
    h.nt = nt; h.iters = iters;
    for (int q = 0; q < nt; ++q) { if (ti[q] < 0 || ti[q] > 7 || tj[q] < 0 || tj[q] > 7) return -2; h.ti[q] = ti[q]; h.tj[q] = tj[q]; h.ta[q] = ta[q]; h.tb[q] = tb[q]; }
    return (int)cudaMemcpyToSymbol(cg, &h, sizeof(Geo));
}

extern "C" int launch_geometry(const void* r0, const void* v0, int M, const void* dt, int nn, void* body, void* bad,
    int nb, const void* index, const void* weight, const void* tess, const void* ref, void* xy, void* worst)
{
    long long a = (long long)M * nn, b = (long long)M * nb;
    kepler_nodes<<<(unsigned)((a + 255) / 256), 256>>>((const double*)r0, (const double*)v0, M, (const double*)dt, nn,
        (double*)body, (int*)bad);
    interp_project<<<(unsigned)((b + 255) / 256), 256>>>((const double*)body, M, nn, nb, (const int*)index,
        (const double*)weight, (const double*)tess, (const double*)ref, (double*)xy, (unsigned long long*)worst);
    return (int)cudaGetLastError();
}

// Single-precision pass of the same two kernels. A member whose float32 Kepler residual exceeds its tolerance, whose
// coordinate lies within the guard of a half-integer, or whose largest distance lies within the guard of the admission
// radius is flagged, and the caller reruns it through the float64 kernels.
struct Geof { float t[3], e[3], n[3], cdi[4], off[2], gm, sm; int nt, iters; int ti[MAXT], tj[MAXT]; float ta[MAXT], tb[MAXT]; };
__constant__ Geof cf;

__device__ void stumpff_f(float z, float* c, float* s)
{
    float cc = 0.0f, ss = 0.0f, tc = 0.5f, ts = 1.0f / 6.0f;
#pragma unroll
    for (int k = 0; k < 8; ++k) {
        cc += tc; ss += ts;
        tc = -tc * z * (1.0f / ((2 * k + 3) * (2 * k + 4)));
        ts = -ts * z * (1.0f / ((2 * k + 4) * (2 * k + 5)));
    }
    *c = cc; *s = ss;
}

extern "C" __global__ void kepler_nodes_f(const double* __restrict__ r0, const double* __restrict__ v0, int M,
    const double* __restrict__ dt, int nn, float* __restrict__ body, int* __restrict__ flag)
{
    long long k = (long long)blockIdx.x * blockDim.x + threadIdx.x;
    if (k >= (long long)M * nn) return;
    int m = (int)(k / nn), j = (int)(k % nn);
    float rx = (float)r0[3 * m], ry = (float)r0[3 * m + 1], rz = (float)r0[3 * m + 2];
    float vx = (float)v0[3 * m], vy = (float)v0[3 * m + 1], vz = (float)v0[3 * m + 2];
    float t = (float)dt[j];
    float r0n = sqrtf(rx * rx + ry * ry + rz * rz);
    float alpha = 2.0f / r0n - (vx * vx + vy * vy + vz * vz) / cf.gm;
    float sigma = (rx * vx + ry * vy + rz * vz) / cf.sm;
    float target = cf.sm * t;
    float chi = target / r0n, z, c, s, f;
    for (int it = 0; it < 6; ++it) {
        z = alpha * chi * chi;
        stumpff_f(z, &c, &s);
        f = sigma * chi * chi * c + (1.0f - alpha * r0n) * chi * chi * chi * s + r0n * chi - target;
        float slope = sigma * chi * (1.0f - z * s) + (1.0f - alpha * r0n) * chi * chi * c + r0n;
        chi = chi - f / slope;
    }
    z = alpha * chi * chi;
    stumpff_f(z, &c, &s);
    f = sigma * chi * chi * c + (1.0f - alpha * r0n) * chi * chi * chi * s + r0n * chi - target;
    if (!(fabsf(z) <= 4.0f) || !(fabsf(f) <= 1e-5f * (fabsf(target) + r0n * fabsf(chi)))) atomicOr(flag + m, 1);
    float a = 1.0f - chi * chi * c / r0n, b = t - chi * chi * chi * s / cf.sm;
    body[3 * k] = a * rx + b * vx;
    body[3 * k + 1] = a * ry + b * vy;
    body[3 * k + 2] = a * rz + b * vz;
}

__device__ void to_pixel_f(float px, float py, float pz, float* x, float* y)
{
    float pt = px * cf.t[0] + py * cf.t[1] + pz * cf.t[2];
    const float deg = 57.29577951308232f;
    float w = deg / pt;
    float xi = (px * cf.e[0] + py * cf.e[1] + pz * cf.e[2]) * w;
    float eta = (px * cf.n[0] + py * cf.n[1] + pz * cf.n[2]) * w;
    float U = cf.cdi[0] * xi + cf.cdi[1] * eta, V = cf.cdi[2] * xi + cf.cdi[3] * eta;
    float u = U, v = V;
    for (int it = 0; it < cf.iters; ++it) {
        float up[8], vp[8];
        up[0] = 1.0f; vp[0] = 1.0f;
        for (int q = 1; q < 8; ++q) { up[q] = up[q - 1] * u; vp[q] = vp[q - 1] * v; }
        float du = 0.0f, dv = 0.0f;
        for (int q = 0; q < cf.nt; ++q) { float ww = up[cf.ti[q]] * vp[cf.tj[q]]; du += cf.ta[q] * ww; dv += cf.tb[q] * ww; }
        u = U - du; v = V - dv;
    }
    *x = u + cf.off[0];
    *y = v + cf.off[1];
}

__device__ bool near_half(float x, float g)
{
    return !(fabsf(fabsf(x - floorf(x)) - 0.5f) >= g);
}

extern "C" __global__ void interp_project_f(const float* __restrict__ body, int M, int nn, int nb,
    const int* __restrict__ index, const float* __restrict__ weight, const float* __restrict__ tess,
    const float* __restrict__ ref, float guard, double* __restrict__ xy, unsigned int* __restrict__ worst,
    int* __restrict__ flag)
{
    long long k = (long long)blockIdx.x * blockDim.x + threadIdx.x;
    if (k >= (long long)M * nb) return;
    int m = (int)(k / nb), b = (int)(k % nb);
    const float* bm = body + (size_t)m * nn * 3;
    float p[3];
    for (int d = 0; d < 3; ++d) {
        float acc = weight[b] * bm[3 * index[b] + d];
        for (int q = 1; q < 4; ++q) acc = acc + weight[q * nb + b] * bm[3 * index[q * nb + b] + d];
        p[d] = acc - tess[3 * b + d];
    }
    float x, y;
    to_pixel_f(p[0], p[1], p[2], &x, &y);
    // The float32 spacing at |x| is at most |x| 2^-23, which stays under a quarter of the guard below guard 2^21 px.
    const bool coarse = !(fabsf(x) < guard * 2097152.0f) || !(fabsf(y) < guard * 2097152.0f);
    if (worst) {
        float dx = x - ref[2 * b], dy = y - ref[2 * b + 1];
        float r = sqrtf(dx * dx + dy * dy);
        // A non-finite float32 distance (a vanishing depth, a SIP or square overflow), or a coordinate past the
        // guard's spacing bound, says nothing about the float64 one, so the member reruns in float64.
        if (!isfinite(r) || coarse) {
            atomicOr(flag + m, 1);
            r = 3.0e38f;
        }
        atomicMax(worst + m, __float_as_uint(r));
    } else {
        xy[2 * k] = x;
        xy[2 * k + 1] = y;
        if (coarse || near_half(x, guard) || near_half(y, guard))
            atomicOr(flag + m, 1);
    }
}

extern "C" int set_geo_f(const double* t, const double* e, const double* n, const double* cdi, const double* off,
    double gm, int nt, const int* ti, const int* tj, const double* ta, const double* tb, int iters)
{
    Geof h;
    for (int q = 0; q < 3; ++q) { h.t[q] = (float)t[q]; h.e[q] = (float)e[q]; h.n[q] = (float)n[q]; }
    for (int q = 0; q < 4; ++q) h.cdi[q] = (float)cdi[q];
    h.off[0] = (float)off[0]; h.off[1] = (float)off[1]; h.gm = (float)gm; h.sm = (float)sqrt(gm);
    if (nt < 0 || nt > MAXT) return -1;
    h.nt = nt; h.iters = iters;
    for (int q = 0; q < nt; ++q) { if (ti[q] < 0 || ti[q] > 7 || tj[q] < 0 || tj[q] > 7) return -2; h.ti[q] = ti[q]; h.tj[q] = tj[q]; h.ta[q] = (float)ta[q]; h.tb[q] = (float)tb[q]; }
    return (int)cudaMemcpyToSymbol(cf, &h, sizeof(Geof));
}

extern "C" int launch_geometry_f(const void* r0, const void* v0, int M, const void* dt, int nn, void* body, void* flag,
    int nb, const void* index, const void* weight, const void* tess, const void* ref, float guard, void* xy, void* worst)
{
    long long a = (long long)M * nn, b = (long long)M * nb;
    kepler_nodes_f<<<(unsigned)((a + 255) / 256), 256>>>((const double*)r0, (const double*)v0, M, (const double*)dt, nn,
        (float*)body, (int*)flag);
    interp_project_f<<<(unsigned)((b + 255) / 256), 256>>>((const float*)body, M, nn, nb, (const int*)index,
        (const float*)weight, (const float*)tess, (const float*)ref, guard, (double*)xy, (unsigned int*)worst, (int*)flag);
    return (int)cudaGetLastError();
}
