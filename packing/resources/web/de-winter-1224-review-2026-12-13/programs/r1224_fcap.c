/* Lane r1224: float capture of a rotated unit square and a local search for its minima.
 *
 * DECIDES NOTHING. It proposes poses where the capture of a rectangle measure by a square
 * is small; lane r1224's exact program (r1224_exact.py) then evaluates those poses in
 * rationals, and only an exact value below 1 refutes anything.
 *
 * Input file: a header "L count", then "x0 y0 x1 y1 density" per rectangle (the merged
 * eight-fold expansion written by r1224_field.write_float_file). Commands on stdin:
 *   eval x y theta side
 *   min x y theta side maxevals      local compass search, the square kept in the board
 *   grid side x0 x1 nx y0 y1 ny th0 th1 nth keep
 *                                    the `keep` lowest grid poses (each kept in the board)
 * theta is the angle of the first edge in radians. Written by lane r1224 for this review;
 * it shares no code with r1185_bnb.c or with the source's programs.
 */
#define _POSIX_C_SOURCE 200809L
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct { double x0, y0, x1, y1, d; } Rect;

static Rect *R;
static int NR;
static double L;
#define CELL 0.5
static int GX;
static int *bstart, *bitems;

static void build_index(void) {
    GX = (int)ceil(L / CELL) + 2;
    int nb = GX * GX;
    int *count = calloc((size_t)nb + 1, sizeof(int));
    for (int k = 0; k < NR; k++) {
        int i0 = (int)floor(R[k].x0 / CELL), i1 = (int)floor(R[k].x1 / CELL);
        int j0 = (int)floor(R[k].y0 / CELL), j1 = (int)floor(R[k].y1 / CELL);
        if (i0 < 0) i0 = 0;
        if (j0 < 0) j0 = 0;
        if (i1 >= GX) i1 = GX - 1;
        if (j1 >= GX) j1 = GX - 1;
        for (int i = i0; i <= i1; i++)
            for (int j = j0; j <= j1; j++) count[i * GX + j]++;
    }
    bstart = malloc(sizeof(int) * ((size_t)nb + 1));
    bstart[0] = 0;
    for (int b = 0; b < nb; b++) bstart[b + 1] = bstart[b] + count[b];
    bitems = malloc(sizeof(int) * (size_t)(bstart[nb] + 1));
    memset(count, 0, sizeof(int) * (size_t)nb);
    for (int k = 0; k < NR; k++) {
        int i0 = (int)floor(R[k].x0 / CELL), i1 = (int)floor(R[k].x1 / CELL);
        int j0 = (int)floor(R[k].y0 / CELL), j1 = (int)floor(R[k].y1 / CELL);
        if (i0 < 0) i0 = 0;
        if (j0 < 0) j0 = 0;
        if (i1 >= GX) i1 = GX - 1;
        if (j1 >= GX) j1 = GX - 1;
        for (int i = i0; i <= i1; i++)
            for (int j = j0; j <= j1; j++) {
                int b = i * GX + j;
                bitems[bstart[b] + count[b]++] = k;
            }
    }
    free(count);
}

static int *stamp;
static int epoch = 1;

static int clip(const double *px, const double *py, int n, double *qx, double *qy, int axis, double b, int ge) {
    int m = 0;
    for (int i = 0; i < n; i++) {
        int ip = (i + n - 1) % n;
        double pv = axis ? py[ip] : px[ip], qv = axis ? py[i] : px[i];
        int pin = ge ? pv >= b : pv <= b, qin = ge ? qv >= b : qv <= b;
        if (qin != pin) {
            double lam = (b - pv) / (qv - pv);
            if (axis) {
                qx[m] = px[ip] + lam * (px[i] - px[ip]);
                qy[m] = b;
            } else {
                qx[m] = b;
                qy[m] = py[ip] + lam * (py[i] - py[ip]);
            }
            m++;
        }
        if (qin) {
            qx[m] = px[i];
            qy[m] = py[i];
            m++;
        }
    }
    return m;
}

static double capture(double cx, double cy, double th, double side) {
    double c = cos(th), s = sin(th), h = 0.5 * side;
    double ux = c * h, uy = s * h, vx = -s * h, vy = c * h;
    double X[4] = {cx + ux + vx, cx - ux + vx, cx - ux - vx, cx + ux - vx};
    double Y[4] = {cy + uy + vy, cy - uy + vy, cy - uy - vy, cy + uy - vy};
    double bx0 = X[0], bx1 = X[0], by0 = Y[0], by1 = Y[0];
    for (int i = 1; i < 4; i++) {
        if (X[i] < bx0) bx0 = X[i];
        if (X[i] > bx1) bx1 = X[i];
        if (Y[i] < by0) by0 = Y[i];
        if (Y[i] > by1) by1 = Y[i];
    }
    int i0 = (int)floor(bx0 / CELL), i1 = (int)floor(bx1 / CELL);
    int j0 = (int)floor(by0 / CELL), j1 = (int)floor(by1 / CELL);
    if (i0 < 0) i0 = 0;
    if (j0 < 0) j0 = 0;
    if (i1 >= GX) i1 = GX - 1;
    if (j1 >= GX) j1 = GX - 1;
    epoch++;
    double total = 0.0;
    for (int i = i0; i <= i1; i++)
        for (int j = j0; j <= j1; j++) {
            int b = i * GX + j;
            for (int e = bstart[b]; e < bstart[b + 1]; e++) {
                int k = bitems[e];
                if (stamp[k] == epoch) continue;
                stamp[k] = epoch;
                const Rect *r = &R[k];
                if (r->x0 > bx1 || r->x1 < bx0 || r->y0 > by1 || r->y1 < by0) continue;
                double ax[8], ay[8], bxv[8], byv[8];
                int n = clip(X, Y, 4, ax, ay, 0, r->x0, 1);
                n = clip(ax, ay, n, bxv, byv, 0, r->x1, 0);
                n = clip(bxv, byv, n, ax, ay, 1, r->y0, 1);
                n = clip(ax, ay, n, bxv, byv, 1, r->y1, 0);
                if (n < 3) continue;
                double a = 0.0;
                for (int q = 0; q < n; q++) {
                    int p = (q + n - 1) % n;
                    a += bxv[p] * byv[q] - bxv[q] * byv[p];
                }
                total += r->d * 0.5 * a;
            }
        }
    return total;
}

static double halfext(double th, double side) { return 0.5 * side * (fabs(cos(th)) + fabs(sin(th))); }

static void keep_in(double *x, double *y, double th, double side) {
    double h = halfext(th, side) + 1e-12;
    if (*x < h) *x = h;
    if (*x > L - h) *x = L - h;
    if (*y < h) *y = h;
    if (*y > L - h) *y = L - h;
}

static long evals;
static double f(double x, double y, double th, double side) {
    evals++;
    return capture(x, y, th, side);
}

static void local_min(double *x, double *y, double *th, double side, long maxevals, double *val) {
    keep_in(x, y, *th, side);
    double best = f(*x, *y, *th, side);
    double step = 1e-2;
    long start = evals;
    while (step > 1e-11 && evals - start < maxevals) {
        int improved = 0;
        static const double dirs[14][3] = {{1, 0, 0}, {-1, 0, 0}, {0, 1, 0}, {0, -1, 0}, {0, 0, 1}, {0, 0, -1},
                                           {1, 1, 0}, {1, -1, 0}, {-1, 1, 0}, {-1, -1, 0}, {1, 0, 1}, {-1, 0, -1},
                                           {0, 1, 1}, {0, -1, -1}};
        for (int d = 0; d < 14; d++) {
            double nx = *x + step * dirs[d][0], ny = *y + step * dirs[d][1], nt = *th + step * dirs[d][2];
            keep_in(&nx, &ny, nt, side);
            double v = f(nx, ny, nt, side);
            if (v < best) {
                best = v;
                *x = nx;
                *y = ny;
                *th = nt;
                improved = 1;
                break;
            }
        }
        if (!improved) step *= 0.5;
    }
    *val = best;
}

typedef struct { double v, x, y, t; } Pose;

int main(int argc, char **argv) {
    if (argc != 2) {
        fprintf(stderr, "usage: r1224_fcap RECTS.txt < commands\n");
        return 2;
    }
    FILE *fh = fopen(argv[1], "r");
    if (!fh || fscanf(fh, "%lf %d", &L, &NR) != 2 || NR <= 0) return 2;
    R = malloc(sizeof(Rect) * (size_t)NR);
    for (int k = 0; k < NR; k++)
        if (fscanf(fh, "%lf %lf %lf %lf %lf", &R[k].x0, &R[k].y0, &R[k].x1, &R[k].y1, &R[k].d) != 5) return 2;
    fclose(fh);
    stamp = calloc((size_t)NR, sizeof(int));
    build_index();
    char line[1024], cmd[32];
    while (fgets(line, sizeof line, stdin)) {
        if (sscanf(line, "%31s", cmd) != 1) continue;
        if (!strcmp(cmd, "eval")) {
            double x, y, t, side;
            if (sscanf(line + 4, "%lf %lf %lf %lf", &x, &y, &t, &side) != 4) continue;
            printf("EVAL %.17g\n", capture(x, y, t, side));
        } else if (!strcmp(cmd, "min")) {
            double x, y, t, side, v;
            long maxe;
            if (sscanf(line + 3, "%lf %lf %lf %lf %ld", &x, &y, &t, &side, &maxe) != 5) continue;
            long e0 = evals;
            local_min(&x, &y, &t, side, maxe, &v);
            printf("MIN %.17g %.17g %.17g %.17g %ld\n", v, x, y, t, evals - e0);
        } else if (!strcmp(cmd, "grid")) {
            double side, x0, x1, y0, y1, t0, t1;
            int nx, ny, nt, keep;
            if (sscanf(line + 4, "%lf %lf %lf %d %lf %lf %d %lf %lf %d %d", &side, &x0, &x1, &nx, &y0, &y1, &ny, &t0, &t1, &nt,
                       &keep) != 11 || keep <= 0)
                continue;
            Pose *best = malloc(sizeof(Pose) * (size_t)keep);
            int nb = 0;
            for (int k = 0; k < nt; k++) {
                double t = nt > 1 ? t0 + (t1 - t0) * k / (nt - 1) : t0;
                for (int i = 0; i < nx; i++)
                    for (int j = 0; j < ny; j++) {
                        double x = nx > 1 ? x0 + (x1 - x0) * i / (nx - 1) : x0;
                        double y = ny > 1 ? y0 + (y1 - y0) * j / (ny - 1) : y0;
                        keep_in(&x, &y, t, side);
                        double v = capture(x, y, t, side);
                        if (nb < keep || v < best[nb - 1].v) {
                            int p = nb < keep ? nb++ : nb - 1;
                            while (p > 0 && best[p - 1].v > v) {
                                best[p] = best[p - 1];
                                p--;
                            }
                            best[p].v = v;
                            best[p].x = x;
                            best[p].y = y;
                            best[p].t = t;
                        }
                    }
            }
            for (int p = 0; p < nb; p++) printf("GRID %.17g %.17g %.17g %.17g\n", best[p].v, best[p].x, best[p].y, best[p].t);
            printf("GRIDEND %d\n", nb);
            free(best);
        }
        fflush(stdout);
    }
    return 0;
}
