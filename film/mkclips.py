from clips import *
C={}
def add(n,o): C[n+'_B']=o.B[:,:,:3].astype(np.float32); C[n+'_W']=o.W; C[n+'_X']=o.X
N=dict(s1=108,s2=80,s3=48,s4=96,s5=60,s5b=64,s6=72,s7=60,s8=84,s9=60,s10=48,s11=156,s12=96)
def handrot(side,fd,kd):
    """hand rotation: fingers along fd, thumb side along kd"""
    h,m,i,p=[rig.P0[I[side+'Hand'+q]] if q else rig.P0[I[side+'Hand']] for q in('','Middle1','Index1','Pinky1')]
    f0=nrm(m-h);k0=nrm((i-p)-f0*((i-p)@f0));A=np.stack([f0,k0,np.cross(f0,k0)],1);f=nrm(fd);k=nrm(kd-f*(np.array(kd)@f));return np.stack([f,k,np.cross(f,k)],1)@A.T@rig.R0[I[side+'Hand']]
def palm(side,fd,kd): f=nrm(np.array(fd,float));k=nrm(np.array(kd,float)-f*(np.array(kd,float)@f));c=np.cross(f,k);return -c if side=='Right' else c
# S1: squad advancing (-y)
for i,(x,y,k,ph,r) in enumerate([(2.2,9,'run50',0,1.35),(-1.6,6,'run50',9,1.3),(-3.4,11.5,'run',4,1.2),(.6,14,'run50',15,1.35),(6.9,13,'run50',5,1.2),(-5.2,3.,'run',12,1.1)]): add(f's1_{i}',runclip(N['s1'],k,(x,y,0),0,ph,r,aim=(0,-1,.02) if k=='run' else None))
add('s1_k',aimclip(N['s1'],'kneel',(-4.6,-3,0),8,shots=(12,15,18,44,47,50,53,80,83)))
# S2 hero running toward camera
add('s2_h',runclip(N['s2'],'run50',(0,17,0),0,3,1.42)); add('s2_a',runclip(N['s2'],'run50',(2.6,21.5,0),0,14,1.35)); add('s2_b',runclip(N['s2'],'run',(-2.8,20,0),0,8,1.25,aim=(0,-1,0)))
s=S['fly']; o=Out(N['s2'])
for f in range(N['s2']):
    if f<34: G,h=cyc(S['run50'],(f*1.35+5)); h=h*[0,0,1];W,t=low_ready(G,h);G=hold(G,h,W,t);o.put(f,G,h,W,t,0,(-5.0,27-SPD['run50']*1.35*f/24,0),z0=GZ['run50'])
    else:
        g=f-34;G,h=rig.retarget(s,min(36+g*3.4,330));R,P=rig.fk(G,h);h0=rig.retarget(s,36)[1];hh=h-h0*[1,1,0];z=max(-lowest(P) if g>30 else 0,.0)
        w=ss(0,3,g);yaw=180
        G={k:ax('z',0)@v for k,v in G.items()};o.put(f,G,h*[0,0,1],yaw=yaw,pos=(-5.0-.6*g/24,27-SPD['run50']*1.35*34/24-min(g,26)*.105,0),z0=max(.02,.10-h[2]*0+(.35*np.sin(min(g/26,1)*np.pi))));o.W[f]=o.W[33];
        o.W[f][:3,3]+=np.array([.4,-1.6,1.2])*g/24-np.array([0,0,4.9])*(g/24)**2;o.W[f][:3,:3]=ax('x',g*17)@o.W[33][:3,:3]
        if o.W[f][2,3]<.05: o.W[f]=o.W[f-1]
add('s2_f',o)
# S3 soldiers next to tank
add('s3_a',aimclip(N['s3'],'kneel',(1.3,2.4,0),6,shots=(6,9,12,34,37)));add('s3_b',aimclip(N['s3'],'kneel',(7.9,4.0,0),-6,phase=30))
# S4 hero fires from cover. slow motion: 96 frames; shots spaced
SH4=(10,14,18,46,72); add('s4_h',aimclip(N['s4'],'kneel',(0,.62,0),0,(0,-1,.0),shots=SH4,rk=.02,decay=4.5,speed=.6)); C['s4_shots']=np.array(SH4)
# S5b enemy hit in slow motion
o=Out(N['s5b']); hit=26
for f in range(N['s5b']):
    G,h=rig.retarget(S['idle'],f*.15);h=h*[0,0,1];q=max(0,f-hit);a=1-np.exp(-q/22.);sh=np.exp(-((q-3)/3.)**2)*(q>0)
    G=lean(G,-24*a-2.5*sh);G=lean(G,-13*a,'z');G=lean(G,-5*a,'y');d=nrm(np.array([.02,-1,.0+.35*a]));H0=G['Head'];Gh,W,t=aim_weapon(G,h,d)
    if q: Gh['Head']=ax('x',26*a)@Gh['Head'];W=ax('x',-16*a)@ax('y',14*a)@W;t=t+np.array([-.05,-.03,-.05])*a
    Gh['LeftUpLeg']=ax('x',7*a)@Gh['LeftUpLeg'];Gh['RightUpLeg']=ax('x',-6*a)@Gh['RightUpLeg']
    Gh=hold(Gh,h,W,t);o.put(f,Gh,h,W,t,180,(-3.0,-19.0-.12*a,0))
add('s5_e',o)
# S6 sniper kneeling in 3rd floor; world floor z=6.44
SN=np.array([-1.35,-31.75,6.42]); aimv=np.array([.0,1.2,.9])-(SN+[0,0,1.1]); aimv=np.array([1.35,32.4,-6.35]); C['sn_pos']=SN
add('s6_s',aimclip(N['s6'],'kneel',SN,180,aimv,shots=(46,),rk=.05,decay=6,speed=.5)); add('s10_s',aimclip(N['s10'],'kneel',SN,180,aimv,speed=.25)); 
# S7 bullet hits barrier, hero ducks
o=Out(N['s7'])
def cover(f,k=1.,look=0.):
    """crouched behind barrier"""
    G,h=rig.retarget(S['kneel'],20+8*np.sin(f*.09));h=h*[0,0,1];G=lean(G,-0+46*k*0);return G,h
for f in range(N['s7']):
    G,h=rig.retarget(S['kneel'],10+f*.5);h=h*[0,0,1];r=sum(.022*np.exp(-(f-q)/4.5)*(f>=q) for q in(2,6));k=ss(15,24,f);fl=np.exp(-((f-17)/3.)**2)
    G=lean(G,-r*70+k*0);G=lean(G,58*k*0);G=lean(G,0);
    d=nrm(np.array([0,-1,0.-1.35*k]));GG=lean(G,34*k,bones=(('Spine',.45),('Spine1',.8),('Spine2',1.),('LeftShoulder',1.),('RightShoulder',1.),('Neck',1.),('Head',1.),('LeftArm',1.),('RightArm',1.)))
    GG=lean(GG,10*k,'z');GG,W,t=aim_weapon(GG,h,d,r);t=t+np.array([.03,.03,-.10])*k
    GG['Head']=ax('x',24*k+8*fl)@ax('z',18*k)@GG['Head'];GG=hold(GG,h,W,t);o.put(f,GG,h,W,t,0,(0,.62+.10*k,0))
add('s7_h',o)
# S8 grenade: pull pin
o=Out(N['s8']);PIN=44;C['pin']=np.array(PIN)
for f in range(N['s8']):
    b=np.sin(f*.17);G,h=rig.retarget(S['kneel'],20+6*np.sin(f*.05));h=h*[0,0,1];up=ss(56,70,f)
    G=lean(G,26-10*up+1.6*b,bones=(('Spine',.45),('Spine1',.8),('Spine2',1.),('LeftShoulder',1.),('RightShoulder',1.),('Neck',1.),('Head',1.),('LeftArm',1.),('RightArm',1.)))
    G['Head']=ax('x',16-30*up)@ax('z',-4+6*up)@rig.R0[I['Head']];G['Neck']=ax('x',18-10*up)@rig.R0[I['Neck']]
    R,P=rig.fk(G,h);c=P[I['Spine2']];rise=ss(0,20,f);pull=ss(PIN,PIN+6,f);away=ss(PIN+6,PIN+20,f)
    gc=c+np.array([-.02,-.34,-.16+.17*rise+.008*b]);gc=gc+np.array([-.05,.03,.02])*up
    fr=np.array([.75,-.62,.25]);kr=np.array([.25,.1,1.]);Rr=handrot('Right',fr,kr);wr=gc-nrm(fr)*.082-palm('Right',fr,kr)*.036
    fl=np.array([-.80,-.35,-.15]);kl=np.array([.1,-.2,1.]);Rl=handrot('Left',fl,kl);appr=ss(16,36,f);tgt=gc+np.array([.052,-.012,.045]);wl=tgt-nrm(fl)*.135-palm('Left',fl,kl)*.02
    wl=wl+np.array([.10,.05,-.14])*(1-appr)+np.array([.085,-.05,.015])*pull+np.array([.06,.05,-.22])*away
    G=rig.ik(G,h,'Right',wr,Rr,np.array([-.8,.25,-.7]));G=rig.ik(G,h,'Left',wl,Rl,np.array([.8,.25,-.7]))
    X=wmat(ax('z',-25)@ax('x',12)@ax('y',-14),gc);T=o.put(f,G,h,None,None,0,(0,.70,0),X=X);o.W[f]=T@wmat(np.eye(3),wl+Rl@(rig.R0[I['LeftHand']].T@np.zeros(3))+nrm(fl)*.135+palm('Left',fl,kl)*.02)
add('s8_h',o)
# S9 throw
o=Out(N['s9']);REL=31;s=S['throw'];C['rel']=np.array(REL);hr=rig.retarget(s,161)[1]
for f in range(N['s9']):
    sf=161+(f-REL)*(1.0 if f<REL else 1.15);sf=np.clip(sf,132,184);G,h=rig.retarget(s,sf);h=np.array([h[0]-hr[0],h[1]-hr[1],h[2]]);k=1-ss(4,20,f);dn=ss(REL+10,REL+24,f)
    Gk,hk=rig.retarget(S['kneel'],20);hk=hk*[0,0,1];kk=max(k,dn*.92);G=mixG({q:v for q,v in G.items() if q in Gk},Gk,kk);h=h*(1-kk)+hk*kk
    lk=np.exp(-((f-REL)/9.)**2);G['LeftArm']=G['LeftArm']
    R,P=rig.fk(G,h);C2=R[I['Spine2']]@rig.R0[I['Spine2']].T;W=C2@ax('z',30)@ax('x',58);t=P[I['Spine2']]+C2@np.array([.20,-.22,-.22])
    G=hold(G,h,W,t,right=False)
    if k>0.02:
        fr=np.array([.5,-.6,.5]);Rr=handrot('Right',fr,np.array([.2,.1,1]));tg=P[I['Spine2']]+np.array([-.16,-.26,.02]);w=k;G2=rig.ik(dict(G),h,'Right',tg,Rr,np.array([-.8,.2,-.7]));G=mixG({q:G[q] for q in G2 if q in G},G2,w)
    R,P=rig.fk(G,h);gcen=(P[I['RightHandIndex3']]+P[I['RightHandMiddle3']]+P[I['RightHandMiddle1']]+P[I['RightHandThumb3']])/4
    T=o.put(f,G,h,W,t,0,(0,.72,0),X=wmat(R[I['RightHand']]@rig.R0[I['RightHand']].T@ax('x',90),gcen))
add('s9_h',o)
# S11 hero covering behind the barrier
s=S['duck'];o=Out(N['s11'])
for f in range(N['s11']):
    G,h=rig.retarget(s,62+7*np.sin(f*.045)+3*ss(22,26,f));yaw=180;h=h*[0,0,1];G={k:ax('z',0)@v for k,v in G.items()}
    R,P=rig.fk(G,h);hf=-(R[I['Hips']]@rig.R0[I['Hips']].T)[:,1];yy=np.degrees(np.arctan2(hf[0],-hf[1]));o.put(f,G,h,None,None,-yy+8,(.25,1.0,0))
add('s11_h',o)
o=Out(N['s12']) # rise and walk
for f in range(N['s12']):
    k=1-ss(4,30,f);wk=ss(26,44,f);Gw,hw=cyc(S['walk'],max(0,f-30)*.95+6);hw=hw*[0,0,1];Gi,hi=rig.retarget(S['walk'],6);hi=hi*[0,0,1];Gk,hk=rig.retarget(S['kneel'],20);hk=hk*[0,0,1]
    G=mixG(Gw,{q:Gk[q] for q in Gw if q in Gk},k) if k>0 else Gw;G=lean(G,16*k);h=hw*(1-k)+hk*k;W,t=low_ready(Gw,hw);R,P=rig.fk(Gw,hw);dz=P[I['Spine2']];R,P=rig.fk(G,h);t=t+P[I['Spine2']]-dz;G=hold(G,h,W,t);o.put(f,G,h,W,t,0,(.9,1.2-SPD['walk']*.95*max(0,f-32)/24*ss(28,40,f),0))
add('s12_h',o); add('s12_a',runclip(N['s12'],'run50',(3.0,9,0),0,3,1.2)); add('s12_b',runclip(N['s12'],'run50',(-3.4,11,0),0,12,1.15))
np.savez_compressed(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data/clips.npz'),names=np.array(rig.raw),**C); print({k:v.shape for k,v in C.items() if k.endswith('_B')}); 
if __name__=='__main__' and len(sys.argv)>1:
    sys.path.insert(0,'/home/claude/mo'); from look import stick; import cv2
    R=[]
    for n,fs,az in [('s2_f',range(30,80,4),-60),('s5_e',range(20,64,4),210),('s7_h',range(4,40,3),-70),('s8_h',range(0,84,7),-40),('s9_h',range(4,60,4),-70),('s11_h',range(0,150,13),-70),('s12_h',range(0,96,8),-70)]:
        r=[]
        for f in fs:
            B=C[n+'_B'][f];c=B[I['Hips'],:3,3]*[1,1,0];r.append(stick(B[:,:3,3]-c-[0,0,0 if n!='s2_f' else 0],rig,90,az))
            W=C[n+'_W'][f];X=C[n+'_X'][f];a=np.radians(az);s=90;pj=lambda p:(int(((p-c)[0]*np.cos(a)+(p-c)[1]*np.sin(a))*s+s*1.1),int(s*2.5-p[2]*s))
            if n!='s8_h': cv2.line(r[-1],pj(W[:3,:3]@[0,-.44,.02]+W[:3,3]),pj(W[:3,:3]@[0,.32,0]+W[:3,3]),(0,140,0),2)
            if n in('s8_h','s9_h'): cv2.circle(r[-1],pj(X[:3,3]),4,(200,0,200),-1)
        R.append(cv2.hconcat(r[:12]))
    w=max(r.shape[1] for r in R);cv2.imwrite('/tmp/m.png',cv2.vconcat([cv2.copyMakeBorder(r,0,0,0,w-r.shape[1],0) for r in R]))
