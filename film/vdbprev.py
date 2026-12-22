import bpy,sys,glob,os
from mathutils import Vector
n=sys.argv[1]; fs=sorted(glob.glob(n+'/*.vdb')); print(len(fs))
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
    return sc
idx=[int(len(fs)*k) for k in (.02,.06,.12,.22,.4,.7)]
big=None
for i,k in enumerate(idx):
    sc=setup(); v=bpy.data.volumes.new('v'); v.filepath=os.path.abspath(fs[k]); o=bpy.data.objects.new('v',v); sc.collection.objects.link(o); v.grids.load(); print(os.path.basename(fs[k]),[(g.name,g.data_type) for g in v.grids])
    bpy.context.view_layer.update(); bb=[o.matrix_world@Vector(c) for c in o.bound_box]; lo=Vector([min(b[j] for b in bb) for j in range(3)]); hi=Vector([max(b[j] for b in bb) for j in range(3)]); print('  bbox',[round(x,2) for x in lo],[round(x,2) for x in hi])
    if big is None:
        vv=bpy.data.volumes.new('w'); vv.filepath=os.path.abspath(fs[idx[-2]]); oo=bpy.data.objects.new('w',vv); sc.collection.objects.link(oo); vv.grids.load(); bpy.context.view_layer.update(); b2=[Vector(c) for c in oo.bound_box]; l2=Vector([min(b[j] for b in b2) for j in range(3)]); h2=Vector([max(b[j] for b in b2) for j in range(3)]); big=((l2+h2)/2,(h2-l2).length/2); bpy.data.objects.remove(oo); print('  big',big)
    names=[g.name for g in v.grids]
    m=bpy.data.materials.new('m'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); ou=t.nodes.new('ShaderNodeOutputMaterial'); p=t.nodes.new('ShaderNodeVolumePrincipled'); t.links.new(p.outputs[0],ou.inputs['Volume'])
    r=big[1]; p.inputs['Density'].default_value=60/r; p.inputs['Color'].default_value=(.25,.22,.2,1)
    for c in ('flames','flame','temperature','heat','fuel'):
        if c in names:
            a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name=c; mm=t.nodes.new('ShaderNodeMath'); mm.operation='MULTIPLY'; mm.inputs[1].default_value=120/r; t.links.new(a.outputs['Fac'],mm.inputs[0]); t.links.new(mm.outputs[0],p.inputs['Emission Strength']); p.inputs['Emission Color'].default_value=(1,.35,.08,1); break
    v.materials.append(m)
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes.get('Background'); b.inputs[0].default_value=(.5,.6,.8,1); b.inputs[1].default_value=.7
    s=bpy.data.lights.new('s','SUN'); s.energy=5; so=bpy.data.objects.new('s',s); so.rotation_euler=(.9,0,.8); sc.collection.objects.link(so)
    cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; cd.clip_start=r*.01; cd.clip_end=r*50
    co.location=big[0]+Vector((.3,-1,.12)).normalized()*r*3.4; co.rotation_euler=(big[0]-co.location).to_track_quat('-Z','Y').to_euler()
    sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.cycles.volume_max_steps=256; sc.render.resolution_x=480; sc.render.resolution_y=400; sc.render.image_settings.file_format='JPEG'; sc.render.filepath=f'/tmp/pub/{n}_{i}.jpg'; bpy.ops.render.render(write_still=True)
