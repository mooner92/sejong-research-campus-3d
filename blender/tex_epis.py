"""농정원(EPIS) 재질 그림: 낟알 테라초, 볏짚 섞은 흙미장, 흙 단면. 모두 이어 붙는 무늬. 결과는 data/tex/epis_*.jpg"""
import numpy as np, os
from PIL import Image,ImageDraw,ImageFilter
OUT='/srv/campus/data/tex/'
def tnoise(n,octs,seed,p=.5):
    """이어 붙는 잡음 0..1. octs: 한 변의 칸 수들"""
    r=np.random.default_rng(seed); o=np.zeros((n,n)); w=1.;s=0.
    for k in octs:
        g=r.random((k,k)); x=np.arange(n)*k/n; i=x.astype(int); f=x-i; f=f*f*(3-2*f); a=g[i%k][:,i%k]; b=g[i%k][:,(i+1)%k]; c=g[(i+1)%k][:,i%k]; d=g[(i+1)%k][:,(i+1)%k]; fx=f[None]; fy=f[:,None]; o+=w*((a*(1-fx)+b*fx)*(1-fy)+(c*(1-fx)+d*fx)*fy); s+=w; w*=p
    o/=s; return (o-o.min())/(o.max()-o.min())
def rgb(h): return np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
def wrap(d,f,x,y,r,n):
    for dx in(-n,0,n):
        for dy in(-n,0,n):
            if -r<x+dx<n+r and -r<y+dy<n+r: f(x+dx,y+dy)
def grain(n=3072,m=1.5):
    """갈아 낸 바닥: 밝은 회베이지 바탕에 벼·보리·밀·팥 낟알 모양 조각. 한 장이 m 미터"""
    r=np.random.default_rng(3); px=n/m; a=tnoise(n,(6,14,40,160),1); b=tnoise(n,(300,900),2,.7); C=rgb('#b9b1a1')[None,None]*(1+.09*(a-.5)[...,None]+.10*(b-.5)[...,None]); im=Image.fromarray(np.clip(C,0,255).astype('uint8')); d=ImageDraw.Draw(im); R=Image.new('L',(n,n),120); q=ImageDraw.Draw(R)
    P=['#d8c69c','#cdb681','#e6dbc0','#a88a55','#8d7448','#6d6a4a','#7f7f5e','#5a4433','#efe8d6','#c5a871','#93866b','#d8c69c','#7a3b30']
    for i in range(5200):
        L=r.uniform(.0045,.0095)*px; w=L*r.uniform(.30,.46); t=r.uniform(0,np.pi); x,y=r.uniform(0,n,2); c=P[r.integers(len(P))]; k=r.uniform(.86,1.1); col=tuple(int(v) for v in np.clip(rgb(c)*k,0,255)); u=np.linspace(0,2*np.pi,22,endpoint=False); ex=L*np.cos(u); ey=w*np.sin(u)*(1-.25*np.cos(u)**2); X=ex*np.cos(t)-ey*np.sin(t); Y=ex*np.sin(t)+ey*np.cos(t)
        wrap(d,lambda x0,y0:(d.polygon([(x0+p,y0+s) for p,s in zip(X,Y)],fill=col),q.polygon([(x0+p,y0+s) for p,s in zip(X,Y)],fill=95)),x,y,L,n)
    im.filter(ImageFilter.GaussianBlur(.7)).save(OUT+'epis_grain_c.jpg',quality=92); R=np.asarray(R,float)+24*(a-.5)+16*(b-.5); Image.fromarray(np.clip(R,0,255).astype('uint8')).save(OUT+'epis_grain_r.jpg',quality=90)
def straw(n=3072,m=2.0):
    """볏짚을 섞은 흙미장: 밝은 귀리색, 짧은 짚 토막이 표면에 비친다"""
    r=np.random.default_rng(5); px=n/m; a=tnoise(n,(3,7,17,45),6,.62); b=tnoise(n,(120,420,1100),7,.75); C=rgb('#dcd0b6')[None,None]*(1+.13*(a-.5)[...,None]+.11*(b-.5)[...,None]); im=Image.fromarray(np.clip(C,0,255).astype('uint8')); d=ImageDraw.Draw(im); H=Image.new('L',(n,n),110); q=ImageDraw.Draw(H)
    for i in range(3000):
        L=r.uniform(.008,.040)*px; t=r.uniform(0,np.pi); x,y=r.uniform(0,n,2); w=max(1,int(r.uniform(.0009,.0022)*px)); c=rgb(['#c9a95f','#b8944c','#e3cd92','#a3834a','#d8bd7c'][r.integers(5)])*r.uniform(.88,1.08); bd=r.uniform(-.25,.25); u=np.linspace(-1,1,7); X=u*L/2; Y=bd*L/2*u*u; PX=X*np.cos(t)-Y*np.sin(t); PY=X*np.sin(t)+Y*np.cos(t)
        wrap(d,lambda x0,y0:(d.line([(x0+p,y0+s) for p,s in zip(PX,PY)],fill=tuple(int(v) for v in np.clip(c,0,255)),width=w),q.line([(x0+p,y0+s) for p,s in zip(PX,PY)],fill=200,width=w)),x,y,L,n)
    im.filter(ImageFilter.GaussianBlur(.8)).save(OUT+'epis_straw_c.jpg',quality=92); h=np.asarray(H.filter(ImageFilter.GaussianBlur(1.2)),float)+70*(b-.5)+50*(a-.5); Image.fromarray(np.clip(h,0,255).astype('uint8')).save(OUT+'epis_straw_h.jpg',quality=90)
if __name__=='__main__': grain(); straw()
