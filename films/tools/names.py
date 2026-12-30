"names.py N... : names of a film without a pronunciation"
import json,sys,re,glob
S=json.load(open('data/voices.json'))['say']|json.load(open('shootouts/say.json'))|json.load(open('films/say.json'))
for n in sys.argv[1:]:
    s=open(glob.glob(f'films/{int(n):03}.txt')[0]).read(); N=set()
    for l in s.split('\n'):
        if l[:3] in('xi ','sub'): N|={re.sub(r'^[\d-]+ |\*|\s*>.*','',q.strip()) for q in l.split(' ',1)[1].split(';')}
        if l[:5]=='team ': N.add(l.split('|')[2].strip())
        if l[:4]=='ref ': N.add(l[4:].split(' (')[0])
    print(n,'; '.join(sorted(x for x in N if not any(re.search(rf'\b{re.escape(k)}\b',x) for k in S))))
