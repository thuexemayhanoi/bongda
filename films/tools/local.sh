#!/bin/bash
# local.sh RUN N ORDER [SOUNDRUN] : when GitHub is full - takes drawn pieces of RUN (and sound and repaired captions of SOUNDRUN), repairs what is left here, joins, checks, makes pack.mp4
cd /home/claude/bongda; r=$1; q=${4:-$1}; n=$(printf %03d $((10#$2))); k=$(ls matches | grep ^$n-); o=out/$k; d=out/up/$n; mkdir -p $o $d; R=thuexemayhanoi/bongda
[ -s $d/light.mp4 ] || {
[ -s $o/sound.wav ] || gh run download $q -R $R -n sound-$k -D $o || exit 1
for p in 0 1 2 3 4 5 6 7; do gh run download $r -R $R -n piece-$k-$p -D /tmp/pc_$n || { echo "piece $p missing"; exit 1; }; done
mv /tmp/pc_$n/v_*.mp4 $o/; rm -rf /tmp/pc_$n
python3 -c "
import make,os
for i in make.wide('$k'):
    p='$o/v_%05d.mp4'%i
    if os.path.exists(p): os.remove(p); print('repair',i,end=' ')"
[ $q = $r ] || { gh run download $q -R $R -n fix-$k -D /tmp/fx_$n && mv /tmp/fx_$n/v_*.mp4 $o/; }
python3 make.py fix $n --jobs 1 | tail -1; python3 make.py join $n | tail -2; python3 qa/film_check.py $k $o/video.mp4 $o/sheet.jpg | tee $o/check.txt; grep -q PASS $o/check.txt || exit 1
python3 scripts/light.py $o/video.mp4 $d/light.mp4 && cp $o/captions.srt $d/ && rm -f $o/v_*.mp4 $o/video.mp4; }
python3 ../w/up.py $n $(date -d "2026-12-31 +$3 days" +%F)
