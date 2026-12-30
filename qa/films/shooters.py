"python3 qa/films/shooters.py [numbers]: who takes every shot in the picture, next to the words. A line with WRONG must be looked at"
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(ROOT); sys.path[:0] = [ROOT, ROOT + "/scripts"]
import sys, os, json, glob, re
from engine import films, reel
from multiprocessing import Pool
def one(p):
    key=p.split('/')[1]; S=json.load(open(p)); r=reel.Reel(films.parse(key)); m=getattr(r,'m',None) or r.match; o=[]
    for q in m.mark:
        if q['kind']!='shot': continue
        e=q['e']; t=e['t']; n=m.person(q['k'],t)[0]; team=m.code[q['k']//11]
        L=' '.join(l['text'] for l in S['lines'] if t-7<l['start']<t+3.5 and l['basis']=='sourced')
        exp=e.get("player")
        flag="" if n==exp else "WRONG "+str(exp)
        if e['type']=='goal' and n!=e.get('player') and not e.get('own_goal'): flag='WRONG SCORER'
        o.append(f"{key[:3]} {e['minute']:>5} {e['type'][:9]:9} {q['out']:7} {team} {n:14} {flag:10} | {L[:230]}")
    return o
if __name__=='__main__':
    with Pool(2) as P:
        for o in P.imap(one, sorted(p for p in glob.glob('matches/[0-9][0-9][0-9]-*/script.json') if not sys.argv[1:] or p.split('/')[1][:3] in {f'{int(a):03}' for a in sys.argv[1:]})): print('\n'.join(o),flush=True)
