"""국가과학기술연구회(NST) 화면용 그림. 전부 수식으로 만든 가상의 시각화: 플라스마 난류, 분류의 음영 사진, 안내대 화면 3장. python tex_nst.py
색은 은회색과 분홍빛으로 절제한다. 청록은 조형물의 플라스마와 불꽃에만 쓴다"""
import numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
TX='/srv/campus/data/tex/'; R=np.random.RandomState(12)
CY,RD=np.array([.74,.78,.82]),np.array([.80,.20,.42])
def div(v):
    """음수 분홍, 양수 은회색, 세기가 크면 흰색으로"""
    a=np.abs(v)[...,None]; c=np.where(v[...,None]>0,CY,RD); return np.clip(c*np.clip(a*1.15,0,1)**1.25+np.clip(a-.78,0,1)*1.9,0,1)
def save(a,n,**k): im=Image.fromarray((np.clip(a,0,1)*255).astype('uint8')); im.save(TX+n,**k); print(n,im.size)
def blur(a,r): return np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)),'f4')/255
def waves(rho,th,zeta,N=26,seed=3):
    """자이로운동론 난류를 닮은 장: 자기력선을 따라 늘어난 줄기 + 바깥쪽에서 커짐"""
    r=np.random.RandomState(seed); q=1.1+2.6*rho**2; t=th-.32*np.sin(th); f=0
    for i in range(N):
        n=r.randint(9,30); r0=r.uniform(.28,.98); w=r.uniform(.05,.13); s=r.uniform(-9,9); f=f+r.uniform(.5,1)*np.exp(-((rho-r0)/w)**2)*np.cos(n*q*t-n*zeta+s*(rho-r0)*6+r.uniform(0,6.28))
    return f*(.30+.70*((1+np.cos(th))/2)**1.3)*(1-np.exp(-((np.pi-np.abs(th))/.55)**2))
def turb(W=4096,H=1280):
    y,x=np.mgrid[0:H,0:W].astype('f4'); img=np.zeros((H,W,3),'f4'); img+=np.array([.010,.011,.014])
    # 오른쪽: 펼친 자기면(토로이달 x 폴로이달). 비스듬한 줄기가 흐른다
    z=x/H; t=(y/H-.5)*2*math.pi*.98; f=0; r=np.random.RandomState(8)
    for i in range(46): n=r.randint(5,26); f=f+r.uniform(.4,1)*np.cos(n*(1.9*(t-.3*np.sin(t))-z*1.55)+r.uniform(0,6.28)+1.6*np.sin(z*r.uniform(.6,2.4)+r.uniform(0,6)))
    f=f/5.2*(.20+.80*((1+np.cos(t))/2)**1.1); band=np.clip((x/W-.30)/.16,0,1); band=band*band*(3-2*band); v=div(f*.92)*(band*(1-.5*np.clip((x/W-.6)/.4,0,1)))[...,None]; img+=v*.42
    # 왼쪽: 단면
    cx,cy,a=W*.205,H*.5,H*.262; X,Y=(x-cx)/a,-(y-cy)/a/1.72; th=np.arctan2(Y,X+.42*Y*Y); rho=np.hypot(X+.42*Y*Y*.9,Y); g=waves(rho,th,.4)/1.55; m=np.clip((1.02-rho)/.02,0,1)*np.clip((rho-.16)/.12,0,1)
    core=np.exp(-(rho/.34)**2); hal=np.exp(-((rho-1.0)/.16)**2)
    keep=np.clip((rho-1.03)/.08,0,1)[...,None]; img=img*keep+div(g)*m[...,None]+core[...,None]*np.array([1.,.86,.92])*.80+hal[...,None]*RD*.22
    for q,wd,c,s in((1.045,.0055,[1,1,1],.8),(1.16,.004,CY,.34),(1.30,.004,CY,.20)): img+=(np.exp(-((rho-q)/wd)**2)[...,None])*np.array(c)*s
    img+=blur(img,26)*.55; save(img**.92,'nst_turb.jpg',quality=93,subsampling=0)
def soft(a,q):
    """가로세로 가우스 흐림(실수 배열)"""
    n=int(q*3)|1; k=np.exp(-(np.arange(-n,n+1)/q)**2/2); k/=k.sum(); f=lambda v:np.convolve(np.pad(v,n,'edge'),k,'valid'); return np.apply_along_axis(f,0,np.apply_along_axis(f,1,a)).astype('f4')
def jet(W=3072,H=1152):
    """슐리렌 음영 사진처럼 보이는 초음속 분류: 밀도가 바뀌는 곳만 밝고 어둡게 드러난다"""
    y,x=np.mgrid[0:H,0:W].astype('f4'); X=x/W*8.4-.9; s=y/H-.5; Xp=np.clip(X,0,9); r=np.abs(s)*2/.72; on=np.clip(X/.03,0,1)
    f=lambda a,b,sd:np.asarray(Image.fromarray((np.random.RandomState(sd).rand(a,b)*255).astype('uint8')).resize((W,H),Image.BICUBIC),'f4')/255-.5
    edge=.50*(1+.10*np.abs(np.sin(np.pi*Xp)))*(1+.05*Xp)+(f(10,70,1)*.16+f(24,170,2)*.10+f(60,420,3)*.05)*np.clip(Xp/5,0,1)**.8          # 물결치는 가장자리
    rho=0
    for k in range(8):                                    # 마디마다 엇갈리는 충격파
        u=X-(k+.5); d=math.exp(-k*.17); w=.012+.005*k; rho=rho+d*np.exp(-((r-np.abs(u)*.98)/w)**2)*np.exp(-(np.abs(u)/.42)**6)*1.0; rho=rho+d*1.3*np.exp(-((u-.02)/.03)**2-(r/.10)**4)
    ins=1/(1+np.exp(-np.clip((edge-r)/(.010+.010*Xp),-40,40))); tb=(f(90,420,4)+f(200,900,5)*.7+f(380,1500,6)*.4)*np.exp(-((r-edge)/(.04+.045*Xp))**2)*np.clip(Xp/1.2,0,1)
    rho=soft((rho*ins+ins*1.5+tb*.9)*on,2.2); gy,gx=np.gradient(rho); v=.34+.34*np.tanh((gy*.85+gx*.5)*13); v+=.10*ins*on*np.exp(-Xp*.2)
    rn=np.interp(X,[-.9,-.55,-.4,-.25,0],[.30,.30,.13,.28,.5]); v=np.where((r<rn+.05)*(X<=0)*(X>-.88),.03,v); v=v*np.clip(1-((X-3.)/5.)**2*.5-(s*1.7)**2*.45,0,1); img=v[...,None]*np.array([.98,.99,1.])
    img+=(np.exp(-(r/.15)**2)*on*np.exp(-Xp*.30))[...,None]*np.array([1.,.70,.60])*.22; save(np.clip(img,0,1),'nst_jet.jpg',quality=93,subsampling=0)
def ui(n,cap,W=1600,H=900):
    """안내대 화면: 조형물의 선 그림과 짧은 이름. 모형임을 밝힌다"""
    from PIL import ImageFont
    S=2; im=Image.new('RGB',(W*S,H*S),(13,15,18)); d=ImageDraw.Draw(im); Wt=(232,236,238); G=(120,128,134); D=(58,64,69); RR=(214,38,46); P=lambda *q:[v*S for v in q]; line=lambda p,c,w,cl=False:d.line([(x*S,y*S) for x,y in(p+[p[0]] if cl else p)],fill=c,width=int(w*S),joint='curve')
    if n==0:                                              # 토카막 단면
        for e in(-1,1):
            D_=lambda a,k,c0=0.,dl=.42:[(800+e*(c0+300+a*math.cos(t+dl*math.sin(t))),400-a*k*math.sin(t)) for t in np.linspace(0,2*math.pi,200)]
            line(D_(218,1.18,14),G,16,True); line(D_(160,1.42),RR,10,True); [line(D_(112*f,1.5),Wt if f==1 else D if i%2 else G,3 if f==1 else 2,True) for i,f in enumerate((1,.8,.6,.4,.2))]
            [d.rectangle(P(800+e*x-26,400+z-26,800+e*x+26,400+z+26),outline=G,width=3*S) for x,z in((150,-330),(150,330),(500,-300),(500,300),(610,-150),(610,150))]
        d.rectangle(P(752,120,848,680),outline=Wt,width=3*S); [line([(752,120+i*28),(848,120+i*28)],D,2) for i in range(1,20)]; line([(800,60),(800,740)],D,2)
    elif n==1:                                            # 엔진 단면
        z=np.linspace(0,1,120); r=np.interp(z,[0,.10,.18,.26,.32,.36,.42,.55,.75,1.],[84,96,96,80,48,42,70,140,200,232]); X=300+z*800
        for e in(-1,1): line([(x,390+e*q) for x,q in zip(X,r)],Wt,5); line([(x,390+e*(q+16)) for x,q in zip(X,r)],RR,7); [line([(300+u*800,390+e*(np.interp(u,z,r)+16)),(300+u*800,390+e*(np.interp(u,z,r)+40))],G,8) for u in(.46,.58,.70,.82,.94)]
        line([(300,300),(300,480)],Wt,8); [line([(1110+i*62,390-150*math.exp(-i*.2)),(1140+i*62,390),(1110+i*62,390+150*math.exp(-i*.2))],G if i%2 else Wt,3) for i in range(5)]; line([(220,390),(1440,390)],D,2); d.rounded_rectangle(P(330,560,620,650),20*S,outline=G,width=4*S); d.rounded_rectangle(P(650,575,860,635),16*S,outline=G,width=4*S); line([(300,390+90),(260,520),(260,605),(330,605)],G,6); line([(860,605),(950,605),(950,555)],G,6)
    else:                                                 # 원자 23개
        r=np.random.RandomState(21); f=[(x,y,z) for x in(-1,1) for y in(-1,1) for z in(-1,1)]+[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]; g=[(x,y,z) for x in(-1,1) for y in(-1,1) for z in(-1,1)]+[(0,0,0)]; pr=lambda p,cx,s:(cx+s*(p[0]*.86-p[1]*.5),390-s*(p[2]*.9+p[0]*.28+p[1]*.42)); A=[pr(p,560,170) for p in f]; B=[pr(p,1060,160) for p in g]
        for Q_,p in((A,f),(B,g)): [line([Q_[i],Q_[j]],G,4) for i in range(8) for j in range(i) if sum(a!=b for a,b in zip(p[i],p[j]))==1]
        [line([B[8],q],D,3) for q in B[:8]]; [line([A[i],B[j]],RR,9) for i,j in((4,0),(6,2),(7,3),(5,1))]; [d.ellipse(P(x-q,y-q,x+q,y+q),fill=(22,25,29),outline=Wt,width=4*S) for Q_ in(A,B) for i,(x,y) in enumerate(Q_) for q in(34 if i>7 else 25,)]
    f1=ImageFont.truetype('/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf',50*S); f2=ImageFont.truetype('/usr/share/fonts/truetype/nanum/NanumGothic.ttf',33*S); line([(90,770),(1510,770)],D,2); d.text(P(90,785),cap[0],font=f1,fill=Wt); d.text((1510*S-d.textlength(cap[1],font=f2),800*S),cap[1],font=f2,fill=G)
    im=im.resize((W,H),Image.LANCZOS); im.save(TX+f'nst_ui{n}.png'); print('ui',n)
if __name__=='__main__': turb(); jet(); ui(0,('핵융합 장치 절개 모형','연구를 상징한 창작 전시물')); ui(1,('로켓엔진 절개 모형','연구를 상징한 창작 전시물')); ui(2,('맞물린 두 결정, 원자 23개','융합연구를 상징한 창작 전시물'))
