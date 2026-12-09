/* Lane r1177: a clean-room branch and bound for the capture of a rotated core.
 *
 * Lane r1112's program (written from the certificate's definition for the stage 4 review
 * of jlevy/squares issue 1112), with the square domain [lo, hi]^2 replaced by a rectangle
 * [xlo, xhi] x [ylo, yhi], a CPU limit per job, and the wall-side estimate taken on the
 * edge x = xhi. It shares no code with sqverify-fast or with the source's programs.
 *
 * WHAT IT DECIDES. A measure is a finite sum of uniform densities on axis-parallel
 * rectangles. For a direction with cosine c > 0 and sine s > 0 and a rectangle of centres
 * [xlo, xhi] x [ylo, yhi], it tries to prove that the closed square Q(p) of side B, centre p, sides
 * along u = (c, s) and v = (-s, c), has measure at least T for every p in the box.
 *
 * THE BOUND ON A BOX. Let the box have midpoint m and half-widths dx, dy, and put
 * bu = c dx + s dy, bv = s dx + c dy. Write U = u.(q - m), V = v.(q - m) for a point q.
 * For p = m + d in the box, |u.d| <= bu and |v.d| <= bv, and
 * Q(p) = { |U - u.d| <= B/2, |V - v.d| <= B/2 }. So Q(p) contains
 *   E      = { |U| <= H - bu, |V| <= H - bv }                  (H <= B/2),
 *   right  = { H - bu <= U <= H + u.d, |V| <= H - bv },  left  = its mirror in U,
 *   top    = { H - bv <= V <= H + v.d, |U| <= H - bu },  bottom = its mirror in V,
 * five sets with disjoint interiors. With nodes e_0 = H - bu < e_1 < ... < e_{k-1},
 * let j be the largest index with e_j <= H + u.d. Then the right strip contains the
 * pieces {e_{i-1} <= U <= e_i} for i <= j, and the left strip contains the mirrored
 * pieces for every i with e_i <= 2H - e_{j+1} (because u.d < e_{j+1} - H), or no piece
 * when j = k - 1. Whatever u.d is, right + left is therefore at least
 *   min over j of cumR(j) + cumL(i(j)),
 * where i(j) is computed below by a rigorous comparison. The same holds for top and
 * bottom. A rectangle wholly inside E counts its whole mass, for this box and for every
 * box inside it.
 *
 * AREAS. The area of (rectangle [x0,x1] x [y0,y1]) intersected with a rotated rectangle
 * {ua <= c x + s y <= ub, va <= -s x + c y <= vb} is the integral over x in [x0, x1] of
 * max(0, g(x)), g(x) = min((ub - c x)/s, (vb + s x)/c, y1) - max((ua - c x)/s,
 * (va + s x)/c, y0). g is concave on the line (a minimum of affine functions minus a
 * maximum of affine functions). For nodes a < b and lower bounds ga <= g(a),
 * gb <= g(b), the integral over [a, b] is at least that of max(0, the chord through
 * (a, ga), (b, gb)). Any nodes give a lower bound; the nodes used are the kinks of g, so
 * the bound is the area up to rounding.
 *
 * ROUNDING. Binary64 with IEEE-754 round-to-nearest for + - * /. dn(x) and up(x) are
 * the neighbouring doubles below and above x, so dn(fl(a op b)) <= a op b <= up(fl(a op
 * b)). Every region is defined by doubles (c, s, ua, ub, va, vb) read as exact reals,
 * with its offsets rounded inward and moved a further SL = 4e-15 inward, which covers
 * the difference between the float (c, s) and the exact cosine and sine (each within
 * 2^-53 of it, coordinates at most 8 in size). bu and bv are rounded up and raised by
 * 1e-15. H is a double below B/2. Sums of nonnegative terms are accumulated in
 * round-to-nearest and deflated at the end by (count + 64) 2^-52.
 *
 * MINIMIZE MODE. The threshold starts at a given value and is lowered to (least estimate
 * seen) - tau whenever that is smaller. It never rises, so when the search completes
 * every centre of the domain captures at least the final threshold.
 *
 * A box whose estimate (the same lower-bound routine on Q at a point: the box midpoint,
 * the point of a box on the domain's edge x = xhi, and from depth CORNER_DEPTH
 * the box corners) is below the threshold by more than TOL is reported as a candidate; the driver evaluates that pose
 * in exact rationals and only an exact value below the threshold is a refusal.
 */
#define _POSIX_C_SOURCE 200809L
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define MAXDEPTH 80
#define KMAX 64
#define SL 4e-15
#define TOL 1e-9
#define CORNER_DEPTH 24
#define EPS52 2.220446049250313e-16

typedef struct {
    double x0lo, x0hi, x1lo, x1hi, y0lo, y0hi, y1lo, y1hi, dens_lo, mass_lo;
} Rect;

typedef struct {
    double c, s, ua, ub, va, vb;
} Region;

static Rect *R;
static int NR;
static int *ARENA;

static inline double dn(double x) {
    union { double d; uint64_t u; } v;
    v.d = x;
    if (x > 0) v.u -= 1;
    else if (x < 0) v.u += 1;
    else v.u = 0x8000000000000001ULL;
    return v.d;
}
static inline double up(double x) {
    union { double d; uint64_t u; } v;
    v.d = x;
    if (x > 0) v.u += 1;
    else if (x < 0) v.u -= 1;
    else v.u = 1ULL;
    return v.d;
}
static inline double dmin(double a, double b) { return a < b ? a : b; }
static inline double dmax(double a, double b) { return a > b ? a : b; }

/* A lower bound on g(x) for the region and the inner rectangle rows y0, y1. x >= 0. */
static inline double g_lo(const Region *g, double x, double y0, double y1) {
    double cx = g->c * x, sx = g->s * x;
    double top1 = dn(dn(g->ub - up(cx)) / g->s);
    double top2 = dn(dn(g->vb + dn(sx)) / g->c);
    double bot1 = up(up(g->ua - dn(cx)) / g->s);
    double bot2 = up(up(g->va + up(sx)) / g->c);
    double top = dmin(dmin(top1, top2), y1);
    double bot = dmax(dmax(bot1, bot2), y0);
    return dn(top - bot);
}

/* A lower bound on the area of region ∩ [x0,x1] x [y0,y1] (the inner rectangle). */
static double area_lo(const Region *g, double x0, double x1, double y0, double y1) {
    if (!(g->ua < g->ub && g->va < g->vb) || !(x0 < x1 && y0 < y1)) return 0.0;
    double c = g->c, s = g->s;
    /* quick rejects; returning 0 is always a lower bound */
    if (c * x0 + s * y0 >= g->ub || c * x1 + s * y1 <= g->ua) return 0.0;
    if (c * y0 - s * x1 >= g->vb || c * y1 - s * x0 <= g->va) return 0.0;
    double a = dmax(x0, c * g->ua - s * g->vb - 1e-9);
    double b = dmin(x1, c * g->ub - s * g->va + 1e-9);
    if (!(a < b)) return 0.0;
    double nodes[16];
    int n = 0;
    nodes[n++] = a;
    double cand[10];
    cand[0] = c * g->ub - s * g->vb;
    cand[1] = c * g->ua - s * g->va;
    cand[2] = (g->ub - s * y0) / c;
    cand[3] = (g->ub - s * y1) / c;
    cand[4] = (g->ua - s * y0) / c;
    cand[5] = (g->ua - s * y1) / c;
    cand[6] = (c * y0 - g->vb) / s;
    cand[7] = (c * y1 - g->vb) / s;
    cand[8] = (c * y0 - g->va) / s;
    cand[9] = (c * y1 - g->va) / s;
    for (int i = 0; i < 10; i++) {
        double v = cand[i];
        if (v > a && v < b) {
            int j = n;
            while (j > 1 && nodes[j - 1] > v) {
                nodes[j] = nodes[j - 1];
                j--;
            }
            nodes[j] = v;
            n++;
        }
    }
    nodes[n++] = b;
    double total = 0.0;
    double gp = g_lo(g, nodes[0], y0, y1);
    for (int i = 1; i < n; i++) {
        double gq = g_lo(g, nodes[i], y0, y1);
        double w = nodes[i] - nodes[i - 1];
        if (w > 0) {
            if (gp >= 0 && gq >= 0) total += w * (0.5 * (gp + gq));
            else if (gp < 0 && gq > 0) total += w * (0.5 * (gq * gq / (gq - gp)));
            else if (gq < 0 && gp > 0) total += w * (0.5 * (gp * gp / (gp - gq)));
        }
        gp = gq;
    }
    return total * (1.0 - 64 * EPS52);
}

typedef struct {
    double c, s, H, hh, xlo, xhi, ylo, yhi, T, maxcpu, t0;
    int kmax;
    long maxboxes;
    long boxes, accepted, strips_tried, strips_won;
    int maxdepth, status; /* 0 decided, 1 candidate, 2 depth, 3 budget (boxes or CPU) */
    double least_bound, least_est, est_x, est_y, cand_x, cand_y, cand_est;
    double stuck_x, stuck_y;
    int single; /* box mode: bound one box, no recursion */
    double box_ebound, box_bound;
    int minimize; /* minimize mode: the threshold follows the least estimate down */
    double tau;
} Job;

/* The estimate of the capture at (px, py): a lower bound within rounding of it. */
static double estimate(const Job *J, const int *act, int nact, double inside, double px,
                       double py) {
    double c = J->c, s = J->s;
    Region q;
    q.c = c;
    q.s = s;
    double pu_lo = dn(dn(c * px) + dn(s * py)), pu_hi = up(up(c * px) + up(s * py));
    double pv_lo = dn(dn(c * py) - up(s * px)), pv_hi = up(up(c * py) - dn(s * px));
    q.ub = dn(dn(J->H + pu_lo) - SL);
    q.ua = up(up(-J->H + pu_hi) + SL);
    q.vb = dn(dn(J->H + pv_lo) - SL);
    q.va = up(up(-J->H + pv_hi) + SL);
    double total = inside;
    for (int i = 0; i < nact; i++) {
        const Rect *r = &R[act[i]];
        total += r->dens_lo * area_lo(&q, r->x0hi, r->x1lo, r->y0hi, r->y1lo);
    }
    return total * (1.0 - (nact + 64) * EPS52);
}

static void note_est(Job *J, double e, double x, double y) {
    if (e < J->least_est) {
        J->least_est = e;
        J->est_x = x;
        J->est_y = y;
    }
    /* minimize mode: T only falls, so a box accepted earlier, at a bound at least the T
     * of that moment, has a bound at least the final T */
    if (J->minimize && e - J->tau < J->T) J->T = e - J->tau;
}

static double cpu_seconds(void);

/* Returns 1 when the whole box is proved, 0 when the direction must stop. */
static int solve(Job *J, double xa, double xb, double ya, double yb, const int *pact,
                 int npact, double inside, int depth) {
    if (J->status) return 0;
    J->boxes++;
    if (depth > J->maxdepth) J->maxdepth = depth;
    double c = J->c, s = J->s;
    double px = 0.5 * (xa + xb), py = 0.5 * (ya + yb);
    double dx = dmax(up(xb - px), up(px - xa)), dy = dmax(up(yb - py), up(py - ya));
    double bu = up(up(up(c * dx) + up(s * dy)) + 1e-15);
    double bv = up(up(up(s * dx) + up(c * dy)) + 1e-15);
    double pu_lo = dn(dn(c * px) + dn(s * py)), pu_hi = up(up(c * px) + up(s * py));
    double pv_lo = dn(dn(c * py) - up(s * px)), pv_hi = up(up(c * py) - dn(s * px));
    double eu0 = dn(J->H - bu), ev0 = dn(J->H - bv);
    int have_e = eu0 > 0 && ev0 > 0;
    Region E;
    E.c = c;
    E.s = s;
    E.ub = dn(dn(eu0 + pu_lo) - SL);
    E.ua = up(up(-eu0 + pu_hi) + SL);
    E.vb = dn(dn(ev0 + pv_lo) - SL);
    E.va = up(up(-ev0 + pv_hi) + SL);

    /* classify the parent's active rectangles */
    int *act = ARENA + (size_t)depth * NR;
    int nact = 0;
    double ext = J->hh * (c + s) + 1e-12;
    double ureach = J->hh + bu + 1e-12, vreach = J->hh + bv + 1e-12;
    for (int i = 0; i < npact; i++) {
        const Rect *r = &R[pact[i]];
        double X0 = r->x0lo, X1 = r->x1hi, Y0 = r->y0lo, Y1 = r->y1hi;
        /* outside every square of the box: dropped (dropping is always sound) */
        if (X0 > px + dx + ext || X1 < px - dx - ext || Y0 > py + dy + ext ||
            Y1 < py - dy - ext)
            continue;
        if (c * X0 + s * Y0 > pu_hi + ureach || c * X1 + s * Y1 < pu_lo - ureach) continue;
        if (c * Y0 - s * X1 > pv_hi + vreach || c * Y1 - s * X0 < pv_lo - vreach) continue;
        /* inside E, rigorously: its whole mass, here and in every box inside this one */
        if (have_e && up(up(c * X1) + up(s * Y1)) <= E.ub &&
            dn(dn(c * X0) + dn(s * Y0)) >= E.ua && up(up(c * Y1) - dn(s * X0)) <= E.vb &&
            dn(dn(c * Y0) - up(s * X1)) >= E.va) {
            inside += r->mass_lo;
            continue;
        }
        act[nact++] = pact[i];
    }

    if (have_e) {
        double ebound = inside;
        for (int i = 0; i < nact; i++) {
            const Rect *r = &R[act[i]];
            ebound += r->dens_lo * area_lo(&E, r->x0hi, r->x1lo, r->y0hi, r->y1lo);
        }
        ebound *= 1.0 - (NR + nact + 64) * EPS52;
        if (J->single) J->box_ebound = J->box_bound = ebound;
        if (!J->single && ebound >= J->T) {
            J->accepted++;
            if (ebound < J->least_bound) J->least_bound = ebound;
            return 1;
        }
        double est = estimate(J, act, nact, inside, px, py);
        note_est(J, est, px, py);
        if (!J->single && !J->minimize && est < J->T - TOL) {
            J->status = 1;
            J->cand_x = px;
            J->cand_y = py;
            J->cand_est = est;
            return 0;
        }
        if (!J->single && xb >= J->xhi) {
            double wx = xb, wy = py;
            double ew = estimate(J, act, nact, inside, wx, wy);
            note_est(J, ew, wx, wy);
            if (!J->minimize && ew < J->T - TOL) {
                J->status = 1;
                J->cand_x = wx;
                J->cand_y = wy;
                J->cand_est = ew;
                return 0;
            }
        }
        /* strips: choose the number of pieces from what they could recover */
        double gap = J->T - ebound, loss = est - ebound;
        int k = 0;
        for (int kk = 2; kk <= J->kmax; kk *= 2) {
            if ((1.0 - 1.0 / kk) * loss >= 1.05 * gap) {
                k = kk;
                break;
            }
        }
        if (J->single) k = J->kmax >= 2 ? J->kmax : 0;
        while (k) {
            J->strips_tried++;
            double du = dn(2.0 * bu / k) * (1.0 - 1e-12), dv = dn(2.0 * bv / k) * (1.0 - 1e-12);
            double eu[KMAX], ev[KMAX];
            int ok = du > 0 && dv > 0;
            for (int j = 0; j < k; j++) {
                eu[j] = eu0 + j * du;
                ev[j] = ev0 + j * dv;
                if (j && !(eu[j] > eu[j - 1] && ev[j] > ev[j - 1])) ok = 0;
            }
            if (!ok) break;
            double mR[KMAX], mL[KMAX], mT[KMAX], mB[KMAX];
            for (int j = 0; j < k; j++) mR[j] = mL[j] = mT[j] = mB[j] = 0.0;
            Region P;
            P.c = c;
            P.s = s;
            long terms = 0;
            for (int i = 0; i < nact; i++) {
                const Rect *r = &R[act[i]];
                double x0 = r->x0hi, x1 = r->x1lo, y0 = r->y0hi, y1 = r->y1lo;
                if (!(x0 < x1 && y0 < y1)) continue;
                double umin = c * x0 + s * y0, umax = c * x1 + s * y1;
                double vmin = c * y0 - s * x1, vmax = c * y1 - s * x0;
                /* right and left pieces share E's V range */
                if (vmax > E.va && vmin < E.vb) {
                    P.va = E.va;
                    P.vb = E.vb;
                    for (int j = 1; j < k; j++) {
                        double a0 = up(up(eu[j - 1] + pu_hi) + SL), a1 = dn(dn(eu[j] + pu_lo) - SL);
                        if (umax > a0 && umin < a1) {
                            P.ua = a0;
                            P.ub = a1;
                            mR[j] += r->dens_lo * area_lo(&P, x0, x1, y0, y1);
                            terms++;
                        }
                        a0 = up(up(-eu[j] + pu_hi) + SL);
                        a1 = dn(dn(-eu[j - 1] + pu_lo) - SL);
                        if (umax > a0 && umin < a1) {
                            P.ua = a0;
                            P.ub = a1;
                            mL[j] += r->dens_lo * area_lo(&P, x0, x1, y0, y1);
                            terms++;
                        }
                    }
                }
                if (umax > E.ua && umin < E.ub) {
                    P.ua = E.ua;
                    P.ub = E.ub;
                    for (int j = 1; j < k; j++) {
                        double a0 = up(up(ev[j - 1] + pv_hi) + SL), a1 = dn(dn(ev[j] + pv_lo) - SL);
                        if (vmax > a0 && vmin < a1) {
                            P.va = a0;
                            P.vb = a1;
                            mT[j] += r->dens_lo * area_lo(&P, x0, x1, y0, y1);
                            terms++;
                        }
                        a0 = up(up(-ev[j] + pv_hi) + SL);
                        a1 = dn(dn(-ev[j - 1] + pv_lo) - SL);
                        if (vmax > a0 && vmin < a1) {
                            P.va = a0;
                            P.vb = a1;
                            mB[j] += r->dens_lo * area_lo(&P, x0, x1, y0, y1);
                            terms++;
                        }
                    }
                }
            }
            /* cumulative masses, then the minimum over the shift's piece */
            double cR[KMAX], cL[KMAX], cT[KMAX], cB[KMAX];
            cR[0] = cL[0] = cT[0] = cB[0] = 0.0;
            for (int j = 1; j < k; j++) {
                cR[j] = cR[j - 1] + mR[j];
                cL[j] = cL[j - 1] + mL[j];
                cT[j] = cT[j - 1] + mT[j];
                cB[j] = cB[j - 1] + mB[j];
            }
            double best_u = INFINITY, best_v = INFINITY;
            for (int j = 0; j < k; j++) {
                int iu = 0, iv = 0;
                if (j < k - 1) {
                    double limu = dn(2.0 * J->H - eu[j + 1]), limv = dn(2.0 * J->H - ev[j + 1]);
                    while (iu + 1 < k && eu[iu + 1] <= limu) iu++;
                    while (iv + 1 < k && ev[iv + 1] <= limv) iv++;
                    if (!(eu[0] <= limu)) iu = 0;
                    if (!(ev[0] <= limv)) iv = 0;
                }
                /* the right strip holds pieces 1..j, the left strip pieces 1..iu */
                double su = cR[j] + cL[iu], sv = cT[j] + cB[iv];
                if (su < best_u) best_u = su;
                if (sv < best_v) best_v = sv;
            }
            double bound = (ebound + best_u + best_v) * (1.0 - (terms + 64) * EPS52);
            if (J->single) {
                J->box_bound = bound;
                break;
            }
            if (bound >= J->T) {
                J->accepted++;
                J->strips_won++;
                if (bound < J->least_bound) J->least_bound = bound;
                return 1;
            }
            /* one more try with twice the pieces if that could still close the gap */
            double got = bound - ebound;
            if (2 * k <= J->kmax && got > 0 && got * (2.0 * k - 1) / (2.0 * k - 2) >= gap) k *= 2;
            else break;
        }
        /* a small box that still fails: look at its corners, so that a box straddling the
         * level set of the threshold yields a candidate instead of a descent to the depth
         * limit along centres that all lie on the high side */
        if (!J->single && depth >= CORNER_DEPTH) {
            double qx[4] = {xa, xb, xa, xb}, qy[4] = {ya, ya, yb, yb};
            for (int q = 0; q < 4; q++) {
                double eq = estimate(J, act, nact, inside, qx[q], qy[q]);
                note_est(J, eq, qx[q], qy[q]);
                if (!J->minimize && eq < J->T - TOL) {
                    J->status = 1;
                    J->cand_x = qx[q];
                    J->cand_y = qy[q];
                    J->cand_est = eq;
                    return 0;
                }
            }
        }
    }

    if (J->single) return 0;
    if (depth >= MAXDEPTH) {
        J->status = 2;
        J->stuck_x = px;
        J->stuck_y = py;
        return 0;
    }
    if (J->boxes >= J->maxboxes || ((J->boxes & 1023) == 0 && J->maxcpu > 0 && cpu_seconds() - J->t0 > J->maxcpu)) {
        J->status = 3;
        J->stuck_x = px;
        J->stuck_y = py;
        return 0;
    }
    /* bisect the longer side, the half nearer the wall first */
    if (xb - xa >= yb - ya) {
        if (!(px > xa && px < xb)) {
            J->status = 2;
            J->stuck_x = px;
            J->stuck_y = py;
            return 0;
        }
        if (!solve(J, px, xb, ya, yb, act, nact, inside, depth + 1)) return 0;
        return solve(J, xa, px, ya, yb, act, nact, inside, depth + 1);
    }
    if (!(py > ya && py < yb)) {
        J->status = 2;
        J->stuck_x = px;
        J->stuck_y = py;
        return 0;
    }
    if (!solve(J, xa, xb, py, yb, act, nact, inside, depth + 1)) return 0;
    return solve(J, xa, xb, ya, py, act, nact, inside, depth + 1);
}

static double cpu_seconds(void) {
    struct timespec ts;
    clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &ts);
    return ts.tv_sec + ts.tv_nsec * 1e-9;
}

int main(int argc, char **argv) {
    if (argc != 2) {
        fprintf(stderr, "usage: r1177_bnb MEASURE.bin < jobs\n");
        return 2;
    }
    FILE *f = fopen(argv[1], "rb");
    if (!f) return 2;
    int32_t n;
    if (fread(&n, sizeof n, 1, f) != 1 || n <= 0) return 2;
    NR = n;
    R = malloc(sizeof(Rect) * (size_t)n);
    if (fread(R, sizeof(Rect), (size_t)n, f) != (size_t)n) return 2;
    fclose(f);
    ARENA = malloc(sizeof(int) * (size_t)NR * (MAXDEPTH + 3));
    int *all = malloc(sizeof(int) * (size_t)NR);
    for (int i = 0; i < NR; i++) all[i] = i;

    char line[4096], mode[32];
    while (fgets(line, sizeof line, stdin)) {
        Job J;
        memset(&J, 0, sizeof J);
        int r, pos = 0;
        if (sscanf(line, "%31s %d %n", mode, &r, &pos) < 2) continue;
        char *p = line + pos, *e;
        J.c = strtod(p, &e); p = e;
        J.s = strtod(p, &e); p = e;
        J.H = strtod(p, &e); p = e;
        J.hh = strtod(p, &e); p = e;
        J.xlo = strtod(p, &e); p = e;
        J.xhi = strtod(p, &e); p = e;
        J.ylo = strtod(p, &e); p = e;
        J.yhi = strtod(p, &e); p = e;
        if (!(J.c > 0 && J.s > 0 && J.H > 0 && J.hh >= J.H && J.xlo < J.xhi && J.ylo < J.yhi)) {
            printf("{\"r\": %d, \"status\": \"BAD_JOB\"}\n", r);
            fflush(stdout);
            continue;
        }
        J.least_bound = INFINITY;
        J.least_est = INFINITY;
        double t0 = cpu_seconds();
        J.t0 = t0;
        if (!strcmp(mode, "decide") || !strcmp(mode, "minimize")) {
            J.T = strtod(p, &e); p = e;
            J.kmax = (int)strtol(p, &e, 10); p = e;
            J.maxboxes = strtol(p, &e, 10); p = e;
            J.maxcpu = strtod(p, &e); p = e;
            if (!strcmp(mode, "minimize")) {
                J.minimize = 1;
                J.tau = strtod(p, &e);
            }
            if (J.kmax > KMAX) J.kmax = KMAX;
            int ok = solve(&J, J.xlo, J.xhi, J.ylo, J.yhi, all, NR, 0.0, 0);
            const char *st = ok ? "DECIDED" : J.status == 1 ? "CANDIDATE" : J.status == 2 ? "DEPTH" : "BUDGET";
            printf("{\"r\": %d, \"status\": \"%s\", \"boxes\": %ld, \"accepted\": %ld, "
                   "\"strips_tried\": %ld, \"strips_won\": %ld, \"maxdepth\": %d, "
                   "\"final_T\": \"%a\", "
                   "\"least_bound\": \"%a\", \"least_est\": \"%a\", \"est_x\": \"%a\", \"est_y\": \"%a\", "
                   "\"cand_x\": \"%a\", \"cand_y\": \"%a\", \"cand_est\": \"%a\", "
                   "\"stuck_x\": \"%a\", \"stuck_y\": \"%a\", \"cpu\": %.3f}\n",
                   r, st, J.boxes, J.accepted, J.strips_tried, J.strips_won, J.maxdepth, J.T,
                   J.least_bound, J.least_est, J.est_x, J.est_y, J.cand_x, J.cand_y, J.cand_est,
                   J.stuck_x, J.stuck_y, cpu_seconds() - t0);
        } else if (!strcmp(mode, "scan")) {
            /* estimates on the edges x = xhi and x = xlo and the middle line, m + 1 points in y each */
            long m = strtol(p, &e, 10);
            double xs[3] = {J.xhi, J.xlo, 0.5 * (J.xlo + J.xhi)};
            for (int q = 0; q < 3; q++) {
                for (long i = 0; i <= m; i++) {
                    double y = J.ylo + (J.yhi - J.ylo) * ((double)i / (double)m);
                    if (y > J.yhi) y = J.yhi;
                    note_est(&J, estimate(&J, all, NR, 0.0, xs[q], y), xs[q], y);
                }
            }
            printf("{\"r\": %d, \"status\": \"SCANNED\", \"points\": %ld, \"least_est\": \"%a\", \"est_x\": \"%a\", "
                   "\"est_y\": \"%a\", \"cpu\": %.3f}\n",
                   r, 3 * (m + 1), J.least_est, J.est_x, J.est_y, cpu_seconds() - t0);
        } else if (!strcmp(mode, "box")) {
            /* the bound of one box [xa, xb] x [ya, yb] with k pieces, for the self-test */
            double xa = strtod(p, &e); p = e;
            double xb = strtod(p, &e); p = e;
            double ya = strtod(p, &e); p = e;
            double yb = strtod(p, &e); p = e;
            J.kmax = (int)strtol(p, &e, 10);
            if (J.kmax > KMAX) J.kmax = KMAX;
            J.single = 1;
            J.T = INFINITY;
            J.maxboxes = 1;
            J.box_ebound = J.box_bound = 0.0;
            solve(&J, xa, xb, ya, yb, all, NR, 0.0, 0);
            printf("{\"r\": %d, \"status\": \"BOX\", \"ebound\": \"%a\", \"bound\": \"%a\"}\n", r, J.box_ebound,
                   J.box_bound);
        } else if (!strcmp(mode, "pose")) {
            double x = strtod(p, &e); p = e;
            double y = strtod(p, &e);
            printf("{\"r\": %d, \"status\": \"POSE\", \"x\": \"%a\", \"y\": \"%a\", \"est\": \"%a\"}\n", r, x, y,
                   estimate(&J, all, NR, 0.0, x, y));
        } else {
            printf("{\"r\": %d, \"status\": \"BAD_MODE\"}\n", r);
        }
        fflush(stdout);
    }
    return 0;
}
