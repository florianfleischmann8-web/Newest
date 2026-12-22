cd ~/assets; df -h . | tail -1
dl(){ u="https://www.mediafire.com/file/$1/file"; h=$(curl -sSL -A "Mozilla/5.0 (X11; Linux x86_64) Chrome/130" "$u"); l=$(echo "$h" | grep -oE 'https://download[^"'"'"' ]+' | head -1); [ -z "$l" ] && l=$(echo "$h" | grep -oE 'data-scrambled-url="[^"]+"' | head -1 | cut -d'"' -f2 | base64 -d); echo "$2 -> ${l:0:90}"; [ -n "$l" ] && curl -sSL -A "Mozilla/5.0 Chrome/130" -o $2.zip "$l"; ls -la $2.zip; file $2.zip; unzip -l $2.zip | awk 'NR<9||/total|files/'; }
dl $1 $2; mkdir -p x_$2; unzip -q -o $2.zip -d x_$2; rm $2.zip
python - $2 <<'P'
import openvdb,glob,sys,os,numpy as np
n=sys.argv[1]; fs=sorted(glob.glob(f'x_{n}/**/*.vdb',recursive=True)); print(len(fs),'frames')
for f in fs[::max(1,len(fs)//14)]:
    gs=openvdb.readAll(f)[0]; print(os.path.basename(f),os.path.getsize(f)//1024,'kB',[(g.name,type(g).__name__,g.activeVoxelCount(),g.evalActiveVoxelBoundingBox(),[round(x,2) for x in g.evalMinMax()] if 'Float' in type(g).__name__ else '',round(g.transform.voxelSize()[0],4)) for g in gs])
P
