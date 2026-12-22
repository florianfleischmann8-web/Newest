cd ~/assets; df -h . | tail -1; ls -la
n=$2
if [ ! -d $n ]; then
h=$(curl -sSL -A "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/130 Safari/537.36" "https://www.mediafire.com/file/$1/file"); l=$(echo "$h" | grep -oE 'https://download[0-9]+\.mediafire\.com/[^"]+' | head -1); echo "link ${l:0:60}"
curl -sSL -o $n.zip "$l"; ls -la $n.zip; unzip -l $n.zip | awk 'NR<9'; mkdir x; unzip -q -o $n.zip -d x; rm $n.zip; mkdir $n; find x -name "*.vdb" -exec mv {} $n/ \; ; find x -type f | head; rm -rf x
fi
du -sh $n; ls $n | head -3; ls $n | wc -l; ls -laS $n | sed -n 2,4p
python $GITHUB_WORKSPACE/film/vdbprev.py $n 2>&1 | grep -vE "^Fra|INFO|Saved"
