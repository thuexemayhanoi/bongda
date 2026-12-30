"rec.py N ID : writes an uploaded film to films/youtube.json (one a day at 20:00 New York, in posting order); a 4th word = the thumbnail is still missing"
import json,sys,datetime as D
n,i=int(sys.argv[1]),sys.argv[2]; p='/home/claude/bongda/films/youtube.json'; Y=[y for y in json.load(open(p)) if y['number']!=n]
o=int(sys.argv[3]); d=json.load(open(f'/home/claude/bongda/films/seo/{n:03}.json')); day=D.date(2026,12,31)+D.timedelta(o-1)
Y.append(dict(order=o,number=n,youtube=i,title=d['title'],public=f'{day}T20:00:00-05:00',playlist=d['playlist'],thumbnail=len(sys.argv)<5,subtitles='en-US',scheduled=True)); Y.sort(key=lambda y:y['order']); json.dump(Y,open(p,'w'),indent=1,ensure_ascii=False); print(Y[-1])
