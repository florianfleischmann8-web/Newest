#!/bin/bash
# push /tmp/log.txt and /tmp/pub/* into out/$1 of this branch
mkdir -p "out/$1" /tmp/pub; tail -c 400000 /tmp/log.txt > "out/$1/log.txt"; cp -r /tmp/pub/. "out/$1/"
git config user.name soldat-film; git config user.email actions@users.noreply.github.com
git add -A out && git commit -qm "result $1"
for i in 1 2 3 4 5 6 7 8; do git pull -q --rebase origin soldat-film && git push -q origin HEAD:soldat-film && exit 0; sleep $((RANDOM%12+3)); done; exit 1
