// Sky-to-pixel map of TorchTracker in one pass: path vectors (members x bins x 3) to cutout pixels (members x bins x 2).
// The gnomonic coordinates are ratios of dot products with the tangent-point basis (t, e, n), which equal the
// trigonometric TAN formulas; the SIP inverse runs the same fixed-point iteration from power tables.
#include <cuda_runtime.h>
#define MAXT 32
struct Proj { double t[3], e[3], n[3], cdi[4], off[2]; int nt, iters; int ti[MAXT], tj[MAXT]; double ta[MAXT], tb[MAXT]; };
__constant__ Proj cp;
extern "C" __global__ void project(const double* __restrict__ path, long long count, double* __restrict__ xy)
{
    long long k = (long long)blockIdx.x * blockDim.x + threadIdx.x;
    if (k >= count) return;
    double px = path[3 * k], py = path[3 * k + 1], pz = path[3 * k + 2];
    double pt = px * cp.t[0] + py * cp.t[1] + pz * cp.t[2];
    const double deg = 57.29577951308232;
    double xi = (px * cp.e[0] + py * cp.e[1] + pz * cp.e[2]) / pt * deg;
    double eta = (px * cp.n[0] + py * cp.n[1] + pz * cp.n[2]) / pt * deg;
    double U = cp.cdi[0] * xi + cp.cdi[1] * eta, V = cp.cdi[2] * xi + cp.cdi[3] * eta;
    double u = U, v = V;
    for (int it = 0; it < cp.iters; ++it) {
        double up[8], vp[8];
        up[0] = 1.0; vp[0] = 1.0;
        for (int q = 1; q < 8; ++q) { up[q] = up[q - 1] * u; vp[q] = vp[q - 1] * v; }
        double du = 0.0, dv = 0.0;
        for (int q = 0; q < cp.nt; ++q) { double w = up[cp.ti[q]] * vp[cp.tj[q]]; du += cp.ta[q] * w; dv += cp.tb[q] * w; }
        u = U - du; v = V - dv;
    }
    xy[2 * k] = u + cp.off[0];
    xy[2 * k + 1] = v + cp.off[1];
}
extern "C" int set_proj(const double* t, const double* e, const double* n, const double* cdi, const double* off, int nt,
    const int* ti, const int* tj, const double* ta, const double* tb, int iters)
{
    Proj h;
    for (int q = 0; q < 3; ++q) { h.t[q] = t[q]; h.e[q] = e[q]; h.n[q] = n[q]; }
    for (int q = 0; q < 4; ++q) h.cdi[q] = cdi[q];
    h.off[0] = off[0]; h.off[1] = off[1];
    if (nt < 0 || nt > MAXT) return -1;
    h.nt = nt; h.iters = iters;
    for (int q = 0; q < nt; ++q) { if (ti[q] < 0 || ti[q] > 7 || tj[q] < 0 || tj[q] > 7) return -2; h.ti[q] = ti[q]; h.tj[q] = tj[q]; h.ta[q] = ta[q]; h.tb[q] = tb[q]; }
    return (int)cudaMemcpyToSymbol(cp, &h, sizeof(Proj));
}
extern "C" int launch_project(const void* path, long long count, void* xy)
{
    project<<<(unsigned)((count + 255) / 256), 256>>>((const double*)path, count, (double*)xy);
    return (int)cudaGetLastError();
}
