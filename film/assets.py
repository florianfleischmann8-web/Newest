import gzip,json,urllib.request,os,sys
A=os.path.expanduser('~/assets'); os.chdir(A)
G={'a':{'swat':'9e82fabf26194896b5ad4a364d864eab','rus':'66df4b2856194d40a546afe2d1d77cfe','m4':'167dd49ffff14d41ab11b6417f128bf1','m4b':'993094eb038b4229820aba8645c42db3','bullet':'bf710b7533a74165bbdfdf703b18feec','m40':'f724d89f40db46b0afce2b57ac6d4823','m67':'aed63c3b9ab34404877f99b6e14f4b68','fsb':'43a561e941704eefb1ab0614be4f0049'},
'b':{'abrams1':'2577a4eccbc74b2da6dba5bfd09b7511','abrams2':'4872d42554484d1bbd167953759461a1','t90':'9bb8af8876a6478aa92089eff058d4db','t72wreck':'246100389e1f49fc9d325473abc04723','hind':'bb65bdfde2c54007a52dfbe1d91d930d','jersey':'b52246c9611a42a99a03b425535a0237','barriers':'0b6775113093414c8174982c4d9337a4','aleppo':'e926a407b34740f98885dee068526699'},
'c':{'car7':'916b51c7e5644eb2a6c9b3797ebb08cf','car3':'483fe7f26336463fba66638ca4200c5a','car1':'31b37f29fa824bff9f49a8691b962042','heap1':'f76f6ec4e06f4e5d9e1f7273a5bff619','heap2':'3f161258ebde4bd8afc98e57c9e06890','heap3':'90da4fea10344039af1524951f907342','heap4':'f08a177759244ed4a944f61b1622c7c2','abhouse':'1aa481727ca54c59834a4f311b43e0cd','shop':'0ed14367314946b298d9a58db66da040','riga':'5a904bd2350f4e688ba60d699812ff0a'},
'd':{'an6':'ad2450c22d664317b36ccfd2e81016ea','an3':'409560ddfb4b4bf091478d3d14d5a3a0','ancrouch':'9b73b36ba2184bd1bde5b42810752b69','an5':'739772a9b0f14feeb4a4f1b45dadf4e3','ansoldier':'cc995450452744ec8f852d8bf5f335d6','anfly':'6a9ea6f28a3b460c8293d886b4437d43','anrig':'d5ee1b51099741d2b5e4010f4f781263','anidle':'daf5de38902e458aa57ff5ba9460ca02'}}
def get(url,f):
    if os.path.exists(f) and os.path.getsize(f)>1000: return
    for i in range(4):
        try:
            rq=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
            with urllib.request.urlopen(rq,timeout=120) as r,open(f+'.t','wb') as o:
                while (b:=r.read(1<<20)): o.write(b)
            os.rename(f+'.t',f); return
        except Exception as e: print('retry',f,e)
def group(g):
    H='https://huggingface.co/datasets/allenai/objaverse/resolve/main/'
    get(H+'object-paths.json.gz','paths.json.gz'); p=json.load(gzip.open('paths.json.gz'))
    for k,u in G[g].items():
        if u in p: get(H+p[u],k+'.glb'); print(k,os.path.getsize(k+'.glb')//1024 if os.path.exists(k+'.glb') else 'FAIL')
        else: print('MISSING',k)
    if g=='d': get('https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/models/gltf/Soldier.glb','mixamo.glb')
if __name__=='__main__':
    for g in sys.argv[1]: group(g)
