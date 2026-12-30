/* Separate evaluator. It reads a table itself and computes the weight of an open unit square by polygon clipping in double
   precision. (1) It compares the box bounds of cover.h with this weight. (2) It searches for the lightest square. */
#include "cover.h"
#include <math.h>
static double *A,*Ln; static int K,nn; static double rho;
static void readc(const char*f){FILE*p=fopen(f,"r");char t[20];int k,qq,h;long long s;if(fscanf(p,"%s %d %d %lld %d",t,&k,&qq,&s,&h)!=5)exit(2);
 K=k;nn=48*k;rho=(32768.0-h)/32768;int m=nn/2;A=calloc(nn*nn,8);Ln=calloc((K+1)*nn,8);
 for(int i=0;i<m;i++)for(int j=0;j<m;j++){long long z;if(fscanf(p,"%lld",&z)!=1)exit(2);double v=z/(double)s;A[i*nn+j]=A[(nn-1-i)*nn+j]=A[i*nn+nn-1-j]=A[(nn-1-i)*nn+nn-1-j]=v;}
 for(int l=1;l<=K/2;l++)for(int j=0;j<m;j++){long long z;if(fscanf(p,"%lld",&z)!=1)exit(2);double v=z/(double)s;Ln[l*nn+j]=Ln[l*nn+nn-1-j]=Ln[(K-l)*nn+j]=Ln[(K-l)*nn+nn-1-j]=v;}
 fclose(p);}
typedef struct{double x,y;}P;
static int clip(const P*a,int n,P*b,int ax,double z,int sg){int m=0;for(int i=0;i<n;i++){P p=a[i],r=a[(i+1)%n];double u=sg*((ax?p.y:p.x)-z),v=sg*((ax?r.y:r.x)-z);if(u>=0)b[m++]=p;if((u>0&&v<0)||(u<0&&v>0)){double t=u/(u-v);P w={p.x+t*(r.x-p.x),p.y+t*(r.y-p.y)};b[m++]=w;}}return m;}
static double area(const P*a,int n){double s=0;for(int i=0;i<n;i++){P p=a[i],r=a[(i+1)%n];s+=(p.x-a[0].x)*(r.y-a[0].y)-(r.x-a[0].x)*(p.y-a[0].y);}return fabs(s)/2;}
/* square given by lower-left of bounding box in tile units, half-angle tangent u; returns weight-1 */
static double weight(double x,double y,double u){double c=(1-u*u)/(1+u*u),s=2*u/(1+u*u),w=rho/48;P q0[4]={{x,y+c},{x+s,y},{x+s+c,y+s},{x+c,y+s+c}},b1[16],b2[16],b3[16],b4[16];double tot=0;
 for(int i=(int)floor(x/w);i<=(int)floor((x+s+c)/w);i++){int n1=clip(q0,4,b1,0,i*w,1),n2=clip(b1,n1,b2,0,(i+1)*w,-1);if(n2<3)continue;double lo=1e9,hi=-1e9;for(int k=0;k<n2;k++){lo=fmin(lo,b2[k].y);hi=fmax(hi,b2[k].y);}
  int ii=i<0?0:i>=nn?nn-1:i;
  for(int j=(int)floor(lo/w);j<=(int)floor(hi/w);j++){int n3=clip(b2,n2,b3,1,j*w,1),n4=clip(b3,n3,b4,1,(j+1)*w,-1);if(n4<3)continue;int jj=j<0?0:j>=nn?nn-1:j;tot+=area(b4,n4)*(A[ii*nn+jj]-1);}}
 for(int ax=0;ax<2;ax++)for(int l=1;l<K;l++){double z=l*rho,lo=1e9,hi=-1e9;for(int k=0;k<4;k++){P p=q0[k],r=q0[(k+1)%4];double a=(ax?p.y:p.x)-z,b=(ax?r.y:r.x)-z;if((a<0&&b>0)||(a>0&&b<0)){double t=a/(a-b),v=ax?p.x+t*(r.x-p.x):p.y+t*(r.y-p.y);lo=fmin(lo,v);hi=fmax(hi,v);}}
  if(hi>lo)for(int k=(int)floor(lo/w);k<=(int)floor(hi/w);k++)if(k>=0&&k<nn)tot+=fmax(0,fmin(hi,(k+1)*w)-fmax(lo,k*w))*Ln[l*nn+k];}
 return tot;}
static unsigned long long rs;static double rn(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return (rs>>11)*0x1p-53;}
int main(int c,char**v){init(v[1]);readc(v[1]);rs=88172645463325252ULL+atoi(v[4])*7919;long nb=atol(v[2]),ns=atol(v[3]);
 const double tick=144*0x1p44,PX=0x1p48*12,PU=0x1p50;long used=0,cmp=0,pos=0;double worst=1e9,tight=1e9;
 double lim=(K*rho); 
 while(used<nb){Box b=root((int)(rn()*ROOTS)); int depth=0,bad=0;
  for(;;){ if(outside(&b)){bad=1;break;} Ctx k;i64 w[3];i64 best=FAIL; if(prepare(&b,&k)){i128 f=first_order(&k,w);i64 d=direct(&b,&k);best=max64(sat(f),d);
     if(best>FAIL/2 && (best>0||rn()<0.25)){ /* compare */ double B=best/tick; for(int t=0;t<12;t++){double X,Y,U;if(t<8){X=(t&1)?b.X1:b.X0;Y=(t&2)?b.Y1:b.Y0;U=(t&4)?b.U1:b.U0;}else{X=b.X0+rn()*(b.X1-b.X0);Y=b.Y0+rn()*(b.Y1-b.Y0);U=b.U0+rn()*(b.U1-b.U0);}
        double u=U/PU;if(u<1e-12)u=1e-12;if(u>sqrt(2)-1)u=sqrt(2)-1;double cc=(1-u*u+2*u)/(1+u*u);if(X/PX+cc>lim||Y/PX+cc>lim)continue;double W=weight(X/PX,Y/PX,u);cmp++;double gap=W-B;if(gap<worst)worst=gap;if(best>0&&gap<tight)tight=gap;}
        used++;if(best>0){pos++;break;}}}
     if(++depth>60)break; Box p,q2;double e[3]={b.X1-b.X0,b.Y1-b.Y0,6.0*(b.U1-b.U0)};int d=e[0]>=e[1]&&e[0]>=e[2]?0:e[1]>=e[2]?1:2;halve(&b,d,&p,&q2);b=rn()<.5?p:q2;}
  (void)bad;}
 printf("boxes %ld (certified %ld) comparisons %ld smallest (true - claimed) %.3e, on certified boxes %.3e\n",used,pos,cmp,worst,tight);
 double mn=1e9,mx=0,my=0,mu=0;double um=sqrt(2)-1;
 for(long i=0;i<ns;i++){double u=rn()*um;if(rn()<.35)u=pow(10,-7*rn())*um;double cc=(1-u*u+2*u)/(1+u*u),R=lim-cc;double x=rn()*R/2,y=rn()*R;double f=weight(x,y,u);if(f>0.004)continue;double h=0.02;
   while(h>1e-9){int im=0;for(int t=0;t<10;t++){double a=x+h*(2*rn()-1),b=y+h*(2*rn()-1),g=fmin(um,fmax(1e-12,u+(t&1?h*(2*rn()-1):0)));double k=(1-g*g+2*g)/(1+g*g);a=fmin(fmax(a,0),lim-k);b=fmin(fmax(b,0),lim-k);double z=weight(a,b,g);if(z<f){f=z;x=a;y=b;u=g;im=1;}}if(!im)h/=2.5;}
   if(f<mn){mn=f;mx=x;my=y;mu=u;}}
 printf("lightest square found: weight 1 + %.6e at x=%.6f y=%.6f tilt=%.5f deg\n",mn,mx,my,2*atan(mu)*180/M_PI);}
