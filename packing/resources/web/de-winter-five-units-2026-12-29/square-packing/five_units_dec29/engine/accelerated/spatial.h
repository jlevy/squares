// Adapted from ../smallhigh/speedup/split.cpp by OpenAI ChatGPT and Codex.
// See ../LICENSE-de-Winter.txt and ../ref/notices/ for inherited notices.
// The dyadic clipping tests and triangle bounds are included unchanged.
struct Single {
  I A, B;
  // For a fixed sign, the same linear cut suffices throughout the box.
  bool init(I l, I t, I d, I h) {
    constexpr I K = (G / 2 - 4) * G;
    I a = a0, b = b0, e = e0, f = f0;
    I u0=a*l+b*d, u1=a*t+b*h, v0=a*d-b*t, v1=a*h-b*l;
    I U=e*l+f*d, V=e*t+f*h, P=e*d-f*t, Q=e*h-f*l;
    I ru=K-std::max(-U,V), rv=K-std::max(-P,Q);
    if ((u1>rv)+(u0<-rv)+(v1>ru)+(v0<-ru)!=1)
      return false;
    if (u1>rv || u0<-rv) {
      if (P<0 && Q>0) return false;
      I sign=u1>rv?1:-1;
      A=sign*a+(P>=0?-f:f);
      B=sign*b+(P>=0?e:-e);
    } else {
      if (U<0 && V>0) return false;
      I sign=v1>ru?1:-1;
      A=-sign*b+(U>=0?e:-e);
      B=sign*a+(U>=0?f:-f);
    }
    return true;
  }
};
bool fast_decide(Box b, std::vector<Entry> &src, I inherited, int depth, int reuse = 0, int keep = 0) {
  if (++nodes > cap || depth > 94)
    return false;
  maxdepth = std::max(maxdepth, depth);
  I full = inherited;
  double xspread = 0, yspread = 0;
  Triangle tri[4];
  I common[4][4] = {};
  // Each live depth owns its pending list. Only same-angle children of a
  // small box can modify its two shared split-line values.
  static std::array<std::vector<Entry>, 95> pending;
  auto &rem = pending[depth];
  rem.clear();
  rem.reserve(src.size());
  const I dx=b.x1-b.x0, dy=b.y1-b.y0;
  I ps[4][2] = {{b.x0, b.y0}, {b.x1, b.y0}, {b.x0, b.y1}, {b.x1, b.y1}};
  // An overly aggressive exclusion can only remove nonnegative mass.
  const double radius = (c + s) * side + 8 + double(G) * angles[cursor].num / AQ;
  const double pad = 16;
  double xmin = b.x0 - radius - pad, xmax = b.x1 + radius + pad, ymin = b.y0 - radius - pad,
         ymax = b.y1 + radius + pad;

  bool small = b.x1 - b.x0 <= G / 8 && b.y1 - b.y0 <= G / 8;
  I corners[4] = {};
  for (auto &parent : src) {
    int id = parent.id;
    const Rect &r = rs[id];
    if (r.X1 < xmin || r.X0 > xmax || r.Y1 < ymin || r.Y0 > ymax)
      continue;
    if (b.x1 - b.x0 <= G && b.y1 - b.y0 <= G) {
      const I l = r.X0 - b.x1, t = r.X1 - b.x0, d = r.Y0 - b.y1, h = r.Y1 - b.y0;
      const I K = (G / 2 + 8 + G * angles[cursor].num / AQ) * G;
      if (l > G || t < -G || d > G || h < -G)
        continue;
      if (l >= -2 * G && t <= 2 * G && d >= -2 * G && h <= 2 * G &&
          (a0 * l + b0 * d > K || a0 * t + b0 * h < -K || -b0 * t + a0 * d > K ||
           -b0 * l + a0 * h < -K))
        continue;
    }
    if (enclosed(r, b)) {
      full += r.m;
      continue;
    }
    auto &child = rem.emplace_back(id);
    if (!small)
      continue;
    I v[4];
    auto root=[](I raw) -> std::int32_t { return raw ? std::int32_t(isqrt(raw)) : 0; };
    if (reuse) {
      // The lower/left child writes two new cut vertices. The second
      // child can reuse both, or must compute both if the first skipped.
      int j0=(reuse^keep), j1=j0+(3-reuse);
      if (parent.vals[4]<0) {
        parent.vals[4]=root(short_clip(r,ps[j0][0],ps[j0][1]));
        parent.vals[5]=root(short_clip(r,ps[j1][0],ps[j1][1]));
      }
      v[j0]=child.vals[j0]=parent.vals[4];
      v[j1]=child.vals[j1]=parent.vals[5];
      v[keep]=child.vals[keep]=parent.vals[keep];
      v[keep+3-reuse]=child.vals[keep+3-reuse]=parent.vals[keep+3-reuse];
    } else {
      Single cut;
      I l=r.x0-b.x1,t=r.x1-b.x0,d=r.y0-b.y1,h=r.y1-b.y0;
      if (l>=-2*G && t<=2*G && d>=-2*G && h<=2*G && cut.init(l,t,d,h)) {
        I A=cut.A,B=cut.B, z=(G/2-4)*G-A*(A>=0?l+dx:t)-B*(B>=0?d+dy:h);
        I X=A*dx,Y=B*dy;
        auto at=[&](I slack) {
          return root(area_mass(twice(r.x1-r.x0,r.y1-r.y0,std::abs(A),std::abs(B),slack),r));
        };
        v[0]=child.vals[0]=at(z);
        v[1]=child.vals[1]=at(z+X);
        v[2]=child.vals[2]=at(z+Y);
        v[3]=child.vals[3]=at(z+X+Y);
      } else {
        for(int j=0;j<4;j++) v[j]=child.vals[j]=root(short_clip(r,ps[j][0],ps[j][1]));
      }
    }
    for(int j=0;j<4;j++) corners[j]+=v[j]*v[j];
    int present=(v[0]>0)+(v[1]>0)+(v[2]>0)+(v[3]>0);
    clips+=4;
    xspread += (double)(v[0] - v[1]) * (v[0] - v[1]) + (double)(v[2] - v[3]) * (v[2] - v[3]);
    yspread += (double)(v[0] - v[2]) * (v[0] - v[2]) + (double)(v[1] - v[3]) * (v[1] - v[3]);
    if (present < 3)
      continue;
    // If all four vertices have positive mass, their common 4x4
    // rank-one form serves all four triangular restrictions.
    if (present == 4) {
      for (int j = 0; j < 4; ++j)
        for (int k = j; k < 4; ++k)
          common[j][k] += v[j] * v[k];
      continue;
    }
    tri[0].accumulate(v[0], v[1], v[3]);
    tri[1].accumulate(v[0], v[2], v[3]);
    tri[2].accumulate(v[0], v[1], v[2]);
    tri[3].accumulate(v[1], v[2], v[3]);
  }
  if (small && common[0][0]) {
    constexpr int idx[4][3] = {{0,1,3}, {0,2,3}, {0,1,2}, {1,2,3}};
    for (int j = 0; j < 4; ++j)
      for (int a = 0; a < 3; ++a)
        for (int b = a; b < 3; ++b)
          tri[j].m[a][b] += common[idx[j][a]][idx[j][b]];
  }
  I bound = full;
  if (bound < M) {
    for (int j : {0, 2}) {
      I a = tri[j].bound(M - full);
      if (a + full < M)
        continue;
      I d = tri[j + 1].bound(M - full);
      bound = std::max(bound, full + std::min(a, d));
      if (bound >= M)
        break;
    }
  }
  if (bound >= M) {
    leaves++;
    least = std::min(least, bound);
    return true;
  }
  const int here = cursor;
  const Header d = angles.at(here);
  // For a thin boundary strip split the long coordinate first.
  // This choice changes only which complete partition we try next.
  I span = strip_mode ? std::max(b.x1 - b.x0, b.y1 - b.y0) : std::min(b.x1 - b.x0, b.y1 - b.y0);
  bool under = full + *std::min_element(corners, corners+4) < M;
  if (d.count && span <= d.num * G * (strip_mode ? 4 : under ? 10 : 1) / AQ) {
    changes++;
    for (int j = d.start; j < d.start + d.count; j++) {
      Box r = b;
      r.x0 = std::max(r.x0, angles.at(j).lo);
      r.y0 = std::max(r.y0, angles.at(j).bottom);
      r.x1 = std::min(r.x1, angles.at(j).hi);
      if (strip_mode)
        r.y1 = std::min(r.y1, angles.at(j).top);
      if (r.x1 < r.x0 || r.y1 < r.y0)
        continue;
      select_direction(j);
      if (!fast_decide(r, rem, full, depth + 1))
        return false;
    }
    select_direction(here);
    return true;
  }
  if (std::max(b.x1 - b.x0, b.y1 - b.y0) <= 1) {
    std::cerr << "unresolved angle " << cursor << " " << b.x0 << " " << b.y0 << " bound " << bound
              << "\n";
    return false;
  }
  Box u = b, v = b;
  I w = b.x1 - b.x0, h = b.y1 - b.y0;
  bool byx = w >= h;
  if (std::max(w, h) < G / 7 && std::min(w, h) > 1 && w < 64 * h && h < 64 * w &&
      xspread + yspread > 0)
    byx = xspread > yspread;
  if (byx) {
    I k = b.x0 + (b.x1 - b.x0) / 2;
    u.x1 = k;
    v.x0 = k;
  } else {
    I k = b.y0 + (b.y1 - b.y0) / 2;
    u.y1 = k;
    v.y0 = k;
  }
  int mask = small ? (byx ? 1 : 2) : 0;
  return fast_decide(u, rem, full, depth + 1, mask, 0) && fast_decide(v, rem, full, depth + 1, mask, mask);
}
