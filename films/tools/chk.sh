# chk.sh N... : every check of the scripts, short output
cd /home/claude/bongda
python3 scripts/build_films.py "$@" 2>&1 | grep -v "^CHANGE\|^SCORE" | cut -c1-230 | tail -30
python3 qa/films_check.py "$@" 2>&1 | grep -v "^PASS" | tail -12 | cut -c1-420
python3 qa/match_check.py "$@" 2>&1 | grep "OK \|BAD\|jump\|Error" | cut -c1-120
python3 qa/films/shooters.py "$@" 2>&1 | grep -i wrong | cut -c1-120
