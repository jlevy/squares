/*
 * Clean-room exact __int128 whole-board branch-and-bound decider for D4 rectangle measures.
 *
 * Written blind in Commit 2 before downloading or reading SquarePacking-LowerBounds.zip.
 * Uses zero floating-point polygon clipping: every intersection point is computed in exact
 * signed __int128 arithmetic, rounded inward on the octagon edge, and explicitly verified
 * against all 4 rectangle inequalities and all 8 octagon half-planes before contributing
 * to the exact integer convex hull area.
 *
 * Units:
 *   coordinates: integer lattice at scale S = 2^30
 *   densities:   floor(density * 2^32)
 *   masses:      floor(mass * 2^48), target threshold = 2^48
 *   proposal z:  integer at scale Z = 2^24
 */

#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef __int128 i128;
typedef unsigned __int128 u128;

#define TARGET_MASS ((uint64_t)1ULL << 48)
#define Z_SCALE ((int64_t)1LL << 24)
#define MAX_DEPTH 68

typedef struct {
    int64_t rx0_in, ry0_in, rx1_in, ry1_in;
    int64_t rx0_out, ry0_out, rx1_out, ry1_out;
    uint64_t dens_int;   /* floor(density * 2^32) */
    uint64_t mass_int;   /* floor(mass * 2^48) */
} Rect;

typedef struct {
    int64_t vx[8], vy[8];      /* exact inner CCW octagon vertices (scale 2^30) */
    int64_t nx[8], ny[8];      /* inward edge normals */
    i128 rhs[8];               /* nx[k]*vx[k] + ny[k]*vy[k] */
    int64_t min_x, max_x, min_y, max_y;
} Octagon;

typedef struct {
    int64_t x, y;
} Pt;

static inline i128 div_floor128(i128 num, i128 den) {
    if (den < 0) {
        num = -num;
        den = -den;
    }
    i128 q = num / den;
    i128 r = num % den;
    if (r < 0) q -= 1;
    return q;
}

static inline i128 div_ceil128(i128 num, i128 den) {
    if (den < 0) {
        num = -num;
        den = -den;
    }
    i128 q = num / den;
    i128 r = num % den;
    if (r > 0) q += 1;
    return q;
}

static inline uint64_t isqrt_u64(uint64_t n) {
    if (n == 0) return 0;
    uint64_t r = (uint64_t)sqrt((double)n);
    while ((u128)(r + 1) * (u128)(r + 1) <= (u128)n) r++;
    while ((u128)r * (u128)r > (u128)n) r--;
    return r;
}

static inline int pt_in_oct(const Octagon *oct, int64_t px, int64_t py) {
    for (int k = 0; k < 8; k++) {
        i128 val = (i128)oct->nx[k] * (i128)px + (i128)oct->ny[k] * (i128)py;
        if (val < oct->rhs[k]) return 0;
    }
    return 1;
}

static inline int rect_full_in_oct(const Octagon *oct, const Rect *r, int64_t cx, int64_t cy) {
    int64_t x0 = r->rx0_out - cx;
    int64_t x1 = r->rx1_out - cx;
    int64_t y0 = r->ry0_out - cy;
    int64_t y1 = r->ry1_out - cy;
    if (x0 < oct->min_x || x1 > oct->max_x || y0 < oct->min_y || y1 > oct->max_y) return 0;
    return pt_in_oct(oct, x0, y0) && pt_in_oct(oct, x1, y0) &&
           pt_in_oct(oct, x1, y1) && pt_in_oct(oct, x0, y1);
}

static inline i128 cross_pt(Pt a, Pt b, Pt c) {
    return (i128)(b.x - a.x) * (i128)(c.y - a.y) - (i128)(b.y - a.y) * (i128)(c.x - a.x);
}

static int cmp_pt(const void *pa, const void *pb) {
    const Pt *a = (const Pt *)pa;
    const Pt *b = (const Pt *)pb;
    if (a->x < b->x) return -1;
    if (a->x > b->x) return 1;
    if (a->y < b->y) return -1;
    if (a->y > b->y) return 1;
    return 0;
}

/* Certified integer lower bound on mass of R_in cap (Q_in + (cx, cy)), in units of 2^-48. */
static uint64_t rect_oct_mass_lb(const Octagon *oct, const Rect *r, int64_t cx, int64_t cy) {
    if (r->rx0_in >= r->rx1_in || r->ry0_in >= r->ry1_in) return 0;
    int64_t ax0 = r->rx0_in - cx;
    int64_t ax1 = r->rx1_in - cx;
    int64_t ay0 = r->ry0_in - cy;
    int64_t ay1 = r->ry1_in - cy;
    if (ax1 <= oct->min_x || ax0 >= oct->max_x || ay1 <= oct->min_y || ay0 >= oct->max_y) {
        return 0;
    }

    Pt pts[48];
    int m = 0;

    /* 1. Rectangle corners inside octagon */
    if (pt_in_oct(oct, ax0, ay0)) pts[m++] = (Pt){ax0, ay0};
    if (pt_in_oct(oct, ax1, ay0)) pts[m++] = (Pt){ax1, ay0};
    if (pt_in_oct(oct, ax1, ay1)) pts[m++] = (Pt){ax1, ay1};
    if (pt_in_oct(oct, ax0, ay1)) pts[m++] = (Pt){ax0, ay1};

    /* 2. Octagon vertices inside rectangle */
    for (int k = 0; k < 8; k++) {
        int64_t qx = oct->vx[k], qy = oct->vy[k];
        if (ax0 <= qx && qx <= ax1 && ay0 <= qy && qy <= ay1) {
            pts[m++] = (Pt){qx, qy};
        }
    }

    /* 3. Exact __int128 intersections of octagon edges with the 4 rectangle lines */
    int64_t xlines[2] = {ax0, ax1};
    int64_t ylines[2] = {ay0, ay1};
    for (int k = 0; k < 8; k++) {
        int kn = (k + 1) & 7;
        int64_t Ax = oct->vx[k], Ay = oct->vy[k];
        int64_t Bx = oct->vx[kn], By = oct->vy[kn];
        int64_t dx = Bx - Ax;
        int64_t dy = By - Ay;

        if (dx != 0 && oct->ny[k] != 0) {
            for (int li = 0; li < 2; li++) {
                int64_t xl = xlines[li];
                if ((Ax < xl && xl < Bx) || (Bx < xl && xl < Ax)) {
                    i128 num = (i128)dy * (i128)(xl - Ax);
                    i128 y_off = (oct->ny[k] > 0) ? div_ceil128(num, (i128)dx)
                                                  : div_floor128(num, (i128)dx);
                    int64_t yl = Ay + (int64_t)y_off;
                    if (ay0 <= yl && yl <= ay1 && pt_in_oct(oct, xl, yl)) {
                        pts[m++] = (Pt){xl, yl};
                    }
                }
            }
        }
        if (dy != 0 && oct->nx[k] != 0) {
            for (int li = 0; li < 2; li++) {
                int64_t yl = ylines[li];
                if ((Ay < yl && yl < By) || (By < yl && yl < Ay)) {
                    i128 num = (i128)dx * (i128)(yl - Ay);
                    i128 x_off = (oct->nx[k] > 0) ? div_ceil128(num, (i128)dy)
                                                  : div_floor128(num, (i128)dy);
                    int64_t xl = Ax + (int64_t)x_off;
                    if (ax0 <= xl && xl <= ax1 && pt_in_oct(oct, xl, yl)) {
                        pts[m++] = (Pt){xl, yl};
                    }
                }
            }
        }
    }

    if (m < 3) return 0;

    /* Sort and deduplicate */
    qsort(pts, (size_t)m, sizeof(Pt), cmp_pt);
    int u = 1;
    for (int i = 1; i < m; i++) {
        if (pts[i].x != pts[u - 1].x || pts[i].y != pts[u - 1].y) {
            pts[u++] = pts[i];
        }
    }
    if (u < 3) return 0;

    /* Andrew's monotone chain convex hull */
    Pt hull[96];
    int h = 0;
    for (int i = 0; i < u; i++) {
        while (h >= 2 && cross_pt(hull[h - 2], hull[h - 1], pts[i]) <= 0) h--;
        hull[h++] = pts[i];
    }
    int lower_end = h + 1;
    for (int i = u - 2; i >= 0; i--) {
        while (h >= lower_end && cross_pt(hull[h - 2], hull[h - 1], pts[i]) <= 0) h--;
        hull[h++] = pts[i];
    }
    h--; /* last equals first */
    if (h < 3) return 0;

    /* Exact twice integer area */
    i128 area2 = 0;
    for (int i = 0; i < h; i++) {
        int j = (i + 1 == h) ? 0 : i + 1;
        area2 += (i128)hull[i].x * (i128)hull[j].y - (i128)hull[j].x * (i128)hull[i].y;
    }
    if (area2 <= 0) return 0;

    /* True mass >= area2 / 2^61 * dens_int / 2^32 = (area2 * dens_int) / 2^93.
     * In units of 2^-48: floor((area2 * dens_int) / 2^45). */
    u128 prod = (u128)area2 * (u128)r->dens_int;
    uint64_t mass = (uint64_t)(prod >> 45);
    if (mass > r->mass_int) mass = r->mass_int;
    return mass;
}

/* Evaluate exact __int128 PSD supporting-plane lower bound for proposal z (units of 2^-48). */
static uint64_t eval_psd_lb(const u128 H[3][3], int64_t z0, int64_t z1, int64_t z2) {
    i128 z[3] = {(i128)z0, (i128)z1, (i128)z2};
    i128 w[3] = {0, 0, 0};
    for (int i = 0; i < 3; i++) {
        for (int j = 0; j < 3; j++) {
            w[i] += (i128)H[i][j] * z[j];
        }
    }
    i128 q = z[0] * w[0] + z[1] * w[1] + z[2] * w[2];
    i128 mmin = w[0];
    if (w[1] < mmin) mmin = w[1];
    if (w[2] < mmin) mmin = w[2];
    i128 val = (i128)2 * mmin * (i128)Z_SCALE - q;
    if (val <= 0) return 0;
    return (uint64_t)(val >> 48);
}

/* Certified lower bound on triangle (p0, p1, p2) in units of 2^-48. */
static uint64_t triangle_lb(
    const Octagon *oct,
    const Rect *rects,
    const int *active,
    int n_active,
    int64_t cx[3],
    int64_t cy[3]
) {
    uint64_t full_mass = 0;
    u128 H[3][3] = {{0, 0, 0}, {0, 0, 0}, {0, 0, 0}};

    for (int ai = 0; ai < n_active; ai++) {
        const Rect *r = &rects[active[ai]];
        if (rect_full_in_oct(oct, r, cx[0], cy[0]) &&
            rect_full_in_oct(oct, r, cx[1], cy[1]) &&
            rect_full_in_oct(oct, r, cx[2], cy[2])) {
            full_mass += r->mass_int;
            continue;
        }
        uint64_t m0 = rect_oct_mass_lb(oct, r, cx[0], cy[0]);
        if (m0 == 0) continue;
        uint64_t m1 = rect_oct_mass_lb(oct, r, cx[1], cy[1]);
        if (m1 == 0) continue;
        uint64_t m2 = rect_oct_mass_lb(oct, r, cx[2], cy[2]);
        if (m2 == 0) continue;

        uint64_t v0 = isqrt_u64(m0);
        uint64_t v1 = isqrt_u64(m1);
        uint64_t v2 = isqrt_u64(m2);

        H[0][0] += (u128)v0 * v0;
        H[0][1] += (u128)v0 * v1;
        H[0][2] += (u128)v0 * v2;
        H[1][1] += (u128)v1 * v1;
        H[1][2] += (u128)v1 * v2;
        H[2][2] += (u128)v2 * v2;
    }
    H[1][0] = H[0][1];
    H[2][0] = H[0][2];
    H[2][1] = H[1][2];

    if (full_mass >= TARGET_MASS) return full_mass;

    /* Propose candidate z in 2-simplex via double precision (soundness checked in __int128) */
    double hd[3][3];
    for (int i = 0; i < 3; i++) {
        for (int j = 0; j < 3; j++) {
            hd[i][j] = (double)H[i][j];
        }
    }

    double cands[7][3];
    int nc = 0;
    /* 3 vertices */
    cands[nc][0] = 1.0; cands[nc][1] = 0.0; cands[nc][2] = 0.0; nc++;
    cands[nc][0] = 0.0; cands[nc][1] = 1.0; cands[nc][2] = 0.0; nc++;
    cands[nc][0] = 0.0; cands[nc][1] = 0.0; cands[nc][2] = 1.0; nc++;

    /* 3 edges */
    int edges[3][2] = {{0, 1}, {0, 2}, {1, 2}};
    for (int e = 0; e < 3; e++) {
        int a = edges[e][0], b = edges[e][1];
        double denom = hd[a][a] - 2.0 * hd[a][b] + hd[b][b];
        if (denom > 0.0) {
            double t = (hd[a][a] - hd[a][b]) / denom;
            if (t > 0.0 && t < 1.0) {
                cands[nc][0] = 0.0; cands[nc][1] = 0.0; cands[nc][2] = 0.0;
                cands[nc][a] = 1.0 - t;
                cands[nc][b] = t;
                nc++;
            }
        }
    }

    /* Interior KKT candidate: adj(H) * [1,1,1]^T */
    double c00 = hd[1][1] * hd[2][2] - hd[1][2] * hd[2][1];
    double c01 = -(hd[1][0] * hd[2][2] - hd[1][2] * hd[2][0]);
    double c02 = hd[1][0] * hd[2][1] - hd[1][1] * hd[2][0];
    double c10 = -(hd[0][1] * hd[2][2] - hd[0][2] * hd[2][1]);
    double c11 = hd[0][0] * hd[2][2] - hd[0][2] * hd[2][0];
    double c12 = -(hd[0][0] * hd[2][1] - hd[0][1] * hd[2][0]);
    double c20 = hd[0][1] * hd[1][2] - hd[0][2] * hd[1][1];
    double c21 = -(hd[0][0] * hd[1][2] - hd[0][2] * hd[1][0]);
    double c22 = hd[0][0] * hd[1][1] - hd[0][1] * hd[1][0];
    double s0 = c00 + c01 + c02;
    double s1 = c10 + c11 + c12;
    double s2 = c20 + c21 + c22;
    double st = s0 + s1 + s2;
    if (st != 0.0) {
        double z0 = s0 / st, z1 = s1 / st, z2 = s2 / st;
        if (z0 > 0.0 && z1 > 0.0 && z2 > 0.0) {
            cands[nc][0] = z0; cands[nc][1] = z1; cands[nc][2] = z2; nc++;
        }
    }

    /* Pick candidate with smallest double z^T H z, and also evaluate uniform (1/3,1/3,1/3) */
    int best_idx = 0;
    double best_val = 1e300;
    for (int c = 0; c < nc; c++) {
        double v = 0.0;
        for (int i = 0; i < 3; i++) {
            for (int j = 0; j < 3; j++) {
                v += cands[c][i] * hd[i][j] * cands[c][j];
            }
        }
        if (v < best_val) {
            best_val = v;
            best_idx = c;
        }
    }

    int64_t zi[3];
    for (int i = 0; i < 3; i++) {
        double x = cands[best_idx][i];
        if (x < 0.0) x = 0.0;
        if (x > 1.0) x = 1.0;
        zi[i] = (int64_t)llround(x * (double)Z_SCALE);
    }
    uint64_t best_part = eval_psd_lb(H, zi[0], zi[1], zi[2]);

    /* If tight, try all other candidates in exact __int128 too */
    if (full_mass + best_part < TARGET_MASS) {
        for (int c = 0; c < nc; c++) {
            if (c == best_idx) continue;
            int64_t zc[3];
            for (int i = 0; i < 3; i++) {
                double x = cands[c][i];
                if (x < 0.0) x = 0.0;
                if (x > 1.0) x = 1.0;
                zc[i] = (int64_t)llround(x * (double)Z_SCALE);
            }
            uint64_t p = eval_psd_lb(H, zc[0], zc[1], zc[2]);
            if (p > best_part) best_part = p;
        }
    }

    return full_mass + best_part;
}

typedef struct {
    const Octagon *oct;
    const Rect *rects;
    int n_rects;
    uint64_t nodes;
    uint64_t leaves;
    uint64_t least_accepted;
    uint64_t max_nodes;
    int failed;
    int64_t fail_bx0, fail_by0, fail_bx1, fail_by1;
    uint64_t fail_lb;
} SearchCtx;

static void bnb_box(
    SearchCtx *ctx,
    int64_t bx0, int64_t by0, int64_t bx1, int64_t by1,
    const int *parent_act, int n_parent,
    int depth
) {
    if (ctx->failed) return;
    ctx->nodes++;
    if (ctx->max_nodes > 0 && ctx->nodes > ctx->max_nodes) {
        ctx->failed = 2; /* node budget exceeded */
        ctx->fail_bx0 = bx0; ctx->fail_by0 = by0;
        ctx->fail_bx1 = bx1; ctx->fail_by1 = by1;
        ctx->fail_lb = 0;
        return;
    }

    /* Filter rectangles intersecting box + oct bounding box */
    int64_t qx0 = bx0 + ctx->oct->min_x;
    int64_t qx1 = bx1 + ctx->oct->max_x;
    int64_t qy0 = by0 + ctx->oct->min_y;
    int64_t qy1 = by1 + ctx->oct->max_y;

    int stack_buf[512];
    int *act = (n_parent <= 512) ? stack_buf : (int *)malloc((size_t)n_parent * sizeof(int));
    if (!act) {
        ctx->failed = 3;
        return;
    }
    int n_act = 0;
    for (int i = 0; i < n_parent; i++) {
        int idx = parent_act[i];
        const Rect *r = &ctx->rects[idx];
        if (r->rx1_out <= qx0 || r->rx0_out >= qx1 || r->ry1_out <= qy0 || r->ry0_out >= qy1) {
            continue;
        }
        act[n_act++] = idx;
    }

    /* Triangle 1: (bx0,by0), (bx1,by0), (bx1,by1) */
    int64_t t1x[3] = {bx0, bx1, bx1};
    int64_t t1y[3] = {by0, by0, by1};
    uint64_t lb1 = triangle_lb(ctx->oct, ctx->rects, act, n_act, t1x, t1y);

    uint64_t lb2 = 0;
    if (lb1 >= TARGET_MASS) {
        /* Triangle 2: (bx0,by0), (bx1,by1), (bx0,by1) */
        int64_t t2x[3] = {bx0, bx1, bx0};
        int64_t t2y[3] = {by0, by1, by1};
        lb2 = triangle_lb(ctx->oct, ctx->rects, act, n_act, t2x, t2y);
        if (lb2 >= TARGET_MASS) {
            uint64_t lb = (lb1 < lb2) ? lb1 : lb2;
            ctx->leaves++;
            if (lb < ctx->least_accepted) ctx->least_accepted = lb;
            if (act != stack_buf) free(act);
            return;
        }
    }

    int64_t w = bx1 - bx0;
    int64_t h = by1 - by0;
    if (depth >= MAX_DEPTH || (w <= 1 && h <= 1)) {
        ctx->failed = 1;
        ctx->fail_bx0 = bx0; ctx->fail_by0 = by0;
        ctx->fail_bx1 = bx1; ctx->fail_by1 = by1;
        ctx->fail_lb = (lb1 < TARGET_MASS) ? lb1 : lb2;
        if (act != stack_buf) free(act);
        return;
    }

    if (w >= h) {
        int64_t mid = bx0 + (w / 2);
        bnb_box(ctx, bx0, by0, mid, by1, act, n_act, depth + 1);
        if (!ctx->failed) {
            bnb_box(ctx, mid, by0, bx1, by1, act, n_act, depth + 1);
        }
    } else {
        int64_t mid = by0 + (h / 2);
        bnb_box(ctx, bx0, by0, bx1, mid, act, n_act, depth + 1);
        if (!ctx->failed) {
            bnb_box(ctx, bx0, mid, bx1, by1, act, n_act, depth + 1);
        }
    }

    if (act != stack_buf) free(act);
}

static void init_octagon(Octagon *oct, const int64_t vx[8], const int64_t vy[8]) {
    oct->min_x = vx[0]; oct->max_x = vx[0];
    oct->min_y = vy[0]; oct->max_y = vy[0];
    for (int k = 0; k < 8; k++) {
        oct->vx[k] = vx[k];
        oct->vy[k] = vy[k];
        if (vx[k] < oct->min_x) oct->min_x = vx[k];
        if (vx[k] > oct->max_x) oct->max_x = vx[k];
        if (vy[k] < oct->min_y) oct->min_y = vy[k];
        if (vy[k] > oct->max_y) oct->max_y = vy[k];
    }
    for (int k = 0; k < 8; k++) {
        int kn = (k + 1) & 7;
        oct->nx[k] = -(vy[kn] - vy[k]);
        oct->ny[k] = (vx[kn] - vx[k]);
        oct->rhs[k] = (i128)oct->nx[k] * (i128)vx[k] + (i128)oct->ny[k] * (i128)vy[k];
    }
}

/* Exported C API called via ctypes from r1246_decide_core.py */
int decide_interval(
    int n_rects,
    const Rect *rects,
    const int64_t vx[8],
    const int64_t vy[8],
    int64_t bx0, int64_t by0, int64_t bx1, int64_t by1,
    uint64_t max_nodes,
    uint64_t *out_nodes,
    uint64_t *out_leaves,
    uint64_t *out_least_accepted,
    int64_t *out_fail_box,
    uint64_t *out_fail_lb
) {
    Octagon oct;
    init_octagon(&oct, vx, vy);
    int *all_idx = (int *)malloc((size_t)n_rects * sizeof(int));
    if (!all_idx) return 3;
    for (int i = 0; i < n_rects; i++) all_idx[i] = i;

    SearchCtx ctx;
    memset(&ctx, 0, sizeof(ctx));
    ctx.oct = &oct;
    ctx.rects = rects;
    ctx.n_rects = n_rects;
    ctx.least_accepted = UINT64_MAX;
    ctx.max_nodes = max_nodes;

    bnb_box(&ctx, bx0, by0, bx1, by1, all_idx, n_rects, 0);
    free(all_idx);

    *out_nodes = ctx.nodes;
    *out_leaves = ctx.leaves;
    *out_least_accepted = ctx.least_accepted;
    out_fail_box[0] = ctx.fail_bx0;
    out_fail_box[1] = ctx.fail_by0;
    out_fail_box[2] = ctx.fail_bx1;
    out_fail_box[3] = ctx.fail_by1;
    *out_fail_lb = ctx.fail_lb;
    return ctx.failed;
}

/* Exported helper for K0h soundness audit: single triangle bound at given corners. */
uint64_t single_triangle_bound(
    int n_rects,
    const Rect *rects,
    const int64_t vx[8],
    const int64_t vy[8],
    const int64_t cx[3],
    const int64_t cy[3]
) {
    Octagon oct;
    init_octagon(&oct, vx, vy);
    int *all_idx = (int *)malloc((size_t)n_rects * sizeof(int));
    if (!all_idx) return 0;
    for (int i = 0; i < n_rects; i++) all_idx[i] = i;
    int64_t tcx[3] = {cx[0], cx[1], cx[2]};
    int64_t tcy[3] = {cy[0], cy[1], cy[2]};
    uint64_t res = triangle_lb(&oct, rects, all_idx, n_rects, tcx, tcy);
    free(all_idx);
    return res;
}
