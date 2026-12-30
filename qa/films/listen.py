"python3 qa/films/listen.py 13 'Word|Word': records the lines with these words at their real speed and prints what the listener hears ('auto': one line for every name). BAD stops the film on GitHub"
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(ROOT); sys.path[:0] = [ROOT, ROOT + "/scripts"]
import sys, json, re, glob, subprocess, os, shutil
p=glob.glob(f'matches/{int(sys.argv[1]):03}-*/script.json')[0]; S=json.load(open(p)); d='/tmp/ln'+sys.argv[1]; shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
L=S['lines']; keep=set()
if sys.argv[2:3] in ([], ['auto']):  # the shortest line for every name of the line-ups, the bench and the referee
    F=json.load(open('films/films.json'))[S['key']]['lineups']; N=[q['name'] for t in F for q in t['starters']+t['subs']]+[t['coach'].split(' (')[0].split()[-1] for t in F]+[S['info']['referee'].split(' (')[0].split()[-1]]
    for n in N:
        h=sorted((len(l['text']),l['id']) for l in L if re.search(rf"\b{re.escape(n)}\b",l['text'])); keep|={h[0][1]} if h else set()
else: keep={l['id'] for l in L if re.search(rf"\b({sys.argv[2]})\b",l['text'])}
sys.path.insert(0,'scripts'); import voice as V
cfg=json.load(open('data/voices.json')); goals=[e['t'] for e in S['events'] if e['type']=='goal']
H={l['id']:dict(sig=V.signature(l,cfg['voices'][l['voice']],V.heat(l,goals),V.settings(S).get("say",{})),ok=True,seconds=1,heard='x',extra=[],tries=1) for l in L if l['id'] not in keep}
json.dump(H,open(d+'/heard.json','w'))
for k in H: open(f'{d}/{k}.wav','w').close()
for n in ('goal','go'):
    for i in range(20): open(f'{d}/crowd_{n}_{i}.wav','w').close()
subprocess.run(['python3','scripts/voice.py',p,d],capture_output=True)
H=json.load(open(d+'/heard.json'))
for l in L:
    if l['id'] in keep: q=H[l['id']]; print('ok ' if q['ok'] else 'BAD',q['tries'],l['id'],l['text'][:110],'=>',q['heard'][:110])
