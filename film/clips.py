import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mo import *
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../out/dump/')
rig=Rig(D+'swat.npz'); I=rig.i
raw=np.load(D+'swat.npz')
# old gun frame -> M4 local frame (x left, y stock/back, z up)
g=np.concatenate([raw['v_Object_%d'%k] for k in(142,143,144,145,146)]).astype(float); gc=g.mean(0); _,_,vt=np.linalg.svd(g-gc,full_matrices=False)
e0=vt[0]; e1=vt[1]; Rg=np.stack([np.cross(e0,e1),e0,e1],1); og=gc+Rg@np.array([0,.105,-.02])
act=raw['pose1'].astype(float)
HAND={s:(Rg.T@(act[I[s+'Hand']][:3,3]-og),Rg.T@polar(act[I[s+'Hand']][:3,:3])) for s in('Left','Right')}
HAND['Left']=(HAND['Left'][0]+np.array([0.0,.03,.0]),HAND['Left'][1])
Hh=act[I['Head']]; eye=polar(Hh[:3,:3]).T@(raw['v_Object_15'].astype(float).mean(0)-Hh[:3,3]); HR0=polar(Hh[:3,:3])
toeh=act[I['LeftToeBase']][2,3]-raw['v_Object_9'][:,2].min(); ankh=act[I['LeftFoot']][2,3]-raw['v_Object_9'][:,2].min(); toeh=max(.045,min(toeh,.1))
def lowest(P,R=None):
    z=1e9
    for s in('Left','Right'): z=min(z,P[I[s+'ToeBase']][2]-toeh*.55,P[I[s+'Foot']][2]-ankh)
    return z
def frame_up(d,up=np.array([0,0,1.])): # local axes: y=-dir
    y=-nrm(d);x=nrm(np.cross(y,up));z=np.cross(x,y);return np.stack([x,y,z],1)
def wmat(R,t): M=np.eye(4);M[:3,:3]=R;M[:3,3]=t;return M
def low_ready(G,hip):
    """weapon from the clip's own wrists"""
    R,P=rig.fk(G,hip);r=P[I['RightHand']];l=P[I['LeftHand']];hl,hr=HAND['Left'][0],HAND['Right'][0];lv=hl-hr
    C=R[I['Spine2']]@rig.R0[I['Spine2']].T;W=frame_up(l-r+np.array([0,0,0]),C@np.array([0,0,1.]))
    W=minrot(W@lv,l-r)@W;return W,(r+l)/2-W@((hl+hr)/2)
def hold(G,hip,W,t,poleR=None,poleL=None,right=True,left=True):
    R,P=rig.fk(G,hip);C=R[I['Spine2']]@rig.R0[I['Spine2']].T
    if right: G=rig.ik(G,hip,'Right',t+W@HAND['Right'][0],W@HAND['Right'][1],C@(np.array([-.75,.35,-.8]) if poleR is None else poleR))
    if left: G=rig.ik(G,hip,'Left',t+W@HAND['Left'][0],W@HAND['Left'][1],C@(np.array([.45,-.1,-1.]) if poleL is None else poleL))
    return G
def aim_weapon(G,hip,d,rec=0,roll=0,eyept=np.array([0.0,.150,.088])):
    """head looks along d, sights in front of right eye"""
    d=nrm(d);R,P=rig.fk(G,hip)
    F=frame_up(d);H=F@ax('y',-9+roll) # canonical delta: identity faces -y ; frame_up(-y dir)=I
    G=dict(G);G['Head']=H@ax('x',7)@rig.R0[I['Head']];G['Neck']=polar(.5*G['Head']@rig.R0[I['Head']].T+.5*R[I['Spine2']]@rig.R0[I['Spine2']].T)@rig.R0[I['Neck']]
    R,P=rig.fk(G,hip);C=G['Head']@rig.R0[I['Head']].T
    e=P[I['Head']]+C@(HR0.T.T@np.zeros(3)+EYE)
    W=F@ax('y',roll);t=e-W@eyept+W@np.array([0,rec,rec*.12]);W=W@ax('x',-rec*55);return G,W,t
EYE=np.array([-.030,-.095,.062]) # right eye relative to head joint in canonical frame; refined below
_c=np.einsum('ij,j->i',rig.R0[I['Head']],np.zeros(3)); 
_e=polar(act[I['Head']][:3,:3]).T@(raw['v_Object_15'].astype(float)-act[I['Head']][:3,3]).T; EYE=(rig.R0[I['Head']]@_e).mean(1)+np.array([-.031,0,0]); 
class Out:
    def __init__(s,n): s.B=np.zeros((n,len(rig.nm),4,4),np.float32); s.W=np.tile(np.eye(4,dtype=np.float32),(n,1,1)); s.X=np.tile(np.eye(4,dtype=np.float32),(n,1,1))
    def put(s,f,G,hip,W=None,t=None,yaw=0,pos=(0,0,0),X=None,z0=None):
        R,P=rig.fk(G,hip);T=wmat(ax('z',yaw),np.array(pos,float)); 
        off=-lowest(P) if z0 is None else z0;T=T@wmat(np.eye(3),[0,0,off])
        for k in range(len(rig.nm)): s.B[f,k]=T@wmat(R[k],P[k])
        if W is not None: s.W[f]=T@wmat(W,t)
        if X is not None: s.X[f]=T@X
        return T
def lean(G,deg,axis='x',bones=(('Spine',.3),('Spine1',.65),('Spine2',1.),('LeftShoulder',1.),('RightShoulder',1.),('Neck',1.),('Head',1.),('LeftArm',1.),('RightArm',1.),('LeftForeArm',1.),('RightForeArm',1.),('LeftHand',1.),('RightHand',1.))):
    G=dict(G)
    for b,w in bones: G[b]=ax(axis,deg*w)@G[b]
    return G
def mixG(A,B,w): return {k:polar(A[k]*(1-w)+B[k]*w) for k in A}
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
S={'run':load_npz(D+'an6.npz','Run_100'),'run50':load_npz(D+'an6.npz','Run_50'),'walk':load_npz(D+'an6.npz','Walk_50'),'walkaim':load_npz(D+'an6.npz','Walk_100'),'idle':load_npz(D+'an6.npz','Idle_100'),'kneel':load_npz(D+'ancrouch.npz','Scene'),'fly':load_npz(D+'anfly.npz','Animation'),'throw':load_bvh(D+'bvh/111_33.bvh.gz'),'duck':load_bvh(D+'bvh/139_09.bvh.gz')}
def cycspeed(s): # stance foot speed relative to hips
    v=[]
    Pz=[];
    for f in range(s.n): G,h=rig.retarget(s,f);R,P=rig.fk(G,h);Pz.append([P[I['LeftToeBase']],P[I['RightToeBase']]])
    Pz=np.array(Pz);lo=Pz[:,:,2].min()
    for f in range(1,s.n):
        for k in(0,1):
            if Pz[f,k,2]<lo+.035 and Pz[f-1,k,2]<lo+.035: v.append((Pz[f,k,1]-Pz[f-1,k,1])*s.fps)
    return float(np.median(v)) if v else 3.
SPD={k:cycspeed(S[k]) for k in('run','run50','walk','walkaim')}
def cyc(s,f): return rig.retarget(s,f%(s.n-1))
def cyc_ground(s): return min(lowest(rig.fk(*rig.retarget(s,f))[1]) for f in range(s.n))
GZ={k:-cyc_ground(S[k]) for k in('run','run50','walk','walkaim')}
def runclip(n,kind,p0,yaw,phase=0,rate=1.,start=0,aim=None):
    """runs from p0 in direction yaw (0 = -y)"""
    s=S[kind];o=Out(n);v=SPD[kind]*rate
    for f in range(n):
        G,h=cyc(s,(f*rate*s.fps/24+phase)); h=h*np.array([0,0,1])
        if aim is not None: G,W,t=aim_weapon(G,h,ax('z',-yaw)@nrm(aim))
        else: W,t=low_ready(G,h)
        G=hold(G,h,W,t); d=ax('z',yaw)@np.array([0,-1,0]);o.put(f,G,h,W,t,yaw,np.array(p0)+d*v*f/24,z0=GZ[kind])
    return o
def aimclip(n,kind,pos,yaw,d=None,shots=(),phase=0,speed=1.,rk=.022,decay=5.):
    s=S[kind];o=Out(n);
    for f in range(n):
        ff=(phase+f*speed)%(2*(s.n-1));ff=ff if ff<s.n-1 else 2*(s.n-1)-ff
        G,h=rig.retarget(s,ff);h=h*np.array([0,0,1]);r=sum(rk*np.exp(-(f-q)/decay)*(f>=q) for q in shots)
        G=lean(G,-r*70);dd=np.array([0,-1.,0]) if d is None else ax('z',-yaw)@nrm(np.array(d[f] if np.ndim(d)==2 else d,float))
        G,W,t=aim_weapon(G,h,dd,r);G=hold(G,h,W,t);o.put(f,G,h,W,t,yaw,pos)
    return o
