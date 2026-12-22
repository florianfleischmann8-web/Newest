#pragma once
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <algorithm>
#include <functional>
#include <string>
using namespace std;
typedef float F;
struct V3{F x,y,z;V3(F a=0):x(a),y(a),z(a){}V3(F a,F b,F c):x(a),y(b),z(c){}F&operator[](int i){return (&x)[i];}F operator[](int i)const{return (&x)[i];}};
inline V3 operator+(V3 a,V3 b){return{a.x+b.x,a.y+b.y,a.z+b.z};}inline V3 operator-(V3 a,V3 b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
inline V3 operator*(V3 a,V3 b){return{a.x*b.x,a.y*b.y,a.z*b.z};}inline V3 operator*(V3 a,F s){return{a.x*s,a.y*s,a.z*s};}inline V3 operator*(F s,V3 a){return a*s;}
inline V3 operator/(V3 a,F s){return a*(1/s);}inline V3 operator-(V3 a){return{-a.x,-a.y,-a.z};}
inline V3&operator+=(V3&a,V3 b){a=a+b;return a;}inline V3&operator-=(V3&a,V3 b){a=a-b;return a;}inline V3&operator*=(V3&a,F b){a=a*b;return a;}
inline F dot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}inline V3 cross(V3 a,V3 b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline F len(V3 a){return sqrtf(dot(a,a));}inline V3 norm(V3 a){return a/(len(a)+1e-20f);}
inline V3 vmin(V3 a,V3 b){return{min(a.x,b.x),min(a.y,b.y),min(a.z,b.z)};}inline V3 vmax(V3 a,V3 b){return{max(a.x,b.x),max(a.y,b.y),max(a.z,b.z)};}
inline V3 vabs(V3 a){return{fabsf(a.x),fabsf(a.y),fabsf(a.z)};}
inline F clampf(F x,F a=0,F b=1){return x<a?a:x>b?b:x;}inline F mix(F a,F b,F t){return a+(b-a)*t;}inline V3 mix(V3 a,V3 b,F t){return a+(b-a)*t;}
inline F sstep(F a,F b,F x){F t=clampf((x-a)/(b-a));return t*t*(3-2*t);}
struct M3{V3 c[3];};// columns
inline V3 operator*(const M3&m,V3 v){return m.c[0]*v.x+m.c[1]*v.y+m.c[2]*v.z;}
inline V3 tmul(const M3&m,V3 v){return{dot(m.c[0],v),dot(m.c[1],v),dot(m.c[2],v)};}
inline M3 operator*(const M3&a,const M3&b){return{{a*b.c[0],a*b.c[1],a*b.c[2]}};}
inline M3 I3(){return{{V3(1,0,0),V3(0,1,0),V3(0,0,1)}};}
const F DEG=3.14159265f/180;
inline M3 Rx(F a){F c=cosf(a*DEG),s=sinf(a*DEG);return{{V3(1,0,0),V3(0,c,s),V3(0,-s,c)}};}
inline M3 Ry(F a){F c=cosf(a*DEG),s=sinf(a*DEG);return{{V3(c,0,-s),V3(0,1,0),V3(s,0,c)}};}
inline M3 Rz(F a){F c=cosf(a*DEG),s=sinf(a*DEG);return{{V3(c,s,0),V3(-s,c,0),V3(0,0,1)}};}
struct Q{F w,x,y,z;};
inline M3 qm(Q q){F w=q.w,x=q.x,y=q.y,z=q.z;return{{V3(1-2*(y*y+z*z),2*(x*y+w*z),2*(x*z-w*y)),V3(2*(x*y-w*z),1-2*(x*x+z*z),2*(y*z+w*x)),V3(2*(x*z+w*y),2*(y*z-w*x),1-2*(x*x+y*y))}};}
inline Q qnorm(Q q){F l=1/sqrtf(q.w*q.w+q.x*q.x+q.y*q.y+q.z*q.z);return{q.w*l,q.x*l,q.y*l,q.z*l};}
struct X{M3 R=I3();V3 t;V3 operator()(V3 p)const{return R*p+t;}V3 inv(V3 p)const{return tmul(R,p-t);}};
inline X operator*(const X&a,const X&b){X r;r.R=a.R*b.R;r.t=a(b.t);return r;}
struct Rng{uint64_t s;Rng(uint64_t a=1){s=a*0x9E3779B97F4A7C15ull^0xD1B54A32D192ED03ull;u();u();}uint32_t u(){s^=s<<13;s^=s>>7;s^=s<<17;return uint32_t((s*0x2545F4914F6CDD1Dull)>>32);}F f(){return (u()>>8)*(1.f/16777216);}F r(F a,F b){return a+(b-a)*f();}};
extern F NT[64*64*64];
inline void initNoise(){Rng r(77);for(auto&v:NT)v=r.f()*2-1;}
inline F vn(V3 p){F fx=floorf(p.x),fy=floorf(p.y),fz=floorf(p.z);int i=(int)fx,j=(int)fy,k=(int)fz;F x=p.x-fx,y=p.y-fy,z=p.z-fz;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);
 int i1=(i+1)&63,j1=((j+1)&63)*64,k1=((k+1)&63)*4096;i&=63;j=(j&63)*64;k=(k&63)*4096;
 F a=mix(mix(NT[k+j+i],NT[k+j+i1],x),mix(NT[k+j1+i],NT[k+j1+i1],x),y),b=mix(mix(NT[k1+j+i],NT[k1+j+i1],x),mix(NT[k1+j1+i],NT[k1+j1+i1],x),y);return mix(a,b,z);}
inline V3 rotp(V3 p){return{.8f*p.x+.6f*p.z+3.7f,.96f*p.y+.28f*p.x*.6f-.28f*p.z*.8f+1.3f,-.6f*p.x*.96f+.8f*p.z*.96f+.28f*p.y+9.1f};}
inline F fbm(V3 p,int o){F a=.5f,s=0;for(int i=0;i<o;i++){s+=a*vn(p);p=rotp(p)*2.03f;a*=.5f;}return s;}
inline F hash2(int a,int b){uint32_t h=a*374761393u+b*668265263u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&0xffffff)/16777216.f;}
