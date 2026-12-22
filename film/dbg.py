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
go('full')
vs=[o for o in sc.objects if o.type=='VOLUME']; 
for o in vs: o.hide_render=True
go('novol')
for o in sc.objects:
    if o.name.startswith('fl') : o.hide_render=True
go('noflash'); cam.data.dof.use_dof=False; go('nodof'); r.use_motion_blur=False; go('nomb')
for o in list(sc.objects):
    if o.type=='MESH': o.hide_render=True
go('nomesh'); print(img(A+'hdri/kloppenheim_06_puresky.hdr').size[:])
