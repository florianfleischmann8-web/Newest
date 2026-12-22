python film/assets.py ad 2>&1 | tail -3; cd ~/assets; ls *.glb; python $GITHUB_WORKSPACE/film/dump.py 2>&1 | grep -vE "INFO|WARN"
mkdir -p /tmp/pub/bvh; cd /tmp/pub/bvh
for f in 16_35 16_57 09_01 111_33 113_24 139_09 139_10 139_11 143_01 143_02 143_03 127_05 127_06 127_23 127_24 127_29 77_09 77_10 136_10 90_18 128_10 139_05 79_96 141_11 105_16 111_03; do s=$(printf %03d $((10#${f%_*}))); curl -sSL -f -o $f.bvh https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/$s/$f.bvh || echo MISS $f; done; gzip *.bvh; ls -la | head -40
