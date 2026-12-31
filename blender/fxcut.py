"""효과 시연 영상 편집: 빛줄기 전환 + 자막 → mp4.  venv/bin/python fxcut.py <글꼴.ttf> <출력.mp4> [미리보기 프레임들]"""
import sys,os,subprocess,re
import numpy as np
from PIL import Image,ImageDraw,ImageFont
src=open('/srv/campus/blender/fxdemo.py').read(); ns={}      # 시간표는 렌더 쪽과 같은 것을 쓴다
for l in re.findall(r"^(?:FPS=.*|T0=.*)$",src,re.M): exec(l,ns)
W_=float(re.search(r"\nW_=([\d.]+)|; W_=([\d.]+)",src).group(2)); i=src.index('def shown'); j=src.index('def need'); ns['W_']=W_; exec(src[i:j],ns); shown,FPS,N=ns['shown'],ns['FPS'],ns['N']
D='/srv/render/fxdemo/f/'; W,H=1600,900
CAP={('v',0):('','적용 전','건물과 나무만 있는 장면'),('v',1):('1/6','반복 배치','사람, 벤치, 바닥 조명, 관목을 채웁니다'),('v',2):('2/6','실측 재질','돌과 콘크리트의 결을 입힙니다'),('v',3):('3/6','바닥 반사','비 갠 뒤처럼 바닥에 건물이 비칩니다'),
 ('v',4):('4/6','빛 번짐','창문과 가로등 빛이 은은하게 번집니다'),('v',5):('5/6','공기 중 빛','멀리 있는 산과 건물에 공기가 낍니다'),('v',6):('6/6','색보정','그림자는 차갑게, 빛은 따뜻하게'),
 ('l','night'):('','밤',''),('l','dawn'):('','새벽',''),('l','day'):('','낮',''),('l','dusk'):('','노을','')}
def font(sz,wt): f=ImageFont.truetype(sys.argv[1],sz); f.set_variation_by_axes([wt]); return f
F1,F2,F3=font(27,600),font(72,760),font(31,480)
def load(v,i): return np.asarray(Image.open(f'{D}{v[0]}{v[1]}_{i:04d}.jpg').convert('RGB')).astype('f4')
def ease(u): return u*u*u*(u*(u*6-15)+10)
sh=np.clip(1-np.hypot((np.arange(W)[None]/W)/.62,(np.arange(H)[:,None]/H)/.52),0,1)[...,None]**.7*.66     # 왼쪽 위 글자 뒤를 살짝 어둡게
def text(im,v,a):
    if a<=0: return im
    L=Image.new('RGBA',(W,H),(255,255,255,0)); d=ImageDraw.Draw(L); n,t,s=CAP[v]; y=64
    if n: d.text((70,y),n,font=F1,fill=(255,255,255,215)); y+=40
    d.text((66,y),t,font=F2,fill=(255,255,255,255)); y+=100
    if s: d.text((70,y),s,font=F3,fill=(255,255,255,235))
    m=np.asarray(L).astype('f4'); al=m[...,3:]/255*a; return im*(1-al)+m[...,:3]*al
def frame(i):
    a,b,u=shown(i); B=load(b,i); x=W
    if a: x=ease(u)*W; A=load(a,i); m=np.clip(x-np.arange(W),0,1)[None,:,None]; im=A*(1-m)+B*m
    else: im=B
    im=im*(1-sh); im=text(im,b,min(1,max(0,(u-.45)/.4))) if a else text(im,b,1.); im=text(im,a,1-min(1,u/.4)) if a else im
    if a: q=np.abs(np.arange(W)-x); g=(np.exp(-(q/1.3)**2)*255+np.exp(-q/11)*95+np.exp(-q/60)*34)*min(1,u/.08,(1-u)/.08); im=im+g[None,:,None]*np.array([1,.93,.82],'f4')
    return Image.fromarray(np.clip(im,0,255).astype('uint8'))
if len(sys.argv)>3:
    os.makedirs(sys.argv[2],exist_ok=True); [frame(int(i)).save(f'{sys.argv[2]}/{int(i):04d}.jpg',quality=92) for i in sys.argv[3].split(',')]
else:
    from concurrent.futures import ThreadPoolExecutor as E
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','slow','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE)
    with E(8) as t:
        for k in range(0,N,32):
            for im in t.map(frame,range(k,min(N,k+32))): p.stdin.write(im.tobytes())
    p.stdin.close(); print('ffmpeg',p.wait(),N,'프레임',round(N/FPS,1),'초')
