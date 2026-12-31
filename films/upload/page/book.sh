#!/bin/bash
# book.sh RUN N YOUTUBEID [x] : after an upload: subtitles and light copy here, films/youtube.json, the four files for the chat. x = no thumbnail yet
cd "$(git rev-parse --show-toplevel)"; n=$(printf %03d $((10#$2))); k=$(ls matches | grep ^$n-); rm -rf out/up/$n
gh run download $1 -R thuexemayhanoi/bongda -n light-$k -D out/up/$n && python3 ../w/rec.py $((10#$2)) $3 $((10#$2)) $4 >/dev/null && python3 ../w/chat.py $((10#$2)) $((10#$2)) && python3 scripts/films_status.py $((10#$2))="Đã hẹn giờ" >/dev/null && echo booked $n
