// small smoke/fire sims: puff, plume, muzzle
#include "common.h"
F NT[64*64*64];
int NX,NY,NZ,N3;F H;V3 O;
#define ID(i,j,k) ((i)+NX*((j)+NY*(k)))
typedef vector<F> G;G u,v,w,u2,v2,w2,D,T,tmp,p,dv,rh,fw;
inline F smp(const G&g,F x,F y,F z){x=clampf(x,0,NX-1.001f);y=clampf(y,0,NY-1.001f);z=clampf(z,0,NZ-1.001f);int i=x,j=y,k=z;F a=x-i,b=y-j,c=z-k;const F*q=&g[ID(i,j,k)];const F*r=q+NX*NY;return mix(mix(mix(q[0],q[1],a),mix(q[NX],q[NX+1],a),b),mix(mix(r[0],r[1],a),mix(r[NX],r[NX+1],a),b),c);}
inline V3 vel(V3 q){return{smp(u,q.x+.5f,q.y,q.z),smp(v,q.x,q.y+.5f,q.z),smp(w,q.x,q.y,q.z+.5f)};}
int main(int ac,char**av){initNoise();string m=av[1];NX=atoi(av[2]);NY=atoi(av[3]);NZ=atoi(av[4]);H=atof(av[5]);int frames=atoi(av[6]);F fps=atof(av[7]);N3=NX*NY*NZ;for(G*g:{&u,&v,&w,&u2,&v2,&w2,&D,&T,&tmp,&p,&dv,&rh,&fw})g->assign(N3,0);O=V3(-NX*H/2,0,-NZ*H/2);if(m=="muzzle")O.x=-NX*H*.12f;
 if(m=="puff"){FILE*fo=fopen(av[8],"wb");Rng R(11);struct P{V3 v;F m,k,r;V3 w;};vector<P> ps;for(int j=0;j<90;j++){F a=6.2832f*R.f(),e=powf(R.f(),.55f)*1.2f+.28f;F vm=3.2f+11.5f*powf(R.f(),1.6f);V3 d(cosf(a)*cosf(e),sinf(e),sinf(a)*cosf(e));for(int q=0;q<60;q++){F s=powf(R.f(),.8f);P p;p.v=(d+V3(R.r(-1,1),R.r(-1,1),R.r(-1,1))*.045f)*(vm*(.12f+.88f*s));p.k=R.r(3.2f,7.f);p.m=(1.15f-s)*R.r(.3f,1.4f);p.r=R.r(.6f,1.5f);p.w=V3(R.r(-1,1),R.r(-.4f,1),R.r(-1,1));ps.push_back(p);}}
  for(int f=0;f<frames;f++){F t=(f+.6f)/fps;fill(D.begin(),D.end(),0.f);for(auto&p:ps){F q=(1-expf(-p.k*t))/p.k;V3 x=p.v*q+p.w*(.10f*t+.05f*t*t)+V3(.28f*t*t*.5f+.1f*t,-.9f*t*t*expf(-1.2f*t)*.6f,0);if(x.y<0)x.y=-x.y*.25f;F r=(.011f+.085f*powf(t,.62f))*p.r,a=p.m*expf(-t*1.15f)*3.1e-6f/(r*r*r);V3 c=(x-O)/H-V3(.5f);F rg=r/H;int R3=ceilf(rg*2.2f);int ci=c.x+.5f,cj=c.y+.5f,ck=c.z+.5f;for(int k=max(0,ck-R3);k<=min(NZ-1,ck+R3);k++)for(int j=max(0,cj-R3);j<=min(NY-1,cj+R3);j++)for(int i=max(0,ci-R3);i<=min(NX-1,ci+R3);i++){F d2=((i-c.x)*(i-c.x)+(j-c.y)*(j-c.y)+(k-c.z)*(k-c.z))/(rg*rg);if(d2<4.8f)D[ID(i,j,k)]+=a*expf(-d2);}}
   vector<uint8_t> b(N3*2,0);
#pragma omp parallel for
   for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){int n=ID(i,j,k);if(D[n]<.01f)continue;V3 q=(V3(i,j,k)*H)*9.f+V3(0,-t*2.2f,0);F no=vn(q)+.6f*vn(q*2.3f+V3(4))+.4f*vn(q*5.1f+V3(9));b[n*2]=clampf(sqrtf(max(0.f,D[n]*max(0.f,1+1.35f*no))/4)*255+.5f,0,255);}
   fwrite(b.data(),1,b.size(),fo);}fclose(fo);return 0;}
 FILE*fo=fopen(av[8],"wb");F t=0;int out=0;int sub=m=="plume"?3:m=="puff"?5:8;F pre=m=="plume"?14:0;Rng R(5);
 bool ground=m!="muzzle";F oy=m=="muzzle"?NY*H*.5f:0;
 while(out<frames){if(t>=pre+out/fps-1e-5f){vector<uint8_t> b(N3*2);
#pragma omp parallel for
   for(int i=0;i<N3;i++){b[i*2]=clampf(sqrtf(max(0.f,D[i])/4)*255+.5f,0,255);b[i*2+1]=clampf(T[i]*200+.5f,0,255);}fwrite(b.data(),1,b.size(),fo);out++;}
  F dt=1/(fps*sub);if(t<pre)dt=1/40.f;fill(dv.begin(),dv.end(),0.f);
#pragma omp parallel for
  for(int k=1;k<NZ-1;k++)for(int j=0;j<NY-1;j++)for(int i=1;i<NX-1;i++){V3 q=O+V3(i+.5f,j+.5f,k+.5f)*H;q.y-=oy;int n=ID(i,j,k);
   if(m=="puff"&&t<.05f){F r=len(q*V3(1,.8f,1));if(r<.13f){V3 d=norm(q+V3(0,.06f,0));F j=max(0.f,vn(V3(d.x*7,d.y*5,d.z*7)+V3(3,1,8))+.45f*vn(V3(d.x*15,d.y*11,d.z*15))+.25f);F s=34.f*j*(1-t/.07f);u[n]=d.x*s*.62f;v[n]=(d.y*1.25f+.25f)*s;w[n]=d.z*s*.62f;dv[n]=230.f*j;D[n]=max(D[n],2.4f*min(1.3f,j)*(1+.7f*vn(q*60)));}}
   if(m=="plume"){F r=len(V3(q.x+NX*H*.28f,q.y*1.4f,q.z))+.5f*vn(q*1.1f+V3(0,-t*2,0));if(r<1.7f){D[n]=max(D[n],1.5f+1.1f*vn(q*2.1f+V3(0,-t*3,t)));T[n]=max(T[n],.62f+.3f*vn(q*1.7f+V3(t*2,0,0)));}}
   if(m=="muzzle"&&t<.055f){F ra=sqrtf(q.y*q.y+q.z*q.z);if(q.x>0&&q.x<.55f&&ra<.16f+.45f*q.x+.05f*vn(q*9)){F s=95*(1-t/.075f)*(1+.35f*vn(V3(q.y*9,q.z*9,t*50)));u[n]=s;v[n]=q.y*s*1.5f;w[n]=q.z*s*1.5f;T[n]=1.25f;D[n]=1.4f;}}}
#pragma omp parallel for
  for(int k=2;k<NZ-2;k++)for(int j=2;j<NY-2;j++)for(int i=2;i<NX-2;i++){int n=ID(i,j,k);V3 c((w[n+NX]-w[n-NX])-(v[n+NX*NY]-v[n-NX*NY]),(u[n+NX*NY]-u[n-NX*NY])-(w[n+1]-w[n-1]),(v[n+1]-v[n-1])-(u[n+NX]-u[n-NX]));tmp[n]=len(c)*.5f/H;}
#pragma omp parallel for
  for(int k=3;k<NZ-3;k++)for(int j=1;j<NY-3;j++)for(int i=3;i<NX-3;i++){int n=ID(i,j,k);F a=D[n]+T[n];if(m=="plume"){F hh=min(1.f,j*H*.12f);F r=1-expf(-dt*.4f);u[n]+=(3.2f*hh-u[n])*r*(a>.02f?.35f:1);}if(a<.01f)continue;v[n]+=dt*(m=="plume"?9*T[n]:m=="puff"?-.9f*min(D[n],2.f)-.2f:5*T[n]);if(m=="puff")u[n]+=dt*.5f;
    V3 q(i*.21f,j*.21f,k*.21f);V3 tt(0,t*3,0);F mm=dt*(m=="plume"?3.5f:m=="puff"?26.f:60.f)*min(a,1.f);u[n]+=mm*(vn(q+tt)+.7f*vn(q*2.3f+tt));v[n]+=mm*(vn(q+tt+V3(17))+.7f*vn(q*2.3f+tt+V3(17)));w[n]+=mm*(vn(q+tt+V3(31))+.7f*vn(q*2.3f+tt+V3(31)));
    if(j<3)continue;V3 g(tmp[n+1]-tmp[n-1],tmp[n+NX]-tmp[n-NX],tmp[n+NX*NY]-tmp[n-NX*NY]);F l=len(g);if(l<1e-3f)continue;g=g/l;V3 c=V3((w[n+NX]-w[n-NX])-(v[n+NX*NY]-v[n-NX*NY]),(u[n+NX*NY]-u[n-NX*NY])-(w[n+1]-w[n-1]),(v[n+1]-v[n-1])-(u[n+NX]-u[n-NX]))*(.5f/H);V3 f=cross(g,c)*(H*2.8f*dt);F mg=len(f),mx=m=="plume"?.4f:.8f;if(mg>mx)f*=mx/mg;u[n]+=f.x;v[n]+=f.y;w[n]+=f.z;}
  if(ground)for(int k=0;k<NZ;k++)for(int i=0;i<NX;i++)v[ID(i,0,k)]=0;
#pragma omp parallel for
  for(int k=1;k<NZ-1;k++)for(int j=0;j<NY-1;j++)for(int i=1;i<NX-1;i++){int n=ID(i,j,k);rh[n]=((u[n+1]-u[n])+(v[n+NX]-v[n])+(w[n+NX*NY]-w[n]))*H-dv[n]*H*H;}
  for(int it=0;it<56;it++){int c=it&1;
#pragma omp parallel for
   for(int k=1;k<NZ-1;k++)for(int j=0;j<NY-1;j++)for(int i=1+((k+j+c)&1);i<NX-1;i+=2){int n=ID(i,j,k);F q=p[n-1]+p[n+1]+p[n+NX]+p[n-NX*NY]+p[n+NX*NY];int mm=5;if(j){q+=p[n-NX];mm=6;}p[n]+=1.75f*((q-rh[n])/mm-p[n]);}}
#pragma omp parallel for
  for(int k=1;k<NZ-1;k++)for(int j=0;j<NY-1;j++)for(int i=1;i<NX-1;i++){int n=ID(i,j,k);u[n]-=(p[n]-p[n-1])/H;if(j)v[n]-=(p[n]-p[n-NX])/H;w[n]-=(p[n]-p[n-NX*NY])/H;}
  F q=dt/H,dr=expf(-dt*(m=="puff"?3.2f:m=="muzzle"?5.f:.05f));
#pragma omp parallel for schedule(dynamic,4)
  for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){int n=ID(i,j,k);V3 c(i,j,k);{V3 x=c-V3(.5f,0,0);V3 b=x-vel(x-vel(x)*(q*.5f))*q;u2[n]=smp(u,b.x+.5f,b.y,b.z)*dr;}{V3 x=c-V3(0,.5f,0);V3 b=x-vel(x-vel(x)*(q*.5f))*q;v2[n]=smp(v,b.x,b.y+.5f,b.z)*dr;}{V3 x=c-V3(0,0,.5f);V3 b=x-vel(x-vel(x)*(q*.5f))*q;w2[n]=smp(w,b.x,b.y,b.z+.5f)*dr;}}
  for(G*g:{&D,&T}){G&s=*g;
#pragma omp parallel for schedule(dynamic,4)
   for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){V3 c(i,j,k);V3 b=c-vel(c)*q;fw[ID(i,j,k)]=smp(s,b.x,b.y,b.z);}
#pragma omp parallel for schedule(dynamic,4)
   for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){int n=ID(i,j,k);V3 c(i,j,k);V3 ve=vel(c)*q;V3 b=c-ve,e=c+ve;F r=fw[n]+.45f*(s[n]-smp(fw,e.x,e.y,e.z));int x=clampf(b.x,0,NX-2),y=clampf(b.y,0,NY-2),z=clampf(b.z,0,NZ-2);F lo=1e9,hi=-1e9;for(int mm=0;mm<8;mm++){F h=s[ID(x+(mm&1),y+(mm>>1&1),z+(mm>>2))];lo=min(lo,h);hi=max(hi,h);}tmp[n]=clampf(r,lo,hi);if(i<2||k<2||i>NX-3||k>NZ-3||j>NY-3)tmp[n]=0;}
   swap(s,tmp);}
  F ct=m=="muzzle"?9.f:.45f,cd=m=="puff"?1.1f:m=="muzzle"?1.f:.02f;
#pragma omp parallel for
  for(int i=0;i<N3;i++){T[i]=max(0.f,T[i]-dt*(ct*T[i]+(m=="muzzle"?1.f:.08f)));D[i]*=1-dt*cd;}
  swap(u,u2);swap(v,v2);swap(w,w2);t+=dt;}
 fclose(fo);}
