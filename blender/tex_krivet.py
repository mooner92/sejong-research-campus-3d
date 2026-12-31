"""한국직업능력연구원 전시 화면(장식용 그래픽, 실제 수치 아님) → data/tex/krivet_*.jpg|png
하늘은 Poly Haven CC0 HDRI(assets/ph/hdri), 나머지는 전부 직접 그린 선"""
import math,random,os
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
R='/srv/campus/'; O=R+'data/tex/'
def glow(lay,r=(3,14,46),k=(.9,.55,.4)):
    """선 레이어 → 빛 번짐을 더한 float 배열"""
    a=np.asarray(lay,np.float32); o=a.copy(); w,h=lay.size
    for q,s in zip(r,k):
        d=max(1,q//4); z=lay.resize((w//d,h//d),Image.BILINEAR).filter(ImageFilter.GaussianBlur(q/d)).resize((w,h),Image.BILINEAR); o+=np.asarray(z,np.float32)*s
    return o
def sky(W,H,name,u0,u1,el0,el1,exp):
    """HDRI 의 방위 u0~u1, 고도 el0~el1(도)를 잘라 톤맵"""
    import bpy
    im=bpy.data.images.load(R+f'assets/ph/hdri/{name}.hdr'); w,h=im.size; a=np.empty(w*h*4,'f4'); im.pixels.foreach_get(a); a=a.reshape(h,w,4)[::-1,:,:3]
    y=(np.linspace(90-el1,90-el0,H)/180*h); x=(np.linspace(u0,u1,W)%1)*w; yi=np.clip(y.astype(int),0,h-2); xi=x.astype(int)%w; fy=(y-yi)[:,None,None]; fx=(x-x.astype(int))[None,:,None]
    g=lambda j,i:a[j][:,i]; b=(g(yi,xi)*(1-fx)+g(yi,(xi+1)%w)*fx)*(1-fy)+(g(yi+1,xi)*(1-fx)+g(yi+1,(xi+1)%w)*fx)*fy
    b=b*exp; b=b*(1+b/9)/(1+b); return np.clip(b,0,1)**(1/2.2)*255
def ell(d,cx,cy,rx,ry,c,w,a0=0,a1=360,n=90):
    p=[(cx+rx*math.cos(math.radians(a0+(a1-a0)*i/n)),cy+ry*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]; d.line(p,fill=c,width=w,joint='curve')
def disc(d,cx,cy,r0,r1,k,n,c,w,ph=0,sw=.35):
    """기울어진 날개바퀴: k=가로 눌림"""
    ell(d,cx,cy,r1*k,r1,c,w); ell(d,cx,cy,r0*k,r0,c,w)
    for i in range(n):
        a=i/n*6.2832+ph; q=[]
        for j in range(9): t=j/8; r=r0+(r1-r0)*t; b=a+sw*t**1.5; q.append((cx+r*k*math.cos(b),cy+r*math.sin(b)))
        d.line(q,fill=c,width=max(1,w-1),joint='curve')
def xr():
    """둥근 몰입형 화면 5200x1000: 구름 위 노을 + 엔진을 지나는 공기 흐름 + 분해된 엔진 투시선"""
    W,H=5200,1000; S=sky(W,H,'belfast_sunset_puresky',.30,.74,1.5,29,1.15); r=np.random.RandomState(3)
    yy=np.linspace(0,1,H)[:,None,None]; L=S@np.array([.3,.55,.15]); a,b=np.percentile(L,(2,98)); L=np.clip((L-a)/(b-a),0,1); t=np.clip(.50*L*(.35+.9*yy[...,0])+.52*yy[...,0]**1.7,0,1)*.93      # 구름 명암 → 남색·주황 노을
    P=np.array([[4,9,24],[12,30,64],[44,56,104],[150,74,92],[240,122,60],[255,206,140]],float); i=np.minimum((t*5).astype(int),4); f=(t*5-i)[...,None]; S=P[i]*(1-f)+P[i+1]*f
    fl=Image.new('RGB',(W,H)); d=ImageDraw.Draw(fl); cy=H*.52
    def col(u):
        a,b,c=np.array([90,190,255]),np.array([240,246,255]),np.array([255,112,28]); v=a+(b-a)*min(u/.42,1) if u<.42 else b+(c-b)*min((u-.42)/.3,1); return v
    for i in range(760):
        y0=r.uniform(-1.15,1.15); y0=math.copysign(abs(y0)**1.25,y0); ph=r.uniform(0,6.28); x0=int(r.uniform(-900,W-500)); L=int(r.uniform(700,2600)); p=[]; br=r.uniform(.10,.6)*(1-.35*abs(y0))
        for x in range(max(0,x0),min(W,x0+L),14):
            u=x/W; sq=1-.52*math.exp(-((u-.47)/.13)**2)+.35*max(0,u-.55); core=abs(y0)<.42; wav=.02*math.sin(u*22+ph)*(1 if u<.5 else 1.6); p.append((x,cy+H*.46*(y0*sq+wav+(0 if core else .05*math.sin(u*5+ph)))))
        if len(p)<4: continue
        n=len(p);
        for j in range(0,n-1,3):
            f=math.sin(math.pi*(j+1)/n); c=col(p[j][0]/W)*br*f; d.line(p[j:j+4],fill=tuple(int(q) for q in c),width=2 if br<.4 else 3)
    A=S+glow(fl,(2,10,40),(.6,.5,.45))
    ln=Image.new('RGB',(W,H)); d=ImageDraw.Draw(ln); ice,org,dim=(150,215,255),(255,130,40),(60,100,140)      # 분해된 엔진 투시도(양옆)
    for bx in(520,3900):
        X=[(0,60,330,24,org,.36),(210,120,215,30,ice,.3),(330,120,205,34,ice,.3),(440,120,195,38,ice,.3),(560,120,185,40,ice,.3),(720,90,190,0,org,.3),(860,120,210,40,org,.3),(960,120,235,40,org,.3)]
        d.line([(bx-160,cy),(bx+1120,cy)],fill=dim,width=2)
        for x,a,b,n,c,k in X:
            if n: disc(d,bx+x,cy,a,b,k,n,c,3,x*.01,.45 if n==24 else .22)
            else: [ell(d,bx+x+q,cy,q2*k,q2,c,2) for q in(0,26,52) for q2 in(a,b)]
        for y in(-365,365): d.line([(bx-60,cy+y),(bx+300,cy+y),(bx+1080,cy+y*.72)],fill=dim,width=2)
    for x in range(0,W,260):                                                                              # 위아래 눈금
        for y,s in((26,1),(H-26,-1)): d.line([(x,y),(x,y+s*16)],fill=dim,width=2); [d.line([(x+q,y),(x+q,y+s*7)],fill=(40,66,96),width=1) for q in range(26,260,26)]
    A=A*.92+glow(ln,(2,9,30),(.8,.6,.4)); Image.fromarray(np.clip(A,0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(.5)).save(O+'krivet_xr.jpg',quality=93)
def ui(name,kind):
    """작업대·조종 화면 1280x720"""
    W,H=1280,720; im=Image.new('RGB',(W,H),(9,12,16)); d=ImageDraw.Draw(im); r=random.Random(kind); org,ice,g=(255,122,36),(150,214,250),(46,56,68)
    for x in range(0,W,64): d.line((x,0,x,H),fill=(17,22,28))
    for y in range(0,H,64): d.line((0,y,W,y),fill=(17,22,28))
    if kind==0:      # 가공 경로
        for k in range(26): ell(d,470,360,36+k*15*(1+.0),(30+k*11),(org if k<15 else (92,70,54)),2,0,360)
        d.line([(470,360),(470+15*16,360-11*9)],fill=ice,width=4); d.ellipse((700,250,722,272),fill=ice)
        for i in range(9): y=80+i*64; d.rounded_rectangle((930,y,1210,y+40),6,fill=g); d.rounded_rectangle((930,y,930+int(280*r.uniform(.2,.95)),y+40),6,fill=org if i%4==0 else (86,104,122))
    elif kind==1:    # 엔진 단면
        cy=330
        for sg in(-1,1):
            d.line([(150,cy+sg*250),(330,cy+sg*262),(620,cy+sg*235),(800,cy+sg*170)],fill=ice,width=4); d.line([(300,cy+sg*105),(430,cy+sg*110),(640,cy+sg*74),(760,cy+sg*82),(840,cy+sg*96),(1010,cy+sg*140),(1110,cy+sg*96)],fill=ice,width=4)
            for i in range(3): d.line([(330+i*34,cy+sg*46),(326+i*34,cy+sg*102)],fill=ice,width=6)
            for i in range(9): d.line([(480+i*19,cy+sg*44),(478+i*19,cy+sg*(98-i*3))],fill=(210,228,240),width=4)
            d.rounded_rectangle((676,min(cy+sg*40,cy+sg*72),762,max(cy+sg*40,cy+sg*72)),12,fill=org)
            for i in range(6): d.line([(800+i*30,cy+sg*46),(800+i*30,cy+sg*(86+i*8))],fill=org,width=6)
            d.polygon([(212,cy+sg*52),(236,cy+sg*240),(262,cy+sg*240),(262,cy+sg*52)],outline=org,width=3)
        d.line([(120,cy),(1160,cy)],fill=(70,86,100),width=2); d.polygon([(130,cy),(212,cy-52),(212,cy+52)],outline=ice,width=3)
        p=[(60+i*11.8,660-46*math.sin(i*.16)**2*(1+.5*math.sin(i*.05))) for i in range(99)]; d.line(p,fill=org,width=4)
    else:            # 갈라지는 경로
        P=[(90,360)]; L=[(90,360,200,0)]
        def go(x,y,s,k):
            if k==5: d.ellipse((x-9,y-9,x+9,y+9),fill=org); return
            for q in(-1,1):
                x2,y2=x+215,y+q*s*(1+r.uniform(-.18,.18)); c=[(x+(x2-x)*t/20,y+(y2-y)*(3*(t/20)**2-2*(t/20)**3)) for t in range(21)]; d.line(c,fill=[(255,238,214),(255,214,160),(255,176,96),(255,146,60),org][k],width=9-k*2+1,joint='curve'); go(x2,y2,s*.5,k+1)
        go(90,360,165,0)
    im=im.convert('RGB'); a=np.clip(glow(im,(3,12),(.35,.25))-np.array([2,3,4]),0,255); Image.fromarray(a.astype('uint8')).save(O+name+'.png')
def holo(name,kind):
    """공중에 뜨는 반투명 안내 패널 1000x700 (밝기 = 불투명도)"""
    W,H=1000,700; im=Image.new('RGB',(W,H)); d=ImageDraw.Draw(im); org,ice=(255,128,40),(150,216,255); r=random.Random(kind)
    for a,b in(((8,8),(150,8)),((8,8),(8,150)),((W-8,H-8),(W-150,H-8)),((W-8,H-8),(W-8,H-150))): d.line([a,b],fill=org,width=7)
    d.rectangle((8,8,W-8,H-8),outline=(50,80,104),width=2)
    if kind==0: disc(d,360,350,60,285,1,24,ice,4,0,.5); ell(d,360,350,310,310,org,5,-70,40); [d.rounded_rectangle((730,120+i*74,730+int(210*r.uniform(.35,1)),146+i*74),8,fill=org if i==2 else (92,140,172)) for i in range(7)]
    else:
        for i in range(9): x=150+i*84; disc(d,x,350,60+i*3,230-i*13,.3,26,ice if i<6 else org,3,i,.2)
        d.line([(60,350),(940,350)],fill=(90,130,160),width=3)
    Image.fromarray(np.clip(glow(im,(3,12),(.6,.4)),0,255).astype('uint8')).save(O+name+'.png')
if __name__=='__main__':
    os.makedirs(O,exist_ok=True); xr(); ui('krivet_ui0',0); ui('krivet_ui1',1); ui('krivet_ui2',2); holo('krivet_holo0',0); holo('krivet_holo1',1); print([f for f in sorted(os.listdir(O)) if f.startswith('krivet')])
