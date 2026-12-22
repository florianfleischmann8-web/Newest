import bpy,numpy as np,json
from mathutils import Matrix
def imp(n):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=n+'.glb'); bpy.context.view_layer.update()
    return [o for o in bpy.context.scene.objects if o.type=='ARMATURE']
def M(m): return np.array(m,dtype=np.float32)
for n in ['swat','fsb','an6','an3','ancrouch','anfly','anrig','mixamo']:
    arms=imp(n); arm=max(arms,key=lambda a:len(a.data.bones)); out={}
    out['names']=np.array([b.name for b in arm.data.bones]); out['parent']=np.array([b.parent.name if b.parent else '' for b in arm.data.bones])
    out['world']=M(arm.matrix_world); out['rest']=np.stack([M(arm.matrix_world@b.matrix_local) for b in arm.data.bones]); out['fps']=bpy.context.scene.render.fps
    acts=[a for a in bpy.data.actions]; sc=bpy.context.scene
    for a in acts:
        if arm.animation_data is None: arm.animation_data_create()
        for t in arm.animation_data.nla_tracks: t.mute=True
        arm.animation_data.action=a
        try: arm.animation_data.action_slot=[s for s in a.slots if s.target_id_type=='OBJECT'][0]
        except Exception as e: print('slot',e)
        F=int(a.frame_range[1]); L=[]
        for f in range(int(a.frame_range[0]),min(F,520)+1):
            sc.frame_set(f); L.append(np.stack([M(arm.matrix_world@p.matrix) for p in arm.pose.bones]))
        out['act_'+a.name.replace('|','_').replace(' ','_').replace('%','')]=np.stack(L)
    if n in('swat','fsb'):
        sc.frame_set(1); dg=bpy.context.evaluated_depsgraph_get(); info=[]
        for o in sc.objects:
            if o.type!='MESH': continue
            e=o.evaluated_get(dg); me=e.to_mesh(); v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)@M(o.matrix_world)[:3,:3].T+M(o.matrix_world)[:3,3]
            info.append((o.name,o.parent.name if o.parent else '',o.parent_type,o.parent_bone,[m.type for m in o.modifiers],len(v),[g.name for g in o.vertex_groups][:3],[m.name for m in o.data.materials]))
            out['v_'+o.name]=v[::max(1,len(v)//1500)]
        for i in info: print(n,*i)
        out['pose1']=np.stack([M(arm.matrix_world@p.matrix) for p in arm.pose.bones])
    np.savez_compressed(f'/tmp/pub/{n}.npz',**out); print(n,{k:v.shape for k,v in out.items() if hasattr(v,'shape') and not k.startswith('v_')})
# m4 parts
imp('m4'); 
d={o.name:np.array([o.matrix_world@v.co for v in o.data.vertices],np.float32) for o in bpy.context.scene.objects if o.type=='MESH' and len(o.data.polygons)>0}
np.savez_compressed('/tmp/pub/m4.npz',**{k.replace('/','_'):v[::max(1,len(v)//1500)] for k,v in d.items()})
