"chat.py N ORDER : out/chat/ the four files of one film, numbered from 01 (order 21 of the channel plan = 01)"
import json,os,re,shutil,sys
os.chdir('/home/claude/bongda'); n=int(sys.argv[1]); d=json.load(open(f'films/seo/{n:03}.json')); os.makedirs('out/chat',exist_ok=True)
t=re.sub(r' +',' ',re.sub(r'[^A-Za-z0-9 ._-]','',re.sub(r'(: |\? |, )',' - ',d['title'].replace(' | Stickman Football','')))).strip(); a=f'out/chat/{int(sys.argv[2])-20:02} - {t}'
for x,y in ((f'out/up/{n:03}/light.mp4','.mp4'),(f'films/thumbs/{n:03}.jpg','.jpg'),(f'out/up/{n:03}/captions.srt','.srt')):
    if os.path.exists(a+y): os.remove(a+y)
    os.link(x,a+y) if y=='.mp4' else shutil.copy(x,a+y)
os.makedirs('films/srt',exist_ok=True); shutil.copy(f'out/up/{n:03}/captions.srt',f'films/srt/{n:03}.srt')
open(a+'.txt','w',encoding='utf8').write('\n'.join(['TIÊU ĐỀ:','',d['title'],'','','MÔ TẢ:','',d['description'],'','','THẺ:','',', '.join(d['tags']),'','','CÀI ĐẶT:','','Danh sách phát: '+d['playlist'],'Không dành cho trẻ em','Danh mục: Thể thao','Ngôn ngữ video và phụ đề: Tiếng Anh','']))
print(os.path.abspath(a))
