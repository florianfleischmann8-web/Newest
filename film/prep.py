import bpy,math,os
import numpy as np
from mathutils import Matrix,Vector
A=os.path.expanduser('~/assets/')
bpy.ops.wm.read_factory_settings(use_empty=True)
def imp(n):
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=A+n+'.glb'); bpy.context.view_layer.update()
    new=[o for o in bpy.data.objects if o not in before]; c=bpy.data.collections.new(n)
    return c,new
def bb(obs):
    p=np.array([o.matrix_world@Vector(c) for o in obs for c in o.bound_box]); return p.min(0),p.max(0)
def bake(o,M=Matrix()):
    if o.data.users>1: o.data=o.data.copy()
    o.data.transform(M@o.matrix_world); o.parent=None; o.matrix_world=Matrix()
def decim(o,n):
    k=len(o.data.polygons)
    if k>n:
        m=o.modifiers.new('d','DECIMATE'); m.ratio=n/k; dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
def finish(c,keep,drop):
    for o in keep:
        for cc in list(o.users_collection): cc.objects.unlink(o)
        c.objects.link(o)
    for o in drop:
        if o not in keep: bpy.data.objects.remove(o,do_unlink=True)
    c.use_fake_user=True
def static(n,size,axis='len',tris=None,rot=0,sink=0,join=True,mats=None):
    c,new=imp(n); ms=[o for o in new if o.type=='MESH' and len(o.data.polygons)>0 and not o.name.startswith('Icosphere')]
    for o in ms: bake(o)
    bpy.context.view_layer.update()
    if tris:
        tot=sum(len(o.data.polygons) for o in ms)
        for o in ms: decim(o,max(200,int(tris*len(o.data.polygons)/tot)))
    P=np.concatenate([np.array([v.co for v in o.data.vertices][::max(1,len(o.data.vertices)//4000)]) for o in ms]); yaw=0
    if axis=='pca':
        q=P[:,:2]-P[:,:2].mean(0); u,s,vt=np.linalg.svd(q,full_matrices=False); yaw=-math.atan2(vt[0,1],vt[0,0])
    M=Matrix.Rotation(yaw+math.radians(rot),4,'Z')
    for o in ms: o.data.transform(M)
    bpy.context.view_layer.update(); P=np.concatenate([np.array([v.co for v in o.data.vertices][::max(1,len(o.data.vertices)//4000)]) for o in ms]); lo,hi=P.min(0),P.max(0); s=size/(hi-lo)[:2].max()
    T=Matrix.Scale(s,4)@Matrix.Translation(-Vector(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,np.percentile(P[:,2],.5))))
    for o in ms: o.data.transform(Matrix.Translation((0,0,-sink))@T); o.name=n+'_'+o.name[:24]
    finish(c,ms,new); print(n,len(ms),sum(len(o.data.polygons) for o in ms),'size',np.round((hi-lo)*s,2)); return ms
for k in('car1','car3','car7'): static(k,4.4,'pca',260000)
static('heap1',2.6,'len',160000);static('heap2',4.2,'len',160000);static('heap3',5.0,'len');static('heap4',5.0,'len',200000)
static('t72wreck',9.5,'pca',400000);static('jersey',2.0);static('abrams1',9.77);static('barriers',9)
h=static('hind',19.3)
# characters: keep armature + skinned meshes; rename
for n in('swat','fsb'):
    c,new=imp(n); arm=max([o for o in new if o.type=='ARMATURE'],key=lambda a:len(a.data.bones)); arm.name=n+'_arm'
    arm.animation_data_clear(); sk=[o for o in new if o.type=='MESH' and any(m.type=='ARMATURE' for m in o.modifiers)]
    extra=[]
    for o in new:
        if o.type=='MESH' and o not in sk and not o.name.startswith('Icosphere'):
            q=o; bone=None
            while q: 
                if q.parent_type=='BONE': bone=q.parent_bone; break
                q=q.parent
            extra.append((o,bone))
    print(n,'extra',[(o.name,b,o.data.materials[0].name) for o,b in extra])
    W=arm.matrix_world.copy(); print(n,'armworld',[list(r) for r in W])
    keep=[arm]+sk
    for o in sk: 
        w=o.matrix_world.copy(); o.parent=arm; o.matrix_world=w; o.name=n+'_'+o.name
    # rigid extras: store in bone space (pouches, patches, gun) at current pose
    for o,b in extra:
        o.name=f'{n}_x_{b}_{o.name}'; 
        if b: 
            pb=arm.pose.bones[b]; w=o.matrix_world.copy(); d=(arm.matrix_world@pb.matrix).inverted()@w; o.data=o.data.copy(); o.data.transform(d); o.parent=None; o.matrix_world=Matrix(); keep.append(o)
    arm.parent=None; arm.matrix_world=W
    finish(c,keep,new)
# m4 as parts, muzzle -y, up z, metres
c,new=imp('m4'); ms=[o for o in new if o.type=='MESH' and len(o.data.polygons)>0 and not o.name.startswith('Icosphere')]
for o in ms: bake(o); o.modifiers.clear(); o.name='m4_'+o.name.split('_')[0].replace(' ','')
finish(c,ms,new); print('m4',[o.name for o in ms])
# m40: align long axis to -y
c,new=imp('m40'); ms=[o for o in new if o.type=='MESH' and len(o.data.polygons)>0 and not o.name.startswith('Icosphere')]
for o in ms: bake(o)
P=np.concatenate([np.array([v.co for v in o.data.vertices]) for o in ms]); ce=P.mean(0); u,s,vt=np.linalg.svd(P-ce,full_matrices=False); f=vt[0]; q=(P-ce)@f
# thin end = muzzle: compare spread at both ends
e0=(P[q<np.percentile(q,3)]).std(0).sum(); e1=(P[q>np.percentile(q,97)]).std(0).sum()
if e0<e1: f=-f
up=np.array([0,0,1.])-f*f[2]; up/=np.linalg.norm(up); r=np.cross(f,up); R=np.stack([-r,-f,up]); # x=left? rows map world->local
if np.linalg.det(R)<0: R[0]*=-1
L=q.max()-q.min(); M=Matrix.Scale(1.12/L,4)@Matrix(np.vstack([np.hstack([R,-(R@ce)[:,None]]),[0,0,0,1]]).tolist())
for o in ms: o.data.transform(M); o.name='m40_'+o.name[-10:]
finish(c,ms,new); print('m40 L',L,bb(ms))
# m67: metres, body centre at origin
c,new=imp('m67'); ms=[o for o in new if o.type=='MESH' and len(o.data.polygons)>0 and not o.name.startswith('Icosphere')]
for o in ms: bake(o); o.data.transform(Matrix.Scale(.0635/1.65,4)@Matrix.Translation((0,0,-.84))); o.name='m67'
finish(c,ms,new); print('m67',bb(ms))
# cartridge: split standing round: case / projectile (axis z), lying one dropped
c,new=imp('bullet'); ms=[o for o in new if o.type=='MESH' and len(o.data.polygons)>0]; keep=[]
for o in ms:
    bake(o); P=np.array([v.co for v in o.data.vertices]); lo,hi=P.min(0),P.max(0)
    ctr=(lo+hi)/2; stand=abs(ctr[0])<14 and abs(ctr[1])<14 and hi[0]-lo[0]<100
    kind='proj' if stand and hi[2]>232 or (stand and lo[2]>140) else 'case' if stand else None
    if kind: o.data.transform(Matrix.Scale(.0574/584.7,4)@Matrix.Translation((0,0,228))); decim(o,40000); o.name=kind+'_'+o.name; keep.append(o); print(o.name,np.round(lo),np.round(hi),o.data.materials[0].name)
finish(c,keep,new)
for i in bpy.data.images:
    if i.size[0]>0 and not i.packed_file: i.pack()
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=A+'lib.blend',compress=False)
print('saved',os.path.getsize(A+'lib.blend')//10**6,'MB')
