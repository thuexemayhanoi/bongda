#!/bin/bash
# get.sh RUN N ORDER : light copy from GitHub, packed for the upload page (one a day: order 21 = 21 Jan 2027, 08:00 Vietnam)
cd /home/claude/bongda; n=$(printf %03d $((10#$2))); k=$(ls matches | grep ^$n-); rm -rf out/up/$n; gh run download $1 -R thuexemayhanoi/bongda -n light-$k -D out/up/$n && python3 ../w/up.py $n $(date -d "2026-12-31 +$3 days" +%F)
