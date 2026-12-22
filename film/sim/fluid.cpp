#include <array>
#include "house.h"
#include <omp.h>
F NT[64*64*64];
const int NX=208,NY=128,NZ=192;const F H=.2f;const V3 O(-20.8f,0,-14.f);
#define ID(i,j,k) ((i)+NX*((j)+NY*(k)))
typedef vector<F> G;const int N3=NX*NY*NZ;
G u(N3),v(N3),w(N3),u2(N3),v2(N3),w2(N3),D(N3),S(N3),T(N3),tmp(N3),p(N3),dv(N3);vector<uint8_t> sol(N3);
inline F smp(const G&g,F x,F y,F z){x=clampf(x,0,NX-1.001f);y=clampf(y,0,NY-1.001f);z=clampf(z,0,NZ-1.001f);int i=x,j=y,k=z;F a=x-i,b=y-j,c=z-k;const F*q=&g[ID(i,j,k)];const F*r=q+NX*NY;
 return mix(mix(mix(q[0],q[1],a),mix(q[NX],q[NX+1],a),b),mix(mix(r[0],r[1],a),mix(r[NX],r[NX+1],a),b),c);}
inline V3 vel(V3 q){return{smp(u,q.x+.5f,q.y,q.z),smp(v,q.x,q.y+.5f,q.z),smp(w,q.x,q.y,q.z+.5f)};}
int main(){initNoise();auto C=buildHouse(HW,HD,NFL,.56f,11,M_PLASTER);int N=C.size();FILE*f=fopen("rigid.bin","rb");int hd[2];fread(hd,4,2,f);vector<F> R((size_t)N*7*hd[1]);fread(R.data(),4,R.size(),f);fclose(f);
 vector<array<F,5>> br;f=fopen("breaks.bin","rb");array<F,5> a5;while(fread(&a5,4,5,f)==5)br.push_back(a5);fclose(f);
 Rng rg(9);F t=0;const int FPS=24;F TE=7.0f;int out=0;FILE*fo=fopen("fluid.tmp","wb");size_t bi=0;
 auto cell=[&](V3 q){return (q-O)/H-V3(.5f);};
 vector<V3> cx(N),cv(N);
 while(out<=TE*FPS){
  if(t*FPS>=out-1e-4f){vector<uint8_t> b(N3*3);
#pragma omp parallel for
   for(int i=0;i<N3;i++){b[i*3]=clampf(sqrtf(max(0.f,D[i])/6)*255+.5f,0,255);b[i*3+1]=clampf(sqrtf(max(0.f,S[i])/6)*255+.5f,0,255);b[i*3+2]=clampf(T[i]*200+.5f,0,255);}
   {vector<uint8_t> c(N3);for(int i=0;i<N3;i++)c[i]=clampf(sqrtf(max(0.f,D[i]+.8f*S[i])/6)*255+.5f,0,255);fwrite(c.data(),1,N3,fo);}out++;if(out%12==1){F mu=0,sd=0;for(int i=0;i<N3;i++){mu=max(mu,fabsf(v[i]));sd+=D[i];}fprintf(stderr,"fluid t=%.2f vmax %.1f dust %.0f\n",t,mu,sd);}}
  F dt=t<.33f?1/192.f:1/72.f;
  // chunks
  F fr=min(t*48,hd[1]-2.f);int f0=fr;F ff=fr-f0;for(int i=0;i<N;i++){F*a=&R[((size_t)f0*N+i)*7],*b=a+N*7;V3 A(a[0],a[1],a[2]),B(b[0],b[1],b[2]);cx[i]=mix(A,B,ff);cv[i]=(B-A)*48;}
  fill(sol.begin(),sol.end(),0);
  for(int i=0;i<N;i++)if(len(cx[i]-C[i].com)<.12f&&C[i].kind!=9){V3 lo(1e9),hi(-1e9);for(auto&q:C[i].poly2)for(int s=-1;s<=1;s+=2){V3 e=C[i].com+C[i].R0*V3(q.x,q.y,s*C[i].th*.5f);lo=vmin(lo,e);hi=vmax(hi,e);}V3 a=cell(lo),b=cell(hi);for(int z=ceilf(a.z-.3f);z<=b.z+.3f;z++)for(int y=max(0.f,ceilf(a.y-.3f));y<=b.y+.3f;y++)for(int x=ceilf(a.x-.3f);x<=b.x+.3f;x++)if(x>0&&y<NY&&z>0&&x<NX&&z<NZ)sol[ID(x,y,z)]=1;}
  // sources: blast
  fill(dv.begin(),dv.end(),0.f);
  if(t<.10f){V3 c=cell(BLAST);int r=9;for(int z=-r;z<=r;z++)for(int y=-r;y<=r;y++)for(int x=-r;x<=r;x++){V3 q=c+V3(x,y,z);int i=q.x,j=q.y,k=q.z;if(j<0)continue;F d=len(V3(x,y,z))*H+.45f*vn(V3(x,y,z)*.35f+V3(0,t*30,0));if(d<1.35f){int n=ID(i,j,k);dv[n]=120;T[n]=.55f;S[n]=max(S[n],.4f);D[n]=max(D[n],.8f);}}}
  while(bi<br.size()&&br[bi][0]<=t){V3 c=cell({br[bi][1],br[bi][2],br[bi][3]});F am=br[bi][4]*.32f;bi++;for(int z=-2;z<=2;z++)for(int y=-2;y<=2;y++)for(int x=-2;x<=2;x++){int i=c.x+x+.5f,j=c.y+y+.5f,k=c.z+z+.5f;if(i<1||j<0||k<1||i>=NX-1||j>=NY-1||k>=NZ-1)continue;D[ID(i,j,k)]+=am*expf(-(x*x+y*y+z*z)/2.f);}}
  for(int i=0;i<N;i++){F s=len(cv[i]);if(s<.7f||C[i].kind==9)continue;for(auto&q:C[i].sph){V3 c=cell(cx[i]+C[i].R0*q);F cp=clampf(1-expf(-dt*14)),dr=dt*min(s,9.f)*(cx[i].y<1.5f?.30f:.13f);for(int z=-1;z<=1;z++)for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){int ii=c.x+x+.5f,j=c.y+y+.5f,k=c.z+z+.5f;if(ii<1||j<0||k<1||ii>=NX-1||j>=NY-1||k>=NZ-1)continue;int n=ID(ii,j,k);u[n]=mix(u[n],cv[i].x,cp);v[n]=mix(v[n],cv[i].y,cp);w[n]=mix(w[n],cv[i].z,cp);D[n]=min(9.f,D[n]+dr*(.5f+rg.f()));}}}
  // forces + vorticity
#pragma omp parallel for
  for(int k=2;k<NZ-2;k++)for(int j=2;j<NY-2;j++)for(int i=2;i<NX-2;i++){int n=ID(i,j,k);auto cur=[&](int m){return V3((w[m+NX]-w[m-NX])-(v[m+NX*NY]-v[m-NX*NY]),(u[m+NX*NY]-u[m-NX*NY])-(w[m+1]-w[m-1]),(v[m+1]-v[m-1])-(u[m+NX]-u[m-NX]))*(.5f/H);};u2[n]=0;tmp[n]=len(cur(n));}
#pragma omp parallel for
  for(int k=3;k<NZ-3;k++)for(int j=1;j<NY-3;j++)for(int i=3;i<NX-3;i++){int n=ID(i,j,k);F ds=D[n]+S[n];if(ds<.01f&&T[n]<.02f)continue;{V3 q(i*.33f,j*.33f,k*.33f);F m=dt*(26*min(T[n],.8f)+(D[n]+S[n]>.05f?2.2f:0));V3 tt(0,t*2.5f,0);u[n]+=m*(vn(q+tt)+.6f*vn(q*2.1f+tt));v[n]+=m*(vn(q+tt+V3(17))+.6f*vn(q*2.1f+tt+V3(17)));w[n]+=m*(vn(q+tt+V3(31))+.6f*vn(q*2.1f+tt+V3(31)));}v[n]+=dt*(13*T[n]-.55f*min(D[n],4.f)+.25f*S[n]);if(j<3)continue;
    V3 g(tmp[n+1]-tmp[n-1],tmp[n+NX]-tmp[n-NX],tmp[n+NX*NY]-tmp[n-NX*NY]);F l=len(g);if(l<1e-3f)continue;g=g/l;V3 c=V3((w[n+NX]-w[n-NX])-(v[n+NX*NY]-v[n-NX*NY]),(u[n+NX*NY]-u[n-NX*NY])-(w[n+1]-w[n-1]),(v[n+1]-v[n-1])-(u[n+NX]-u[n-NX]))*(.5f/H);V3 fo=cross(g,c)*(H*2.6f*dt);F m=len(fo);if(m>.5f)fo*=.5f/m;u[n]+=fo.x;v[n]+=fo.y;w[n]+=fo.z;}
  if(t>.3f){F r=1-expf(-dt*.55f);
#pragma omp parallel for
  for(int n=0;n<N3;n++)if(!sol[n]&&n/NX%NY>1){F hh=min(1.f,(n/NX%NY)*.05f);u[n]+=(1.6f*hh-u[n])*r*.5f;w[n]+=(.5f*hh-w[n])*r*.3f;}}
  for(int n=0;n<N3;n++){u[n]=clampf(u[n],-60,60);v[n]=clampf(v[n],-60,60);w[n]=clampf(w[n],-60,60);if(sol[n])p[n]=0;else p[n]*=.98f;}
  // pressure
  auto bc=[&]{
#pragma omp parallel for
   for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){int n=ID(i,j,k);bool s=sol[n];if(i&&(s||sol[n-1]))u[n]=0;if(j==0||s||sol[n-NX])v[n]=0;if(k&&(s||sol[n-NX*NY]))w[n]=0;}};
  bc();F ih=1/H;static G rh(N3);
#pragma omp parallel for
  for(int k=1;k<NZ-1;k++)for(int j=0;j<NY-1;j++)for(int i=1;i<NX-1;i++){int n=ID(i,j,k);rh[n]=((u[n+1]-u[n])+(v[n+NX]-v[n])+(w[n+NX*NY]-w[n]))*H-dv[n]*H*H;}
  int its=t<.4f?40:24;for(int it=0;it<its*2;it++){int c=it&1;
#pragma omp parallel for
   for(int k=1;k<NZ-1;k++)for(int j=0;j<NY-1;j++)for(int i=1+((k+j+c)&1);i<NX-1;i+=2){int n=ID(i,j,k);if(sol[n])continue;F q=0;int m=0;if(!sol[n-1])q+=p[n-1],m++;if(!sol[n+1])q+=p[n+1],m++;if(j&&!sol[n-NX])q+=p[n-NX],m++;if(!sol[n+NX])q+=p[n+NX],m++;if(!sol[n-NX*NY])q+=p[n-NX*NY],m++;if(!sol[n+NX*NY])q+=p[n+NX*NY],m++;if(m)p[n]+=1.75f*((q-rh[n])/m-p[n]);}}
#pragma omp parallel for
  for(int k=1;k<NZ-1;k++)for(int j=0;j<NY-1;j++)for(int i=1;i<NX-1;i++){int n=ID(i,j,k);u[n]-=(p[n]-p[n-1])*ih;if(j)v[n]-=(p[n]-p[n-NX])*ih;w[n]-=(p[n]-p[n-NX*NY])*ih;}
  bc();
  F q=dt/H,dr=expf(-dt*.12f);
#pragma omp parallel for schedule(dynamic,4)
  for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){int n=ID(i,j,k);V3 c(i,j,k);
   {V3 x=c-V3(.5f,0,0);V3 a=vel(x);V3 b=x-vel(x-a*(q*.5f))*q;u2[n]=smp(u,b.x+.5f,b.y,b.z)*dr;}{V3 x=c-V3(0,.5f,0);V3 a=vel(x);V3 b=x-vel(x-a*(q*.5f))*q;v2[n]=smp(v,b.x,b.y+.5f,b.z)*dr;}{V3 x=c-V3(0,0,.5f);V3 a=vel(x);V3 b=x-vel(x-a*(q*.5f))*q;w2[n]=smp(w,b.x,b.y,b.z+.5f)*dr;}}
  // scalars MacCormack
  static G fw(N3);for(G*g:{&D,&S,&T}){G&s=*g;
#pragma omp parallel for schedule(dynamic,4)
   for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){V3 c(i,j,k);V3 b=c-vel(c)*q;fw[ID(i,j,k)]=smp(s,b.x,b.y,b.z);}
#pragma omp parallel for schedule(dynamic,4)
   for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){int n=ID(i,j,k);V3 c(i,j,k);V3 ve=vel(c)*q;V3 b=c-ve,e=c+ve;F r=fw[n]+.45f*(s[n]-smp(fw,e.x,e.y,e.z));int x=clampf(b.x,0,NX-2),y=clampf(b.y,0,NY-2),z=clampf(b.z,0,NZ-2);F lo=1e9,hi=-1e9;for(int m=0;m<8;m++){F h=s[ID(x+(m&1),y+(m>>1&1),z+(m>>2))];lo=min(lo,h);hi=max(hi,h);}tmp[n]=clampf(r,lo,hi);}
   swap(s,tmp);}
#pragma omp parallel for
  for(int i=0;i<N3;i++){F c=T[i];T[i]=max(0.f,c-dt*(.5f*c+1.1f*c*c+.22f));F co=c-T[i];S[i]+=co*.55f*(c>.15f);S[i]*=1-dt*.22f;D[i]*=1-dt*(t>3.2f?.34f:.15f);if(sol[i]){D[i]*=.9f;}}
  swap(u,u2);swap(v,v2);swap(w,w2);t+=dt;}
 fclose(fo);rename("fluid.tmp","fluid.bin");}
