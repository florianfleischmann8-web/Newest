// export chunk geometry with ragged fracture edges
#include "house.h"
F NT[64*64*64];
FILE*fo;int tv=0;
void put(const Chunk&c,V3 com,const M3&R,F seg,F amp,V3 off,vector<F>&V,vector<F>&U,vector<int>&Fc,vector<int>&M,bool local){
 auto disp=[&](V3 r){V3 q=r*2.6f+off;V3 d(vn(q)+.5f*vn(q*2.7f)+.3f*vn(q*6.1f),vn(q+V3(13))+.5f*vn(q*2.7f+V3(13))+.3f*vn(q*6.1f+V3(13)),vn(q+V3(29))+.5f*vn(q*2.7f+V3(29))+.3f*vn(q*6.1f+V3(29)));return d*amp;};
 auto add=[&](V3 l,bool dd){V3 l0=l;(void)l0;V3 r=c.com+c.R0*l;if(dd){V3 d=tmul(c.R0,disp(r));d.z*=.0f;l+=d;}V3 w=local?c.R0*l:com+R*l;V.insert(V.end(),{w.x,w.y,w.z});V3 rr=local?c.com+c.R0*l:w+V3(off.x,0,off.z);U.insert(U.end(),{rr.x,rr.y,rr.z});return (int)V.size()/3-1;};
 auto quad=[&](int a,int b,int d,int e,int m){Fc.insert(Fc.end(),{a,b,d,e});M.push_back(m);};
 if(c.poly2.empty()){for(auto&f:c.faces){int s=-1;for(auto&v:f.v){int i=add(v,false);if(s<0)s=i;}quad(s,s+1,s+2,s+3,f.mat);}return;}
 vector<V3> o;int m=c.poly2.size();for(int i=0;i<m;i++){V3 a=c.poly2[i],b=c.poly2[(i+1)%m];int n=max(1,(int)roundf(len(b-a)/seg));for(int j=0;j<n;j++)o.push_back(mix(a,b,(F)j/n));}int n=o.size();F h=c.th/2;
 // caps: fan with an inner ring
 for(int s=0;s<2;s++){int ce=add({0,0,s?-h:h},true);int r0=-1;for(auto&p:o){int i=add({p.x*.55f,p.y*.55f,s?-h:h},true);if(r0<0)r0=i;}int r1=-1;for(auto&p:o){int i=add({p.x,p.y,s?-h:h},true);if(r1<0)r1=i;}int mt=c.faces[s].mat;for(int i=0;i<n;i++){int j=(i+1)%n;if(!s){quad(ce,r0+i,r0+j,-1,mt);quad(r0+i,r1+i,r1+j,r0+j,mt);}else{quad(ce,r0+j,r0+i,-1,mt);quad(r0+j,r1+j,r1+i,r0+i,mt);}}}
 int L=amp>.03f?4:3;vector<int> rs;for(int l=0;l<=L;l++){int r=-1;for(auto&p:o){F z=mix(-h,h,(F)l/L);V3 q(p.x,p.y,z);int i=add(q,true);if(l>0&&l<L){V3 rr=c.com+c.R0*q;F k=vn(rr*9.f+off)*.03f+vn(rr*21.f+off)*.014f;V3 d=norm(V3(p.x,p.y,0))*k;V[i*3]+=0;if(local){V3 w=c.R0*d;V[i*3]+=w.x;V[i*3+1]+=w.y;V[i*3+2]+=w.z;}else{V3 w=R*d;V[i*3]+=w.x;V[i*3+1]+=w.y;V[i*3+2]+=w.z;}}if(r<0)r=i;}rs.push_back(r);}
 for(int l=0;l<L;l++)for(int i=0;i<n;i++){int j=(i+1)%n;quad(rs[l]+i,rs[l]+j,rs[l+1]+j,rs[l+1]+i,M_CONC);}}
void wr(const char*f,vector<F>&V,vector<F>&U,vector<int>&Fc,vector<int>&M,vector<int>&S){FILE*o=fopen(f,"wb");int h[4]={(int)V.size()/3,(int)M.size(),(int)S.size(),0};fwrite(h,4,4,o);fwrite(V.data(),4,V.size(),o);fwrite(U.data(),4,U.size(),o);fwrite(Fc.data(),4,Fc.size(),o);fwrite(M.data(),4,M.size(),o);fwrite(S.data(),4,S.size(),o);fclose(o);printf("%s v %d f %d\n",f,h[0],h[1]);}
int main(){initNoise();{auto C=buildHouse(HW,HD,NFL,.56f,11,M_PLASTER);vector<F> V,U;vector<int> Fc,M,S;for(auto&c:C){S.push_back(V.size()/3);S.push_back(M.size());put(c,c.com,c.R0,.10f,.035f,V3(0),V,U,Fc,M,true);}wr("house.geo",V,U,Fc,M,S);}
 // ruins along the street. sim coords x,y(up),z ; blender X=-x,Y=z
 struct Ru{F x,z,r,w,d;int f;F q;};Ru ru[]={{-14.5f,8,90,6,4.5f,3,.8f},{-15,-8,90,7,5,4,.72f},{-15.5f,-27,90,7,5,3,.8f},{14.5f,14,-90,6,4.5f,3,.85f},{15,-3,-90,6.5f,5,4,.75f},{15.5f,-21,-90,6.5f,5,4,.85f},{-15,28,90,7,5,4,.9f},{15,34,-90,7,5,4,.8f},{-6,-54,4,7,5,5,.85f},{13,-47,-12,7,5,4,.9f},{-24,-46,20,7,5,5,.9f},{27,-36,-60,7,5,4,.95f},{-3,62,182,8,5,4,.85f},{18,57,200,7,5,4,.8f},{-20,50,150,7,5,3,.9f}};
 vector<F> V,U;vector<int> Fc,M,S;int sd=40;Rng R(3);for(auto&u:ru){sd++;auto C=buildHouse(u.w,u.d,u.f,.95f,sd,M_PLASTER);M3 A=Ry(u.r);V3 o(u.x,-.1f,u.z);V3 sf(sd*13.7f,0,sd*5.1f);for(auto&c:C){F lim=u.f*SH*u.q+vn(V3(c.com.x*.28f,sd*3.f,c.com.z*.28f))*u.f*SH*.7f+.7f*vn(c.com*1.3f+sf);if(c.com.y>lim)continue;if(vn(c.com*.55f+sf)>.6f)continue;put(c,A*c.com+o,A*c.R0,.22f,.05f,sf,V,U,Fc,M,false);
   }for(int i=0;i<0;i++);}
 S.push_back(0);wr("ruins.geo",V,U,Fc,M,S);
 // window world position check
 auto C=buildHouse(HW,HD,NFL,.56f,11,M_PLASTER);printf("chunks %zu\n",C.size());}
