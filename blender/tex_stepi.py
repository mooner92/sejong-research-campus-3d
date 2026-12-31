"""STEPI 전시 그래픽(장식용, 실제 수치 아님): 신기술 원형창 모음, 여명 원반, 바닥 성도, 조작대 화면"""
import math,random
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
O='/srv/campus/data/tex/'
H=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],'f4')/255
def cmap(v,st):
    v=np.clip(v,0,1); c=np.array([H(s) for s in st]); x=v*(len(st)-1); i=np.minimum(x.astype(int),len(st)-2); f=(x-i)[...,None]; return c[i]*(1-f)+c[i+1]*f
def noise(w,h,s,seed):
    a=np.random.RandomState(seed).rand(int(h/s)+4,int(w/s)+4).astype('f4'); W,Q=int((a.shape[1]-3)*s),int((a.shape[0]-3)*s)
    return np.asarray(Image.fromarray(a).resize((int(a.shape[1]*s),int(a.shape[0]*s)),Image.BICUBIC))[int(s):int(s)+h,int(s):int(s)+w]
def fbm(w,h,s,seed,n=5): return sum(noise(w,h,max(s/2**i,1.01),seed+i)/2**(i+1) for i in range(n))/(1-.5**n)
def blur(a,r): return np.stack([np.asarray(Image.fromarray(a[...,i].astype('f4')).filter(ImageFilter.GaussianBlur(r))) if False else gauss(a[...,i],r) for i in range(a.shape[-1])],-1)
def gauss(a,r):
    k=np.exp(-np.arange(-int(3*r),int(3*r)+1)**2/(2*r*r)); k/=k.sum(); n=len(k)//2
    F=lambda x:np.apply_along_axis(lambda v:np.convolve(np.pad(v,n,'edge'),k,'valid'),0,x); return F(F(a).T).T
def draw(n,fn,ss=2):
    im=Image.new('L',(n*ss,n*ss)); fn(ImageDraw.Draw(im),n*ss); return np.asarray(im.resize((n,n),Image.LANCZOS),'f4')/255
def save(a,name,q=93): Image.fromarray((np.clip(a,0,1)**(1)*255+.5).astype('uint8')).save(O+name,quality=q,subsampling=0)
N=512; y,x=np.mgrid[-1:1:N*1j,-1:1:N*1j].astype('f4'); rr=np.hypot(x,y); th=np.arctan2(y,x)
def vor(k,seed):
    P=np.random.RandomState(seed).uniform(-1.1,1.1,(k,2)); d=np.stack([np.hypot(x-p[0],y-p[1]) for p in P]); i=d.argmin(0); s=np.sort(d,0); return i,s[0],s[1]
def wafer(s):
    c=cmap((th/math.pi/2+.5+rr*.35+s*.13)%1,['#1b1850','#5b3bd6','#2f7fe0','#58d0c0','#f1c05a','#d6609a','#1b1850']); g=((x*13)%1<.09)|((y*13)%1<.09); c=c*(.55+.45*np.abs(np.cos(th*2+s)))[...,None]; c[g]*=.25; return c
def cells(s):
    i,a,b=vor(75,s+3); e=np.clip((b-a)*14,0,1); r=np.random.RandomState(s).rand(75)[i]; return cmap(.15+.45*r+a*1.2,['#10123a','#3a2c9a','#8b5cf6','#46c9c0','#f3d08a'])*e[...,None]**.6*1.0+np.exp(-(a*38)**2)[...,None]*H('#ffe2a8')
def neural(s):
    r=random.Random(s); P=[(r.gauss(0,.5),r.gauss(0,.5)) for _ in range(70)]
    def f(d,n):
        q=lambda p:((p[0]+1)*n/2,(p[1]+1)*n/2)
        for i,a in enumerate(P):
            for b in sorted(P,key=lambda b:math.dist(a,b))[1:5]: d.line((*q(a),*q(b)),fill=150,width=3)
        for a in P: u,v=q(a); e=r.choice([5,7,10,16]); d.ellipse((u-e,v-e,u+e,v+e),fill=255)
    m=draw(N,f); return cmap(.25*(1-rr),['#0a0f2e','#2a2370','#4b35b0'])+m[...,None]*H('#ffcf7a')+gauss(m,7)[...,None]*H('#a26bff')*1.4
def plasma(s):
    n=fbm(N,N,90,s+20); f=np.abs(np.sin(th*7+n*9+np.log(rr+.05)*2)); a=np.exp(-f*9)*(1-rr)+np.exp(-(rr/.16)**2); return cmap(a*1.25,['#0b0824','#3a1c96','#9a5cff','#f0b6ff','#fff4e0'])+.18*np.exp(-((rr-.93)/.05)**2)[...,None]*H('#7a5cff')
def crystal(s):
    i,a,b=vor(46,s+40); r=np.random.RandomState(s+1).rand(46,3); g=(r[i,0]*x+r[i,1]*y)*.8+r[i,2]; e=np.exp(-((b-a)*45)); return cmap(g*.8,['#141043','#43299b','#8f63f0','#d9a6ff','#ffe1a6'])+e[...,None]*.5
def ripple(s):
    a=np.hypot(x-.35,y-.1); b=np.hypot(x+.35,y+.15); v=.5+.25*np.cos(a*46)+.25*np.cos(b*46); return cmap(v**1.4*(1.1-rr*.5),['#080c28','#1c2c74','#b07c2c','#ffd88c'])
def circuit(s):
    r=random.Random(s)
    def f(d,n):
        for _ in range(95):
            u,v=r.randrange(0,32)*n/32,r.randrange(0,32)*n/32; dx,dy=r.choice([(1,0),(0,1),(-1,0),(0,-1)]); w=r.choice([3,3,5,9]); c=r.choice([130,180,235])
            for _ in range(r.randrange(2,5)): L=r.randrange(2,9)*n/32; a,b=u+dx*L,v+dy*L; d.line((u,v,a,b),fill=c,width=w); u,v=a,b; dx,dy=r.choice([(dy,dx),(-dy,-dx)])
            d.ellipse((u-8,v-8,u+8,v+8),fill=255)
        d.rectangle((n*.36,n*.36,n*.64,n*.64),fill=60,outline=255,width=8)
    m=draw(N,f); return H('#0b1236')+m[...,None]*H('#f2b950')+gauss(m,9)[...,None]*H('#5a47d8')*.7
def city(s):
    n=fbm(N,N,120,s+60); m=np.clip((n-.5)*5,0,1); g=np.random.RandomState(s).rand(N,N)**5; l=((np.abs((x*np.cos(.4)+y*np.sin(.4))*11%1-.5)<.03)|(np.abs((x*np.sin(.4)-y*np.cos(.4))*11%1-.5)<.03))*m; v=gauss(l+g*m*.7,1.2); return H('#070b22')+n[...,None]*H('#161d4a')*.7+v[...,None]*H('#ffbe5e')*2.2+gauss(v,9)[...,None]*H('#ff9a3c')*.9
def marble(s):
    a=fbm(N,N,170,s+80); b=fbm(N,N,170,s+90); u=(np.clip(((a-.5)*3+.5)*N,0,N-1)).astype(int); v=(np.clip(((b-.5)*3+.5)*N,0,N-1)).astype(int); q=fbm(N,N,150,s+95)[v,u]; return cmap(.5+.5*np.sin(q*34),['#0d1033','#3b2a9a','#7f56ea','#1f5fa8','#f0c26a','#1a1550'])
def graphene(s):
    k=9+s%3; u=x*k; v=y*k*1.35+x*2; c=sum(np.cos(2*math.pi*(u*math.cos(a)+v*math.sin(a))) for a in(0,math.pi/3,2*math.pi/3)); v=np.clip((-c+.2)/1.7,0,1); d=np.clip((c-1.7)/1.3,0,1); return cmap(v*.45,['#0a0f33','#2d2590','#7a55f0'])+np.clip(1-np.abs(c+1.25)*4.2,0,1)[...,None]*H('#ffc25e')
def sun(s):
    n=fbm(N,N,70,s+110); d=rr/.66; c=cmap(.35+n*.85-(d**6)*.2,['#4a1206','#c8501a','#ffae3c','#fff0b8']); m=np.clip((1-d)*40,0,1)[...,None]; g=np.exp(-np.clip(d-1,0,9)*5)*(.6+.7*fbm(N,N,50,s+130)); return c*m+(1-m)*(g[...,None]*H('#ff9a48')+H('#0c0a26'))
def helix(s):
    def f(d,n):
        for i in range(-60,61):
            t=i/60; a=t*9; u=math.sin(a)*.34; q=lambda X,Y:((X*.86+Y*.5+1)*n/2,(Y*.86-X*.5+1)*n/2); p0,p1=q(u,t*1.05),q(-u,t*1.05); w=int(6+5*math.cos(a)); 
            if i%4==0: d.line((*p0,*p1),fill=110,width=5)
            for p,z in((p0,1),(p1,-1)): e=9+5*z*math.cos(a); d.ellipse((p[0]-e,p[1]-e,p[0]+e,p[1]+e),fill=255 if z>0 else 190)
    m=draw(N,f); return cmap(.4*(1-rr),['#080d2b','#1f2670','#5a3fc4'])+m[...,None]*H('#ffdca0')+gauss(m,10)[...,None]*H('#8b5cf6')
F=[wafer,cells,neural,plasma,crystal,ripple,circuit,city,marble,graphene,sun,helix]
A=np.zeros((4*N,6*N,3),'f4')
for k in range(24): t=np.clip(F[k%12](k//12*5+k),0,1.2); j,i=divmod(k,6); A[j*N:(j+1)*N,i*N:(i+1)*N]=t*np.clip((1.02-rr)*30,.0,1)[...,None]
save(A,'stepi_port.jpg')
# ---- 여명: 행성 가장자리 위로 떠오르는 빛
n=2048; y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j].astype('f4'); cx,cy,R=.25,3.05,3.0; d=np.hypot(x-cx,y-cy)-R; sx=.18; sy=cy-math.sqrt(R*R-(sx-cx)**2); ds=np.hypot(x-sx,y-sy)
sky=cmap(np.clip(1-np.clip(d,0,3)*1.1-np.abs(x-sx)*.18,0,1),['#070822','#141247','#3b2690','#8c4fd0','#f08a5c','#ffc873']); st_=np.random.RandomState(4).rand(n,n); sky+=((st_>.9994)*(1-np.exp(-d*3)))[...,None]*.9; at=np.exp(-np.abs(d)*34)*np.exp(-(x-sx)**2*1.2); sky=sky*np.clip(.35+np.exp(-np.clip(d,0,9)*2.2)*1.0,0,1)[...,None]+at[...,None]*H('#ffe6b4')*1.0
f=fbm(n,n,260,7); land=np.clip((f-.5)*7,0,1); u=(x-cx)/np.clip(-d+.25,.1,9); lt=np.random.RandomState(9).rand(n,n)**160*np.clip((f-.53)*9,0,1)*(.2+fbm(n,n,60,17)**3*5); lt=gauss(lt,1.6)*9; gr=np.clip(1.15-np.abs(x-sx),0,1)*np.exp(d*5)
gnd=H('#080c26')+land[...,None]*H('#121a44')+lt[...,None]*H('#ffb95a')*1.5+gauss(lt,7)[...,None]*H('#a070ff')*1.6+gr[...,None]*H('#c06a5a')*.8
m=np.clip(d*400+.5,0,1)[...,None]; im=sky*m+gnd*(1-m)+(np.exp(-(ds/.075)**2)*1.3+np.exp(-ds*5.5)*.6)[...,None]*H('#fff0cc')
ray=np.exp(-np.abs(y-sy)*70)*np.exp(-np.abs(x-sx)*2.2); im+=ray[...,None]*H('#ffcf8c')*.55; save(im,'stepi_dawn.jpg')
# ---- 바닥 성도(황동 상감 마스크)
n=4096; r=random.Random(11); Z=Image.new('L',(n,n)); D=ImageDraw.Draw(Z); c=n/2; Rm=n*.492
def circ(q,w,v=255,ox=0,oy=0): D.ellipse((c+ox-q,c+oy-q,c+ox+q,c+oy+q),outline=v,width=w)
for q,w in((.995,16),(.955,6),(.90,10),(.68,5),(.45,5),(.2,8)): circ(Rm*q,w)
circ(Rm*.56,7,255,Rm*.17,-Rm*.1)
for i in range(360):
    a=math.radians(i); l=.955 if i%5 else .93; D.line((c+Rm*.9*math.cos(a),c+Rm*.9*math.sin(a),c+Rm*(l if i%10 else .955)*math.cos(a)*1,c+Rm*(l if i%10 else .955)*math.sin(a)),fill=255,width=9 if i%30==0 else 5) if i%5==0 or True and i%2==0 else None
for i in range(24): a=i*math.pi/12; q0=.2 if i%6==0 else .45; D.line((c+Rm*q0*math.cos(a),c+Rm*q0*math.sin(a),c+Rm*.9*math.cos(a),c+Rm*.9*math.sin(a)),fill=255,width=4)
S=[]
while len(S)<240:
    a,q=r.random()*6.283,math.sqrt(r.random())*.87; p=(c+Rm*q*math.cos(a),c+Rm*q*math.sin(a))
    if all(math.dist(p,k)>95 for k in S): S.append(p)
used=set(); L=[]
for _ in range(26):       # 별자리: 가까운 별을 잇는 짧은 사슬
    i=r.randrange(len(S))
    for _ in range(r.randrange(3,7)):
        k=[j for j in sorted(range(len(S)),key=lambda j:math.dist(S[i],S[j]))[1:6] if j not in used]
        if not k: break
        j=k[0] if r.random()<.6 else r.choice(k); used.add(j); L.append((i,j)); i=j
for i,j in L: D.line((*S[i],*S[j]),fill=255,width=9)
for i,p in enumerate(S):
    e=r.choice([9,12,15,22,30]) if i in used else r.choice([7,9,12])
    D.ellipse((p[0]-e-9,p[1]-e-9,p[0]+e+9,p[1]+e+9),fill=0); D.ellipse((p[0]-e,p[1]-e,p[0]+e,p[1]+e),fill=255)
Z.save(O+'stepi_chart.jpg',quality=92)
# ---- 조작대 화면 3장
W,Q=1280,720
def ui(seed,kind):
    r=random.Random(seed); im=Image.new('RGB',(W,Q),(9,12,34)); d=ImageDraw.Draw(im,'RGBA')
    for i in range(0,W,64): d.line((i,0,i,Q),fill=(120,120,220,22))
    for i in range(0,Q,64): d.line((0,i,W,i),fill=(120,120,220,22))
    C=[(255,200,110),(150,110,255),(90,190,240)]
    if kind==0:
        P=[(r.gauss(W*.4,190),r.gauss(Q*.5,130),r.choice([5,6,8,12,20])) for _ in range(110)]
        for a in P:
            for b in sorted(P,key=lambda b:math.dist(a[:2],b[:2]))[1:4]: d.line((*a[:2],*b[:2]),fill=(190,170,255,90),width=2)
        for i,(u,v,e) in enumerate(P): d.ellipse((u-e,v-e,u+e,v+e),fill=(*C[i%3],255))
    elif kind==1:
        for k in range(6):
            p=[(60+i*8.5,Q-110-k*52-(38+k*14)*math.exp(-((i-20-k*18)/16)**2)*2.2) for i in range(100)]; d.line(p,fill=(*C[k%3],255),width=5,joint='curve')
    else:
        for k in range(1,8): q=k*42; d.ellipse((W*.37-q*1.5,Q/2-q,W*.37+q*1.5,Q/2+q),outline=(*C[k%3],200),width=3); a=r.random()*6.28; u,v=W*.37+q*1.5*math.cos(a),Q/2+q*math.sin(a); d.ellipse((u-11,v-11,u+11,v+11),fill=(*C[(k+1)%3],255))
        d.ellipse((W*.37-24,Q/2-24,W*.37+24,Q/2+24),fill=(255,226,170,255))
    for i in range(4): y0=60+i*155; d.rounded_rectangle((W*.75,y0,W-46,y0+130),12,fill=(255,255,255,14)); [d.rounded_rectangle((W*.75+20+j*24,y0+112-r.uniform(15,85),W*.75+34+j*24,y0+112),4,fill=(*C[i%3],230)) for j in range(10)]
    im.save(O+f'stepi_ui{kind}.png')
for k in range(3): ui(k+5,k)
