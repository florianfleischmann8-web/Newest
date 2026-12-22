nproc; free -g | head -2; df -h ~ | tail -1; lscpu | grep "Model name"; python3 --version
mkdir -p ~/assets /tmp/pub; cd ~/assets
python3 -m venv /tmp/v && /tmp/v/bin/pip -q install bpy==5.3.1 numpy 2>&1 | tail -2; /tmp/v/bin/python -c "import bpy;print('bpy',bpy.app.version_string)"
[ -s paths.json.gz ] || curl -sSL -o paths.json.gz https://huggingface.co/datasets/allenai/objaverse/resolve/main/object-paths.json.gz
ls -la
cat > /tmp/dl.py <<'P'
import gzip,json,urllib.request,os
p=json.load(gzip.open('paths.json.gz')); print('objaverse',len(p))
W={'swat':'9e82fabf26194896b5ad4a364d864eab','fsb':'43a561e941704eefb1ab0614be4f0049','bullet_bh':'bf710b7533a74165bbdfdf703b18feec','m4_bobeer':'1b858701dd7142d9b82bbe3fd121a97b','m4_jey2':'993094eb038b4229820aba8645c42db3','m4_mw':'167dd49ffff14d41ab11b6417f128bf1','bullet_pb':'ee6feb04c7fd4800be9d8bcd21d42c74','m4_tori':'33107f38b23c45cc8103768c0e961cdf','milkit':'bf37b98b99534ed2b5eb4507f0564e1d'}
for k,u in W.items():
    if u not in p: print('MISSING',k); continue
    f=k+'.glb'
    if not os.path.exists(f):
        try: urllib.request.urlretrieve('https://huggingface.co/datasets/allenai/objaverse/resolve/main/'+p[u],f)
        except Exception as e: print('ERR',k,e); continue
    print('OK',k,os.path.getsize(f)//1024,'kB')
P
python3 /tmp/dl.py
[ -s mixamo_soldier.glb ] || curl -sSL -o mixamo_soldier.glb https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/models/gltf/Soldier.glb
cat > /tmp/meta.py <<'P'
# search annotations for tank/sniper/anim/etc
import gzip,json,re,urllib.request,concurrent.futures as cf,os
os.makedirs('meta',exist_ok=True)
def g(i):
    f=f'meta/000-{i:03d}.json.gz'
    if not os.path.exists(f):
        try: urllib.request.urlretrieve(f'https://huggingface.co/datasets/allenai/objaverse/resolve/main/metadata/000-{i:03d}.json.gz',f)
        except Exception as e: return f'ERR {i} {e}',[]
    out=[]
    for u,m in json.load(gzip.open(f)).items():
        n=m['name']; t=' '.join(x['name'] for x in m['tags'])
        for k,r in Q.items():
            if re.search(r,n,re.I) : out.append((k,m['likeCount'],u,n[:60],m['user']['username'],m['license'],m['faceCount'],m['animationCount'],t[:90]))
    return None,out
Q={'tank':r'\b(abrams|leopard ?2|t-?72|t-?80|t-?90|bradley|btr|bmp)','anim':r'\b(mocap|soldier|mixamo|rifle (run|walk)|throw|grenade throw)\b','sniper':r'\b(sniper|m24|barrett|svd|dragunov)\b','grenade':r'\b(grenade|m67)\b','building':r'\b(destroyed|ruined|ruins|damaged|abandoned|war).{0,20}(building|house|city|apartment|street)|\b(building|house).{0,12}(ruin|destroyed)','rubble':r'\b(rubble|debris|concrete barrier|jersey barrier|burn(t|ed) car|destroyed car|car wreck|wrecked)\b','heli':r'\b(black ?hawk|apache|mi-?24|hind)\b'}
from collections import defaultdict
D=defaultdict(list)
with cf.ThreadPoolExecutor(12) as ex:
    for e,o in ex.map(g,range(160)):
        if e: print(e)
        for x in o: D[x[0]].append(x[1:])
for k,L in D.items():
    L.sort(key=lambda x:-x[0]); print('##',k,len(L))
    for x in L[:45]: print(*x,sep=' | ')
    if k=='anim':
        print('-- animated'); 
        for x in [y for y in L if y[6]>0][:40]: print(*x,sep=' | ')
P
python3 /tmp/meta.py
for u in https://jangafx.com/software/embergen/download/free-vdb-animations https://live.jangafx.com/software/embergen/download/free-vdb-animations/; do echo "== $u"; curl -sSL -m 60 "$u" | grep -oE '(href|src)="[^"]+"' | grep -iE "vdb|zip|7z|drive|amazon|r2|cdn|download" | sort -u | head -40; done
cat > /tmp/insp.py <<'P'
import bpy,sys,os,math,glob
from mathutils import Vector
os.makedirs('/tmp/pub',exist_ok=True)
for f in sorted(glob.glob('*.glb')):
    n=f[:-4]
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f)
    except Exception as e: print('IMPORT FAIL',n,e); continue
    sc=bpy.context.scene; bpy.context.view_layer.update()
    ms=[o for o in sc.objects if o.type=='MESH' and len(o.data.polygons)>0 and not o.name.startswith('Icosphere')]
    if not ms: continue
    pts=[o.matrix_world@Vector(c) for o in ms for c in o.bound_box]
    lo=Vector([min(p[i] for p in pts) for i in range(3)]); hi=Vector([max(p[i] for p in pts) for i in range(3)]); c=(lo+hi)/2; r=(hi-lo).length/2
    print('=====',n,'size',[round(x,3) for x in hi-lo],'objs',len(ms),'polys',sum(len(o.data.polygons) for o in ms))
    for o in ms[:40]:
        p=[o.matrix_world@Vector(q) for q in o.bound_box]; print('  ',o.name[:40],len(o.data.polygons),[round(min(q[i] for q in p),3) for i in range(3)],[round(max(q[i] for q in p),3) for i in range(3)],[m.name for m in o.data.materials if m][:3])
    for a in sc.objects:
        if a.type=='ARMATURE': print('  ARM',a.name,len(a.data.bones),[b.name for b in a.data.bones][:75])
    print('  ACT',[(a.name,round(a.frame_range[1])) for a in bpy.data.actions][:40]); print('  IMG',[(i.name,tuple(i.size)) for i in bpy.data.images][:20])
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.9,1); w.node_tree.nodes['Background'].inputs[1].default_value=.6
    s=bpy.data.lights.new('s','SUN'); s.energy=4; so=bpy.data.objects.new('s',s); so.rotation_euler=(.8,.2,.6); sc.collection.objects.link(so)
    cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; cd.lens=60; cd.clip_start=r*.01; cd.clip_end=r*50
    sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.render.resolution_x=640; sc.render.resolution_y=640; sc.render.image_settings.file_format='JPEG'
    for k,d in enumerate([Vector((.6,-1,.25)),Vector((-1,.25,.2))]):
        co.location=c+d.normalized()*r*3.8; co.rotation_euler=(c-co.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'/tmp/pub/{n}_{k}.jpg'
        try: bpy.ops.render.render(write_still=True)
        except Exception as e: print('REND',e)
P
/tmp/v/bin/python /tmp/insp.py 2>&1 | grep -vE "^Fra:|^Saved|^ Time|^$|^[0-9:. ]+\| (INFO|WARN)"
