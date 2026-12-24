"""20 second demo match, fictional teams.  python3 demo/film.py still 7.9 14.3   |   python3 demo/film.py seg 0..5

All motion is data: KEY holds (time, x, y) waypoints per player, ballp() the ball, SH the camera cuts.
"""
import json,os,sys,subprocess,math,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(HERE,".."))
from engine import stickball as eng
from engine.stickball import *
eng.NAMES=("ORANGE","BLUE")
from scipy.interpolate import PchipInterpolator as PI
from scipy.ndimage import gaussian_filter1d as G1
pi=math.pi
ss=lambda x,a=0,b=1:(lambda q:q*q*(3-2*q))(min(1,max(0,(x-a)/(b-a))))
env=lambda t,a,b,c,d:ss(t,a,b)*(1-ss(t,c,d))
KEY={
('A',6):[(-1,4,-1),(.9,9,-3),(3,16,-2),(6,27,0),(8,31,2),(9.6,33,5),(12.7,36,33),(14.6,40.2,30.4),(20,40.4,30.2)],
('A',8):[(-1,10,-20),(.9,14,-21.5),(1.8,17,-21),(3.2,23.2,-20.3),(3.9,26.6,-19.8),(4.3,28.8,-22),(5.2,34.6,-24.6),(6.3,40.6,-24),(7,42.4,-23),(9.6,43,-12),(12.7,38.8,31.4),(14.2,42.4,28.4),(20,42.6,28.2)],
('A',9):[(-1,18,4),(2,26,5),(5,36,6),(6.7,41,2.4),(7.55,43.4,.1),(8.4,44.0,0),(9.6,44.0,0),(12.4,48,33),(13.1,46.6,29.6),(14.1,45.7,25.4),(20,45.7,25.2)],
('A',10):[(-1,10,8),(3,20,7),(6,32,9),(7.9,38,9.5),(9.6,41,7),(12.7,52,32.5),(14.4,48.6,28.6),(20,48.4,28.4)],
('A',7):[(-1,14,24),(3,26,23),(6,38,19),(7.9,44,14),(9.6,46,11),(12.7,55,33),(14.7,50.6,30.6),(20,50.4,30.4)],
('A',2):[(-1,-8,-22),(3,2,-20),(8,14,-18),(20,20,-10)],
('B',3):[(-1,28,-12),(1.8,30.5,-16),(3.4,32,-18.8),(3.95,31,-19.5),(4.5,29.4,-20.3),(5,28.9,-20.5),(20,28.8,-20.4)],
('B',4):[(-1,22,6.5),(3,30,7.5),(6,38,5.5),(7.6,40.2,3.2),(8.4,40.6,3),(20,41,3.4)],
('B',5):[(-1,30,0),(3,37,-1),(6,45,3),(7.9,48.6,5.4),(8.6,49.4,5),(20,49.2,5)],
('B',2):[(-1,20,21),(3,31,20),(6,41,17),(7.9,46,12.5),(9,47,11),(20,47,11)],
('B',6):[(-1,8,2),(3,18,1),(6,29,3),(8,34,5),(9.2,35.5,5.5),(20,35.6,5.6)],
('B',8):[(-1,2,10),(4,14,12),(8,26,12),(20,28,12)],
('KB',1):[(-1,51,-.5),(4,51,-1.6),(6.3,51.2,-1.4),(7.4,51.3,.5),(8.0,51.4,.35),(8.42,51.6,-1.55),(8.7,51.8,-2.1),(20,51.8,-2.1)]}
DT=1/120;T=np.arange(-1,20,DT);TR={}
for k,K in KEY.items():
    K=np.array(K);x=G1(PI(K[:,0],K[:,1])(T),14);y=G1(PI(K[:,0],K[:,2])(T),14)
    vx,vy=np.gradient(x,DT),np.gradient(y,DT);v=np.hypot(vx,vy)
    h=np.unwrap(np.arctan2(vy,vx));good=v>.7
    h=np.interp(T,T[good],h[good]);h=G1(h,12)
    TR[k]=dict(x=x,y=y,v=G1(v,10),h=h,ph=np.cumsum(v*DT)/(.62*S)*1.0+k[1]*1.3)
def at(k,t):
    q=TR[k];return {n:float(np.interp(t,T,a)) for n,a in q.items()}
def mix(a,b,w):
    if w<=0:return a
    a={**D,**a};b={**D,**b};o={}
    for k in set(a)|set(b):
        p,q=a.get(k,0),b.get(k,0)
        o[k]=(None if (p is None and q is None) else (p if q is None else q if p is None else p+(q-p)*w))
    return o
def keyed(t,ks):
    t0,p0=ks[0]
    if t<=t0:return p0
    for (a,p),(b,q) in zip(ks,ks[1:]):
        if t<=b:return mix(p,q,ss(t,a,b))
    return ks[-1][1]
KICK=[(-.24,dict(hR=-.95,kR=1.6,hL=.15,kL=.3,lean=.05,sL=.9,eL=.5,sR=-.6,eR=.4,bL=.6)),(0,dict(hR=.55,kR=.12,hL=-.12,kL=.25,lean=-.08,sL=-.5,eL=.5,sR=.6,eR=.5,bL=.6)),(.24,dict(hR=1.25,kR=.25,hL=-.25,kL=.15,lean=-.05,sL=-.7,eL=.4,sR=.8,eR=.5,bL=.5))]
SL=dict(lean=-.95,hR=1.5,kR=.03,hL=1.4,kL=2.85,aR=.1,sL=-1.5,eL=.2,bL=.35,sR=1.2,eR=.3,bR=.7,hx=.5,ptL=1.3)
BK=[(7.42,dict(hL=.75,kL=1.3,hR=.75,kR=1.3,lean=.35,sL=-1.1,eL=.3,sR=-1.1,eR=.3,z=.98)),
    (7.62,dict(pitch=-.5,hL=1.5,kL=.7,hR=-.1,kR=.7,sL=1.4,eL=.4,sR=1.4,eR=.4,bL=.6,bR=.6,z=1.5)),
    (7.78,dict(pitch=-1.25,hL=1.9,kL=.25,hR=.3,kR=1.3,sL=.2,eL=.2,sR=.2,eR=.2,bL=1.,bR=1.,z=1.95,hx=.3)),
    (7.9,dict(pitch=-1.75,lean=.15,hR=1.75,kR=.05,hL=.5,kL=1.25,sL=-.5,eL=.1,bL=1.1,sR=-.6,eR=.1,bR=1.,z=2.02,hx=.35)),
    (8.1,dict(pitch=-1.95,lean=.2,hR=2.1,kR=.3,hL=.6,kL=1.0,sL=-.7,eL=.1,bL=1.,sR=-.7,eR=.1,bR=1.,z=1.5,hx=.4)),
    (8.38,dict(pitch=-1.55,lean=.1,hR=1.3,kR=.8,hL=.9,kL=1.3,sL=-.2,eL=.2,bL=1.2,sR=-.2,eR=.2,bR=1.2,z=.24,hx=.35)),
    (8.75,dict(pitch=-1.52,hR=.5,kR=1.1,hL=.75,kL=1.5,sL=.2,eL=.3,bL=1.3,sR=.2,eR=.3,bR=1.3,z=.2,hx=.3)),
    (9.15,dict(pitch=-1.2,lean=.55,hR=1.2,kR=1.3,hL=1.35,kL=1.5,sL=2.6,eL=.2,bL=.35,sR=2.6,eR=.2,bR=.35,z=.22)),
    (9.8,dict(pitch=-.9,lean=.65,hR=1.2,kR=1.5,hL=1.35,kL=1.7,sL=2.9,eL=.1,bL=.4,sR=2.9,eR=.1,bR=.4,z=.24))]
RD=dict(hL=.55,kL=1.0,hR=.55,kR=1.0,aL=.3,aR=.3,lean=.35,sL=.7,eL=.7,sR=.7,eR=.7,bL=.7,bR=.7,z=None)
DV=[(7.98,RD),(8.14,dict(roll=-.55,hL=.1,kL=.2,hR=.8,kR=1.3,sL=2.3,eL=.3,sR=2.3,eR=.3,z=1.2)),
    (8.4,dict(roll=-1.15,lean=.05,hL=-.15,kL=.25,hR=.5,kR=.9,sL=2.85,eL=.08,bL=.1,sR=2.95,eR=.08,bR=.12,z=1.38)),
    (8.72,dict(roll=-1.5,hL=.3,kL=.5,hR=.5,kR=.8,sL=2.7,eL=.2,sR=2.7,eR=.2,z=.3)),(9.1,dict(roll=-1.5,hL=.6,kL=1.1,hR=.7,kR=1.2,sL=2.2,eL=1.4,sR=2.2,eR=1.4,z=.27))]
KN=dict(lean=-.32,hL=.25,kL=2.0,hR=.12,kR=1.95,aL=.28,aR=.28,sL=.25,eL=.25,bL=1.95,sR=.25,eR=.25,bR=1.95,hx=-.12,ptL=1.45,ptR=1.45)
HEAD=dict(sL=2.35,eL=1.75,bL=.75,sR=2.35,eR=1.75,bR=.75,hL=.05,kL=.1,hR=-.05,kR=.1,lean=.08)
FOOT=None
def state(t):
    P=[]
    for (tm,n) in KEY:
        q=at((tm,n),t);h=q['h'];v=q['v'];pose=run(q['ph'],v);emo='focus'
        if v<.8:pose=mix(pose,dict(lean=.08+.03*math.sin(t*3+n),hL=.14,kL=.3,hR=-.06,kR=.25,aL=.12,aR=.12,sL=.15,sR=.1,eL=.6,eR=.6,bL=.3,bR=.3),1-v/.8)
        if (tm,n)==('A',6):
            w=env(t,.5,.72,1.1,1.4);pose=mix(pose,keyed(t-.9,KICK),w);h-=.75*env(t,.3,.75,1.1,1.6)
        if (tm,n)==('A',8):
            w=env(t,5.9,6.1,6.5,6.8);pose=mix(pose,keyed(t-6.3,KICK),w);h+=(1.25-0)*env(t,5.6,6.15,6.7,7.4)
            w=env(t,3.75,3.95,4.15,4.35);pose=mix(pose,{**pose,'lean':.1,'roll':.32,'hR':.7,'kR':.5,'bL':.9,'bR':.9},w)
        if (tm,n)==('A',9):
            if 7.0<t<10:h=h*(1-ss(t,7.1,7.5))+pi*ss(t,7.1,7.5) if h>=-.5 else h
            if 7.0<t<10.5:h=pi*ss(t,7.05,7.5)+(1-ss(t,7.05,7.5))*-.85
            if 7.2<t<10.5:pose=mix(pose,keyed(t,BK),ss(t,7.25,7.45))
            if t>12:pose=mix(pose,{**KN,'bL':1.95+.18*math.sin(t*9),'bR':1.95-.18*math.sin(t*9)},ss(t,13.05,13.3));h=-pi/2+.1
            if t>8.6:emo='joy'
        if (tm,n)==('B',3):
            if t<3.6:h=h+0
            w=ss(t,3.85,4.1);pose=mix(pose,SL,w)
            h=h*(1-ss(t,3.4,3.8))+(-pi+.45)*ss(t,3.4,3.8) if h<0 else h*(1-ss(t,3.4,3.8))+(pi+.45)*ss(t,3.4,3.8)
            if t>3.9:emo='fear'
        if tm=='KB':
            h=pi-.25+ .25*ss(t,6.6,7.4)*1.0;pose=mix(pose,RD,ss(t,5,6));
            if t>7.98:pose=keyed(t,DV);
            if t>7.9:emo='fear'
        if tm=='B' and n!=3 and t>7.7:
            emo='fear';pose=mix(pose,HEAD,ss(t,8.7+.08*n,9.1+.08*n))
        if tm=='A' and n not in(9,) and t>8.5:
            emo='joy';w=ss(t,8.55+.05*n,8.8+.05*n);wb=.18*math.sin(t*10+n)
            pose=mix(pose,{**pose,'sL':2.7+wb,'eL':.25,'sR':2.6-wb,'eR':.35,'bL':.4,'bR':.4},w)
            if t>13.8 and n!=2:
                hop=ss(t,14,14.6);j=abs(math.sin(t*6.2+n*1.1));b=1-ss(j,0,.35)
                pose=mix(pose,{'hL':.12+.45*b,'kL':.2+.9*b,'hR':.02+.45*b,'kR':.25+.9*b,'lean':.05+.15*b,'sL':2.75+wb,'eL':.2,'sR':2.65-wb,'eR':.3,'bL':.4,'bR':.4,'hop':.5*j},hop)
                h=h*(1-hop)+hop*(math.atan2(22-q['y'],45.6-q['x']))
        P.append(dict(t=tm,n=n,x=q['x'],y=q['y'],h=h,pose=pose,emo=emo))
    return P
def lerp(a,b,k):return np.array(a,float)+(np.array(b,float)-np.array(a,float))*k
def drib(k,t):
    q=at(k,t);d=.8+.5*abs(math.sin(q['ph']*.5+.6));return np.array([q['x']+d*math.cos(q['h']),q['y']+d*math.sin(q['h']),.2])
KP=skel([p for p in state(7.9) if p['t']=='A' and p['n']==9][0])['toR'].copy()
_q=at(('A',8),6.3);CR=np.array([_q['x']+.35,_q['y']+.85,.2])
TG=np.array([54.35,-2.75,2.35])
def ballp(t):
    if t<.9:return lerp(drib(('A',6),t),drib(('A',6),.9),ss(t,.7,.9))
    if t<1.8:
        k=(t-.9)/.9;k=k*(1.25-.25*k);p=lerp(drib(('A',6),.9),drib(('A',8),1.8),k);p[2]=.2+.5*4*k*(1-k)*.5;return p
    if t<6.3:return lerp(drib(('A',8),t),CR,ss(t,5.95,6.3))
    if t<7.9:
        k=(t-6.3)/1.6;p=lerp(CR,KP,k);p[2]+=4*3.1*k*(1-k);p[0]+=1.2*4*k*(1-k)*.5;return p
    if t<8.4:
        k=(t-7.9)/.5;p=lerp(KP,TG,k);p[1]+=.9*4*k*(1-k)*.5;p[2]+=.35*4*k*(1-k)*.5;return p
    d=t-8.4;x=TG[0]+.3*math.exp(-d*5)*math.sin(d*12);y=TG[1]+.35*min(d,1.2);z=TG[2]-4.6*d*d
    if z<.2:
        d0=math.sqrt((TG[2]-.2)/4.6);e=d-d0;z=.2+max(0,2.4*e-4.9*e*e)
    return np.array([x,y,z])
SH=[(0,3.7),(3.7,6.55),(6.55,9.5),(9.5,12.6),(12.6,17.3),(17.3,20)]
CAPS=[(l['start'],l['end'],l['caption']) for l in json.load(open(os.path.join(HERE,'script.json'),encoding='utf8'))['lines']]
sm=lambda f,t,w=.5:np.mean([f(t+d) for d in np.linspace(-w,w,9)],0)
def ck(sec):return f"{int(sec//60):02d}:{int(sec%60):02d}"
def tagbox(c,t):
    c.rectangle(W-64-300,54,300,62);c.set_source_rgb(1,.86,.2);c.fill();text(c,t,W-64-150,100,44,INK,al=.5)
def wipe(c,k):
    if not 0<k<1:return
    x=-900+k*(W+1800)
    for o,w,col in((-260,170,INK),(0,520,TEAM['A']['sh']),(400,150,YELLOW)):
        c.move_to(x+o-w/2-180,H);c.line_to(x+o+w/2-180,H);c.line_to(x+o+w/2+180,0);c.line_to(x+o-w/2+180,0);c.close_path();c.set_source_rgb(*col);c.fill()
def frame(v,out=None):
    i=max(j for j,(a,b) in enumerate(SH) if v>=a-1e-9);a,b=SH[i];u=(v-a)/(b-a);eng.TM=v
    cap=next((x[2] for x in CAPS if x[0]<=v<x[1]),None)
    kw=dict(cap=cap,energy=.25);wk=0
    if abs(v-12.6)<.3:wk=(v-12.3)/.6
    if abs(v-17.3)<.3:wk=(v-17.0)/.6
    big=None;tag=None
    st=v;clock=ck(88*60+v*6);eng.HA=0;hit=None
    def netamp(t):return math.exp(-2.6*(t-8.4))*(.35+.65*math.cos(11*(t-8.4))) if t>=8.4 else 0
    if i==0:
        q=sm(lambda t:ballp(max(-.9,t))[:2],v,.6);cam=Cam((8+q[0]*.45,-62,16),(q[0]*.92+3.5,1.5+.2*q[1],0),2850+300*ss(u));kw.update(hud=(1,1,clock))
    elif i==1:
        q=sm(lambda t:np.array([at(('A',8),t)['x'],at(('A',8),t)['y']]),v,.35)
        cam=Cam((q[0]-.6+1.4*u,q[1]-8.6,1.55+.2*u),(q[0]+1.9,q[1]+3,1.75),1430);kw.update(hud=(1,1,clock),dof=2.2,energy=.45)
    elif i==2:
        k=ss(v,7.2,8.35);cam=Cam(lerp((40.2,-9.4,1.15),(41.6,-8.6,1.25),ss(u)),lerp((43.4,2.2,2.6),(47.4,1.2,2.25),k),1230)
        kw.update(hud=(1 if v<8.9 else 2,1,clock),dof=2.0,energy=.5+.5*ss(v,8.35,8.7));eng.HA=netamp(v);hit=TG
        if v>8.4:kw['cam_shake']=1
    elif i==3:
        st=13.0+(v-a);cam=Cam(lerp((44.6,16.6,1.2),(45.2,17.8,1.15),ss(u)),(45.7,27,2.3),1290+120*u);k=v-a
        pop=1+.6*math.exp(-9*k)*math.cos(16*k) if k>0 else 1
        kw.update(hud=(2,1,"89:04"),dof=1.6,energy=1,confetti=True,conf_t=k,big=("GOAL!!!",1470,270,250,max(.05,min(1,k/.12))*pop,-.06+.02*math.sin(k*8)))
    elif i==4:
        st=7.35+(v-a)*.34;k=ss(st,7.95,8.4);cam=Cam(lerp((39.6,-6.4,.9),(46.8,-8.6,1.5),ss(u)),lerp((43.7,.2,2.35),(51.5,-1.5,1.75),k),1250+60*u)
        kw.update(dof=2.6,energy=.4+.6*ss(st,8.4,8.6));eng.TM=st;eng.HA=netamp(st);hit=TG;tag='REPLAY'
    else:
        st=15.5+(v-a);cam=Cam((24+4*u,-52+4*u,15+5*u),(33,24,5.5+.8*u),1180);k=ss(v,17.55,17.95)
        kw.update(energy=1,confetti=True,conf_t=(v-a)*.8+.3)
    P=state(st);bl=ballp(st) if i in(0,1,2,4) else None;tr=None
    if i in(2,4) and 7.95<st<8.42:tr=[ballp(x) for x in np.linspace(max(7.9,st-.16),st,12)]
    if kw.pop('cam_shake',0):
        e=math.exp(-4*(v-8.4))*.06;cam=Cam(cam.p,cam.p+cam.d+cam.r*e*.25*math.sin(v*61)+cam.u*e*.25*math.sin(v*47),cam.f)
    def over(c):
        if tag:tagbox(c,tag)
        if i==5:
            y=250-60*(1-k);c.push_group();c.rectangle(420,y,1080,250);c.set_source_rgba(.05,.05,.09,.93);c.fill();c.rectangle(420,y,540,14);c.set_source_rgb(*TEAM['A']['sh']);c.fill();c.rectangle(960,y,540,14);c.set_source_rgb(*TEAM['B']['sh']);c.fill()
            text(c,"FULL TIME",960,y+66,44,(1,.86,.2),al=.5);text(c,"ORANGE",620,y+184,82,WHITE,al=.5);text(c,"BLUE",1300,y+184,82,WHITE,al=.5);text(c,"2 - 1",960,y+200,118,WHITE,font="Anton",al=.5,bold=False)
            c.pop_group_to_source();c.paint_with_alpha(k)
        wipe(c,wk)
    return shot(cam,P,bl,out,hit=hit,trail=tr,over=over,**kw)
if __name__=='__main__':
    if sys.argv[1]=='still':
        os.makedirs('out',exist_ok=True)
        for x in sys.argv[2:]:frame(float(x),f'out/still_{float(x):05.2f}.jpg')
    else:
        i=int(sys.argv[2]);a,b=SH[i];n0,n1=round(a*30),round(b*30);os.makedirs('out',exist_ok=True);o=f'out/seg{i}.tmp.mp4'
        p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr0','-s','1920x1080','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','17','-preset','veryfast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','30000',o],stdin=subprocess.PIPE)
        for f in range(n0,n1):p.stdin.write(frame(f/30).tobytes())
        p.stdin.close();assert p.wait()==0;os.rename(o,f'out/seg{i}.mp4');print('seg',i,n1-n0)
