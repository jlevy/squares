/*
 * Clean-room v2 exact __int128 decider for D4 rectangle measures.
 *
 * Written while STILL 100% blind to all .py/.cpp source code in SquarePacking-LowerBounds.zip.
 * Improves on frozen v1 (r1246_decide_core.c) in two purely algorithmic ways while keeping
 * identical exact __int128 octagon-rectangle intersection and Brunn-Minkowski PSD math:
 *   1. Inherits fully-enclosed rectangle mass from parent box to children, pruning enclosed
 *      rectangles from active lists on all descendants.
 *   2. Collects unresolved sub-boxes at a configurable per-call split depth limit so the
 *      Python driver can bisect the angular interval [a, b] ONLY on those tiny sub-boxes
 *      instead of re-verifying the entire board from scratch.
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

typedef struct {
    int64_t rx0_in, ry0_in, rx1_in, ry1_in;
    int64_t rx0_out, ry0_out, rx1_out, ry1_out;
    uint64_t dens_int;   /* floor(density * 2^32) */
    uint64_t mass_int;   /* floor(mass * 2^48) */
} Rect;

typedef struct {
    int64_t vx[8], vy[8];
    int64_t nx[8], ny[8];
    i128 rhs[8];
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

    if (pt_in_oct(oct, ax0, ay0)) pts[m++] = (Pt){ax0, ay0};
    if (pt_in_oct(oct, ax1, ay0)) pts[m++] = (Pt){ax1, ay0};
    if (pt_in_oct(oct, ax1, ay1)) pts[m++] = (Pt){ax1, ay1};
    if (pt_in_oct(oct, ax0, ay1)) pts[m++] = (Pt){ax0, ay1};

    for (int k = 0; k < 8; k++) {
        int64_t qx = oct->vx[k], qy = oct->vy[k];
        if (ax0 <= qx && qx <= ax1 && ay0 <= qy && qy <= ay1) {
            pts[m++] = (Pt){qx, qy};
        }
    }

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

    qsort(pts, (size_t)m, sizeof(Pt), cmp_pt);
    int u = 1;
    for (int i = 1; i < m; i++) {
        if (pts[i].x != pts[u - 1].x || pts[i].y != pts[u - 1].y) {
            pts[u++] = pts[i];
        }
    }
    if (u < 3) return 0;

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
    h--;
    if (h < 3) return 0;

    i128 area2 = 0;
    for (int i = 0; i < h; i++) {
        int j = (i + 1 == h) ? 0 : i + 1;
        area2 += (i128)hull[i].x * (i128)hull[j].y - (i128)hull[j].x * (i128)hull[i].y;
    }
    if (area2 <= 0) return 0;

    u128 prod = (u128)area2 * (u128)r->dens_int;
    uint64_t mass = (uint64_t)(prod >> 45);
    if (mass > r->mass_int) mass = r->mass_int;
    return mass;
}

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

static uint64_t psd_best_part(const u128 H[3][3], uint64_t full_mass) {
    if (full_mass >= TARGET_MASS) return 0;
    double hd[3][3];
    for (int i = 0; i < 3; i++) {
        for (int j = 0; j < 3; j++) {
            hd[i][j] = (double)H[i][j];
        }
    }

    double cands[7][3];
    int nc = 0;
    cands[nc][0] = 1.0; cands[nc][1] = 0.0; cands[nc][2] = 0.0; nc++;
    cands[nc][0] = 0.0; cands[nc][1] = 1.0; cands[nc][2] = 0.0; nc++;
    cands[nc][0] = 0.0; cands[nc][1] = 0.0; cands[nc][2] = 1.0; nc++;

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
    return best_part;
}

/* Compute both triangles of box [bx0,bx1]x[by0,by1] in one pass over active rects (sharing the 4 corners!). */
static void eval_box_triangles(
    const Octagon *oct,
    const Rect *rects,
    const int *act,
    int n_act,
    uint64_t inherited_full,
    int64_t bx0, int64_t by0, int64_t bx1, int64_t by1,
    uint64_t *out_lb1,
    uint64_t *out_lb2,
    uint64_t *out_new_full,
    int *kept_act,
    int *out_n_kept
) {
    /* Corners: 0=(bx0,by0), 1=(bx1,by0), 2=(bx1,by1), 3=(bx0,by1) */
    int64_t cx[4] = {bx0, bx1, bx1, bx0};
    int64_t cy[4] = {by0, by0, by1, by1};

    uint64_t box_full = inherited_full;
    uint64_t t1_extra_full = 0;
    uint64_t t2_extra_full = 0;
    u128 H1[3][3] = {{0, 0, 0}, {0, 0, 0}, {0, 0, 0}};
    u128 H2[3][3] = {{0, 0, 0}, {0, 0, 0}, {0, 0, 0}};
    int n_kept = 0;

    for (int i = 0; i < n_act; i++) {
        int idx = act[i];
        const Rect *r = &rects[idx];
        int f0 = rect_full_in_oct(oct, r, cx[0], cy[0]);
        int f1 = rect_full_in_oct(oct, r, cx[1], cy[1]);
        int f2 = rect_full_in_oct(oct, r, cx[2], cy[2]);
        int f3 = rect_full_in_oct(oct, r, cx[3], cy[3]);
        if (f0 && f1 && f2 && f3) {
            box_full += r->mass_int;
            continue; /* Permanently enclosed on entire box and all children! */
        }
        kept_act[n_kept++] = idx;

        uint64_t m[4];
        m[0] = f0 ? r->mass_int : rect_oct_mass_lb(oct, r, cx[0], cy[0]);
        m[2] = f2 ? r->mass_int : rect_oct_mass_lb(oct, r, cx[2], cy[2]);
        if (m[0] == 0 || m[2] == 0) continue; /* Shared diagonal corners 0 and 2 must be > 0 for either triangle */

        /* Triangle 1: (0, 1, 2) */
        if (f0 && f1 && f2) {
            t1_extra_full += r->mass_int;
        } else {
            m[1] = f1 ? r->mass_int : rect_oct_mass_lb(oct, r, cx[1], cy[1]);
            if (m[1] > 0) {
                uint64_t v0 = isqrt_u64(m[0]);
                uint64_t v1 = isqrt_u64(m[1]);
                uint64_t v2 = isqrt_u64(m[2]);
                H1[0][0] += (u128)v0 * v0;
                H1[0][1] += (u128)v0 * v1;
                H1[0][2] += (u128)v0 * v2;
                H1[1][1] += (u128)v1 * v1;
                H1[1][2] += (u128)v1 * v2;
                H1[2][2] += (u128)v2 * v2;
            }
        }

        /* Triangle 2: (0, 2, 3) */
        if (f0 && f2 && f3) {
            t2_extra_full += r->mass_int;
        } else {
            m[3] = f3 ? r->mass_int : rect_oct_mass_lb(oct, r, cx[3], cy[3]);
            if (m[3] > 0) {
                uint64_t v0 = isqrt_u64(m[0]);
                uint64_t v2 = isqrt_u64(m[2]);
                uint64_t v3 = isqrt_u64(m[3]);
                H2[0][0] += (u128)v0 * v0;
                H2[0][1] += (u128)v0 * v2;
                H2[0][2] += (u128)v0 * v3;
                H2[1][1] += (u128)v2 * v2;
                H2[1][2] += (u128)v2 * v3;
                H2[2][2] += (u128)v3 * v3;
            }
        }
    }

    H1[1][0] = H1[0][1]; H1[2][0] = H1[0][2]; H1[2][1] = H1[1][2];
    H2[1][0] = H2[0][1]; H2[2][0] = H2[0][2]; H2[2][1] = H2[1][2];

    uint64_t f1_tot = box_full + t1_extra_full;
    uint64_t f2_tot = box_full + t2_extra_full;
    *out_lb1 = f1_tot + psd_best_part(H1, f1_tot);
    *out_lb2 = f2_tot + psd_best_part(H2, f2_tot);
    *out_new_full = box_full;
    *out_n_kept = n_kept;
}

typedef struct {
    const Octagon *oct;
    const Rect *rects;
    int n_rects;
    int max_depth;
    int64_t min_box_w;
    uint64_t nodes;
    uint64_t leaves;
    uint64_t least_accepted;
    int64_t *unres_boxes; /* flat array of 4*cap int64 */
    int unres_count;
    int unres_cap;
    int overflow;
} Ctx2;

static void bnb_box_v2(
    Ctx2 *ctx,
    int64_t bx0, int64_t by0, int64_t bx1, int64_t by1,
    const int *parent_act, int n_parent,
    uint64_t inherited_full,
    int depth
) {
    if (ctx->overflow) return;
    ctx->nodes++;

    if (inherited_full >= TARGET_MASS) {
        ctx->leaves++;
        if (inherited_full < ctx->least_accepted) ctx->least_accepted = inherited_full;
        return;
    }

    int64_t qx0 = bx0 + ctx->oct->min_x;
    int64_t qx1 = bx1 + ctx->oct->max_x;
    int64_t qy0 = by0 + ctx->oct->min_y;
    int64_t qy1 = by1 + ctx->oct->max_y;

    int stack_act[512];
    int stack_kept[512];
    int *act = (n_parent <= 512) ? stack_act : (int *)malloc((size_t)n_parent * sizeof(int));
    int *kept = (n_parent <= 512) ? stack_kept : (int *)malloc((size_t)n_parent * sizeof(int));
    if (!act || !kept) {
        if (act && act != stack_act) free(act);
        if (kept && kept != stack_kept) free(kept);
        ctx->overflow = 3;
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

    uint64_t lb1 = 0, lb2 = 0, new_full = inherited_full;
    int n_kept = 0;
    eval_box_triangles(
        ctx->oct, ctx->rects, act, n_act, inherited_full,
        bx0, by0, bx1, by1,
        &lb1, &lb2, &new_full, kept, &n_kept
    );

    if (lb1 >= TARGET_MASS && lb2 >= TARGET_MASS) {
        uint64_t lb = (lb1 < lb2) ? lb1 : lb2;
        ctx->leaves++;
        if (lb < ctx->least_accepted) ctx->least_accepted = lb;
        if (act != stack_act) free(act);
        if (kept != stack_kept) free(kept);
        return;
    }

    int64_t w = bx1 - bx0;
    int64_t h = by1 - by0;
    if (depth >= ctx->max_depth || (w <= ctx->min_box_w && h <= ctx->min_box_w)) {
        if (ctx->unres_count < ctx->unres_cap) {
            int o = ctx->unres_count * 4;
            ctx->unres_boxes[o + 0] = bx0;
            ctx->unres_boxes[o + 1] = by0;
            ctx->unres_boxes[o + 2] = bx1;
            ctx->unres_boxes[o + 3] = by1;
            ctx->unres_count++;
        } else {
            ctx->overflow = 2;
        }
        if (act != stack_act) free(act);
        if (kept != stack_kept) free(kept);
        return;
    }

    if (act != stack_act) free(act); /* no longer needed; pass kept down! */

    if (w >= h) {
        int64_t mid = bx0 + (w / 2);
        bnb_box_v2(ctx, bx0, by0, mid, by1, kept, n_kept, new_full, depth + 1);
        if (!ctx->overflow) {
            bnb_box_v2(ctx, mid, by0, bx1, by1, kept, n_kept, new_full, depth + 1);
        }
    } else {
        int64_t mid = by0 + (h / 2);
        bnb_box_v2(ctx, bx0, by0, bx1, mid, kept, n_kept, new_full, depth + 1);
        if (!ctx->overflow) {
            bnb_box_v2(ctx, bx0, mid, bx1, by1, kept, n_kept, new_full, depth + 1);
        }
    }

    if (kept != stack_kept) free(kept);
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

/* Decide box up to max_depth splits; returns 0 if completely decided, 1 if unresolved boxes
 * were returned in out_unres_boxes (count in *out_n_unres), or >=2 on overflow/alloc error. */
int decide_box_v2(
    int n_rects,
    const Rect *rects,
    const int64_t vx[8],
    const int64_t vy[8],
    int64_t bx0, int64_t by0, int64_t bx1, int64_t by1,
    int64_t max_rect_w,
    int max_depth,
    int64_t min_box_w,
    int unres_cap,
    int64_t *out_unres_boxes,
    int *out_n_unres,
    uint64_t *out_nodes,
    uint64_t *out_leaves,
    uint64_t *out_least_accepted
) {
    Octagon oct;
    init_octagon(&oct, vx, vy);
    /* rects are sorted by rx0_out ascending; binary search start index for rx0_out > qx0 - max_rect_w */
    int64_t qx0 = bx0 + oct.min_x;
    int64_t qx1 = bx1 + oct.max_x;
    int64_t qy0 = by0 + oct.min_y;
    int64_t qy1 = by1 + oct.max_y;
    int64_t lo_x = qx0 - max_rect_w;
    int lo = 0, hi = n_rects;
    while (lo < hi) {
        int mid = lo + ((hi - lo) >> 1);
        if (rects[mid].rx0_out <= lo_x) lo = mid + 1;
        else hi = mid;
    }
    int stack_init[512];
    int cap = n_rects - lo;
    int *init_idx = (cap <= 512) ? stack_init : (int *)malloc((size_t)(cap > 0 ? cap : 1) * sizeof(int));
    if (!init_idx) return 3;
    int n_init = 0;
    for (int i = lo; i < n_rects; i++) {
        if (rects[i].rx0_out >= qx1) break;
        if (rects[i].rx1_out <= qx0 || rects[i].ry1_out <= qy0 || rects[i].ry0_out >= qy1) continue;
        init_idx[n_init++] = i;
    }

    Ctx2 ctx;
    memset(&ctx, 0, sizeof(ctx));
    ctx.oct = &oct;
    ctx.rects = rects;
    ctx.n_rects = n_rects;
    ctx.max_depth = max_depth;
    ctx.min_box_w = (min_box_w < 1) ? 1 : min_box_w;
    ctx.least_accepted = UINT64_MAX;
    ctx.unres_boxes = out_unres_boxes;
    ctx.unres_cap = unres_cap;

    bnb_box_v2(&ctx, bx0, by0, bx1, by1, init_idx, n_init, 0, 0);
    if (init_idx != stack_init) free(init_idx);

    *out_n_unres = ctx.unres_count;
    *out_nodes = ctx.nodes;
    *out_leaves = ctx.leaves;
    *out_least_accepted = ctx.least_accepted;
    if (ctx.overflow) return ctx.overflow;
    return (ctx.unres_count > 0) ? 1 : 0;
}
