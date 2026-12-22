sudo apt-get install -y -qq python3-openvdb python3-numpy >/dev/null 2>&1; /usr/bin/python3 -c "import openvdb as v; print('sys openvdb',v)" || /usr/bin/python3 -c "import pyopenvdb as v; print('sys pyopenvdb',v)"; pip download --no-deps openvdb 2>&1 | tail -1
cd ~/assets
for a in "6vgbsjl9bnfy7xx/GrenadeDustImpactVDB.zip gren" "lfxz78h1mbwucnr/DustShockwaveVDB.zip shock" "toxcf3jmeuu4ub1/AerialExplosionVDB.zip aerial"; do set -- $a; sleep 8
curl -sSL -A "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/130 Safari/537.36" "https://www.mediafire.com/file/$1/file" -o p.html; ls -la p.html; grep -A6 'id="downloadButton"\|aria-label="Download file"' p.html | cut -c1-300; grep -oiE "<title>[^<]*" p.html
l=$(grep -oE 'https://download[0-9]+\.mediafire\.com/[^"]+' p.html | head -1); [ -z "$l" ] && l=$(grep -oE 'data-scrambled-url="[^"]+"' p.html | head -1 | cut -d'"' -f2 | base64 -d); echo "LINK ${l:0:70}"
[ -n "$l" ] && { curl -sSL -o $2.zip "$l"; ls -la $2.zip; mkdir -p x $2; unzip -q -o $2.zip -d x; rm $2.zip; find x -name "*.vdb" -exec mv {} $2/ \; ; rm -rf x; du -sh $2; ls $2 | wc -l; python $GITHUB_WORKSPACE/film/vdbprev.py $2 2>&1 | grep -E "bbox|FLOAT|big"; }
done
