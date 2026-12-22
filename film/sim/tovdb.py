import sys,numpy as np,os
try: import openvdb as vdb
except ImportError: import pyopenvdb as vdb
src,out,nx,ny,nz,ch,h,scale=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:7]),float(sys.argv[7]),float(sys.argv[8])
os.makedirs(out,exist_ok=True); n=nx*ny*nz*ch; f=open(src,'rb'); k=0; tot=0
while True:
    b=f.read(n)
    if len(b)<n: break
    a=np.frombuffer(b,np.uint8).reshape(nz,ny,nx,ch).astype(np.float32); gs=[]
    for c,name in enumerate(['density','flames'][:ch]):
        q=a[...,c]; q=(q/255)**2*scale if c==0 else q/200
        q=np.ascontiguousarray(q.transpose(2,0,1)[::-1] if 'dust' in out else q.transpose(2,0,1))  # x, z, y(up); dust mirrored to blender X
        q[q<.004]=0; g=vdb.FloatGrid(); g.copyFromArray(q,tolerance=.002); g.name=name; g.transform=vdb.createLinearTransform(voxelSize=1.0); g.saveFloatAsHalf=True; gs.append(g)
    p=f'{out}/f_{k:04d}.vdb'; vdb.write(p,grids=gs); tot+=os.path.getsize(p); k+=1
print(out,k,'frames',tot//10**6,'MB')
