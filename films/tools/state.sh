#!/bin/bash
# state.sh : finished films (light, report) of all runs of the last two days that are not on the channel yet, and what is being drawn now
cd /home/claude/bongda; R=repos/thuexemayhanoi/bongda/actions; up=" $(python3 -c "import json;print(' '.join('%03d'%y['number'] for y in json.load(open('films/youtube.json'))))") "
for r in $(gh api "$R/runs?per_page=60" -q '.workflow_runs[]|select(.name|test("batch|small|match";"i"))|select(.created_at > "2026-12-30T08")|.id' | sort -n); do
 a=""; for x in $(gh api "$R/runs/$r/artifacts?per_page=100" --paginate -q '.artifacts[].name' | grep -E '^light' | sort -u); do n=${x:6:3}; case "$up" in *" $n "*) ;; *) a="$a $n";; esac; done
 j=$(gh api "$R/runs/$r/jobs?per_page=100&filter=latest" --paginate -q '.jobs[]|select(.status=="in_progress")|.name' | sed -E 's/film \(([0-9]{3})[^)]*\) \/ /\1 /; s/light \([0-9]*, ([0-9]{3})[^)]*\)/\1 light/; s/draw.*/draw/' | sort | uniq -c | tr -s ' ' | tr '\n' ',')
 f=$(gh api "$R/runs/$r/jobs?per_page=100&filter=latest" --paginate -q '.jobs[]|select(.conclusion=="failure")|.name' | sed -E 's/film \(([0-9]{3})[^)]*\) \/ /\1 /' | tr '\n' ',')
 [ -n "$a$j$f" ] && echo "$r ready:$a | now:$j | failed: $f"; done
