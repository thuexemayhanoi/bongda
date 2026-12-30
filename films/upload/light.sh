#!/bin/bash
# light.sh RUN N... : film from GitHub -> out/up/NNN/light.mp4 + captions.srt (one after the other, low priority)
cd /home/claude/bongda; r=$1; shift
for n in "$@"; do n=$(printf %03d $((10#$n))); d=out/up/$n; [ -s $d/light.mp4 ] && continue; mkdir -p $d; k=$(ls matches | grep ^$n-)
 [ -s $d/video.mp4 ] || gh run download $r -R thuexemayhanoi/bongda -n film-$k -D $d || continue
 s=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $d/video.mp4); b=$(python3 -c "print(int(375*8388.608/$s-160))")
 nice -n 12 ffmpeg -y -v error -i $d/video.mp4 -c:v libx264 -preset faster -tune animation -b:v ${b}k -maxrate 6000k -bufsize 12000k -c:a aac -b:a 160k -movflags +faststart -f mp4 $d/tmp.mp4 && mv $d/tmp.mp4 $d/light.mp4 && rm $d/video.mp4; echo "$n $(stat -c %s $d/light.mp4)"; done
