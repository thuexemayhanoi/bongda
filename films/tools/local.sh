#!/bin/bash
# local.sh RUN N ORDER : when GitHub is full - takes drawn pieces and sound of that run, repairs wide captions here, joins, checks, makes pack.mp4
cd /home/claude/bongda; r=$1; n=$(printf %03d $((10#$2))); k=$(ls matches | grep ^$n-); o=out/$k; d=out/up/$n; mkdir -p $o $d; R=thuexemayhanoi/bongda
[ -s $o/sound.wav ] || gh run download $r -R $R -n sound-$k -D $o || exit 1
for p in 0 1 2 3 4 5 6 7; do gh run download $r -R $R -n piece-$k-$p -D /tmp/pc_$n || { echo "piece $p missing"; exit 1; }; done
mv /tmp/pc_$n/v_*.mp4 $o/; rm -rf /tmp/pc_$n
python3 -c "
import make,os
for i in make.wide('$k'):
    p='$o/v_%05d.mp4'%i
    if os.path.exists(p): os.remove(p); print('repair',i)"
python3 make.py fix $n --jobs 1 | tail -1; python3 make.py join $n | tail -2; python3 qa/film_check.py $k $o/video.mp4 $o/sheet.jpg | tee $o/check.txt; grep -q PASS $o/check.txt || exit 1
s=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $o/video.mp4); b=$(python3 -c "print(int(375*8388.608/$s-160))")
nice -n 5 ffmpeg -y -v error -i $o/video.mp4 -c:v libx264 -preset faster -tune animation -b:v ${b}k -maxrate 6000k -bufsize 12000k -c:a aac -b:a 160k -movflags +faststart -f mp4 $d/tmp.mp4 && mv $d/tmp.mp4 $d/light.mp4 && cp $o/captions.srt $d/ && rm -f $o/v_*.mp4 $o/video.mp4 && python3 ../w/up.py $n $(date -d "2026-12-31 +$3 days" +%F)
