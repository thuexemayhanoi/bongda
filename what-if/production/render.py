"""Isolated NQ series adapter. Uses existing read-only Offside drawing assets.
No edits to matches, films or shared engine. Source speech stays intact, CTA added once.
Run with the repo venv from root: .venv/bin/python what-if/production/render.py NQ43 --jobs 3.
"""
import os, sys, argparse, subprocess, json, re, pathlib, hashlib, difflib, math, time
from pathlib import Path
os.environ.setdefault('HF_HOME',str(Path(__file__).resolve().parents[1]/'.models'/'hf'))
os.environ.setdefault('OMP_NUM_THREADS','2')
os.environ.setdefault('OPENBLAS_NUM_THREADS','2')
os.environ.setdefault('MKL_NUM_THREADS','2')
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly, fftconvolve
from importlib.util import spec_from_file_location,module_from_spec
ROOT=Path(__file__).resolve().parents[2]; W=ROOT/'what-if'; OFF=ROOT/'offside'; F=OFF/'film'; MODELS=W/'.models'; OUT=ROOT/'out'/'what-if'
SR=48000
def load_module(name,p):
    spec=spec_from_file_location(name,p); m=module_from_spec(spec); spec.loader.exec_module(m); return m
sys.path.insert(0,str(ROOT/'scripts'))
from namegate import names
from check_script import problems
V=load_module('nq_voice',F/'voice.py')
MIX=load_module('nq_mix',F/'mix.py')
def run(*args,**kw):
    return subprocess.run(list(map(str,args)),check=True,**kw)
def read(p):
    return json.loads(Path(p).read_text())
def dump(p,o):
    Path(p).write_text(json.dumps(o,indent=2,ensure_ascii=False)+'\n')
def wrap(s):
    words=s.split(); out=[]; line=''
    for w in words:
        if line and len(line)+1+len(w)>16:out.append(line);line=w
        else:line=(line+' '+w).strip()
    if line:out.append(line)
    return '/'.join(out)
def split_words(text,n):
    words=text.split(); n=min(n,len(words)); cuts=[0]; total=len(words)
    for i in range(1,n):
        tgt=round(total*i/n); lo=max(cuts[-1]+1,tgt-3); hi=min(total-(n-i),tgt+3)
        if lo>hi:lo=hi
        best=min(range(lo,hi+1),key=lambda k:abs(k-tgt)-(2.0 if words[k-1].endswith(('.', '?','!')) else 0.8 if words[k-1].endswith((',', ';', ':')) else 0))
        cuts.append(best)
    cuts.append(total)
    return [' '.join(words[a:b]) for a,b in zip(cuts,cuts[1:])]
def compile_episode(id):
    p=W/id; source=read(p/'script.json'); mapping=read(p/'production-scenes.json')
    assert mapping['id']==id and source['id']==id
    assert len(mapping['scenes'])==len(source['scenes'])==7
    assert 4<=len(mapping['thumbnail_text'].split())<=5
    assert 150<=source['target_seconds']<=170
    assert all(2<=len(s['cuts'])<=4 for s in mapping['scenes'])
    work=OUT/id; work.mkdir(parents=True,exist_ok=True)
    title=source['title']+' | Football What If?'
    if len(title)>95:title=source['title']+' #Shorts'
    desc=mapping['description']; tags=mapping['tags']; thumb=wrap(mapping['thumbnail_text'].upper())
    assert not names(title) and not names(desc)
    hdr={'id':id,'title':title,'thumb':thumb,'hook':'FICTIONAL/FOOTBALL COMEDY','desc':desc,'tags':', '.join(tags),'pin':'What would you do in this football what-if?','rule':'Fictional football adventure','poster':mapping['poster'],'card':'no'}
    lines=[f'{k}: {v}' for k,v in hdr.items()]+['---']
    beats=[]
    for s,m in zip(source['scenes'],mapping['scenes']):
        assert s['scene']==m['scene']
        d=s['end_s']-s['start_s']; text=s['voiceover']
        if id=='NQ26':text=text.replace('When the commentator asked','When the reporter asked')
        if s['scene']==7:text+=' Subscribe to Stickman Goals for more football what-if stories.'
        for text0 in (text,):
            assert not problems(text0), (id,problems(text0))
        chunks=split_words(text,len(m['cuts']))
        assert len(chunks)==len(m['cuts'])
        # Proportional speech/cut spans, with brief space for action; same scripted scene boundary.
        weights=[max(1,len(c.split())) for c in chunks]; total=sum(weights); t=float(s['start_s'])
        for k,(cut,words,weight) in enumerate(zip(m['cuts'],chunks,weights)):
            end=float(s['end_s']) if k==len(chunks)-1 else t+d*weight/total
            visual=cut['visual'].strip()
            if s['scene']==7 and k==len(chunks)-1:
                visual+=' "SUBSCRIBE FOR MORE".y@0,145*1'
            sfx=cut.get('sfx') or ''
            if sfx:
                sfx=sfx.strip().lstrip('~')
                assert re.fullmatch('[ac]\\d+',sfx),sfx
                sound=('FAT' if sfx[0]=='a' else 'FTC')+'-'+sfx[1:].zfill(3)
                assert (OFF/'sound'/'files'/f'{sound}.ogg').exists(),sound
            lines.append(f'{visual} | '+(f'~{sfx} ' if sfx else '')+words)
            beats.append({'t0':round(t,3),'t1':round(end,3),'speech':words,'scene':s['scene']})
            t=end
    script=work/'adapter.txt'; script.write_text('\n'.join(lines)+'\n')
    run('node',F/'script.mjs',script,work/'plan.json')
    P=read(work/'plan.json'); assert len(P['beats'])==len(beats)
    assert all(len(b['segs'])==1 for b in P['beats']), 'unexpected speaker markers'
    for p,b in zip(P['beats'],beats):assert p['segs'][0]['text']==b['speech'],(p['segs'],b)
    dump(work/'beats.json',beats)
    return source,mapping,work,P,beats
def synth(source,work,P,beats):
    # One approved narration voice, no names shown or spoken. ASR each cut then exact alignment.
    from kokoro_onnx import Kokoro
    from faster_whisper import WhisperModel
    K=Kokoro(str(MODELS/'kokoro-v1.0.onnx'),str(MODELS/'voices-v1.0.bin'))
    voice=read(ROOT/'data'/'voices.json')['voices']['main']
    # Reuse the fully downloaded local ASR model; only fetch on first bootstrap.
    snapshots=MODELS/'hf'/'hub'/'models--Systran--faster-whisper-small.en'/'snapshots'
    local=next((p for p in sorted(snapshots.glob('*')) if (p/'model.bin').is_file() and (p/'tokenizer.json').is_file() and (p/'config.json').is_file()),None)
    E=WhisperModel(str(local) if local else 'small.en',device='cpu',compute_type='int8',cpu_threads=2,local_files_only=bool(local))
    track=np.zeros(round(source['target_seconds']*SR),np.float32); timing=[]; report=[]
    cache=work/'say'; cache.mkdir(exist_ok=True)
    def ear(x,sr):
        y=np.pad(resample_poly(x,2,3),(1600,6400)).astype(np.float32)
        return [(w.word.strip(),max(0,w.start-.1),max(.05,w.end-.1)) for seg in E.transcribe(y,beam_size=1,condition_on_previous_text=False,word_timestamps=True,language='en')[0] for w in seg.words]
    def ratio(text,heard):
        aliases={'messy':'messi','messi':'messi','pelé':'pele','pel':'pele','mbappé':'mbappe','mbapp':'mbappe','ronaldo':'ronaldo','ronaldoh':'ronaldo','neymar':'neymar','neymar':'neymar','zidane':'zidane','zidan':'zidane','beckham':'beckham','beckam':'beckham'}
        # Whisper often writes spoken single-digit numbers as digits; canonicalize
        # exact numeral equivalents without weakening the omission threshold.
        aliases.update({str(i):w for i,w in enumerate(('zero','one','two','three','four','five','six','seven','eight','nine','ten','eleven','twelve','thirteen','fourteen','fifteen','sixteen','seventeen','eighteen','nineteen','twenty'))})
        # Expand exact two-digit numbers into the same spoken token sequence.
        tens = {20:'twenty',30:'thirty',40:'forty',50:'fifty',60:'sixty',70:'seventy',80:'eighty',90:'ninety'}
        for i in range(21,100):
            aliases[str(i)] = tens[(i//10)*10] + (' ' + aliases[str(i%10)] if i%10 else '')
        import unicodedata
        def norm(w):
            k=V.bare(unicodedata.normalize('NFKD',w).encode('ascii','ignore').decode())
            return aliases.get(k,k)
        # Orthography only: a written hyphenated compound and the same
        # spoken words separated by spaces are equivalent, not omissions.
        def terms(s):
            return [token for w in re.split(r'[\s\-‐‑–]+',s) for token in norm(w).split()]
        return difflib.SequenceMatcher(None,terms(text),terms(' '.join(w[0] for w in heard)),autojunk=False).ratio()
    # Record one scene as a natural continuous read. Keep each visual cut
    # at its original approximate position, then move its boundary to speech.
    groups=[]
    for i,b in enumerate(beats):
        if not groups or b['scene']!=beats[groups[-1][0]]['scene']:groups.append([])
        groups[-1].append(i)
    for group in groups:
        first,last=group[0],group[-1]
        text=' '.join(beats[i]['speech'] for i in group)
        st,en=beats[first]['t0'],beats[last]['t1']; span=en-st
        key=hashlib.sha256(('scene-v2'+text+str(span)).encode()).hexdigest()[:16]
        pw=cache/(key+'.wav');pj=cache/(key+'.json')
        if pw.exists() and pj.exists():
            x,sr=sf.read(pw,dtype='float32');m=read(pj)
        else:
            best=None
            for speed in [0.94,1.00,0.88,1.06]:
                x,sr=K.create(text,voice=voice['voice'],lang=voice['lang'],speed=speed)
                x=V.cut(x,sr);H=ear(x,sr);rec=' '.join(h[0] for h in H);q=ratio(text,H);ex=V.extra(text,rec)
                cand=(bool(ex),-q)
                if best is None or cand<best[0]:best=(cand,x,sr,H,rec,q,ex,speed)
                if q>=.9 and not ex:break
            _,x,sr,H,rec,q,ex,speed=best
            # Do not treat phonetic spelling of a real football name as a new spoken word.
            # Hold material omissions/additions. All non-exact reads remain in the QA report.
            if q<.78 or (ex and q<.90):raise RuntimeError(f'ASR HOLD {source["id"]} scene {beats[first]["scene"]}: {q:.2f}; {text!r} != {rec!r}; extra {ex}')
            ww=V.align(text,H,len(x)/sr)
            m={'text':text,'heard':rec,'ratio':round(q,4),'extra':ex,'speed':speed,'words':ww}
            sf.write(pw,x,sr,subtype='PCM_16');dump(pj,m)
        d=len(x)/sr
        # Cut the actual voice at heard word boundaries. Preserve the text and give
        # action a real reaction pause after each shot.
        wordgroups=[];k=0
        for i in group:
            n=len([w for w in beats[i]['speech'].split() if re.search(r'[A-Za-z0-9]',w)])
            wordgroups.append(m['words'][k:k+n]);k+=n
        assert k==len(m['words']), (k,len(m['words']))
        bounds=[0.0]
        for j in range(1,len(wordgroups)):
            bounds.append((wordgroups[j-1][-1][2]+wordgroups[j][0][1])/2)
        bounds.append(d)
        # Each segment gets its natural time plus distributed animated reaction time.
        # Only when whole scene overflows, apply bounded tempo adjustment.
        max_speech=span-max(.3,len(group)*.15)
        stretch=max(1,d/max_speech)
        if stretch>1.35:raise RuntimeError(f'timing HOLD {source["id"]} scene {beats[first]["scene"]}: {d:.1f}s in {span:.1f}s')
        segments=[];all_lengths=[]
        for j in range(len(group)):
            q=x[round(bounds[j]*sr):round(bounds[j+1]*sr)]
            if stretch>1.001:
                z=run('ffmpeg','-v','error','-f','f32le','-ar',sr,'-ac',1,'-i','-','-af',f'atempo={stretch:.5f}','-f','f32le','-',input=q.astype('float32').tobytes(),capture_output=True)
                q=np.frombuffer(z.stdout,np.float32)
            segments.append(q);all_lengths.append(len(q)/sr)
        extra=max(0,span-sum(all_lengths))
        t=st
        for j,i in enumerate(group):
            b,p=beats[i],P['beats'][i];q=segments[j];d0=all_lengths[j]
            # Slightly more spare motion time in dialogue-heavy cuts.
            pause=extra*(.45/len(group)+.55*len(wordgroups[j])/k)
            t1=en if j==len(group)-1 else t+d0+pause
            offset=min(.12,max(.03,pause*.15));start=t+offset
            scale=d0/max(bounds[j+1]-bounds[j],.001)
            q=resample_poly(q,SR//sr,1).astype(np.float32)
            rms=np.sqrt(np.mean(q[np.abs(q)>.01]**2)) if np.any(np.abs(q)>.01) else .1
            q=np.clip(q*(.12/(rms+1e-6)),-1,1)
            a=round(start*SR);n=min(len(q),len(track)-a);track[a:a+n]+=q[:n]
            words=[[w,round(max(t,start+(a0-bounds[j])*scale),3),round(min(t1-.015,start+(e0-bounds[j])*scale),3),''] for w,a0,e0 in wordgroups[j]]
            items=[dict(it,t=round(t+.04,3)) for it in p['items'] if it['kind']!='lead']
            timing.append({'t0':round(t,3),'t1':round(t1,3),'words':words,'segs':[['',start,start+n/SR]],'items':items})
            t=t1
        report.append({'scene':beats[first]['scene'],'text':text,'heard':m['heard'],'ratio':m['ratio'],'extra':m['extra'],'duration':round(sum(all_lengths),3),'speed_factor':round(stretch,3)})
        print(source['id'],f'scene {beats[first]["scene"]}/7',f'ASR={m["ratio"]:.2f}',flush=True)
    sf.write(work/'voice.wav',track,SR,subtype='PCM_16')
    dump(work/'time.json',{'end':source['target_seconds'],'beats':timing,'loud':[]})
    dump(work/'asr.json',report)
def generate_srt(work,output):
    T=read(work/'time.json'); cues=[]
    for b in T['beats']:
        current=[]
        for w in b['words']:
            if current and (len(' '.join(x[0] for x in current+[w]))>53 or w[2]-current[0][1]>3.8 or current[-1][0].endswith(('.','?','!'))):
                cues.append(current);current=[]
            current.append(w)
        if current:cues.append(current)
    def st(t):
        ms=round(t*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
    lines=[]
    for j,c in enumerate(cues):
        a=c[0][1];z=min(c[-1][2]+.25,cues[j+1][0][1]-.03 if j+1<len(cues) else T['end']-.03)
        z=max(a+.07,z); s=' '.join(v[0] for v in c)
        if len(s)>30 and ' ' in s:
            pos=min((m.start() for m in re.finditer(' ',s)),key=lambda p:abs(p-len(s)/2));s=s[:pos]+'\n'+s[pos+1:]
        lines.append(f'{j+1}\n{st(a)} --> {st(z)}\n{s}\n')
    output.write_text('\n'.join(lines)+'\n')
    return len(cues)
def mix(work):
    # Use the checked-in original Offside beds/SFX. Replace only the slow numerical
    # convolution implementation in-memory with FFT; exact mix rules unchanged.
    MIX.np.convolve=lambda a,b,mode='full':np.maximum(fftconvolve(a,b,mode=mode),0)
    argv=sys.argv;sys.argv=['mix',str(work)]
    try:MIX.main()
    finally:sys.argv=argv
def seo(source,mapping,work,release):
    id=source['id'];title=read(work/'plan.json')['head']['title']
    tags=list(dict.fromkeys(mapping['tags']+['stickman goals','football what if','football animation','football shorts','soccer animation','football comedy']))
    assert len(', '.join(tags))<=480
    hashtags=['#Shorts','#Football','#StickmanGoals','#WhatIf','#FootballComedy']
    body=mapping['description']+'\n\nOriginal fictional animated story. AI narration; no real match footage or endorsement. Subscribe to Stickman Goals for more.\n\n'+' '.join(hashtags)
    d={'id':id,'title':title,'description':body,'keywords':tags,'tags':tags,'hashtags':hashtags,'thumbnail_text':mapping['thumbnail_text'],'category':'Sports','category_id':'17','language':'en-US','default_audio_language':'en-US','fictional':True,'ai_voice':True,'made_for_kids':False,'seconds':source['target_seconds'],'format':'1080x1920 30fps','schedule_time':'18:45 America/New_York','series':'Stickman Goals: What If?','video':id+'.mp4','thumbnail':id+'.jpg','subtitles':id+'.srt','related_match_year':source.get('related_match_year')}
    dump(release/(id+'.json'),d)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('id');ap.add_argument('--jobs',type=int,default=3);ap.add_argument('--compile',action='store_true');ap.add_argument('--voice-only',action='store_true');a=ap.parse_args()
    s,m,w,p,b=compile_episode(a.id);print(a.id,'compile PASS',len(b),flush=True)
    if a.compile:return
    release=OUT/'release'/a.id;release.mkdir(parents=True,exist_ok=True)
    if not (w/'time.json').exists() or not (w/'asr.json').exists():synth(s,w,p,b)
    count=generate_srt(w,release/(a.id+'.srt'));seo(s,m,w,release)
    run('node',F/'shoot.mjs',w,'--poster',release/(a.id+'.jpg'))
    run('node',F/'shoot.mjs',w,'--sheet',w/'sheet.jpg','2')
    if a.voice_only:return
    if not (w/'sound.wav').exists():mix(w)
    pic=w/'picture.mp4'
    if not pic.exists():run('node',F/'shoot.mjs',w,pic,'--jobs',a.jobs)
    out=release/(a.id+'.mp4')
    run('ffmpeg','-v','error','-y','-i',pic,'-i',w/'sound.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',out)
    QA=load_module('nq_qa',F/'make.py');r=QA.test('S'+a.id[2:],str(out));r['id']=a.id;r['srt_cues']=count;r['asr_mean']=round(np.mean([v['ratio'] for v in read(w/'asr.json')]),3)
    r['status']='TECH_PASS' if not r['problems'] else 'HOLD';dump(w/'test.json',r);print(json.dumps(r),flush=True)
    if r['problems']:raise SystemExit(1)
    # actual visual QA review is a separate release gate, never auto-label as human-approved.
if __name__=='__main__':main()
