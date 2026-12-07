// r1114_check_cpp.cpp -- a C++ transcription of this lane's frozen r1114_check.py (issue 1114).
//
// Written by review lane r1114 AFTER the checker freeze and AFTER the source's e1check.cpp had
// been read, for speed only: the frozen Python program decides one production certificate in
// 2 to 60 minutes on the review host. This file follows r1114_check.py function by function
// (same header rules, same polygon representation as reduced homogeneous integer points, same
// clip, same four reasons, same splits and leaves, same refusal of G, M and reason 3, the same
// extension lines with --ext). It takes nothing from e1check.cpp: no integer bracket filter, no
// thresholds table built in advance; like the Python it caches, on an immutable polygon, the
// support values that are functions of that polygon alone.
//
// Its standing: it is not clean-room. Its verdicts count in the review only beside the tests
// that tie it to the frozen Python program: equal verdicts, step counts, USED sets and leaf
// domains on the source's 18 test certificates, on the 44 synthetic certificates and on every
// production certificate that both programs decided.
//
// Usage: r1114_check_cpp CERT [--ext] [--leaves OUT.chk]
// Prints one line: ACCEPT {json} or REJECT {json}. The header comparison with the board and the
// unowned set is done by the caller with the frozen Python header parser.
// Build: g++ -O2 -std=c++17 -o r1114_check_cpp r1114_check_cpp.cpp -lgmpxx -lgmp

#include <gmpxx.h>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <map>
#include <memory>
#include <set>
#include <sstream>
#include <string>
#include <vector>

typedef mpz_class Z;
typedef mpq_class Q;

struct Reject { std::string why; };
static void need(bool c, const std::string& why) { if (!c) throw Reject{why}; }

static bool is_int(const std::string& s) {
    size_t i = 0; if (s.empty()) return false; if (s[0] == '-') i = 1;
    if (i >= s.size()) return false;
    for (; i < s.size(); i++) if (s[i] < '0' || s[i] > '9') return false;
    return true;
}
static Z to_int(const std::string& s) { need(is_int(s), "not an integer: " + s); return Z(s); }
static Q to_rat(const std::string& s) {
    size_t p = s.find('/');
    if (p == std::string::npos) { need(is_int(s), "not a rational: " + s); return Q(Z(s)); }
    std::string a = s.substr(0, p), b = s.substr(p + 1);
    need(is_int(a) && is_int(b) && b[0] != '-', "not a rational: " + s);
    Z d(b); need(d > 0, "zero denominator: " + s);
    Q q(Z(a), d); q.canonicalize(); return q;
}

struct Pt { Z X, Y, W; };
static bool operator==(const Pt& a, const Pt& b) { return a.X == b.X && a.Y == b.Y && a.W == b.W; }
static Pt pt(const Q& x, const Q& y) {
    Z g; mpz_gcd(g.get_mpz_t(), x.get_den().get_mpz_t(), y.get_den().get_mpz_t());
    Z w = x.get_den() * y.get_den() / g;
    Q xw = x * w, yw = y * w;
    return Pt{xw.get_num(), yw.get_num(), w};
}
struct V2 { Z x, y; };
static V2 rot(V2 v, long e) { e = ((e % 4) + 4) % 4; for (long i = 0; i < e; i++) { Z t = v.x; v.x = -v.y; v.y = t; } return v; }
struct Q2 { Q x, y; };
static Q2 rotq(Q2 v, int e) { for (int i = 0; i < e; i++) { Q t = v.x; v.x = -v.y; v.y = t; } return v; }

typedef std::pair<Z, Z> Frac;          // numerator, denominator > 0
struct Poly {
    std::vector<Pt> v;
    mutable std::map<int, std::vector<Frac>> sup;
};
typedef std::shared_ptr<const Poly> PP;
static PP EMPTY = std::make_shared<Poly>();
static PP mk(std::vector<Pt>&& v) { if (v.empty()) return EMPTY; auto p = std::make_shared<Poly>(); p->v = std::move(v); return p; }

static std::vector<Pt> dedupe(const std::vector<Pt>& out) {
    std::vector<Pt> res;
    for (const Pt& p : out) if (res.empty() || !(res.back() == p)) res.push_back(p);
    while (res.size() > 1 && res.front() == res.back()) res.pop_back();
    return res;
}
// the part of the polygon where s <= 0
static std::vector<Pt> clip(const std::vector<Pt>& v, const std::vector<Z>& s) {
    size_t n = v.size();
    if (n == 0) return {};
    if (n == 1) return sgn(s[0]) <= 0 ? v : std::vector<Pt>{};
    std::vector<Pt> out;
    for (size_t k = 0; k < n; k++) {
        size_t k2 = k + 1 < n ? k + 1 : 0;
        int sp = sgn(s[k]), sq = sgn(s[k2]);
        if (sp <= 0) out.push_back(v[k]);
        if ((sp < 0 && sq > 0) || (sq < 0 && sp > 0)) {
            const Pt &p = v[k], &q = v[k2];
            Z w = s[k2] * p.W - s[k] * q.W, x = s[k2] * p.X - s[k] * q.X, y = s[k2] * p.Y - s[k] * q.Y;
            if (w < 0) { w = -w; x = -x; y = -y; }
            Z g; mpz_gcd(g.get_mpz_t(), x.get_mpz_t(), y.get_mpz_t()); mpz_gcd(g.get_mpz_t(), g.get_mpz_t(), w.get_mpz_t());
            out.push_back(Pt{x / g, y / g, w / g});
        }
    }
    return dedupe(out);
}
static Frac max_dot(const std::vector<Pt>& v, const V2& n) {
    Frac b; bool first = true;
    for (const Pt& p : v) {
        Z a = n.x * p.X + n.y * p.Y;
        if (first || a * b.second > b.first * p.W) { b.first = a; b.second = p.W; first = false; }
    }
    return b;
}
static Frac min_dot(const std::vector<Pt>& v, const V2& n) {
    Frac b; bool first = true;
    for (const Pt& p : v) {
        Z a = n.x * p.X + n.y * p.Y;
        if (first || a * b.second < b.first * p.W) { b.first = a; b.second = p.W; first = false; }
    }
    return b;
}

struct Cert {
    bool ext = false;
    std::vector<std::vector<std::string>> lines;   // tokens per line (trailing blank lines removed)
    size_t pos = 0, proof_start = 0;
    Q L, rho;
    std::vector<Q2> marks; std::vector<Pt> markpt;
    std::vector<std::pair<Z, Z>> grid;
    std::vector<long> tiles; std::set<long> assigned;
    struct RH { long i; Z A, B, C; }; std::vector<RH> rhalf;
    struct RB { long i, lo, hi; }; std::vector<RB> rbins;
    int K = 0;
    std::vector<V2> U; std::vector<Z> R;
    std::vector<PP> box;
    std::vector<std::vector<V2>> normals; std::vector<std::vector<Frac>> hs; std::vector<std::vector<Pt>> verts;
    std::map<std::pair<int, int>, std::vector<Frac>> thr_cache;

    const std::vector<std::string>& take() {
        need(pos < lines.size(), "unexpected end of file");
        need(!lines[pos].empty(), "empty line " + std::to_string(pos + 1));
        return lines[pos++];
    }
    void load(const std::string& path) {
        std::ifstream f(path, std::ios::binary);
        need(bool(f), "cannot read file");
        std::string ln;
        while (std::getline(f, ln)) {
            for (char ch : ln) need((unsigned char)ch < 128, "malformed input: not ASCII");
            std::vector<std::string> tok; std::istringstream is(ln); std::string t;
            while (is >> t) tok.push_back(t);
            lines.push_back(tok);
        }
        while (!lines.empty() && lines.back().empty()) lines.pop_back();
    }
    void parse_header() {
        auto t = take(); need(t[0] == "L" && t.size() == 2, "expected L"); L = to_rat(t[1]); need(L > 0, "L must be positive");
        t = take(); need(t[0] == "RHO" && t.size() == 2, "expected RHO"); rho = to_rat(t[1]);
        need(rho > 0 && rho < Q(1, 2), "RHO must lie strictly between 0 and 1/2");
        t = take(); need(t[0] == "MARKS" && t.size() == 2, "expected MARKS");
        long k = to_int(t[1]).get_si(); need(k >= 1, "no marks");
        std::set<std::pair<std::string, std::string>> seen;
        for (long i = 0; i < k; i++) {
            t = take(); need(t.size() == 2, "bad mark line");
            Q x = to_rat(t[0]), y = to_rat(t[1]);
            marks.push_back(Q2{x, y});
            seen.insert({x.get_str(), y.get_str()});
        }
        need((long)seen.size() == k, "marks are not pairwise distinct");
        t = take(); need(t[0] == "GRID" && t.size() == 2, "expected GRID");
        long g = to_int(t[1]).get_si(); need(g >= 2, "grid needs two breakpoints");
        for (long i = 0; i < g; i++) { t = take(); need(t.size() == 2, "bad grid line"); grid.push_back({to_int(t[0]), to_int(t[1])}); }
        t = take(); need(t[0] == "TILES" && t.size() >= 2, "expected TILES");
        long r = to_int(t[1]).get_si(); need(r >= 1 && (long)t.size() == 2 + r, "bad TILES line");
        std::set<long> ts;
        for (long i = 0; i < r; i++) { long m = to_int(t[2 + i]).get_si(); need(m >= 0 && m < k, "tile mark out of range"); tiles.push_back(m); ts.insert(m); }
        need((long)ts.size() == r, "tiles are not pairwise distinct");
        t = take(); need(t[0] == "ASSIGNED" && t.size() >= 2, "expected ASSIGNED");
        long s = to_int(t[1]).get_si(); need((long)t.size() == 2 + s, "bad ASSIGNED line");
        for (long i = 0; i < s; i++) { long m = to_int(t[2 + i]).get_si(); need(m >= 0 && m < k, "assigned mark out of range"); assigned.insert(m); }
        need((long)assigned.size() == s, "assigned marks repeat");
        for (long m : tiles) need(assigned.count(m) > 0, "ASSIGNED does not contain the tiles");
        for (;;) {
            t = take();
            if (t[0] == "PROOF") { need(t.size() == 1, "bad PROOF line"); break; }
            need(ext, "header line " + t[0] + " needs --ext");
            if (t[0] == "RHALF") {
                need(t.size() == 5, "bad RHALF line");
                long i = to_int(t[1]).get_si(); Z A = to_int(t[2]), B = to_int(t[3]), C = to_int(t[4]);
                need(i >= 0 && i < r, "RHALF tile out of range"); need(!(A == 0 && B == 0), "RHALF with A = B = 0");
                rhalf.push_back(RH{i, A, B, C});
            } else if (t[0] == "RBINS") {
                need(t.size() == 4, "bad RBINS line");
                long i = to_int(t[1]).get_si(), lo = to_int(t[2]).get_si(), hi = to_int(t[3]).get_si();
                need(i >= 0 && i < r, "RBINS tile out of range");
                need(0 <= lo && lo <= hi && hi < (long)grid.size() - 1, "RBINS range out of order or range");
                rbins.push_back(RB{i, lo, hi});
            } else need(false, "unknown header line " + t[0]);
        }
        proof_start = pos;
    }
    void setup_grid() {
        K = (int)grid.size() - 1;
        for (auto& pq : grid) need(pq.second > 0 && pq.first >= 0, "grid breakpoint must be p/q with q > 0, p >= 0");
        need(grid[0].first == 0, "t_0 must be 0");
        need(grid[K].first == grid[K].second, "t_K must be 1");
        for (int j = 0; j < K; j++) need(grid[j].first * grid[j + 1].second < grid[j + 1].first * grid[j].second, "breakpoints must increase strictly");
        for (auto& pq : grid) { const Z &p = pq.first, &q = pq.second; U.push_back(V2{q * q - p * p, 2 * p * q}); R.push_back(q * q + p * p); }
        Q half(1, 2), quarter(1, 4);
        for (int a = 0; a < K; a++) {
            const V2 &Ua = U[a], &Ub = U[a + 1]; const Z &Ra = R[a], &Rb = R[a + 1];
            Z cross = Ua.x * Ub.y - Ua.y * Ub.x, dot = Ua.x * Ub.x + Ua.y * Ub.y;
            need(cross > 0, "bin of non-positive width"); need(dot > 0, "bin not narrower than a quarter turn");
            Q h1(Z(Ua.x + Ua.y), Z(2 * Ra)), h2(Z(Ub.x + Ub.y), Z(2 * Rb)); h1.canonicalize(); h2.canonicalize();
            Q ha = h1 < h2 ? h1 : h2, lo = ha, hi = L - ha;
            if (hi < lo) box.push_back(EMPTY);
            else box.push_back(mk(dedupe({pt(lo, lo), pt(hi, lo), pt(hi, hi), pt(lo, hi)})));
            Q2 ua{Q(Ua.x, Ra), Q(Ua.y, Ra)}, ub{Q(Ub.x, Rb), Q(Ub.y, Rb)};
            ua.x.canonicalize(); ua.y.canonicalize(); ub.x.canonicalize(); ub.y.canonicalize();
            Q s(cross, Z(Ra * Rb)), c(dot, Z(Ra * Rb)); s.canonicalize(); c.canonicalize();
            Q lam = (1 - s) / (2 * c);
            Q2 A{ua.x / 2, ua.y / 2}, B{ub.x / 2, ub.y / 2}, jub = rotq(ub, 1);
            Q2 Kv{ub.x / 2 + lam * jub.x, ub.y / 2 + lam * jub.y};
            std::vector<Q2> vs;
            for (int e = 0; e < 4; e++) { vs.push_back(rotq(A, e)); vs.push_back(rotq(B, e)); vs.push_back(rotq(Kv, e)); }
            for (const Q2& p : vs) for (int e = 0; e < 4; e++) {
                Q2 ea = rotq(ua, e), eb = rotq(ub, e);
                bool in_cone = (ea.x * p.y - ea.y * p.x >= 0) && (p.x * eb.y - p.y * eb.x >= 0);
                if (in_cone) need(p.x * p.x + p.y * p.y <= quarter, "inner shape: vertex too far");
                else need(ea.x * p.x + ea.y * p.y <= half && eb.x * p.x + eb.y * p.y <= half, "inner shape: vertex outside an end square");
            }
            for (const Q2& p : vs) { bool found = false; for (const Q2& w : vs) if (w.x == -p.x && w.y == -p.y) found = true; need(found, "inner shape is not symmetric"); }
            std::vector<V2> nn; std::vector<Frac> hh; std::vector<Pt> vv;
            for (int k = 0; k < 12; k++) {
                const Q2 &p = vs[k], &q = vs[(k + 1) % 12];
                Q nx = q.y - p.y, ny = p.x - q.x;
                need(!(nx == 0 && ny == 0), "inner shape: repeated vertex");
                Q h = nx * p.x + ny * p.y;
                for (const Q2& w : vs) need(nx * w.x + ny * w.y <= h, "inner shape is not convex");
                need(h > 0, "inner shape: origin not interior");
                Z g; mpz_gcd(g.get_mpz_t(), nx.get_den().get_mpz_t(), ny.get_den().get_mpz_t());
                Z m = nx.get_den() * ny.get_den() / g;
                Q nxm = nx * m, nym = ny * m;
                Z ix = nxm.get_num(), iy = nym.get_num();
                mpz_gcd(g.get_mpz_t(), ix.get_mpz_t(), iy.get_mpz_t());
                ix /= g; iy /= g;
                Q hq = Q(ix) * p.x + Q(iy) * p.y;
                nn.push_back(V2{ix, iy}); hh.push_back({hq.get_num(), hq.get_den()});
            }
            for (const Q2& p : vs) vv.push_back(pt(p.x, p.y));
            normals.push_back(nn); hs.push_back(hh); verts.push_back(vv);
        }
        for (const Q2& m : marks) markpt.push_back(pt(m.x, m.y));
    }
    const std::vector<Frac>& thr(int a, int b) {
        auto key = std::make_pair(a, b);
        auto it = thr_cache.find(key);
        if (it != thr_cache.end()) return it->second;
        std::vector<Frac> out;
        for (int k = 0; k < 12; k++) {
            Frac s = max_dot(verts[b], normals[a][k]);
            const Frac& h = hs[a][k];
            out.push_back({h.first * s.second + s.first * h.second, h.second * s.second});
        }
        return thr_cache.emplace(key, out).first->second;
    }
    const std::vector<Frac>& poly_sup(const PP& P, int b) {
        auto it = P->sup.find(b);
        if (it != P->sup.end()) return it->second;
        std::vector<Frac> t;
        for (int k = 0; k < 12; k++) t.push_back(max_dot(P->v, normals[b][k]));
        return P->sup.emplace(b, t).first->second;
    }
};

typedef std::vector<PP> Row;
typedef std::shared_ptr<Row> RowP;

static std::string frac_str(const Frac& f) { Q q(f.first, f.second); q.canonicalize(); return q.get_num().get_str() + "/" + q.get_den().get_str(); }

static void write_leaf(std::ofstream& out, long n, Cert& c, const std::vector<RowP>& state) {
    static const long dx[8] = {1, -1, 0, 0, 1, -1, -1, 1}, dy[8] = {0, 0, 1, -1, 1, -1, 1, -1};
    out << "HLEAF " << n << "\n";
    for (size_t i = 0; i < state.size(); i++) {
        const Row& row = *state[i];
        std::string runs; std::vector<Pt> pts;
        int a = 0;
        while (a < c.K) {
            if (!row[a]->v.empty()) {
                int b = a; while (b + 1 < c.K && !row[b + 1]->v.empty()) b++;
                runs += " " + std::to_string(a) + "-" + std::to_string(b);
                for (int q = a; q <= b; q++) pts.insert(pts.end(), row[q]->v.begin(), row[q]->v.end());
                a = b + 1;
            } else a++;
        }
        // the Python program writes "bins " followed by the runs joined by spaces
        out << "HT " << i << " " << c.tiles[i] << " bins " << (runs.empty() ? "" : runs.substr(1));
        if (!pts.empty()) { out << " r"; for (int d = 0; d < 8; d++) out << " " << frac_str(max_dot(pts, V2{Z(dx[d]), Z(dy[d])})); }
        out << "\n";
    }
}

int main(int argc, char** argv) {
    std::string path, leaves; bool ext = false;
    for (int i = 1; i < argc; i++) {
        std::string a = argv[i];
        if (a == "--ext") ext = true;
        else if (a == "--leaves" && i + 1 < argc) leaves = argv[++i];
        else path = a;
    }
    long cnt[5] = {0, 0, 0, 0, 0}, cut_empty = 0, splits = 0, nleaves = 0, hleaves = 0, steps = 0;
    std::set<long> used; std::string verdict = "ACCEPT", why; int K = 0;
    std::ofstream leaf_out; if (!leaves.empty()) leaf_out.open(leaves);
    try {
        Cert c; c.ext = ext; c.load(path); c.parse_header(); c.setup_grid();
        K = c.K;
        long r = (long)c.tiles.size();
        Z rho_n = c.rho.get_num(), rho_d = c.rho.get_den();
        for (long m : c.tiles) used.insert(m);
        // initial state
        std::vector<RowP> state;
        std::map<long, std::set<long>> keep;
        for (auto& rb : c.rbins) for (long a = rb.lo; a <= rb.hi; a++) keep[rb.i].insert(a);
        for (long i = 0; i < r; i++) {
            Row row(c.box.begin(), c.box.end());
            if (keep.count(i)) for (int a = 0; a < K; a++) if (!keep[i].count(a)) row[a] = EMPTY;
            for (auto& rh : c.rhalf) if (rh.i == i) {
                for (int a = 0; a < K; a++) {
                    if (row[a]->v.empty()) continue;
                    std::vector<Z> s; for (const Pt& p : row[a]->v) s.push_back(1024 * (rh.A * p.X + rh.B * p.Y) - rh.C * p.W);
                    row[a] = mk(clip(row[a]->v, s));
                }
            }
            state.push_back(std::make_shared<Row>(row));
        }
        std::vector<std::vector<RowP>> stack;
        size_t pos = c.proof_start, nlines = c.lines.size();
        bool done = false;
        while (!done) {
            need(pos < nlines, "the proof ends before the tree is closed");
            const std::vector<std::string>& tok = c.lines[pos++];
            need(!tok.empty(), "empty proof line " + std::to_string(pos));
            steps++;
            std::string st = "step " + std::to_string(steps) + ": ";
            const std::string& op = tok[0];
            if (op == "C") {
                need(tok.size() == 9, st + "a cut has eight integers");
                Z zi = to_int(tok[1]), za = to_int(tok[2]), A = to_int(tok[3]), B = to_int(tok[4]), C = to_int(tok[5]), zr = to_int(tok[6]), zx = to_int(tok[7]), zy = to_int(tok[8]);
                need(zi >= 0 && zi < r && za >= 0 && za < K, st + "tile or bin out of range");
                need(zr == 0 || zr == 1 || zr == 2 || zr == 4, st + "reason " + zr.get_str() + " is not supported");
                long i = zi.get_si(), a = za.get_si(), rr = zr.get_si();
                long mi = c.tiles[i];
                long x = 0, y = 0;
                if (rr == 0) { need(zx >= 0 && zx <= 3, st + "reason 0 needs e in 0..3"); x = zx.get_si(); }
                else if (rr == 1) {
                    need(zx >= 0 && zx < (long)c.markpt.size() && zx != mi, st + "reason 1 needs another mark");
                    need(zy >= 0 && zy <= 3, st + "reason 1 needs e in 0..3"); x = zx.get_si(); y = zy.get_si();
                } else if (rr == 2) {
                    need(zx.fits_slong_p() && c.assigned.count(zx.get_si()) && zx != mi, st + "reason 2 needs another assigned mark");
                    x = zx.get_si(); used.insert(x);
                } else { need(zx >= 0 && zx < r && zx != i, st + "reason 4 needs another tile"); x = zx.get_si(); }
                PP P = (*state[i])[a];
                const std::vector<Pt>& v = P->v;
                if (A == 0 && B == 0) need(C < 0, st + "A = B = 0 needs C < 0");
                std::vector<Z> s, sneg;
                for (const Pt& p : v) { Z t = 1024 * (A * p.X + B * p.Y) - C * p.W; s.push_back(t); sneg.push_back(-t); }
                std::vector<Pt> Xv = clip(v, sneg);
                if (Xv.empty()) { cut_empty++; continue; }
                if (rr == 0) {
                    const Pt& M = c.markpt[mi];
                    for (long kk = a; kk <= a + 1; kk++) {
                        V2 E = rot(c.U[kk], x);
                        Z rhs = rho_n * c.R[kk] * M.W;
                        for (const Pt& w : Xv) {
                            Z lhs = rho_d * (E.x * (M.X * w.W - w.X * M.W) + E.y * (M.Y * w.W - w.Y * M.W));
                            need(lhs > rhs * w.W, st + "reason 0 fails");
                        }
                    }
                    cnt[0]++;
                } else if (rr == 1) {
                    const Pt &M = c.markpt[mi], &N = c.markpt[x];
                    for (long kk = a; kk <= a + 1; kk++) {
                        V2 E = rot(c.U[kk], y);
                        V2 gs[4]; for (int e = 0; e < 4; e++) gs[e] = rot(E, e);
                        for (const Pt& w : Xv) {
                            Z lhs = (E.x * (M.X * w.W - w.X * M.W) + E.y * (M.Y * w.W - w.Y * M.W)) * N.W;
                            Z dxx = N.X * w.W - w.X * N.W, dyy = N.Y * w.W - w.Y * N.W;
                            for (int e = 0; e < 4; e++) need(lhs > (gs[e].x * dxx + gs[e].y * dyy) * M.W, st + "reason 1 fails");
                        }
                    }
                    cnt[1]++;
                } else if (rr == 2) {
                    const Pt& N = c.markpt[x];
                    for (const Pt& w : Xv) {
                        Z dxx = N.X * w.W - w.X * N.W, dyy = N.Y * w.W - w.Y * N.W, nww = N.W * w.W;
                        for (int kk = 0; kk < 12; kk++) {
                            const Frac& h = c.hs[a][kk];
                            need(h.second * (c.normals[a][kk].x * dxx + c.normals[a][kk].y * dyy) < h.first * nww, st + "reason 2 fails");
                        }
                    }
                    cnt[2]++;
                } else {
                    std::vector<Frac> minw_a;
                    for (int kk = 0; kk < 12; kk++) minw_a.push_back(min_dot(Xv, c.normals[a][kk]));
                    const Row& row = *state[x];
                    for (int b = 0; b < K; b++) {
                        const PP& Pb = row[b];
                        if (Pb->v.empty()) continue;
                        const std::vector<Frac>& sup_a = c.poly_sup(Pb, a);
                        const std::vector<Frac>& tab = c.thr(a, b);
                        for (int kk = 0; kk < 12; kk++) {
                            const Frac &p = sup_a[kk], &w = minw_a[kk], &t = tab[kk];
                            need((p.first * w.second - w.first * p.second) * t.second < t.first * p.second * w.second, st + "reason 4 fails");
                        }
                        const std::vector<Frac>& sup_b = c.poly_sup(Pb, b);
                        const std::vector<Frac>& tba = c.thr(b, a);
                        for (int kk = 0; kk < 12; kk++) {
                            const Frac& p = sup_b[kk]; Frac w = min_dot(Xv, c.normals[b][kk]); const Frac& t = tba[kk];
                            need((p.first * w.second - w.first * p.second) * t.second < t.first * p.second * w.second, st + "reason 4 fails");
                        }
                    }
                    cnt[4]++;
                }
                std::vector<Pt> nv = clip(v, s);
                if (state[i].use_count() > 1) state[i] = std::make_shared<Row>(*state[i]);
                (*state[i])[a] = mk(std::move(nv));
            } else if (op == "S") {
                need(tok.size() == 4, st + "a split has three integers");
                Z zi = to_int(tok[1]), zk = to_int(tok[2]), val = to_int(tok[3]);
                need(zi >= 0 && zi < r, st + "tile out of range");
                need(zk == 0 || zk == 1 || zk == 2, st + "unknown split kind");
                long i = zi.get_si(), kind = zk.get_si();
                const Row& row = *state[i];
                Row first(K), second(K);
                for (int a = 0; a < K; a++) {
                    if (kind == 2) { first[a] = (Z(a) < val) ? row[a] : EMPTY; second[a] = (Z(a) >= val) ? row[a] : EMPTY; continue; }
                    const PP& P = row[a];
                    if (P->v.empty()) { first[a] = EMPTY; second[a] = EMPTY; continue; }
                    std::vector<Z> s, sneg;
                    for (const Pt& p : P->v) { Z t = 1024 * (kind == 0 ? p.X : p.Y) - val * p.W; s.push_back(t); sneg.push_back(-t); }
                    std::vector<Pt> v1 = clip(P->v, s), v2 = clip(P->v, sneg);
                    first[a] = (v1 == P->v) ? P : mk(std::move(v1));
                    second[a] = (v2 == P->v) ? P : mk(std::move(v2));
                }
                std::vector<RowP> other = state;
                other[i] = std::make_shared<Row>(second);
                stack.push_back(other);
                state[i] = std::make_shared<Row>(first);
                splits++;
            } else if (op == "E" || op == "H") {
                if (op == "E") {
                    need(tok.size() == 2, st + "leaf E has one integer");
                    Z zi = to_int(tok[1]); need(zi >= 0 && zi < r, st + "tile out of range");
                    for (const PP& P : *state[zi.get_si()]) need(P->v.empty(), st + "leaf E on a tile that still has poses");
                    nleaves++;
                } else {
                    need(ext, st + "leaf H needs --ext");
                    need(tok.size() == 1, st + "bad leaf H");
                    if (leaf_out.is_open()) write_leaf(leaf_out, hleaves, c, state);
                    hleaves++;
                }
                if (!stack.empty()) { state = stack.back(); stack.pop_back(); } else done = true;
            } else if (op == "G" || op == "M") need(false, st + "step type " + op + " is not supported by this checker");
            else need(false, st + "unknown step " + op);
        }
        need(pos == nlines, "lines remain after the tree is closed");
    } catch (Reject& e) { verdict = "REJECT"; why = e.why; }
    catch (std::exception& e) { verdict = "REJECT"; why = std::string("malformed input: ") + e.what(); }
    std::string u; for (long m : used) u += (u.empty() ? "" : ", ") + std::to_string(m);
    for (char& ch : why) if (ch == '"' || ch == '\\') ch = '\'';
    printf("%s {\"bins\": %d, \"cut0\": %ld, \"cut1\": %ld, \"cut2\": %ld, \"cut4\": %ld, \"cut_empty\": %ld, \"hleaves\": %ld, \"leaves\": %ld, \"splits\": %ld, \"steps\": %ld, \"used\": [%s], \"verdict\": \"%s\", \"why\": \"%s\"}\n",
           verdict.c_str(), K, cnt[0], cnt[1], cnt[2], cnt[4], cut_empty, hleaves, nleaves, splits, steps, u.c_str(), verdict.c_str(), why.c_str());
    return verdict == "ACCEPT" ? 0 : 1;
}
