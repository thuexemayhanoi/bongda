#!/bin/bash
# state.sh : finished films (report/light) of the running batches that are not on the channel yet, and what is being drawn
cd /home/claude/bongda; up=$(python3 -c "import json;print(' '.join('%03d'%y['number'] for y in json.load(open('films/youtube.json'))))")
for r in 52759947659 52767036009 52829141170 52829145180 52829148995 52829152500 52834690150 52852805410 52852808341 52829225856 52840730870; do
 a=$(gh api "repos/thuexemayhanoi/bongda/actions/runs/$r/artifacts?per_page=100" --paginate -q '.artifacts[].name' | grep -E '^(light|report)' | sort -u); for u in $up; do a=$(echo "$a" | grep -v -- "-$u-"); done
 j=$(gh api "repos/thuexemayhanoi/bongda/actions/runs/$r/jobs?per_page=100&filter=latest" --paginate -q '.jobs[]|select(.status=="in_progress" or .conclusion=="failure")|.status+" "+.name' | sed -E 's/film \(([0-9]{3})[^)]*\) \/ /\1 /; s/in_progress //; s/completed/FAILED/' | sort | uniq | tr '\n' ',')
 echo "$r | $(echo $a) | $j"; done
