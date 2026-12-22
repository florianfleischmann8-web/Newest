sudo apt-get install -y -qq python3-openvdb python3-numpy >/dev/null 2>&1
cd /tmp; S=$GITHUB_WORKSPACE/film/sim; O=~/assets/$1; nproc
case $1 in
 dust) cp $S/* .; sed -i 's/NX=208,NY=128,NZ=192;const F H=.2f/NX=260,NY=160,NZ=240;const F H=.16f/' fluid.cpp; g++ -O3 -march=native -ffast-math -o rigid rigid.cpp; ./rigid 5.5 2>&1 | tail -3; cp rigid.bin breaks.bin $GITHUB_WORKSPACE/film/data/ ; g++ -O3 -march=native -ffast-math -fopenmp -o fluid fluid.cpp; ./fluid; /usr/bin/python3 $S/tovdb.py fluid.bin $O 260 160 240 1 .16 6; mkdir -p /tmp/pub; cp rigid.bin breaks.bin $O/;;
 puff) g++ -O3 -march=native -ffast-math -fopenmp -o mini $S/mini.cpp -I$S; ./mini puff 176 176 176 .015 60 48 p.bin; /usr/bin/python3 $S/tovdb.py p.bin $O 176 176 176 2 1 4;;
 plume) g++ -O3 -march=native -ffast-math -fopenmp -o mini $S/mini.cpp -I$S; ./mini plume 256 256 128 .16 120 24 p.bin; /usr/bin/python3 $S/tovdb.py p.bin $O 256 256 128 2 1 4;;
 muzzle) g++ -O3 -march=native -ffast-math -fopenmp -o mini $S/mini.cpp -I$S; ./mini muzzle 224 128 128 .05 50 48 p.bin; /usr/bin/python3 $S/tovdb.py p.bin $O 224 128 128 2 1 4;;
esac
cd ~/assets; ls -la $1 | head -5; ls $1 | wc -l; python $GITHUB_WORKSPACE/film/vdbprev.py $1 2>&1 | grep -E "bbox|FLOAT|big|Error"
