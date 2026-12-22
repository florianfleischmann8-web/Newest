import numpy as np,re,gzip,os
CAN=['Hips','Spine','Spine1','Spine2','Neck','Head','LeftShoulder','LeftArm','LeftForeArm','LeftHand','RightShoulder','RightArm','RightForeArm','RightHand','LeftUpLeg','LeftLeg','LeftFoot','LeftToeBase','RightUpLeg','RightLeg','RightFoot','RightToeBase']
PAR={'Spine':'Hips','Spine1':'Spine','Spine2':'Spine1','Neck':'Spine2','Head':'Neck'}
for s in('Left','Right'): PAR.update({s+'Shoulder':'Spine2',s+'Arm':s+'Shoulder',s+'ForeArm':s+'Arm',s+'Hand':s+'ForeArm',s+'UpLeg':'Hips',s+'Leg':s+'UpLeg',s+'Foot':s+'Leg',s+'ToeBase':s+'Foot'})
CHILD={'LeftArm':'LeftForeArm','LeftForeArm':'LeftHand','RightArm':'RightForeArm','RightForeArm':'RightHand','LeftUpLeg':'LeftLeg','LeftLeg':'LeftFoot','RightUpLeg':'RightLeg','RightLeg':'RightFoot','LeftFoot':'LeftToeBase','RightFoot':'RightToeBase'}
def nrm(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def polar(R):
    u,s,v=np.linalg.svd(R); r=u@v; d=np.linalg.det(r); u=u.copy(); u[...,:,2]*=d[...,None]; return u@v
def minrot(a,b):
    a=nrm(a);b=nrm(b);v=np.cross(a,b);c=a@b;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c+1e-9)
def ax(axis,deg):
    a=np.radians(deg);c,s=np.cos(a),np.sin(a);return {'x':np.array([[1,0,0],[0,c,-s],[0,s,c]]),'y':np.array([[c,0,s],[0,1,0],[-s,0,c]]),'z':np.array([[c,-s,0],[s,c,0],[0,0,1]])}[axis]
def canon(n):
    n=re.sub(r'^.*?:','',n); n=re.sub(r'_\d+$','',n); return n
A6={'ROOTSH':'Hips','l_Leg_HipSH':'LeftUpLeg','l_Leg_KneeSH':'LeftLeg','l_Leg_AnkleSH':'LeftFoot','l_Leg_BallSH':'LeftToeBase','Spine_01SH':'Spine','Spine_02SH':'Spine1','Spine_04SH':'Spine2','neck_01SH':'Neck','neck_TopSH':'Head','l_Arm_ClavicleSH':'LeftShoulder','l_Arm_ShoulderSH':'LeftArm','l_Arm_ElbowSH':'LeftForeArm','l_Arm_WristSH':'LeftHand'}
def basis(P):
    """rows: rotation taking source rest into canonical: left=+x, up=+z, forward=-y"""
    L=nrm(P['LeftUpLeg']-P['RightUpLeg']);U=(P['Neck']-P['Hips']);U=nrm(U-L*(U@L));Fw=np.cross(L,U) # x cross z = -y  -> forward
    return np.stack([L,-Fw,U])
class Src: # rest positions (canonical frame), D[f][bone] global deltas, hips pos
    def __init__(s,names,rest,anim,fps):
        ix={n:i for i,n in names.items()} if isinstance(names,dict) else {}
        s.ix={c:i for i,c in enumerate(names) if c in CAN}; P={c:rest[i][:3,3] for c,i in s.ix.items()}
        B=basis(P); s.fps=fps; hz=P['Hips']; s.P={c:B@(p-hz) for c,p in P.items()}; s.leg=abs(s.P['LeftUpLeg'][2]-s.P['LeftFoot'][2])
        Rr={c:polar(B@rest[i][:3,:3]) for c,i in s.ix.items()}
        s.Rr=Rr
        s.D={}; s.pos={}
        # world of animation: assume z-up, and yaw as is
        for c,i in s.ix.items():
            Ra=polar(anim[:,i,:3,:3]); s.D[c]=Ra@Rr[c].T
            s.pos[c]=anim[:,i,:3,3]
        s.n=len(anim); s.hips=s.pos['Hips']/s.leg
def load_npz(f,act):
    d=np.load(f); nm=[canon(str(x)) for x in d['names']]
    if any('SHJnt' in n for n in nm):
        o=[]
        for n in nm:
            m=n.replace('BaseMaleRig_','').replace('SHJnt','SH'); r=A6.get(m)
            if r is None and '_r_' in '_'+m: r=A6.get(m.replace('r_','l_',1)); r=r.replace('Left','Right') if r else None
            o.append(r or 'x_'+n)
        nm=o
    return Src(nm,d['rest'].astype(float),d['act_'+act].astype(float),float(d['fps']))
MB={'LHipJoint':None,'LeftUpLeg':'LeftUpLeg','LowerBack':'Spine','Spine':'Spine1','Spine1':'Spine2','Neck':None,'Neck1':'Neck','Head':'Head'}
def load_bvh(f):
    T=(gzip.open(f,'rt') if f.endswith('gz') else open(f)).read().split('MOTION'); L=T[0].split('\n'); nm=[];par=[];off=[];ch=[];st=[];cur=-1;end=False
    for l in L:
        w=l.split()
        if not w: continue
        if w[0] in('ROOT','JOINT'): nm.append(w[1]);par.append(cur);off.append(None);ch.append([]);cur=len(nm)-1
        elif w[0]=='End': end=True
        elif w[0]=='OFFSET' and not end: off[cur]=np.array(list(map(float,w[1:4])))
        elif w[0]=='CHANNELS': ch[cur]=w[2:]
        elif w[0]=='}':
            if end: end=False
            else: cur=par[cur]
    M=T[1].split('\n'); n=int(M[1].split()[1]); dt=float(M[2].split()[-1]); V=np.array([list(map(float,l.split())) for l in M[3:3+n] if l.strip()]); step=max(1,int(round(1/24/dt))); V=V[1::step]; n=len(V)
    Y=np.array([[1,0,0],[0,0,-1],[0,1,0]],float) # y-up -> z-up
    G=[];k=0;rest=np.zeros((len(nm),4,4));an=np.zeros((n,len(nm),4,4))
    for j in range(len(nm)):
        R=np.repeat(np.eye(3)[None],n,0);t=np.repeat(off[j][None],n,0)
        for c in ch[j]:
            v=V[:,k];k+=1
            if c.endswith('position'): t[:,'XYZ'.index(c[0])]=v if j==0 else t[:,'XYZ'.index(c[0])]+v
            else: R=R@np.stack([ax(c[0].lower(),a) for a in v])
        if par[j]<0: g=np.zeros((n,4,4));g[:,:3,:3]=R;g[:,:3,3]=t;rp=np.zeros(3)
        else: p=G[par[j]];g=np.zeros((n,4,4));g[:,:3,:3]=p[:,:3,:3]@R;g[:,:3,3]=p[:,:3,3]+np.einsum('nij,nj->ni',p[:,:3,:3],t);rp=rest[par[j],:3,3]+off[j]
        g[:,3,3]=1;G.append(g);rest[j,:3,:3]=np.eye(3);rest[j,:3,3]=rp;rest[j,3,3]=1
    for j in range(len(nm)): an[:,j,:3,:3]=Y@G[j][:,:3,:3];an[:,j,:3,3]=G[j][:,:3,3]@Y.T
    names=[('x_'+x) if MB.get(x,x) is None else MB.get(x,x) for x in nm]
    return Src(names,rest,an,1/(dt*step))
class Rig:
    def __init__(s,f):
        d=np.load(f); s.raw=[str(x) for x in d['names']]; s.nm=[canon(x) for x in s.raw]; s.i={n:k for k,n in enumerate(s.nm)}; par=[canon(str(x)) for x in d['parent']]; s.par=[s.i.get(p,-1) for p in par]
        R=d['rest'].astype(float); P={c:R[s.i[c],:3,3] for c in CAN}; B=basis(P); s.R0=np.stack([polar(B@r[:3,:3]) for r in R]); s.P0=np.stack([B@r[:3,3] for r in R]); s.hip0=s.P0[s.i['Hips']].copy(); s.P0-=s.hip0
        s.leg=abs(s.P0[s.i['LeftUpLeg']][2]-s.P0[s.i['LeftFoot']][2]); s.B=B; s.scale=np.linalg.norm(R[0,:3,0]) if 0 else None
        s.loc=[np.zeros(3) if s.par[k]<0 else s.R0[s.par[k]].T@(s.P0[k]-s.P0[s.par[k]]) for k in range(len(s.nm))]; s.locR=[s.R0[k] if s.par[k]<0 else s.R0[s.par[k]].T@s.R0[k] for k in range(len(s.nm))]
        a=d['pose1'].astype(float); s.act=np.stack([[polar(x[:3,:3]) for x in f] for f in d['act_Animation'][:1]]); s.actP=d['act_Animation'][0][:,:3,3]
        s.fing={k:s.act[0][s.par[k]].T@s.act[0][k] for k,n in enumerate(s.nm) if any(q in n for q in('Thumb','Index','Middle','Ring','Pinky'))}
        s.lA=np.linalg.norm(s.P0[s.i['LeftForeArm']]-s.P0[s.i['LeftArm']]); s.lF=np.linalg.norm(s.P0[s.i['LeftHand']]-s.P0[s.i['LeftForeArm']])
        s.ord=sorted(range(len(s.nm)),key=lambda k:s.depth(k))
    def depth(s,k): return 0 if s.par[k]<0 else 1+s.depth(s.par[k])
    def retarget(s,src,f,over=None):
        """global rotations dict for frame f (float)"""
        i0=int(np.clip(np.floor(f),0,src.n-1));i1=min(i0+1,src.n-1);u=f-np.floor(f);out={}
        for c in CAN:
            if c not in src.D: continue
            D=polar(src.D[c][i0]*(1-u)+src.D[c][i1]*u);C=np.eye(3)
            if c in CHILD and CHILD[c] in src.P: C=minrot(s.P0[s.i[CHILD[c]]]-s.P0[s.i[c]],src.P[CHILD[c]]-src.P[c])
            out[c]=D@C@s.R0[s.i[c]]
        hip=(src.hips[i0]*(1-u)+src.hips[i1]*u)*s.leg
        return out,hip
    def fk(s,G,hip):
        n=len(s.nm);R=np.zeros((n,3,3));P=np.zeros((n,3))
        for k in s.ord:
            nm=s.nm[k];p=s.par[k]
            if nm=='Hips': P[k]=hip;R[k]=G['Hips'];continue
            if p<0: R[k]=np.eye(3);continue
            P[k]=P[p]+R[p]@s.loc[k];R[k]=G[nm] if nm in G else (R[p]@s.fing[k] if k in s.fing and not getattr(s,'openh',False) else R[p]@s.locR[k])
        return R,P
    def ik(s,G,hip,side,target,Rh,pole):
        """two-bone arm IK: wrist to target with hand rotation Rh; pole = elbow direction"""
        R,P=s.fk(G,hip);a=P[s.i[side+'Arm']];v=target-a;l=np.linalg.norm(v);d=v/l;l=np.clip(l,.08,(s.lA+s.lF)*.997);x=(s.lA**2-s.lF**2+l*l)/(2*l);h=np.sqrt(max(0,s.lA**2-x*x));p=pole-d*(pole@d);p=nrm(p);e=a+d*x+p*h;w=a+d*l
        for b,c,t,u in((side+'Arm',side+'ForeArm',e-a,p),(side+'ForeArm',side+'Hand',w-e,p)):
            k=s.i[b];r0=s.P0[s.i[c]]-s.P0[k]
            # frames: primary bone dir, secondary: hinge plane. rest elbow pole = backwards(+y)
            def fr(z,q): z=nrm(z);q=nrm(q-z*(q@z));return np.stack([z,q,np.cross(z,q)],1)
            G[b]=fr(t,u)@fr(r0,np.array([0,1.,.0]) if 1 else 0).T@s.R0[k]
        G[side+'Hand']=Rh;return G
