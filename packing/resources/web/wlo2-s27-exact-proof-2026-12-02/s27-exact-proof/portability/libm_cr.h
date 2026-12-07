// hypot rounded (almost) correctly with error-free transformations; atan2 untouched.
#include <cmath>
static inline double cr_hypot(double x, double y) {
    double ax = std::fabs(x), ay = std::fabs(y);
    double xx = ax * ax, exx = std::fma(ax, ax, -xx);
    double yy = ay * ay, eyy = std::fma(ay, ay, -yy);
    double s = xx + yy, bb = s - xx, es = (xx - (s - bb)) + (yy - bb);
    double lo = es + exx + eyy;
    double r = std::sqrt(s);
    if (r == 0) return 0;
    double rr = r * r, err = std::fma(r, r, -rr);
    return r + (((s - rr) - err) + lo) / (2 * r);
}
#define hypot cr_hypot
