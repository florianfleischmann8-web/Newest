#include "house.h"
F NT[64*64*64];
struct Body{V3 x,v,w,f,tq;Q q;M3 R;F im;V3 iI;bool stat=false;F str=1;};
struct Bond{int a,b;V3 pa[3],pb[3];int n;F k,c,lim;bool ok=true;};
int main(int ac,char**av){F LS=atof(av[1]);initNoise();auto C=buildHouse(HW,HD,NFL,.56f,11,M_PLASTER);int N=C.size();vector<Body> B(N);
 auto toQ=[](const M3&m){F t=m.c[0].x+m.c[1].y+m.c[2].z;Q q;if(t>0){F s=sqrtf(t+1)*2;q={s/4,(m.c[1].z-m.c[2].y)/s,(m.c[2].x-m.c[0].z)/s,(m.c[0].y-m.c[1].x)/s};}else if(m.c[0].x>m.c[1].y&&m.c[0].x>m.c[2].z){F s=sqrtf(1+m.c[0].x-m.c[1].y-m.c[2].z)*2;q={(m.c[1].z-m.c[2].y)/s,s/4,(m.c[1].x+m.c[0].y)/s,(m.c[2].x+m.c[0].z)/s};}else if(m.c[1].y>m.c[2].z){F s=sqrtf(1+m.c[1].y-m.c[0].x-m.c[2].z)*2;q={(m.c[2].x-m.c[0].z)/s,(m.c[1].x+m.c[0].y)/s,s/4,(m.c[2].y+m.c[1].z)/s};}else{F s=sqrtf(1+m.c[2].z-m.c[0].x-m.c[1].y)*2;q={(m.c[0].y-m.c[1].x)/s,(m.c[2].x+m.c[0].z)/s,(m.c[2].y+m.c[1].z)/s,s/4};}return qnorm(q);};
 F W0=700;for(int i=0;i<N;i++){auto&b=B[i];b.x=C[i].com;b.q=toQ(C[i].R0);b.R=qm(b.q);b.im=1/C[i].mass;V3 I=C[i].I*1.5f;b.iI={1/I.x,1/I.y,1/I.z};}
 vector<Bond> D;auto inside=[&](const Chunk&c,V3 p){if(fabsf(p.z)>c.th/2+.05f)return false;int m=c.poly2.size();if(!m)return false;for(int i=0;i<m;i++){V3 a=c.poly2[i],b=c.poly2[(i+1)%m];V3 e=b-a;F l=len(e);if(l<1e-4f)continue;if((e.x*(p.y-a.y)-e.y*(p.x-a.x))/l<-.05f)return false;}return true;};
 for(int i=0;i<N;i++){ if(C[i].com.y<1.6f){vector<V3> g;for(auto e:C[i].edge){V3 p=B[i].R*e+B[i].x;if(p.y<.03f)g.push_back(p);}if(g.size()){Bond b;b.a=i;b.b=-1;b.n=0;for(size_t s=0;s<g.size()&&b.n<3;s+=max((size_t)1,g.size()/3)){b.pa[b.n]=tmul(B[i].R,g[s]-B[i].x);b.pb[b.n++]=g[s];}b.lim=9e4;D.push_back(b);}}
  for(int j=i+1;j<N;j++){if(len(C[i].com-C[j].com)>1.9f)continue;vector<V3> g;for(auto e:C[i].edge){V3 p=B[i].R*e+B[i].x;if(inside(C[j],tmul(B[j].R,p-B[j].x)))g.push_back(p);}for(auto e:C[j].edge){V3 p=B[j].R*e+B[j].x;if(inside(C[i],tmul(B[i].R,p-B[i].x)))g.push_back(p);}
   if(g.empty())continue;V3 p=g[0],q=g[0];for(auto a:g)if(len(a-g[0])>len(q-g[0]))q=a;for(auto a:g)if(len(a-q)>len(p-q))p=a;Bond b;b.a=i;b.b=j;b.n=0;V3 P[3]={p,q,(p+q)*.5f};F off=.08f;V3 nn=B[i].R.c[2];P[2]+=nn*off;P[0]-=nn*off;P[1]-=nn*off*.5f;for(int s=0;s<3;s++){b.pa[b.n]=tmul(B[i].R,P[s]-B[i].x);b.pb[b.n++]=tmul(B[j].R,P[s]-B[j].x);}
   b.lim=LS*2.6e4f*clampf(g.size()/5.f,.4f,2.f);D.push_back(b);}}
 vector<int> deg(N,0);for(auto&b:D){deg[b.a]++;if(b.b>=0)deg[b.b]++;}
 Rng R(3);for(auto&b:D){F m=C[b.a].mass;if(b.b>=0)m=min(m,C[b.b].mass);b.k=m*W0*W0/10;b.c=2*.25f*m*W0/10;b.lim*=R.r(.6f,1.5f);}
 vector<int> so;vector<V3> sl;vector<F> srr;for(int i=0;i<N;i++)for(auto s:C[i].sph){so.push_back(i);sl.push_back(s);srr.push_back(C[i].sr);}int S=so.size();
 fprintf(stderr,"chunks %d bonds %zu spheres %d\n",N,D.size(),S);
 F dt=1/3000.f;const int FPS=48;F T=9.0f,pre=.4f;vector<V3> sp(S);vector<pair<int,int>> pairs;vector<char> hasb;FILE*fo=fopen("rigid.bin","wb"),*fb=fopen("breaks.bin","wb");int hd[2]={N,(int)(T*FPS)+1};fwrite(hd,4,2,fo);
 // adjacency for contact exclusion
 vector<vector<pair<int,int>>> adj(N);for(size_t i=0;i<D.size();i++)if(D[i].b>=0){adj[D[i].a].push_back({D[i].b,(int)i});adj[D[i].b].push_back({D[i].a,(int)i});}
 vector<F> tw(N),dist(N);for(int i=0;i<N;i++){V3 c=C[i].com;dist[i]=len(c-BLAST);bool corner=c.x<-3.4f&&c.z<-.2f; // surviving corner
   tw[i]=corner&&c.y<5.2f+vn(c*1.1f)*2.2f?1e9f:.25f+.13f*dist[i]+.3f*vn(c*.7f)+(c.x<-.3f?.45f:0);}
 for(auto&b:D){if(tw[b.a]>1e8f&&(b.b<0||tw[b.b]>1e8f))b.lim*=6;else if(b.b>=0&&(tw[b.a]>1e8f)!=(tw[b.b]>1e8f))b.lim*=.35f;}
 int steps=(int)((T+pre)/dt),out=0,nbk=0;vector<V3> F0(N);
 for(int st=0;st<=steps;st++){F t=st*dt-pre;
  if(t>=0&&t<dt){for(int i=0;i<N;i++){F d=dist[i];if(d<5.6f){V3 n=norm(C[i].com-BLAST+V3(0,.25f,0));if(d<3.5f){F sp=24*expf(-d*d/7)+4;sp*=R.r(.55f,1.25f);B[i].v+=(n+V3(R.r(-.25f,.25f),R.r(-.1f,.3f),R.r(-.25f,.25f)))*sp*(C[i].kind==9?1.5f:1);B[i].w+=V3(R.r(-6,6),R.r(-6,6),R.r(-6,6));}else B[i].v+=n*(2.0f*(5.6f-d));}}
   for(auto&b:D){F d=dist[b.a];if(b.b>=0)d=min(d,dist[b.b]);if(d<3.5f){b.ok=false;V3 p=B[b.a].x;F r[5]={t,p.x,p.y,p.z,3};fwrite(r,4,5,fb);}}}
  if(t>=0&&st%10==0)for(auto&b:D)if(b.ok){int a=b.a;F s=1;s=clampf(1-(t-tw[a])/.6f,.0f,1);if(b.b>=0)s=min(s,clampf(1-(t-tw[b.b])/.6f,.0f,1.f));B[a].str=s;}
  if(st%12==0){for(int i=0;i<S;i++)sp[i]=B[so[i]].R*sl[i]+B[so[i]].x;static vector<int> head,nx;const int H=1<<16;head.assign(H,-1);nx.assign(S,-1);F cs=.32f;auto hs=[&](int a,int b,int c){return ((a*73856093)^(b*19349663)^(c*83492791))&(H-1);};pairs.clear();
   for(int i=0;i<S;i++){int a=floorf(sp[i].x/cs),b=floorf(sp[i].y/cs),c=floorf(sp[i].z/cs);for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)for(int z=-1;z<=1;z++)for(int j=head[hs(a+x,b+y,c+z)];j>=0;j=nx[j]){int p=so[i],q=so[j];if(p==q)continue;F r=srr[i]+srr[j]+.07f;V3 d=sp[i]-sp[j];if(dot(d,d)>r*r)continue;bool sk=false;for(auto&e:adj[p])if(e.first==q&&D[e.second].ok){sk=true;break;}if(!sk)pairs.push_back({i,j});}
    int h=hs(a,b,c);nx[i]=head[h];head[h]=i;}}
  for(auto&b:B){b.f=V3(0,-9.81f/b.im,0);b.tq=V3(0);}
  for(auto&b:D)if(b.ok){Body&A=B[b.a];F s=min(A.str,1.f);if(b.b>=0)s=min(s,max(0.f,B[b.b].str));V3 tot(0);F mx=0;V3 fs[3],ra[3],rb[3];for(int s=0;s<b.n;s++){ra[s]=A.R*b.pa[s];V3 pa=A.x+ra[s],va=A.v+cross(A.w,ra[s]),pb,vb(0);if(b.b>=0){Body&Bb=B[b.b];rb[s]=Bb.R*b.pb[s];pb=Bb.x+rb[s];vb=Bb.v+cross(Bb.w,rb[s]);}else pb=b.pb[s];V3 e=(pb-pa)*b.k;fs[s]=e+(vb-va)*b.c;V3 n=b.b>=0?norm(B[b.b].x-A.x):V3(0,-1,0);F te=dot(e,n);/*tension>0*/F sh=len(e-n*te);mx=max(mx,max(te,0.f)+.6f*sh+(te<0?-.08f*te:0));}
   if(t>=0&&mx>b.lim*(.11f+.89f*s)){b.ok=false;nbk++;V3 p=A.x+ra[0];F r[5]={t,p.x,p.y,p.z,1};fwrite(r,4,5,fb);continue;}
   for(int s=0;s<b.n;s++){A.f+=fs[s];A.tq+=cross(ra[s],fs[s]);if(b.b>=0){B[b.b].f-=fs[s];B[b.b].tq-=cross(rb[s],fs[s]);}}}
  for(auto&pr:pairs){int i=pr.first,j=pr.second;Body&A=B[so[i]],&E=B[so[j]];V3 ra=A.R*sl[i],rb=E.R*sl[j],d=A.x+ra-E.x-rb;F r=srr[i]+srr[j],d2=dot(d,d);if(d2>=r*r||d2<1e-10f)continue;F l=sqrtf(d2),pen=min(r-l,.05f);V3 n=d/l;F m=1/(A.im+E.im);V3 rv=A.v+cross(A.w,ra)-E.v-cross(E.w,rb);F vn=dot(rv,n);F fn=max(0.f,m*(1.0e4f*pen-75*vn));V3 vt=rv-n*vn;F vl=len(vt);V3 f=n*fn-vt*(min(.6f*fn,m*60*vl)/(vl+1e-6f));A.f+=f;A.tq+=cross(ra,f);E.f-=f;E.tq-=cross(rb,f);}
  for(int i=0;i<S;i++){Body&A=B[so[i]];if(A.x.y>1.5f)continue;V3 ra=A.R*sl[i];F y=A.x.y+ra.y-srr[i];if(y<0){F m=1/A.im;V3 rv=A.v+cross(A.w,ra);F fn=max(0.f,m*(1.6e4f*min(-y,.08f)-60*rv.y));if(fn>m*600)fn=m*600;V3 vt(rv.x,0,rv.z);F vl=len(vt);V3 f=V3(0,fn,0)-vt*(min(.65f*fn,m*60*vl)/(vl+1e-6f));A.f+=f;A.tq+=cross(ra,f);}}
  F ld=t<0?.995f:.9999f;for(int i=0;i<N;i++){auto&b=B[i];b.v+=b.f*(b.im*dt);b.v*=ld;V3 tl=tmul(b.R,b.tq);b.w+=b.R*(tl*b.iI)*dt;b.w*=ld*.9998f;F wl=len(b.w);if(wl>25)b.w*=25/wl;F vl=len(b.v);if(vl>40)b.v*=40/vl;b.x+=b.v*dt;Q q=b.q;V3 w=b.w*(.5f*dt);b.q=qnorm({q.w-w.x*q.x-w.y*q.y-w.z*q.z,q.x+w.x*q.w+w.y*q.z-w.z*q.y,q.y+w.y*q.w+w.z*q.x-w.x*q.z,q.z+w.z*q.w+w.x*q.y-w.y*q.x});b.R=qm(b.q);}
  if(t>=0&&(int)(t*FPS+1e-3f)>=out&&out<hd[1]){out++;for(auto&b:B){fwrite(&b.x,4,3,fo);fwrite(&b.q,4,4,fo);}if(out%24==1){F mv=0,my=0;int fal=0;for(int i=0;i<N;i++){mv+=len(B[i].v);my=max(my,B[i].x.y);fal+=C[i].com.y-B[i].x.y>.5f;}fprintf(stderr,"t=%.2f broken %d/%zu meanv %.2f top %.1f fallen %d\n",t,nbk,D.size(),mv/N,my,fal);}}}
 while(out<hd[1]){out++;for(auto&b:B){fwrite(&b.x,4,3,fo);fwrite(&b.q,4,4,fo);}}
 fclose(fo);fclose(fb);}
