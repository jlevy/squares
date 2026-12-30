// Sixteen single-precision lanes. Three interchangeable versions: AVX-512, AVX2+FMA, plain C++.
#pragma once
#include <cmath>
#include <cstdint>
#include <cstring>
#if defined(__AVX512F__) && defined(__AVX512DQ__) && defined(__AVX512VL__) && !defined(FORCE_AVX2) && !defined(FORCE_PLAIN)
#include <immintrin.h>
#define SIMD_NAME "AVX-512"
struct F{__m512 v;};
static inline F set1(float x){return{_mm512_set1_ps(x)};}
static inline F load(const float*p){return{_mm512_load_ps(p)};}
static inline F loadu(const float*p){return{_mm512_loadu_ps(p)};}
static inline void store(float*p,F a){_mm512_store_ps(p,a.v);}
static inline void storeu(float*p,F a){_mm512_storeu_ps(p,a.v);}
static inline F operator+(F a,F b){return{_mm512_add_ps(a.v,b.v)};}
static inline F operator-(F a,F b){return{_mm512_sub_ps(a.v,b.v)};}
static inline F operator*(F a,F b){return{_mm512_mul_ps(a.v,b.v)};}
static inline F operator/(F a,F b){return{_mm512_div_ps(a.v,b.v)};}
static inline F fma_(F a,F b,F c){return{_mm512_fmadd_ps(a.v,b.v,c.v)};}   // ab+c
static inline F fms_(F a,F b,F c){return{_mm512_fmsub_ps(a.v,b.v,c.v)};}   // ab-c
static inline F fnma_(F a,F b,F c){return{_mm512_fnmadd_ps(a.v,b.v,c.v)};} // c-ab
static inline F min_(F a,F b){return{_mm512_min_ps(a.v,b.v)};}
static inline F max_(F a,F b){return{_mm512_max_ps(a.v,b.v)};}
static inline F abs_(F a){return{_mm512_abs_ps(a.v)};}
static inline unsigned ge(F a,F b){return _mm512_cmp_ps_mask(a.v,b.v,_CMP_GE_OQ);}
static inline F maskmin(F a,unsigned m,F b){return{_mm512_mask_min_ps(a.v,(__mmask16)m,a.v,b.v)};} // lanes in m: min(a,b), others a
static inline F blend(unsigned m,F a,F b){return{_mm512_mask_blend_ps((__mmask16)m,a.v,b.v)};} // m?b:a
static inline float hmin(F a){return _mm512_reduce_min_ps(a.v);}
static inline float hmax(F a){return _mm512_reduce_max_ps(a.v);}
static inline float hadd(F a){return _mm512_reduce_add_ps(a.v);}
static inline F perm(F a,const int*idx){return{_mm512_permutexvar_ps(_mm512_load_si512(idx),a.v)};}
// replace lanes 0..7 by eight unaligned floats
static inline F low8(F a,const float*p){return{_mm512_insertf32x8(a.v,_mm256_loadu_ps(p),0)};}
static inline F two8(const float*p,const float*q){return{_mm512_insertf32x8(_mm512_castps256_ps512(_mm256_loadu_ps(p)),_mm256_loadu_ps(q),1)};}
static inline void compress(float*p,unsigned m,F a){_mm512_storeu_ps(p,_mm512_maskz_compress_ps((__mmask16)m,a.v));}
static inline void transpose(F*a){
    __m512 t[16],u[16];
    for(int i=0;i<16;i+=2){t[i]=_mm512_unpacklo_ps(a[i].v,a[i+1].v);t[i+1]=_mm512_unpackhi_ps(a[i].v,a[i+1].v);}
    #define PDL(x,y) _mm512_castpd_ps(_mm512_unpacklo_pd(_mm512_castps_pd(x),_mm512_castps_pd(y)))
    #define PDH(x,y) _mm512_castpd_ps(_mm512_unpackhi_pd(_mm512_castps_pd(x),_mm512_castps_pd(y)))
    for(int i=0;i<16;i+=4){u[i]=PDL(t[i],t[i+2]);u[i+1]=PDH(t[i],t[i+2]);u[i+2]=PDL(t[i+1],t[i+3]);u[i+3]=PDH(t[i+1],t[i+3]);}
    #undef PDL
    #undef PDH
    for(int i=0;i<4;i++){
        t[i]=_mm512_shuffle_f32x4(u[i],u[4+i],0x88);t[4+i]=_mm512_shuffle_f32x4(u[i],u[4+i],0xdd);
        t[8+i]=_mm512_shuffle_f32x4(u[8+i],u[12+i],0x88);t[12+i]=_mm512_shuffle_f32x4(u[8+i],u[12+i],0xdd);
    }
    for(int i=0;i<4;i++){
        a[i].v=_mm512_shuffle_f32x4(t[i],t[8+i],0x88);a[8+i].v=_mm512_shuffle_f32x4(t[i],t[8+i],0xdd);
        a[4+i].v=_mm512_shuffle_f32x4(t[4+i],t[12+i],0x88);a[12+i].v=_mm512_shuffle_f32x4(t[4+i],t[12+i],0xdd);
    }
}
static inline F rebuild(const float*z,const unsigned char*idx,const float*q){return{_mm512_permutex2var_ps(_mm512_load_ps(z),_mm512_cvtepu8_epi32(_mm_load_si128((const __m128i*)idx)),_mm512_broadcast_f32x4(_mm_loadu_ps(q)))};}
// sum over i<8 of w[i]q[8+i]-w[8+i]q[i]
static inline float crosssum(F w,F q){__m512 t=_mm512_mul_ps(w.v,_mm512_shuffle_f32x4(q.v,q.v,0x4e));__m256 d=_mm256_sub_ps(_mm512_castps512_ps256(t),_mm512_extractf32x8_ps(t,1));__m128 e=_mm_add_ps(_mm256_castps256_ps128(d),_mm256_extractf128_ps(d,1));e=_mm_add_ps(e,_mm_movehl_ps(e,e));e=_mm_add_ss(e,_mm_shuffle_ps(e,e,1));return _mm_cvtss_f32(e);}
#elif defined(__AVX2__) && defined(__FMA__) && !defined(FORCE_PLAIN)
#include <immintrin.h>
#define SIMD_NAME "AVX2"
struct F{__m256 a,b;};
static inline F set1(float x){__m256 t=_mm256_set1_ps(x);return{t,t};}
static inline F load(const float*p){return{_mm256_load_ps(p),_mm256_load_ps(p+8)};}
static inline F loadu(const float*p){return{_mm256_loadu_ps(p),_mm256_loadu_ps(p+8)};}
static inline void store(float*p,F x){_mm256_store_ps(p,x.a);_mm256_store_ps(p+8,x.b);}
static inline void storeu(float*p,F x){_mm256_storeu_ps(p,x.a);_mm256_storeu_ps(p+8,x.b);}
static inline F operator+(F x,F y){return{_mm256_add_ps(x.a,y.a),_mm256_add_ps(x.b,y.b)};}
static inline F operator-(F x,F y){return{_mm256_sub_ps(x.a,y.a),_mm256_sub_ps(x.b,y.b)};}
static inline F operator*(F x,F y){return{_mm256_mul_ps(x.a,y.a),_mm256_mul_ps(x.b,y.b)};}
static inline F operator/(F x,F y){return{_mm256_div_ps(x.a,y.a),_mm256_div_ps(x.b,y.b)};}
static inline F fma_(F x,F y,F z){return{_mm256_fmadd_ps(x.a,y.a,z.a),_mm256_fmadd_ps(x.b,y.b,z.b)};}
static inline F fms_(F x,F y,F z){return{_mm256_fmsub_ps(x.a,y.a,z.a),_mm256_fmsub_ps(x.b,y.b,z.b)};}
static inline F fnma_(F x,F y,F z){return{_mm256_fnmadd_ps(x.a,y.a,z.a),_mm256_fnmadd_ps(x.b,y.b,z.b)};}
static inline F min_(F x,F y){return{_mm256_min_ps(x.a,y.a),_mm256_min_ps(x.b,y.b)};}
static inline F max_(F x,F y){return{_mm256_max_ps(x.a,y.a),_mm256_max_ps(x.b,y.b)};}
static inline F abs_(F x){__m256 s=_mm256_set1_ps(-0.0f);return{_mm256_andnot_ps(s,x.a),_mm256_andnot_ps(s,x.b)};}
static inline unsigned ge(F x,F y){return _mm256_movemask_ps(_mm256_cmp_ps(x.a,y.a,_CMP_GE_OQ))|_mm256_movemask_ps(_mm256_cmp_ps(x.b,y.b,_CMP_GE_OQ))<<8;}
static inline __m256 maskv(unsigned m){__m256i b=_mm256_setr_epi32(1,2,4,8,16,32,64,128);return _mm256_castsi256_ps(_mm256_cmpeq_epi32(_mm256_and_si256(_mm256_set1_epi32(m&255),b),b));}
static inline F blend(unsigned m,F x,F y){return{_mm256_blendv_ps(x.a,y.a,maskv(m)),_mm256_blendv_ps(x.b,y.b,maskv(m>>8))};}
static inline F maskmin(F x,unsigned m,F y){return blend(m,x,min_(x,y));}
static inline float h8min(__m256 a){__m128 t=_mm_min_ps(_mm256_castps256_ps128(a),_mm256_extractf128_ps(a,1));t=_mm_min_ps(t,_mm_movehl_ps(t,t));t=_mm_min_ss(t,_mm_shuffle_ps(t,t,1));return _mm_cvtss_f32(t);}
static inline float h8max(__m256 a){__m128 t=_mm_max_ps(_mm256_castps256_ps128(a),_mm256_extractf128_ps(a,1));t=_mm_max_ps(t,_mm_movehl_ps(t,t));t=_mm_max_ss(t,_mm_shuffle_ps(t,t,1));return _mm_cvtss_f32(t);}
static inline float h8add(__m256 a){__m128 t=_mm_add_ps(_mm256_castps256_ps128(a),_mm256_extractf128_ps(a,1));t=_mm_add_ps(t,_mm_movehl_ps(t,t));t=_mm_add_ss(t,_mm_shuffle_ps(t,t,1));return _mm_cvtss_f32(t);}
static inline float hmin(F x){return h8min(_mm256_min_ps(x.a,x.b));}
static inline float hmax(F x){return h8max(_mm256_max_ps(x.a,x.b));}
static inline float hadd(F x){return h8add(_mm256_add_ps(x.a,x.b));}
// the index lanes 0..7 address lanes 0..7 and lanes 8..15 address lanes 8..15 (all uses obey this)
static inline F perm(F x,const int*idx){return{_mm256_permutevar8x32_ps(x.a,_mm256_load_si256((const __m256i*)idx)),_mm256_permutevar8x32_ps(x.b,_mm256_load_si256((const __m256i*)(idx+8)))};}
static inline F low8(F x,const float*p){return{_mm256_loadu_ps(p),x.b};}
static inline F two8(const float*p,const float*q){return{_mm256_loadu_ps(p),_mm256_loadu_ps(q)};}
static inline void compress(float*p,unsigned m,F x){alignas(64) float t[16];store(t,x);while(m){*p++=t[__builtin_ctz(m)];m&=m-1;}}
static inline void transpose(F*a){alignas(64) float t[16][16],u[16];for(int i=0;i<16;i++)store(t[i],a[i]);for(int j=0;j<16;j++){for(int i=0;i<16;i++)u[i]=t[i][j];a[j]=load(u);}}
static inline F rebuild(const float*z,const unsigned char*idx,const float*q){alignas(64) float s[20],o[16];std::memcpy(s,z,64);std::memcpy(s+16,q,16);for(int i=0;i<16;i++)o[i]=s[idx[i]];return load(o);}
static inline float crosssum(F w,F q){return h8add(_mm256_sub_ps(_mm256_mul_ps(w.a,q.b),_mm256_mul_ps(w.b,q.a)));}
#else
#define SIMD_NAME "plain C++"
struct F{alignas(64) float v[16];};
#define EACH for(int i=0;i<16;i++)
static inline F set1(float x){F r;EACH r.v[i]=x;return r;}
static inline F load(const float*p){F r;std::memcpy(r.v,p,64);return r;}
static inline F loadu(const float*p){return load(p);}
static inline void store(float*p,F a){std::memcpy(p,a.v,64);}
static inline void storeu(float*p,F a){std::memcpy(p,a.v,64);}
static inline F operator+(F a,F b){F r;EACH r.v[i]=a.v[i]+b.v[i];return r;}
static inline F operator-(F a,F b){F r;EACH r.v[i]=a.v[i]-b.v[i];return r;}
static inline F operator*(F a,F b){F r;EACH r.v[i]=a.v[i]*b.v[i];return r;}
static inline F operator/(F a,F b){F r;EACH r.v[i]=a.v[i]/b.v[i];return r;}
static inline F fma_(F a,F b,F c){F r;EACH r.v[i]=std::fmaf(a.v[i],b.v[i],c.v[i]);return r;}
static inline F fms_(F a,F b,F c){F r;EACH r.v[i]=std::fmaf(a.v[i],b.v[i],-c.v[i]);return r;}
static inline F fnma_(F a,F b,F c){F r;EACH r.v[i]=std::fmaf(-a.v[i],b.v[i],c.v[i]);return r;}
static inline F min_(F a,F b){F r;EACH r.v[i]=a.v[i]<b.v[i]?a.v[i]:b.v[i];return r;}
static inline F max_(F a,F b){F r;EACH r.v[i]=a.v[i]>b.v[i]?a.v[i]:b.v[i];return r;}
static inline F abs_(F a){F r;EACH r.v[i]=std::fabs(a.v[i]);return r;}
static inline unsigned ge(F a,F b){unsigned m=0;EACH m|=unsigned(a.v[i]>=b.v[i])<<i;return m;}
static inline F blend(unsigned m,F a,F b){F r;EACH r.v[i]=(m>>i&1)?b.v[i]:a.v[i];return r;}
static inline F maskmin(F a,unsigned m,F b){return blend(m,a,min_(a,b));}
static inline float hmin(F a){float r=a.v[0];EACH if(a.v[i]<r)r=a.v[i];return r;}
static inline float hmax(F a){float r=a.v[0];EACH if(a.v[i]>r)r=a.v[i];return r;}
static inline float hadd(F a){float t[8];for(int i=0;i<8;i++)t[i]=a.v[i]+a.v[8+i];for(int i=0;i<4;i++)t[i]+=t[4+i];return (t[0]+t[2])+(t[1]+t[3]);}
static inline F perm(F a,const int*idx){F r;EACH r.v[i]=a.v[idx[i]];return r;}
static inline F low8(F a,const float*p){std::memcpy(a.v,p,32);return a;}
static inline F two8(const float*p,const float*q){F r;std::memcpy(r.v,p,32);std::memcpy(r.v+8,q,32);return r;}
static inline void compress(float*p,unsigned m,F a){while(m){*p++=a.v[__builtin_ctz(m)];m&=m-1;}}
static inline void transpose(F*a){float t[16][16];for(int i=0;i<16;i++)store(t[i],a[i]);for(int j=0;j<16;j++)for(int i=0;i<16;i++)a[j].v[i]=t[i][j];}
static inline F rebuild(const float*z,const unsigned char*idx,const float*q){alignas(64) float s[20],o[16];std::memcpy(s,z,64);std::memcpy(s+16,q,16);for(int i=0;i<16;i++)o[i]=s[idx[i]];return load(o);}
static inline float crosssum(F w,F q){float t[8];for(int i=0;i<8;i++)t[i]=w.v[i]*q.v[8+i]-w.v[8+i]*q.v[i];for(int i=0;i<4;i++)t[i]+=t[4+i];return (t[0]+t[2])+(t[1]+t[3]);}
#undef EACH
#endif
