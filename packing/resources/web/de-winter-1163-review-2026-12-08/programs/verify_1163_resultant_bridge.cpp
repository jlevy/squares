// Clean-room C++17 deterministic multi-modular NTT + Euclidean resultant verifier
// for Issue #1163 (n = 146 degree-2128 and n = 293 degree-2717).
// Written independently from mathematical definitions without reading producer code.

#include <algorithm>
#include <atomic>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <mutex>
#include <string>
#include <thread>
#include <vector>

static inline uint64_t addmod(uint64_t a, uint64_t b, uint64_t p) {
    uint64_t s = a + b;
    return (s >= p) ? (s - p) : s;
}

static inline uint64_t submod(uint64_t a, uint64_t b, uint64_t p) {
    return (a >= b) ? (a - b) : (a + p - b);
}

static inline uint64_t mulmod(uint64_t a, uint64_t b, uint64_t p) {
    return (uint64_t)(((__uint128_t)a * (__uint128_t)b) % p);
}

static inline uint64_t powmod(uint64_t base, uint64_t exp, uint64_t p) {
    uint64_t res = 1;
    base %= p;
    while (exp > 0) {
        if (exp & 1) res = mulmod(res, base, p);
        base = mulmod(base, base, p);
        exp >>= 1;
    }
    return res;
}

static inline uint64_t invmod_euclid(uint64_t a, uint64_t p) {
    int64_t t = 0, newt = 1;
    int64_t r = (int64_t)p, newr = (int64_t)a;
    while (newr != 0) {
        int64_t q = r / newr;
        int64_t tmp = t - q * newt; t = newt; newt = tmp;
        tmp = r - q * newr; r = newr; newr = tmp;
    }
    assert(r == 1);
    return (t < 0) ? (uint64_t)(t + (int64_t)p) : (uint64_t)t;
}

// Iterative Cooley-Tukey NTT mod p
static void ntt(std::vector<uint64_t>& a, uint64_t omega, uint64_t p, bool invert) {
    const size_t n = a.size();
    for (size_t i = 1, j = 0; i < n; ++i) {
        size_t bit = n >> 1;
        for (; j & bit; bit >>= 1) j ^= bit;
        j ^= bit;
        if (i < j) std::swap(a[i], a[j]);
    }
    uint64_t root_base = invert ? invmod_euclid(omega, p) : omega;
    for (size_t len = 2; len <= n; len <<= 1) {
        uint64_t wlen = powmod(root_base, n / len, p);
        for (size_t i = 0; i < n; i += len) {
            uint64_t w = 1;
            size_t half = len >> 1;
            for (size_t j = 0; j < half; ++j) {
                uint64_t u = a[i + j];
                uint64_t v = mulmod(a[i + j + half], w, p);
                a[i + j] = addmod(u, v, p);
                a[i + j + half] = submod(u, v, p);
                w = mulmod(w, wlen, p);
            }
        }
    }
    if (invert) {
        uint64_t inv_n = invmod_euclid(n, p);
        for (size_t i = 0; i < n; ++i) a[i] = mulmod(a[i], inv_n, p);
    }
}

// Fixed-degree (degA, degA - 1) Sylvester resultant of A(x) and A'(x) mod p (degA <= 60, p > degA).
static inline uint64_t res_poly_deriv(const uint64_t* A_in, int degA, uint64_t p) {
    if (A_in[degA] == 0) return 0; // first column of Sylvester matrix is all zero
    uint64_t u[64], v[64];
    for (int i = 0; i <= degA; ++i) u[i] = A_in[i];
    for (int i = 1; i <= degA; ++i) v[i - 1] = mulmod(A_in[i], (uint64_t)i, p);
    int da = degA;
    int db = degA - 1;
    // Since A_in[degA] != 0 and p > degA, v[db] = degA * A_in[degA] != 0.
    uint64_t res = 1;
    while (db > 0) {
        uint64_t inv_lb = invmod_euclid(v[db], p);
        for (int i = da; i >= db; --i) {
            uint64_t c = u[i];
            if (c) {
                uint64_t fac = mulmod(c, inv_lb, p);
                int base = i - db;
                for (int j = 0; j < db; ++j) {
                    uint64_t sub = mulmod(fac, v[j], p);
                    u[base + j] = submod(u[base + j], sub, p);
                }
                u[i] = 0;
            }
        }
        int dr = db - 1;
        while (dr >= 0 && u[dr] == 0) --dr;
        if (dr < 0) return 0;
        if ((da & 1) && (db & 1)) res = (res == 0) ? 0 : (p - res);
        res = mulmod(res, powmod(v[db], (uint64_t)(da - dr), p), p);
        for (int j = 0; j <= db; ++j) std::swap(u[j], v[j]);
        da = db;
        db = dr;
    }
    res = mulmod(res, powmod(v[0], (uint64_t)da, p), p);
    return res;
}

// Direct Sylvester determinant via Gaussian elimination (for startup self-test only)
static uint64_t sylvester_det_test(const std::vector<uint64_t>& A, int degA, uint64_t p) {
    int m = degA, n = degA - 1;
    int N = m + n;
    std::vector<uint64_t> B(n + 1);
    for (int i = 1; i <= m; ++i) B[i - 1] = mulmod(A[i], (uint64_t)i, p);
    std::vector<std::vector<uint64_t>> M(N, std::vector<uint64_t>(N, 0));
    for (int r = 0; r < n; ++r)
        for (int c = 0; c <= m; ++c) M[r][r + c] = A[m - c];
    for (int r = 0; r < m; ++r)
        for (int c = 0; c <= n; ++c) M[n + r][r + c] = B[n - c];
    uint64_t det = 1;
    for (int col = 0; col < N; ++col) {
        int piv = -1;
        for (int r = col; r < N; ++r) if (M[r][col] != 0) { piv = r; break; }
        if (piv < 0) return 0;
        if (piv != col) { std::swap(M[piv], M[col]); det = (det == 0) ? 0 : (p - det); }
        uint64_t pv = M[col][col];
        det = mulmod(det, pv, p);
        uint64_t inv_pv = invmod_euclid(pv, p);
        for (int r = col + 1; r < N; ++r) {
            uint64_t c = M[r][col];
            if (c) {
                uint64_t fac = mulmod(c, inv_pv, p);
                for (int k = col; k < N; ++k)
                    M[r][k] = submod(M[r][k], mulmod(fac, M[col][k], p), p);
            }
        }
    }
    return det;
}

static void self_test() {
    uint64_t p = 1152921504606846883ULL; // not NTT needed for det test; use 998244353 for NTT
    uint64_t p_ntt = 998244353ULL;
    uint64_t g = 3;
    uint64_t omega = powmod(g, (p_ntt - 1) / 64, p_ntt);
    std::vector<uint64_t> a(64);
    uint64_t s = 1234567;
    for (size_t i = 0; i < 64; ++i) { s = (s * 1103515245ULL + 12345ULL); a[i] = s % p_ntt; }
    std::vector<uint64_t> b = a;
    ntt(b, omega, p_ntt, false);
    ntt(b, omega, p_ntt, true);
    assert(a == b);

    // Compare res_poly_deriv vs direct Sylvester det on 15 random deg-7 polys + deg-drop case
    for (int t = 0; t < 15; ++t) {
        std::vector<uint64_t> A(8);
        for (int i = 0; i <= 7; ++i) { s = s * 6364136223846793005ULL + 1; A[i] = s % p_ntt; }
        if (t == 0) A[7] = 0; // test leading drop
        uint64_t r1 = res_poly_deriv(A.data(), 7, p_ntt);
        uint64_t r2 = sylvester_det_test(A, 7, p_ntt);
        assert(r1 == r2);
    }
}

static bool poly_div_exact_fp(const std::vector<uint64_t>& num, int deg_num,
                              const std::vector<uint64_t>& den, int deg_den,
                              uint64_t p, std::vector<uint64_t>& quot) {
    std::vector<uint64_t> rem(num.begin(), num.begin() + deg_num + 1);
    quot.assign(deg_num - deg_den + 1, 0);
    uint64_t inv_ld = invmod_euclid(den[deg_den], p);
    for (int i = deg_num; i >= deg_den; --i) {
        uint64_t c = rem[i];
        if (c) {
            uint64_t fac = mulmod(c, inv_ld, p);
            quot[i - deg_den] = fac;
            int base = i - deg_den;
            for (int j = 0; j < deg_den; ++j) {
                rem[base + j] = submod(rem[base + j], mulmod(fac, den[j], p), p);
            }
            rem[i] = 0;
        }
    }
    for (int i = 0; i < deg_den; ++i) {
        if (rem[i] != 0) return false;
    }
    return true;
}

template<typename T>
static void read_val(std::ifstream& in, T& v) {
    in.read(reinterpret_cast<char*>(&v), sizeof(T));
    assert(in.good());
}

int main(int argc, char** argv) {
    self_test();
    if (argc < 4) {
        std::cerr << "Usage: " << argv[0] << " <mode: 146|293> <input.bin> <threads> [output_293_quot.bin]\n";
        return 2;
    }
    std::string mode = argv[1];
    std::string in_path = argv[2];
    int nthreads = std::atoi(argv[3]);
    if (nthreads < 1) nthreads = 1;

    auto t0 = std::chrono::steady_clock::now();
    std::ifstream in(in_path, std::ios::binary);
    assert(in.is_open());

    if (mode == "146") {
        uint32_t num_primes, N, deg_a, deg_b, num_factors;
        read_val(in, num_primes);
        read_val(in, N);
        read_val(in, deg_a);
        read_val(in, deg_b);
        read_val(in, num_factors);
        std::vector<uint32_t> f_degs(num_factors), f_mults(num_factors);
        for (uint32_t f = 0; f < num_factors; ++f) read_val(in, f_degs[f]);
        for (uint32_t f = 0; f < num_factors; ++f) read_val(in, f_mults[f]);

        struct Task146 {
            uint64_t p, omega, c_const;
            std::vector<uint64_t> P_flat; // (deg_b+1) * (deg_a+1)
            std::vector<std::vector<uint64_t>> factors;
        };
        std::vector<Task146> tasks(num_primes);
        for (uint32_t pi = 0; pi < num_primes; ++pi) {
            auto& tk = tasks[pi];
            read_val(in, tk.p);
            read_val(in, tk.omega);
            read_val(in, tk.c_const);
            tk.P_flat.resize((size_t)(deg_b + 1) * (deg_a + 1));
            in.read(reinterpret_cast<char*>(tk.P_flat.data()), tk.P_flat.size() * sizeof(uint64_t));
            tk.factors.resize(num_factors);
            for (uint32_t f = 0; f < num_factors; ++f) {
                tk.factors[f].resize(f_degs[f] + 1);
                in.read(reinterpret_cast<char*>(tk.factors[f].data()), tk.factors[f].size() * sizeof(uint64_t));
            }
            assert(in.good());
        }

        std::atomic<uint32_t> next_idx{0};
        std::atomic<uint64_t> total_mismatches{0};
        std::atomic<uint32_t> ctrl_rejected{0};
        std::atomic<uint32_t> done_cnt{0};

        auto worker = [&]() {
            std::vector<std::vector<uint64_t>> P_ntt(deg_b + 1, std::vector<uint64_t>(N));
            std::vector<uint64_t> rhs(N), buf(N);
            std::vector<uint64_t> eval_A(deg_b + 1);
            while (true) {
                uint32_t idx = next_idx.fetch_add(1);
                if (idx >= num_primes) break;
                const auto& tk = tasks[idx];
                uint64_t p = tk.p, omega = tk.omega;
                // Verify omega is primitive N-th root of unity mod p
                assert(powmod(omega, N, p) == 1 && powmod(omega, N / 2, p) == p - 1);

                // Forward NTT of each b-slice of P(a, b)
                for (uint32_t jb = 0; jb <= deg_b; ++jb) {
                    auto& row = P_ntt[jb];
                    std::fill(row.begin(), row.end(), 0);
                    const uint64_t* src = &tk.P_flat[(size_t)jb * (deg_a + 1)];
                    std::memcpy(row.data(), src, (deg_a + 1) * sizeof(uint64_t));
                    ntt(row, omega, p, false);
                }

                // Evaluate RHS(omega^j) = c_const * prod_f factor_f(omega^j)^{mult_f}
                std::fill(rhs.begin(), rhs.end(), tk.c_const);
                for (uint32_t f = 0; f < num_factors; ++f) {
                    std::fill(buf.begin(), buf.end(), 0);
                    std::memcpy(buf.data(), tk.factors[f].data(), tk.factors[f].size() * sizeof(uint64_t));
                    ntt(buf, omega, p, false);
                    uint32_t m = f_mults[f];
                    if (m == 1) {
                        for (uint32_t j = 0; j < N; ++j) rhs[j] = mulmod(rhs[j], buf[j], p);
                    } else if (m == 2) {
                        for (uint32_t j = 0; j < N; ++j) rhs[j] = mulmod(rhs[j], mulmod(buf[j], buf[j], p), p);
                    } else {
                        for (uint32_t j = 0; j < N; ++j) rhs[j] = mulmod(rhs[j], powmod(buf[j], m, p), p);
                    }
                }

                // Pointwise resultant check at all N points
                uint64_t mis = 0;
                for (uint32_t j = 0; j < N; ++j) {
                    for (uint32_t jb = 0; jb <= deg_b; ++jb) eval_A[jb] = P_ntt[jb][j];
                    uint64_t r = res_poly_deriv(eval_A.data(), (int)deg_b, p);
                    if (r != rhs[j]) ++mis;
                }
                total_mismatches.fetch_add(mis);

                // Negative control on first 5 primes: bump factor 1 (F146) constant term by +1
                if (idx < 5) {
                    std::fill(buf.begin(), buf.end(), 0);
                    std::memcpy(buf.data(), tk.factors[1].data(), tk.factors[1].size() * sizeof(uint64_t));
                    buf[0] = addmod(buf[0], 1, p);
                    ntt(buf, omega, p, false);
                    // Just check j=0: if factor[1](1) != 0 then changing it by +1 changes rhs[0]
                    // Compute full mutated rhs[0]
                    uint64_t mut0 = tk.c_const;
                    for (uint32_t f = 0; f < num_factors; ++f) {
                        uint64_t v0 = 0;
                        for (size_t k = 0; k < tk.factors[f].size(); ++k) v0 = addmod(v0, tk.factors[f][k], p);
                        if (f == 1) v0 = addmod(v0, 1, p);
                        mut0 = mulmod(mut0, powmod(v0, f_mults[f], p), p);
                    }
                    if (mut0 != rhs[0]) ctrl_rejected.fetch_add(1);
                }
                done_cnt.fetch_add(1);
            }
        };

        std::vector<std::thread> threads;
        for (int t = 0; t < nthreads; ++t) threads.emplace_back(worker);
        for (auto& th : threads) th.join();

        double wall = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
        std::cout << "{\"mode\":\"146\",\"primes_checked\":" << done_cnt.load()
                  << ",\"N\":" << N
                  << ",\"total_point_mismatches\":" << total_mismatches.load()
                  << ",\"controls_rejected\":" << ctrl_rejected.load()
                  << ",\"wall_s\":" << wall << "}\n";
        return (total_mismatches.load() == 0 && ctrl_rejected.load() == 5) ? 0 : 1;
    } else if (mode == "293") {
        assert(argc >= 5);
        std::string out_path = argv[4];
        uint32_t num_primes, N, deg_a, deg_b, deg_D, deg_F;
        read_val(in, num_primes);
        read_val(in, N);
        read_val(in, deg_a);
        read_val(in, deg_b);
        read_val(in, deg_D);
        read_val(in, deg_F);

        struct Task293 {
            uint64_t p, omega;
            std::vector<uint64_t> P_flat; // (deg_a+1) * (deg_b+1)
            std::vector<uint64_t> F_poly; // deg_F + 1
        };
        std::vector<Task293> tasks(num_primes);
        for (uint32_t pi = 0; pi < num_primes; ++pi) {
            auto& tk = tasks[pi];
            read_val(in, tk.p);
            read_val(in, tk.omega);
            tk.P_flat.resize((size_t)(deg_a + 1) * (deg_b + 1));
            in.read(reinterpret_cast<char*>(tk.P_flat.data()), tk.P_flat.size() * sizeof(uint64_t));
            tk.F_poly.resize(deg_F + 1);
            in.read(reinterpret_cast<char*>(tk.F_poly.data()), tk.F_poly.size() * sizeof(uint64_t));
            assert(in.good());
        }

        uint32_t deg_C = deg_D - deg_F;
        std::vector<std::vector<uint64_t>> quotients(num_primes);
        std::atomic<uint32_t> next_idx{0};
        std::atomic<uint32_t> deg_ok{0};
        std::atomic<uint32_t> div_ok{0};
        std::atomic<uint32_t> ctrl_rejected{0};

        auto worker = [&]() {
            std::vector<std::vector<uint64_t>> P_ntt(deg_a + 1, std::vector<uint64_t>(N));
            std::vector<uint64_t> D_vals(N);
            std::vector<uint64_t> eval_A(deg_a + 1);
            while (true) {
                uint32_t idx = next_idx.fetch_add(1);
                if (idx >= num_primes) break;
                const auto& tk = tasks[idx];
                uint64_t p = tk.p, omega = tk.omega;
                assert(powmod(omega, N, p) == 1 && powmod(omega, N / 2, p) == p - 1);

                for (uint32_t ja = 0; ja <= deg_a; ++ja) {
                    auto& row = P_ntt[ja];
                    std::fill(row.begin(), row.end(), 0);
                    const uint64_t* src = &tk.P_flat[(size_t)ja * (deg_b + 1)];
                    std::memcpy(row.data(), src, (deg_b + 1) * sizeof(uint64_t));
                    ntt(row, omega, p, false);
                }
                for (uint32_t j = 0; j < N; ++j) {
                    for (uint32_t ja = 0; ja <= deg_a; ++ja) eval_A[ja] = P_ntt[ja][j];
                    D_vals[j] = res_poly_deriv(eval_A.data(), (int)deg_a, p);
                }
                ntt(D_vals, omega, p, true);
                bool high_zero = true;
                for (uint32_t k = deg_D + 1; k < N; ++k) if (D_vals[k] != 0) { high_zero = false; break; }
                if (high_zero) deg_ok.fetch_add(1);

                std::vector<uint64_t> q;
                bool exact = poly_div_exact_fp(D_vals, (int)deg_D, tk.F_poly, (int)deg_F, p, q);
                if (exact) {
                    div_ok.fetch_add(1);
                    quotients[idx] = std::move(q);
                }
                if (idx < 5) {
                    std::vector<uint64_t> F_mut = tk.F_poly;
                    F_mut[0] = addmod(F_mut[0], 1, p);
                    std::vector<uint64_t> q_mut;
                    if (!poly_div_exact_fp(D_vals, (int)deg_D, F_mut, (int)deg_F, p, q_mut)) {
                        ctrl_rejected.fetch_add(1);
                    }
                }
            }
        };

        std::vector<std::thread> threads;
        for (int t = 0; t < nthreads; ++t) threads.emplace_back(worker);
        for (auto& th : threads) th.join();

        if (deg_ok.load() == num_primes && div_ok.load() == num_primes) {
            std::ofstream out(out_path, std::ios::binary);
            out.write(reinterpret_cast<const char*>(&num_primes), sizeof(num_primes));
            out.write(reinterpret_cast<const char*>(&deg_C), sizeof(deg_C));
            for (uint32_t pi = 0; pi < num_primes; ++pi) {
                assert(quotients[pi].size() == deg_C + 1);
                out.write(reinterpret_cast<const char*>(quotients[pi].data()), quotients[pi].size() * sizeof(uint64_t));
            }
        }
        double wall = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
        std::cout << "{\"mode\":\"293\",\"primes_checked\":" << num_primes
                  << ",\"N\":" << N
                  << ",\"deg_ok\":" << deg_ok.load()
                  << ",\"exact_div_ok\":" << div_ok.load()
                  << ",\"controls_rejected\":" << ctrl_rejected.load()
                  << ",\"wall_s\":" << wall << "}\n";
        return (deg_ok.load() == num_primes && div_ok.load() == num_primes && ctrl_rejected.load() == 5) ? 0 : 1;
    }
    return 2;
}
