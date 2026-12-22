import bpy,sys,os,glob
from mathutils import Vector
for f in sorted(glob.glob('*.glb')):
    n=f[:-4]
    try: bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f)
    except Exception as e: print('IMPORT FAIL',n,str(e)[:300]); continue
    sc=bpy.context.scene; bpy.context.view_layer.update()
    ms=[o for o in sc.objects if o.type=='MESH' and len(o.data.polygons)>0 and not o.name.startswith('Icosphere')]
    if not ms: print('empty',n); continue
    pts=[o.matrix_world@Vector(c) for o in ms for c in o.bound_box]
    lo=Vector([min(p[i] for p in pts) for i in range(3)]); hi=Vector([max(p[i] for p in pts) for i in range(3)]); c=(lo+hi)/2; r=(hi-lo).length/2
    print('=====',n,'size',[round(x,3) for x in hi-lo],'lo',[round(x,3) for x in lo],'objs',len(ms),'polys',sum(len(o.data.polygons) for o in ms))
    for o in ms[:45]:
        p=[o.matrix_world@Vector(q) for q in o.bound_box]; print('  ',o.name[:34],len(o.data.polygons),*[f"{min(q[i] for q in p):.3f}:{max(q[i] for q in p):.3f}" for i in range(3)],[m.name[:20] for m in o.data.materials if m][:3])
    for a in sc.objects:
        if a.type=='ARMATURE': print('  ARM',a.name,len(a.data.bones),' '.join(b.name for b in list(a.data.bones)[:80]))
    if bpy.data.actions: print('  ACT',[(a.name[:30],round(a.frame_range[1])) for a in bpy.data.actions][:40])
    print('  IMG',[(i.name[:24],i.size[0]) for i in bpy.data.images][:14])
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value=(.75,.8,.9,1); b.inputs[1].default_value=.6
    if not any(l.to_node.type=='OUTPUT_WORLD' for l in w.node_tree.links):
        ou=next((x for x in w.node_tree.nodes if x.type=='OUTPUT_WORLD'),None) or w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(b.outputs[0],ou.inputs[0])
    s=bpy.data.lights.new('s','SUN'); s.energy=4; so=bpy.data.objects.new('s',s); so.rotation_euler=(.8,.2,.6); sc.collection.objects.link(so)
    cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; cd.lens=62; cd.clip_start=r*.01; cd.clip_end=r*50
    sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.cycles.use_denoising=True; sc.render.resolution_x=480; sc.render.resolution_y=480; sc.render.image_settings.file_format='JPEG'
    for k,d in enumerate([Vector((.6,-1,.25)),Vector((-1,.25,.2))]):
        co.location=c+d.normalized()*r*3.8; co.rotation_euler=(c-co.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'/tmp/pub/{n}_{k}.jpg'
        try: bpy.ops.render.render(write_still=True)
        except Exception as e: print('REND',e)
