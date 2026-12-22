import sys,os,glob,numpy as np,cv2
def readexr(f):
    import OpenEXR
    with OpenEXR.File(f,separate_channels=True) as x:
        ch={}
        for i,pt in enumerate(x.parts):
            for k,v in pt.channels.items(): ch[(pt.header.get('name') or '')+'|'+k]=v.pixels
        if os.environ.get('EXRDBG'): print(list(ch))
        k=[c for c in ch if 'Combined' in c]; rgb=np.stack([ch[next(c for c in k if c.endswith(q))] for q in 'RGB'],-1).astype(np.float32); mz=[c for c in ch if 'Mist' in c]; mist=ch[mz[0]].astype(np.float32) if mz else np.zeros(rgb.shape[:2],np.float32)
    return rgb,mist
LOOK=dict(s1=(.95,.0050),s2=(1.0,.0055),s3=(.95,.005),s4=(1.,.0045),s5=(1.,.004),s5b=(1.2,.0045),s6=(1.1,.004),s7=(1.,.0045),s8=(1.05,.0045),s9=(1.15,.0045),s10=(1.15,.004),s11=(.95,.0045),s12=(1.1,.0045))
def aces(x): return np.clip(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0,1)
def grade(c,mist,shot,i):
    fg0=0;ex,fg=LOOK.get(shot,(1,.005)); h,w=c.shape[:2]; s=w/1920; c=np.clip(np.nan_to_num(c),0,200); m2=cv2.medianBlur(np.minimum(mist,.55).astype(np.float32),5); lum=np.clip(c.mean(2),0,4).astype(np.float32); m2=cv2.ximgproc.guidedFilter(np.sqrt(lum),m2,max(4,int(10*s)),.004) if hasattr(cv2,'ximgproc') else cv2.GaussianBlur(m2,(0,0),2*s); f=1-np.exp(-np.clip(m2,0,1)*200*fg*.72); fogc=np.array([.50,.46,.415],np.float32); c=c*(1-f[...,None])+fogc*f[...,None]; c=c*ex
    q=cv2.resize(np.minimum(c,40),(w//4,h//4),interpolation=cv2.INTER_AREA); br=np.maximum(q-1.5,0); b=.05*cv2.GaussianBlur(br,(0,0),2.5*s)+.04*cv2.GaussianBlur(br,(0,0),9*s)+.035*cv2.GaussianBlur(br,(0,0),30*s); an=cv2.GaussianBlur(br,(0,0),sigmaX=max(1,48*s),sigmaY=.8)*np.array([.4,.6,1.],np.float32)*.022
    c=c+cv2.resize(b+an,(w,h),interpolation=cv2.INTER_LINEAR); yy,xx=np.mgrid[0:h,0:w].astype(np.float32); r2=(xx/w-.5)**2*1.25+(yy/h-.5)**2*.55; c*=(1-.8*r2)[...,None]; c=aces(c*.78); l=c.mean(2,keepdims=True); c=l+(c-l)*.93
    c=c+(1-l)**3*np.array([-.007,.002,.011],np.float32)+l*np.array([.016,.004,-.018],np.float32); c=np.clip(c,0,1)**(1/2.2); c=np.clip(c+.33*(c-.46)*(1-np.abs(2*c-1)),0,1)
    # slight lens softness/chromatic fringe + film grain
    m=.0011; M1=np.float32([[1+m,0,-m*w/2],[0,1+m,-m*h/2]]); M2=np.float32([[1-m,0,m*w/2],[0,1-m,m*h/2]]); c[...,0]=cv2.warpAffine(c[...,0],M1,(w,h),borderMode=cv2.BORDER_REPLICATE); c[...,2]=cv2.warpAffine(c[...,2],M2,(w,h),borderMode=cv2.BORDER_REPLICATE)
    g=np.random.default_rng(i*7+len(shot)).normal(0,1,(h,w)).astype(np.float32); g=cv2.GaussianBlur(g,(0,0),.75)*1.7; c=c+(g*.016*(1-.55*l[...,0]))[...,None]; return (np.clip(c,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    for f in sorted(glob.glob(sys.argv[1]+'/*.exr')):
        n=os.path.basename(f)[:-4]; sh,i=n.rsplit('_',1); c,m=readexr(f); cv2.imwrite(f'{sys.argv[2]}/{n}.{sys.argv[3]}',grade(c,m,sh,int(i))[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,90])
