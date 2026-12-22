python film/assets.py $1; cd ~/assets; ls -la; python $GITHUB_WORKSPACE/film/insp.py 2>&1 | grep -vE "^Fra:|^Saved|^ Time|^$|\| (INFO|WARN)|INFO:"
