"""한국보건사회연구원 화면 그림. 인구 수치는 국가데이터처(통계청) 장래인구추계 중위가정, KOSIS 인구로 보는 대한민국 공개 자료(1960~2075, 1세별 남녀)
python tex_kihasa.py [KOSIS populationPyramidData.json]  → 인자가 있으면 data/tex/kihasa_popdata.png(16비트, 값=명/16)부터 새로 만든다"""
import sys,json,math,random
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
O='/srv/campus/data/tex/'
def cmap(v,st):
    v=np.clip(v,0,1); c=np.array([[int(s[i:i+2],16) for i in(1,3,5)] for s in st],float); x=v*(len(st)-1); i=np.minimum(x.astype(int),len(st)-2); f=(x-i)[...,None]; return c[i]*(1-f)+c[i+1]*f
if len(sys.argv)>1:
    d=json.load(open(sys.argv[1]))['resultPyramidData']; A=np.zeros((2,101,116))
    for y in range(1960,2076):
        q=d[f'Y{y}']
        for s,k in enumerate(('manDtvalArry','femaleDtvlArry')):
            v=np.array([float(x) for x in q[k].replace(',','').split('|')]); n=len(v)
            if n<101:                       # 80세 이상 합계는 완만히 줄어드는 꼬리로 나눔
                lo,hi=.2,40.
                for _ in range(50):             # 79세 값에서 이어지도록 감소율을 찾음(합계는 그대로)
                    c=(lo+hi)/2; t=v[-2]*np.exp(-(np.arange(101-n+1)+1)/c); lo,hi=(c,hi) if t.sum()<v[-1] else (lo,c)
                v=np.concatenate([v[:-1],t])
            v=v[:101]; v[100]=min(v[100],v[99]*.75); A[s,:,y-1960]=v
    Image.fromarray(np.clip(A.reshape(202,116)/16,0,65535).astype('uint16')).save(O+'kihasa_popdata.png'); print('pop',A.sum((0,1))[[0,40,65,66,115]])
A=np.asarray(Image.open(O+'kihasa_popdata.png')).astype(float).reshape(2,101,116)*16; T=A.sum(0)
# 1) 연도(가로)×나이(세로) 인구 지도: 대각선으로 흐르는 띠가 한 세대의 일생
W,H=6144,1024; g=Image.fromarray((T[::-1]/T.max()).astype('float32')).resize((W,H),Image.BICUBIC); v=np.clip(np.asarray(g,float),0,1)
im=cmap(v**.92,['#120a1a','#2f1536','#6d2a56','#c2536c','#f28f78','#ffc894','#fff0cf']); im=Image.fromarray(np.clip(im,0,255).astype('uint8')); d=ImageDraw.Draw(im,'RGBA'); X=lambda y:(y-1960)/115*W; Y=lambda a:H-a/100*H
k=(v*11)%1; e=np.abs(k-.5)<.018; a=np.asarray(im,float); a[e]=a[e]*.72+np.array([255,236,214])*.28; im=Image.fromarray(a.astype('uint8')); d=ImageDraw.Draw(im,'RGBA')     # 등고선
r=random.Random(4)
for b in range(1862,2075,3):                # 세대선
    d.line([(X(b),Y(0)),(X(b+100),Y(100))],fill=(255,240,225,30),width=2)
for _ in range(520):                        # 세대를 따라 나이 드는 사람들(빛점)
    b=r.uniform(1880,2070); a_=r.uniform(0,95); y=b+a_
    if not 1960<y<2075: continue
    i,j=int(a_),int(y-1960)
    if r.random()>T[i,j]/T.max()*1.5: continue
    q=r.uniform(2,5); x_,y_=X(y),Y(a_)
    for s in range(14): d.line([(x_-s*7,y_+s*7*(H/100)/(W/115)),(x_-(s+1)*7,y_+(s+1)*7*(H/100)/(W/115))],fill=(255,250,235,150-s*10),width=3)
    d.ellipse((x_-q,y_-q,x_+q,y_+q),fill=(255,252,240,235))
im.filter(ImageFilter.GaussianBlur(.7)).save(O+'kihasa_lexis.jpg',quality=92)
# 2) 하루 24시간 돌봄 리듬: 원형 시계(장식용, 실제 수치 아님)
W,H=3400,960; yy,xx=np.mgrid[0:H,0:W]; bg=cmap(np.clip(.25+.35*np.sin(xx/W*3)*np.cos(yy/H*2),0,1),['#1a1220','#2a1a2e','#3a2436']); im=Image.fromarray(bg.astype('uint8')); S=1; d=ImageDraw.Draw(im,'RGBA'); r=random.Random(9)
P=['#f7b7a3','#f2cf9d','#b9d3ae','#8fc3b0','#e88f8f','#fff0d6']; hx=lambda s,a:tuple(int(s[i:i+2],16) for i in(1,3,5))+(a,)
for c in range(4):
    cx,cy=430+c*850,H/2
    for ring in range(9):
        R1=130+ring*31; t=0; d.ellipse((cx-R1-13,cy-R1-13,cx+R1+13,cy+R1+13),outline=(255,240,230,16),width=1)
        while t<24:
            w=r.uniform(.3,2.6); act=r.random()<(.75 if 7<t<21 else .3)*(1-.05*ring); 
            if act: d.arc((cx-R1-12,cy-R1-12,cx+R1+12,cy+R1+12),t*15-90,min(t+w,24)*15-91.2,fill=hx(P[(ring+int(w*2)+c)%6],225),width=23)
            t+=w
    for h in range(24): a=h*math.pi/12; q=(410,424 if h%6 else 440); d.line([(cx+q[0]*math.cos(a),cy+q[0]*math.sin(a)),(cx+q[1]*math.cos(a),cy+q[1]*math.sin(a))],fill=(255,240,230,130),width=3)
    n=[(cx+(95+18*math.sin(i*.9+c)+r.uniform(-8,8))*math.cos(i/60*6.283),cy+(95+18*math.sin(i*.9+c)+r.uniform(-8,8))*math.sin(i/60*6.283)) for i in range(60)]; d.polygon(n,fill=hx(P[c],70),outline=hx(P[c],255))
im.filter(ImageFilter.GaussianBlur(.6)).save(O+'kihasa_day.jpg',quality=93)
# 3) 책상 화면(1280×540): 인구 띠·생애 곡선
def base(w,h): y=np.linspace(0,1,h)[:,None,None]; return Image.fromarray(np.broadcast_to(np.array([30,20,34])*(1-y)+np.array([46,30,46])*y,(h,w,3)).astype('uint8').copy())
w,h=1280,540; im=base(w,h); d=ImageDraw.Draw(im,'RGBA')
for j,yr in enumerate((0,30,66,110)):
    x0=170+j*313; m=T.max()/2/125
    for a in range(0,101,2): y=h-50-a*4.4; l,q=A[0,a,yr]/m,A[1,a,yr]/m; d.rectangle((x0-3-l,y-7,x0-3,y),fill=(143,195,170,235)); d.rectangle((x0+3,y-7,x0+3+q,y),fill=(244,150,136,235))
im.save(O+'kihasa_scr1.png')
im=base(w,h); d=ImageDraw.Draw(im,'RGBA'); r=random.Random(3)
for i in range(26):
    c=hx(P[i%6],150); p=[]; k=r.uniform(.6,1.2); o=r.uniform(-.06,.06)
    for t in np.linspace(0,1,70): p.append((60+t*(w-120),h-70-(h-150)*k*(math.exp(-((t-.52)/.23)**2)*.85+.06+o+.02*math.sin(t*20+i))))
    d.line(p,fill=c,width=4,joint='curve')
im.save(O+'kihasa_scr2.png'); print('ok')
