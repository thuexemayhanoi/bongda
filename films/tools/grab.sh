# grab.sh RUN : results of "Check films" -> /tmp/st_NNN.jpg, /tmp/thumbs.jpg, BAD lines
cd /home/claude/bongda; rm -rf out/look; mkdir -p out/look; gh run download $1 -R thuexemayhanoi/bongda -D out/look >/dev/null 2>&1
cd out/look; for d in look-*; do mv $d ${d#look-}; done
for k in */; do echo "== $k $(grep -c '^ok' $k/heard.txt) names ok, BAD: $(grep -c BAD $k/heard.txt)"; grep BAD $k/heard.txt | cut -c1-200; grep -h "RESULT\|FAIL\|WRONG\|BAD" $k/checks.txt | grep -v "RESULT PASS" | cut -c1-200; tail -1 $k/scenes.txt | cut -c1-150; done
python3 - <<'P'
from PIL import Image
import glob
K=sorted(glob.glob('*/')); W=Image.new('RGB',(3*480,len(K)*270))
for j,k in enumerate(K):
    for i in (1,2,3): W.paste(Image.open(f'{k}thumb_{i}.jpg').convert('RGB').resize((480,270)),((i-1)*480,j*270))
W.save('/tmp/thumbs.jpg',quality=80)
for k in K:
    im=Image.open(k+'stills.jpg'); im.resize((1500,int(im.size[1]*1500/im.size[0]))).save('/tmp/st_'+k[:3]+'.jpg',quality=80)
    try:
        im=Image.open(k+'scenes.jpg'); w=min(1500,im.size[0]); im.convert('RGB').resize((w,int(im.size[1]*w/im.size[0]))).save('/tmp/sc_'+k[:3]+'.jpg',quality=80); print('scenes',k,im.size)
    except Exception as e: print('no scenes',k)
P
