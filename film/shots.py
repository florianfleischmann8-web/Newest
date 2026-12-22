from bl import *
import bl
SUN=np.array([-.46,-.70,.56]); SUNC=(1,.80,.58)
WIN=np.array([-1.62,-30.5,8.0]) # sniper window
SH=dict(s1=108,s2=80,s3=48,s4=96,s5=60,s5b=64,s6=72,s7=60,s8=84,s9=60,s10=48,s11=156,s12=96)
ORD=['s1','s2','s3','s4','s5','s5b','s6','s7','s8','s9','s10','s11','s12']
def env(F,tb=None,rocks=5200,sky=1.55,sun=6.0,hrng=None):
    M,h=base(rocks=rocks); H=House(M); H.key(F,[tb(f) for f in F] if tb else [-1]*len(F)); world('kloppenheim_06_puresky',ROT,sky,(sun,SUNC,SUN)); return h,H
ROT=83
def bgsmoke(k=1.):
    plume((-13,-52,0),1.15,1.0*k,20,0,.5); plume((19,-62,0),1.5,1.0*k,-10,60,.45); plume((9.5,-31,0),.42,.8*k,30,30,.6)
def house_dust(f0,rate=1.,start=0,k=1.):
    s=.16; X=np.eye(4); 
    # sim grid (x,z,y) voxel -> sim metres -> blender: X=-x, Y=z, Z=y
    O=np.array([-20.8,0,-14.]); A_=np.eye(4); A_[:3,:3]=np.diag([s,s,s]); A_[:3,3]=[-(O[0]+(260-.5)*s),O[2]+s/2,s/2]; A_[:3,3]+=HOFF
    A_=np.array(A_); volume('dust',A_,lambda f:start+(f-f0)*rate if f>=f0 else None,.40*k,(.60,.51,.41),name='hdust',aniso=.3)
def tank(F,P,yaw=90,rec=None,dust=.35):
    """abrams1: gun towards -x ; yaw 90 -> -y"""
    O=[]
    for o in LIB['abrams1']:
        if o.type!='MESH': continue
        q=link(o.copy()); O.append(q)
        for sl in q.material_slots: dustify(sl.material,dust)
        MM=[]
        for i,f in enumerate(F): r=rec[i] if rec is not None else (0,0); j=noise.noise((f*.23,1,1))*.35; MM.append(np.array(Matrix.Translation(P[i])@Matrix.Rotation(math.radians(yaw),4,'Z')@Matrix.Translation((r[0],0,0))@Matrix.Rotation(math.radians(r[1]+j),4,'Y')@o.matrix_basis))
        keyM(q,F,MM)
    return O
def heli(F,P,yaw,pitch=6,bank=0):
    c=None
    rot=[o for o in LIB['hind'] if 'rotor' in o.name and 'tail' not in o.name]; sh=[o for o in rot if 'rotorshaft' in o.name][0]; b=np.array([v.co for v in sh.data.vertices]); c=(b.min(0)+b.max(0))/2
    for o in LIB['hind']:
        if o.type!='MESH': continue
        q=link(o.copy()); MM=[]
        for i,f in enumerate(F):
            W=Matrix.Translation(P[i])@Matrix.Rotation(math.radians(yaw),4,'Z')@Matrix.Rotation(math.radians(pitch),4,'X')@Matrix.Rotation(math.radians(bank),4,'Y')
            if o in rot and 'shaft' not in o.name: W=W@Matrix.Translation(c)@Matrix.Rotation(f*1.05,4,'Z')@Matrix.Translation(-Vector(c))
            MM.append(np.array(W))
        keyM(q,F,MM)
def hero_m4(F,WM,shots,slow):
    WF=full('s4_h')
    """separate bolt + ejected cases for the hero rifle"""
    parts=[o for o in LIB['m4'] if o.type=='MESH']; one=np.ones(len(F)); bolt=np.zeros(len(F)); 
    def tau(f): # ms since last shot
        s=[q for q in shots if q<=f]; return (f-s[-1])/24*1000*slow(s[-1]) if s else 1e9
    for i,f in enumerate(F): t=tau(f); bolt[i]=.078*(np.sin(np.pi*np.clip(t/78,0,1))**.8 if t<78 else 0)
    for o in parts:
        n=o.name
        if n.startswith('m4_bulletcaseing') or n.startswith('m4_bullet'): continue
        q=link(o.copy()); q.data=o.data
        for sl in q.material_slots: dustify(sl.material,.25)
        K=np.tile(np.eye(4),(len(F),1,1))
        if n.startswith('m4_bolt') and not n.startswith('m4_boltcatch'): K[:,1,3]=bolt
        if n.startswith('m4_trigger'): K[:,1,3]=[.004*(tau(f)<90) for f in F]
        if n.startswith('m4_ejectionportcover'): # swung open
            v=np.array([w.co for w in o.data.vertices]); lo,hi=v.min(0),v.max(0); hinge=np.array([hi[0],0,lo[2]]); R=np.array(Matrix.Translation(hinge)@Matrix.Rotation(math.radians(-118),4,'Y')@Matrix.Translation(-Vector(hinge))); K=np.tile(R,(len(F),1,1))
        keyM(q,F,WM@K,one)
    case=[o for o in LIB['bullet'] if o.name.startswith('case')]; proj=[o for o in LIB['bullet'] if o.name.startswith('proj')]
    for o in case+proj:
        for sl in o.material_slots: brass(sl.material,o.name.startswith('proj'))
    port=np.array([-.020,-.045,.021]); rg=np.random.default_rng(4)
    B0=np.array(Matrix.Rotation(math.radians(90),4,'X')) # cartridge z-> -y
    # chambering round visible behind the bolt
    for o in case+proj:
        q=link(o.copy()); K=np.tile(np.eye(4),(len(F),1,1))
        for i,f in enumerate(F):
            t=tau(f); a=np.clip((t-40)/38,0,1); on=38<t<82; X=np.eye(4); X[:3,3]=[0,-.012-.05*a,.004+.017*a]; K[i]=X@B0
            if not on: K[i,:3,:3]*=1e-4
        keyM(q,F,WM@K)
    for s in shots:
        W=WF[s-1]; v=W[:3,:3]@np.array([-2.7+rg.uniform(-.3,.3),.75,1.35+rg.uniform(-.2,.3)]); w=rg.uniform(18,30); ax_=np.array([.25,.2,1.]); 
        for o in case:
            q=link(o.copy()); MM=[]
            for i,f in enumerate(F):
                t=((f-s)/24*slow(s))-.030; p0=WM[i][:3,:3]@(port+np.array([.012,.06*np.clip((t+.03)/.03,0,1)-.02,0]))+WM[i][:3,3]
                if f<s: M=np.eye(4)*1e-4; M[3,3]=1; M[:3,3]=p0
                else:
                    tt=max(0,t); p=p0*(tt==0)+(tt>0)*(W[:3,:3]@(port+np.array([.0,.04,0]))+W[:3,3]+v*tt+np.array([0,0,-4.9])*tt**2); R=np.array(Matrix.Rotation(w*tt,3,Vector(ax_))); M=np.eye(4); M[:3,:3]=W[:3,:3]@R@B0[:3,:3]; M[:3,3]=p
                    if p[2]<.02: M[2,3]=.02
                MM.append(M)
            keyM(q,F,MM)
def brass(m,copper=False):
    if m.get('br'): return
    m['br']=1; p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); t=m.node_tree
    for k in('Base Color','Metallic','Roughness','Normal'):
        for l in list(p.inputs[k].links): t.links.remove(l)
    c=N(t,'ShaderNodeTexCoord'); n=nz(t,N_scale(t,c.outputs['Object'],(900,900,160)),1.,6); n2=nz(t,c.outputs['Object'],260.,5)
    a,b=((.62,.26,.13,1),(.42,.16,.08,1)) if copper else ((.80,.52,.20,1),(.52,.31,.11,1)); t.links.new(mixc(t,ramp(t,n2,.4,.65),a,b),p.inputs['Base Color']); p.inputs['Metallic'].default_value=1; t.links.new(mth(t,'ADD',.16,mth(t,'MULTIPLY',n,.26)),p.inputs['Roughness'])
    bm=N(t,'ShaderNodeBump',Strength=.35,Distance=.00006); t.links.new(n,bm.inputs['Height']); t.links.new(bm.outputs[0],p.inputs['Normal'])
def full(c,k='_W'):
    z=bl.CL or bl.Clips(); bl.CL=z; return z.z[c+k].astype(float)
def smooth(v,n):
    return np.convolve(np.pad(v,n//2,'edge'),np.ones(n)/n,'valid')
# ===================== shots: F = keyed frames
def s1(F):
    load(['swat','abrams1','hind','m4','car1','car3','car7','heap1','heap2','heap3','heap4','t72wreck','jersey']); h,H=env(F,rocks=4200)
    for i in range(6): char('swat',f's1_{i}',F)
    a=char('swat','s1_k',F); flash(a[3],F,{12,15,18,44,47,50,53,80,83},1.3)
    u=np.array(F); P=np.stack([np.full(len(F),4.6),8.5-u/24*2.3,np.full(len(F),.0)],1); tank(F,P)
    for k in range(9): puff((4.6+(-1.6 if k%2 else 1.6),12-k*1.25,.0),k*12-18,3.2,.35,.55,k*40)
    heli(F,np.stack([-7+u*.055,44-u*.62,15.5-u*.012],1),0,9,-7)
    bgsmoke(); expl((-5.4,-17,0),5.2,58,1.5,em=60,light=60000); expl((6.5,-27.5,0),4.2,18,1.5,em=60,rz=120,light=40000)
    for i,(a_,b,f0) in enumerate([((-1.6,-30,8),(2.4,20,.6),8),((-1.6,-30,8),(-3,14,.3),36),((-1.6,-30,8),(3,9,1.),70),((5,-26,2),(-5,9,1.4),26),((5,-26,2),(-2,20,2.),52),((-4.6,-3.9,1.15),(2,-30,5),45),((-4.6,-3.9,1.15),(3,-30,3),81)]): tracer(a_,b,f0,230,F)
    for x,y,f0 in((2.4,19.,14),(-3,13.6,42),(3,8.8,75),(-1.0,1.5,30),(1.2,-2,62)): puff((x,y,h(x,y)),f0,1.2)
    e=ss(0,108,u); PC=np.stack([-2.6+1.4*e,24.5-5.5*e,5.2-3.4*e],1)+shake(F,.05,1.1,1); L=np.stack([.3+.2*e,np.full(len(F),0.),2.4+1.6*e],1)+shake(F,.10,1.2,2); camera(F,PC,L,27,18,4)
def s2(F):
    load(['swat','abrams1','m4','car1','car3','car7','heap1','heap2','heap3','heap4','t72wreck','jersey']); h,H=env(F)
    c=char('swat','s2_h',F); char('swat','s2_a',F); b=char('swat','s2_b',F); flash(b[3],F,{8,11,14,40,43,46},1.2); char('swat','s2_f',F)
    u=np.array(F); tank(F,np.stack([np.full(len(F),4.9),37-u/24*2.6,np.zeros(len(F))],1)); 
    for k in range(6): puff((4.9+(-1.6 if k%2 else 1.6),35-k*1.6,0),k*12-10,3,.4,.6,k*33)
    expl((-5.1,19.0,0),4.6,33,1.7,em=70,light=90000)
    debris(170,(-5.1,19.2,.2),F,33,lambda r:np.array([r.normal(0,4.2),r.normal(-1.,4.2),r.uniform(3,15)]),[simple('dirt',(.12,.09,.065)),simple('dk',(.05,.045,.04))],(.012,.12),seed=2)
    plume((-15,52,0),1.2,1.,0,20,.5); plume((14,60,0),1.4,1.,0,70,.5)
    for i,(x,y,f0) in enumerate([(-.9,13.4,6),(-.7,12.5,9),(1.1,11.4,12),(.9,9.2,24),(-1.0,8.1,27),(.75,7.2,52),(.5,6.4,55),(-.8,5.6,58)]): puff((x,y,h(x,y)),f0,.95,1.2); tracer((-1.6,-30,8),(x,y,h(x,y)),f0-1.3,260,F); debris(14,(x,y,h(x,y)+.02),F,f0,lambda r:np.array([r.normal(0,.9),r.normal(0,.9),r.uniform(1.5,4.5)]),[simple('dirt',(.14,.11,.08))],(.004,.022),seed=40+i)
    Bz=full('s2_h','_B')[:,1,:3,3]; ix=np.clip(np.array(F)-1,0,79); hp=Bz[ix]; co=np.polyfit(np.arange(80),Bz[:,1],3); hy=np.polyval(co,np.array(F)-1.); e=ss(0,80,u)
    PC=np.stack([.85-1.0*e,hy-3.95+.35*e,.70+.40*e],1)+shake(F,lambda f:.028+.04*math.exp(-max(0,f-34)/7)*(f>=34),2.2,3); L=np.stack([.05-.0*e,hy,1.20+.14*e],1)+shake(F,lambda f:.036+.05*math.exp(-max(0,f-34)/7)*(f>=34),2.4,4); camera(F,PC,L,38,np.linalg.norm(PC-np.stack([hp[:,0],hp[:,1]-.2,np.full(len(F),1.3)],1),axis=1),2.0)
def s3(F):
    load(['swat','abrams1','m4','car1','car3','car7','heap1','heap2','heap3','heap4','t72wreck','jersey']); h,H=env(F)
    a=char('swat','s3_a',F); char('swat','s3_b',F); flash(a[3],F,{6,9,12,34,37},1.2); u=np.array(F); f0=18; q=np.maximum(0,u-f0); r=np.where(u>=f0,.42*np.exp(-q/7.)*(1-np.exp(-(q+.6)/.8)),0); pi=np.where(u>=f0,-1.9*np.exp(-q/8.)*np.sin(np.minimum(q,14)*.42+.35),0)
    tank(F,np.stack([np.full(len(F),4.6),np.full(len(F),3.6),np.zeros(len(F))],1),90,np.stack([r,pi],1))
    mz=np.array([4.6+.0,3.6-4.95,2.06]); s=.05*1.15; X=np.eye(4); X[:3,:3]=np.array([[0,1,0],[-1,0,0],[0,0,1]],float)*s; X[:3,3]=mz+X[:3,:3]@np.array([-.12*224,-64,-64]); volume('muzzle',X,lambda f:(f-f0)*1.8+1 if f>=f0 else None,2.6,(.42,.37,.32),30,name='mz')
    l=bpy.data.lights.new('mz','POINT'); l.color=(1,.56,.22); l.shadow_soft_size=.7; o=link(bpy.data.objects.new('mz',l)); o.location=mz+[0,-1.3,0]; LG.append((l,lambda f:0 if f<f0 else 52000*math.exp(-(f-f0)/1.5)))
    for k in range(10): puff((4.6+1.9*math.cos(k*1.3),-2.2+2.6*math.sin(k*1.9)*.8,.02),f0+k*.2,3.4+k%3*.6,.75,.9,k*37)
    debris(60,lambda r:np.array([4.6+r.normal(0,1.2),-1.6+r.normal(0,1.4),.05]),F,f0,lambda r:np.array([r.normal(0,2),r.normal(-1,2),r.uniform(1,4)]),[simple('dirt',(.13,.10,.07))],(.005,.04),seed=9)
    bgsmoke(); expl((-3.2,-25.,0),5.5,26,1.6,em=60,rz=70,light=50000); debris(60,(-3.2,-25,1),F,26,lambda r:np.array([r.normal(0,6),r.normal(0,6),r.uniform(4,16)]),[simple('dk',(.05,.045,.04))],(.04,.2),seed=3)
    tracer((-1.6,-30,8),(1.6,2.,1.),2,230,F); tracer(mz,(-3.2,-25,1.2),f0,420,F,.05,3.5,(1,.6,.25),200)
    e=ss(0,48,u); K=lambda f:.012+.20*math.exp(-max(0,f-f0)/6.)*(f>=f0); PC=np.stack([-1.9-.35*e,-4.3-.5*e,1.02+.05*e],1)+shake(F,K,3.5,5); L=np.stack([4.1+0*e,1.5-.3*e,1.62+0*e],1)+shake(F,lambda f:2.*K(f),3.7,6); camera(F,PC,L,29,8.2,3.5)
def cover_env(F,tb=None,**k):
    load(['swat','fsb','abrams1','m4','m40','m67','bullet','car1','car3','car7','heap1','heap2','heap3','heap4','t72wreck','jersey']); return env(F,tb,**k)
def s4(F):
    h,H=cover_env(F); sh=(10,14,18,46,72); a=char('swat','s4_h',F,weapon=None); slow=lambda s:1.0 if s<30 else .085; hero_m4(F,a[3],sh,slow); u=np.array(F); flash(a[3],F,{10,14,18,46,72} ,1.1,700); 
    char('swat','s3_a',F,off=(-3.6,.9,0)); bgsmoke()
    for i,f0 in enumerate((10,14,18)): tracer(full('s4_h')[0][:3,:3]@np.array([0,-.5,.02])+full('s4_h')[0][:3,3],(-3-.4*i,-19,1.3),f0,300,F)
    for i,(x,y,f0) in enumerate([(1.4,-1.8,4),(-1.7,-2.4,22),(.9,-3.2,27)]): puff((x,y,h(x,y)),f0,1.)
    for s in(46,72): # port smoke
        W=full('s4_h')[s-1]; p=W[:3,:3]@np.array([-.022,-.04,.02])+W[:3,3]; puff(p,s+3,.10,.5,.55,90,(.7,.68,.65))
    W0=full('s4_h')[0]; m=W0[:3,:3]@np.array([0,-.05,.02])+W0[:3,3]
    e=ss(0,40,u); PA=np.stack([-1.55+.25*e,-1.55+.1*e,1.42-.04*e],1)+shake(F,lambda f:.012+.02*(f in(10,11,14,15,18,19)),3,7); LA=np.tile(m+[.02,.12,.03],(len(F),1))+shake(F,.012,2.,8); fa=np.linalg.norm(PA-(m+[0,.2,.08]),axis=1)
    e=ss(40,96,u); W=np.array([w for w in a[3]]); t=np.einsum('nij,j->ni',W[:,:3,:3],np.array([-.01,.0,.012]))+W[:,:3,3]; WA=full('s4_h'); tm=(np.einsum('nij,j->ni',WA[:,:3,:3],np.array([-.01,.0,.012]))+WA[:,:3,3])[40:].mean(0); t=t*.35+tm*.65; PB=t+np.stack([-.42+.05*e,-.20+.12*e,.10-.02*e],1)+shake(F,.0012,1.,9); LB=t+shake(F,.001,1.,10); fb=np.linalg.norm(PB-t,axis=1)-.02; A2=u<=40
    camera(F,np.where(A2[:,None],PA,PB),np.where(A2[:,None],LA,LB),np.where(A2,46,58),np.where(A2,fa,fb),4.0,clip=.005)
    l=bpy.data.lights.new('kick','AREA'); l.energy=1.6; l.size=.5; l.color=(1,.86,.7); o=link(bpy.data.objects.new('kick',l)); o.location=(-.9,.1,1.75); o.rotation_euler=Vector((-.9,.25,.6)).to_track_quat('Z','Y').to_euler()
def s5(F):
    """bullet flight, slow motion"""
    h,H=cover_env(F,rocks=6500); char('swat','s4_h',F); char('fsb','s5_e',[1,60]); u=np.array(F,float); s=np.interp(u,[1,8,60],[0,1.1,17.2]); p0=np.array([-.05,-.05,1.262]); p1=np.array([-3.0,-18.8,1.30]); d=(p1-p0)/np.linalg.norm(p1-p0); P=p0+np.outer(s,d); proj=[o for o in LIB['bullet'] if o.name.startswith('proj')]
    Q=np.array(Vector(d).to_track_quat('Z','Y').to_matrix())
    for o in proj:
        for sl in o.material_slots: brass(sl.material,True)
        q=link(o.copy()); MM=[]
        for i,f in enumerate(F): X=np.eye(4); X[:3,:3]=Q@np.array(Matrix.Rotation(f*.62,3,'Z')); X[:3,3]=P[i]-X[:3,:3]@np.array([0,0,.046]); MM.append(X)
        keyM(q,F,MM)
    trail(F,P,d,Q)
    for i,f0 in enumerate((14,30,46)): x,y=-1.2+i*.2,-5.5-i*5; puff((x+.8,y,0),f0-14,1.4,1.,.12,i*70)
    a=char('swat','s4_h',F) if 0 else None; flash(np.tile(np.array(Matrix.Translation(p0+[0,.45,-.02])),(len(F),1,1)),F,{1,2,3},1.5,900)
    bgsmoke(.8); expl((5.4,-21,0),4.5,-40,.12,em=60,light=30000)
    r=np.cross(d,[0,0,1]); e=ss(6,60,u); off=np.outer(.115-.02*e,-r)+np.outer(-.055+.10*e,d)+np.outer(.020+.012*np.sin(e*2.5),[0,0,1]); PC=P+off+shake(F,.0009,1.2,11); camera(F,PC,P+np.outer(.012+.0*e,d),34,np.linalg.norm(off,axis=1),4.,clip=.004)
def trail(F,P,d,Q,st=1.):
    # refractive shock cones and wake rings
    import bmesh
    m,t=nt('shock'); t.nodes.clear(); ou=N(t,'ShaderNodeOutputMaterial'); g=N(t,'ShaderNodeBsdfRefraction',Roughness=0.,IOR=1.010*st); tr=N(t,'ShaderNodeBsdfTransparent'); mx=N(t,'ShaderNodeMixShader'); lw=N(t,'ShaderNodeLayerWeight',Blend=.25); t.links.new(lw.outputs['Facing'],mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(g.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],ou.inputs[0])
    cone=[(.0235,.0004),(.004,.012),(-.035,.0285),(-.10,.052),(-.22,.094)]; tail=[(-.002,.0016),(-.02,.0042),(-.05,.0036),(-.09,.0062),(-.15,.0052),(-.24,.0085),(-.40,.007),(-.62,.011)]
    for prof in(cone,tail):
        prof=[(z,r) for z,r in prof]; zs=np.linspace(0,len(prof)-1,60); z=np.interp(zs,range(len(prof)),[q[0] for q in prof]); r=np.interp(zs,range(len(prof)),[q[1] for q in prof]); V=[];Fc=[]; k=48
        for i in range(60):
            for j in range(k): a=2*np.pi*j/k; rr=r[i]*(1+.05*np.sin(z[i]*260)+(.12*noise.noise((z[i]*60,math.cos(a)*1.5,math.sin(a)*1.5)) if prof is not cone else 0)); V.append((rr*math.cos(a),rr*math.sin(a),z[i]))
        for i in range(59):
            for j in range(k): Fc.append([i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j])
        o=link(meshobj('shock',V,np.array(Fc),[m],smooth=True)); o.visible_shadow=False; MM=[]
        for i,f in enumerate(F): X=np.eye(4); X[:3,:3]=Q@np.array(Matrix.Rotation(f*.2,3,'Z')); X[:3,3]=P[i]; MM.append(X)
        keyM(o,F,MM)
def s5b(F):
    h,H=cover_env(F); u=np.array(F,float); a=char('fsb','s5_e',F); hit=26; B=bl.CL.z['s5_e_B'][hit]; nm=bl.CL.names; i=[k for k,n in enumerate(nm) if 'Spine2' in n][0]; ch=B[i][:3,3].astype(float); c=ch+np.array([-.05,.145,.02]); d=np.array([.02,-1,.0]); d/=np.linalg.norm(d); bg=[o for o in LIB['bullet'] if o.name.startswith('proj')]; Q=np.array(Vector(d).to_track_quat('Z','Y').to_matrix())
    s=np.interp(u,[1,hit,hit+9,hit+22,64],[-1.35,0,.13,.40,1.9]); P=c+np.outer(s,d)
    for o in bg:
        for sl in o.material_slots: brass(sl.material,True)
        q=link(o.copy()); MM=[]
        for k,f in enumerate(F): X=np.eye(4); X[:3,:3]=Q@np.array(Matrix.Rotation(f*.5,3,'Z')); X[:3,3]=P[k]-X[:3,:3]@np.array([0,0,.046]); MM.append(X)
        keyM(q,F,MM)
    trail(F,P,d,Q,1.0)
    # cloth ripple through a travelling wave displacement on the vest meshes
    e=bpy.data.objects.new('hitp',None); link(e); e.location=c
    for o in a[1]:
        w=o.modifiers.new('w','WAVE') if 0 else None
    col=(.40,.35,.28); puff(c,hit,.30,1.0,.42,0,col); volume('puff',np.array(Matrix.Translation(c+[0,.0,0])@Matrix.Rotation(math.radians(-90),4,'X')@Matrix.Scale(.0040,4)@Matrix.Translation((-88,-88,0))),lambda f:(f-hit)*.45 if f>=hit else None,55,col,name='pz'); bk=c+d*.36; volume('puff',np.array(Matrix.Translation(bk)@Matrix.Rotation(math.radians(90),4,'X')@Matrix.Scale(.0045,4)@Matrix.Translation((-88,-88,0))),lambda f:(f-hit-14)*.42 if f>=hit+14 else None,45,col,name='pz2')
    debris(70,c+[0,.01,0],F,hit,lambda r:np.array([r.normal(0,1.3),abs(r.normal(1.8,1.2)),r.normal(.4,1.2)])*1.,[simple('fib',(.10,.105,.075)),simple('fib2',(.20,.18,.13))],(.0012,.007),fps=24/.055,seed=5,floor=-9)
    debris(50,bk,F,hit+15,lambda r:np.array([r.normal(0,1.2),-abs(r.normal(2.2,1.2)),r.normal(.3,1.1)]),[simple('fib',(.10,.105,.075))],(.0012,.006),fps=24/.055,seed=6,floor=-9)
    l=bpy.data.lights.new('key','AREA'); l.energy=48; l.size=1.4; l.color=(1,.9,.78); o=link(bpy.data.objects.new('key',l)); o.location=c+[1.9,2.1,1.5]; o.rotation_euler=Vector((1.9,2.1,1.5)).to_track_quat('Z','Y').to_euler()
    bgsmoke(.7); expl((4.5,-26,0),4.5,-30,.15,em=60,light=20000)
    e=ss(0,64,u); f_=c*(1-0)+np.outer(.02+.22*ss(hit,60,u),d); PC=f_+np.stack([1.02-.12*e,.74-.30*e,.13+.03*e],1)+shake(F,lambda f:.003+.012*math.exp(-max(0,f-hit)/3)*(f>=hit),3,12); camera(F,PC,f_+[0,0,.03],50,np.linalg.norm(PC-f_,axis=1),2.8)
def s6(F):
    h,H=cover_env(F); a=char('fsb','s6_s',F,weapon='m40'); u=np.array(F); char('swat','s4_h',F); f0=46; W=a[3]; flash(W@np.array(Matrix.Translation((0,-.33,0))),F,{f0},1.7,900)
    char('swat','s1_0',F,off=(1.0,-1,0)); char('swat','s1_1',F,off=(-1.,2,0)); tank(F,np.stack([np.full(len(F),4.6),9-u/24*1.5,np.zeros(len(F))],1)); 
    W6=full('s6_s')[45]; puff(W6[:3,:3]@np.array([0,-.9,.0])+W6[:3,3],f0+1,.7,.5,1.,0,(.6,.57,.53)); plume((14,36,0),1.3,1,0,40,.5); plume((-17,48,0),1.4,1,0,90,.5)
    l=bpy.data.lights.new('fill','AREA'); l.energy=190; l.size=2.6; l.color=(.75,.86,1); o=link(bpy.data.objects.new('fill',l)); o.location=(-3.6,-33.4,8.75); o.rotation_euler=Vector((-2.2,-1.6,1.0)).to_track_quat('Z','Y').to_euler()
    hd=np.array([-1.35,-31.75,7.6]); e=ss(0,72,u); K=lambda f:.006+.05*math.exp(-max(0,f-f0)/4)*(f>=f0); PC=np.stack([-2.25+.12*e,-33.25+.25*e,7.98-.06*e],1)+shake(F,K,2.,13); L=np.stack([-1.02+0*e,-29.6+0*e,7.05+0*e],1)+shake(F,K,2.,14); fo=np.interp(u,[1,18,34],[1.25,1.25,33]); camera(F,PC,L,30,fo,2.0)
def s7(F):
    h,H=cover_env(F); a=char('swat','s7_h',F); flash(a[3],F,{2,6},1.1,700); u=np.array(F); f0=15; ip=np.array([-.30,-.02,.98]); tracer((-1.35,-30.6,7.75),ip,f0-1.6,420,F,.01,3.); bgsmoke()
    conc=[simple('c1',(.42,.39,.35)),simple('c2',(.33,.31,.28))]; debris(230,lambda r:ip+r.normal(0,.05,3),F,f0,lambda r:np.array([r.normal(-.2,1.5),r.normal(1.9,1.6),r.uniform(.3,4.2)]),conc,(.003,.045),fps=24/.6,seed=8); puff(ip+[0,.03,-.05],f0,.75,1.5,1.0,0,(.62,.58,.52)); puff(ip+[0,.05,-.1],f0,1.2,.8,.7,90,(.62,.58,.52))
    debris(26,lambda r:ip,F,f0,lambda r:np.array([r.normal(0,3),r.normal(2,3),r.uniform(1,5)]),[emat('sp',(1,.55,.2),160)],(.0015,.003),fps=24/.7,seed=18)
    for i,(x,z,g0) in enumerate([(.5,.7,33),(-.7,.8,40)]): tracer((-1.35,-30.6,7.75),(x,-.05,z),g0-1.5,420,F,.01,3.); puff((x,-.1,z),g0,1.,1.2,1.,0,(.62,.58,.52)); debris(50,(x,-.12,z+.25),F,g0,lambda r:np.array([r.normal(0,1.2),r.normal(-.6,1.),r.uniform(1,4)]),conc,(.003,.03),fps=24/.8,seed=60+i)
    e=ss(0,60,u); K=lambda f:.010+.055*math.exp(-max(0,f-f0)/4)*(f>=f0)+.03*math.exp(-max(0,f-33)/4)*(f>=33); PC=np.stack([-1.75+.25*e,1.55-.25*e,1.20-.28*e],1)+shake(F,K,3.4,15); L=np.stack([-.02+0*e,.34+0*e,1.10-.24*ss(14,30,u)],1)+shake(F,K,3.6,16); camera(F,PC,L,36,np.linalg.norm(PC-np.array([0,.45,1.15]),axis=1),2.2)
def gren(F,X,extra=None):
    for o in LIB['m67']:
        q=link(o.copy()); MM=X@np.array(o.matrix_basis); keyM(q,F,MM)
        for sl in q.material_slots: dustify(sl.material,.22)
def ring(F,P):
    me=bpy.data.meshes.new('ring'); import bmesh; V=[];Q=[];R=.0135;r=.0009
    for i in range(48):
        for j in range(10): a=i/48*2*np.pi;b=j/10*2*np.pi; V.append(((R+r*np.cos(b))*np.cos(a),r*np.sin(b),(R+r*np.cos(b))*np.sin(a)))
    for i in range(48):
        for j in range(10): Q.append([i*10+j,((i+1)%48)*10+j,((i+1)%48)*10+(j+1)%10,i*10+(j+1)%10])
    o=link(meshobj('ring',V,np.array(Q),[simple('steel',(.62,.60,.56),.25,1)],smooth=True)); X=np.tile(np.eye(4),(len(F),1,1)); X[:,:3,3]=P; keyM(o,F,X)
def s8(F):
    h,H=cover_env(F); a=char('swat','s8_h',F,weapon=None); u=np.array(F); gren(F,a[4]); pin=44; W=a[3]; g=a[4][:,:3,3]; rp=np.where((u>=pin)[:,None],W[:,:3,3],g+np.array([.03,-.012,.047])); ring(F,rp)
    w=link(joined('m4',('m4_bullet',)).copy()); w.matrix_world=Matrix.Translation((.62,.26,.50))@Euler3(-72,8,-18); bgsmoke()
    conc=[simple('c1',(.42,.39,.35)),simple('c2',(.33,.31,.28))]
    for i,(x,z,g0) in enumerate([(.85,1.0,10),(-.95,1.0,31),(-.7,1.02,60)]): puff((x,-.10,z-.04),g0,.55,.7,1.3,0,(.62,.58,.52)); debris(70,(x,0,z),F,g0,lambda r:np.array([r.normal(0,1.2),r.normal(1.2,1.2),r.uniform(.5,3.4)]),conc,(.002,.022),fps=24/.8,seed=70+i); tracer((-1.35,-30.6,7.75),(x,-.05,z),g0-1.5,420,F,.01,3.)
    expl((-5.2,13.5,0),4.0,48,1.5,em=60,light=26000); K=lambda f:.006+sum(.02*math.exp(-max(0,f-q)/4)*(f>=q) for q in(10,31,50,60)); e=ss(0,84,u); gf=full('s8_h','_X')[:,:3,3]; g2=np.stack([smooth(gf[:,k],11) for k in range(3)],1)[np.clip(np.array(F)-1,0,len(gf)-1)]; face=np.array([-.02,.45,1.20]); up=ss(54,72,u)[:,None]; tg=(g2+[.0,.03,.02])*(1-up)+face*up; PC=np.stack([.34-.12*e,-.36+.0*e,1.46-.06*e],1)+shake(F,K,3,17); camera(F,PC,tg+shake(F,K,3.2,18),46,np.linalg.norm(PC-tg,axis=1)-.02,2.8,clip=.01)
def gpath(f,rel=31):
    """grenade path: release (frame rel of s9) to window. returns position"""
    X=bl.CL.z['s9_h_X'][rel][:3,3].astype(float); t=(f-rel)/24; E=WIN+np.array([.1,-.2,-.05]); Tf=1.75; v=(E-X)/Tf; v[2]+=4.905*Tf; return X+np.outer(t,v)-np.outer(t**2,[0,0,4.905]) if np.ndim(t) else X+v*t-np.array([0,0,4.905])*t*t
def s9(F):
    h,H=cover_env(F); a=char('swat','s9_h',F); u=np.array(F); rel=31; X=a[4].copy(); 
    for i,f in enumerate(F):
        if f-1>rel: X[i,:3,3]=gpath(f-1,rel); X[i,:3,:3]=np.array(Matrix.Rotation(-(f-rel)*.75,3,'X'))@X[i,:3,:3]
    X[:,:3,:3]*=1.35; gren(F,X,1); bgsmoke(); 
    for i,(x,y,f0) in enumerate([(1.3,-1.4,6),(-1.2,-2.1,16),(.7,-3,40),(-.4,-1.2,46)]): puff((x,y,h(x,y)),f0,1.2); tracer((-1.35,-30.6,7.75),(x,y,.05),f0-1.5,420,F,.01,3.)
    e=ss(0,60,u); PC=np.stack([.95-.35*e,3.75-.25*e,1.0+.42*e],1)+shake(F,.03,2.2,19); L=np.stack([-.25-.25*e,-6+0*e,1.75+.85*ss(26,56,u)],1)+shake(F,.05,2.3,20); camera(F,PC,L,31,3.2,2.8)
def s10(F):
    h,H=cover_env(F); u=np.array(F); a=char('fsb','s10_s',F,weapon='m40'); t0=1.75-.10; tt=t0+(u-1)/24*.115; CL_=bl.CL; X0=CL_.z['s9_h_X'][31][:3,3].astype(float); P=np.stack([gpath(31+q*24) for q in tt]); 
    k=tt>1.75; 
    if k.any(): q=(tt[k]-1.75)[:,None]; P[k]=gpath(31+1.75*24)+q*np.array([.05,-9.5,-3.2])
    MM=[]; 
    for i in range(len(F)): X=np.eye(4); X[:3,:3]=np.array(Matrix.Rotation(-u[i]*.13,3,'X')@Matrix.Rotation(.5+u[i]*.05,3,'Y')); X[:3,3]=P[i]; MM.append(X)
    gren(F,np.array(MM)); plume((14,36,0),1.3,1,0,40,.2); plume((-17,48,0),1.4,1,0,90,.2); l=bpy.data.lights.new('fill','AREA'); l.energy=170; l.size=2.5; l.color=(.75,.86,1); o=link(bpy.data.objects.new('fill',l)); o.location=(-3.6,-33.2,8.7); o.rotation_euler=Vector((-2.0,-1.4,1.0)).to_track_quat('Z','Y').to_euler()
    e=ss(0,48,u); PC=np.stack([-2.02+.05*e,-33.0+.18*e,7.62+.03*e],1)+shake(F,.003,1.5,21); L=P*.72+np.array([-1.30,-31.2,7.60])*.28; camera(F,PC,L,32,np.linalg.norm(PC-P,axis=1),2.0)
def s11(F):
    f0=12; tb=lambda f:(f-f0)/24; h,H=cover_env(F,tb); a=char('swat','s11_h',F,weapon=None); u=np.array(F); bl_=np.array([-1.62,-32.1,7.7])
    plume((-13,-52,0),1.15,.9,20,0,.5); plume((19,-62,0),1.5,.9,-10,60,.45)
    house_dust(f0,1.); expl(bl_+[0,1.8,-2.6],10.,f0,1.9,em=95,light=520000); expl(bl_+[.6,3.0,-1.6],7.,f0+1,1.7,em=80,rz=140); expl((2.,-31.2,.2),7.2,f0+11,1.8,em=75,rz=60,light=160000)
    dk=[simple('d1',(.30,.27,.24)),simple('d2',(.20,.12,.09)),simple('d3',(.40,.37,.33))]; hot=[emat('h1',(1,.36,.07),55),emat('h2',(1,.55,.18),120)]
    jet=lambda lo,hi,up:(lambda r:(lambda d:d/np.linalg.norm(d)*r.uniform(lo,hi))(np.array([r.normal(0,.62),abs(r.normal(.95,.4)),r.normal(up,.42)])))
    o0=lambda r:bl_+np.array([r.normal(0,.8),1.2,r.normal(0,.6)])
    debris(520,o0,F,f0,jet(9,34,.28),dk,(.03,.34),seed=21); debris(170,o0,F,f0,jet(22,52,.16),hot,(.010,.035),seed=22); debris(420,o0,F,f0,jet(14,46,.22),dk,(.012,.06),seed=23); debris(200,lambda r:np.array([2.+r.normal(0,1),-30.4,1.]),F,f0+11,jet(8,26,.5),dk,(.03,.25),seed=24)
    # shrapnel whipping past the camera
    CAM0=np.array([1.75,4.6,1.15])
    def past(r): tg=CAM0+np.array([r.normal(-.5,1.0),0,r.normal(.35,.55)]); T_=r.uniform(.75,1.25); v=(tg-bl_-[0,1.2,0])/T_; v[2]+=4.905*T_; return v
    debris(46,bl_+[0,1.2,0],F,f0,past,dk+hot[:1],(.015,.07),seed=25)
    for i,(x,y,g0) in enumerate([(-1.4,-3.2,f0+22),(2.6,-1.6,f0+24),(.7,-5.5,f0+20),(3.4,2.0,f0+27),(-2.9,1.4,f0+29),(1.7,-8,f0+18),(-.5,-.6,f0+25)]): puff((x,y,h(x,y)),g0,1.9,1.3); debris(22,(x,y,.05),F,g0,lambda r:np.array([r.normal(0,1.6),r.normal(.8,1.6),r.uniform(2,6)]),dk,(.006,.035),seed=90+i)
    for k in range(14): puff((-7+k*1.05,-24.+6*math.sin(k*1.7),0),f0+3+k*.35,4.6,.55,.75,k*50) # shock wave dust
    e=ss(0,156,u); K=lambda f:.015+.17*math.exp(-max(0,f-f0-2)/11)*(f>=f0+2)+.05*math.exp(-((f-f0-70)/22.)**2); PC=np.stack([1.45-.25*e,5.3-.5*e,.72+.22*e],1)+shake(F,K,3.4,23); L=np.stack([-.75+0*e,-30.+0*e,4.9-.9*ss(60,150,u)],1)+shake(F,lambda f:9*K(f),3.4,24); camera(F,PC,L,26,12,4.)
def s12(F):
    tb=lambda f:5.6+f/24*.9; h,H=cover_env(F,lambda f:8.); a=char('swat','s12_h',F); char('swat','s12_a',F); char('swat','s12_b',F); u=np.array(F)
    house_dust(1,.30,134,.85); plume((-1,-36,1.5),.62,.8,0,20,.6,5.); plume((-13,-52,0),1.15,.9,20,0,.5); plume((19,-62,0),1.5,.9,-10,60,.45); tank(F,np.stack([np.full(len(F),5.2),10.5-u/24*2.0,np.zeros(len(F))],1))
    for k in range(6): puff((5.2+(-1.6 if k%2 else 1.6),12-k*1.4,0),k*14-12,3.,.4,.6,k*33)
    m=[emat('ash',(1,.4,.1),18),simple('ash2',(.10,.09,.08))]; debris(120,lambda r:np.array([r.uniform(-5,5),r.uniform(-14,4),r.uniform(1,7)]),F,-60,lambda r:np.array([r.normal(.3,.15),r.normal(.2,.15),r.normal(-.1,.1)]),m,(.003,.011),g=.0,seed=31,floor=-5)
    e=ss(0,96,u); PC=np.stack([1.9-.5*e,5.0-.5*e,.62+.30*e],1)+shake(F,.02,1.3,25); L=np.stack([.35-.1*e,-8+0*e,2.35+.35*e],1)+shake(F,.04,1.3,26); camera(F,PC,L,30,4.4,2.8)
