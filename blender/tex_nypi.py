"""한국청소년정책연구원 전용 텍스처 생성: python tex_nypi.py [이름...] → data/tex/nypi_*.jpg|png (전부 절차적으로 그린 창작물)"""
import sys,math,random
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
OUT='/srv/campus/data/tex/'
STOPS=[(0,'#1733d6'),(.3,'#5a2fd0'),(.52,'#d8326f'),(.7,'#ff5540'),(.86,'#ff9a2e'),(1,'#ffc928')]
def rgb(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in(0,2,4)],'f4')/255
def grad(t):
    t=np.clip(np.asarray(t,'f4'),0,1); P=[p for p,_ in STOPS]; C=np.stack([rgb(c)**2.2 for _,c in STOPS]); return np.stack([np.interp(t,P,C[:,i]) for i in range(3)],-1).astype('f4')      # 선형광
def save(a,name,q=92): Image.fromarray((np.clip(a,0,1)**(1/2.2)*255+.5).astype('uint8')).save(OUT+name,quality=q,subsampling=0); print(name,a.shape)
def _bx(a,r,ax):
    n=a.shape[ax]; c=np.concatenate([np.zeros_like(a.take([0],ax)),np.cumsum(np.concatenate([a.take([0]*r,ax),a,a.take([n-1]*r,ax)],ax),ax,dtype='f8')],ax); return ((c.take(range(2*r+1,2*r+1+n),ax)-c.take(range(n),ax))/(2*r+1)).astype('f4')
def blur(a,r,s=1):
    """실수 정밀도 가우시안 근사(상자 3번): 어두운 곳에 띠가 생기지 않는다"""
    h,w,_=a.shape; hh,ww=h//s,w//s; q=a[:hh*s,:ww*s].reshape(hh,s,ww,s,3).mean((1,3)); k=max(1,int(r/s))
    for _ in range(3): q=_bx(_bx(q,k,0),k,1)
    return np.stack([np.asarray(Image.fromarray(q[...,i]).resize((w,h),Image.BICUBIC)) for i in range(3)],-1).clip(0)
def terrazzo(name,base,chips,seed,dust,big=1.,fill=(230,1500,9000,42000),n=3072):
    """이음매 없는 테라초: 큰 조각부터 겹치지 않게 뿌린다. 한 장 = 2.6 m"""
    r=random.Random(seed); rng=np.random.default_rng(seed); im=Image.new('RGB',(n,n),base); d=ImageDraw.Draw(im); occ=np.zeros((n//8,n//8),bool)
    LV=list(enumerate(zip(fill,((34*big,74*big),(14,34),(6,14),(1.6,5))))); Q=[]
    for lv,(cnt,(lo,hi)) in LV[3:]+LV[:3]:           # 잔골재를 먼저 깔고 큰 조각을 위에
        for _ in range(cnt):
            x,y=r.random()*n,r.random()*n; R=r.uniform(lo,hi)
            if lv<3:
                k=max(1,int(R*.95/8)); cx,cy=int(x/8),int(y/8); ii=np.arange(cy-k,cy+k+1)%(n//8); jj=np.arange(cx-k,cx+k+1)%(n//8); z=np.ix_(ii,jj)
                if occ[z].any(): continue
                occ[z]=True
            m=r.randrange(4,8) if lv<3 else 4; a0=r.random()*6.28; el=r.uniform(.55,1); ro=r.random()*3.14; P=[]
            for i in range(m): a=a0+(i+r.uniform(-.32,.32))*6.283/m; q=R*r.uniform(.68,1.05); u,v=q*math.cos(a),q*math.sin(a)*el; P.append((x+u*math.cos(ro)-v*math.sin(ro),y+u*math.sin(ro)+v*math.cos(ro)))
            C_=dust if lv==3 else chips; w=[c[1] for c in C_]; c=np.array(Image.new('RGB',(1,1),r.choices([c[0] for c in C_],w)[0]).getpixel((0,0)),'f4'); c=tuple(int(v) for v in np.clip(c*r.uniform(.86,1.1)+r.uniform(-7,7),0,255))
            for ox in(-n,0,n):
                for oy in(-n,0,n):
                    if -90<x+ox<n+90 and -90<y+oy<n+90: d.polygon([(a+ox,b+oy) for a,b in P],fill=c)
    a=np.asarray(im.filter(ImageFilter.GaussianBlur(.6)),'f4'); g=rng.normal(0,1,(n,n)).astype('f4'); lo=np.asarray(Image.fromarray(rng.integers(0,255,(24,24),dtype='uint8')).resize((n,n),Image.BICUBIC),'f4')/255-.5
    a=a+g[...,None]*2.2+lo[...,None]*7; Image.fromarray(a.clip(0,255).astype('uint8')).save(OUT+name,quality=92,subsampling=0); print(name)
def panel():
    """같은 아이들을 해마다 다시 만나는 종단 패널: 한 점에서 퍼져 나가는 성장 궤적(가상 데이터)"""
    W,H=4096,1560; rng=np.random.default_rng(5); acc=np.zeros((H,W,3),'f4'); x=np.linspace(0,1,W); n=620
    kn=np.linspace(-.05,1.05,9); lat=np.sort(rng.normal(0,1,n)); ys=[]
    for i in range(n):
        dr=np.cumsum(rng.normal(0,.34,9)); y=np.interp(x,kn,dr); ys.append(y)
    ys=np.stack(ys); k=np.hanning(701); k/=k.sum(); ys=np.stack([np.convolve(np.pad(y,350,'edge'),k,'valid') for y in ys]); ys=np.stack([np.convolve(np.pad(y,350,'edge'),k,'valid') for y in ys])
    sp=.05+.95*np.clip(x,0,1)**.85; Y=H*(.52+.135*sp*(lat[:,None]*1.22+ys*.62)+.055*np.sin(x*5.2+.6)*(1-x*.4)); rank=np.argsort(np.argsort(Y[:,-1]))/n
    for i in range(n):
        c=grad(1-rank[i]); amp=rng.uniform(.1,.34)*(3.4 if i%41==0 else 1); wd=2 if i%41 else 5; y=Y[i]; f=.35+.65*np.clip(x*5,0,1)
        for o in range(-wd-2,wd+3):
            j=np.floor(y).astype(int)+o; dist=(j+.5-y)/wd; w=np.exp(-dist**2*1.6)*amp*f; ok=(j>=0)&(j<H); xi=np.arange(W)[ok]; acc[j[ok],xi]+=w[ok,None]*c
    for wv in np.linspace(.09,.955,8):          # 조사 시점마다 작은 매듭
        cx=int(wv*W)
        for i in range(0,n,4):
            y=int(Y[i,cx]); R=11 if i%41==0 else 5
            if 12<y<H-12: yy,xx=np.mgrid[-R-2:R+3,-R-2:R+3]; m=np.clip(R-np.hypot(yy,xx)+.5,0,1); acc[y-R-2:y+R+3,cx-R-2:cx+R+3]+=m[...,None]*(grad(1-rank[i])*.75+.12)
    g=acc+blur(acc,10,2)*.8+blur(acc,60,4)*.9; bg=rgb('#050a24')**2.2; yy=np.linspace(0,1,H)[:,None,None]; g=g+bg*(.7+.8*yy)
    save(1-np.exp(-g*1.25),'nypi_panel.jpg')
def motion():
    """달려와 뛰어오르는 몸짓의 연속 촬영(모션 캡처풍)"""
    W,H=3200,2400; K=np.array([[0,14,42,72,-28,24,-45,75,50,80],[.22,8,66,96,-38,8,-70,50,95,45],[.48,3,88,14,-62,30,-112,8,128,8],[.74,12,58,12,-18,78,-60,35,85,30],[1,22,24,42,34,96,35,70,-45,70]],'f4')
    acc=np.zeros((H,W,3),'f4'); N=6; TR=[]; rad=math.radians; S=2
    def pose(t):
        v=[np.interp(t,K[:,0],K[:,i]) for i in range(1,10)]; L=520; hip=np.array([W*(.135+.71*t),H*(.63-.92*(t-.02)*(1-t))]); d=lambda a:np.array([math.sin(rad(a)),math.cos(rad(a))])
        to=-d(-v[0]) ; ch=hip+np.array([math.sin(rad(v[0])),-math.cos(rad(v[0]))])*L*.62; hd=ch+np.array([math.sin(rad(v[0]*.6)),-math.cos(rad(v[0]*.6))])*L*.27; J=[hip,ch,hd]
        for th,kn in((v[1],v[2]),(v[3],v[4])): k=hip+d(th)*L*.52; a=k+d(th-kn)*L*.5; f=a+d(th-kn+78)*L*.13; J+=[k,a,f]
        for sh,el in((v[5],v[6]),(v[7],v[8])): e=ch+d(sh)*L*.36; h=e+d(sh+el)*L*.34; J+=[e,h]
        return J
    for i in range(N):
        t=i/(N-1); J=pose(t); im=Image.new('L',(W//S,H//S),0); q=ImageDraw.Draw(im); p=[tuple(j/S) for j in J]; full=True
        def limb(a,b,w): q.line([p[a],p[b]],fill=255,width=w); [q.ellipse([p[c][0]-w/2,p[c][1]-w/2,p[c][0]+w/2,p[c][1]+w/2],fill=255) for c in(a,b)]
        for a,b,w in((0,1,52),(1,2,20),(0,3,36),(3,4,26),(4,5,18),(0,6,36),(6,7,26),(7,8,18),(1,9,24),(9,10,18),(1,11,24),(11,12,18)): limb(a,b,w)
        c=p[2]; q.ellipse([c[0]-38,c[1]-46,c[0]+38,c[1]+46],fill=255)
        a=np.asarray(im,'f4')/255; e=np.asarray(im.filter(ImageFilter.GaussianBlur(5)),'f4')/255; e=np.clip(1-abs(e-.5)*2.2,0,1); m=a*.95+e*.5; m=np.asarray(Image.fromarray((m/1.8*255).clip(0,255).astype('uint8')).resize((W,H),Image.BICUBIC),'f4')/255*1.8; acc+=m[...,None]*grad(t); TR.append(J)
    T=np.linspace(0,1,1400); P=[pose(t) for t in T]
    for j,w in((2,2.2),(10,3),(12,3),(5,3),(8,3),(0,1.6)):
        for t,J in zip(T,P):
            x,y=J[j]; X,Y=int(x),int(y); R=6
            if R<X<W-R-1 and R<Y<H-R-1: yy,xx=np.mgrid[-R:R+1,-R:R+1]; acc[Y-R:Y+R+1,X-R:X+R+1]+=(np.exp(-(yy**2+xx**2)/(w*w))*.4)[...,None]*(grad(t)*.6+.25)
    for J in TR:
        for x,y in J[1:]:
            X,Y=int(x),int(y)
            if 20<X<W-20 and 20<Y<H-20: yy,xx=np.mgrid[-14:15,-14:15]; acc[Y-14:Y+15,X-14:X+15]+=(np.clip(11-np.hypot(yy,xx),0,1)*.9)[...,None]
    bg=np.zeros_like(acc)+rgb('#071033')**2.2; bg[int(H*.905):int(H*.905)+4]+=.10
    for k in range(1,16): bg[int(H*.905)-26:int(H*.905),int(W*k/16)-2:int(W*k/16)+2]+=.12
    g=bg+acc+blur(acc,14,2)*.55+blur(acc,80,8)*.6; save(1-np.exp(-g*1.35),'nypi_motion.jpg'); Image.open(OUT+'nypi_motion.jpg').resize((1200,900),Image.LANCZOS).save(OUT+'nypi_mot.png')
def multi():
    """편집·송출 화면: 카메라별 미리보기, 파형, 타임라인(글자 없음)"""
    W,H=2560,1080; im=Image.new('RGB',(W,H),'#0b0f1c'); d=ImageDraw.Draw(im); r=random.Random(3); T=lambda t:tuple(int(v) for v in (grad(t)**(1/2.2)*255))
    P,Q=Image.open(OUT+'nypi_panel.jpg'),Image.open(OUT+'nypi_motion.jpg')
    def scene(x,y,w,h,s):
        """무대 문틀 + 화면 / 데이터 화면 / 몸짓 화면"""
        if s in(3,6): im.paste(P.crop((200+s*180,60,200+s*180+1900,1500)).resize((w,h),Image.LANCZOS),(x,y)); return
        if s==5: im.paste(Q.crop((150,150,3050,2350)).resize((w,h),Image.LANCZOS),(x,y)); return
        a=np.zeros((h,w,3),'f4'); yy,xx=np.mgrid[0:h,0:w].astype('f4'); xx/=w; yy/=h; ox=[0,0,-.18,0,.2,0,0,0][s]
        for k in range(6):
            e=np.maximum(abs(xx-.5-ox*(1-k*.1))/(.62-.075*k),(.86-yy)/(.80-.085*k)); ins=(e<1)&(yy<.86); a[ins]=(grad(np.array(k/5.))*.32*(1-.4*yy[...,None]))[ins]; a+=grad(np.array(k/5.))*(np.clip(1-abs(e-1)*70,0,1)*(yy<.86))[...,None]*1.2
        fl=yy>=.86; a[fl]=(rgb('#0a1030')**2.2*2+grad(np.array(.8))*.25*np.exp(-((xx-.5)/.3)**2)[...,None])[fl]; im.paste(Image.fromarray((np.clip(a,0,1)**(1/2.2)*255).astype('uint8')),(x,y)); q=ImageDraw.Draw(im)
        for c_,k in zip((.36,.5,.64),('#e8a91c','#e2503f','#2a49d8')): u,v,r_=x+(c_+ox*.5)*w,y+.70*h,w*.052; q.line([u,v,u,v+h*.17],fill='#c9ced6',width=max(2,w//160)); q.ellipse([u-r_,v-r_*1.15,u+r_,v+r_*1.0],fill='#eeeae2'); q.ellipse([u-r_*.84,v-r_*.95,u+r_*.84,v+r_*.85],fill=k)
    scene(24,24,1230,640,1)
    for i in range(6): scene(1284+(i%3)*420,24+(i//3)*325,400,305,i+2)
    d.rectangle([20,20,1258,668],outline='#ff4a38',width=6); d.rectangle([1284+420-3,24-3,1284+820+3,24+305+3],outline='#ffc928',width=5)
    for tr in range(5):
        y=700+tr*70; d.rectangle([24,y,W-24,y+60],fill='#121829'); x=30
        while x<W-80:
            w=r.randrange(70,420); w=min(w,W-30-x)
            if r.random()<.86:
                c=T([.02,.3,.55,.72,.97][tr]*.9+r.random()*.1); c=tuple(int(v*.8) for v in c); d.rounded_rectangle([x,y+4,x+w-6,y+56],6,fill=c)
                if tr>2: [d.line([x+k,y+30-h,x+k,y+30+h],fill=tuple(min(255,v+70) for v in c),width=2) for k in range(6,w-12,5) for h in [abs(math.sin(k*.07)*math.sin(k*.021+tr))*20*r.uniform(.5,1)+1]]
            x+=w
    d.rectangle([1500,690,1504,1060],fill='#ffffff'); im.save(OUT+'nypi_multi.png'); print('nypi_multi.png')
def wave():
    """녹음 화면: 목소리 파형"""
    W,H=1920,810; a=np.zeros((H,W,3),'f4'); x=np.arange(W); e=(.25+.75*abs(np.sin(x*.0061)*np.sin(x*.0143+1)))*(.6+.4*np.sin(x*.05)); yy=np.arange(H)[:,None]
    for k in range(7): y=H/2+np.sin(x*(.03+.006*k)+k)*e*(300-k*34); a+=np.exp(-((yy-y)/(3.+k*.4))**2)[...,None]*grad(np.clip(x/W*.9+k*.03,0,1))[None]*.9
    g=a+blur(a,16,2)*1.2+rgb('#070d26')**2.2; Image.fromarray((np.clip(1-np.exp(-g*1.6),0,1)**(1/2.2)*255).astype('uint8')).save(OUT+'nypi_wave.png'); print('nypi_wave.png')
def terr():
    C=lambda *a:list(a)
    terrazzo('nypi_terrD.jpg','#25272d',C(('#3a3d45',6),('#5d6069',3),('#cfcabf',1.9),('#d9513f',1.15),('#2747c4',1.35),('#dba023',.95)),1,C(('#3d4048',5),('#6b6e76',2.5),('#a9a69e',1.2),('#17191d',2)))
    terrazzo('nypi_terrL.jpg','#dcd8cf',C(('#f6f3ec',4.5),('#b9b3a6',3.6),('#4a4e57',1.3),('#df5a45',1.2),('#2f4ec6',1.1),('#e3a828',1.2)),2,C(('#f3efe7',4),('#b3ad9f',3),('#8a857a',1.2)))
    terrazzo('nypi_terrP.jpg','#ece4da',C(('#fbf8f2',4.5),('#cdb3a2',3),('#9a6a5a',.9),('#e8775f',1.3),('#ecc063',1.1),('#5468ba',.6)),3,C(('#fbf7f0',4),('#cbb7a8',3),('#a68f82',1)))
if __name__=='__main__':
    F=dict(terr=terr,panel=panel,motion=motion,multi=multi,wave=wave)
    for k in(sys.argv[1:] or F): F[k]()
