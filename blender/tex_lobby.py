"""A동 로비·대강당 그림: 석재(ambientCG 실사, CC0: Marble011 짙은 갈색, Marble020 베이지)와 무대 화면(계산으로 그린 창작 이미지)
  석재 원본: /srv/render/a_int/lobby/tex
  python tex_lobby.py [stone|stage|media|campus]  → data/tex/lobby_*.jpg"""
import sys,os,math,numpy as np
from PIL import Image,ImageFilter
OUT=os.environ.get('TEXOUT','/srv/campus/data/tex/')+'lobby_'
def fbm(n,seed,beta=1.7,lo=1.,hi=1e9,asp=1.):
    """이어 붙는 분광 잡음(-1..1 정도, 표준편차 1). lo/hi: 한 장 안의 주파수 범위"""
    r=np.random.RandomState(seed); h,w=n if isinstance(n,tuple) else (n,n); fy=np.fft.fftfreq(h)[:,None]*h; fx=np.fft.rfftfreq(w)[None]*w; f=np.hypot(fx*asp,fy); f[0,0]=1
    a=f**(-beta/1.)*((f>=lo)&(f<=hi)); a[0,0]=0; z=(r.normal(size=a.shape)+1j*r.normal(size=a.shape))*a; o=np.fft.irfft2(z,(h,w)); return (o/o.std()).astype('f4')
def warp(a,dx,dy):
    h,w=a.shape[:2]; Y,X=np.mgrid[0:h,0:w]; x=X+dx; y=Y+dy; x0=np.floor(x).astype(int); y0=np.floor(y).astype(int); u=(x-x0)[...,None] if a.ndim>2 else x-x0; v=(y-y0)[...,None] if a.ndim>2 else y-y0
    g=lambda i,j:a[j%h,i%w]; return (g(x0,y0)*(1-u)+g(x0+1,y0)*u)*(1-v)+(g(x0,y0+1)*(1-u)+g(x0+1,y0+1)*u)*v
def cracks(N,cells,seed,dx,dy):
    """이어 붙는 보로노이 금: 가장 가까운 두 점의 경계까지 거리(한 장=1)"""
    r=np.random.RandomState(seed); J=r.rand(cells,cells,2).astype('f4'); Y,X=np.mgrid[0:N,0:N].astype('f4'); x=((X+dx)/N*cells).astype('f4'); y=((Y+dy)/N*cells).astype('f4'); ix=np.floor(x).astype(int); iy=np.floor(y).astype(int); f1=np.full((N,N),9.,'f4'); f2=f1.copy()
    for i in(-1,0,1):
        for j in(-1,0,1): q=J[(iy+j)%cells,(ix+i)%cells]; d=np.hypot(ix+i+q[...,0]-x,iy+j+q[...,1]-y); f2=np.minimum(f2,np.maximum(d,f1)); f1=np.minimum(f1,d)
    return (f2-f1)/cells*.5
def hx(s): return np.array([int(s[i:i+2],16) for i in(1,3,5)],'f4')/255
def ramp(t,st):
    t=np.clip(t,0,1); p=[q[0] for q in st]; C=np.array([hx(q[1]) for q in st]); return np.stack([np.interp(t,p,C[:,i]) for i in range(3)],-1).astype('f4')
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def save(a,n,q=93): Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8')).save(OUT+n+'.jpg',quality=q,subsampling=0); print(n,a.shape)
SRC='/srv/render/a_int/lobby/tex/'
def stone():
    """실사 대리석의 색만 맞춘다. 짙은 돌은 바탕을 눌러 실금이 또렷하게"""
    a=np.asarray(Image.open(SRC+'Marble011/Marble011_2K-JPG_Color.jpg').convert('RGB'),'f4')/255; l=a.mean(-1,keepdims=True); c=(l+(a-l)*.85).clip(0,1)**1.72*1.10*np.array([1.05,.96,.885],'f4'); save(c,'empe',94)
    a=np.asarray(Image.open(SRC+'Marble020/Marble020_2K-JPG_Color.jpg').convert('RGB'),'f4')/255; b=np.asarray(Image.fromarray((np.tile(a,(1,1,1))*255).astype('uint8')).filter(ImageFilter.GaussianBlur(40)),'f4')/255; c=((b*.42+a*.58)**1.12*np.array([1.03,.955,.885],'f4')).clip(0,1); save(c,'beige',94)
def ridge(W,seed,beta,lo):
    r=np.random.RandomState(seed); f=np.fft.rfftfreq(W*2)*W*2; a=np.where(f>=lo,np.maximum(f,1)**-beta,0); o=np.fft.irfft((r.normal(size=f.size)+1j*r.normal(size=f.size))*a,W*2)[:W]; return o/np.abs(o).max()
def stage():
    """무대 화면의 바탕 석 장(물 위쪽만, 해는 재질이 그린다): 동트기 전, 해가 뜬 뒤, 하늘 가리개(하늘=흰색). 안개 낀 산줄기 다섯 겹"""
    W,H=3584,1512; Y,X=np.mgrid[0:H,0:W].astype('f4'); y=Y/H; x=X/W; sx,sy=.63,.43; hz=.60; w0=.70; n0=int(w0*H); d=np.hypot((x-sx)*W/H*.8,y-sy); wx=fbm((H,W),6,2.,1,30,2.); cl=warp(fbm((H,W),5,1.7,2,500,5.),wx*60,wx*22); k=(sm(cl,.1,2.0)*np.exp(-((y-.25)/.17)**2))[...,None]
    L=[(.545,.090,2.0,11),(.585,.115,2.0,12),(.625,.130,1.9,17),(.665,.125,1.85,14),(.700,.105,1.8,15)]; R=[]
    for warm in(0,1):
        if warm: c=ramp(y/hz,[(0,'#1d3a63'),(.28,'#3f6288'),(.52,'#86939c'),(.72,'#d3a583'),(.88,'#f6bb7c'),(1,'#ffdb9e')]); cw=ramp(np.clip(1.1-d*1.1,0,1),[(0,'#6b7488'),(.45,'#c79a86'),(.8,'#ffcb90'),(1,'#fff0cf')])
        else: c=ramp(y/hz,[(0,'#0a1730'),(.30,'#152c4d'),(.60,'#2b4a6c'),(.82,'#54718a'),(1,'#8d96a0')]); cw=ramp(np.clip(1.1-d*1.1,0,1),[(0,'#1f3350'),(.5,'#3d5673'),(1,'#7f8c9c')])
        c=c*(1-k*.75)+cw*k*.75; C=['#d8a78a','#a98a84','#74727f','#45566b','#22384c'] if warm else ['#5d7389','#48617a','#334d66','#20384f','#122536']; mk=np.ones((H,W,1),'f4')
        for i,((b,a,be,se),col) in enumerate(zip(L,C)):
            base=b-a*(.42+.58*ridge(W,se,be*.86,1.)); h=base-(.0016+.0011*i)*np.abs(ridge(W,se+50,.45,160))*(1+i)*.6; m=sm(Y-h[None]*H,-.8,1.)[...,None]; dp=np.clip((y-(b-a*.55))/(a*.62),0,1)**1.6; q=.86+.14*sm(warp(fbm((H,W),30+i,1.6,3,300,3.),wx*30,wx*10),-1.5,1.5); dp=np.clip(dp*q,0,1)[...,None]
            fog=ramp(np.clip(1.05-d*1.25,0,1),[(0,'#7d8ea0'),(.6,'#d9b59a'),(1,'#ffdcae')] if warm else [(0,'#3a5068'),(.6,'#58708a'),(1,'#7b8ea2')]); q=hx(col)*(1-dp*.72)+fog*dp*.72; c=c*(1-m)+q*m; mk=mk*(1-m)
        f=(np.exp(-((y-w0)/.022)**2)*(.35+.4*sm(fbm((H,W),12,1.8,2,60,5.),-1,1.5)))[...,None]; c=c*(1-f)+ramp(np.clip(1.05-d*1.2,0,1),[(0,'#93a2b0'),(1,'#ffe0b6')] if warm else [(0,'#4a6078'),(1,'#8093a6')])*f; save(c[:n0],'st_w' if warm else 'st_c',93); R.append(c[:n0])
    save(np.repeat(mk[:n0],3,-1),'st_m',92)
def media():
    """로비 안쪽 긴 영상벽: 종이결처럼 겹친 물결(진주색→하늘색→구리색)"""
    W,H=4096,1024; Y,X=np.mgrid[0:H,0:W].astype('f4'); x=X/W; y=Y/H; c=ramp(y,[(0,'#07131f'),(1,'#0d2233')]); r=np.random.RandomState(3)
    for i in range(44):
        t=i/43; b=.02+t*1.02; h=b+.10*np.sin(2*math.pi*(x*1.1+t*.9))*(.4+.6*t)+.045*np.sin(2*math.pi*(x*2.7-t*1.7)+1)+.012*np.sin(2*math.pi*(x*7+t*5)); q=y-h; m=sm(q,0,.0025); sh=np.exp(-np.clip(q,0,1)/.05); col=ramp(np.full_like(x,0)+np.clip(.12+.75*(x*.55+t*.5)+.08*np.sin(9*t+4*x),0,1),[(0,'#0f4c6e'),(.25,'#2f93b5'),(.45,'#a9dbe0'),(.6,'#f4eee0'),(.78,'#e9b27a'),(1,'#a8552f')]); f=(.20+.80*sh)[...,None]; c=c*(1-m[...,None])+col*f*m[...,None]
        k=(np.exp(-((q-.002)/.0022)**2))[...,None]; c=c+k*.35
    save(c,'media')
def campus(media='/srv/campus/site/media/'):
    """대강당 무대 화면: 우리 바깥 렌더(home 시점의 새벽·밤)를 층으로 나눈다. 바깥 정지 화면을 새로 렌더했으면 다시 돌린다
      t_dw 해 뜬 아침   t_off 창이 모두 꺼진 푸른 새벽   t_win 창빛만   t_ord 창이 켜지는 차례(칸마다 다른 밝기)   t_sky 하늘=흰색(해는 재질이 그리고 이 가리개 뒤로 진다)"""
    from scipy import ndimage as nd
    W,H,Y0=2560,1080,70; LU=np.array([.3,.59,.11],'f4')
    def rd(l):
        a=np.asarray(Image.open(media+f'{l}/home.jpg').convert('RGB').crop((0,Y0,W,Y0+H)),'f4')/255; a=a.copy(); L=a[:,1000:]@LU; k=np.arange(310,325); q=int(k[np.argmin(np.median(L[310:325],1))])
        for r in range(q-3,q+4): a[r,1000:]=(a[q-3-(r-q+4),1000:]+a[q+3+(q+4-r),1000:])/2          # 숲에 가로로 난 가는 줄을 메운다
        return a
    dw,ni=rd('dawn'),rd('night'); d=np.asarray(Image.open(media+'depth/home.png').convert('RGB'),'f8'); dist=30000.**((d[...,0]*256+d[...,1])/65535); sk=np.asarray(Image.fromarray(((dist>20000)*255).astype('u1')).resize((2560,1440),Image.LANCZOS).crop((0,Y0,W,Y0+H)),'f4')/255
    L=ni@LU; bg=nd.gaussian_filter(nd.minimum_filter(nd.gaussian_filter(L,1.2),21),8); w=np.clip((L-bg-.05)/.16,0,1)*np.clip((ni[...,0]-ni[...,2]*.72+.10)/.14,0,1)*(sk<.3); w=nd.gaussian_filter(w,.7)
    # 창빛을 끈 푸른 새벽: 빛이 닿은 곳은 새벽 그림의 명암을 푸른 밤 색으로 옮겨 메운다
    ld=dw@LU; m=nd.maximum_filter(w,7)>.10; near=nd.maximum_filter(m,45)&~nd.maximum_filter(m,9)&(sk<.3); hot=np.clip((ni[...,0]*1.25-ni[...,2])/.05,0,1)*(sk<.3); m=m|(nd.gaussian_filter(hot,1.5)>.35); near&=~nd.maximum_filter(m,7)
    K=np.linalg.lstsq(np.stack([np.ones(near.sum()),ld[near],ld[near]**2],1),ni[near],rcond=None)[0]; fill=np.stack([np.ones_like(ld),ld,ld**2],-1)@K; mm=np.clip(nd.gaussian_filter(nd.maximum_filter(m,15).astype('f4'),9)[...,None]*1.35,0,1); off=np.clip(ni*(1-mm)+fill*mm,0,1)
    win=np.clip(ni-off,0,1)*np.clip(nd.gaussian_filter(m.astype('f4'),3)*2,0,1)[...,None]; r=np.random.RandomState(4); gx,gy=46,27; yy,xx=np.mgrid[0:H,0:W]; o=.72*r.rand(H//gy+2,W//gx+2)+.28*(np.arange(H//gy+2)[:,None]/(H//gy+2)); od=o[yy//gy,xx//gx]
    # 아침: 안개를 덜고 그늘의 보랏빛을 눌러 돌과 유리의 제 색을 살린다
    g=np.clip((dw-.06)/.94,0,1)**1.42*1.06; vio=np.clip(g[...,2]-np.minimum(g[...,0],g[...,1]*1.06),0,1); g[...,2]-=vio*.62; g[...,0]-=np.clip(g[...,0]-g[...,1],0,1)*np.clip(vio*9,0,1)*.55; l=(g@LU)[...,None]; g=np.clip(l+(g-l)*1.25,0,1); g=g*(1-sk[...,None]*np.clip(.55-np.linspace(0,1,H)[:,None,None]*2.2,0,1)*np.array([.55,.42,.22],'f4'))
    for a,n,q in((g,'t_dw',94),(off,'t_off',94),(win,'t_win',94),(np.repeat(od[...,None],3,-1),'t_ord',98),(np.repeat(sk[...,None],3,-1),'t_sky',94)): save(a,n,q)
if __name__=='__main__':
    for k in(sys.argv[1:] or['stone','media','campus']): globals()[k]()
