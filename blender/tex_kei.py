"""KEI 전시 화면·모형 텍스처. python tex_kei.py [dem|globe|climate|ring|basin|air|circ|site ...]  (인자 없으면 전부)
자료: 고도=AWS Terrain Tiles(공개 자료), 지구 평균기온 편차=NASA GISTEMP v4, 세종 지형·도로·건물=data/ 의 DEM·OSM. 흐름선은 장식용"""
import sys,os,json,math,io,heapq,csv,urllib.request
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from concurrent.futures import ThreadPoolExecutor
R='/srv/campus/'; O=R+'data/tex/'; CA=os.environ.get('KEI_CACHE','/tmp/kei_cache'); os.makedirs(CA,exist_ok=True)
Image.MAX_IMAGE_PIXELS=None
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'campus-viz/1.0'}),timeout=60).read()
def tiles(z,x0,x1,y0,y1):
    p=f'{CA}/t{z}_{x0}_{x1}_{y0}_{y1}.npy'
    if os.path.exists(p): return np.load(p)
    J=[(x,y) for y in range(y0,y1+1) for x in range(x0,x1+1)]; H=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),'f4')
    def f(a):
        for k in range(4):
            try: return a,np.asarray(Image.open(io.BytesIO(get(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{a[0]}/{a[1]}.png'))).convert('RGB'),'f4')
            except Exception as e: er=e
        raise er
    with ThreadPoolExecutor(12) as t:
        for (x,y),a in t.map(f,J): H[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
    np.save(p,H); return H
def samp(A,fx,fy):
    h,w=A.shape[:2]; fx=np.clip(fx,0,w-1.001); fy=np.clip(fy,0,h-1.001); i=fx.astype(int); j=fy.astype(int); u=fx-i; v=fy-j
    if A.ndim==3: u=u[...,None]; v=v[...,None]
    return A[j,i]*(1-u)*(1-v)+A[j,i+1]*u*(1-v)+A[j+1,i]*(1-u)*v+A[j+1,i+1]*u*v
def smooth(w,h,s,seed,wrap=False):
    r=np.random.RandomState(seed); a=r.rand(h//s+4,w//s+4).astype('f4')
    if wrap: a[:,-4:]=a[:,:4]
    y,x=np.mgrid[0:h,0:w].astype('f4'); fx,fy=x/w*(a.shape[1]-4)+1 if wrap else x/s+1,y/s+1; i=fx.astype(int); j=fy.astype(int); u=fx-i; v=fy-j; u=u*u*(3-2*u); v=v*v*(3-2*v)
    return a[j,i]*(1-u)*(1-v)+a[j,i+1]*u*(1-v)+a[j+1,i]*(1-u)*v+a[j+1,i+1]*u*v
def fbm(w,h,s,seed,o=5,g=.5,wrap=False): t=sum(g**k for k in range(o)); return sum(smooth(w,h,max(2,int(s/2**k)),seed+k*7,wrap)*g**k for k in range(o))/t
def hx(s): return np.array([int(s[i:i+2],16) for i in(1,3,5)],'f4')
def cmap(v,st,pos=None):
    c=np.stack([hx(s) for s in st]); p=np.linspace(0,1,len(st)) if pos is None else np.array(pos); v=np.clip(v,p[0],p[-1]); return np.stack([np.interp(v,p,c[:,k]) for k in range(3)],-1).astype('f4')
def blur(a,s):
    """가우시안(채널별)"""
    r=max(1,int(3*s)); k=np.exp(-np.arange(-r,r+1)**2/(2*s*s)).astype('f4'); k/=k.sum()
    def f(a,ax):
        n=a.shape[ax]; m=1<<int(math.ceil(math.log2(n+2*r+1))); pad=[(0,0)]*a.ndim; pad[ax]=(r,r); b=np.pad(a,pad,'edge'); sh=[1]*a.ndim; sh[ax]=-1
        o=np.fft.irfft(np.fft.rfft(b,m,ax)*np.fft.rfft(k,m).reshape(sh),m,ax); return np.take(o,range(2*r,2*r+n),ax).astype('f4')
    return f(f(a,0),1)
def shade(H,dx,az=315,alt=42,ex=1.):
    gy,gx=np.gradient(H*ex/dx); a,l=math.radians(az),math.radians(alt); n=1/np.sqrt(1+gx*gx+gy*gy); sx,sy=math.sin(a)*math.cos(l),-math.cos(a)*math.cos(l); return np.clip((-gx*sx-gy*sy+math.sin(l))*n,0,1)
def save(a,n,q=93): Image.fromarray(np.clip(a,0,255).astype('uint8')).save(O+n,quality=q) ; print(n,a.shape,flush=True)
def splat(I,x,y,c):
    """점 묶음을 이중선형으로 더함. I:(H,W,3) c:(N,3)"""
    h,w,_=I.shape; k=(x>=0)&(x<w-1.01)&(y>=0)&(y<h-1.01); x,y,c=x[k],y[k],c[k]; i=x.astype(int); j=y.astype(int); u=(x-i)[:,None]; v=(y-j)[:,None]; F=I.reshape(-1,3); q=j*w+i
    for d,m in((0,(1-u)*(1-v)),(1,u*(1-v)),(w,(1-u)*v),(w+1,u*v)):
        for z in range(3): np.add.at(F[:,z],q+d,(m[:,0]*c[:,z]).astype('f4'))
def lines(I,vel,n,steps,st,colf,seed=0,x0=None,wrapx=False,fade=True):
    """속도장을 따라 가는 빛줄기 n가닥"""
    h,w,_=I.shape; r=np.random.RandomState(seed); x,y=(r.rand(n)*w,r.rand(n)*h) if x0 is None else x0; x=x.astype('f4'); y=y.astype('f4'); b=r.uniform(.35,1,len(x)).astype('f4')**2
    for s in range(steps):
        u,v,sp=vel(x,y); c=colf(x,y,sp,s/steps)*(b*((math.sin(math.pi*(s+.5)/steps)) if fade else 1))[:,None]; splat(I,x,y,c); x=x+u*st; y=y+v*st
        if wrapx: x=x%(w-1.02)
def tone(a,k=1.): return 255*(1-np.exp(-np.clip(a,0,None)/255*k))
def merc(lat,z): return (1-np.log(np.tan(np.radians(lat))+1/np.cos(np.radians(lat)))/math.pi)/2*2**z*256

# ---- 금강 유역: 고도에서 물길을 직접 계산
LO=(125.6,129.55); LA=(35.35,37.12); Z=10
def geum():
    p=CA+'/geum.npz'
    if os.path.exists(p): z=np.load(p); return {k:z[k] for k in z}
    n=2**Z; tx=[int((l+180)/360*n) for l in LO]; ty=[int(merc(l,Z)/256) for l in(LA[1],LA[0])]; H=tiles(Z,tx[0],tx[1],ty[0],ty[1])
    fx=lambda lo:(lo+180)/360*n*256-tx[0]*256; fy=lambda la:merc(la,Z)-ty[0]*256
    W=int((LO[1]-LO[0])*728); h_=int((LA[1]-LA[0])/math.cos(math.radians(36.24))*728); lo=np.linspace(*LO,W); la=np.linspace(LA[1],LA[0],h_); D=samp(H,*np.meshgrid(fx(lo),fy(la))).astype('f4'); S0=(blur((D<=0).astype('f4'),14)>.5)&(D<=0); ok=((D>0)|S0).astype('f4'); bad=(D<=0)&~S0; D[bad]=np.maximum(1.5,(blur(np.where(ok>0,D,0),4)/np.maximum(blur(ok,4),1e-3)))[bad]
    m=blur(D,5); bad=(D<m-160)&(m>20); D[bad]=m[bad]                    # 자료 결함(뾰족한 구멍) 메움
    F=blur(D,.7).ravel(); F=np.where(D.ravel()<=0,-1,F); N=F.size; par=np.full(N,-1,'i8'); seen=np.zeros(N,bool); q=[]; F_=F.tolist(); par=par.tolist(); sea=F<=0; seen=(sea.copy()).tolist(); order=[]
    S=sea.reshape(h_,W); ed=np.zeros_like(S); ed[0]=ed[-1]=True; ed[:,0]=ed[:,-1]=True; nb=np.zeros_like(S); nb[1:]|=~S[:-1]; nb[:-1]|=~S[1:]; nb[:,1:]|=~S[:,:-1]; nb[:,:-1]|=~S[:,1:]
    for c in np.flatnonzero((ed&~S)|(S&nb)).tolist(): heapq.heappush(q,(F_[c],c)); seen[c]=True
    dn=(-W,W,-1,1,-W-1,-W+1,W-1,W+1)
    while q:                                                 # 낮은 곳부터 거슬러 올라가며 흐름 방향 결정
        z,c=heapq.heappop(q); order.append(c); x=c%W
        for d in dn:
            m=c+d
            if m<0 or m>=N or abs(m%W-x)>1 or seen[m]: continue
            seen[m]=True; par[m]=c; heapq.heappush(q,(max(F_[m],z+1e-4),m))
    acc=[1.]*N
    for c in reversed(order):
        if par[c]>=0: acc[par[c]]+=acc[c]
    root=list(range(N))
    for c in order:
        if par[c]>=0: root[c]=root[par[c]]
    A=np.array(acc,'f4'); rt=np.array(root); par=np.array(par); od=np.array(order)
    jx=int((126.68-LO[0])/(LO[1]-LO[0])*W); jy=int((LA[1]-36.0)/(LA[1]-LA[0])*h_); w=np.zeros((h_,W),bool); w[jy-130:jy+130,jx-260:jx+160]=True; w=w.ravel()&sea; o=np.flatnonzero(w)[np.argmax(A[w])]; B=rt==o
    km2=(111.32/728*math.cos(math.radians(36.24)))**2; print('금강 유역 면적 km2',B.sum()*km2,'하구',LO[0]+(o%W)/W*(LO[1]-LO[0]),LA[1]-(o//W)/h_*(LA[1]-LA[0]),flush=True)
    sub=np.full(N,-1,'i4'); ar=np.ones(N,'f8'); cut=np.zeros(N,bool)     # 소유역(약 260 km2)
    for c in reversed(order):
        if ar[c]*km2>260: cut[c]=True; ar[c]=0
        if par[c]>=0: ar[par[c]]+=ar[c]
    k=0
    for c in order:
        if par[c]<0 or cut[c]: sub[c]=k; k+=1
        else: sub[c]=sub[par[c]]
    r=dict(D=D,acc=A.reshape(h_,W)*km2,par=par,B=B.reshape(h_,W),sub=sub.reshape(h_,W),out=np.array([o]),order=od); np.savez(p,**r); return r
def rivers(G,lo,la,W,h,amin,wf,sel=None,it=7):
    """물길을 부드러운 선으로 그린 마스크(0..1). wf: 유역면적→선 굵기(px)"""
    h0,w0=G['D'].shape; acc=G['acc'].ravel(); par=G['par']; k=acc>amin
    if sel is not None: k&=sel.ravel()
    c=np.flatnonzero(k&(par>=0)); P=np.stack([c%w0,c//w0],-1).astype('f8'); al=np.full(acc.size,-1,'i8'); al[c]=np.arange(len(c)); pp=al[par[c]]; hp=pp>=0; ch=np.full(len(c),-1,'i8'); od=np.argsort(acc[c]); q=od[hp[od]]; ch[pp[q]]=q
    for _ in range(it): a=np.where(hp[:,None],P[pp],P); b=np.where((ch>=0)[:,None],P[ch],P); P=.5*P+.25*a+.25*b
    sx,sy=W/((lo[1]-lo[0])/(LO[1]-LO[0])*w0),h/((la[1]-la[0])/(LA[1]-LA[0])*h0); X=(P[:,0]-(lo[0]-LO[0])/(LO[1]-LO[0])*w0)*sx*2; Y=(P[:,1]-(LA[1]-la[1])/(LA[1]-LA[0])*h0)*sy*2
    im=Image.new('L',(W*2,h*2)); d=ImageDraw.Draw(im)
    for i in od:
        if hp[i]: w=wf(acc[c[i]])*2; d.line((X[i],Y[i],X[pp[i]],Y[pp[i]]),fill=255,width=max(1,int(round(w)))); 
        if hp[i] and w>3: d.ellipse((X[i]-w/2,Y[i]-w/2,X[i]+w/2,Y[i]+w/2),fill=255)
    return np.asarray(im.resize((W,h),Image.BOX),'f4')/255
def crop(A,lo,la,W,h):
    h0,w0=A.shape[:2]; x=((np.linspace(*lo,W)-LO[0])/(LO[1]-LO[0])*(w0-1)); y=((LA[1]-np.linspace(la[1],la[0],h))/(LA[1]-LA[0])*(h0-1)); return samp(A,*np.meshgrid(x,y))
def subcol(G,seed=3):
    r=np.random.RandomState(seed); n=int(G['sub'].max())+1; return r.rand(n).astype('f4')[G['sub']]
def do_basin():
    G=geum(); W,h=3600,1620; la=(35.47,37.02); d=(la[1]-la[0])/math.cos(math.radians(36.24))*W/h; lo=(127.42-d/2,127.42+d/2)
    lo=(max(lo[0],LO[0]),min(lo[1],LO[1])); D=crop(G['D'],lo,la,W,h); B=np.clip(blur(crop(G['B'].astype('f4'),lo,la,W,h),1.5),0,1)[...,None]; V=crop(subcol(G),lo,la,W,h)
    s=shade(blur(D,1.2),111320*(lo[1]-lo[0])*.806/W,315,45,2.6)[...,None]; t=np.clip(D/900,0,1)
    dim=cmap(t,['#0b2629','#14393a','#23504c','#3a6a61'])*(.35+.95*s); act=(cmap(t,['#1c5b45','#3f8a52','#86b765','#d6e3b0'])*(.72+.5*V[...,None]))*(.35+1.0*s); im=dim*(1-B)+act*B
    sea=np.clip(blur((D<=0).astype('f4'),1.),0,1)[...,None]; sc=cmap(np.clip(-D/60,0,1),['#1d8f93','#0f6272','#083c50']); c=np.abs((np.clip(-D,0,None)/8)%1-.5); sc+=((c<.03)[...,None]*np.array([30,60,60],'f4')); im=im*(1-sea)+sc*sea
    cl=np.abs((blur(D,2)/120)%1-.5)>.47; im+=(cl&(D>5))[...,None]*np.array([26,34,26],'f4')*(.35+B)
    ed=np.abs(blur(B[...,0],1.2)-.5); im+=np.clip(.5-ed,0,.5)[...,None]*2*np.array([235,255,225],'f4')*.85
    o=rivers(G,lo,la,W,h,60,lambda a:.8+math.sqrt(a)*.045); g=rivers(G,lo,la,W,h,9,lambda a:.9+math.sqrt(a)*.12,G['B']); im=im*(1-o[...,None]*.8)+o[...,None]*np.array([70,150,160],'f4')*.8
    gl=blur(g,3)*.9+blur(g,12)*.8+blur(g,34)*.6; im=im*(1-np.clip(g,0,1)[...,None])+g[...,None]*np.array([226,255,252],'f4'); im+=gl[...,None]*np.array([40,190,205],'f4')
    save(im,'kei_basin.jpg')
    # 책상 위 대형 지형 모형(남북 155 km): 고도 + 밑칠 + 빛
    lo,la=(126.52,128.10),(35.50,36.99); W=2400; h=int(W*(la[1]-la[0])/math.cos(math.radians(36.24))/(lo[1]-lo[0])); D=crop(G['D'],lo,la,W,h); B=np.clip(blur(crop(G['B'].astype('f4'),lo,la,W,h),2),0,1)[...,None]; V=crop(subcol(G),lo,la,W,h)[...,None]
    z=np.clip(D,0,2000)/2000*65535; Image.fromarray(z[::3,::3].astype('uint16')).save(O+'kei_dem.png'); Image.fromarray((B[::3,::3,0]*255).astype('uint8')).save(O+'kei_mask.png'); print('model',W,h)
    t=np.clip(D/1000,0,1); s=shade(blur(D,1.),111320*(lo[1]-lo[0])*.806/W,315,50,1.6)[...,None]; a=cmap(t,['#5f7f55','#6f9458','#9db375','#dfe3c4'])*(.8+.35*V)*(.6+.55*s); ot=cmap(t,['#24393b','#33504f','#527069','#9db3aa'])*(.55+.7*s); a=a*np.array([.92,1.02,.86],'f4'); im=a*B+ot*(1-B); sea=(D<=0)[...,None]; im=np.where(sea,np.array([10,58,70],'f4'),im)
    g=rivers(G,lo,la,W,h,24,lambda a:2.6+math.sqrt(a)*.21,G['B']); o=rivers(G,lo,la,W,h,60,lambda a:1.2+math.sqrt(a)*.06,~G['B']); im=im*(1-np.clip(blur(g,2)*1.2,0,1)[...,None]*.8); save(im,'kei_model.jpg')
    e=g[...,None]*np.array([175,250,255],'f4')+(blur(g,4)*.55+blur(g,14)*.35)[...,None]*np.array([20,190,205],'f4')+o[...,None]*np.array([12,60,66],'f4'); ed=np.clip(.5-np.abs(blur(B[...,0],1.5)-.5),0,.5)[...,None]*2; e+=ed*np.array([150,215,120],'f4')*.8
    cl=np.clip(1-np.abs(((blur(D,1.5)/100+.5)%1)-.5)*22,0,1)*(D>30); e+=cl[...,None]*np.array([10,38,30],'f4')*(.25+B); save(e,'kei_model_em.jpg')
def do_globe():
    H=tiles(4,0,15,0,15); W,h=8192,4096; la=np.linspace(90,-90,h); lm=np.clip(la,-85,85); D=samp(H,*np.meshgrid(np.linspace(0,4094,W),merc(lm,4))); lat=np.repeat(la[:,None],W,1).astype('f4'); lon=np.repeat(np.linspace(-180,180,W)[None],h,0).astype('f4')
    n=fbm(W,h,260,3,6,.55,True); dry=np.zeros((h,W),'f4')
    for a,b,rx,ry,k in((8,23,36,9,1),(47,24,13,9,1),(62,38,18,8,.85),(100,41,18,6,.9),(133,-25,16,8,.95),(20,-24,8,7,.75),(-111,33,9,8,.8),(-69,-26,4,13,.9),(45,6,7,6,.7),(72,27,6,4,.7)): dry=np.maximum(dry,k*np.exp(-(((lon-a)/rx)**2+((lat-b)/ry)**2)**1.4))
    v=np.abs(lat)/90+(n-.5)*.28; ld=cmap(v,['#1c5a30','#2c6b36','#4f7d3f','#66854a','#7a8f62','#8f957b','#e9eef0','#ffffff'],[0,.12,.3,.45,.6,.72,.84,1]); dq=np.clip(dry*1.35+(n-.5)*.8,0,1)[...,None]; ld=ld*(1-dq)+cmap(n,['#b98a52','#d9b57c','#ecd3a2'])*dq
    hi=np.clip((D-2600)/1800,0,1)[...,None]; ld=ld*(1-hi*.55)+np.array([150,138,118],'f4')*hi*.55; sn=np.clip((D+np.abs(lat)*62-6900)/700+(n-.5),0,1)[...,None]; gr=((lon>-74)&(lon<-11)&(lat>59)&(D>900))[...,None]|(lat<-63)[...,None]; sn=np.maximum(sn,gr); ld=ld*(1-sn)+np.array([240,246,250],'f4')*sn
    cw=np.maximum(np.cos(np.radians(lat)),.15); s=shade(D/cw*0+D,9000,315,48,9)[...,None]; oc=cmap(np.clip(-D,0,7000)/7000,['#35b3b4','#137f98','#0a4d7c','#07305c','#041d3f'],[0,.03,.3,.65,1]); im=np.where((D>0)[...,None]|((lat<-68)&(D>-5))[...,None],ld*(.45+.85*s),oc*(.72+.4*s))
    ice=np.clip((lat-74+(n-.5)*16)/5,0,1)[...,None]*(D<=0)[...,None]; im=im*(1-ice)+np.array([222,238,244],'f4')*ice
    wx=(fbm(W,h,500,11,4,.5,True)-.5)*900; wy=(fbm(W,h,500,29,4,.5,True)-.5)*520; x,y=np.meshgrid(np.arange(W,dtype='f4'),np.arange(h,dtype='f4')); c0=fbm(W,h,420,41,7,.6,True); cl=samp(c0,(x+wx)%(W-2),np.clip(y+wy,0,h-2)); band=.46+.10*np.exp(-(lat/9)**2)+.11*np.exp(-((np.abs(lat)-52)/14)**2)-.09*np.exp(-((np.abs(lat)-24)/9)**2)
    cl=np.clip((cl-(1.02-band))*6.5,0,1)**1.3; 
    for a,b,rad,k in((138,18,240,1),(-62,24,210,-0+1),(75,-18,190,-1),(-150,36,300,1),(20,-50,300,-1),(-30,50,300,1),(165,-46,280,-1)):   # 소용돌이 구름
        cx,cy=(a+180)/360*W,(90-b)/180*h; dx=(x-cx)*math.cos(math.radians(b)); dy=y-cy; q=np.hypot(dx,dy)/rad; m=q<1.6; th=np.arctan2(dy,dx)[m]; r=q[m]; sp=(.5+.5*np.cos(2*(th*k+np.log(r+.03)*2.6)))**1.2*np.exp(-(r/.8)**2)*(1-np.exp(-(r/.07)**2)); cl[m]=np.maximum(cl[m],np.clip(sp*1.25*(.6+.8*c0[m]),0,1))
    im=im*(1-.86*cl[...,None])+np.array([248,251,255],'f4')*.86*cl[...,None]
    N=100; bl=180/N; row=((90-lat)/bl); pn=np.maximum(8,np.round(2*N*np.cos(np.radians(90-(np.floor(row)+.5)*bl-0)))) ; col=(lon+180)/360*pn; e=np.minimum(np.minimum(row%1,1-row%1)*bl/180*h,np.minimum(col%1,1-col%1)/pn*W*np.maximum(np.cos(np.radians(lat)),.05))+(np.abs(lat)>78)*9; im*=(1-.42*np.clip(1.5-e,0,1))[...,None]    # 발광 패널 이음매
    save(np.asarray(Image.fromarray(np.clip(im,0,255).astype('uint8')).resize((6144,3072),Image.LANCZOS)),'kei_globe.jpg',94)
def do_climate():
    """바람 지도: 어두운 세계 지형 위 흐름선(장식용 흐름장)"""
    W,h=3600,1050; H=tiles(4,0,15,0,15); lo0=-20; lat=np.linspace(78,-48,h); lon=(np.linspace(0,360,W)+lo0+180)%360-180; X_,Y_=np.meshgrid((lon+180)/360*4094,merc(lat,4)); D=samp(H,X_,Y_); s=shade(D,9000,315,48,8)[...,None]; LAT=np.repeat(lat[:,None],W,1).astype('f4')
    im=np.where((D>0)[...,None],cmap(np.clip(D/4500,0,1),['#13363a','#1f4d4a','#3f6d62','#8aa79b'])*(.35+.9*s),cmap(np.clip(-D/6500,0,1),['#0c3440','#07222f','#04141f'])*(.7+.5*s)); co=np.abs(blur((D>0).astype('f4'),1.1)-.5); im+=np.clip(.5-co,0,.5)[...,None]*np.array([70,150,140],'f4')
    r=np.random.RandomState(5); lm=np.radians(lon)[None]; L=LAT+(np.abs(LAT)>24)*0+7.5*np.sin(4*lm+.6)*np.exp(-((np.abs(LAT)-45)/20)**2)+4.5*np.sin(7*lm+1.9)*np.exp(-((np.abs(LAT)-45)/20)**2); mod=(.62+.55*fbm(W,h,520,19,3,.5,True)).astype('f4'); U=(np.exp(-((np.abs(L)-45)/13)**2)*1.5-np.exp(-((np.abs(L)-13)/11)**2)*.8).astype('f4'); V=(-.22*np.sign(L)*np.exp(-((np.abs(L)-15)/10)**2)).astype('f4'); U*=mod; dL=np.gradient(L-LAT,axis=1)*(h/126); V+=U*dL*.9; x,y=np.meshgrid(np.arange(W,dtype='f4'),np.arange(h,dtype='f4'))
    for _ in range(46):
        cx,b=r.rand()*W,r.choice([r.uniform(28,62),r.uniform(8,26),r.uniform(-44,-20)]); cy=(78-b)/126*h; rad=r.uniform(35,120) if b>26 or b<0 else r.uniform(22,50); k=r.uniform(.8,2.0)*np.sign(b)*(1 if r.rand()<.7 else -.7); dx=(x-cx+W/2)%W-W/2; dy=y-cy; q=(dx*dx+dy*dy)/rad**2; g=np.exp(-q)*k/rad*1.6; U+=g*dy; V-=g*dx
    n1=fbm(W,h,300,8,4,.5,True); gy,gx=np.gradient(blur(n1,5)); U+=gy*90; V-=gx*90; S=np.hypot(U,V)
    vel=lambda a,b:(samp(U,a,b),samp(V,a,b),samp(S,a,b)); T=np.zeros((h,W,3),'f4'); PA=(['#0a86a0','#18c2b8','#58e0a0','#e9f3a8','#ffa63d','#ff4f2a'],[0,.35,.7,1.05,1.45,2.1]); lines(T,vel,34000,120,1.5,lambda a,b,sp,t:cmap(sp,*PA)*(.12+.42*np.clip(sp,0,1.9)**1.25)[:,None],2,wrapx=True); T=T+blur(T,6)*.45; g=T.mean(-1,keepdims=True); T=np.clip(g+(T-g)*1.55,0,None); im=im*.7+tone(T,1.75); save(im,'kei_climate.jpg')
def do_ring():
    """바닥 원형 데이터 링: 1880년부터 해마다의 지구 평균기온 편차(NASA GISTEMP v4)"""
    p=CA+'/gistemp.csv'
    if not os.path.exists(p): open(p,'wb').write(get('https://data.giss.nasa.gov/gistemp/tabledata_v4/GLB.Ts+dSST.csv'))
    A=[]
    for q in csv.reader(open(p)):
        if q and q[0].isdigit(): v=[float(t) for t in q[1:13] if '*' not in t]; A.append((int(q[0]),sum(v)/len(v),[float(t) if '*' not in t else None for t in q[1:13]]))
    N=3000; im=Image.new('RGB',(N,N),(2,6,8)); d=ImageDraw.Draw(im,'RGBA'); c=N/2; n=len(A); PA=(['#0b6f86','#1fb0b0','#bfeee0','#fff3d2','#ffb866','#f0673c','#d8362c'],[-.5,-.25,0,.2,.6,1.0,1.4]); r0=.52*c; print('기온 자료',A[0][0],A[-1][0],n)
    pt=lambda r,a:(c+r*math.sin(a),c-r*math.cos(a)); gap=math.radians(14); st=(2*math.pi-gap)/n
    for i,(y,v,m) in enumerate(A):
        a=gap/2+i*st; col=tuple(int(t) for t in cmap(np.array(v),*PA)); r1=r0+(.10+.215*max(0,v+.5)/1.9*1.55)*c
        d.polygon([pt(r0,a+st*.12),pt(r1,a+st*.12),pt(r1,a+st*.88),pt(r0,a+st*.88)],fill=(*col,235))
        for k,t in enumerate(m):                              # 안쪽: 월별 값 열두 칸
            if t is None: continue
            col=tuple(int(q) for q in cmap(np.array(t),*PA)); q0=(.30+k*.0165)*c; d.polygon([pt(q0,a+st*.1),pt(q0+.0125*c,a+st*.1),pt(q0+.0125*c,a+st*.9),pt(q0,a+st*.9)],fill=(*col,150))
        if y%10==0: d.line([pt(.905*c,a),pt((.945 if y%50 else .965)*c,a)],fill=(230,250,245,255),width=5)
    for q,w,al in((.285,5,255),(.508,4,200),(.90,3,190),(.978,10,255)): d.ellipse((c-q*c,c-q*c,c+q*c,c+q*c),outline=(190,250,236,al),width=w)
    for i in range(360): a=i*math.pi/180; d.line([pt(.955*c,a),pt((.965 if i%5 else .972)*c,a)],fill=(150,220,210,120),width=2)
    a=np.asarray(im,'f4'); save(a+blur(a,9)*.35,'kei_ring.jpg')
def do_air():
    """바람 벽: 둥근 바람 입구(가로 .5, 세로 .52)에서 뿜어 나오는 흐름선. 벽 크기 9.6 x 2.84 m, 입구 반지름 1.12 m"""
    W,h=3600,1065; px=W/9.6; cx,cy,r0=W*.5,h*.5,1.16*px; y,x=np.mgrid[0:h,0:W].astype('f4'); dx,dy=x-cx,y-cy; q=np.hypot(dx,dy)+1; n1=blur(fbm(W,h,340,3,5,.55),6); gy,gx=np.gradient(n1); m=np.clip((q-r0)/900,0,1); U=dx/q+gy*260*m+np.sign(dx)*.25*m-dy/q*.5*np.exp(-(q/r0-1)*1.3); V=dy/q*(1-.72*m)-gx*260*m+dx/q*.5*np.exp(-(q/r0-1)*1.3); S=np.hypot(U,V); U/=S; V/=S
    r=np.random.RandomState(3); a=r.rand(15000)*2*math.pi; R0=r0*(1+r.rand(15000)**2*3.4); T=np.zeros((h,W,3),'f4'); f=lambda a,b,sp,t:cmap(np.hypot(a-cx,b-cy)/(W*.5)+(samp(n1,a,b)-.5)*.9,['#eafff6','#7be9d6','#25b7b8','#4fbf7c','#c9e57d','#f3c25c'],[.2,.32,.5,.72,.95,1.2])*.42
    lines(T,lambda a,b:(samp(U,a,b),samp(V,a,b),a),15000,260,2.2,f,4,(cx+np.cos(a)*R0,cy+np.sin(a)*R0)); T+=blur(T,6)*.5; g=T.mean(-1,keepdims=True); T=np.clip(g+(T-g)*1.5,0,None)*(1+1.3*np.clip(q/(W*.5)-.25,0,1))[...,None]; bg=cmap(np.clip(q/(W*.55),0,1),['#0f5a58','#08343a','#052029']); save(bg+tone(T,2.0),'kei_air.jpg')
def do_circ():
    """순환 고리: 다섯 소재의 흐름이 원을 그리며 갈라졌다 다시 모임"""
    N=2400; c=N/2; T=np.zeros((N,N,3),'f4'); r=np.random.RandomState(6); C=['#5fd38a','#38c6c4','#f2c14e','#ee7d55','#cfe6dc']
    for k in range(5):
        n=5200; b=.40+.095*k; off=(r.normal(0,1,n)*.018).astype('f4'); ph=r.rand(n)*2*math.pi; ln=r.uniform(.5,2.2,n); br=r.uniform(.25,1,n)**2; mode=r.randint(0,3,n)
        for s in range(420):
            a=ph+ln*s/420; w=np.sin(a*1.5+k*1.2)**2; sw=np.clip(np.sin(a*2.5+k*1.257+mode),0,1)**2; ra=b+off*(1+1.4*w)+(mode==1)*sw*.085-(mode==2)*sw*.085; x=c+np.cos(a)*ra*c; y=c+np.sin(a)*ra*c; splat(T,x,y,(hx(C[k])[None]*(.26*br*math.sin(math.pi*(s+.5)/420))[:,None]).astype('f4'))
    T+=blur(T,7)*.4; g=T.mean(-1,keepdims=True); T=np.clip(g+(T-g)*1.7,0,None)*1.3; y,x=np.mgrid[0:N,0:N].astype('f4'); q=np.hypot(x-c,y-c)/c; bg=cmap(q,['#0f3a33','#0a2824','#061a18']); im=bg+tone(T,1.4); d=Image.fromarray(np.clip(im,0,255).astype('uint8')); g=ImageDraw.Draw(d,'RGBA')
    for k in range(5):
        for j in range(5): a=k*1.2566+j*.21+.3; ra=(.40+.095*j)*c; X,Y=c+math.cos(a)*ra,c+math.sin(a)*ra; z=20+(j*7+k*5)%14; g.ellipse((X-z,Y-z,X+z,Y+z),fill=(250,255,250,255)); g.ellipse((X-z*1.7,Y-z*1.7,X+z*1.7,Y+z*1.7),outline=(*[int(t) for t in hx(C[j])],220),width=4)
    g.ellipse((c-.29*c,c-.29*c,c+.29*c,c+.29*c),outline=(170,240,215,220),width=5); save(np.asarray(d,'f4'),'kei_circ.jpg')
# ---- 세종 일대 모형(환경평가): 실제 지형·물·길·건물
SX=(-3300,4300); SY=(-1900,2200)
def site():
    z=np.load(R+'data/dem.npz'); a=z['ax']; W=3640; h=int(W*(SY[1]-SY[0])/(SX[1]-SX[0])); x=np.linspace(*SX,W); y=np.linspace(SY[1],SY[0],h); H=np.clip(z['H'],8,400).astype('f4'); S=blur(H,7); k=np.clip((S-58)/25,0,1); H=S*(1-k)+H*k; D=samp(H,*np.meshgrid((x-a[0])/20,(y-a[0])/20)).astype('f4'); return D,W,h
def do_site():
    LON0,LAT0=127.3047,36.495; ll=lambda q:((q['lon']-LON0)*111320*math.cos(math.radians(LAT0)),(q['lat']-LAT0)*110950); D,W,h=site(); P=lambda p:((p[0]-SX[0])/(SX[1]-SX[0])*W*2,(SY[1]-p[1])/(SY[1]-SY[0])*h*2); J=lambda f:json.load(open(R+'data/'+f))['elements']
    def ras(fn): im=Image.new('L',(W*2,h*2)); fn(ImageDraw.Draw(im)); return np.asarray(im.resize((W,h),Image.BOX),'f4')/255
    def wat(d):
        for e in J('water.json'):
            for g in([e['geometry']] if e.get('geometry') and e['tags'].get('natural')=='water' else [m['geometry'] for m in e.get('members',[]) if m.get('geometry')]):
                q=[P(ll(t)) for t in g if t]; len(q)>2 and d.polygon(q,fill=255)
    MA={'motorway','trunk','primary','secondary','motorway_link','trunk_link','primary_link'}
    def road(big): 
        def f(d):
            for e in J('wide_ways.json'):
                k=e.get('tags',{}).get('highway')
                if k and e.get('geometry') and (k in MA)==big and k not in('footway','path','steps','cycleway'): d.line([P(ll(t)) for t in e['geometry'] if t],fill=255,width=9 if big else 4,joint='curve')
        return f
    def bld(d):
        for e in J('wide_buildings.json'):
            if e.get('geometry'): q=[P(ll(t)) for t in e['geometry']]; len(q)>2 and d.polygon(q,fill=255)
    wa,r1,r2,bu=ras(wat),ras(road(True)),ras(road(False)),ras(bld); Ds=blur(D,9); print('site',W,h,wa.mean(),r1.mean(),bu.mean(),D.min(),D.max()); hill=np.clip((Ds-62)/45,0,1); n=fbm(W,h,90,4,5); fo=np.clip(hill*1.5+(n-.62)*1.2*(bu<.1),0,1)*(1-blur(np.clip(bu+r1+r2,0,1),3)); s=shade(Ds,2.5,315,48,1.8)[...,None]
    t=np.clip((Ds-25)/220,0,1); im=cmap(t,['#87948b','#7c9372','#5f8f50','#4a8044'])*(.55+.6*s); im=im*(1-fo[...,None]*.45)+np.array([70,108,58],'f4')*(.45+.7*s)*fo[...,None]*.45; im=im*(1-wa[...,None])+np.array([10,64,78],'f4')*wa[...,None]; im=im*(1-np.clip(r1+r2,0,1)[...,None]*.5)+np.array([176,180,172],'f4')*np.clip(r1+r2,0,1)[...,None]*.5; save(im,'kei_site.jpg')
    cl=lambda st,w:np.clip(1-np.abs(((Ds/st+.5)%1)-.5)*st/np.maximum(np.hypot(*np.gradient(Ds)),.02)/w,0,1); c1=cl(20,1.6)*(Ds>48)*(1-wa); c2=cl(100,2.6)*(Ds>48)*(1-wa); wg=wa*.55+np.clip(blur(wa,2)*(1-blur(wa,2))*4,0,1)
    yy,xx=np.mgrid[0:h,0:W].astype('f4'); mx=SX[0]+xx/W*(SX[1]-SX[0]); my=SY[1]-yy/h*(SY[1]-SY[0]); q=np.hypot(mx-250,my-150); ring=sum(np.clip(1-np.abs(q-r_)/w_,0,1)*k for r_,w_,k in((500,14,1),(1000,11,.8),(1500,9,.6),(2000,7,.45))); scan=np.clip(1-np.abs(q-1250)/260,0,1)**2*.10
    e=(c1*.55+c2*.9)[...,None]*np.array([96,210,150],'f4')*.62+wg[...,None]*np.array([12,150,175],'f4')+(r1*.9+blur(r1,5)*.6)[...,None]*np.array([255,196,110],'f4')*.8+r2[...,None]*np.array([235,195,125],'f4')*.50+(ring+scan)[...,None]*np.array([235,255,245],'f4')*.8+(fo*.10)[...,None]*np.array([90,210,90],'f4')+im*.07+np.clip(blur(bu,14)*1.5,0,1)[...,None]*np.array([255,190,110],'f4')*.13+(np.clip(1-np.minimum(np.abs((mx+125)%250-125),np.abs((my+125)%250-125))/3.6,0,1)*.26+((np.minimum(np.abs((mx+250)%500-250),np.abs((my+250)%500-250))<3.0)&(np.maximum(np.abs((mx+250)%500-250),np.abs((my+250)%500-250))<40))*.8)[...,None]*np.array([215,245,235],'f4')*(1-wa[...,None])+(cl(5,2.6)*(Ds<=48)*(1-wa)*(1-np.clip(blur(bu,8)*2,0,1)))[...,None]*np.array([96,220,170],'f4')*.55; save(e,'kei_site_em.jpg')
    e=(c1*.45+c2*.8)[...,None]*np.array([96,210,150],'f4')*.55+wg[...,None]*np.array([12,150,175],'f4')+(r1*.9+blur(r1,5)*.6)[...,None]*np.array([255,196,110],'f4')*.8+r2[...,None]*np.array([235,195,125],'f4')*.50+(fo*.06)[...,None]*np.array([90,210,90],'f4')+im*.04+np.clip(blur(bu,14)*1.5,0,1)[...,None]*np.array([255,190,110],'f4')*.13; save(e,'kei_site_em4.jpg')      # 모형용: 격자, 십자 표시, 거리 고리를 뺀 판
    # 겹쳐 보는 유리 지도 네 장(투명 PNG): 지형, 물길, 녹지, 도시
    G=[(np.clip(c1+c2,0,1),'#f2fff8'),(np.clip(wg*1.1+blur(wa,14)*.35,0,1),'#35d0e0'),(np.clip(fo*.42*(((xx+yy)%14)<7)+np.clip(1-np.abs(blur(fo,5)-.5)*9,0,1),0,1),'#86e07a'),(np.clip(bu*.9+r1*1.0+r2*.4,0,1),'#ffc777')]
    x0,x1=int(W*.17),int(W*.17)+int(h*.98)
    for i,(a,c) in enumerate(G): a=a[:,x0:x1]; k=np.zeros((*a.shape,4),'f4'); k[...,:3]=hx(c); k[...,3]=np.clip(a,0,1)*255; Image.fromarray(k.astype('uint8')).resize((1500,int(1500*h/(x1-x0))),Image.LANCZOS).save(O+f'kei_lay{i}.png'); print('kei_lay',i)
def do_flow():
    """강줄기 빛의 길 안내: 하구에서 물길을 따라 잰 거리(R 0..1)와 강 자리(G). do_basin 이 만든 kei_model_em.jpg 에서 읽는다"""
    a=np.asarray(Image.open(O+'kei_model_em.jpg'),'f4'); h,W=a.shape[0]//2,a.shape[1]//2; c=np.asarray(Image.fromarray((((a[...,0]>125)&(a[...,2]>175))*255).astype('uint8')).resize((W,h),Image.BOX),'f4')>70; ys,xs=np.where(c); i=np.argmin(xs); D=np.full(h*W,np.inf); C=c.ravel(); s=int(ys[i]*W+xs[i]); D[s]=0; q=[(0.,s)]
    nb=[(d,math.sqrt((abs(d)>1)+(d%W!=0))) for d in(-1,1,-W,W)]+[(d,1.4142) for d in(-W-1,-W+1,W-1,W+1)]; nb=[(d,1. if d in(-1,1,-W,W) else 1.4142) for d,_ in nb]
    while q:
        t,k=heapq.heappop(q)
        if t>D[k]: continue
        for d,w in nb:
            m=k+d
            if 0<=m<h*W and C[m] and t+w<D[m]: D[m]=t+w; heapq.heappush(q,(t+w,m))
    print('가장 먼 물길(px)',D[C&np.isfinite(D)].max()); D/=D[C&np.isfinite(D)].max(); E=np.where(np.isfinite(D)&C,0.,np.inf); q=[(0.,int(k)) for k in np.flatnonzero(E==0)]; heapq.heapify(q)       # 강 옆으로 번지는 빛도 가까운 물길의 값을 쓴다
    while q:
        t,k=heapq.heappop(q)
        if t>E[k] or t>46: continue
        for d,w in nb:
            m=k+d
            if 0<=m<h*W and t+w<E[m]: E[m]=t+w; D[m]=D[k]; heapq.heappush(q,(t+w,m))
    D=np.where(np.isfinite(D),D,0).reshape(h,W); g=np.clip((30-np.where(np.isfinite(E),E,99))/14,0,1).reshape(h,W); Image.fromarray(np.stack([D*255,g*255,g*0],-1).round().astype('uint8')).save(O+'kei_flow.png'); print('kei_flow.png',W,h)
ALL=dict(basin=do_basin,flow=do_flow,globe=do_globe,climate=do_climate,ring=do_ring,air=do_air,circ=do_circ,site=do_site)
if __name__=='__main__':
    for k in sys.argv[1:] or ALL: ALL[k]()
