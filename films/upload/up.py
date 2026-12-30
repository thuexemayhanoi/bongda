"up.py N DATE : out/up/NNN/pack.mp4 = light.mp4 + a free box with everything the upload page needs; prints the sizes"
import base64,json,os,struct,sys
os.chdir('/home/claude/bongda'); n=int(sys.argv[1]); k=f'{n:03}'; d=json.load(open(f'films/seo/{k}.json')); o=f'out/up/{k}'
b=json.dumps(dict(lib=open('/home/claude/w/studio.js',encoding='utf8').read(),n=n,name=d['key']+'.mp4',title=d['title'],desc=d['description'],tags=d['tags'],list=d['playlist'],day=sys.argv[2],thumb=base64.b64encode(open(f'films/thumbs/{k}.jpg','rb').read()).decode(),srt=open(f'{o}/captions.srt',encoding='utf8').read())).encode()
v=open(f'{o}/light.mp4','rb').read(); assert len(b)<900000; b=b.ljust(900000)  # always the same size: the page asks for the last 900000 bytes
with open(f'{o}/pack.mp4','wb') as f: f.write(v); f.write(struct.pack('>I4s',len(b)+8,b'free')); f.write(b)
print(json.dumps(dict(path=os.path.abspath(f'{o}/pack.mp4'),sizeBytes=len(v)+8+len(b),contentType='video/mp4')),'video',len(v),'meta',len(b))
