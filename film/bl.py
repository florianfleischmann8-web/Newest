import bpy,os,math,sys,glob,numpy as np
from mathutils import Matrix,Vector,Quaternion,noise
A=os.path.expanduser('~/assets/'); HERE=os.path.dirname(os.path.abspath(__file__)); DATA=HERE+'/data/'
rng=np.random.default_rng(7)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene
def link(o): bpy.context.scene.collection.objects.link(o); return o
LIB={}
def load(names):
    with bpy.data.libraries.load(A+'lib.blend') as (a,b): b.collections=[n for n in names if n in a.collections]
    for n,c in zip(names,b.collections): LIB[n]=list(c.objects)
# ---------- keyframes (blender 5 layered actions)
def curves(o,F,ch):
    """ch: list of (path,index,values) keyed linearly at frames F"""
    if o.animation_data is None: o.animation_data_create()
    if o.animation_data.action is None: o.animation_data.action=bpy.data.actions.new(o.name)
    a=o.animation_data.action; n=len(F); co=np.empty(2*n,np.float32); co[0::2]=F
    for path,ix,v in ch:
        fc=a.fcurve_ensure_for_datablock(o,path,index=ix); fc.keyframe_points.clear(); fc.keyframe_points.add(n); co[1::2]=v; fc.keyframe_points.foreach_set('co',co); fc.keyframe_points.foreach_set('interpolation',np.ones(n,np.int32)); fc.update()
def m2q(R):
    R=np.asarray(R,float); t=np.trace(R,axis1=-2,axis2=-1); q=np.zeros(R.shape[:-2]+(4,))
    a=np.stack([1+t,1+R[...,0,0]-R[...,1,1]-R[...,2,2],1-R[...,0,0]+R[...,1,1]-R[...,2,2],1-R[...,0,0]-R[...,1,1]+R[...,2,2]],-1); k=a.argmax(-1)
    s=np.sqrt(np.maximum(np.take_along_axis(a,k[...,None],-1)[...,0],1e-12))*2
    d=[R[...,2,1]-R[...,1,2],R[...,0,2]-R[...,2,0],R[...,1,0]-R[...,0,1]]; xy=R[...,0,1]+R[...,1,0]; xz=R[...,0,2]+R[...,2,0]; yz=R[...,1,2]+R[...,2,1]
    C=np.stack([np.stack([s/4,d[0]/s,d[1]/s,d[2]/s],-1),np.stack([d[0]/s,s/4,xy/s,xz/s],-1),np.stack([d[1]/s,xy/s,s/4,yz/s],-1),np.stack([d[2]/s,xz/s,yz/s,s/4],-1)],-2)
    q=np.take_along_axis(C,k[...,None,None],-2)[...,0,:]
    if q.ndim==2:
        for i in range(1,len(q)):
            if (q[i]*q[i-1]).sum()<0: q[i]=-q[i]
    return q
def keyM(o,F,M,scale=None):
    M=np.asarray(M,float); o.rotation_mode='QUATERNION'; s=np.linalg.norm(M[:,:3,0],axis=1); q=m2q(M[:,:3,:3]/s[:,None,None]); 
    curves(o,F,[('location',i,M[:,i,3]) for i in range(3)]+[('rotation_quaternion',i,q[:,i]) for i in range(4)]+[('scale',i,s if scale is None else scale) for i in range(3)])
def keyT(o,F,L,S=None):
    L=np.asarray(L,float); ch=[('location',i,L[:,i]) for i in range(3)]
    if S is not None: ch+=[('scale',i,S) for i in range(3)]
    curves(o,F,ch)
def hideoutside(o,F,on): # scale to 0 when off is cheaper than visibility keys
    pass
# ---------- materials
def nt(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; return m,m.node_tree
def img(f,nc=False):
    i=bpy.data.images.load(f,check_existing=True)
    if nc: i.colorspace_settings.name='Non-Color'
    return i
def N(t,k,**kw):
    n=t.nodes.new(k)
    for a,b in kw.items():
        if a[0]=='_': setattr(n,a[1:],b)
        else: n.inputs[a.replace('__',' ')].default_value=b
    return n
def pbr(t,tex,vec,scale,blend=.25):
    mp=N(t,'ShaderNodeVectorMath',_operation='SCALE'); mp.inputs['Scale'].default_value=1/scale; t.links.new(vec,mp.inputs[0]); o={}
    for k in('diff','rough','disp'):
        f=f'{A}tex/{tex}_{k}.jpg'
        if not os.path.exists(f): continue
        n=N(t,'ShaderNodeTexImage'); n.image=img(f,k!='diff'); n.projection='BOX'; n.projection_blend=blend; t.links.new(mp.outputs[0],n.inputs[0]); o[k]=n.outputs[0]
    return o
def mixc(t,f,a,b,blend='MIX'):
    n=t.nodes.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type=blend
    for s,x in((n.inputs[0],f),(n.inputs[6],a),(n.inputs[7],b)):
        if hasattr(x,'links') or hasattr(x,'is_output'): t.links.new(x,s)
        else: s.default_value=x if np.ndim(x) else x
    return n.outputs[2]
def mth(t,op,a,b=0,c=0,clamp=False):
    n=t.nodes.new('ShaderNodeMath'); n.operation=op; n.use_clamp=clamp
    for s,x in zip(n.inputs,(a,b,c)):
        if hasattr(x,'is_output'): t.links.new(x,s)
        else: s.default_value=x
    return n.outputs[0]
def nz(t,vec,scale,detail=5,rough=.6):
    n=N(t,'ShaderNodeTexNoise',Scale=scale,Detail=detail,Roughness=rough); t.links.new(vec,n.inputs['Vector']); return n.outputs[0]
def ramp(t,x,a,b): 
    n=t.nodes.new('ShaderNodeMapRange'); n.interpolation_type='SMOOTHSTEP'; t.links.new(x,n.inputs[0]); n.inputs[1].default_value=a; n.inputs[2].default_value=b; return n.outputs[0]
def blendpbr(t,f,a,b): return {k:mixc(t,f,a[k],b[k]) for k in a if k in b}
def finish(t,o,bump=.02,tint=None,spec=.3,dust=0):
    p=t.nodes.get('Principled BSDF'); c=o['diff']
    if tint: c=mixc(t,1.0,c,(*tint,1),'MULTIPLY')
    t.links.new(c,p.inputs['Base Color']); t.links.new(o['rough'],p.inputs['Roughness']); p.inputs['Specular IOR Level'].default_value=spec
    b=N(t,'ShaderNodeBump',Strength=1.0,Distance=bump); t.links.new(o['disp'],b.inputs['Height']); t.links.new(b.outputs[0],p.inputs['Normal'])
def attr(t,n='rest'): return N(t,'ShaderNodeAttribute',_attribute_name=n).outputs['Vector']
def geomats(sf=0):
    M={}
    m,t=nt('plaster'); v=attr(t); a=pbr(t,'damaged_plaster',v,2.6); b=pbr(t,'rough_plaster_broken',v,2.3); c=pbr(t,'red_brick_plaster_patch_02',v,2.4)
    f=ramp(t,nz(t,v,.35),.44,.60); o=blendpbr(t,f,a,b); g=ramp(t,nz(t,v,.22,7),.56,.63); o=blendpbr(t,g,o,c)
    st=ramp(t,nz(t,N_scale(t,v,(1.6,1.6,.18)),1.0,6),.42,.72); o['diff']=mixc(t,mth(t,'MULTIPLY',st,.62),o['diff'],mixc(t,1.0,o['diff'],(.33,.28,.23,1),'MULTIPLY'))
    sp=N(t,'ShaderNodeSeparateXYZ'); t.links.new(v,sp.inputs[0]); low=mth(t,'SUBTRACT',1,ramp(t,mth(t,'ADD',sp.outputs[2],mth(t,'MULTIPLY',nz(t,v,.9),1.6)),.9,2.6)); o['diff']=mixc(t,mth(t,'MULTIPLY',low,.6),o['diff'],mixc(t,1.0,o['diff'],(.42,.35,.27,1),'MULTIPLY')); finish(t,o,.035,(.93,.86,.76)); M[1]=m
    m,t=nt('conc'); v=attr(t); a=pbr(t,'rough_concrete',v,1.8); b=pbr(t,'concrete_wall_008',v,2.4); o=blendpbr(t,ramp(t,nz(t,v,.5),.46,.56),a,b); br=pbr(t,'brick_wall_006',v,1.7); o=blendpbr(t,ramp(t,nz(t,v,.8),.60,.64),o,br); finish(t,o,.05,(.80,.75,.69)); M[2]=m
    m,t=nt('inner'); v=attr(t); a=pbr(t,'painted_plaster_wall',v,2.2); b=pbr(t,'damaged_plaster',v,2.); o=blendpbr(t,ramp(t,nz(t,v,.5),.45,.6),a,b); finish(t,o,.02,(.72,.74,.66)); M[3]=m
    m,t=nt('wood'); p=t.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(.16,.125,.095,1); p.inputs['Roughness'].default_value=.75; M[4]=m
    return M
def N_scale(t,v,s):
    n=N(t,'ShaderNodeVectorMath',_operation='MULTIPLY'); t.links.new(v,n.inputs[0]); n.inputs[1].default_value=s; return n.outputs[0]
def dustify(m,amt=.45,col=(.36,.29,.21)):
    if not m or not m.node_tree or m.get('dusty'): return
    t=m.node_tree; p=next((n for n in t.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not p: return
    m['dusty']=1; g=N(t,'ShaderNodeNewGeometry'); s=N(t,'ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Normal'],s.inputs[0]); c=N(t,'ShaderNodeTexCoord')
    f=mth(t,'MULTIPLY',ramp(t,mth(t,'ADD',mth(t,'MULTIPLY',s.outputs[2],.22),nz(t,c.outputs['Object'],9.,6)),.38,.85),amt)
    b=p.inputs['Base Color']; src=b.links[0].from_socket if b.links else tuple(b.default_value); t.links.new(mixc(t,f,src,(*col,1)),b)
    r=p.inputs['Roughness']; rs=r.links[0].from_socket if r.links else r.default_value; t.links.new(mth(t,'ADD',mth(t,'MULTIPLY',rs,mth(t,'SUBTRACT',1,f)),mth(t,'MULTIPLY',f,.95)),r)
def emat(name,col,strength):
    m,t=nt(name); t.nodes.clear(); o=N(t,'ShaderNodeOutputMaterial'); e=N(t,'ShaderNodeEmission',Strength=strength); e.inputs[0].default_value=(*col,1); t.links.new(e.outputs[0],o.inputs[0]); return m
def simple(name,col,rough=.8,metal=0):
    m,t=nt(name); p=t.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal; return m
def meshobj(name,V,F,mats=(),mi=None,smooth=False,rest=None):
    me=bpy.data.meshes.new(name); F=np.asarray(F); me.vertices.add(len(V)); me.vertices.foreach_set('co',np.asarray(V,np.float32).ravel())
    if F.shape[1]==4: k=np.where(F[:,3]<0,3,4); L=F.ravel()[(F>=0).ravel()] 
    else: k=np.full(len(F),3); L=F.ravel()
    me.loops.add(len(L)); me.loops.foreach_set('vertex_index',L.astype(np.int32)); me.polygons.add(len(F)); st=np.concatenate([[0],np.cumsum(k)[:-1]]); me.polygons.foreach_set('loop_start',st.astype(np.int32))
    for m in mats: me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    me.update(calc_edges=True)
    if smooth: me.shade_smooth()
    if rest is not None: a=me.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.asarray(rest,np.float32).ravel())
    return bpy.data.objects.new(name,me)
def readgeo(n):
    b=open(f'/tmp/geo/{n}.geo','rb').read(); nv,nf,ns,_=np.frombuffer(b,np.int32,4); o=16; r=[]
    for c,d in((nv*3,np.float32),(nv*3,np.float32),(nf*4,np.int32),(nf,np.int32),(ns,np.int32)): r.append(np.frombuffer(b,d,c,o)); o+=c*4
    return r[0].reshape(-1,3),r[1].reshape(-1,3),r[2].reshape(-1,4),r[3],r[4]
S2B=np.array([[-1,0,0],[0,0,1],[0,1,0]],float) # sim -> blender (building at offset)
HOFF=np.array([0,-35.,0.])
def ruins(M):
    V,U,F,m,_=readgeo('ruins'); o=meshobj('ruins',V@S2B.T,F,[M[1],M[2],M[3],M[4]],np.clip(m-1,0,3),rest=U@S2B.T); link(o)
class House:
    def __init__(s,M):
        V,U,F,m,S=readgeo('house'); S=S.reshape(-1,2); s.n=len(S); s.ob=[]; ends=np.vstack([S[1:],[len(V),len(F)]])
        d=np.cumsum(np.load(DATA+'rigid.npz')['d'].astype(np.int32),axis=0).astype(np.int16).astype(np.float32); s.nf=len(d); assert d.shape[1]==s.n; d[...,:3]/=800; d[...,3:]/=32767; s.R=d
        for i in range(s.n):
            a,b=S[i],ends[i]; f=F[a[1]:b[1]].copy(); f[f>=0]-=a[0]; o=meshobj(f'c{i}',V[a[0]:b[0]]@S2B.T,f,[M[1],M[2],M[3],M[4]],np.clip(m[a[1]:b[1]]-1,0,3),rest=U[a[0]:b[0]]@S2B.T); link(o); s.ob.append(o)
        q=s.R[:,:,3:7]; w,x,y,z=[q[...,k] for k in range(4)]
        s.M=np.stack([1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y),2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x),2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)],-1).reshape(s.nf,s.n,3,3); R0=s.M[0].copy(); s.M=np.einsum('fnij,nkj->fnik',s.M,R0) # rotation relative to rest
    def at(s,tb): # tb seconds after blast -> (n,4,4)
        f=np.clip(tb*48,0,s.nf-1.001); i=int(f); u=f-i; P=s.R[i,:,:3]*(1-u)+s.R[i+1,:,:3]*u; R=s.M[i]*(1-u)+s.M[i+1]*u; a,_,b=np.linalg.svd(R); R=a@b
        M=np.zeros((s.n,4,4)); M[:,:3,:3]=S2B@R@S2B.T; M[:,:3,3]=P@S2B.T+HOFF; M[:,3,3]=1; return M
    def key(s,F,tbs):
        if all(t<=0 for t in tbs):
            M=s.at(0)
            for i,o in enumerate(s.ob): o.matrix_world=Matrix(M[i].tolist())
            return
        MM=np.stack([s.at(max(0,t)) for t in tbs])
        for i,o in enumerate(s.ob): keyM(o,F,MM[:,i],np.ones(len(F)))
# ---------- characters
class Clips:
    def __init__(s): s.z=np.load(DATA+'clips.npz'); s.names=[str(x) for x in s.z['names']]
CL=None
def armrest(arm):
    W=np.array(arm.matrix_world); rl={}
    for b in arm.data.bones: rl[b.name]=np.array(b.matrix_local)
    return W,rl
def char(lib,clip,F,off=None,yaw=0,dust=.45,weapon='m4',hide=()):
    """clip arrays index 0 = frame 1. F: list of frames to key"""
    global CL
    CL=CL or Clips(); src=LIB[lib]; arm0=next(o for o in src if o.type=='ARMATURE'); arm=arm0.copy(); arm.data=arm0.data; link(arm); arm.matrix_basis=arm0.matrix_basis.copy(); ms=[]
    for o in src:
        if o.type!='MESH' or '_x_' in o.name: continue
        if any(h in o.name for h in hide): continue
        q=o.copy(); link(q); q.parent=arm; q.matrix_parent_inverse=o.matrix_parent_inverse.copy(); q.matrix_basis=o.matrix_basis.copy()
        for m in q.modifiers:
            if m.type=='ARMATURE': m.object=arm
        for sl in q.material_slots: dustify(sl.material,dust)
        ms.append(q)
    B=CL.z[clip+'_B']; n=len(B); ix=np.clip(np.array(F)-1,0,n-1); G=np.zeros((len(F),B.shape[1],4,4)); G[:,:,:3]=B[ix]; G[:,:,3,3]=1
    T=np.eye(4)
    if off is not None: T[:3,3]=off
    G=T@G; sc=np.linalg.norm(np.array(arm0.matrix_basis)[:3,0]); G[:,:,:3,:3]*=sc; W=np.array(arm0.matrix_basis); L=np.linalg.inv(W)@G; ni={n:i for i,n in enumerate(CL.names)}
    for pb in arm.pose.bones:
        i=ni[pb.name]; r=np.array(pb.bone.matrix_local)
        if pb.parent: p=ni[pb.parent.name]; pr=np.array(pb.parent.bone.matrix_local); loc=np.linalg.inv(L[:,p])@L[:,i]; basis=np.linalg.inv(np.linalg.inv(pr)@r)@loc
        else: basis=np.linalg.inv(r)@L[:,i]
        pb.rotation_mode='QUATERNION'; q=m2q(basis[:,:3,:3]/np.linalg.norm(basis[:,:3,0],axis=1)[:,None,None]); path=f'pose.bones["{pb.name}"].'
        curves(arm,F,[(path+'location',k,basis[:,k,3]) for k in range(3)]+[(path+'rotation_quaternion',k,q[:,k]) for k in range(4)])
    WM=T@CL.z[clip+'_W'][ix]; w=None
    if weapon=='m4': w=joined('m4',('m4_bullet',)); w=link(w.copy()); keyM(w,F,WM,np.ones(len(F)))
    if weapon=='m40': w=joined('m40'); w=link(w.copy()); K=np.eye(4); K[1,3]=-.186; K[2,3]=.008; keyM(w,F,WM@K,np.ones(len(F)))
    return arm,ms,w,WM,T@CL.z[clip+'_X'][ix]
JO={}
def joined(n,skip=()):
    if n in JO: return JO[n]
    vs=[];fs=[];mi=[];mats=[];uv=[];k=0
    src=[o for o in LIB[n] if o.type=='MESH' and not any(o.name.startswith(s) for s in skip)]
    cp=[]
    for o in src: q=o.copy(); q.data=o.data.copy(); link(q); cp.append(q)
    with bpy.context.temp_override(active_object=cp[0],selected_editable_objects=cp,selected_objects=cp,object=cp[0]): bpy.ops.object.join()
    o=cp[0]; bpy.context.scene.collection.objects.unlink(o); JO[n]=o
    for s in o.material_slots: dustify(s.material,.28)
    return o
def static(n,loc,rz=0,s=1,tilt=(0,0),dust=.5):
    L=[]
    for o in LIB[n]:
        if o.type!='MESH': continue
        q=o.copy(); link(q); q.matrix_world=Matrix.Translation(loc)@Euler3(tilt[0],tilt[1],rz)@Matrix.Scale(s,4)@o.matrix_basis; L.append(q)
        for sl in q.material_slots: dustify(sl.material,dust)
    return L
def Euler3(x,y,z): return Matrix.Rotation(math.radians(z),4,'Z')@Matrix.Rotation(math.radians(y),4,'Y')@Matrix.Rotation(math.radians(x),4,'X')
# ---------- volumes
VOL=[]
def volume(seq,M,idx,dens,col=(.5,.45,.4),em=0,emcol=None,aniso=.35,name='vol',absorb=None):
    """seq folder; idx(frame)->file index or None; M(frame)->4x4"""
    fs=sorted(glob.glob(A+seq+'/*.vdb')); print('NO VDB',seq) if not fs else None
    if not fs: return None
    v=bpy.data.volumes.new(name); o=link(bpy.data.objects.new(name,v)); m,t=nt(name); t.nodes.clear(); ou=N(t,'ShaderNodeOutputMaterial'); p=N(t,'ShaderNodeVolumePrincipled'); t.links.new(p.outputs[0],ou.inputs['Volume']); p.inputs['Density'].default_value=dens; p.inputs['Color'].default_value=(*col,1); p.inputs['Anisotropy'].default_value=aniso
    if em:
        a=N(t,'ShaderNodeAttribute',_attribute_name='flames'); r=N(t,'ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.0; e[0].color=(0,0,0,1); e[1].position=1; e[1].color=(1,.62,.26,1)
        for pos,c in((.12,(.02,.002,0,1)),(.35,(.55,.075,.008,1)),(.65,(1,.27,.045,1))): q=e.new(pos); q.color=c
        t.links.new(a.outputs['Fac'],r.inputs[0]); t.links.new(r.outputs[0],p.inputs['Emission Color']); t.links.new(mth(t,'MULTIPLY',mth(t,'POWER',a.outputs['Fac'],1.4),em),p.inputs['Emission Strength'])
    v.materials.append(m); v.render.space='WORLD'; VOL.append((o,fs,M,idx)); return o
def upd(f):
    for o,fs,M,idx in VOL:
        k=idx(f); 
        if k is None or k<0 or k>=len(fs): o.hide_render=True; continue
        o.hide_render=False; o.data.filepath=fs[int(k)]; o.matrix_world=Matrix(np.asarray(M(f) if callable(M) else M,float).tolist())
def T(x,y,z,s=1,rz=0,pre=None): 
    m=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(rz),4,'Z')@Matrix.Scale(s,4); return np.array(m@pre if pre else m)
def expl(loc,size,f0,rate=1.6,dens=.9,em=55,rz=0,col=(.22,.19,.165),start=2,end=199,light=None):
    """EmberGen ground explosion; size = metres per 100 voxels"""
    s=size/100; volume('ground',T(loc[0],loc[1],loc[2]+160*s*.98,s,rz),lambda f:(start+(f-f0)*rate) if f>=f0 and start+(f-f0)*rate<end else None,dens*3.2/max(s*20,.3)*.35,col,em*.085/max(s*20,.3)*.35,name='expl')
    if light:
        l=bpy.data.lights.new('el','POINT'); l.color=(1,.5,.18); light=light*.16; l.shadow_soft_size=1.2*size/5; o=link(bpy.data.objects.new('el',l)); o.location=(loc[0],loc[1],loc[2]+size*.55); LG.append((l,lambda f,f0=f0:light*(0 if f<f0 else math.exp(-max(0,f-f0-3)/9.)*min(1,(f-f0+1)/2))))
LG=[]
def updl(f):
    for l,e in LG: l.energy=max(0,e(f)); 
def puff(loc,f0,size=1.,dens=1.,rate=1.6,rz=0,col=(.52,.43,.33)):
    s=.015*size; volume('puff',T(loc[0],loc[1],loc[2],s,rz,pre=Matrix.Translation((-88,-88,0))),lambda f:(f-f0)*rate if f>=f0 else None,dens*8/size,col,name='puff',aniso=.3)
def plume(loc,size=1,dens=1,rz=0,ph=0,rate=1.,em=3.):
    s=.16*size; volume('plume',T(loc[0],loc[1],loc[2],s,rz,pre=Matrix.Translation((-61,-64,0))),lambda f:min(119,abs(((f*rate+ph)%238)-119)),dens*.75/size,(.10,.09,.085),em/size,name='plume')
# ---------- debris
def shard(k,s=1.):
    r=np.random.default_rng(k); V=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)],float)*r.uniform(.35,1,(8,3))*[1,r.uniform(.3,.9),r.uniform(.15,.7)]; F=[[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]]
    # subdivide + noise for chips
    V=list(map(np.array,V)); NF=[]
    for a,b,c in F:
        m=[(V[a]+V[b])/2,(V[b]+V[c])/2,(V[a]+V[c])/2]; i=len(V)
        for q in m: V.append(q*(1+.10*(hash(tuple(np.round(q,4)))%97/97-.5)*2))
        NF+=[[a,i,i+2],[i,b,i+1],[i+2,i+1,c],[i,i+1,i+2]]
    return np.array(V)*s,np.array(NF)
def debris(n,origin,F,f0,vfun,mats,size=(.02,.12),fps=24.,g=9.81,seed=1,hot=False,floor=0.02,drag=0.):
    r=np.random.default_rng(seed); me=[]
    for k in range(10):
        V,Q=shard(seed*50+k); 
        for m in mats: o=meshobj('sh',V,Q,[m]); me.append(o.data)
    F=np.array(F,float)
    for i in range(n):
        v=vfun(r); p=np.array(origin(r) if callable(origin) else origin,float); s=size[0]*(size[1]/size[0])**(r.random()**1.8); t=(F-f0)/fps; tt=np.maximum(t,0)
        if drag: k=(1-np.exp(-drag*tt))/drag; P=p+np.outer(k,v)
        else: P=p+np.outer(tt,v)
        P[:,2]-=.5*g*tt**2; hit=P[:,2]<floor
        if hit.any():
            a=max(0,(v[2]+math.sqrt(max(0,v[2]**2+2*g*max(p[2]-floor,0))))/g); q=p+v*a; dt=np.maximum(tt-a,0); sl=np.minimum(dt,.35); b=q+np.outer(sl*(1-sl/.7)*.35,v*[1,1,0]); b[:,2]=floor+np.maximum(0,(.18*abs(v[2]-g*a))*dt-.5*g*dt**2); P[hit]=b[hit]
            spin=np.where(hit,a+np.minimum(dt,.3)*.5,tt)
        else: spin=tt
        ax=r.normal(size=3); ax/=np.linalg.norm(ax); w=r.uniform(-22,22); an=spin*w+r.uniform(0,6); o=link(bpy.data.objects.new('d',me[r.integers(len(me))])); o.rotation_mode='AXIS_ANGLE'
        S=np.where(t<0,0,s); curves(o,F,[('location',k,P[:,k]) for k in range(3)]+[('rotation_axis_angle',0,an)]+[('scale',k,S) for k in range(3)]); o.rotation_axis_angle=(0,*ax)
def tracer(p0,p1,f0,speed,F,r=.012,L=2.2,col=(1,.45,.12),st=140):
    d=np.array(p1,float)-p0; D=np.linalg.norm(d); d/=D; me=bpy.data.meshes.new('tr'); bm=__import__('bmesh').new(); __import__('bmesh').ops.create_cone(bm,segments=6,radius1=r,radius2=r*.3,depth=L); bm.to_mesh(me); me.materials.append(emat('tr',col,st)); o=link(bpy.data.objects.new('tr',me)); o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector(d).to_track_quat('Z','Y')
    F=np.array(F,float); s=(F-f0)/24*speed; P=np.array(p0)+np.outer(s,d); on=(s>=0)&(s<=D); keyT(o,F,np.where(on[:,None],P,[0,0,-50])); 
def flash(M,F,frames,size=1.,light=900,fwd=(0,-1,0)):
    """muzzle flash at weapon matrices M (muzzle local (0,-.45,.02))"""
    m,t=nt('flash'); t.nodes.clear(); ou=N(t,'ShaderNodeOutputMaterial'); vm=N(t,'ShaderNodeVolumePrincipled'); vm.inputs['Density'].default_value=0; c=N(t,'ShaderNodeTexCoord'); 
    # object coords: x forward 0..1, radius
    s=N(t,'ShaderNodeSeparateXYZ'); t.links.new(c.outputs['Object'],s.inputs[0]); rr=mth(t,'SQRT',mth(t,'ADD',mth(t,'MULTIPLY',s.outputs[1],s.outputs[1]),mth(t,'MULTIPLY',s.outputs[2],s.outputs[2])))
    n=nz(t,c.outputs['Object'],4.5,4); w=mth(t,'ADD',mth(t,'MULTIPLY',s.outputs[0],.32),.05); body=mth(t,'SUBTRACT',1,mth(t,'DIVIDE',rr,w),clamp=True); fade=mth(t,'SUBTRACT',1,s.outputs[0],clamp=True); e=mth(t,'MULTIPLY',mth(t,'MULTIPLY',body,mth(t,'MULTIPLY',fade,fade)),ramp(t,n,.36,.62)); t.links.new(mth(t,'MULTIPLY',e,900.),vm.inputs['Emission Strength']); vm.inputs['Emission Color'].default_value=(1,.47,.14,1); t.links.new(vm.outputs[0],ou.inputs['Volume'])
    me=bpy.data.meshes.new('fl'); bm=__import__('bmesh').new(); __import__('bmesh').ops.create_cube(bm,size=1); bm.to_mesh(me); 
    for v in me.vertices: v.co.x=v.co.x+.5; v.co.y*=.8; v.co.z*=.8
    me.materials.append(m); l=bpy.data.lights.new('fl','POINT'); l.color=(1,.55,.22); l.shadow_soft_size=.05; lo=link(bpy.data.objects.new('fl',l)); o=link(bpy.data.objects.new('fl',me)); F=list(F); A_=[];LP=[]
    for i,f in enumerate(F):
        on=int(round(f)) in frames; W=np.array(M[i]); d=W[:3,:3]@np.array([0,-1,0]); p=W[:3,:3]@np.array([0,-.445,.021])+W[:3,3]; u=W[:3,2]; R=np.stack([d,np.cross(u,d),u],1); X=np.eye(4); X[:3,:3]=R*(size*.42 if on else 1e-4); X[:3,3]=p; A_.append(X); LP.append(p+d*.18*size)
    keyM(o,F,A_); keyT(lo,F,LP); LG.append((l,lambda f:light if int(round(f)) in frames else 0)); return o
def camera(F,P,L,lens,focus,fstop=2.8,roll=None,clip=.02):
    c=bpy.data.cameras.new('cam'); o=link(bpy.data.objects.new('cam',c)); bpy.context.scene.camera=o; c.sensor_width=36; c.clip_start=clip; c.clip_end=900; P=np.array(P,float);L=np.array(L,float); M=[]
    for i in range(len(F)):
        q=Vector(L[i]-P[i]).to_track_quat('-Z','Y').to_matrix()
        if roll is not None: q=q@Matrix.Rotation(math.radians(roll[i]),3,'Z')
        X=np.eye(4); X[:3,:3]=np.array(q); X[:3,3]=P[i]; M.append(X)
    keyM(o,F,M,np.ones(len(F))); lens=np.broadcast_to(lens,(len(F),)); focus=np.broadcast_to(focus,(len(F),)); curves(c,F,[('lens',0,lens),('dof.focus_distance',0,focus)]); c.dof.use_dof=True; c.dof.aperture_fstop=fstop; return o
def shake(F,amp,freq=1.4,seed=0):
    r=[]
    for f in F: t=f/24*freq; r.append([noise.noise((t,seed*7.1+k*3.3,.5))+.5*noise.noise((t*2.3,seed*7.1+k*3.3,9.5))+.22*noise.noise((t*6.1,seed*7.1+k*3.3,19.5)) for k in range(3)])
    a=np.array([amp(f) if callable(amp) else amp for f in F]); return np.array(r)*a[:,None]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
# ---------- environment
def ground():
    from mathutils import noise as nn
    def h(x,y):
        d=max(abs(x)-7.2,abs(y+35)-5.2) ; fl=min(1,max(0,d/2.5))
        z=.11*nn.fractal((x*.22,y*.22,0),1.,2.,5)+.035*nn.fractal((x*.9,y*.9,4),1.,2.,4)
        for cx,cy,r in CR: 
            q=math.hypot(x-cx,y-cy)/r
            if q<1.7: z+=r*.24*(-(1-min(q,1)**2)*1.0+ .42*math.exp(-((q-1.12)/.22)**2))
        return z*fl
    CR=[(3.6,-9,2.2),(-4.2,-14,1.7),(4.9,12.5,1.5),(-5.6,19.5,2.0),(1.2,-22,1.6),(-2.4,27,1.5),(6.2,-19,1.4)]
    def g(x0,x1,y0,y1,s,z=0):
        nx=int((x1-x0)/s)+1; ny=int((y1-y0)/s)+1; X=np.linspace(x0,x1,nx); Y=np.linspace(y0,y1,ny); V=np.array([[x,y,h(x,y)+z] for y in Y for x in X]); i=np.arange(nx*ny).reshape(ny,nx); Q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); return V,Q
    m,t=nt('ground'); v=N(t,'ShaderNodeNewGeometry').outputs['Position']; a=pbr(t,'asphalt_04',v,3.4); b=pbr(t,'dry_ground_rocks',v,2.6); c=pbr(t,'concrete_debris',v,2.4); d=pbr(t,'burned_ground_01',v,2.5)
    n=nz(t,v,.30,7); o=blendpbr(t,ramp(t,n,.43,.55),a,b); o=blendpbr(t,ramp(t,nz(t,v,.42,7),.53,.62),o,c); o=blendpbr(t,mth(t,'MULTIPLY',ramp(t,nz(t,v,.17,5),.57,.68),.8),o,d); du=nz(t,v,1.7,6); o['diff']=mixc(t,mth(t,'MULTIPLY',ramp(t,du,.38,.72),.55),o['diff'],(.30,.245,.18,1)); finish(t,o,.045,(.92,.87,.80),.25)
    V,Q=g(-9,9,-30,32,.09); link(meshobj('gr',V,Q,[m],smooth=True)); V,Q=g(-90,90,-110,100,.8,-.07); link(meshobj('gr2',V,Q,[m],smooth=True)); return h
def scatter(h,n=5200,near=None,seed=3):
    r=np.random.default_rng(seed); mt=[]; 
    for nm,tx,ti in(('r1','rough_concrete',(.9,.86,.8)),('r2','red_brick_plaster_patch_02',(.75,.6,.5)),('r3','dry_ground_rocks',(.9,.8,.7))):
        m,t=nt(nm); c=N(t,'ShaderNodeTexCoord'); oi=N(t,'ShaderNodeObjectInfo'); ad=N(t,'ShaderNodeVectorMath',_operation='ADD'); t.links.new(c.outputs['Object'],ad.inputs[0]); t.links.new(oi.outputs['Location'],ad.inputs[1]); o=pbr(t,tx,ad.outputs[0],6.); finish(t,o,.05,ti); mt.append(m)
    ms=[]
    for k in range(18): V,Q=shard(900+k); ms.append(meshobj('rk',V,Q,[mt[k%3]]).data)
    for i in range(n):
        x=r.uniform(-9,9); y=r.uniform(-30,31); e=abs(x)/9
        if noise.noise((x*.45,y*.45,2.))+e*.75<r.uniform(-.25,1.1): continue
        s=.016*(r.random()+.006)**-.55; 
        if abs(x)<4.5: s=min(s,.085)
        s=min(s,.33); o=bpy.data.objects.new('rk',ms[r.integers(18)]); link(o); o.location=(x,y,h(x,y)+s*.18); o.rotation_euler=r.uniform(0,6.3,3)*[.25,.25,1]; o.scale=(s,s,s)
def world(hdr,rot,strength=1.,sun=None):
    sc=bpy.context.scene; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; t=w.node_tree; b=t.nodes.get('Background') or t.nodes.new('ShaderNodeBackground'); e=N(t,'ShaderNodeTexEnvironment'); e.image=img(A+f'hdri/{hdr}.hdr'); c=N(t,'ShaderNodeTexCoord'); m=N(t,'ShaderNodeMapping'); m.inputs['Rotation'].default_value=(0,0,math.radians(rot)); t.links.new(c.outputs['Generated'],m.inputs[0]); t.links.new(m.outputs[0],e.inputs[0])
    # clamp the hdri sun, use an own sun lamp for a clean, controllable key light
    cl=N(t,'ShaderNodeVectorMath',_operation='MINIMUM'); cl.inputs[1].default_value=(6,6,6); t.links.new(e.outputs[0],cl.inputs[0]); t.links.new(cl.outputs[0],b.inputs[0]); lp=N(t,'ShaderNodeLightPath'); t.links.new(mth(t,'SUBTRACT',strength,mth(t,'MULTIPLY',lp.outputs['Is Camera Ray'],strength-.80)),b.inputs[1])
    w.cycles.sampling_method='AUTOMATIC'
    if sun: l=bpy.data.lights.new('sun','SUN'); l.energy=sun[0]; l.color=sun[1]; l.angle=math.radians(.9); o=link(bpy.data.objects.new('sun',l)); o.rotation_euler=Vector(sun[2]).to_track_quat('Z','Y').to_euler()
def setdress():
    static('t72wreck',(-5.9,-19.5,-.62),62,1,(0,0),.35)
    static('car3',(4.7,-13.2,.0),28,1,(0,3));static('car7',(-4.9,-7.2,0),104,1,(2,0));static('car1',(5.6,3.2,.0),78,1);static('car3',(-6.2,12.6,0),-70,1,(0,-3));static('car1',(3.7,-24,.0),-20,1)
    for i,(n,x,y,r,s) in enumerate([('heap1',-3.1,-1.6,20,.75),('heap2',6.9,-5.5,40,1.),('heap4',-7.3,1.2,10,1.1),('heap3',7.4,8.8,200,.9),('heap4',5.2,-26.9,80,1.2),('heap2',-6.6,-26.6,130,1.1),('heap1',2.9,.5,240,.6),('heap4',-7.6,22,0,1.1),('heap2',7.8,20,90,1),('heap3',-7.7,-13,30,.9)]): static(n,(x,y,-.06),r,s,dust=.35)
    m,t=nt('barrier'); v=N(t,'ShaderNodeTexCoord').outputs['Object']; a=pbr(t,'rough_concrete',v,1.3); b=pbr(t,'concrete_wall_008',v,1.6); o=blendpbr(t,ramp(t,nz(t,v,1.6),.42,.6),a,b); sp=N(t,'ShaderNodeSeparateXYZ'); t.links.new(v,sp.inputs[0]); dr=mth(t,'SUBTRACT',1,ramp(t,mth(t,'ADD',sp.outputs[2],mth(t,'MULTIPLY',nz(t,v,3.),.5)),.2,.75)); o['diff']=mixc(t,mth(t,'MULTIPLY',dr,.65),o['diff'],mixc(t,1.0,o['diff'],(.55,.45,.34,1),'MULTIPLY')); finish(t,o,.012,(.86,.83,.78)); BAR=m
    for x,y,r in((0,0,270),(-2.25,.18,264),(3.3,-3.0,245),(-4.1,8.2,280),(5.7,-9.4,200)): [setattr(sl,'link','OBJECT') or setattr(sl,'material',BAR) for q in static('jersey',(x,y,0),r,.93,dust=0) if 'rebar' not in q.name.lower() for sl in q.material_slots]
def base(hero=False,house=True,rocks=5200):
    M=geomats(); ruins(M); h=ground(); scatter(h,rocks); setdress(); return M,h
