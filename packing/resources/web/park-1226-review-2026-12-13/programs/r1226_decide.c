/* Clean-room exact-integer Brunn-Minkowski common-octagon branch-and-bound decider
 * for issue #1226. Written purely from the mathematical specification in the PDF notes
 * before reading any executable source code in either submission archive.
 *
 * Soundness contract:
 *   - Floating point is used ONLY as an untrusted oracle to propose inner lattice
 *     polygon vertices and quadratic-form trial vectors z.
 *   - Every acceptance decision (full containment, inner-vertex validity against all 4
 *     inward rectangle edges and all 8 exact octagon half-planes, convex hull and
 *     shoelace area, integer isqrt floor, Gram matrix H, and PSD supporting-plane
 *     bound 2*S*min_i(H*Z)_i - Z^T*H*Z >= need*S^2) executes in exact signed __int128.
 */

#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef __int128 i128;

#define ONE_MASS ((uint64_t)1ULL << 48)
#define TRIAL_SCALE ((int64_t)1LL << 20)
#define RAD_BOUND ((int64_t)805306368LL) /* 3/4 * 2^30 > (sqrt(2)/2) * 2^30 */
#define EPS_DEN_VAL ((int64_t)1000000000LL)
#define MAX_DEPTH 60

typedef struct {
    int64_t ox0, oy0, ox1, oy1; /* outward-rounded rect at scale 2^30 (full containment) */
    int64_t ix0, iy0, ix1, iy1; /* inward-rounded rect at scale 2^30 (partial area) */
    uint64_t full_mass;         /* floor(mass * 2^48) */
    uint64_t dens_int;          /* floor(density * 2^32) */
    int has_inward;
} RectData;

typedef struct {
    i128 a, b, rhs;
    double da, db, drhs;
} Plane;

typedef struct {
    int64_t x, y;
} IPoint;

typedef struct {
    double x, y;
} DPoint;

/* Open-addressed memo table for per-interval (rect_idx, cx, cy) -> v_int = floor(sqrt(mass_int)) */
#define CACHE_BITS 20
#define CACHE_SIZE (1u << CACHE_BITS)
#define CACHE_MASK (CACHE_SIZE - 1u)

typedef struct {
    uint64_t key1; /* (uint64_t)cx */
    uint64_t key2; /* (uint64_t)cy */
    uint32_t rect_idx;
    uint32_t gen;
    uint32_t val;
} CacheEntry;

static RectData *g_rects = NULL;
static int g_nrects = 0;
static Plane g_planes[8];
static CacheEntry *g_cache = NULL;
static uint32_t g_gen = 1;
static uint64_t g_nodes = 0;
static uint64_t g_leaves = 0;
static uint64_t g_max_nodes = 0;
static int g_aborted = 0;

static inline uint32_t isqrt_u64(uint64_t m) {
    if (m == 0) return 0;
    uint64_t r = (uint64_t)sqrt((double)m);
    while ((r + 1ULL) * (r + 1ULL) <= m) r++;
    while (r * r > m) r--;
    return (uint32_t)r;
}

static inline uint32_t cache_hash(uint32_t ridx, int64_t cx, int64_t cy) {
    uint64_t h = ((uint64_t)ridx * 0x9E3779B97F4A7C15ULL) ^
                 ((uint64_t)cx * 0xBF58476D1CE4E5B9ULL) ^
                 ((uint64_t)cy * 0x94D049BB133111EBULL);
    h ^= h >> 30;
    h *= 0xBF58476D1CE4E5B9ULL;
    h ^= h >> 27;
    return (uint32_t)(h & CACHE_MASK);
}

static void build_planes(int64_t c_num, int64_t s_num, int64_t d_den, int64_t eps_num) {
    i128 E = (i128)EPS_DEN_VAL;
    i128 e = (i128)eps_num;
    i128 c = (i128)c_num;
    i128 s = (i128)s_num;
    i128 rhs = (i128)d_den * E * ((i128)1 << 29);

    i128 ux = E * c, uy = E * s;
    i128 vx = -e * s, vy = e * c;
    i128 wx = -E * s, wy = E * c;
    i128 zx = e * c, zy = e * s;

    i128 A[8] = {
        ux + vx, ux - vx, -ux + vx, -ux - vx,
        wx + zx, wx - zx, -wx + zx, -wx - zx
    };
    i128 B[8] = {
        uy + vy, uy - vy, -uy + vy, -uy - vy,
        wy + zy, wy - zy, -wy + zy, -wy - zy
    };

    for (int k = 0; k < 8; k++) {
        g_planes[k].a = A[k];
        g_planes[k].b = B[k];
        g_planes[k].rhs = rhs;
        g_planes[k].da = (double)A[k];
        g_planes[k].db = (double)B[k];
        g_planes[k].drhs = (double)rhs;
    }
}

static inline int point_in_octagon(int64_t px, int64_t py, int64_t cx, int64_t cy) {
    i128 dx = (i128)(px - cx);
    i128 dy = (i128)(py - cy);
    for (int k = 0; k < 8; k++) {
        if (g_planes[k].a * dx + g_planes[k].b * dy > g_planes[k].rhs) return 0;
    }
    return 1;
}

static inline int rect_wholly_in_box(
    const RectData *r, int64_t bx0, int64_t by0, int64_t bx1, int64_t by1
) {
    for (int k = 0; k < 8; k++) {
        i128 a = g_planes[k].a;
        i128 b = g_planes[k].b;
        i128 max_dx = (a >= 0) ? (i128)(r->ox1 - bx0) : (i128)(r->ox0 - bx1);
        i128 max_dy = (b >= 0) ? (i128)(r->oy1 - by0) : (i128)(r->oy0 - by1);
        if (a * max_dx + b * max_dy > g_planes[k].rhs) return 0;
    }
    return 1;
}

static inline i128 cross_ip(IPoint o, IPoint a, IPoint b) {
    return (i128)(a.x - o.x) * (i128)(b.y - o.y) - (i128)(a.y - o.y) * (i128)(b.x - o.x);
}

static int cmp_ipoint(const void *pa, const void *pb) {
    const IPoint *a = (const IPoint *)pa;
    const IPoint *b = (const IPoint *)pb;
    if (a->x != b->x) return (a->x < b->x) ? -1 : 1;
    if (a->y != b->y) return (a->y < b->y) ? -1 : 1;
    return 0;
}

/* Exact conservative lower bound on floor(sqrt(captured_mass * 2^48)) at center (cx, cy). */
static uint32_t corner_v(int ridx, int64_t cx, int64_t cy) {
    const RectData *r = &g_rects[ridx];
    if (r->ox1 <= cx - RAD_BOUND || r->ox0 >= cx + RAD_BOUND ||
        r->oy1 <= cy - RAD_BOUND || r->oy0 >= cy + RAD_BOUND) {
        return 0;
    }

    uint32_t slot = cache_hash((uint32_t)ridx, cx, cy);
    CacheEntry *ce = &g_cache[slot];
    if (ce->gen == g_gen && ce->rect_idx == (uint32_t)ridx &&
        ce->key1 == (uint64_t)cx && ce->key2 == (uint64_t)cy) {
        return ce->val;
    }

    /* Fast path: if all 4 outward corners lie inside the octagon at (cx, cy), full_mass is sound. */
    if (point_in_octagon(r->ox0, r->oy0, cx, cy) &&
        point_in_octagon(r->ox1, r->oy0, cx, cy) &&
        point_in_octagon(r->ox1, r->oy1, cx, cy) &&
        point_in_octagon(r->ox0, r->oy1, cx, cy)) {
        uint32_t v = isqrt_u64(r->full_mass);
        ce->gen = g_gen;
        ce->rect_idx = (uint32_t)ridx;
        ce->key1 = (uint64_t)cx;
        ce->key2 = (uint64_t)cy;
        ce->val = v;
        return v;
    }

    if (!r->has_inward) {
        ce->gen = g_gen;
        ce->rect_idx = (uint32_t)ridx;
        ce->key1 = (uint64_t)cx;
        ce->key2 = (uint64_t)cy;
        ce->val = 0;
        return 0;
    }

    /* Float Sutherland-Hodgman proposal in shifted coordinates (dx, dy). */
    DPoint poly[24], tmp[24];
    int n = 4;
    double x0 = (double)(r->ix0 - cx);
    double y0 = (double)(r->iy0 - cy);
    double x1 = (double)(r->ix1 - cx);
    double y1 = (double)(r->iy1 - cy);
    poly[0] = (DPoint){x0, y0};
    poly[1] = (DPoint){x1, y0};
    poly[2] = (DPoint){x1, y1};
    poly[3] = (DPoint){x0, y1};

    for (int k = 0; k < 8 && n >= 3; k++) {
        double a = g_planes[k].da;
        double b = g_planes[k].db;
        double c = g_planes[k].drhs;
        int m = 0;
        for (int i = 0; i < n; i++) {
            DPoint p1 = poly[i];
            DPoint p2 = poly[(i + 1) % n];
            double v1 = a * p1.x + b * p1.y - c;
            double v2 = a * p2.x + b * p2.y - c;
            int in1 = (v1 <= 0.0);
            int in2 = (v2 <= 0.0);
            if (in1 && in2) {
                tmp[m++] = p2;
            } else if (in1 && !in2) {
                double t = v1 / (v1 - v2);
                tmp[m++] = (DPoint){p1.x + t * (p2.x - p1.x), p1.y + t * (p2.y - p1.y)};
            } else if (!in1 && in2) {
                double t = v1 / (v1 - v2);
                tmp[m++] = (DPoint){p1.x + t * (p2.x - p1.x), p1.y + t * (p2.y - p1.y)};
                tmp[m++] = p2;
            }
        }
        n = m;
        for (int i = 0; i < n; i++) poly[i] = tmp[i];
    }

    uint32_t result = 0;
    if (n >= 3) {
        double mx = 0.0, my = 0.0;
        for (int i = 0; i < n; i++) {
            mx += poly[i].x;
            my += poly[i].y;
        }
        mx /= (double)n;
        my /= (double)n;

        IPoint pts[24];
        int np = 0;
        for (int i = 0; i < n; i++) {
            int64_t bx = cx + (int64_t)llround(poly[i].x);
            int64_t by = cy + (int64_t)llround(poly[i].y);
            int64_t step_x = (poly[i].x > mx) ? -1 : ((poly[i].x < mx) ? 1 : 0);
            int64_t step_y = (poly[i].y > my) ? -1 : ((poly[i].y < my) ? 1 : 0);

            /* Try rounding, then nudging inward toward centroid (up to 3 steps). */
            int accepted = 0;
            for (int tries = 0; tries < 4 && !accepted; tries++) {
                int64_t px = bx + tries * step_x;
                int64_t py = by + tries * step_y;
                if (px < r->ix0) px = r->ix0;
                if (px > r->ix1) px = r->ix1;
                if (py < r->iy0) py = r->iy0;
                if (py > r->iy1) py = r->iy1;
                if (point_in_octagon(px, py, cx, cy)) {
                    pts[np++] = (IPoint){px, py};
                    accepted = 1;
                }
            }
            if (!accepted) {
                /* Try 1-step axis-only nudges as fallback. */
                const int64_t offs[4][2] = {{step_x, 0}, {0, step_y}, {2 * step_x, step_y}, {step_x, 2 * step_y}};
                for (int t = 0; t < 4 && !accepted; t++) {
                    int64_t px = bx + offs[t][0];
                    int64_t py = by + offs[t][1];
                    if (px < r->ix0) px = r->ix0;
                    if (px > r->ix1) px = r->ix1;
                    if (py < r->iy0) py = r->iy0;
                    if (py > r->iy1) py = r->iy1;
                    if (point_in_octagon(px, py, cx, cy)) {
                        pts[np++] = (IPoint){px, py};
                        accepted = 1;
                    }
                }
            }
        }

        if (np >= 3) {
            qsort(pts, (size_t)np, sizeof(IPoint), cmp_ipoint);
            int u = 0;
            for (int i = 0; i < np; i++) {
                if (u == 0 || pts[i].x != pts[u - 1].x || pts[i].y != pts[u - 1].y) {
                    pts[u++] = pts[i];
                }
            }
            if (u >= 3) {
                IPoint hull[48];
                int h = 0;
                for (int i = 0; i < u; i++) {
                    while (h >= 2 && cross_ip(hull[h - 2], hull[h - 1], pts[i]) <= 0) h--;
                    hull[h++] = pts[i];
                }
                int lower = h + 1;
                for (int i = u - 2; i >= 0; i--) {
                    while (h >= lower && cross_ip(hull[h - 2], hull[h - 1], pts[i]) <= 0) h--;
                    hull[h++] = pts[i];
                }
                int nh = h - 1;
                if (nh >= 3) {
                    i128 twice_area = 0;
                    for (int i = 0; i < nh; i++) {
                        int j = (i + 1) % nh;
                        twice_area += (i128)(hull[i].x - hull[0].x) * (i128)(hull[j].y - hull[0].y) -
                                      (i128)(hull[j].x - hull[0].x) * (i128)(hull[i].y - hull[0].y);
                    }
                    if (twice_area > 0) {
                        i128 mass128 = (twice_area * (i128)r->dens_int) >> 45;
                        if (mass128 > 0) {
                            uint64_t mass_u = (uint64_t)mass128;
                            if (mass_u > r->full_mass) mass_u = r->full_mass;
                            result = isqrt_u64(mass_u);
                        }
                    }
                }
            }
        }
    }

    ce->gen = g_gen;
    ce->rect_idx = (uint32_t)ridx;
    ce->key1 = (uint64_t)cx;
    ce->key2 = (uint64_t)cy;
    ce->val = result;
    return result;
}

static int check_trial_z(const i128 H[3][3], int64_t z0, int64_t z1, int64_t z2, i128 rhs) {
    i128 Z[3] = {(i128)z0, (i128)z1, (i128)z2};
    i128 HZ[3];
    for (int i = 0; i < 3; i++) {
        HZ[i] = H[i][0] * Z[0] + H[i][1] * Z[1] + H[i][2] * Z[2];
    }
    i128 min_hz = HZ[0];
    if (HZ[1] < min_hz) min_hz = HZ[1];
    if (HZ[2] < min_hz) min_hz = HZ[2];
    i128 zHz = Z[0] * HZ[0] + Z[1] * HZ[1] + Z[2] * HZ[2];
    i128 lhs = ((i128)2 * (i128)TRIAL_SCALE * min_hz) - zHz;
    return lhs >= rhs;
}

/* Propose simplex minimizer of z^T H z in double and verify in exact __int128. */
static int certify_triangle(const i128 H[3][3], uint64_t need) {
    i128 rhs = (i128)need * (i128)TRIAL_SCALE * (i128)TRIAL_SCALE;

    /* Quick exact check on uniform vector (1/3, 1/3, 1/3) and vertices. */
    int64_t s3 = TRIAL_SCALE / 3;
    if (check_trial_z(H, s3, s3, TRIAL_SCALE - 2 * s3, rhs)) return 1;

    double M[3][3];
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++) M[i][j] = (double)H[i][j];

    double best_val = 1e300;
    double best_z[3] = {1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0};

    /* 1. Try unconstrained interior solution of M z = 1 (normalized to sum 1). */
    double c00 = M[1][1] * M[2][2] - M[1][2] * M[2][1];
    double c01 = -(M[1][0] * M[2][2] - M[1][2] * M[2][0]);
    double c02 = M[1][0] * M[2][1] - M[1][1] * M[2][0];
    double det = M[0][0] * c00 + M[0][1] * c01 + M[0][2] * c02;
    if (fabs(det) > 1e-12) {
        double c10 = -(M[0][1] * M[2][2] - M[0][2] * M[2][1]);
        double c11 = M[0][0] * M[2][2] - M[0][2] * M[2][0];
        double c12 = -(M[0][0] * M[2][1] - M[0][1] * M[2][0]);
        double c20 = M[0][1] * M[1][2] - M[0][2] * M[1][1];
        double c21 = -(M[0][0] * M[1][2] - M[0][2] * M[1][0]);
        double c22 = M[0][0] * M[1][1] - M[0][1] * M[1][0];
        double u0 = (c00 + c10 + c20) / det;
        double u1 = (c01 + c11 + c21) / det;
        double u2 = (c02 + c12 + c22) / det;
        double su = u0 + u1 + u2;
        if (su > 0.0 && u0 >= 0.0 && u1 >= 0.0 && u2 >= 0.0) {
            double z[3] = {u0 / su, u1 / su, u2 / su};
            int64_t Z0 = (int64_t)llround(z[0] * (double)TRIAL_SCALE);
            int64_t Z1 = (int64_t)llround(z[1] * (double)TRIAL_SCALE);
            int64_t Z2 = TRIAL_SCALE - Z0 - Z1;
            if (check_trial_z(H, Z0, Z1, Z2, rhs)) return 1;
            double v = 0.0;
            for (int i = 0; i < 3; i++)
                for (int j = 0; j < 3; j++) v += z[i] * M[i][j] * z[j];
            if (v < best_val) {
                best_val = v;
                best_z[0] = z[0];
                best_z[1] = z[1];
                best_z[2] = z[2];
            }
        }
    }

    /* 2. Check the 3 edges of the simplex. */
    const int edges[3][2] = {{0, 1}, {1, 2}, {0, 2}};
    for (int e = 0; e < 3; e++) {
        int a = edges[e][0], b = edges[e][1];
        double den = M[a][a] - 2.0 * M[a][b] + M[b][b];
        if (den > 1e-12) {
            double t = (M[b][b] - M[a][b]) / den;
            if (t < 0.0) t = 0.0;
            if (t > 1.0) t = 1.0;
            double z[3] = {0.0, 0.0, 0.0};
            z[a] = t;
            z[b] = 1.0 - t;
            double v = 0.0;
            for (int i = 0; i < 3; i++)
                for (int j = 0; j < 3; j++) v += z[i] * M[i][j] * z[j];
            if (v < best_val) {
                best_val = v;
                best_z[0] = z[0];
                best_z[1] = z[1];
                best_z[2] = z[2];
            }
        }
    }

    /* 3. Check the 3 vertices. */
    for (int k = 0; k < 3; k++) {
        if (M[k][k] < best_val) {
            best_val = M[k][k];
            best_z[0] = best_z[1] = best_z[2] = 0.0;
            best_z[k] = 1.0;
        }
    }

    int64_t Z0 = (int64_t)llround(best_z[0] * (double)TRIAL_SCALE);
    int64_t Z1 = (int64_t)llround(best_z[1] * (double)TRIAL_SCALE);
    int64_t Z2 = TRIAL_SCALE - Z0 - Z1;
    return check_trial_z(H, Z0, Z1, Z2, rhs);
}

static int test_split(
    const uint32_t *v0,
    const uint32_t *v1,
    const uint32_t *v2,
    const uint32_t *v3,
    int n_part,
    uint64_t need,
    int diag
) {
    /* Corners: 0=(bx0,by0), 1=(bx1,by0), 2=(bx1,by1), 3=(bx0,by1). */
    const int tris[2][2][3] = {
        {{0, 1, 2}, {0, 2, 3}}, /* diag 0: 0-2 */
        {{0, 1, 3}, {1, 2, 3}}  /* diag 1: 1-3 */
    };
    const uint32_t *vs[4] = {v0, v1, v2, v3};

    for (int t = 0; t < 2; t++) {
        const uint32_t *a = vs[tris[diag][t][0]];
        const uint32_t *b = vs[tris[diag][t][1]];
        const uint32_t *c = vs[tris[diag][t][2]];
        i128 H[3][3] = {{0}};
        for (int i = 0; i < n_part; i++) {
            uint32_t x = a[i], y = b[i], z = c[i];
            if (x == 0 || y == 0 || z == 0) continue;
            i128 ix = (i128)x, iy = (i128)y, iz = (i128)z;
            H[0][0] += ix * ix;
            H[0][1] += ix * iy;
            H[0][2] += ix * iz;
            H[1][1] += iy * iy;
            H[1][2] += iy * iz;
            H[2][2] += iz * iz;
        }
        H[1][0] = H[0][1];
        H[2][0] = H[0][2];
        H[2][1] = H[1][2];
        if (!certify_triangle(H, need)) return 0;
    }
    return 1;
}

static int solve_box(
    int64_t bx0,
    int64_t by0,
    int64_t bx1,
    int64_t by1,
    const int *active,
    int n_active,
    uint64_t inherited_full,
    int depth
) {
    g_nodes++;
    if (g_max_nodes > 0 && g_nodes > g_max_nodes) {
        g_aborted = 1;
        return 0;
    }

    int *next_active = (int *)malloc((size_t)(n_active > 0 ? n_active : 1) * sizeof(int));
    int n_next = 0;
    uint64_t full_mass = inherited_full;

    int64_t xmin = bx0 - RAD_BOUND;
    int64_t xmax = bx1 + RAD_BOUND;
    int64_t ymin = by0 - RAD_BOUND;
    int64_t ymax = by1 + RAD_BOUND;

    for (int i = 0; i < n_active; i++) {
        int ridx = active[i];
        const RectData *r = &g_rects[ridx];
        if (r->ox1 <= xmin || r->ox0 >= xmax || r->oy1 <= ymin || r->oy0 >= ymax) {
            continue;
        }
        if (rect_wholly_in_box(r, bx0, by0, bx1, by1)) {
            full_mass += r->full_mass;
            if (full_mass >= ONE_MASS) {
                free(next_active);
                g_leaves++;
                return 1;
            }
            continue;
        }
        next_active[n_next++] = ridx;
    }

    uint64_t need = ONE_MASS - full_mass;

    if (n_next > 0) {
        uint32_t *v0 = (uint32_t *)malloc((size_t)n_next * sizeof(uint32_t));
        uint32_t *v1 = (uint32_t *)malloc((size_t)n_next * sizeof(uint32_t));
        uint32_t *v2 = (uint32_t *)malloc((size_t)n_next * sizeof(uint32_t));
        uint32_t *v3 = (uint32_t *)malloc((size_t)n_next * sizeof(uint32_t));

        uint64_t s0 = 0, s1 = 0, s2 = 0, s3 = 0;
        for (int i = 0; i < n_next; i++) {
            int ridx = next_active[i];
            uint32_t a = corner_v(ridx, bx0, by0);
            uint32_t b = corner_v(ridx, bx1, by0);
            uint32_t c = corner_v(ridx, bx1, by1);
            uint32_t d = corner_v(ridx, bx0, by1);
            v0[i] = a;
            v1[i] = b;
            v2[i] = c;
            v3[i] = d;
            s0 += (uint64_t)a * (uint64_t)a;
            s1 += (uint64_t)b * (uint64_t)b;
            s2 += (uint64_t)c * (uint64_t)c;
            s3 += (uint64_t)d * (uint64_t)d;
        }

        int certified = 0;
        if (s0 >= need && s1 >= need && s2 >= need && s3 >= need) {
            if (test_split(v0, v1, v2, v3, n_next, need, 0) ||
                test_split(v0, v1, v2, v3, n_next, need, 1)) {
                certified = 1;
            }
        }
        free(v0);
        free(v1);
        free(v2);
        free(v3);

        if (certified) {
            free(next_active);
            g_leaves++;
            return 1;
        }
    }

    int64_t wx = bx1 - bx0;
    int64_t wy = by1 - by0;
    if (depth >= MAX_DEPTH || (wx <= 1 && wy <= 1)) {
        free(next_active);
        return 0;
    }

    int ok = 0;
    if (wx >= wy) {
        int64_t mid = bx0 + wx / 2;
        ok = solve_box(bx0, by0, mid, by1, next_active, n_next, full_mass, depth + 1) &&
             solve_box(mid, by0, bx1, by1, next_active, n_next, full_mass, depth + 1);
    } else {
        int64_t mid = by0 + wy / 2;
        ok = solve_box(bx0, by0, bx1, mid, next_active, n_next, full_mass, depth + 1) &&
             solve_box(bx0, mid, bx1, by1, next_active, n_next, full_mass, depth + 1);
    }
    free(next_active);
    return ok;
}

int main(void) {
    /* Protocol on stdin:
     *   RECTS <nrects> <max_nodes_per_interval>
     *   <ox0> <oy0> <ox1> <oy1> <ix0> <iy0> <ix1> <iy1> <full_mass> <dens_int>  (nrects lines)
     *   Then repeated:
     *   INTERVAL <idx> <c_num> <s_num> <d_den> <eps_num> <bx0> <bx1>
     *   or
     *   CORNER <idx> <ridx> <c_num> <s_num> <d_den> <eps_num> <cx> <cy>
     *   END
     */
    char cmd[32];
    if (scanf("%31s %d %llu", cmd, &g_nrects, (unsigned long long *)&g_max_nodes) != 3 ||
        strcmp(cmd, "RECTS") != 0 || g_nrects <= 0) {
        fprintf(stderr, "Bad RECTS header\n");
        return 2;
    }

    g_rects = (RectData *)calloc((size_t)g_nrects, sizeof(RectData));
    int *all_idx = (int *)malloc((size_t)g_nrects * sizeof(int));
    g_cache = (CacheEntry *)calloc(CACHE_SIZE, sizeof(CacheEntry));
    if (!g_rects || !all_idx || !g_cache) {
        fprintf(stderr, "Allocation failed\n");
        return 3;
    }

    for (int i = 0; i < g_nrects; i++) {
        long long ox0, oy0, ox1, oy1, ix0, iy0, ix1, iy1;
        unsigned long long fm, di;
        if (scanf("%lld %lld %lld %lld %lld %lld %lld %lld %llu %llu",
                  &ox0, &oy0, &ox1, &oy1, &ix0, &iy0, &ix1, &iy1, &fm, &di) != 10) {
            fprintf(stderr, "Bad rect line %d\n", i);
            return 4;
        }
        g_rects[i].ox0 = ox0;
        g_rects[i].oy0 = oy0;
        g_rects[i].ox1 = ox1;
        g_rects[i].oy1 = oy1;
        g_rects[i].ix0 = ix0;
        g_rects[i].iy0 = iy0;
        g_rects[i].ix1 = ix1;
        g_rects[i].iy1 = iy1;
        g_rects[i].full_mass = fm;
        g_rects[i].dens_int = di;
        g_rects[i].has_inward = (ix1 > ix0 && iy1 > iy0 && di > 0) ? 1 : 0;
        all_idx[i] = i;
    }

    while (scanf("%31s", cmd) == 1) {
        if (strcmp(cmd, "END") == 0) break;
        if (strcmp(cmd, "INTERVAL") == 0) {
            int idx;
            long long c_num, s_num, d_den, eps_num, bx0, bx1;
            if (scanf("%d %lld %lld %lld %lld %lld %lld",
                      &idx, &c_num, &s_num, &d_den, &eps_num, &bx0, &bx1) != 7) {
                fprintf(stderr, "Bad INTERVAL line\n");
                return 5;
            }
            g_gen++;
            if (g_gen == 0) {
                memset(g_cache, 0, CACHE_SIZE * sizeof(CacheEntry));
                g_gen = 1;
            }
            build_planes(c_num, s_num, d_den, eps_num);
            g_nodes = 0;
            g_leaves = 0;
            g_aborted = 0;
            int ok = solve_box(bx0, bx0, bx1, bx1, all_idx, g_nrects, 0, 0);
            printf("RES %d %s %llu %llu\n",
                   idx,
                   ok ? "PASS" : (g_aborted ? "ABORT" : "FAIL"),
                   (unsigned long long)g_nodes,
                   (unsigned long long)g_leaves);
            fflush(stdout);
        } else if (strcmp(cmd, "CORNER") == 0) {
            int idx, ridx;
            long long c_num, s_num, d_den, eps_num, cx, cy;
            if (scanf("%d %d %lld %lld %lld %lld %lld %lld",
                      &idx, &ridx, &c_num, &s_num, &d_den, &eps_num, &cx, &cy) != 8) {
                fprintf(stderr, "Bad CORNER line\n");
                return 6;
            }
            g_gen++;
            build_planes(c_num, s_num, d_den, eps_num);
            uint32_t v = corner_v(ridx, cx, cy);
            uint64_t m = (uint64_t)v * (uint64_t)v;
            printf("CORNERRES %d %u %llu\n", idx, v, (unsigned long long)m);
            fflush(stdout);
        } else {
            fprintf(stderr, "Unknown cmd %s\n", cmd);
            return 7;
        }
    }

    free(g_cache);
    free(all_idx);
    free(g_rects);
    return 0;
}
