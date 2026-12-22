#include <algorithm>
#include <cmath>
#include <vector>
#include <cstdint>
using namespace std;
// Fractional-delay string loop with a one-pole pair, stiff-string dispersion
// and a filtered excitation taken at two points along the string.
extern "C" void wire(float *out,int N,double f,double rt,double shade,double pos,int type,int seed){
  uint32_t state=seed*314159+1;
  auto noise=[&](){state^=state<<13;state^=state>>17;state^=state<<5;return state/2147483648.-1.;};
  const double Fs=48000;
  double color=(1.-shade)*.43+.038;
  double ap=type==0?.68:.51;
  double period=Fs/f-color-(1.-ap)/(1.+ap);
  int L=int(period); double frac=period-L,fb=pow(.001,1/(rt*f));
  vector<double> y(L+2),pick(L+2);
  double v=0,prev=0,mem=0,lp=0;
  for(int i=0;i<L;i++){
    v=(type==0?.71:.43)*v+noise()*.6;
    pick[i]=v;
    if(type==0){
      double u=sin(M_PI*i/L);
      pick[i]=pow(u,9.+20*shade)+.026*v;
    }
  }
  for(int i=0;i<L;i++)y[i]=pick[i]-pick[(i+int(L*pos))%L];
  int k=0;
  for(int n=0;n<N;n++){
    int m=k==0?L-1:k-1;
    double a=(1-frac)*y[k]+frac*prev;prev=y[k];
    double b=(1-color)*a+color*lp;lp=a;
    double c=ap*b+mem;mem=b-ap*c;
    y[k]=fb*c;
    out[n]=a;
    if(++k==L)k=0;
  }
}
