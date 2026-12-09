// Clean-room C++17 F_p[x] squarefree + Distinct-Degree Factorization (DDF)
// for Galois-group and irreducibility certification.
// Zero external libraries; self-tested on startup.

#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

static inline uint64_t powmod(uint64_t a, uint64_t e, uint64_t p) {
    uint64_t r = 1;
    a %= p;
    while (e > 0) {
        if (e & 1) r = (uint64_t)((__uint128_t)r * a % p);
        a = (uint64_t)((__uint128_t)a * a % p);
        e >>= 1;
    }
    return r;
}

static inline uint64_t invmod(uint64_t a, uint64_t p) {
    return powmod(a, p - 2, p);
}

static bool is_prime_u64(uint64_t n) {
    if (n < 2) return false;
    for (uint64_t d : {2ULL, 3ULL, 5ULL, 7ULL, 11ULL, 13ULL, 17ULL, 19ULL, 23ULL, 29ULL, 31ULL, 37ULL}) {
        if (n == d) return true;
        if (n % d == 0) return false;
    }
    uint64_t d = n - 1, s = 0;
    while ((d & 1) == 0) { d >>= 1; ++s; }
    for (uint64_t a : {2ULL, 3ULL, 5ULL, 7ULL, 11ULL, 13ULL, 17ULL, 19ULL, 23ULL, 29ULL, 31ULL, 37ULL}) {
        if (a % n == 0) continue;
        uint64_t x = powmod(a, d, n);
        if (x == 1 || x == n - 1) continue;
        bool comp = true;
        for (uint64_t r = 1; r < s; ++r) {
            x = (uint64_t)((__uint128_t)x * x % n);
            if (x == n - 1) { comp = false; break; }
        }
        if (comp) return false;
    }
    return true;
}

using Poly = std::vector<uint32_t>;

static void trim(Poly& a) {
    while (!a.empty() && a.back() == 0) a.pop_back();
}

static Poly monic(Poly a, uint32_t p) {
    trim(a);
    if (a.empty()) return a;
    uint64_t inv = invmod(a.back(), p);
    for (auto& c : a) c = (uint32_t)((uint64_t)c * inv % p);
    return a;
}

struct FastMod {
    uint64_t p;
    uint64_t inv; // floor(2^64 / p)
    explicit FastMod(uint32_t prime) : p(prime), inv((uint64_t)(((__uint128_t)1 << 64) / prime)) {}
    inline uint32_t reduce(uint64_t x) const {
        uint64_t q = (uint64_t)(((__uint128_t)x * inv) >> 64);
        uint64_t r = x - q * p;
        return (uint32_t)(r >= p ? r - p : r);
    }
};

static Poly mul_mod(const Poly& a, const Poly& b, const Poly& f_monic, uint32_t p) {
    if (a.empty() || b.empty()) return {};
    size_t la = a.size(), lb = b.size();
    std::vector<uint64_t> tmp(la + lb - 1, 0);
    for (size_t i = 0; i < la; ++i) {
        uint64_t ai = a[i];
        if (!ai) continue;
        for (size_t j = 0; j < lb; ++j) tmp[i + j] += ai * b[j];
    }
    FastMod fm(p);
    size_t df = f_monic.size() - 1;
    for (size_t i = tmp.size(); i-- > df; ) {
        uint64_t c = fm.reduce(tmp[i]);
        if (!c) { tmp[i] = 0; continue; }
        uint64_t neg_c = p - c;
        size_t base = i - df;
        for (size_t j = 0; j < df; ++j) tmp[base + j] += neg_c * f_monic[j];
        tmp[i] = 0;
    }
    Poly r(std::min(tmp.size(), df));
    for (size_t i = 0; i < r.size(); ++i) r[i] = fm.reduce(tmp[i]);
    trim(r);
    return r;
}

static Poly pow_mod(Poly base, uint64_t e, const Poly& f_monic, uint32_t p) {
    Poly res = {1};
    while (e > 0) {
        if (e & 1) res = mul_mod(res, base, f_monic, p);
        e >>= 1;
        if (e > 0) base = mul_mod(base, base, f_monic, p);
    }
    return res;
}

static void divmod_fp(const Poly& a, const Poly& b, uint32_t p, Poly& q, Poly& r) {
    size_t db = b.size() - 1;
    if (a.size() <= db) { q.clear(); r = a; trim(r); return; }
    std::vector<uint64_t> rem(a.begin(), a.end());
    uint64_t inv_lb = invmod(b.back(), p);
    q.assign(a.size() - db, 0);
    for (size_t i = a.size(); i-- > db; ) {
        uint64_t c = rem[i] % p;
        if (!c) { rem[i] = 0; continue; }
        uint64_t fac = c * inv_lb % p;
        q[i - db] = (uint32_t)fac;
        uint64_t neg_fac = p - fac;
        size_t base = i - db;
        for (size_t j = 0; j < db; ++j) rem[base + j] += neg_fac * b[j];
        rem[i] = 0;
    }
    r.resize(db);
    for (size_t i = 0; i < db; ++i) r[i] = (uint32_t)(rem[i] % p);
    trim(q);
    trim(r);
}

static Poly gcd_fp(Poly a, Poly b, uint32_t p) {
    trim(a); trim(b);
    Poly q, r;
    while (!b.empty()) {
        divmod_fp(a, b, p, q, r);
        a = std::move(b);
        b = std::move(r);
    }
    return monic(std::move(a), p);
}

static void self_test() {
    // (x^2 + 1)(x^3 + x + 1) = x^5 + 2x^3 + x^2 + x + 1 mod 7
    Poly f = {1, 1, 1, 2, 0, 1};
    Poly df = {1, 2, 6, 0, 5};
    assert(gcd_fp(f, df, 7).size() == 1);
    Poly h = pow_mod({0, 1}, 7, f, 7);
    if (h.size() < 2) h.resize(2, 0);
    h[1] = (h[1] + 6) % 7;
    trim(h);
    assert(gcd_fp(h, f, 7).size() == 1); // no deg-1 factors
}

int main() {
    self_test();
    // Reads lines from stdin: p deg c_0 c_1 ... c_deg
    // Outputs JSON line per input.
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    uint64_t p_in;
    size_t deg;
    while (std::cin >> p_in >> deg) {
        Poly f(deg + 1);
        for (size_t i = 0; i <= deg; ++i) {
            uint32_t v; std::cin >> v; f[i] = v;
        }
        if (!is_prime_u64(p_in) || p_in > 1000000ULL) {
            std::cout << "{\"prime\":" << p_in << ",\"ok\":false,\"reason\":\"invalid_prime\"}\n";
            continue;
        }
        uint32_t p = (uint32_t)p_in;
        if (f[deg] % p == 0) {
            std::cout << "{\"prime\":" << p << ",\"ok\":false,\"reason\":\"divides_leading_coeff\"}\n";
            continue;
        }
        f = monic(std::move(f), p);
        assert(f.size() == deg + 1);
        Poly df(deg);
        for (size_t i = 1; i <= deg; ++i) df[i - 1] = (uint32_t)((uint64_t)i * f[i] % p);
        trim(df);
        Poly g0 = gcd_fp(f, df, p);
        if (g0.size() > 1) {
            std::cout << "{\"prime\":" << p << ",\"ok\":false,\"reason\":\"not_squarefree\",\"gcd_deg\":" << (g0.size() - 1) << "}\n";
            continue;
        }
        Poly f_rem = f;
        Poly h = {0, 1};
        size_t k = 1;
        std::vector<size_t> degrees;
        while (f_rem.size() - 1 >= 2 * k) {
            h = pow_mod(h, p, f_rem, p);
            Poly diff = h;
            if (diff.size() < 2) diff.resize(2, 0);
            diff[1] = (diff[1] + p - 1) % p;
            trim(diff);
            Poly g = gcd_fp(diff, f_rem, p);
            if (g.size() > 1) {
                size_t dg = g.size() - 1;
                assert(dg % k == 0);
                size_t cnt = dg / k;
                for (size_t t = 0; t < cnt; ++t) degrees.push_back(k);
                Poly q, r;
                divmod_fp(f_rem, g, p, q, r);
                assert(r.empty());
                f_rem = monic(std::move(q), p);
                if (f_rem.size() <= 1) break;
                divmod_fp(h, f_rem, p, q, r);
                h = std::move(r);
            }
            ++k;
        }
        if (f_rem.size() > 1) degrees.push_back(f_rem.size() - 1);
        std::sort(degrees.begin(), degrees.end());
        size_t sum_d = 0;
        for (auto x : degrees) sum_d += x;
        assert(sum_d == deg);
        std::cout << "{\"prime\":" << p << ",\"ok\":true,\"degrees\":[";
        for (size_t i = 0; i < degrees.size(); ++i) {
            if (i) std::cout << ",";
            std::cout << degrees[i];
        }
        std::cout << "]}\n";
    }
    return 0;
}
