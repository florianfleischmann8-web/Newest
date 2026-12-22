import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl import *; import shots,bl
from post import readexr
sc=reset(); shots.s8([13,14,15]); r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.samples=8; c.use_denoising=False; r.resolution_x=480; r.resolution_y=200; r.use_persistent_data=False
s=r.image_settings
try: s.media_type='MULTI_LAYER_IMAGE'
except Exception as e: print(e)
s.file_format='OPEN_EXR_MULTILAYER'; sc.view_layers[0].use_pass_mist=True; sc.world.mist_settings.depth=200
import OpenEXR
def go(n):
    r.filepath=f'/tmp/{n}.exr'; bpy.ops.render.render(write_still=True); 
    with OpenEXR.File(f'/tmp/{n}.exr',separate_channels=True) as x: ch=x.channels(); print('##',n,{k:(float(np.nanmean(v.pixels)),int(np.isnan(v.pixels).sum())) for k,v in ch.items()},flush=True)
sc.frame_set(14); upd(14); updl(14); cam=sc.camera; print('cam',cam.matrix_world, cam.data.lens, cam.data.dof.focus_distance); print('engine',r.engine,'film',r.film_transparent, 'objs',sum(not o.hide_render for o in sc.objects)); print('world',sc.world, [ (n.type) for n in sc.world.node_tree.nodes],[(l.from_node.type,l.to_node.type) for l in sc.world.node_tree.links])

dg=bpy.context.evaluated_depsgraph_get(); from collections import Counter
C=Counter(); o=cam.matrix_world.translation
for k in range(200):
    d=Vector(np.random.default_rng(k).normal(size=3)).normalized(); h=sc.ray_cast(dg,o+d*.03,d); C[(h[4].name if h[0] else None, round((h[1]-o).length,1) if h[0] else 0)]+=1
print(C.most_common(25))
big=[]
for q in sc.objects:
    if q.type=='MESH':
        p=[q.matrix_world@Vector(c) for c in q.bound_box]; lo=[min(x[i] for x in p) for i in range(3)]; hi=[max(x[i] for x in p) for i in range(3)]
        if max(hi[i]-lo[i] for i in range(3))>12: big.append((q.name,[round(x,1) for x in lo],[round(x,1) for x in hi]))
print(big[:40])
vl=sc.view_layers[0]; print('mist',vl.use_pass_mist,vl.name,[p for p in dir(vl) if 'pass' in p and 'use' in p][:30]); vl.use_pass_z=True; go('pass'); 
