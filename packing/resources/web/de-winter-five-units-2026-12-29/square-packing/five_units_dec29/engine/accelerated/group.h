#include <map>

// A list of boxes related by translations with integer coordinates.
namespace periodic_cover {
constexpr int T = 121;  // 11 x 11
static_assert(T<=128,"Patch identifiers must fit in the active mask.");
using Z = std::int32_t;
struct Patch { I x,y; };
struct Element {
  Rect r;
  __uint128_t valid=0;
  int shift;
  std::array<Z,T> weights;
  std::array<int,T> ids;
  Element(const Rect &input) : r(input), shift(0) {
    weights.fill(0); ids.fill(-1);
    // r is an inner rectangle. Its unit-density integral is used as the area's unit.
    r.den = DS;
    // Enclose every possible outward rounding of this inner rectangle.
    r.X0 = r.x0-1; r.X1 = r.x1+1; r.Y0 = r.y0-1; r.Y1 = r.y1+1;
    r.inner = r.m = area_mass(W(2)*(r.x1-r.x0)*(r.y1-r.y0),r);
    while ((r.inner >> shift) >= (1<<27)) ++shift;
  }
};
struct Bound { I x,y,z,t; };
struct Item {
  int id;
  std::int32_t vals[6] = {0,0,0,0,-1,-1};
  Item(int n):id(n){}
};
struct Layer {
  std::vector<Item> rem;
  std::vector<Entry> scratch;
};
std::array<Layer,95> layers;
struct Group {
  std::vector<Element> cells;
  std::vector<Patch> shifts;
  std::vector<Item> base;
  bool cut_x,cut_y;
};
constexpr I target=I(1)<<54;
constexpr I restore=target/M;

// Exact floor(x / 2^s). Avoid shifting a negative signed integer.
static I down(I x,int s) {
  return x<0 ? -1-((-1-x)>>s) : (x>>s);
}
static bool shared(const Group &group,Box b,std::vector<Item> &src,const I *inherited,int depth,int reuse,int keep,
                   const int *active,int count) {
  if (++nodes>cap || depth>94) return false;
  maxdepth = std::max(maxdepth, depth);
  Layer &layer=layers[depth];
  auto &rem=layer.rem;
  rem.clear();
  rem.reserve(src.size());
  Bound sums[T];
  std::fill_n(sums,count,Bound{});
  __uint128_t maskset=0;
  for(int k=0;k<count;k++)maskset|=__uint128_t(1)<<active[k];
  I full[T];
  for(int k=0;k<count;k++) full[active[k]]=inherited[active[k]];
  I ps[4][2]={{b.x0,b.y0},{b.x1,b.y0},{b.x0,b.y1},{b.x1,b.y1}};
  const double radius=(c+s)*side+24+double(G)*angles[cursor].num/AQ;
  const double xmin=b.x0-radius,xmax=b.x1+radius,ymin=b.y0-radius,ymax=b.y1+radius;
  bool small = b.x1-b.x0<=G/8 && b.y1-b.y0<=G/8;
  double xspread=0,yspread=0;
  for(auto &parent:src) {
    const Element &el=group.cells[parent.id];
    if(!(el.valid&maskset)) continue;
    const Rect &r=el.r;
    if(r.X1<xmin || r.X0>xmax || r.Y1<ymin || r.Y0>ymax) continue;
    const I l=r.X0-b.x1,t=r.X1-b.x0,d=r.Y0-b.y1,h=r.Y1-b.y0;
    const I K=(G/2+8+G*angles[cursor].num/AQ)*G;
    if(l>G || t< -G || d>G || h< -G) continue;
    if(l>= -2*G && t<=2*G && d>= -2*G && h<=2*G &&
       (a0*l+b0*d>K || a0*t+b0*h< -K || -b0*t+a0*d>K || -b0*l+a0*h< -K)) continue;
    if(enclosed(r,b)) {
      for(int k=0;k<count;k++) {
        int id=active[k], original=el.ids[id];
        if(original>=0)full[id]+=rs[original].m;
      }
      continue;
    }
    auto &child=rem.emplace_back(parent.id);
    if(!small) continue;
    I v[4];
    I q=0;
    auto get=[&](int j)->Z{
      I raw=short_clip(r,ps[j][0],ps[j][1]);
      if(raw<0 || raw>r.inner) std::abort();
      ++clips;
      return raw?Z(isqrt(raw)):0;
    };
    if(reuse){
      int a=keep^reuse,d=a+3-reuse;
      if(parent.vals[4]<0){
        parent.vals[4]=get(a);
        parent.vals[5]=get(d);
      }
      v[a]=child.vals[a]=parent.vals[4];
      v[d]=child.vals[d]=parent.vals[5];
      v[keep]=child.vals[keep]=parent.vals[keep];
      v[keep+3-reuse]=child.vals[keep+3-reuse]=parent.vals[keep+3-reuse];
    }else{
      Single cut;
      I l=r.x0-b.x1,t=r.x1-b.x0,d=r.y0-b.y1,h=r.y1-b.y0;
      if (l>=-2*G && t<=2*G && d>=-2*G && h<=2*G && cut.init(l,t,d,h)) {
        I dx=b.x1-b.x0,dy=b.y1-b.y0;
        I A=cut.A,B=cut.B, z=(G/2-4)*G-A*(A>=0?l+dx:t)-B*(B>=0?d+dy:h);
        I X=A*dx,Y=B*dy;
        auto at=[&](I slack)->Z {
          I raw=area_mass(twice(r.x1-r.x0,r.y1-r.y0,std::abs(A),std::abs(B),slack),r);
          if(raw<0 || raw>r.inner) std::abort();
          return raw?Z(isqrt(raw)):0;
        };
        v[0]=child.vals[0]=at(z);
        v[1]=child.vals[1]=at(z+X);
        v[2]=child.vals[2]=at(z+Y);
        v[3]=child.vals[3]=at(z+X+Y);
        clips+=4;
      } else {
        for(int j=0;j<4;j++)v[j]=child.vals[j]=get(j);
      }
    }
    q=v[0]+v[1]+v[2]+v[3];
    if(!q) continue;
    xspread+=(v[0]-v[1])*(v[0]-v[1])+(v[2]-v[3])*(v[2]-v[3]);
    yspread+=(v[0]-v[2])*(v[0]-v[2])+(v[1]-v[3])*(v[1]-v[3]);
    if(!v[0] || !v[1] || !v[2] || !v[3]) continue;
    // A common affine minorant on the four barycentric weights.
    q/=4;
    int a=int(down(q*(2*v[0]-q),el.shift));
    int b1=int(down(q*(2*v[1]-q),el.shift));
    int c1=int(down(q*(2*v[2]-q),el.shift));
    int d1=int(down(q*(2*v[3]-q),el.shift));
    for(int k=0;k<count;k++){
      int id=active[k]; I w=el.weights[id]; Bound &t=sums[k];
      t.x+=w*a; t.y+=w*b1; t.z+=w*c1; t.t+=w*d1;
    }
  }
  int need[T]; int size=0;
  for(int k=0;k<count;k++){
    int id=active[k]; Bound value=sums[k];
    I mass=full[id]*restore+std::min({value.x,value.y,value.z,value.t});
    if (mass>=target) {
      least=std::min(least,mass/restore);
    } else {
      // Each topmost unit interval is allowed to overhang the root.
      // No eligible center lies strictly beyond its true upper limit.
      const auto &d=angles.front();
      I x=group.shifts[id].x,y=group.shifts[id].y;
      if(b.x0+x<=d.hi && b.y0+y<=d.top)
        need[size++]=id;
    }
  }
  if(size==0){ leaves++; return true; }
  // With very few patches, the original one-box routine is cheaper.
  if(size<=1 || std::max(b.x1-b.x0,b.y1-b.y0)<G/8192) {
    auto &list=layer.scratch;
    for(int index=0;index<size;index++){
      int id=need[index];
      list.clear();
      for(auto &e:rem) {
        int original=group.cells[e.id].ids[id];
        if (original>=0) list.emplace_back(original);
      }
      I x=group.shifts[id].x,y=group.shifts[id].y;
      const auto &d=angles.front();
      Box box{b.x0+x,b.y0+y,
              std::min(b.x1+x,d.hi),std::min(b.y1+y,d.top)};
      if(box.x0>box.x1 || box.y0>box.y1)continue;
      if(!fast_decide(box,list,full[id],depth+1)) return false;
    }
    return true;
  }
  int here=cursor;
  auto dir=angles[here];
  I w=b.x1-b.x0,h=b.y1-b.y0;
  if(dir.count && std::min(w,h)<=dir.num*G*4/AQ){
    ++changes;
    for(int j=dir.start;j<dir.start+dir.count;j++){
      // Clip an angle-dependent lower edge only in unshifted coordinates.
      Box next=b;
      if(group.cut_x)next.x0=std::max(next.x0,angles[j].lo);
      if(group.cut_y)next.y0=std::max(next.y0,angles[j].bottom);
      if(next.x0>next.x1 || next.y0>next.y1)continue;
      select_direction(j);
      if(!shared(group,next,rem,full,depth+1,0,0,need,size))return false;
    }
    select_direction(here); return true;
  }
  bool byx=w>=h;
  if(small && std::min(w,h)>1 && w<64*h && h<64*w && xspread+yspread>0)
    byx=xspread>yspread;
  Box u=b,v=b;
  if(byx)u.x1=v.x0=b.x0+w/2;
  else u.y1=v.y0=b.y0+h/2;
  int mask=small?(byx?1:2):0;
  return shared(group,u,rem,full,depth+1,mask,0,need,size) &&
         shared(group,v,rem,full,depth+1,mask,mask,need,size);
}
// Axis type 0 is the full unit intervals (including the rounded-up
// upper interval). Type 1 is the lower wall.
struct Axis {
  int type,start,count;
  I lo,hi;
};

static bool assemble(Group &g, Axis ax, Axis ay) {
  const int count=ax.count*ay.count;
  if(count<4 || count>T)return false;
  g.cut_x=ax.type==1;
  g.cut_y=ay.type==1;
  for(int x=ax.start;x<ax.start+ax.count;x++)
    for(int y=ay.start;y<ay.start+ay.count;y++)
      g.shifts.push_back({x*G,y*G});
  W budget[T]={};
  long long entries=0;
  std::map<std::array<I,4>,int> index;
  for(int k=0;k<int(rs.size());k++){
    const Rect &source=rs[k];
    if(source.x1-source.x0>G || source.y1-source.y0>G) return false;
    int a=std::max(ax.start,int(source.x0/G)-1);
    int b=std::min(ax.start+ax.count-1,int((source.x1-1)/G)+1);
    int c=std::max(ay.start,int(source.y0/G)-1);
    int d=std::min(ay.start+ay.count-1,int((source.y1-1)/G)+1);
    if(a>b || c>d) continue;
    for(int i=a;i<=b;i++)for(int j=c;j<=d;j++) {
      int id=(i-ax.start)*ay.count+j-ay.start;
      I x=g.shifts[id].x,y=g.shifts[id].y;
      Rect r=source;
      r.x0-=x; r.x1-=x; r.y0-=y; r.y1-=y;
      std::array<I,4> key{r.x0,r.y0,r.x1,r.y1};
      auto p=index.emplace(key,g.cells.size());
      if(p.second) {
        if(g.cells.size()>=4096)return false;
        g.cells.emplace_back(r);
      }
      Element &el=g.cells[p.first->second];
      if(el.ids[id]>=0 || el.r.X0>source.X0-x || el.r.X1<source.X1-x ||
         el.r.Y0>source.Y0-y || el.r.Y1<source.Y1-y) return false;
      I weight=r.den>>(26-el.shift);
      if(weight>INT32_MAX)return false;
      // Guard every partial sum including mixtures of supports and
      // inherited whole masses. A discarded slot contributes zero.
      I limit=(el.r.inner+((I(1)<<el.shift)-1))>>el.shift;
      budget[id]+=std::max(W(limit)*weight,W(source.m)*restore);
      if(budget[id]>std::numeric_limits<I>::max())return false;
      el.ids[id]=k;
      el.valid|=__uint128_t(1)<<id;
      el.weights[id]=Z(weight);
      ++entries;
    }
  }
  if(entries<3*static_cast<long long>(g.cells.size()))return false;
  for(int k=0;k<int(g.cells.size());k++) g.base.emplace_back(k);
  return true;
}

struct Slot {
  Group g;
  bool built=false,usable=false;
};
static std::array<Slot,4> slots;
static int last_x=-1,last_y=-1;
// Call reset on replacing the grid even if its dimensions do not change.
static void reset() {
  for(auto &slot:slots)slot=Slot{};
  last_x=last_y=-1;
}

static bool cover(Box b){
  if(strip_mode || b.x0>G || b.y0>G || b.x1<4*G || b.y1<4*G)
    return fast_decide(b,all_rectangles,0,0);
  int nx=int((b.x1+G-1)/G)-1,ny=int((b.y1+G-1)/G)-1;
  if(nx!=last_x || ny!=last_y){
    reset(); last_x=nx;last_y=ny;
  }
  Axis xs[2]={{0,1,nx,0,G},{1,0,1,b.x0,G}};
  Axis ys[2]={{0,1,ny,0,G},{1,0,1,b.y0,G}};
  int active[T]; for(int i=0;i<T;i++)active[i]=i;
  I full[T]={};
  for(auto ax:xs)for(auto ay:ys){
    if(ax.lo>=ax.hi || ay.lo>=ay.hi)continue;
    Slot &slot=slots[2*ax.type+ay.type];
    if(!slot.built){
      slot.built=true;
      slot.usable=assemble(slot.g,ax,ay);
      if(!slot.usable)slot.g=Group{};
    }
    if(!slot.usable){
      if(!ax.type && !ay.type)return fast_decide(b,all_rectangles,0,0);
      Box part{ax.lo+ax.start*G,ay.lo+ay.start*G,
               ax.hi+(ax.start+ax.count-1)*G,ay.hi+(ay.start+ay.count-1)*G};
      part.x1=std::min(part.x1,b.x1); part.y1=std::min(part.y1,b.y1);
      if(!fast_decide(part,all_rectangles,0,0))return false;
      continue;
    }
    Box part{ax.lo,ay.lo,ax.hi,ay.hi};
    if(!shared(slot.g,part,slot.g.base,full,0,0,0,active,ax.count*ay.count))return false;
  }
  return true;
}
}
