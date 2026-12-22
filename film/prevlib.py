import bpy,os
from mathutils import Vector
A=os.path.expanduser('~/assets/')
def shot(cols,name,d,look=None,r=None,lens=60):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
    with bpy.data.libraries.load(A+'lib.blend') as (a,b): b.collections=[c for c in cols]
    for c in b.collections: sc.collection.children.link(c)
    bpy.context.view_layer.update()
    ms=[o for o in sc.objects if o.type=='MESH']; p=[o.matrix_world@Vector(c) for o in ms for c in o.bound_box]; lo=Vector([min(q[i] for q in p) for i in range(3)]); hi=Vector([max(q[i] for q in p) for i in range(3)]); c=(lo+hi)/2; R=r or (hi-lo).length/2
    print(name,[round(x,3) for x in lo],[round(x,3) for x in hi])
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.7,.8,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7
    s=bpy.data.lights.new('s','SUN'); s.energy=4; so=bpy.data.objects.new('s',s); so.rotation_euler=(.8,.2,.6); sc.collection.objects.link(so)
    cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; cd.lens=lens; cd.clip_start=R*.01; cd.clip_end=R*60
    c=look and Vector(look) or c; co.location=c+Vector(d).normalized()*R*3.7; co.rotation_euler=(c-co.location).to_track_quat('-Z','Y').to_euler()
    sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.render.resolution_x=sc.render.resolution_y=520; sc.render.image_settings.file_format='JPEG'; sc.render.filepath=f'/tmp/pub/{name}.jpg'; bpy.ops.render.render(write_still=True)
for n in('car1','car3','car7','heap4','t72wreck','abrams1','hind','m40','m67','bullet'): shot([n],n,(.8,-1,.35))
shot(['m4'],'m4r',(-1,-.25,.15)); shot(['m4'],'m4l',(1,-.3,.2)); shot(['swat'],'swat',(.3,-1,.1))
