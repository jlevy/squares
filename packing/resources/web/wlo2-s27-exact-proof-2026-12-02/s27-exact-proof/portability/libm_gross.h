// Sanity check that the hooks are live: hypot and atan2 off by about 4,500 units in the last place.
#include <cmath>
static inline double gross_hypot(double x, double y) { return std::hypot(x, y) * (1 + 1e-12); }
static inline double gross_atan2(double y, double x) { return std::atan2(y, x) * (1 + 1e-12); }
#define hypot gross_hypot
#define atan2 gross_atan2
