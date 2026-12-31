"""KLI 내부용 화면 그림 생성: data/tex/kli_*.  실행: python tex_kli.py   (데이터는 전부 가상, 글자 없음)"""
import numpy as np, math, os
TX='/srv/campus/data/tex/'
H=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],'f8')
G=[(0,'#c22f1c'),(.3,'#ff5a36'),(.58,'#ff9a5a'),(.8,'#ffd09a'),(1,'#fff4e6')]     # 테라코타 → 산호 → 살구 → 흰색
def grad(t,s=G):
    t=min(max(t,0),1)
    for (a,c),(b,d) in zip(s,s[1:]):
        if t<=b: u=(t-a)/(b-a); return tuple(int(v) for v in H(c)*(1-u)+H(d)*u)
    return tuple(int(v) for v in H(s[-1][1]))
def pose(u):
    """상자를 바닥에서 들어 작업대에 올리는 동작(u 0→1). (앞, 옆, 위) 미터. 관절 이름 → 좌표"""
    K=[(0,(32,88,44,6,18)),(.3,(24,62,38,8,40)),(.6,(8,14,12,14,78)),(.8,(2,4,2,34,92)),(1,(0,0,-2,52,88))]
    for (a,p),(b,q) in zip(K,K[1:]):
        if u<=b: w=(u-a)/(b-a); w=w*w*(3-2*w); s,t,r,e,f=[math.radians(x*(1-w)+y*w) for x,y in zip(p,q)]; break
    an=(0,0,.09); kn=(.44*math.sin(s),0,.09+.44*math.cos(s)); hp=(kn[0]-.45*math.sin(t),0,kn[2]+.45*math.cos(t)); nk=(hp[0]+.54*math.sin(r),0,hp[2]+.54*math.cos(r)); hd=(nk[0]+.2*math.sin(r*.7),0,nk[2]+.2*math.cos(r*.7))
    el=(nk[0]+.3*math.sin(e),0,nk[2]-.05-.3*math.cos(e)); wr=(el[0]+.29*math.sin(f),0,el[2]-.29*math.cos(f)); J={'neck':nk,'head':hd,'pelv':hp}
    for n,s_ in(('L',1),('R',-1)): J.update({'to'+n:(.2,s_*.13,.05),'an'+n:(0,s_*.12,.09),'kn'+n:(kn[0],s_*.15,kn[2]),'hp'+n:(hp[0],s_*.1,hp[2]),'sh'+n:(nk[0],s_*.19,nk[2]-.05),'el'+n:(el[0],s_*.23,el[2]),'wr'+n:(wr[0],s_*.17,wr[2])})
    return J
BONES=[(a+s,b+s) for s in'LR' for a,b in(('to','an'),('an','kn'),('kn','hp'),('sh','el'),('el','wr'))]+[('hpL','hpR'),('shL','shR'),('pelv','neck'),('neck','head')]
def finish(im,glow=(14,.75),grain=2.5,k2=1.25):
    from PIL import Image,ImageFilter,ImageChops
    a=np.asarray(im,'f8')
    for r,k in((glow[0],glow[1]),(glow[0]*3.2,glow[1]*.55)):
        s=im.resize((im.width//4,im.height//4),Image.LANCZOS).filter(ImageFilter.GaussianBlur(r/4)).resize(im.size,Image.BICUBIC); a=a+np.asarray(s,'f8')*k
    a+=np.random.default_rng(1).normal(0,grain,a.shape[:2])[...,None]; a=255*(1-np.exp(-a/255*k2)); return Image.fromarray(np.clip(a,0,255).astype('uint8'))
def ridge():
    """임금·일자리 분포가 해마다 옮겨 가는 능선"""
    from PIL import Image,ImageDraw
    S=2; W,Hh=3600*S,900*S; bg=(17,8,8); im=Image.new('RGB',(W,Hh),bg); d=ImageDraw.Draw(im); n=34; x=np.linspace(0,1,1400); r=np.random.default_rng(5); jit=r.normal(size=(n,8))
    for i in range(n):
        t=i/(n-1); b=(.17+.79*t)*Hh; amp=(.115+.06*t)*Hh
        g=.95*np.exp(-((x-.27-.10*t)/(.055+.03*t))**2)+.62*np.exp(-((x-.50-.05*math.sin(t*3))/.10)**2)*(.35+.65*t)+.80*np.exp(-((x-.78+.05*t)/(.05+.02*t))**2)*(.3+.9*t**1.4)
        for k in range(8): g=g+.10*jit[i,k]*np.exp(-((x-(.16+.09*k))/.022)**2)
        g=g*(1-np.exp(-((x)/.05)**2))*(1-np.exp(-((1-x)/.05)**2)); y=b-amp*np.maximum(g,0)+3*S*np.sin(x*90+i)*np.exp(-((x-.5)/.4)**2)
        X=(.02+.96*x)*W; c=grad(.05+.92*t); P=list(zip(X,y))
        d.polygon(P+[(X[-1],b+40*S),(X[0],b+40*S)],fill=tuple(int(q*(.03 if i==n-1 else .07)+w*.9) for q,w in zip(c,bg)))
        for q in range(1,7): d.line([(a,v+q*7*S) for a,v in P],fill=tuple(int(u*(.17-.024*q)+w*.9) for u,w in zip(c,bg)),width=7*S)
        d.line(P,fill=c,width=int((2.2+2.2*t)*S),joint='curve')
    im=im.resize((3600,900),Image.LANCZOS); finish(im,(10,.6),k2=1.9).save(TX+'kli_ridge.jpg',quality=93)
def lightbox():
    """로봇 뒤 밝은 벽: 관절이 그린 곡선과 옅은 실루엣(밝은 바탕)"""
    from PIL import Image,ImageDraw,ImageFilter
    S=2; W,Hh=3600*S,900*S; yy,xx=np.mgrid[0:Hh//8,0:W//8]; v=1-.30*((xx/(W//8)-.5)*1.5)**2-.22*((yy/(Hh//8)-.45)*1.4)**2; a=np.stack([v*252,v*249,v*245],-1); im=Image.fromarray(np.clip(a,0,255).astype('uint8')).resize((W,Hh),Image.BICUBIC); d=ImageDraw.Draw(im,'RGBA'); k=390*S; y0=Hh*.90; OX=lambda u:(.045+.86*u)*W; T=lambda j,ox:(ox+j[0]*k,y0-j[2]*k)
    for i in range(int(W/(k*.1))+1): x=i*k*.1; d.line([(x,0),(x,Hh)],fill=(140,120,110,120 if i%10==0 else 50),width=S)
    for i in range(24): y=y0-(i-2)*k*.1; d.line([(0,y),(W,y)],fill=(140,120,110,120 if i%10==2 else 50),width=S)
    for i in range(61):
        J=pose(i/60); o=OX(i/60)
        for p,q in BONES: d.line([T(J[p],o),T(J[q],o)],fill=(196,86,58,190 if i%10==0 else 44),width=int((8 if i%10==0 else 2.5)*S))
        h=T(J['head'],o); R=.105*k; d.ellipse([h[0]-R,h[1]-R,h[0]+R,h[1]+R],outline=(196,86,58,200 if i%10==0 else 40),width=int((8 if i%10==0 else 2)*S))
    for n,c in(('wrL',(226,74,44,255)),('elL',(236,128,84,255)),('hpL',(150,62,44,255)),('head',(232,160,120,255)),('knL',(120,96,86,255))):
        P=[T(pose(i/300)[n],OX(i/300)) for i in range(301)]; d.line(P,fill=c,width=7*S,joint='curve')
        for i in range(0,301,30): x,y=P[i]; e=11*S; d.ellipse([x-e,y-e,x+e,y+e],fill=(255,250,244,255),outline=c,width=4*S)
    im.resize((3600,900),Image.LANCZOS).transpose(Image.FLIP_LEFT_RIGHT).save(TX+'kli_light.jpg',quality=93)
def feet():
    """바닥 압력 센서 위 발자국(보행 분석). 한 칸이 센서 하나"""
    from PIL import Image
    nx,ny,c=375,68,8; Y,X=np.mgrid[0:ny,0:nx].astype('f8'); p=np.zeros((ny,nx)); s=nx/5.0          # 5.0 x 0.9 m
    Z=1.35
    for i in range(7):
        x0=.34+i*.68; sd=1 if i%2 else -1; y0=.45+sd*.15; f=lambda a,b,sa,sb,k:k*np.exp(-((X/s-x0-a*Z)/(sa*Z))**2-((Y/s-y0-b*sd*Z)/(sb*Z))**2)
        q=f(-.10,.002,.034,.029,1.05)+f(-.035,.018,.045,.020,.62)+f(.02,.016,.045,.024,.55)+f(.060,.012,.030,.030,.8)+f(.066,-.020,.028,.024,.95)+f(.124,-.028,.016,.014,.95)
        for t in range(4): q+=f(.122-.010*t,-.004+.0145*t,.011,.0078,.85-.07*t)
        p+=q*(.75+.25*math.sin(i*1.3+1))
    im=np.zeros((ny,nx,3)); gl=np.where((X%25==0)|(Y%17==0),9.,0.)
    for y in range(ny):
        for x in range(nx): v=p[y,x]; im[y,x]=(9+gl[y,x]*2.2,7+gl[y,x],7+gl[y,x]*.8) if v<.07 else np.array(grad(.05+.95*min(1,v)))*(.35+.65*min(1,v*1.5))
    a=np.kron(im,np.ones((c,c,1))); a[::c]*=.55; a[:,::c]*=.55; a=np.where(np.kron((p<.07)[...,None],np.ones((c,c,1)))>0,a+4,a); Image.fromarray(np.clip(a,0,255).astype('uint8')).save(TX+'kli_feet.jpg',quality=94)
def screens():
    """책상 화면 3종(16:9)"""
    from PIL import Image,ImageDraw
    r=np.random.default_rng(3); W,Hh=1280,720; S=2
    def base(): im=Image.new('RGB',(W*S,Hh*S),(24,17,18)); return im,ImageDraw.Draw(im)
    def card(d,x0,y0,x1,y1): d.rounded_rectangle([x0*S,y0*S,x1*S,y1*S],14*S,fill=(36,27,28))
    im,d=base(); card(d,30,30,830,430); card(d,860,30,1250,430); card(d,30,460,420,690); card(d,450,460,1250,690)       # a: 추세와 분포
    for k in range(4):
        x=np.linspace(60,800,60); y=380-60*k-40*np.cumsum(r.normal(.05,.32,60))/6-30*np.sin(x/90+k); d.line([(a*S,b*S) for a,b in zip(x,y)],fill=grad(.15+.27*k),width=5*S,joint='curve')
    for i in range(5): d.line([(60*S,(80+70*i)*S),(800*S,(80+70*i)*S)],fill=(58,45,45),width=S)
    a0=-90
    for v,c in((130,.1),(95,.45),(75,.7),(60,.95)): d.arc([930*S,110*S,1180*S,360*S],a0+2,a0+v-2,fill=grad(c),width=40*S); a0+=v
    for i in range(13): h=30+130*math.exp(-((i-5)/3)**2)+r.uniform(0,14); d.rectangle([(52+27*i)*S,(670-h)*S,(72+27*i)*S,670*S],fill=grad(.15+.06*i))
    for i in range(46):
        for j in range(12): v=.5+.5*math.sin(i*.25+j*.5)*math.cos(j*.4-i*.1)+r.uniform(-.15,.15); d.rectangle([(468+16.7*i)*S,(476+16.6*j)*S,(482+16.7*i)*S,(490+16.6*j)*S],fill=tuple(int(q*(.18+.82*max(0,min(1,v)))) for q in grad(max(0,min(1,v)))))
    im.resize((W,Hh),Image.LANCZOS).save(TX+'kli_a.png')
    im,d=base(); card(d,30,30,1250,690)                                                                            # b: 경력 이동 흐름(생키)
    L=[(90,[120,170,90,140]),(610,[80,150,190,100]),(1170,[150,110,160,100])]
    for (xa,A),(xb,B) in zip(L,L[1:]):
        sa=[80+sum(A[:i])+14*i for i in range(4)]; sb=[80+sum(B[:i])+14*i for i in range(4)]; M_=np.outer(A,B)/520.
        for i in range(4):
            for j in range(4):
                h=M_[i,j]; y0,y1=sa[i],sb[j]; sa[i]+=h; sb[j]+=h; t=np.linspace(0,1,50); e=t*t*(3-2*t); X=xa+18+(xb-xa-18)*t; c=grad(.1+.28*i); up=[(p*S,(y0*(1-q)+y1*q)*S) for p,q in zip(X,e)]; dn=[(p*S,(y0*(1-q)+y1*q+h-1.5)*S) for p,q in zip(X,e)]
                d.polygon(up+dn[::-1],fill=tuple(int(v*.42+30*.5) for v in c))
    for x,A in L:
        y=80
        for i,h in enumerate(A): d.rectangle([x*S,y*S,(x+18)*S,(y+h)*S],fill=grad(.1+.28*i)); y+=h+14
    im.resize((W,Hh),Image.LANCZOS).save(TX+'kli_b.png')
    im,d=base(); card(d,30,30,1250,690)                                                                            # c: 자세 분석
    for i in range(5):
        J=pose(i/4); ox=170+i*225; T=lambda j:((ox+j[0]*250)*S,(640-j[2]*250)*S); c=grad(.12+.2*i)
        for a,b in BONES: d.line([T(J[a]),T(J[b])],fill=c,width=9*S)
        h=T(J['head']); d.ellipse([h[0]-26*S,h[1]-26*S,h[0]+26*S,h[1]+26*S],outline=c,width=8*S)
        for q in J.values(): p=T(q); d.ellipse([p[0]-7*S,p[1]-7*S,p[0]+7*S,p[1]+7*S],fill=(255,246,236))
    x=np.linspace(60,1220,200); d.line([(a*S,(120-50*math.sin(a/110)*math.exp(-((a-640)/500)**2))*S) for a in x],fill=grad(.6),width=4*S)
    im.resize((W,Hh),Image.LANCZOS).save(TX+'kli_c.png')
if __name__=='__main__': ridge(); lightbox(); feet(); screens(); print('ok')
