"sheet.py N... : ground, line-ups, one goal, the end and three thumbs of each film on one picture"
import sys,glob
from PIL import Image
W,H=330,186; rows=[]
for n in sys.argv[1:]:
    k=glob.glob(f'/home/claude/bongda/out/look/{int(n):03}-*')[0]; im=Image.open(k+'/stills.jpg').convert('RGB'); w=im.width//4; h=round(w*9/16); m=im.height//h*4
    fr=[im.crop((i%4*w,i//4*h,i%4*w+w,i//4*h+h)) for i in range(m)]; fr=[f for f in fr if sum(f.resize((1,1)).getpixel((0,0)))>12]
    pick=[1,5,len(fr)*6//10,len(fr)-1]; T=[fr[i] for i in pick]+[Image.open(k+f'/thumb_{i}.jpg') for i in (1,2)]
    r=Image.new('RGB',(W*6,H)); [r.paste(t.resize((W,H)),(W*i,0)) for i,t in enumerate(T)]; rows.append(r)
o=Image.new('RGB',(W*6,H*len(rows))); [o.paste(r,(0,H*i)) for i,r in enumerate(rows)]; o.save('/tmp/sheet.jpg',quality=82)
