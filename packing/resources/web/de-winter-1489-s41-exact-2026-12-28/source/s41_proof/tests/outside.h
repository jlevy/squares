// Distance from (x,y) to the stored polygon of bin k, 0 when the point lies inside. The even-odd rule is used, so very
// short edges, whose direction is only rounding, do no harm.
#pragma once
static long double outsideBy(const Sq&s,int k,long double x,long double y){
    bool in=false;long double d=9;
    for(int v=0;v<s.n[k];v++){
        const int r=(v+1)%s.n[k];
        const long double ax=s.z[k][v],ay=s.z[k][8+v],by=s.z[k][8+r],ex=s.z[k][r]-ax,ey=by-ay,l2=ex*ex+ey*ey;
        if((ay>y)!=(by>y)&&x<ax+(y-ay)*ex/ey)in=!in;
        long double f=l2>0?((x-ax)*ex+(y-ay)*ey)/l2:0;f=f<0?0:f>1?1:f;
        d=std::min(d,hypotl(x-ax-f*ex,y-ay-f*ey));
    }
    return in?0:d;
}
