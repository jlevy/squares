// A different libm, as harshly as we can imagine: hypot and atan2 are moved by one unit in the
// last place, up for a quarter of the inputs and down for another quarter, chosen by the input bits.
#include <cmath>
#include <cstdint>
#include <cstring>
static inline unsigned pert_class(double a, double b) {
    uint64_t u, v; std::memcpy(&u, &a, 8); std::memcpy(&v, &b, 8);
    uint64_t h = (u * 0x9E3779B97F4A7C15ULL) ^ ((v + 0x632BE59BD9B4E019ULL) * 0xC2B2AE3D27D4EB4FULL);
    h ^= h >> 29; h *= 0xBF58476D1CE4E5B9ULL; h ^= h >> 32;
    return (unsigned)(h & 3);
}
static inline double pert_apply(double r, unsigned c) {
    if (c == 0) return std::nextafter(r, INFINITY);
    if (c == 1) return std::nextafter(r, -INFINITY);
    return r;
}
static inline double pert_hypot(double x, double y) { return pert_apply(std::hypot(x, y), pert_class(x, y)); }
static inline double pert_atan2(double y, double x) { return pert_apply(std::atan2(y, x), pert_class(y, x)); }
#define hypot pert_hypot
#define atan2 pert_atan2
