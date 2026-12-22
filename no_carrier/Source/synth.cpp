#include <cmath>
#include <algorithm>
// TPT state variable filter
extern "C" void svf(float* x, float* f, int n, int nc, float q, int mode){
    float ic1[2]={},ic2[2]={};
    const float k=1/q;
    for(int i=0;i<n;i++){
        float g=tanf(3.14159265f*std::clamp(f[i],18.f,19000.f)/44100.f);
        float a=1/(1+g*(g+k)),b=g*a,c=g*b;
        for(int j=0;j<nc;j++){
            float v0=x[i*nc+j],v3=v0-ic2[j],v1=a*ic1[j]+b*v3,v2=ic2[j]+b*ic1[j]+c*v3;
            ic1[j]=2*v1-ic1[j]; ic2[j]=2*v2-ic2[j];
            x[i*nc+j]=mode==0 ? v2:mode==1 ? k*v1:v0-k*v1-v2;
        }
    }
}
inline double blep(double t,double d){
    if(t<d){t=t/d-1.;return -t*t;}
    if(t>1.-d){t=(t-1.)/d+1.;return t*t;}
    return 0.;
}
extern "C" void detune(float* out, float *freq, int n, double ratio, double phase, float l, float r, double pulse){
    for(int i=0;i<n;i++){
        double d=freq[i]*ratio/44100.;
        phase+=d;phase-=floor(phase);
        double sample=2.*phase-1.-blep(phase,d);
        if(pulse>0){
            double p2=phase+pulse; p2-=floor(p2);
            sample-=(2.*p2-1.-blep(p2,d));
        }
        out[2*i]+=sample*l; out[2*i+1]+=sample*r;
    }
}
extern "C" void follower(float *x,int n,float att,float rel){
    float s=x[0];
    for(int i=1;i<n;i++){float v=x[i];s+=(v-s)*((v<s)?att:rel);x[i]=s;}
}
