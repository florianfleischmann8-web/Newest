cd ~/assets
if [ ! -f lib.blend ]; then
python $GITHUB_WORKSPACE/film/assets.py abcd 2>&1 | grep -iE "fail|missing|retry"
python $GITHUB_WORKSPACE/film/tex.py
python $GITHUB_WORKSPACE/film/prep.py 2>&1 | grep -vE "INFO|Deprec|use_nodes"
rm -f *.glb paths.json.gz *.blend1
fi
ls -la; du -sh .
python $GITHUB_WORKSPACE/film/prevlib.py 2>&1 | grep -vE "INFO|Deprec|use_nodes|^Fra|Saved"
