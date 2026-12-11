/* Lane r1185: a clean-room branch and bound for the capture of a rotated core.
 *
 * This repository's r1177_bnb.c (lane r1112's program, written from a certificate's
 * definition for the stage 4 review of jlevy/squares issue 1112 and reused for issue
 * 1177), changed in four places for issue 1185:
 *   - the bound on a box is the Brunn-Minkowski bound below, from the four corners of
 *     the box, in place of the earlier inner region with strips of pieces;
 *   - SL is 1e-14, for coordinates up to 14 (see ROUNDING);
 *   - a box that cannot be proved is recorded in a bounding box and the search goes on,
 *     where the earlier program stopped at the first candidate (see FAILURES);
 *   - a "cell" line restricts the rectangles a job looks at to those within reach.
 * It shares no code with sqverify-fast or with the source's programs.
 *
 * WHAT IT DECIDES. A measure is a finite sum of uniform densities on axis-parallel
 * rectangles. For a direction with cosine c > 0 and sine s > 0 and a rectangle of centres
 * [xlo, xhi] x [ylo, yhi], it tries to prove that the closed square Q(p) of side B, centre p, sides
 * along u = (c, s) and v = (-s, c), has measure at least T for every p in the box.
 *
 * THE BOUND ON A BOX. Let the box have midpoint m and half-widths dx, dy, and put
 * bu = c dx + s dy, bv = s dx + c dy. For p = m + d in the box, |u.d| <= bu and
 * |v.d| <= bv, so Q(p) contains E = { |u.(q - m)| <= H - bu, |v.(q - m)| <= H - bv }
 * (H <= B/2). A rectangle wholly inside E counts its whole mass, for this box and for
 * every box inside it. For every other rectangle R the bound uses the Brunn-Minkowski
 * inequality. Let p_1..p_4 be the corners of the box and K_j = R ∩ Q(p_j). A centre p
 * of the box is a convex combination sum l_j p_j, and since R and Q are convex,
 * sum l_j K_j lies in R ∩ Q(p). If every K_j has positive area, Brunn-Minkowski in the
 * plane gives sqrt(area(R ∩ Q(p))) >= sum l_j sqrt(area K_j) >= sum l_j s_j for any
 * lower bounds 0 <= s_j <= sqrt(area K_j), and x^2 >= 2 g x - g^2 for every real g gives
 *   area(R ∩ Q(p)) >= sum l_j (2 g s_j - g^2).
 * With g the mean of the s_j, summing density times this over the rectangles gives an
 * affine function of (l_j), whose least value over the box is at a corner:
 *   capture(p) >= inside + min_j G_j,   G_j = sum_R dens_R (2 g_R s_Rj - g_R^2).
 * A rectangle with a zero lower bound at some corner contributes nothing. Each density
 * is replaced by a double below it, which only lowers the measure.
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
 * with its offsets rounded inward and moved a further SL = 1e-14 inward. The float c and
 * s are each within 2^-53 of the exact cosine and sine, coordinates here are in [0, 14],
 * so for a point q of the board and a centre p the float form c x + s y differs from the
 * exact one by at most 2 * 14 * 2^-53 < 3.2e-15 at q and as much at p, 6.4e-15 together,
 * below SL. bu and bv are rounded up and raised by 1e-15. H is a double below B/2. Sums
 * of nonnegative terms are accumulated in round-to-nearest and deflated at the end by
 * (count + 64) 2^-52. In G_j the square roots are rounded down, 2 g s_j down and g^2 up;
 * the products with the density are summed by sign, the positive sum deflated and the
 * negative sum inflated by the same factor.
 *
 * FAILURES. A box counts as proved only when its bound is at least T. A box is given up,
 * and added to the job's bounding box of failures, when (i) its longer side is at most
 * `failsize` and the estimate at one of its corners is below T + slack, (ii) halving it would
 * go below `minside`, (iii) the depth limit is reached, or (iv) the job's box budget is
 * spent, in which case every later box is given up at once. The job reports DECIDED when
 * nothing was given up, else PARTIAL with the bounding box [fx0, fx1] x [fy0, fy1] of
 * everything given up: every centre of the job's box outside that bounding box lies in a
 * proved box. Giving a box up never proves anything, so no choice of failsize, slack,
 * minside or budget can make the program accept more.
 *
 * The estimate is the same lower-bound routine on Q at a point. The least estimate seen,
 * the least one over proved boxes, and their places are reported; the driver evaluates such poses in exact rationals, and only
 * an exact value below the threshold refutes anything.
 */
#define _POSIX_C_SOURCE 200809L
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define MAXDEPTH 80
#define SL 1e-14
#define REACH 0.75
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
    double c, s, H, hh, xlo, xhi, ylo, yhi, T, t0;
    long maxboxes;
    long boxes, accepted;
    int maxdepth;
    double least_bound, least_est, est_x, est_y;
    double acc_est, acc_x, acc_y; /* the least corner estimate over proved boxes */
    double minside, failsize, slack; /* see FAILURES */
    long nfail, nfail_est, nfail_small, nfail_budget;
    double fx0, fx1, fy0, fy1;
    int single; /* box mode: bound one box, no recursion */
    double box_ebound, box_bound;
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
}

static double cpu_seconds(void);

/* The box is given up: it joins the bounding box of failures and proves nothing. */
static void give_up(Job *J, double xa, double xb, double ya, double yb) {
    J->nfail++;
    if (xa < J->fx0) J->fx0 = xa;
    if (xb > J->fx1) J->fx1 = xb;
    if (ya < J->fy0) J->fy0 = ya;
    if (yb > J->fy1) J->fy1 = yb;
}

/* The region of the core centred at (px, py), offsets rounded inward (as in estimate). */
static void core_region(const Job *J, double px, double py, Region *q) {
    double c = J->c, s = J->s;
    q->c = c;
    q->s = s;
    double pu_lo = dn(dn(c * px) + dn(s * py)), pu_hi = up(up(c * px) + up(s * py));
    double pv_lo = dn(dn(c * py) - up(s * px)), pv_hi = up(up(c * py) - dn(s * px));
    q->ub = dn(dn(J->H + pu_lo) - SL);
    q->ua = up(up(-J->H + pu_hi) + SL);
    q->vb = dn(dn(J->H + pv_lo) - SL);
    q->va = up(up(-J->H + pv_hi) + SL);
}

/* Proves the box, or gives up the parts of it that it cannot prove. */
static void solve(Job *J, double xa, double xb, double ya, double yb, const int *pact,
                  int npact, double inside, int depth) {
    if (!J->single && J->boxes >= J->maxboxes) {
        J->nfail_budget++;
        give_up(J, xa, xb, ya, yb);
        return;
    }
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

    /* the four corners: captures there, and the Brunn-Minkowski sums G_j */
    const double qx[4] = {xa, xb, xa, xb}, qy[4] = {ya, ya, yb, yb};
    Region Q[4];
    for (int j = 0; j < 4; j++) core_region(J, qx[j], qy[j], &Q[j]);
    double cap[4] = {0, 0, 0, 0}, pos[4] = {0, 0, 0, 0}, neg[4] = {0, 0, 0, 0};
    for (int i = 0; i < nact; i++) {
        const Rect *r = &R[act[i]];
        double a[4];
        int all_positive = 1;
        for (int j = 0; j < 4; j++) {
            a[j] = area_lo(&Q[j], r->x0hi, r->x1lo, r->y0hi, r->y1lo);
            cap[j] += r->dens_lo * a[j];
            if (!(a[j] > 0)) all_positive = 0;
        }
        if (!all_positive) continue;
        double sq[4];
        for (int j = 0; j < 4; j++) sq[j] = dn(sqrt(a[j]));
        double g = 0.25 * (sq[0] + sq[1] + sq[2] + sq[3]);
        double g2 = up(g * g);
        for (int j = 0; j < 4; j++) {
            double term = dn(dn(2.0 * g * sq[j]) - g2);
            double v = r->dens_lo * term;
            if (v >= 0) pos[j] += v;
            else neg[j] -= v;
        }
    }
    double deflate = 1.0 - (NR + nact + 64) * EPS52, inflate = 1.0 + (NR + nact + 64) * EPS52;
    double bound = INFINITY, low = INFINITY;
    int lowj = 0;
    for (int j = 0; j < 4; j++) {
        double gj = dn(dn((inside + pos[j]) * deflate) - up(neg[j] * inflate));
        if (gj < bound) bound = gj;
        double ej = (inside + cap[j]) * deflate;
        if (ej < low) {
            low = ej;
            lowj = j;
        }
    }
    note_est(J, low, qx[lowj], qy[lowj]);
    if (J->single) {
        J->box_ebound = J->box_bound = bound;
        return;
    }
    if (bound >= J->T) {
        J->accepted++;
        if (bound < J->least_bound) J->least_bound = bound;
        if (low < J->acc_est) {
            J->acc_est = low;
            J->acc_x = qx[lowj];
            J->acc_y = qy[lowj];
        }
        return;
    }
    if (dmax(xb - xa, yb - ya) <= J->failsize && low < J->T + J->slack) {
        J->nfail_est++;
        give_up(J, xa, xb, ya, yb);
        return;
    }
    if (depth >= MAXDEPTH || 0.5 * dmax(xb - xa, yb - ya) < J->minside) {
        J->nfail_small++;
        give_up(J, xa, xb, ya, yb);
        return;
    }
    /* bisect the longer side */
    if (xb - xa >= yb - ya) {
        if (!(px > xa && px < xb)) {
            J->nfail_small++;
            give_up(J, xa, xb, ya, yb);
            return;
        }
        solve(J, px, xb, ya, yb, act, nact, inside, depth + 1);
        solve(J, xa, px, ya, yb, act, nact, inside, depth + 1);
        return;
    }
    if (!(py > ya && py < yb)) {
        J->nfail_small++;
        give_up(J, xa, xb, ya, yb);
        return;
    }
    solve(J, xa, xb, py, yb, act, nact, inside, depth + 1);
    solve(J, xa, xb, ya, py, act, nact, inside, depth + 1);
}

static double cpu_seconds(void) {
    struct timespec ts;
    clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &ts);
    return ts.tv_sec + ts.tv_nsec * 1e-9;
}

int main(int argc, char **argv) {
    if (argc != 2) {
        fprintf(stderr, "usage: r1185_bnb MEASURE.bin < jobs\n");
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
    int nall = NR;
    double cellx0 = -INFINITY, cellx1 = INFINITY, celly0 = -INFINITY, celly1 = INFINITY;
    for (int i = 0; i < NR; i++) all[i] = i;

    char line[4096], mode[32];
    while (fgets(line, sizeof line, stdin)) {
        Job J;
        memset(&J, 0, sizeof J);
        int r, pos = 0;
        if (sscanf(line, "%31s %d %n", mode, &r, &pos) < 2) continue;
        char *p = line + pos, *e;
        if (!strcmp(mode, "cell")) {
            /* later jobs look only at rectangles within REACH of [x0, x1] x [y0, y1]; a
             * rectangle left out only lowers a bound. REACH exceeds the half-diagonal of a
             * unit square, and a job's box must lie in the cell (checked per job). */
            double x0 = strtod(p, &e); p = e;
            double x1 = strtod(p, &e); p = e;
            double y0 = strtod(p, &e); p = e;
            double y1 = strtod(p, &e);
            cellx0 = x0;
            cellx1 = x1;
            celly0 = y0;
            celly1 = y1;
            nall = 0;
            for (int i = 0; i < NR; i++) {
                if (R[i].x0lo > x1 + REACH || R[i].x1hi < x0 - REACH || R[i].y0lo > y1 + REACH ||
                    R[i].y1hi < y0 - REACH)
                    continue;
                all[nall++] = i;
            }
            printf("{\"r\": %d, \"status\": \"CELL\", \"rectangles\": %d}\n", r, nall);
            fflush(stdout);
            continue;
        }
        J.c = strtod(p, &e); p = e;
        J.s = strtod(p, &e); p = e;
        J.H = strtod(p, &e); p = e;
        J.hh = strtod(p, &e); p = e;
        J.xlo = strtod(p, &e); p = e;
        J.xhi = strtod(p, &e); p = e;
        J.ylo = strtod(p, &e); p = e;
        J.yhi = strtod(p, &e); p = e;
        if (!(J.c > 0 && J.s > 0 && J.H > 0 && J.hh >= J.H && J.hh <= 0.5 && J.xlo < J.xhi && J.ylo < J.yhi &&
              J.xlo >= cellx0 && J.xhi <= cellx1 && J.ylo >= celly0 && J.yhi <= celly1)) {
            printf("{\"r\": %d, \"status\": \"BAD_JOB\"}\n", r);
            fflush(stdout);
            continue;
        }
        J.least_bound = INFINITY;
        J.least_est = INFINITY;
        J.acc_est = INFINITY;
        double t0 = cpu_seconds();
        J.t0 = t0;
        J.fx0 = J.fy0 = INFINITY;
        J.fx1 = J.fy1 = -INFINITY;
        if (!strcmp(mode, "decide")) {
            J.T = strtod(p, &e); p = e;
            J.maxboxes = strtol(p, &e, 10); p = e;
            J.minside = strtod(p, &e); p = e;
            J.failsize = strtod(p, &e); p = e;
            J.slack = strtod(p, &e);
            if (!(J.minside > 0 && J.failsize >= 0 && J.maxboxes > 0)) {
                printf("{\"r\": %d, \"status\": \"BAD_JOB\"}\n", r);
                fflush(stdout);
                continue;
            }
            solve(&J, J.xlo, J.xhi, J.ylo, J.yhi, all, nall, 0.0, 0);
            const char *st = J.nfail == 0 ? "DECIDED" : "PARTIAL";
            printf("{\"r\": %d, \"status\": \"%s\", \"boxes\": %ld, \"accepted\": %ld, "
                   "\"maxdepth\": %d, "
                   "\"nfail\": %ld, \"nfail_est\": %ld, \"nfail_small\": %ld, \"nfail_budget\": %ld, "
                   "\"fx0\": \"%a\", \"fx1\": \"%a\", \"fy0\": \"%a\", \"fy1\": \"%a\", "
                   "\"least_bound\": \"%a\", \"least_est\": \"%a\", \"est_x\": \"%a\", \"est_y\": \"%a\", "
                   "\"acc_est\": \"%a\", \"acc_x\": \"%a\", \"acc_y\": \"%a\", "
                   "\"cpu\": %.3f}\n",
                   r, st, J.boxes, J.accepted, J.maxdepth, J.nfail,
                   J.nfail_est, J.nfail_small, J.nfail_budget, J.fx0, J.fx1, J.fy0, J.fy1,
                   J.least_bound, J.least_est, J.est_x, J.est_y, J.acc_est, J.acc_x, J.acc_y,
                   cpu_seconds() - t0);
        } else if (!strcmp(mode, "box")) {
            /* the bound of one box [xa, xb] x [ya, yb] for the self-test */
            double xa = strtod(p, &e); p = e;
            double xb = strtod(p, &e); p = e;
            double ya = strtod(p, &e); p = e;
            double yb = strtod(p, &e);
            J.single = 1;
            J.T = INFINITY;
            J.maxboxes = 1;
            J.box_ebound = J.box_bound = 0.0;
            solve(&J, xa, xb, ya, yb, all, nall, 0.0, 0);
            printf("{\"r\": %d, \"status\": \"BOX\", \"ebound\": \"%a\", \"bound\": \"%a\"}\n", r, J.box_ebound,
                   J.box_bound);
        } else if (!strcmp(mode, "pose")) {
            double x = strtod(p, &e); p = e;
            double y = strtod(p, &e);
            printf("{\"r\": %d, \"status\": \"POSE\", \"x\": \"%a\", \"y\": \"%a\", \"est\": \"%a\"}\n", r, x, y,
                   estimate(&J, all, nall, 0.0, x, y));
        } else {
            printf("{\"r\": %d, \"status\": \"BAD_MODE\"}\n", r);
        }
        fflush(stdout);
    }
    return 0;
}
