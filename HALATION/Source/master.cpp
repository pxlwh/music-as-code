#include <algorithm>
#include <cmath>
#include <cstdio>
#include <vector>
#include <deque>
using namespace std;
struct Frame{float l,r;};
struct Biquad{
 double b0,b1,b2,a1,a2,u=0,v=0;
 Biquad(double hz,double q,double db,int mode=0){
  double w=2*M_PI*hz/48000,alpha=sin(w)/(2*q),c=cos(w),A=pow(10,db/40.);
  double a=1+alpha/A;
  b0=(1+alpha*A)/a;b1=-2*c/a;b2=(1-alpha*A)/a;a1=-2*c/a;a2=(1-alpha/A)/a;
  if(mode!=0){b0=b2=(1+mode*c)/2/a;b1=-2*mode*b0;}
 }
 inline double f(double x){double y=x*b0+u;u=b1*x-a1*y+v;v=x*b2-a2*y;return y;}
};
struct Strip{
 Biquad cut{24,.71,0,1},mud{361,.83,-3.04},bite{2330,.74,1.97},cym{9960,.77,-.17},air{18500,.72,0,-1};
 double apply(double x){return air.f(cym.f(bite.f(mud.f(cut.f(x)))));}
};
inline float knee(double x){
 double y=fabs(x);
 if(y<.67)return x;
 double a=(y-.67)/.36;
 return copysign(.67+.36*a/sqrt(1+a*a),x);
}
int main(){
 FILE* fp=fopen("build/premaster.raw","rb");
 fseek(fp,0,SEEK_END);long N=ftell(fp)/8;rewind(fp);
 vector<Frame> x(N);if(fread(x.data(),8,N,fp)!=size_t(N))return 2;
 fclose(fp);
 Strip l,r;Biquad side{155,.7,0,1};
 const int W=480;int m=N/W+1;
 vector<float> power(m),peak(m),gain(m,1);
 for(int j=0;j<m;j++){
  double e=0;
  for(long i=j*W;i<min(N,(j+1L)*W);i++){
   double a=l.apply(x[i].l),b=r.apply(x[i].r),s=side.f(.5*(a-b)),c=.5*(a+b);
   x[i]={float(c+1.15*s),float(c-1.15*s)};
   e+=c*c+1.48*s*s;
  }
  power[j]=e/W;
 }
 for(int j=0;j<m;j++){
  double pow=0;for(int k=-12;k<=12;k++)pow+=power[clamp(j+k,0,m-1)]*(13-abs(k));
  pow/=169;
  double ratio=.845/sqrt(sqrt(1+pow/.151));
  double b=j*.007;
  auto dip=[b](double start,double in,double out,double end){
   double u=min(clamp((b-start)/(in-start),0.,1.),clamp((end-b)/(end-out),0.,1.));
   return .5-.5*cos(u*M_PI);};
  ratio*=1-.21*dip(-1,0,5,16)-.247*dip(63,72,77,88)-.193*dip(143,152,162,165);
  gain[j]=ratio;
 }
 for(long i=0;i<N;i++){
  long j=i/W;double t=(i%W)/double(W);
  double g=gain[j]*(1-t)+gain[min(j+1L,m-1L)]*t;
  x[i]={knee(x[i].l*g),knee(x[i].r*g)};
  peak[j]=max(peak[j],max(fabs(x[i].l),fabs(x[i].r)));
 }
 double env=1;
 for(int j=0;j<m;j++){
  double ceiling=.818/max(.01f,max(peak[j],peak[min(j+1,m-1)]));
  env=min(min(ceiling,1.),env+.163*(1-env));gain[j]=env;
 }
 for(long i=0;i<N;i++){
  long j=i/W;double t=(i%W)/double(W);
  double g=gain[max(j-1,0L)]*(1-t)+gain[j]*t;
  x[i].l*=g;x[i].r*=g;
 }
 fp=fopen("build/master.raw","wb");fwrite(x.data(),8,N,fp);fclose(fp);
}
