#!/bin/bash
# splice.sh RUN N ORDER : a drawn film from GitHub with its repaired caption pieces (make.py fix N, done here) -> light.mp4 -> pack.mp4
cd /home/claude/bongda; r=$1; n=$(printf %03d $((10#$2))); k=$(ls matches | grep ^$n-); d=out/up/$n; mkdir -p $d
[ -s $d/video.mp4 ] || gh run download $r -R thuexemayhanoi/bongda -n film-$k -D $d
python3 - $n $k <<'P'
import sys,glob,subprocess
n,k=sys.argv[1:]; d=f'out/up/{n}'; V=sorted(int(p[-9:-4]) for p in glob.glob(f'out/{k}/v_*.mp4')); L=[]; at=0
for v in V:
    if v*10>at: L.append(f"file 'video.mp4'\ninpoint {at}\noutpoint {v*10}\n")
    L.append(f"file '/home/claude/bongda/out/{k}/v_{v:05d}.mp4'\n"); at=v*10+10
L.append(f"file 'video.mp4'\ninpoint {at}\n"); open(d+'/list.txt','w').write(''.join(L)); print(V)
P
s=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $d/video.mp4); b=$(python3 -c "print(int(375*8388.608/$s-160))")
nice -n 12 ffmpeg -y -v error -f concat -safe 0 -i $d/list.txt -i $d/video.mp4 -map 0:v -map 1:a -c:v libx264 -preset faster -tune animation -b:v ${b}k -maxrate 6000k -bufsize 12000k -c:a aac -b:a 160k -movflags +faststart -f mp4 $d/tmp.mp4 && ffprobe -v error -count_packets -show_entries stream=codec_type,duration,nb_read_packets -of csv $d/tmp.mp4 $d/video.mp4 2>/dev/null; ffprobe -v error -show_entries stream=codec_type,duration,nb_frames -of csv $d/video.mp4
mv $d/tmp.mp4 $d/light.mp4 && python3 ../w/up.py $n $(date -d "2026-12-31 +$3 days" +%F)
