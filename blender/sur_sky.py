"""하늘·공기·빛 (campus.py 의 'ext' 시간대 네 가지)
===============================================================================
build()   W4.setup() 뒤, W4.assign() 앞에 한 번 부른다(campus.py 가 그렇게 한다). 하는 일:
  1. 하늘 돔 네 개의 그림을 새 하늘로 바꾸고, 해(sun_*)의 방향과 W4.SUN·W4.HORIZ·W4.LOOKS['ext'] 를 새 값으로 덮는다. 'in' 룩은 건드리지 않는다
  2. 달빛(약한 태양등, 조명 그룹 env_night)과 구름 그림자 막(CloudShadow, 해로 가는 그림자 광선에만 보인다)을 놓는다
     먼 산줄기(FarRidges)는 sur_land 가 없을 때만 쓰는 임시 산이다. sur_land 는 실제 고도 자료의 LandFar 를 만들고 이것을 끈다
  3. W4.assign 에 cov(물체가 덮은 비율) AOV 를 더하고 W4._linear 를 lin() 으로 바꿔 거리에 따른 공기와 강 안개를 화소마다 계산한다
     mix(실외→실내)는 실외 비율만큼만 적용하고, in 과 이 부품 없이 만든 장면은 원래 함수를 그대로 쓴다
[하늘] assets/ph/hdri 의 CC0 하늘 사진 세 장을 해가 SUN 의 방위에 오도록 돌리고 색을 다시 잡았다(paint)
  dawn 비늘구름(belfast) · day 뭉게구름(kloofendal) · dusk 층진 구름(kloppenheim_06) · night 같은 저녁 구름을 뒤집어 달빛과 도시 불빛으로 새로 칠함
  카메라는 거의 고도 0~10 도만 보므로 낮은 띠를 세 배로 키우고 구름 가장자리를 다시 만들었다(enlarge)
  결과: CACHE/<시간대>_<VER>_<해 방위>.exr(반구 3072x768, 돔에 쓰임: 조명과 반사) · _hi.npy(고도 0~30 도 12288x1024, 화면에 바로 보이는 하늘) · _hz.npy(지평선 색)
  없으면 build() 가 알아서 굽는다(한 장 1~2 분). paint 를 고치면 VER 를 올린다. 따로 굽기: OUT=폴더 python sur_sky.py bake [day,..] → sky_*.jpg, win_*.png(카메라별로 보이는 하늘)
[조절] LOOK 노출과 색(gnd: 하늘만 낮추기) · LAMP 창 불빛과 가로등 · AIR 공기(beta 거리, low 낮은 층, mist 강 안개, city 도시 불빛) · shadows() 구름 그림자
==============================================================================="""
from lib import *
import world4 as W4, fx, area, os, sys, time
from xp import xp,ON,to,back
A3=W4.A3; CACHE='/srv/render/sur_cache/sky/'; VER='v3'; HD=ROOT+'/assets/ph/hdri/'
LN=W4.LOOKN; EL_HI=30.; WH,HH=12288,1024; WD,HDM=3072,768
# 해: 9월 세종(위도 36.5)에서 실제로 지나가는 자리. 새벽 6:50, 낮 15:10, 노을 17:55 무렵. 밤은 달
# 카메라(clips.STOP)는 모두 동~남쪽을 본다. 낮 해가 남서쪽이면 남서 벽은 밝게, 북서 정면은 비스듬히 스쳐 줄눈과 루버가 도드라진다. 새벽은 역광
SUN={'dawn':(8.5,87),'day':(44,240),'dusk':(7.5,264),'night':(36,222)}
rs_=np.random.RandomState
def sstep(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def dirv(el,az): e,a=np.radians(el),np.radians(az); return np.stack([np.sin(a)*np.cos(e),np.cos(a)*np.cos(e),np.sin(e)],-1)
def bil(a,x,y):
    """a[행,열](열은 돌고 행은 멈춤) 에서 실수 자리 읽기"""
    h,w=a.shape[:2]; y=np.clip(y,0,h-1.001); x=np.mod(x,w); i=x.astype('i4'); j=y.astype('i4'); u=(x-i).astype('f4'); v=(y-j).astype('f4'); i1=(i+1)%w
    if a.ndim==3: u=u[...,None]; v=v[...,None]
    return (a[j,i%w]*(1-u)+a[j,i1]*u)*(1-v)+(a[j+1,i%w]*(1-u)+a[j+1,i1]*u)*v
def lattice(seed): return rs_(seed).rand(256,256).astype('f4')
def vnoise(g,x,y):
    i=np.floor(x); j=np.floor(y); u=(x-i).astype('f4'); v=(y-j).astype('f4'); u=u*u*(3-2*u); v=v*v*(3-2*v); i=i.astype('i4')&255; j=j.astype('i4')&255; i1=(i+1)&255; j1=(j+1)&255
    return (g[j,i]*(1-u)+g[j,i1]*u)*(1-v)+(g[j1,i]*(1-u)+g[j1,i1]*u)*v
# ================================================================ 1. 하늘 굽기: CC0 하늘 사진(assets/ph/hdri)을 돌려 맞추고 색을 다시 잡는다
def photo(name):
    """하늘 사진의 위 반구 (1024,4096,3). 0 행이 지평선"""
    p=f'{CACHE}{name}.npy'
    if os.path.exists(p): return np.load(p).astype('f4')
    im=bpy.data.images.load(HD+name+'.hdr'); W,H=im.size; a=np.empty(W*H*4,'f4'); im.pixels.foreach_get(a); bpy.data.images.remove(im); a=np.clip(a.reshape(H,W,4)[H//2:,:,:3],0,6e4); np.save(p,a.astype('f2')); return a.astype('f4')
def turn(a,su,az,flip=False):
    """사진 속 해(가로 자리 su)를 나침반 방위 az 로 돌린다. flip 이면 해를 중심으로 좌우를 뒤집는다"""
    if flip: a=a[:,::-1]; su=1-su
    return np.roll(a,int(round((((.5-(90-az)/360)%1)-su)*a.shape[1])),1)
def cosmean(a): h=a.shape[0]; e=(np.arange(h)+.5)/h*math.pi/2; w=np.sin(e)*np.cos(e); return float((a.mean((1,2))*w).sum()/w.sum())
def grid(a,az): h,w=a.shape[:2]; E=((np.arange(h)+.5)/h*90)[:,None].astype('f4'); A=((90-(.5-(np.arange(w)+.5)/w)*360)%360).astype('f4'); return E,A[None],((A-az+180)%360-180)[None]
def two(n,a,b): return np.asarray(a,'f4')*n[...,None]+np.asarray(b,'f4')*(1-n[...,None])
def lift(c,E,col,f,h):
    """지평선 쪽 공기: 고도 h 도 안에서 col 로 묻는다"""
    t=(f*np.exp(-(E/h)**1.25))[...,None]; return c*(1-t)+col*t
def cityglow_az(a):
    """도시 불빛이 비치는 방향: 대전(남남동), 세종 신도심(서북서), 조치원(북), 청주(북동)"""
    f=lambda c,w,g:g*np.exp(-(((np.asarray(a)-c+180)%360-180)/w)**2); return f(155,48,1.)+f(300,42,.85)+f(350,26,.4)+f(40,30,.55)+.14
def soften(x,r):
    """가로로 도는 그림을 r*8 화소로 흐린다(8 분의 1 로 줄여 계산)"""
    from PIL import Image
    w=x.shape[1]; q=np.concatenate([x[:,-200:],x,x[:,:200]],1).astype('f4'); q=np.asarray(Image.fromarray(q).resize(((w+400)//8,x.shape[0]//8),Image.BOX)); return np.asarray(Image.fromarray(area.blur(q,r).astype('f4')).resize((w+400,x.shape[0]),Image.BICUBIC))[:,200:-200]
def paint(k):
    """시간대 k 의 하늘 (1024,4096,3). 하늘 평균 밝기 1"""
    el,az=SUN[k]
    if k=='day':                                                            # 뭉게구름. 사진의 보랏빛 하늘을 맑은 파랑으로, 구름은 중성 흰색으로
        a=turn(photo('kloofendal_48d_partly_cloudy_puresky'),.595,az); L=a.mean(-1,keepdims=True); a=a*np.minimum(1,1.5/np.maximum(L,1e-4))**.75; a/=cosmean(a); E,A,d=grid(a,az); q=np.log(np.maximum(a[...,2],1e-4)/np.maximum(a[...,0],1e-4)); s=np.clip((q-.12)/1.05,0,1)[...,None]
        a=a*(s*A3(.94,1.10,1.02)+(1-s)*A3(1.17,1.15,1.10)); L=a.mean(-1,keepdims=True); a=a*(1+.35*s*np.exp(-(E[...,None]/24)**2)); n=np.exp(-(d/70)**2); a=a*(1+.55*np.exp(-(E[...,None]/8)**2)); l=np.log(np.maximum(a.mean(-1),1e-3)); a=a*np.exp(np.clip(l-soften(l,5),-.5,.9)*1.15*np.exp(-(E/9)**2))[...,None]      # 낮은 구름의 결을 살린다
        l=(np.log(np.maximum(a.mean(-1),1e-3))-l)[...,None]; m=.72*np.exp(-(E[...,None]/9)**2)*(1-.75*sstep(l,.02,.30)); a=a*(1-m)+a.mean(-1,keepdims=True)*A3(.72,1.0,1.28)*m; a=lift(a,E,two(n,(1.45,1.95,2.50),(.95,1.52,2.30)),.44,7.0); return lift(a,E,two(n,(2.10,2.48,2.80),(1.45,1.98,2.55)),.76,1.8)
    if k=='dusk':                                                           # 낮게 층진 구름과 금빛 테두리
        a=turn(photo('kloppenheim_06_puresky'),.612,az); L=a.mean(-1,keepdims=True); a=a*np.minimum(1,5./np.maximum(L,1e-4))**.6; a/=cosmean(a); E,A,d=grid(a,az); q=np.log(np.maximum(a[...,2],1e-4)/np.maximum(a[...,0],1e-4)); s=np.clip((q+.1)/1.0,0,1)[...,None]; n=np.exp(-(d/58)**2); lo=np.exp(-(E/20)**2)
        w=two(n*np.ones_like(E),(1.24,.95,.74),(1.22,.92,.86)); b=two(n*np.ones_like(E),(1.04,.99,.92),(.95,.97,1.0)); a=a*(s*b+(1-s)*w); a=a*(1+lo[...,None]*(two(n*np.ones_like(E),(1.18,.99,.80),(1.13,.97,.93))-1)); return lift(a,E,two(n,(2.9,2.0,1.30),(1.02,.88,.92)),.66,2.8)
    if k=='dawn':                                                           # 옅은 분홍 비늘구름과 라벤더빛 하늘
        a=turn(photo('belfast_sunset_puresky'),.605,az); L=a.mean(-1,keepdims=True); a=a/np.maximum(L,1e-4)*np.minimum(L,16)**.62; a/=cosmean(a); E,A,d=grid(a,az); n=np.exp(-(d/60)**2); L=a.mean(-1,keepdims=True); lo=np.exp(-(E/26)**2)[...,None]
        a=L+(a-L)*1.06; a=a*A3(.985,1.015,1.02); a=a*(1+lo*(two(n*np.ones_like(E),(1.16,.965,.92),(1.15,.98,.95))-1)); return lift(a,E,two(n,(3.15,2.02,1.66),(1.46,1.12,1.22)),.80,5.5)
    # 밤: 같은 저녁의 구름을 뒤집어 돌려 쓰고, 색은 달빛과 도시 불빛으로 새로 입힌다
    a=turn(photo('kloppenheim_06_puresky'),.612,205,True); E,A,d=grid(a,205); q=np.log(np.maximum(a[...,2],1e-4)/np.maximum(a[...,0],1e-4)); qs=np.interp(E,[0,3,6,12,25,90],[.30,.42,.42,.68,1.0,1.05]).astype('f4'); L=np.log(np.maximum(a.mean(-1),1e-3))
    al=np.clip((qs-q)/(qs+.35),0,1); near=np.exp(-(d/40)**2-(E/24)**2); al=np.clip(al-near*.55,0,1); al=1-np.exp(-(al*1.55)**1.6); t=np.clip(.62+(L-soften(L,14))*.75,.18,1.3)      # t: 주변보다 밝은 곳과 어두운 곳(구름의 결)
    g=cityglow_az(A); b=two(np.exp(-(E/20)**1.05)*np.ones_like(A),(.86,1.20,1.92),(.30,.56,1.28)); b=b+A3(1.25,.80,.48)*(g*np.exp(-E/5.)*.42)[...,None]; w=A3(1.60,1.04,.68)*(g*np.exp(-E/24)*1.0)[...,None]+A3(.50,.72,1.20)*.62; c=b*(1-al[...,None]*.80)+w*(al*t*.85)[...,None]; return lift(c,E,A3(.66,.96,1.62)+A3(1.0,.66,.42)*(g*.30)[...,None],.70,2.4)
def enlarge(a,seed=3,amp=3.2):
    """아래 30 도 띠를 세 배로 키운다. 부드럽게 늘린 뒤 구름 가장자리를 잔 노이즈로 흩어 흐릿함을 없앤다"""
    from PIL import Image
    n=int(a.shape[0]*EL_HI/90)+6; b=np.log(np.maximum(a[:n],1e-3)); b=np.concatenate([b[:,-8:],b,b[:,:8]],1); q=WH//a.shape[1]; h=HH*n/(a.shape[0]*EL_HI/90); y=(np.arange(HH)+.5)/HH*(n-6)-.5
    u=np.stack([np.asarray(Image.fromarray(b[...,c]).resize((b.shape[1]*q,n*q),Image.BICUBIC)) for c in range(3)],-1)[:,8*q:-8*q]; Y,X=np.meshgrid(((np.arange(HH)+.5)/HH*(a.shape[0]*EL_HI/90)*q-.5).astype('f4'),np.arange(WH,dtype='f4'),indexing='ij'); g1,g2=lattice(seed),lattice(seed+1); dx=dy=0
    for f,m in((1/14.,1.),(1/6.,.6),(1/2.8,.35)): dx=dx+(vnoise(g1,X*f,Y*f*1.3)-.5)*m; dy=dy+(vnoise(g2,X*f,Y*f*1.3)-.5)*m
    r=bil(u,X+dx*amp*2,Y+dy*amp*2); return np.exp(r)
def stars(c,n=5200):
    """화면용 밤하늘의 별(작고 드물게)"""
    r=rs_(9); e=np.degrees(np.arcsin(r.uniform(math.sin(math.radians(5)),math.sin(math.radians(EL_HI)),n))); x=r.randint(0,WH,n); y=(e/EL_HI*HH).astype(int).clip(0,HH-1); m=r.pareto(1.9,n)*.55+.18; t=r.rand(n)[:,None]; col=(np.array((1.,.86,.72))*t+np.array((.78,.90,1.15))*(1-t))*np.minimum(m,5.)[:,None]*sstep(e,5,16)[:,None]; dim=np.clip(1.25-c[y,x].mean(-1)*.35,0,1)[:,None]; c[y,x]+=(col*dim).astype('f4'); return c
def writeexr(p,a):
    import OpenEXR
    h,w,_=a.shape; a=np.ascontiguousarray(np.clip(a[::-1],0,6e4).astype('f2')); al=np.ones((h,w),'f2'); OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage},{'R':a[...,0].copy(),'G':a[...,1].copy(),'B':a[...,2].copy(),'A':al}).write(p)
def path(k,x): return f'{CACHE}{k}_{VER}_{SUN[k][1]}{x}'
def show(a,k): return (back(W4._agx(to(np.ascontiguousarray(a[::-1]*np.asarray(LOOK[k]['w']['env_'+k])*LOOK[k]['gnd']*2**LOOK[k]['exp']).astype('f4')),LOOK[k]))*255).astype('uint8')
def bake(keys=LN,prev=None):
    from PIL import Image
    os.makedirs(CACHE,exist_ok=True)
    for k in keys:
        t=time.time(); a=paint(k); a/=cosmean(a); hz=a[:12].mean(0); F=np.fft.rfft(hz,axis=0); F*=np.exp(-(np.arange(len(F))/12.)**2)[:,None]; hz=np.clip(np.fft.irfft(F,a.shape[1],axis=0),.01,None).astype('f4'); E,_,_=grid(a,0); f=1-sstep(E,0,1.1)[...,None]; a=a*(1-f)+hz[None]*f      # 맨 아래는 지평선 색 하나로(땅의 공기 색과 이어진다)
        lo=np.stack([np.asarray(Image.fromarray(a[...,c].astype('f4')).resize((WD,HDM),Image.BOX)) for c in range(3)],-1); h=enlarge(a)
        if k=='night': h=stars(h)
        put=lambda x,f:(f(path(k,f'_{os.getpid()}'+x)),os.replace(path(k,f'_{os.getpid()}'+x),path(k,x))); put('.exr',lambda q:writeexr(q,lo)); put('_hi.npy',lambda q:np.save(q,np.clip(h,0,6e4).astype('f2'))); put('_hz.npy',lambda q:np.save(q,np.repeat(hz,3,0))); print(k,'하늘',round(time.time()-t,1),'초. 지평선',hz.mean(0).round(2),'천정',a[-60:].mean((0,1)).round(2),flush=True)
        if prev:
            Image.fromarray(show(lo,k)).save(f'{prev}/sky_{k}.jpg',quality=90); az=lambda q:int((.5-(90-q)/360)%1*WH)
            for n_,c,w,e in(('home',126,62,10),('B',103,81,29),('A',144,72,22),('city',170,66,4.5),('D',87,72,19)): i=np.arange(az(c-w/2),az(c-w/2)+int(w/360*WH))%WH; Image.fromarray(show(h[:int(e/EL_HI*HH)][:,i],k)).save(f'{prev}/win_{k}_{n_}.png')
# ================================================================ 2. 룩(노출과 색). w 는 조명 그룹별 세기
# w 의 창 불빛과 가로등(int, city, glow)은 world4 의 원래 밝기(세기 x 노출)를 물려받는다. LAMP 는 거기에 곱하는 값이라 다른 부품이 맞춰 둔 밝기가 유지된다
# gnd: 화면에 보이는 하늘과 먼 공기만 낮추는 비율(사진가의 그라데이션 필터처럼). 땅을 비추는 빛은 그대로다
# 하늘 그림은 평균 밝기 1 로 맞춰 두었다. 해(sun_*)는 세기 4 의 태양등이라 낮은 해:하늘 = 4*w:3.14*w
LOOK={
 'dawn':dict(w={'env_dawn':A3(.98,.97,1.04)*.62,'sun_dawn':A3(1.,.68,.47)*1.75},exp=1.72,sh=A3(.98,1.0,1.03),hi=A3(1.025,1.0,.965),sat=.98,con=1.12,gnd=.66,ray=.22,bloom=.20,olive=.75,tone=np.array([[-.012,.0,.014],[.018,.004,-.016]],'f4')),
 'day':dict(w={'env_day':A3(1.,1.,1.)*.54,'sun_day':A3(1.,.94,.86)*3.5},exp=1.05,sh=A3(.975,1.0,1.035),hi=A3(1.015,1.0,.985),sat=1.06,con=1.20,gnd=1.18,ray=0.,bloom=.10,olive=.85,tone=np.array([[-.014,.0,.018],[.014,.004,-.012]],'f4')),
 'dusk':dict(w={'env_dusk':A3(1.,.95,1.0)*.50,'sun_dusk':A3(1.,.62,.36)*1.9},exp=1.80,sh=A3(.96,.985,1.07),hi=A3(1.04,1.0,.945),sat=1.02,con=1.13,gnd=.50,ray=.12,bloom=.22,olive=.70,tone=np.array([[-.028,-.002,.034],[.026,.002,-.024]],'f4')),
 'night':dict(w={'env_night':A3(.70,.93,1.24)*.15},exp=1.25,sh=A3(.95,.99,1.08),hi=A3(1.05,1.0,.93),sat=.96,con=1.14,gnd=.52,ray=0.,bloom=.34,olive=.75,tone=np.array([[-.014,.002,.020],[.026,.004,-.022]],'f4'))}
LAMP={'dawn':dict(int=.9,city=.9,glow=.8),'day':dict(int=1.,city=1.,glow=1.),'dusk':dict(int=.9,city=.9,glow=.9),'night':dict(int=1.1,city=1.35,glow=1.)}
for _k in LN: LOOK[_k].update(fog=1.,fogh=30.,sca=0.,far=0.,hz=0.,haze=A3(0,0,0))        # fog: 'mix' 에서 실외 비율(1→0)을 읽는 표시로 쓴다
# ================================================================ 3. 공기
# beta: 1 km 에 옅어지는 정도(빨강,초록,파랑. 파랑이 커야 중간 거리가 푸르다) · low,lowh: 골짜기에 고이는 낮은 층(1 km 당, 두께 m) · mist,misth: 강 안개(1 km 당, 두께 m)
# mc: 안개 색(하늘 평균에 대한 비율) · ms: 해 쪽에서 안개가 밝아지는 정도 · city: 도시 위 공기의 불빛
AIR={
 'dawn':dict(beta=(.058,.076,.104),low=.16,lowh=55.,mist=15.,misth=10.,mc=(1.12,.90,.92),ms=.10,city=0.),
 'day':dict(beta=(.030,.045,.074),low=.022,lowh=90.,mist=0.,misth=9.,mc=(1.15,1.2,1.25),ms=0.,city=0.),
 'dusk':dict(beta=(.055,.080,.120),low=.12,lowh=60.,mist=2.6,misth=8.,mc=(.95,.74,.76),ms=.06,city=.0),
 'night':dict(beta=(.045,.055,.075),low=.12,lowh=60.,mist=3.0,misth=8.,mc=(.75,.95,1.3),ms=0.,city=.30)}
CITYC=A3(1.,.62,.34)
MR=4800.; MP=10.; _HI={}; _MAP={}
def hi(k):
    if k not in _HI: _HI[k]=(np.load(path(k,'_hi.npy'),mmap_mode='r'),np.load(path(k,'_hz.npy')),W4_lo(k))
    return _HI[k]
def W4_lo(k):
    """돔에 쓰인 그림과 같은 값(경계 화소에서 하늘을 정확히 빼기 위해)"""
    import OpenEXR
    with OpenEXR.File(path(k,'.exr'),separate_channels=True) as f: C=f.parts[0].channels; return np.stack([C[q].pixels for q in 'RGB'],-1)[::-1]
def skyat(k,v,full=True):
    """시선 방향(n,3) → 하늘색. full: 화면용 자세한 그림(30도 위는 돔 그림)"""
    H,hz,L=hi(k); u=.5-np.arctan2(v[:,1],v[:,0])/(2*math.pi); e=np.degrees(np.arcsin(np.clip(v[:,2],-1,1))); h,w,_=L.shape; o=bil(L,(u*w-.5).astype('f4'),(e/90*h-.5).astype('f4')).astype('f4')
    if full:
        m=e<EL_HI-.2
        if m.any(): q=bil(H,(u[m]*WH-.5).astype('f4'),(e[m]/EL_HI*HH-.5).astype('f4')).astype('f4'); b=sstep(e[m],EL_HI-3,EL_HI-.2)[:,None]; o[m]=q*(1-b)+o[m]*b
    return o
def maps():
    """안개가 고이는 자리(강과 낮은 땅)와 도시 불빛 지도. 한 칸 10 m"""
    if 'm' in _MAP: return _MAP['m']
    p=f'{CACHE}maps_{VER}.npy'
    if os.path.exists(p): m=np.load(p)
    else:
        if area.Hg is None: area.ground()
        n=int(2*MR/MP)+1; ax=np.linspace(-MR,MR,n); q=(ax+area.E0)/area.STEP; X,Y=np.meshgrid(q,q); W=area.WM; r=np.maximum(area.blur(W,5),area.blur(W,16)*.9); low=1-sstep(area.Hg,-19,6); low=area.blur(low,6); g=lattice(77); x,y=np.meshgrid(ax,ax); x=x*.84+y*.54; y_=-ax[None]*.54+ax[:,None]*.84
        N_=sum((vnoise(g,x/520*f+i*13,y_/210*f+i*29)-.5)*a for i,(f,a) in enumerate(((1,1.),(2.1,.55),(4.3,.32),(9.,.18)))); N_=np.clip(.5+N_*1.15,0,1.4); f=np.clip(r*1.05+low*.42,0,1); F=bil(f.astype('f4'),np.clip(X,0,f.shape[1]-1.01),Y)*(.18+1.35*N_**1.5)
        B=area.raster([[tuple(ll(q['lon'],q['lat'])) for q in e['geometry']] for e in area.J('wide_buildings.json')['elements'] if len(e.get('geometry') or [])>3]); C=area.blur(B,9)*.7+area.blur(B,30)*.9; C=bil(C.astype('f4'),np.clip(X,0,C.shape[1]-1.01),Y); m=np.stack([F,C],-1).astype('f4'); np.save(f'{p[:-4]}_{os.getpid()}.npy',m); os.replace(f'{p[:-4]}_{os.getpid()}.npy',p)
    _MAP['m']=m; return m
def mapat(m,x,y):
    n=m.shape[0]; x=x.astype('f4'); y=y.astype('f4'); x=xp.clip((x+MR)/MP,0,n-1.01); y=xp.clip((y+MR)/MP,0,n-1.01); i=x.astype('i4'); j=y.astype('i4'); u=(x-i)[...,None]; v=(y-j)[...,None]; return (m[j,i]*(1-u)+m[j,i+1]*u)*(1-v)+(m[j+1,i]*(1-u)+m[j+1,i+1]*u)*v
def mist(k,V,d,c0,n=16):
    """시선을 따라 강 안개와 도시 불빛을 더해 간다. V(m,3) d(m,) → 투과(m,), 도시 빛(m,). 낮은 층을 지나는 화소만 계산한다"""
    a=AIR[k]; h=a['misth']; zb=-20.; T=xp.ones_like(d); E=xp.zeros_like(d)
    if a['mist']<=0 and a['city']<=0: return T,E
    top=zb+h*3. if not a['city'] else 80.; vz=V[:,2]; q=xp.where(xp.abs(vz)<1e-4,1e-4,vz); ti=(top-c0[2])/q
    if c0[2]>top: t0=xp.where(vz<0,ti,xp.float32(1e9)); t1=d
    else: t0=xp.zeros_like(d); t1=xp.where(vz>0,xp.minimum(d,ti),d)
    L=t1-t0; on=xp.nonzero(L>1)[0]
    if not len(on): return T,E
    if 'x' not in _MAP: _MAP['x']=to(maps())
    M_=_MAP['x']; v=V[on]; t0=t0[on]; L=L[on]; tau=xp.zeros_like(L); em=xp.zeros_like(L); ds=L/n/1000.
    for i in range(n):
        t=t0+L*(i+.5)/n; hh=xp.maximum(c0[2]+v[:,2]*t-zb,0); q=mapat(M_,c0[0]+v[:,0]*t+hh*2.2,c0[1]+v[:,1]*t-hh*1.4)
        if a['city']: em=em+a['city']*q[:,1]*xp.exp(-hh/45.)*ds*xp.exp(-tau)
        tau=tau+a['mist']*q[:,0]*xp.exp(-(hh/h)**1.5)*ds
    T[on]=xp.exp(-tau).astype('f4'); E[on]=em.astype('f4'); return T,E
def lin(P,kind,k):
    if kind=='in' or 'cov' not in P or 'dist' not in P or not W4.HORIZ.get('sur_sky'): return W4._linear_old(P,kind,k)
    g=W4.LOOKS[kind][k]; m=float(g.get('fog',1.)); c=0
    for n,w in g['w'].items():
        if 'Combined_'+n in P: c=c+xp.nan_to_num(P['Combined_'+n],posinf=0,neginf=0)*to(np.asarray(w,'f4'))
    q=AIR[k]; cv=xp.squeeze(to(P['cov'])); h,w=cv.shape; A=xp.maximum(cv,1e-3); a=xp.clip(cv,0,1); d=xp.squeeze(to(P['dist']))/A; z=xp.squeeze(to(P['alt']))/A; V=fx.rays((h,w)); we=to(np.asarray(g['w'].get('env_'+k,0),'f4')); sk=we*float(W4.LOOKS['ext'][k].get('gnd',1.)*m+1-m); C=[float(v) for v in bpy.context.scene.camera.matrix_world.translation]
    # 하늘: 돔 그림을 정확히 빼고 자세한 그림을 넣는다
    F=c.reshape(-1,3); a=a.ravel(); i=xp.nonzero(a<.998)[0]
    if len(i): v=back(V.reshape(-1,3)[i]); s0=to(skyat(k,v,False))*we; s1=to(skyat(k,v))*sk; b=(1-a[i])[:,None]; G=xp.where(a[i][:,None]>.002,xp.maximum(F[i]-b*s0,0),0); F=F.copy(); F[i]=G
    # 물체: 강 안개 → 거리에 따른 공기
    hz=to(hi(k)[1]); n=hz.shape[0]; o=xp.zeros_like(F); sun=to(fx.sundir(*SUN[k])) ; ws=to(np.asarray(g['w'].get('sun_'+k,0),'f4'))*4; mc=to(A3(*q['mc']))*we; be=to(A3(*q['beta'])); H=q['lowh']; D=xp.clip(d.ravel(),0,4e4); Z=z.ravel(); VV=V.reshape(-1,3); step=600000
    for s in range(0,F.shape[0],step):
        e=slice(s,s+step); v=VV[e]; dd=D[e]; zz=Z[e]; aa=a[e][:,None]; f=F[e]; dz=zz-C[2]; dz=xp.where(xp.abs(dz)<.5,.5,dz); ex=lambda t:xp.exp(-xp.maximum(t+20.,0)/H)
        tl=xp.clip(dd*H*(ex(xp.float32(C[2]))-ex(zz))/dz,0,None)/1000.*q['low']; T=xp.exp(-m*(dd[:,None]/1000.*be+tl[:,None])); hc=hz[xp.minimum(((.5-xp.arctan2(v[:,1],v[:,0])/(2*math.pi))%1*n).astype('i4'),n-1)]*sk
        Tm,em=mist(k,v,dd,C); Tm=(1-m*(1-Tm))[:,None]; mu=xp.clip(v@sun,0,1); lf=mc+(q['ms']*(mu**6+.25*mu)[:,None]*ws if q['ms'] else 0)
        f=f*Tm+aa*lf*(1-Tm); f=f*T+aa*hc*(1-T); o[e]=f+(aa*(em*m)[:,None]*to(CITYC)*to(np.asarray(g['w'].get('city',0),'f4')) if q['city'] else 0)
    if len(i): o[i]=o[i]+b*s1
    return o.reshape(h,w,3).astype('f4')
def assign(city=lambda o:False):
    W4._assign_old(city); g=bpy.data.node_groups.get('Haze')
    if g and bpy.data.materials.get('dome_day') and W4.HORIZ.get('sur_sky'): a=bpy.context.view_layer.aovs.add(); a.name='cov'; a.type='VALUE'; x=g.nodes.new('ShaderNodeOutputAOV'); x.aov_name='cov'; x.inputs['Value'].default_value=1.
def patch():
    if not hasattr(W4,'_linear_old'): W4._linear_old=W4._linear; W4._assign_old=W4.assign; W4._lamps={k:{n:np.asarray(W4.LOOKS['ext'][k]['w'][n])*2**W4.LOOKS['ext'][k]['exp'] for n in('int','city','glow')} for k in LN}
    W4._linear=lin; W4.assign=assign; W4.HORIZ['sur_sky']=1
    def linear(P,kind,k): n={'Combined_'+q for q in W4.LOOKS[kind][k]['w']}|{'haze','dist','alt','cov'}; return back(W4._linear({q:to(v) for q,v in P.items() if q in n},kind,k))
    W4.linear=linear
    for k in LN: W4.LOOKS['ext'][k].clear(); W4.LOOKS['ext'][k].update({**LOOK[k],'w':{**LOOK[k]['w'],**{n:(v*LAMP[k][n]/2**LOOK[k]['exp']).astype('f4') for n,v in W4._lamps[k].items()}}}); W4.HORIZ[k]=(np.load(path(k,'_hz.npy'))[::4],0.); W4.SUN[k]=SUN[k]
# ================================================================ 4. 장면에 놓는 것
def dome(k):
    m=bpy.data.materials['dome_'+k]; T=m.node_tree
    for n in list(T.nodes):
        if n.type=='TEX_ENVIRONMENT' and n.image: im=n.image; n.image=None; im.users or bpy.data.images.remove(im)
    T.nodes.clear(); N=NT(T); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeNewGeometry').outputs['Incoming']); x,y,z=[N.math('MULTIPLY',q.outputs[i],-1.) for i in range(3)]
    u=N.math('SUBTRACT',.5,N.math('DIVIDE',N.math('ARCTAN2',y,x),2*math.pi)); v=N.math('MINIMUM',N.math('MAXIMUM',N.math('DIVIDE',N.math('ARCSINE',z),math.pi/2),.5/HDM),1-.5/HDM); t=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeCombineXYZ',i0=u,i1=v).outputs[0]); t.image=bpy.data.images.load(path(k,'.exr'),check_existing=True); t.interpolation='Linear'; t.extension='REPEAT'
    N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeAddShader',i0=N.n('ShaderNodeEmission',Color=t.outputs[0]).outputs[0],i1=N.n('ShaderNodeBsdfTransparent').outputs[0]).outputs[0]); m.cycles.emission_sampling='NONE'
def lamp(o,k): o.rotation_euler=Vector([float(v) for v in dirv(*SUN[k])]).to_track_quat('Z','Y').to_euler()
def shadows(R=14000.,n=1024,z=1400.):
    """구름 그림자. 해로 가는 그림자 광선에만 보이는 막. 빨강: 낮(여기저기 부드러운 그늘, 단지는 늘 햇빛 속), 초록: 새벽·노을(산과 들에 넓고 옅게)"""
    ax=(np.arange(n)+.5)/n*2*R-R; X,Y=np.meshgrid(ax,ax); g=lattice(41); f=lambda s,o,a=1.5:sum((vnoise(g,X/s*2.03**i+o+7*i,Y/s/a*2.03**i+o*2+3*i)-.5)*.55**i for i in range(6)); r=np.hypot(X-30,Y-0)
    G7=lattice(7); q=sum((vnoise(G7,X/880*2.03**i+3+7*i,Y/1200*2.03**i+6+3*i)-.5)*.52**i for i in range(6)); d=sstep(q,.07,.27)*sstep(r,350,700)      # 씨앗 7: 단지와 아파트 지구는 햇빛, 동쪽 산·강변·강 건너 산에 그늘
    l=sstep(f(2600.,21.,1.),.05,.40)*sstep(r,900,2400); a=np.stack([1-.62*d,1-.5*l,np.ones_like(d),np.ones_like(d)],-1).astype('f4')
    im=bpy.data.images.new('cloudshadow',n,n); im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(a.ravel()); im.pack(); m=bpy.data.materials.new('cloudshadow'); m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); G=N.n('ShaderNodeNewGeometry'); p=N.n('ShaderNodeSeparateXYZ',i0=G.outputs['Position']); i=N.n('ShaderNodeSeparateXYZ',i0=G.outputs['Incoming']); iz=N.math('ABSOLUTE',i.outputs[2]); t=N.math('DIVIDE',p.outputs[2],N.math('MAXIMUM',iz,.02))
    uv=[N.math('ADD',N.math('DIVIDE',N.math('ADD',p.outputs[q],N.math('MULTIPLY',i.outputs[q],t)),2*R),.5) for q in(0,1)]; t=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeCombineXYZ',i0=uv[0],i1=uv[1]).outputs[0]); t.image=im; t.extension='EXTEND'; s=N.n('ShaderNodeSeparateColor',i0=t.outputs[0]); hi_=N.math('GREATER_THAN',iz,.4); v=N.math('ADD',N.math('MULTIPLY',s.outputs[0],hi_),N.math('MULTIPLY',s.outputs[1],N.math('SUBTRACT',1,hi_)))
    N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeBsdfTransparent',Color=N.n('ShaderNodeCombineColor',i0=v,i1=v,i2=v).outputs[0]).outputs[0]); q=60000; me=bpy.data.meshes.new('CloudShadow'); me.from_pydata([(-q,-q,z),(q,-q,z),(q,q,z),(-q,q,z)],[],[(0,1,2,3)]); me.materials.append(m); o=bpy.data.objects.new('CloudShadow',me); bpy.context.scene.collection.objects.link(o)
    for v in('camera','diffuse','glossy','transmission','volume_scatter'): setattr(o,'visible_'+v,False)
    o['lg']='int'; return o
PEAKS=[(36.3425,127.2056,845,3.2),(36.4025,127.2806,573,1.9),(36.4183,127.3625,364,1.7),(36.4756,127.2133,354,1.6),(36.3878,127.4450,429,2.4),(36.3047,127.4925,598,2.6),(36.6606,127.2250,460,2.2),(36.5300,127.0500,614,3.0),(36.6300,127.3500,457,2.2),(36.5300,127.4600,373,1.9),(36.6100,127.2700,262,1.2),(36.5600,127.4100,292,1.4)]     # 둘레의 실제 산(위도, 경도, 높이 m, 퍼짐 km)
def ridges(r0=5200.,r1=36000.,na=2160,nr=64):
    """먼 산줄기. 골짜기는 땅 아래로 내려가 있어 다른 부품의 평지와 겹쳐도 된다"""
    a=np.arange(na)/na*2*math.pi; r=r0*(r1/r0)**(np.arange(nr)/(nr-1)); A_,R_=np.meshgrid(a,r); X,Y=R_*np.sin(A_),R_*np.cos(A_); g=lattice(19); x,y=X/1000,Y/1000; wx=vnoise(g,x/9+5,y/9+8)-.5; wy=vnoise(g,x/9+50,y/9+31)-.5; x2,y2=x+wx*5,y+wy*5; rd=0; am=1.; W=0
    for i in range(6): f=2.05**i/7.5; n=vnoise(g,x2*f+11*i,y2*f+5*i); rd=rd+(1-np.abs(2*n-1))**1.7*am; W+=am; am*=.47
    rd=rd/W; big=vnoise(g,x/14+3,y/14+77); z=-70+rd**1.35*(230+330*big)*(.55+.45*sstep(R_,6000,16000))
    for la,lo,H,s in PEAKS: px,py=ll(lo,la); q=np.exp(-(np.hypot(X-px,Y-py)/(s*1000))**1.35); z=np.maximum(z,(H-36)*q*(.70+.42*rd)-60*(1-q))
    e=sstep(R_,r0,r0*1.25); z=z*e-60*(1-e); V_=np.stack([X,Y,z],-1).reshape(-1,3); I_=np.arange(nr*na).reshape(nr,na); J=np.roll(I_,-1,1); Q=np.stack([I_[:-1],I_[1:],J[1:],J[:-1]],-1).reshape(-1,4)
    me=bpy.data.meshes.new('FarRidges'); me.vertices.add(len(V_)); me.vertices.foreach_set('co',V_.astype('f4').ravel()); me.loops.add(Q.size); me.loops.foreach_set('vertex_index',Q.ravel().astype('i4')); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start',np.arange(0,Q.size,4)); me.polygons.foreach_set('use_smooth',np.ones(len(Q),bool)); me.update(calc_edges=True)
    m=bpy.data.materials.new('farridge'); m.use_nodes=True; N=NT(m.node_tree); p=m.node_tree.nodes['Principled BSDF']; p.inputs['Roughness'].default_value=1; p.inputs['Specular IOR Level'].default_value=.1; v=N.n('ShaderNodeNewGeometry').outputs['Position']; N.t.links.new(N.mix(N.ramp(N.noise(v,.0011,7,.62),[(.38,0.),(.64,1.)]),(.020,.036,.016,1),(.046,.066,.028,1)),p.inputs['Base Color']); me.materials.append(m); o=bpy.data.objects.new('FarRidges',me); bpy.context.scene.collection.objects.link(o); return o
def build():
    t=time.time(); os.makedirs(CACHE,exist_ok=True); miss=[k for k in LN if not all(os.path.exists(path(k,x)) for x in('.exr','_hi.npy','_hz.npy'))]
    if miss: print('하늘을 새로 굽는다',miss,flush=True); bake(miss)
    for k in LN:
        dome(k); o=bpy.data.objects.get('sun_'+k)
        if o: lamp(o,k); o.data.angle=.0095 if k=='day' else .013
    l=bpy.data.lights.new('moon','SUN'); l.energy=1.5; l.angle=.012; l.color=(.72,.84,1.); o=bpy.data.objects.new('moon',l); bpy.context.scene.collection.objects.link(o); lamp(o,'night'); o['lg']='env_night'
    shadows(); ridges(); patch(); print('sur_sky',round(time.time()-t,1),'초',flush=True)
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='bake':
    o=os.environ.get('OUT','/tmp'); os.makedirs(o,exist_ok=True); bake(sys.argv[2].split(',') if len(sys.argv)>2 else LN,o)
