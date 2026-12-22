# rjob.sh "shot:frames;shot:frames" scale spp mode
pip -q install OpenEXR opencv-python-headless 2>&1 | tail -1
export EXRDBG=1; mkdir -p /tmp/geo; cd /tmp/geo; g++ -O2 -ffast-math -march=native -o geo $GITHUB_WORKSPACE/film/sim/geo.cpp && ./geo; ls ~/assets; cd /tmp
IFS=';' read -ra J <<< "$1"
for j in "${J[@]}"; do s=${j%%:*}; fr=${j#*:}; python $GITHUB_WORKSPACE/film/render.py $s $fr $2 $3 /tmp/r 2>&1 | grep -vE "INFO|Deprec|use_nodes|^Fra|Saved|^$|OPTIX"; done
if [ "$4" = prev ]; then python $GITHUB_WORKSPACE/film/post.py /tmp/r /tmp/pub jpg; fi
if [ "$4" = final ]; then mkdir -p /tmp/g; python $GITHUB_WORKSPACE/film/post.py /tmp/r /tmp/g png; s=${1%%:*}; r=${1#*:}; a=${r%-*}; ffmpeg -v error -y -framerate 24 -start_number $((10#$a)) -i /tmp/g/${s}_%04d.png -c:v libx264 -crf 9 -preset slow -pix_fmt yuv444p /tmp/pub/${s}_$(printf %04d $a).mkv; ls -la /tmp/pub; fi
