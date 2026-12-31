"""밖에 여는 공개판 폴더 만들기: python3 publish.py [--nologo]
site/ 에서 페이지에 꼭 필요한 파일만 /srv/public 으로 옮긴다. 그림은 원본 그대로고, 영상은 kei_landing_web 에 같은 화질로 더 꼼꼼히 압축한 것(렌더 서버 web.sh)이 있으면 그것을 쓴다.
기관 로고도 넣는다(2026-12-31 사용자 확인). 빼려면 --nologo"""
import os,sys,shutil,json,hashlib,subprocess
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'site'); M='/srv/media'; OUT='/srv/public'; WEB='/srv/web'; big=0; sig=hashlib.md5(); LOGO='--nologo' not in sys.argv
NOTE='개인이 만든 비공식 소개 페이지입니다. 창작 3D 그래픽이며 실제 내부와 다릅니다.'
def put(a,b,link=True):
    os.makedirs(os.path.dirname(b),exist_ok=True); t=b+'.part'
    if os.path.exists(t): os.remove(t)
    if link and os.stat(a).st_dev==os.stat(os.path.dirname(b)).st_dev: os.link(a,t)
    else: shutil.copy2(a,t)
    os.replace(t,b)
want=set()
def add(a,rel): put(a,f'{OUT}/{rel}'); want.add(rel)
def text(rel,s): os.makedirs(os.path.dirname(f'{OUT}/{rel}') or OUT,exist_ok=True); open(f'{OUT}/{rel}.part','w').write(s); os.replace(f'{OUT}/{rel}.part',f'{OUT}/{rel}'); want.add(rel)
h=open(SRC+'/index.html').read(); a='창작 3D 그래픽이며 실제 내부와 다릅니다.'; assert h.count(a)==1; h=h.replace(a,NOTE)
if not LOGO: b='<script src="logos.js"></script>\n'; assert h.count(b)==1; h=h.replace(b,'')
text('index.html',h); text('robots.txt','User-agent: *\nDisallow: /\n')
for f in ['app.js','warp.js','scene.js','org.js','pubs.js','style.css','favicon.ico','icon.svg','icon-180.png','fonts/PretendardVariable.woff2','fonts/PRETENDARD-LICENSE.txt']+(['logos.js'] if LOGO else []): add(f'{SRC}/{f}',f)
m=json.loads(open(M+'/manifest.js').read().split('=',1)[1].strip().rstrip(';')); 
for b in 'ABCD': add(f'{M}/slab_{b}.jpg',f'media/slab_{b}.jpg')
for l in('dawn','day','dusk','night'):
    for n in m['stills']: add(f'{M}/{l}/{n}.jpg',f'media/{l}/{n}.jpg'); add(f'{M}/{l}/s/{n}.jpg',f'media/{l}/s/{n}.jpg')
    for n in m['clips']:
        for x in(n+'.mp4',n+'_r.mp4'):
            a=f'{M}/{l}/{x}'; w=f'{WEB}/{l}/{x}'
            if not os.path.exists(a): continue
            ok=os.path.exists(w) and os.path.getmtime(w)>=os.path.getmtime(a); big+=not ok; add(w if ok else a,f'media/{l}/{x}')
for w in sorted(want):
    if w.startswith('media/'): t=os.stat(f'{OUT}/{w}'); sig.update(f'{w}{t.st_size}{int(t.st_mtime)}'.encode())
m['v']=sig.hexdigest()[:8]; text('media/manifest.js','window.MEDIA='+json.dumps(m)+';\n')
# 글꼴: 페이지에 나오는 글자만 남긴다(2MB → 수백 KB). 굵기 조절은 그대로
if True:
    ch=set(''.join(open(f'{OUT}/{f}').read() for f in('index.html','app.js','scene.js','org.js','pubs.js')))|set(map(chr,range(32,127))); py='/tmp/campus/venv/bin/python'; o=f'{OUT}/fonts/PretendardVariable.woff2'
    r=subprocess.run([py,'-m','fontTools.subset',SRC+'/fonts/PretendardVariable.woff2','--unicodes='+','.join(f'{ord(c):X}' for c in ch if ord(c)>31),'--flavor=woff2','--layout-features=*','--output-file='+o+'.part'],capture_output=True,text=True)
    if r.returncode==0: os.replace(o+'.part',o)
    else: print('글꼴은 원본 그대로',r.stderr[-200:])
for r,_,F in os.walk(OUT):
    for f in F:
        p=os.path.join(r,f)
        if os.path.relpath(p,OUT) not in want: os.remove(p)
z=sum(os.path.getsize(f'{OUT}/{w}') for w in want); print(f'{len(want)}개 {z/1e9:.2f}GB, 다시 압축하지 않은 영상 {big}개, 판 {m["v"]}, 기관 로고',"있음" if LOGO else "없음")
