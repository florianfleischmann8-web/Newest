#pragma once
#include "common.h"
enum Mat{M_GROUND,M_PLASTER,M_CONC,M_INNER,M_WOOD,M_CAMO,M_VEST,M_SKIN,M_METAL,M_BOOT,M_HELMET,M_GLASS,M_GREN,M_GRASS,M_ROCK,M_BACKW,M_FRAG,M_GLOVE};
struct Poly{vector<V3> v;int mat;};
struct Chunk{V3 com;M3 R0;vector<Poly> faces;vector<V3> sph;F sr;F mass;V3 I;vector<V3> edge;/*bond sample pts local*/ vector<V3> poly2;F th;int kind;};
struct Rect{F x0,y0,x1,y1;};
struct Panel{V3 O,U,V,N;F w,h,t;vector<Rect> holes;int mo,mi;int kind;};
inline vector<V3> clip(const vector<V3>&p,V3 n,F d){vector<V3> r;int m=p.size();for(int i=0;i<m;i++){V3 a=p[i],b=p[(i+1)%m];F da=dot(a,n)-d,db=dot(b,n)-d;if(da<=0)r.push_back(a);if((da<0&&db>0)||(da>0&&db<0))r.push_back(mix(a,b,da/(da-db)));}return r;}
inline void prism(const Panel&P,const vector<V3>&poly,vector<Chunk>&out,F sr){
 F A=0;V3 c(0);int m=poly.size();if(m<3)return;for(int i=0;i<m;i++){V3 a=poly[i],b=poly[(i+1)%m];F cr=a.x*b.y-b.x*a.y;A+=cr;c+=(a+b)*cr;}A*=.5f;if(A<1e-3f)return;c=c/(6*A);
 Chunk k;k.R0={{P.U,P.V,P.N}};k.com=P.O+P.U*c.x+P.V*c.y;k.th=P.t;k.kind=P.kind;V3 lo(1e9),hi(-1e9);F h=P.t/2;
 vector<V3> q;for(auto v:poly){V3 a(v.x-c.x,v.y-c.y,0);q.push_back(a);lo=vmin(lo,a);hi=vmax(hi,a);}k.poly2=q;
 Poly f,b;f.mat=P.mo;b.mat=P.mi;for(auto v:q){f.v.push_back({v.x,v.y,h});}for(int i=m-1;i>=0;i--)b.v.push_back({q[i].x,q[i].y,-h});k.faces={f,b};
 for(int i=0;i<m;i++){V3 a=q[i],d=q[(i+1)%m];if(len(a-d)<1e-4f)continue;Poly s;s.mat=M_CONC;s.v={{a.x,a.y,-h},{d.x,d.y,-h},{d.x,d.y,h},{a.x,a.y,h}};k.faces.push_back(s);
  int n=max(1,(int)ceilf(len(a-d)/.16f));for(int j=0;j<n;j++)k.edge.push_back(mix(a,d,(j+.5f)/n));}
 k.mass=A*P.t*2200;V3 s=hi-lo;s.z=P.t;k.I=V3(s.y*s.y+s.z*s.z,s.x*s.x+s.z*s.z,s.x*s.x+s.y*s.y)*(k.mass/12);
 k.sr=sr;k.sph.push_back(V3(0));for(auto v:q){F l=len(v);V3 a=v*max(0.f,(l-sr*1.35f)/l);bool ok=l>sr*1.6f;for(auto&o:k.sph)if(len(o-a)<sr*1.1f)ok=false;if(ok)k.sph.push_back(a);}
 out.push_back(k);}
inline void fracture(const Panel&P,F s,vector<Chunk>&out,Rng&R){
 vector<F> xs={0,P.w},ys={0,P.h};for(auto&h:P.holes){xs.push_back(h.x0);xs.push_back(h.x1);ys.push_back(h.y0);ys.push_back(h.y1);}
 sort(xs.begin(),xs.end());sort(ys.begin(),ys.end());auto uq=[](vector<F>&v){vector<F> r;for(F a:v)if(r.empty()||a-r.back()>1e-3f)r.push_back(a);v=r;};uq(xs);uq(ys);
 for(size_t i=0;i+1<xs.size();i++){ // merge vertical runs without holes
  vector<Rect> rs;for(size_t j=0;j+1<ys.size();j++){F cx=(xs[i]+xs[i+1])/2,cy=(ys[j]+ys[j+1])/2;bool in=false;for(auto&h:P.holes)if(cx>h.x0&&cx<h.x1&&cy>h.y0&&cy<h.y1)in=true;if(in)continue;
   if(!rs.empty()&&fabsf(rs.back().y1-ys[j])<1e-4f)rs.back().y1=ys[j+1];else rs.push_back({xs[i],ys[j],xs[i+1],ys[j+1]});}
  for(auto&r:rs){F w=r.x1-r.x0,h=r.y1-r.y0;int nx=max(1,(int)roundf(w/s)),ny=max(1,(int)roundf(h/s));vector<V3> sd;
   for(int a=0;a<nx;a++)for(int b=0;b<ny;b++)sd.push_back({r.x0+(a+.5f+R.r(-.42f,.42f))*w/nx,r.y0+(b+.5f+R.r(-.42f,.42f))*h/ny,0});
   for(size_t a=0;a<sd.size();a++){vector<V3> p={{r.x0,r.y0,0},{r.x1,r.y0,0},{r.x1,r.y1,0},{r.x0,r.y1,0}};
    for(size_t b=0;b<sd.size();b++)if(b!=a&&len(sd[a]-sd[b])<4*s){V3 n=sd[b]-sd[a];p=clip(p,n,dot(n,(sd[a]+sd[b])*.5f));}
    prism(P,p,out,P.t*.46f);}}}}
inline void barFrame(V3 c,V3 U,V3 N,F w,F h,vector<Chunk>&out){Chunk k;V3 V(0,1,0);k.R0={{U,V,N}};k.com=c;k.kind=9;k.th=.08f;k.mass=60;k.I=V3(h*h,w*w,h*h+w*w)*(60/12.f);k.sr=.05f;
 auto box=[&](V3 a,V3 b){V3 p[8];for(int i=0;i<8;i++)p[i]=V3(i&1?b.x:a.x,i&2?b.y:a.y,i&4?b.z:a.z);int f[6][4]={{4,5,7,6},{1,0,2,3},{5,1,3,7},{0,4,6,2},{6,7,3,2},{0,1,5,4}};for(auto&q:f){Poly s;s.mat=M_WOOD;for(int j:q)s.v.push_back(p[j]);k.faces.push_back(s);}};
 F a=w/2,b=h/2,e=.07f,d=.045f;box({-a,-b,-d},{-a+e,b,d});box({a-e,-b,-d},{a,b,d});box({-a,-b,-d},{a,-b+e,d});box({-a,b-e,-d},{a,b,d});box({-e/2,-b,-d*.6f},{e/2,b,d*.6f});box({-a,b*.35f,-d*.6f},{a,b*.35f+e*.7f,d*.6f});
 k.edge={{-a,-b*.5f,0},{-a,b*.5f,0},{a,-b*.5f,0},{a,b*.5f,0}};k.sph={{-a+.05f,-b+.05f,0},{a-.05f,-b+.05f,0},{-a+.05f,b-.05f,0},{a-.05f,b-.05f,0},{0,0,0}};out.push_back(k);}
const F HW=6.5f,HD=4.5f,SH=3.2f;const int NFL=4;const V3 BLAST(1.625f,7.7f,2.9f);
// builds house at origin; W,D half sizes, nf floors
inline vector<Chunk> buildHouse(F W,F D,int nf,F s,int seed,int plast){vector<Chunk> C;Rng R(seed);F t=.26f,wh=SH-.24f;V3 ex(1,0,0),ey(0,1,0),ez(0,0,1);
 for(int f=0;f<nf;f++){F y=f*SH;
  Panel fr{{-W,y,D-t/2},ex,ey,ez,2*W,wh,t,{},plast,M_INNER,f};Panel bk{{W,y,-D+t/2},-ex,ey,-ez,2*W,wh,t,{},plast,M_INNER,f};
  auto win=[&](Panel&P,F cx,F y0,F w,F h,bool fm){P.holes.push_back({cx-w/2,y0,cx+w/2,y0+h});if(fm&&R.f()<.8f)barFrame(P.O+P.U*cx+P.V*(y0+h/2),P.U,P.N,w,h,C);};
  if(f==0){win(fr,W-3.1f,.85f,2.2f,1.6f,true);win(fr,W,0,1.4f,2.3f,false);fr.holes.push_back({W+2.4f-1.2f,.85f,W+2.4f+1.2f,2.45f});}
  else{int n=max(2,(int)(W*2/2.75f));for(int i=0;i<n;i++)win(fr,(i+.5f)*2*W/n,.85f,(W==HW&&f==2&&i==2)?1.5f:1.25f,1.55f,!(W==HW&&f==2&&i==2));}
  for(int i=0;i<3;i++)win(bk,(i+.5f)*2*W/3,.9f,1.2f,1.4f,true);
  F sl=2*D-2*t;Panel L{{-W+t/2,y,-D+t},ez,ey,-ex,sl,wh,t,{},plast,M_INNER,f},Rr{{W-t/2,y,D-t},-ez,ey,ex,sl,wh,t,{},plast,M_INNER,f};
  for(int i=0;i<2;i++){win(L,(i+.5f)*sl/2,.85f,1.2f,1.5f,true);win(Rr,(i+.5f)*sl/2,.85f,1.2f,1.5f,true);}
  Panel mid{{-.4f,y,-D+t},ez,ey,-ex,sl,wh,.2f,{{sl*.55f,0,sl*.55f+1,2.1f}},M_INNER,M_INNER,f};
  Panel sb{{-W-(f==nf-1?.15f:0),y+SH-.12f,D+(f==nf-1?.15f:0)},ex,-ez,ey,2*W+(f==nf-1?.3f:0),2*D+(f==nf-1?.3f:0),.235f,{},M_CONC,M_CONC,f+100};
  for(auto*p:{&fr,&bk,&L,&Rr,&mid})fracture(*p,s,C,R);fracture(sb,s*1.15f,C,R);
  if(f==nf-1){F yy=y+SH,ph=.65f,pt=.2f;Panel a{{-W,yy,D-pt/2},ex,ey,ez,2*W,ph,pt,{},plast,plast,50},b{{W,yy,-D+pt/2},-ex,ey,-ez,2*W,ph,pt,{},plast,plast,50},c{{-W+pt/2,yy,-D+pt},ez,ey,-ex,2*D-2*pt,ph,pt,{},plast,plast,50},d{{W-pt/2,yy,D-pt},-ez,ey,ex,2*D-2*pt,ph,pt,{},plast,plast,50};
   for(auto*p:{&a,&b,&c,&d})fracture(*p,s,C,R);}
  if(f==1){Panel ba{{-1.3f,y-.1f,D+1.15f},ex,-ez,ey,2.6f,1.14f,.16f,{},M_CONC,M_CONC,60};fracture(ba,s,C,R);}}
 return C;}
