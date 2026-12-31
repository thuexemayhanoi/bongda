"""thumbs.py : the missing thumbnails of films/youtube.json in one small file for the browser (YouTube takes only so many a day)

out/up/thumbs.mp4 = one second of black + a free box at the end with [{n, id, thumb}].  Send it like a film (send.sh), then on every
https://studio.youtube.com/video/<id>/edit : fetch the last BYTES of it, put the picture in input#file-loader, press Lưu (Save)."""
import base64, json, os, struct, subprocess
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); os.makedirs('out/up', exist_ok=True)
L = [dict(n=y['number'], id=y['youtube'], thumb=base64.b64encode(open(f"films/thumbs/{y['number']:03}.jpg", 'rb').read()).decode()) for y in json.load(open('films/youtube.json')) if y.get('thumbnail') is False]
o = 'out/up/thumbs.mp4'; subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'color=black:s=320x180:d=1', '-pix_fmt', 'yuv420p', o], check=True)
b = json.dumps(L).encode()
with open(o, 'ab') as f: f.write(struct.pack('>I4s', len(b) + 8, b'free') + b)
print(json.dumps(dict(path=os.path.abspath(o), sizeBytes=os.path.getsize(o), contentType='video/mp4')), 'BYTES', len(b), 'films', [q['n'] for q in L])
