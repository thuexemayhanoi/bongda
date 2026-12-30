# push.sh "message" : seo, whole check, commit, push
cd /home/claude/bongda; python3 scripts/films_seo.py >/tmp/seo.log 2>&1 || tail -3 /tmp/seo.log
timeout 100 python3 qa/check.py --fast > /tmp/check.log 2>&1; tail -1 /tmp/check.log; grep -q "RESULT PASS" /tmp/check.log || { grep FAIL /tmp/check.log | cut -c1-300; exit 1; }
git add -A && git commit -qm "$1" && git pull -q --rebase && git push -q origin HEAD:main; git log --oneline -1
