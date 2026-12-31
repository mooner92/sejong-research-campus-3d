"""땅 표면과 물 (반곡동 전역 + 지평선 산세)
===============================================================================
build(parts=None)  전부 만든다. parts 로 일부만: terrain(땅, 먼 산) water(강·샛강·연못) yard(제2연구청사 터) park(강변 운동장·데크·쉼터·태양광 주차장) field(단지 남쪽 잔디 운동장, 테니스장) lots(태양광 주차장의 차, 산자락 옹벽. 임시 주차장의 차는 sur_road.lotcars)
                   paths(산책로) ringbridge(금강의 둥근 보행교) weeds(빈 땅의 풀 무더기, 단지에서 330 m 안)
bake()             없는 것만 굽는다: 높이 → 메시 → 색(가까이 .8 m, 멀리 4 m) → 결 무늬. 모두 CACHE 에 남는다. 모양을 바꾸면 VER 를 올린다(처음 굽는 데 3~6분, 구워 두면 build 25초)
                   python sur_land.py bake   · LANDLOW=2 는 색 지도를 반쪽 해상도로 빨리 구워 볼 때
                   정자 언덕(단지 북서쪽)의 모양과 둘레 길은 sur_hill.py 가 정한다. 여기서는 그 높이(SH.lift)와 풀 색(SH.tone)을 얹고, 지도의 그 자리 보행로(SH.WAYS)는 그리지 않는다
[다른 팀이 쓸 것]  bpy 없이 읽을 수 있다
  H(x,y) HH(X,Y)   실제 땅 높이(한 점 / 배열). 거의 D.h 와 같고(±.3 m), 강가·샛강·공사장·운동장만 다르다. 나무나 풀은 이 값으로 심으면 뜨지 않는다
  YARD             공사장 가림막 선      COURT SOLAR  운동장·테니스장·임시 주차장(COURT 의 turf·clay·lot)·태양광 주차장 자리. sur_wood 가 이 다각형 안에는 심지 않는다      fz() yz()  남쪽 운동장과 공사장 바닥의 높이      stream() ponds()  샛강 가운뎃선과 수면, 연못
[자료]  높이: area.Hg(10 m) + 잔기복. 길 팀이 구운 차도·보도(geo_*.npz)가 있으면 그보다 아래로 누른다. 먼 산: 공개 고도 자료(AWS terrarium, dem.npz 와 같은 출처)를 40 km 까지 받아 둔 demfar.npz
        색: 우리 색표(PAL)로 직접 칠한다. 위성사진에서는 D.mask('green') 처럼 풀·흙의 분포(8 m 로 흐린 비율)만 읽는다. 결 무늬(tile)도 직접 그렸다
[짜임]  땅은 네갈래나무 메시 하나(±4.6 km, 칸 1~64 m)와 바깥 고리(±37 km, 칸 64~1024 m). 경계의 정점이 같아 틈이 없다
        재질 sl_ground: 색 지도 x 결 무늬(37 m, 13.7 m 두 겹) + 높낮이 범프. 멀어질수록 잔무늬를 줄여 움직일 때 반짝이지 않는다. 1.3 km 밖 숲은 수관 무늬
        강: 얕은 곳은 바닥이 비치고 깊이에 따라 짙어진다. 물결은 물길(FLOW) 방향으로 길고, 잔잔한 띠와 바람 자리가 갈린다
===============================================================================
"""
from lib import *
import os,time
import sur_data as D, area, sur_hill as SH
from PIL import Image,ImageDraw,ImageFilter
CACHE=os.environ.get('LANDCACHE','/srv/render/sur_cache/land/'); VER='c2'; rng=np.random.RandomState
E1=4608.; SEA=-20.; F4='f4'
def log(*a): print('   땅:',*a,flush=True)
# ================================================================ 도구
def sm(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def box1(a,r,ax):
    if r<1: return a
    a=np.moveaxis(a,ax,0); n=len(a); c=np.cumsum(np.concatenate([np.repeat(a[:1],r+1,0),a,np.repeat(a[-1:],r,0)]).astype('f8'),0); return np.moveaxis(((c[2*r+1:]-c[:-2*r-1])/(2*r+1)).astype(F4),0,ax)
def gblur(a,s):
    """가우스 흐림(상자 흐림 세 번)"""
    if s<.3: return a.astype(F4)
    if s<1.2:
        k=np.exp(-np.arange(-3,4)**2/(2*s*s)); k/=k.sum(); o=a.astype(F4)
        for ax in(0,1): p=np.pad(o,[(3,3) if q==ax else(0,0) for q in(0,1)],'edge'); o=sum(k[i]*np.take(p,range(i,i+o.shape[ax]),ax) for i in range(7)).astype(F4)
        return o
    r=max(1,int(round((math.sqrt(4*s*s+1)-1)/2))); o=a.astype(F4)
    for _ in range(3): o=box1(box1(o,r,0),r,1)
    return o
def nz(shape,cell,seed,oct=1,g=.5):
    """부드러운 난수 무늬, 대략 -1..1. cell=무늬 크기(화소)"""
    h,w=shape; o=np.zeros(shape,F4); a=1.; t=0
    for i in range(oct):
        c=cell/2**i
        if c<1.2: break
        q=(rng(seed+i*17).rand(int(h/c)+4,int(w/c)+4)*3.4-1.7).astype(F4); im=Image.fromarray(q); o+=a*np.asarray(im.resize((w,h),Image.BICUBIC,box=(1.3,1.3,1.3+w/c,1.3+h/c))); t+=a*a; a*=g
    return o/(math.sqrt(t)*.75+1e-9)
class G:
    """격자: 왼쪽 아래 (x0,y0), 간격 d, n x n. 배열은 [iy,ix], y 는 위로 커진다"""
    def __init__(s,x0,n,d,y0=None): s.x0,s.y0,s.n,s.d=x0,x0 if y0 is None else y0,n,d; s.sh=(n,n)
    def ax(s): return s.x0+np.arange(s.n)*s.d,s.y0+np.arange(s.n)*s.d
    def xy(s): return np.meshgrid(*[a.astype(F4) for a in s.ax()])
    def of(s,A,x0,d,bic=False):
        """다른 격자 A(간격 d, 원점 x0)를 이 격자로 옮긴다"""
        b=lambda o:(o-s.d/2-x0)/d+.5; l,t=b(s.x0),b(s.y0); W=s.n*s.d/d; n=A.shape[0]; p=0
        if l<0 or t<0 or l+W>n or t+W>n: p=int(max(0,-l,-t,l+W-n,t+W-n))+2; A=np.pad(A,p,'edge')
        return np.asarray(Image.fromarray(np.ascontiguousarray(A,F4)).resize((s.n,s.n),Image.BICUBIC if bic else Image.BILINEAR,box=(l+p,t+p,l+p+W,t+p+W)))
    def fill(s,polys,ss=1):
        im=Image.new('L',(s.n,s.n)); d=ImageDraw.Draw(im); [d.polygon([((x-s.x0)/s.d,(y-s.y0)/s.d) for x,y in p],fill=255) for p in polys if len(p)>2]; return np.asarray(im)>127
    def line(s,ps,w):
        im=Image.new('L',(s.n,s.n)); d=ImageDraw.Draw(im); [d.line([((x-s.x0)/s.d,(y-s.y0)/s.d) for x,y in p],fill=255,width=max(1,round(w/s.d)),joint='curve') for p in ps]; return np.asarray(im)>127
    def dist(s,paths,R,arc=False):
        """꺾은선까지의 거리(R 까지만). arc=True 면 가장 가까운 점의 선 위 거리도"""
        o=np.full(s.sh,R,F4); A=np.zeros(s.sh,F4) if arc else None; L=0.
        for p in paths:
            p=np.asarray(p,float); L=0.
            for a,b in zip(p,p[1:]):
                l=float(np.hypot(*(b-a)))
                if l<1e-6: continue
                i0,i1=[int(np.clip(q,0,s.n)) for q in((min(a[0],b[0])-R-s.x0)/s.d,(max(a[0],b[0])+R-s.x0)/s.d+2)]; j0,j1=[int(np.clip(q,0,s.n)) for q in((min(a[1],b[1])-R-s.y0)/s.d,(max(a[1],b[1])+R-s.y0)/s.d+2)]
                if i1>i0 and j1>j0:
                    x=(s.x0+np.arange(i0,i1)*s.d-a[0])[None]; y=(s.y0+np.arange(j0,j1)*s.d-a[1])[:,None]; u=(b-a)/l; t=np.clip(x*u[0]+y*u[1],0,l); d=np.hypot(x-t*u[0],y-t*u[1]).astype(F4); w=o[j0:j1,i0:i1]; m=d<w; w[m]=d[m]
                    if arc: A[j0:j1,i0:i1][m]=(t+L)[m]
                L+=l
        return (o,A) if arc else o
    def samp(s,A,x,y):
        fx=np.clip((np.asarray(x,'f8')-s.x0)/s.d,0,s.n-1.001); fy=np.clip((np.asarray(y,'f8')-s.y0)/s.d,0,s.n-1.001); i,j=fx.astype('i4'),fy.astype('i4'); u,v=(fx-i).astype(F4),(fy-j).astype(F4); return A[j,i]*(1-u)*(1-v)+A[j,i+1]*u*(1-v)+A[j+1,i]*(1-u)*v+A[j+1,i+1]*u*v
NEAR=G(-820.,1641,1.); MID=G(-2400.,1201,4.); FAR=G(-4600.,921,10.)
def loop(p): return list(p)+[p[0]]
# ================================================================ 자리: 강, 샛강, 길, 공사장
CAMP=[st(-46,-48),st(180,-48),st(180,132),st(-46,132)]
YARD=[(185.8,16.4),(202.,12.),(192.6,-65.5),(142.,-170.),(107.5,-151.),(145.,-57.)]       # 공사장 가림막 선: 북 → 동 → 남 → 서
ZY=area.ZY                                                                                   # 공사장 바닥
BARS=[(-6,1012,95,34,48,1.1),(254,1132,60,22,40,.9),(-176,852,46,17,30,1.),(234,1302,34,14,75,.8),(120,1180,26,10,50,.7),(-420,455,7,4,60,.9),(1000,1690,120,20,18,.7),(1250,1880,80,16,25,.6)]   # 모래톱(가운데, 반길이, 반폭, 방향, 높이)
COURT=[([(-157.5,155.8),(-120.8,133.),(-168.9,77.),(-198.6,96.)],'red',2),([(-360,-129),(-343,-138),(-388,-206),(-404,-196)],'red',1),([(-262,-178),(-216,-215),(-228,-228),(-272,-194)],'vio',2),([(-6,-105),(28,-128.3),(-11.8,-179.6),(-44.5,-151)],'turf',0),([(34.6,-128.6),(45.5,-139),(2.1,-195.6),(-12.5,-183.8)],'clay',0),([(-180,-297),(-150,-316),(-178,-356),(-150,-379),(-205,-484),(-268,-430)],'lot',0)]      # turf 잔디 운동장, clay 테니스장, lot 임시 주차장
SOLAR=[[(-416.6,-223.9),(-396.1,-236.4),(-422.1,-279.1),(-442.6,-266.6)],[(-448.9,-270.5),(-428.7,-283.1),(-456.2,-327.1),(-476.5,-314.5)]]
GAME=[c for c in COURT if c[1] in('red','vio')]; TURF,CLAY,PARKLOT=[next(c[0] for c in COURT if c[1]==k) for k in('turf','clay','lot')]; FLD=[(-6,-105),(28,-128.3),(34.6,-128.6),(45.5,-139),(2.1,-195.6),(-12.5,-183.8),(-44.5,-151)]      # 운동장과 테니스장을 함께 두른 선
def grown(P,d):
    """볼록 다각형을 d 만큼 넓힌다"""
    P=[np.array(p,float) for p in P]; n=len(P); a=sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n)); P=P if a>0 else P[::-1]; o=[]
    for i in range(n): e=P[i]-P[i-1]; f=P[(i+1)%n]-P[i]; e/=np.hypot(*e); f/=np.hypot(*f); a,b=np.array((e[1],-e[0])),np.array((f[1],-f[0])); m=a+b; o.append(tuple(P[i]+m*d/max(float(m@a),.4)))
    return o
PAVE=[grown(P,3.5) for P in SOLAR]+[[(-446,-262),(-420,-277),(-419,-283),(-424,-289),(-431,-285),(-452,-273)]]      # 태양광 주차장 바닥과 드나드는 길
LOT=[(PARKLOT,'gravel'),(CLAY,'clay')]+[(P,'pave') for P in PAVE]                              # 땅에 칠하는 바닥. 잔디 운동장은 field() 가 따로 깐다
SCRUB=[[(397,228),(372,197),(352,177),(330,172),(310,162),(285,152),(269,139),(268,122),(275,104),(270,86),(258,68),(255,48),(247,28),(245,8),(244,-20),(242,-50),(243,-80),(244,-118),(252,-140),(256,-160),(261,-188),(280,-216),(316,-226),(344,-250),(355,-285),(355,-306),(318,-300),(286,-318),(225,-300),(176,-296),(150,-287),(135,-262),(140,-235),(160,-185),(190,-120),(205,-70),(222,0),(236,40),(212,60),(225,90),(270,160),(330,205),(393,236)],[(355,-285),(355,-306),(330,-323),(295,-341),(262,-359),(246,-370),(230,-396),(214,-414),(190,-432),(158,-422),(142,-400),(128,-370),(102,-349),(104,-338),(124,-345),(140,-368),(160,-396),(180,-408),(205,-402),(226,-372),(235,-352),(286,-322),(318,-300)]]      # 괴화산 서쪽 자락의 덤불 비탈(나무가 거의 없다). sur_wood.SCRUB 과 같은 자리
def fz(x,y):
    """남쪽 운동장·테니스장 바닥: 단지 쪽이 낮고 4로 쪽으로 2.4% 오른다"""
    x,y=np.asarray(x,float)-O[0],np.asarray(y,float)-O[1]; s_,t_=x*U[0]+y*U[1],x*V[0]+y*V[1]; return .75+.024*(-28-t_)+.024*(s_-157)
A0=np.array((179.,-12.)); UY=np.array((140.,-116.))-A0; UY/=np.hypot(*UY); VY=np.array((-UY[1],UY[0]))        # 공사장 축: t 북→남, v 서→동
def yz(x,y):
    """공사장 바닥: 거의 평평한 흙바닥. 옆 길을 따라 남쪽으로 1%, 동쪽으로 1.6% 오른다"""
    x,y=np.asarray(x,float)-A0[0],np.asarray(y,float)-A0[1]; return ZY+.010*np.clip(x*UY[0]+y*UY[1],0,170)+.016*np.clip(x*VY[0]+y*VY[1],-25,32)
PILE=[(167.,-52.,5.2,1.7),(144.,-122.,6.2,2.1),(150.5,-114.5,3.6,1.1)]                          # 공사장의 흙더미: x, y, 반지름, 높이
def stream():
    if not hasattr(stream,'p'):
        e=[e for e in area.J('water.json')['elements'] if e.get('tags',{}).get('waterway')][0]; p=np.array([ll(q['lon'],q['lat']) for q in e['geometry']]); q=[p[0]]
        for a,b in zip(p,p[1:]): k=max(1,int(math.dist(a,b)/12)); q+=[a+(b-a)*(i+1)/k for i in range(k)]
        q=np.array(q)
        for _ in range(3): q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
        z=np.array([area.h(*v) for v in q]); lo=0 if z[0]<z[-1] else 1; q=q[::-1] if lo==0 else q; z=z[::-1] if lo==0 else z      # 위에서 아래로
        z=np.minimum.accumulate(np.maximum(z-2.6,SEA+.05)); k=np.ones(9)/9; z=np.convolve(np.pad(z,4,'edge'),k,'valid'); stream.p=q; stream.z=z
    return stream.p,stream.z
def ponds():
    """강과 이어지지 않은 작은 물: [(다각형, 수면 높이)]"""
    if not hasattr(ponds,'v'):
        ponds.v=[]
        for w in D.WATER:
            p=np.array(w); a=abs(sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p))))/2; c=p.mean(0)
            if len(p)<3 or a>40000 or np.abs(c).max()>3400: continue
            r=math.sqrt(a/math.pi); zs=[area.h(*(c+(v-c)*(1+26/max(np.hypot(*(v-c)),1)))) for v in p]; ponds.v.append((w,max(SEA,float(np.percentile(zs,20))-1.1) if np.hypot(*(c-(-156,382)))>60 else SEA))
    return ponds.v
def river(): P_={id(w) for w,_ in ponds()}; return [w for w in D.WATER if id(w) not in P_ and len(w)>2]
FOOT=('footway','cycleway','path','pedestrian','steps')
def heights(g,det):
    """한 격자의 높이. det=잔기복의 가장 작은 크기(m)"""
    X,Y=g.xy(); Hg=area.Hg.astype(F4); lin=g.of(Hg,-area.E0,area.STEP); cub=g.of(Hg,-area.E0,area.STEP,True); R=np.hypot(X,Y)
    ro=[q for q in D.ROADS if q['cls'] not in FOOT and not q['bridge']]; dr=np.full(g.sh,40.,F4)
    for w in sorted({q['w'] for q in ro}): dr=np.minimum(dr,g.dist([q['p'] for q in ro if q['w']==w],w/2+40)-w/2)
    df=g.dist([q['p'] for q in D.ROADS if q['cls'] in FOOT and not q['bridge'] and q['id'] not in SH.WAYS],20)-1.2
    if g.d<=4: df=np.minimum(df,np.minimum.reduce([g.dist([SH.smooth(p,2.,3)],20)-w for p,w in SH.trails()]))      # 언덕 둘레 길
    db=g.dist([loop(b['p']) for b in D.BLDS],16); db=np.where(g.fill([b['p'] for b in D.BLDS]),0,db); dc=g.dist([loop(CAMP)],40); dc=np.where(g.fill([CAMP]),-dc,dc)
    k=sm(dr,2,14); H=lin*(1-k)+cub*k; si=g.of(gblur(D.mask('site').astype(F4)/255,3),-2399.,2.); si=np.where(R<2500,1-sm(si,.02,.5),1); free=sm(dr,1,9)*sm(df,0,5)*sm(db,1,10)*sm(dc,0,10)*si
    n1=nz(g.sh,46/g.d,3,4); n2=nz(g.sh,13/g.d,5,3,.6) if g.d<5 else 0*n1; hill=sm(cub,16,40)
    H=H+free*(n1*(.16+.7*hill)+n2*(.07+.16*hill))
    if g.d<=1: H=H+free*nz(g.sh,3.2,9,2)*.035
    # 강: 물가 선을 흔들고 모래톱과 얕은 여울을 넣는다
    rv=river(); dw=g.dist([loop(w) for w in rv],90); ins=g.fill(rv); dw=np.where(ins,-dw,dw); dw=dw+nz(g.sh,34/g.d,21,3)*5.5+nz(g.sh,9/g.d,22,2)*1.6*(g.d<5)
    prof=np.interp(dw,[-90,-55,-26,-10,-3,0,3,9,16,30],[-24.6,-24.,-22.6,-21.1,-20.35,-20.,-19.72,-19.1,-17.8,-15.8]).astype(F4)+nz(g.sh,24/g.d,23,3)*np.interp(dw,[-60,-20,0,20],[.5,.42,.12,.2])
    k=sm(dw,10,30); H=np.where(dw<30,np.minimum(prof,np.maximum(H,prof-3))*(1-k)+H*k,H)
    for x,y,a,b,ang,h in BARS:
        c,s=math.cos(math.radians(ang)),math.sin(math.radians(ang)); u,v=(X-x)*c+(Y-y)*s,-(X-x)*s+(Y-y)*c; e=np.maximum(np.hypot(u/a,v/b)+nz(g.sh,30/g.d,31,3)*.22,0); q=SEA+h-(h+1.6)*e**1.6; H=np.where(e<1.9,np.maximum(H,q),H)
    # 샛강
    sp,sz=stream(); ds,sa=g.dist([sp],26,True); L=np.r_[0,np.cumsum(np.hypot(*np.diff(sp,axis=0).T))]; zz=np.interp(sa,L,sz).astype(F4); wob=nz(g.sh,16/g.d,41,2)*1.5; q=zz+np.interp(ds+wob,[0,3,5.5,9,14,26],[-.55,-.35,.25,1.1,2.6,7.]).astype(F4); br=sm(dr,0,5); H=np.where(ds<26,np.minimum(H,q*br+H*(1-br)),H)
    # 연못
    for w,z in ponds():
        q=g.dist([loop(w)],40); q=np.where(g.fill([w]),-q,q)+nz(g.sh,18/g.d,51,2)*1.6; p=z+np.interp(q,[-20,-6,-1,0,2,6,16,40],[-1.9,-1.3,-.3,0,.3,.8,1.2,1.2]).astype(F4); k=sm(q,12,36); H=np.where(q<36,p*(1-k)+H*k,H)
    if g.d<=4:
        side=lambda P,d0,d1:(lambda q:np.maximum(sm(q,d0,d1),(1-sm(dr,3.5,8.))*sm(q,.6,2.2)))(np.where(g.fill([P]),0,g.dist([loop(P)],d1+1)))      # 0 자리 안 → 1 둘레의 땅. 찻길 가까이에서는 빨리 잇는다
        # 공사장: 거의 평평한 흙마당과 흙더미
        z=yz(X,Y)+nz(g.sh,7/g.d,61,3)*.05
        for x,y,a,h in PILE: e=np.hypot(X-x,Y-y)/a+nz(g.sh,5/g.d,66,2)*.12; z=z+h*np.clip(1-e,0,1)**.85
        k=side(YARD,.4,9.); H=(z*(1-k)+H*k).astype(F4)
        # 강변 운동장, 태양광 주차장
        for P in[c[0] for c in GAME]: P=[tuple(np.mean(P,0)+(np.array(v)-np.mean(P,0))*1.09) for v in P]; q=g.dist([loop(P)],16); q=np.where(g.fill([P]),0,q); z=float(np.median([area.h(*v) for v in P+[tuple(np.mean(P,0))]])); k=sm(q,.5,13)*1.; H=np.where(q<13,(z-.05)*(1-k)+H*k,H)
        for P in PAVE[:2]: z=float(np.median([area.h(*v) for v in P+[tuple(np.mean(P,0))]])); k=side(P,.3,11.); H=H*k+(z-.05)*(1-k)
        # 임시 주차장: 둘레 길의 높이를 따라가는 고른 비탈(잔기복을 편다)
        k=side(PARKLOT,.2,5.); H=(H*k+(gblur(H,7./g.d)+nz(g.sh,9/g.d,68,2)*.03)*(1-k)).astype(F4)
        # 단지 남쪽 운동장과 테니스장: 단지 안 잔디(0)에서 완만히 이어지고 4로와 한누리대로 쪽은 풀 비탈로 오른다
        near_=sm(g.dist([loop(FLD)],40)*np.where(g.fill([FLD]),0,1),24,38); H=H*np.maximum(near_,sm(dc,0,9)); k=side(FLD,1.4,14.); H=(H*k+(fz(X,Y)-.07)*(1-k)).astype(F4)
    H0=H
    if g.d<=4 and not _BARE: H=SH.lift(X,Y,H).astype(F4)                            # 정자 언덕
    H=H-.32*sm(-dr,.1,1.6)*(dc>-1)                                    # 찻길 밑은 조금 낮춘다
    H=np.where(dc<0,-.36,H); H=np.where((dc>=0)&(dc<4)&(dr>1.5),np.maximum(H,-.36+.2*sm(dc,0,2.)*(1-sm(dc,2.5,4))),H)
    if g.d<=4:                                                         # 단지 부지 남쪽 모서리(s>152, t<-30)는 운동장이 먼저다(land.py 가 비워 둔다)
        s_,t_=(X-O[0])*U[0]+(Y-O[1])*U[1],(X-O[0])*V[0]+(Y-O[1])*V[1]; k=sm(np.where(g.fill([FLD]),0,g.dist([loop(FLD)],9)),.3,3.4); H=np.where((dc<0)&(s_>152)&(t_<-30),(fz(X,Y)-.2)*(1-k)-.06*k,H)
    return H.astype(F4),dict(dr=dr,df=df,db=db,dc=dc,dw=dw,ds=ds,**(dict(h0=H0) if g.d<=1 else {}))
def bare():
    """길로 누르기 전, 언덕을 얹기 전의 땅(2 m 칸 2400x2400). sur_road.export 가 길 높이의 바탕으로 읽는다"""
    global _BARE; _BARE=True
    try: Z={n:heights(g,0)[0] for n,g in(('near',NEAR),('mid',MID),('far',FAR))}
    finally: _BARE=False
    v=np.arange(2400)*2.-2399; X,Y=np.meshgrid(v,v); return np.concatenate([HH(X[i:i+200],Y[i:i+200],Z) for i in range(0,2400,200)]).astype(F4)
_BARE=False
def roadmask():
    """지금 쓰는 길의 마스크(sur_road 의 geo_<VER>_mask.png). 없으면 None"""
    import glob; f=sorted(glob.glob(CACHE.replace('/land/','/road/')+'geo_*_mask.png'),key=os.path.getmtime); return np.asarray(Image.open(f[-1])) if f else None
def roadgeo():
    import glob; f=sorted(glob.glob(CACHE.replace('/land/','/road/')+'geo_*.npz'),key=os.path.getmtime); return np.load(f[-1],allow_pickle=True) if f else None
def underroad(g,H):
    """길 팀이 구운 차도·보도보다 땅이 위로 올라오지 않게 누른다(길섶과 옹벽, 다리는 뺀다)"""
    z=roadgeo()
    if z is None: return H
    o=np.full(g.sh,1e3,F4); lim=g.x0+g.n*g.d
    for k in 'rm':
        V,L_,n,m=z[k+'_V'],z[k+'_L'],z[k+'_n'].astype('i8'),z[k+'_m']; bad=[i for i,s in enumerate(z['mats']) if s in('r_verge','r_slope','r_wall','asphalt_br')]; s0=np.r_[0,np.cumsum(n)[:-1]]; ok=~np.isin(m,bad)&(n>=3)&(n<=4); s0,n=s0[ok],n[ok]; a,b,c=[V[L_[s0+i]] for i in(0,1,2)]; d=np.where((n==4)[:,None],V[L_[s0+np.minimum(3,n-1)]],a); q=(np.abs(a[:,:2])<lim+4).all(1); a,b,c,d=a[q],b[q],c[q],d[q]; sz=np.maximum(np.hypot(*(c-a)[:,:2].T),np.hypot(*(d-b)[:,:2].T)); q=sz<60; a,b,c,d,sz=a[q],b[q],c[q],d[q],sz[q]; K=np.clip(np.ceil(sz/g.d*1.3),1,12).astype(int)
        for k_ in np.unique(K):
            w=K==k_; t=(np.arange(k_)+.5)/k_
            for u in t:
                for v in t: p=(a[w]*(1-u)+b[w]*u)*(1-v)+(d[w]*(1-u)+c[w]*u)*v; i=np.round((p[:,0]-g.x0)/g.d).astype(int); j=np.round((p[:,1]-g.y0)/g.d).astype(int); q=(i>=0)&(j>=0)&(i<g.n)&(j<g.n); np.minimum.at(o,(j[q],i[q]),p[q,2])
    e=np.pad(o,1,constant_values=1e3); o=np.minimum.reduce([e[1+a:e.shape[0]-1+a,1+b:e.shape[1]-1+b] for a in(-1,0,1) for b in(-1,0,1)]); log('길 밑으로 누른 칸',int((H>o-.09).sum())); return np.minimum(H,np.where(o<900,o-.09,H))
def bake_h():
    f=f'{CACHE}h_{VER}.npz'
    if os.path.exists(f): z=np.load(f); return {k:z[k] for k in z.files}
    t=time.time(); o={}
    for n,g in(('near',NEAR),('mid',MID),('far',FAR)):
        o[n],q=heights(g,0)
        if n!='far': o[n]=underroad(g,o[n])
        for k in q: o[n+'_'+k]=q[k].astype('f2')
        log('높이',n,round(time.time()-t,1))
    np.savez(f+'.tmp.npz',**o); os.replace(f+'.tmp.npz',f); return o
_H={}
def hs():
    if not _H: D.load(); _H.update(bake_h())
    return _H
def HH(x,y,Z=None):
    """배열로 읽는 땅 높이. 가까운 격자에서 먼 격자로 섞어 이음매가 없다"""
    Z=Z or hs(); x,y=np.asarray(x,'f8'),np.asarray(y,'f8'); r=np.maximum(np.abs(x),np.abs(y)); f=FAR.samp(Z['far'],x,y); k=sm(r,2320,2390); m=MID.samp(Z['mid'],x,y)*(1-k)+f*k; k=sm(r,770,812); h=NEAR.samp(Z['near'],x,y)*(1-k)+m*k; return h.astype(F4)
def H(x,y): return float(HH(x,y))
# ================================================================ 메시: 네갈래나무(2:1 균형)로 필요한 곳만 촘촘하게
def pool(a,f): n=a.shape[0]//2; return f(f(a[:n*2,:n*2].reshape(n,2,n,2),3),1)
def quadtree(allow,d0,x0,sizes):
    """allow: 간격 d0 인 밑칸(원점 x0)에서 허용하는 가장 큰 칸 크기. sizes: 큰 것부터 작은 것까지. → [(칸 크기, i, j, 나뉜 이웃 표)]"""
    need={}; A=allow; s=d0
    while s<=sizes[0]: need[s]=A<s; A=pool(A,np.min) if s<sizes[0] else A; s*=2
    o=sorted(need)                                                        # 작은 칸부터
    for a,b in zip(o,o[1:]):
        e=need[a]; p=np.pad(e,1); g=p[1:-1,1:-1]|p[:-2,1:-1]|p[2:,1:-1]|p[1:-1,:-2]|p[1:-1,2:]|p[:-2,:-2]|p[2:,2:]|p[:-2,2:]|p[2:,:-2]; need[b]|=pool(g,np.max)
    L=[]
    for s in o[::-1]:
        ex=np.ones_like(need[s]) if s==o[-1] else np.repeat(np.repeat(need[s*2],2,0),2,1); q=need[s]; lf=ex&~q; j,i=np.nonzero(lf); p=np.pad(q,1); L.append((s,i,j,np.stack([p[j,i+1],p[j+1,i+2],p[j+2,i+1],p[j+1,i]],1)))      # 남 동 북 서
        if s==d0: j,i=np.nonzero(ex&q); i2=np.r_[i*2,i*2+1,i*2,i*2+1]; j2=np.r_[j*2,j*2,j*2+1,j*2+1]; L.append((s/2,i2,j2,np.zeros((len(i2),4),bool)))
    return L
def meshgrid(L,x0,u,hf,hole=None):
    """칸 목록 → 정점과 면. u=가장 작은 칸의 절반(정수 좌표의 단위)"""
    Q=[];T=[]; S=1<<21
    for s,i,j,nb in L:
        k=int(round(s/u)); a=i.astype('i8')*k; b=j.astype('i8')*k
        if hole is not None: q=~hole(x0+(a+k/2)*u,x0+(b+k/2)*u); a,b,nb=a[q],b[q],nb[q]
        c=lambda p,q:(b+q)*S+(a+p); h=k//2; m=nb.any(1); P=[c(0,0),c(k,0),c(k,k),c(0,k)]; Q.append(np.stack(P,1)[~m])
        if m.any():
            ct=c(h,h); mid=[c(h,0),c(k,h),c(h,k),c(0,h)]
            for e in range(4):
                p,q=P[e],P[(e+1)%4]; z=m&nb[:,e]; T+= [np.stack([p[z],mid[e][z],ct[z]],1),np.stack([mid[e][z],q[z],ct[z]],1)]; z=m&~nb[:,e]; T.append(np.stack([p[z],q[z],ct[z]],1))
    Q=np.concatenate(Q); T=np.concatenate(T) if T else np.zeros((0,3),'i8'); v,inv=np.unique(np.r_[Q.ravel(),T.ravel()],return_inverse=True); x=x0+(v%S)*u; y=x0+(v//S)*u; return np.stack([x,y,hf(x,y)],1).astype(F4),inv[:Q.size].reshape(-1,4),inv[Q.size:].reshape(-1,3)
def mesh(name,V,Q,T,mats,smooth=True,attr={},mi=None):
    me=bpy.data.meshes.new(name); nq,nt_=len(Q),len(T); me.vertices.add(len(V)); me.vertices.foreach_set('co',np.asarray(V,F4).ravel()); me.loops.add(nq*4+nt_*3); me.loops.foreach_set('vertex_index',np.r_[np.asarray(Q).ravel(),np.asarray(T).ravel()].astype('i4')); me.polygons.add(nq+nt_); me.polygons.foreach_set('loop_start',np.r_[np.arange(nq)*4,nq*4+np.arange(nt_)*3].astype('i4'))
    me.polygons.foreach_set('use_smooth',np.full(nq+nt_,smooth))
    if mi is not None: me.polygons.foreach_set('material_index',np.asarray(mi,'i4'))
    for k,(dom,a) in attr.items(): me.attributes.new(k,'FLOAT',dom).data.foreach_set('value',np.asarray(a,F4))
    for m in mats: me.materials.append(m)
    me.update(calc_edges=True); return me
def link(name,me): o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def curv(A,d): p=np.pad(A,1,'edge'); return np.maximum(np.maximum(np.abs(p[1:-1,2:]+p[1:-1,:-2]-2*A),np.abs(p[2:,1:-1]+p[:-2,1:-1]-2*A)),.5*np.abs(p[2:,2:]+p[:-2,:-2]-p[2:,:-2]-p[:-2,2:]))/(d*d)
def terrain_mesh():
    f=f'{CACHE}mesh_{VER}.npz'
    if os.path.exists(f): z=np.load(f); return z['V'],z['Q'],z['T'],z['V2'],z['Q2'],z['T2']
    Z=hs(); t=time.time(); B=G(-E1+1,4608,2.); X,Y=B.xy(); R=np.hypot(X-20,Y); tol=.022+np.maximum(R-160,0)*2.0e-4
    def al(A,g,s): c=gblur(curv(gblur(A,s),g.d),1.); return c
    c=B.of(al(Z['far'],FAR,.6),-4600.,10.); m=B.of(al(Z['mid'],MID,.6),-2400.,4.); w=np.maximum(np.abs(X),np.abs(Y)); c=np.where(w<2390,m,c); n=al(Z['near'],NEAR,.8); n=np.pad(n,1,'edge'); nn=pool(n[1:,1:][:1640,:1640],np.max); i0=int((-820-(-E1))/2); k=np.zeros(B.sh,bool); c2=c.copy(); c2[i0:i0+820,i0:i0+820]=nn; c=np.where(w<806,c2,c)
    a=np.sqrt(8*tol/np.maximum(c,1e-6)); a=np.clip(a,1,np.clip(R/40,4,64)); ins=B.fill([CAMP]); a=np.where(ins,8,a)
    bl=B.fill([b['p'] for b in D.BLDS]); a=np.where(bl,np.maximum(a,8),a)
    dr=B.of(Z['mid_dr'].astype(F4),-2400.,4.); a=np.where((dr<-2.5)&(w<2300),np.maximum(a,4),a); a=np.maximum(a,np.where(w>806,2.,1.)); a=np.where((w>2300),np.maximum(a,8),a); a=np.where(w>4470,np.maximum(a,32),a); a=np.where(w>4540,64.,a)
    q=quadtree(a,2,-E1,[64]); V,Q,T=meshgrid(q,-E1,.5,HH); log('가까운 땅 면',len(Q),len(T),[(s,len(i)) for s,i,_,_ in q],round(time.time()-t,1))
    F=np.load(CACHE+'demfar.npz'); g1,g2=G(-16000.,801,40.),G(-40000.,501,160.)
    def far(x,y):
        r=np.maximum(np.abs(x),np.abs(y)); k=sm(r,14500,15800); h=(g1.samp(F['h1'],x,y)*(1-k)+g2.samp(F['h2'],x,y)*k)-area.BASE; h=np.maximum(h,-30); e=np.clip(E1/np.maximum(r,1),0,1); hb=HH(x*e,y*e); k=sm(r,E1,E1+900); k2=sm(r,33000,36800); return (hb*(1-k)+h*k).astype(F4)
    W=36864; B2=G(-W+32,1152,64.); X,Y=B2.xy(); r=np.maximum(np.abs(X),np.abs(Y)); z=far(X,Y); c=curv(z,64.); a=np.clip(np.sqrt(8*np.maximum(r*1.1e-3,3)/np.maximum(c,1e-7)),64,np.clip(r/12,64,1024)); a=np.where(r<E1+70,64,a); q=quadtree(a,64,-W,[1024]); V2,Q2,T2=meshgrid(q,-W,16.,far,lambda x,y:np.maximum(np.abs(x),np.abs(y))<E1); log('먼 산 면',len(Q2),len(T2),round(time.time()-t,1))
    np.savez(f+'.tmp.npz',V=V,Q=Q.astype('i4'),T=T.astype('i4'),V2=V2,Q2=Q2.astype('i4'),T2=T2.astype('i4')); os.replace(f+'.tmp.npz',f); return V,Q,T,V2,Q2,T2
# ================================================================ 색 지도: 가까운 곳 .8 m, 먼 곳 4 m, 지평선 36 m
LOW=int(os.environ.get('LANDLOW','1')); CN=G(-819.2,2048//LOW,.8*LOW); CF=G(-4608.,2304//LOW,4.*LOW)      # LANDLOW=2: 색을 빨리 고쳐 볼 때 쓰는 반쪽 해상도
C3=lambda *a:np.array(a,F4)
PAL=dict(fresh=C3(.062,.083,.029),olive=C3(.092,.102,.038),straw=C3(.225,.185,.105),clay=C3(.470,.235,.092),pave=C3(.225,.208,.180),rust=C3(.155,.108,.062),lawn=C3(.054,.075,.026),soil=C3(.235,.176,.112),soilg=C3(.215,.190,.152),red=C3(.200,.128,.078),wet=C3(.070,.058,.040),mud=C3(.105,.090,.064),sand=C3(.355,.305,.225),gravel=C3(.250,.238,.215),litter=C3(.085,.062,.036),wood=C3(.032,.050,.016),pine=C3(.026,.042,.020),conc=C3(.300,.288,.262),paddy=C3(.062,.088,.031),gold=C3(.290,.225,.095))
def sat_hint(g):
    """위성사진에서 맨흙·풀의 비율만(8 m 로 흐려서) 읽는다. 그림 자체는 쓰지 않는다"""
    f=f'{CACHE}hint2.npz'; g0=G(-2000.,1001,4.)
    if not os.path.exists(f):
        zz,x0,y0=map(int,open(area.DD+'sat_ref_meta.txt').read().split()); k=2**zz; a=np.asarray(Image.open(area.DD+'sat_ref_z17.png').convert('RGB').filter(ImageFilter.GaussianBlur(3))).astype(F4); X,Y=g0.ax(); lo=127.3047+X/(111320*math.cos(math.radians(36.495))); la=np.radians(36.495+Y/110950); px=(((lo+180)/360*k-x0)*256).astype(int); py=(((1-np.arcsinh(np.tan(la))/math.pi)/2*k-y0)*256).astype(int); ok=((px>=0)&(px<a.shape[1]))[None]&((py>=0)&(py<a.shape[0]))[:,None]
        c=a[np.ix_(py.clip(0,a.shape[0]-1),px.clip(0,a.shape[1]-1))]; l=c.mean(-1); s=(c.max(-1)-c.min(-1))/(l+1); soil=sm(l,105,165)*sm(c[...,0]-c[...,2],12,34); dry=sm(c[...,0]-c[...,1],3,16)*sm(l,45,75)*(1-soil); gr=sm(c[...,1]-c[...,0],-4,10)*sm(150-l,20,60); np.savez(f,ok=gblur(ok.astype(F4),3),soil=gblur(soil*ok,2),dry=gblur(dry*ok,2),gr=gblur(gr*ok,2))
    z=np.load(f); return {k:g.of(z[k].astype(F4),-2000.,4.) for k in z.files}
def zones(g):
    f=lambda ids:np.zeros(g.sh,bool)
    E=[e for e in area.J('wide_poi.json')['elements'] if e.get('geometry')]; P=lambda k,v:[[tuple(ll(q['lon'],q['lat'])) for q in e['geometry'] if q] for e in E if e.get('tags',{}).get(k)==v]
    return {n:g.fill(P('landuse',n)) for n in('residential','farmland','construction','grass','cemetery')}
def parcels(g,X,Y):
    """논밭 나누기: 큰 덩어리(물길 단위)마다 방향이 다르고, 그 안을 긴 네모로 나눈다 → (필지 난수, 둑까지 거리, 덩어리 난수)"""
    r=rng(71); n=12; S=2*E1/n; cx,cy=[(np.arange(n)+.5)*S-E1+q for q in(0,0)]; cx,cy=np.meshgrid(cx,cy); cx=cx+r.uniform(-.38,.38,(n,n))*S; cy=cy+r.uniform(-.38,.38,(n,n))*S; an=r.uniform(-.7,.7,(n,n)); w1=r.uniform(28,40,(n,n)); w2=r.uniform(90,125,(n,n)); q1=np.full(g.sh,1e9,F4); q2=q1.copy(); I=np.zeros(g.sh,'i4'); gi=np.clip(((X+E1)/S).astype(int),0,n-1); gj=np.clip(((Y+E1)/S).astype(int),0,n-1)
    for dj in(-1,0,1):
        for di in(-1,0,1): i,j=np.clip(gi+di,0,n-1),np.clip(gj+dj,0,n-1); d=np.hypot(X-cx[j,i],Y-cy[j,i]); m=d<q1; q2=np.where(m,q1,np.minimum(q2,np.where((i==I%n)&(j==I//n),1e9,d))); I=np.where(m,j*n+i,I); q1=np.where(m,d,q1)
    j,i=I//n,I%n; a=an[j,i]; u=(X-cx[j,i])*np.cos(a)+(Y-cy[j,i])*np.sin(a); v=-(X-cx[j,i])*np.sin(a)+(Y-cy[j,i])*np.cos(a); u=u+nz(g.sh,240/g.d,72,2)*9; v=v+nz(g.sh,260/g.d,73,2)*9; A,B=w1[j,i],w2[j,i]; ku=np.floor(u/A); off=0*ku; kv=np.floor((v+off)/B); e=np.minimum(np.minimum((u/A-ku)*A,(1-(u/A-ku))*A),np.minimum(((v+off)/B-kv)*B,(1-((v+off)/B-kv))*B)); e=np.minimum(e,(q2-q1)*.5)
    h=(np.abs(np.sin(ku*12.9898+kv*78.233+I*3.17))*43758.5453)%1; return h.astype(F4),e.astype(F4),((I*.6180339)%1).astype(F4),np.where(np.abs(e)<3,0,u).astype(F4)
def colors(g,Hq,q):
    """→ 색(선형 rgb), 결 지도(풀, 흙·자갈, 낙엽·수관, 젖음)"""
    t=time.time(); X,Y=g.xy(); near=g.d<2; n=lambda m,s,o=3,gg=.55:nz(g.sh,m/g.d,s,o,gg); dr,df,db,dc,dw,ds=[q[k] for k in('dr','df','db','dc','dw','ds')]; gy,gx=np.gradient(gblur(Hq,8/g.d),g.d); slope=np.hypot(gx,gy); S=sat_hint(g); ok=S['ok']; Z=zones(g); gm=gblur(g.of(D.mask('green').astype(F4)/255,-2399.,2.),4/g.d); inG=sm(2380-np.maximum(np.abs(X),np.abs(Y)),0,60)
    a,b,c,d,e=n(60,101,4),n(17,102,4),n(6,103,3),n(190,104,3),n(2.6,105,2)
    def L(o,col,w): return o*(1-w[...,None])+(PAL[col] if isinstance(col,str) else col)*w[...,None]
    P_=lambda f,lo,hi:sm(f,lo,hi).astype(F4)
    # 바탕: 풀밭(초여름). 새 풀, 묵은 풀, 마른 줄기가 섞인다
    C=np.broadcast_to(PAL['olive'],g.sh+(3,)).copy(); C=L(C,'fresh',P_(a*.6+b*.5+c*.3,-.25,.5)*.85); W=dict(gr=np.ones(g.sh,F4),so=np.zeros(g.sh,F4),li=np.zeros(g.sh,F4),we=np.zeros(g.sh,F4))
    dry=np.where(ok>.5,S['dry'],.35+.2*d); C=L(C,'straw',P_(dry*1.1+b*.30+c*.22+a*.12,.42,.95)*.62); C=L(C,'rust',P_(dry*.8+n(28,106)*.38+c*.18,.62,1.05)*.38)
    # 강변 둔치: 갈대와 억새의 묵은 줄기, 물길 자국, 모래
    fl=P_(-Hq,12.5,15.5)*P_(3500-np.hypot(X,Y),0,500)*(dw<900); C=L(C,'straw',fl*P_(b*.5+c*.35+a*.35,-.1,.75)*.45); C=L(C,'fresh',fl*P_(n(38,107,4),.15,.6)*.6)
    # 관리하는 잔디: 제방 비탈과 공원, 찻길 옆 띠
    lev=np.zeros(g.sh,F4)
    if g.d<5: lp=[q_['p'] for q_ in D.ROADS if q_['cls'] in('service','cycleway') and all(-19<area.h(*p)<-3 for p in q_['p']) and math.dist(q_['p'][0],q_['p'][-1])>90]; dl=g.dist(lp,40) if lp else np.full(g.sh,40.); lev=P_(26-dl-b*4,0,7)*P_(dl,2,3.5)
    park=P_(g.dist([loop(p) for p in PARK],30)*np.where(g.fill(PARK),1,-1)+b*2,-1,2) if g.d<5 else 0*lev; lw=np.maximum(np.maximum(lev*.85,park),np.maximum(P_(7.5-dr+b*1.2,0,2)*P_(dr,.5,2)*.7,gblur(Z['grass'].astype(F4),2/g.d))); mow=.5+.5*np.sign(np.sin((X*.82+Y*.57)/3.4))*.35; lc=PAL['lawn'][None,None]*(1+.10*(mow-.5)+.16*b+.12*c)[...,None]; C=L(C,lc,lw*.92); C=L(C,'straw',lw*P_(c*.5+b*.5,.45,1.1)*.35)
    # 빈 땅의 맨흙과 자갈
    urb=P_(g.of(gblur(MID.fill([b_['p'] for b_ in D.BLDS]).astype(F4),18),-2400.,4.)*3,.02,.4)*inG; so=np.where(ok>.5,S['soil'],0)*(1-lw)*(1-sm(dw,-2,2)*0)
    cons=gblur(Z['construction'].astype(F4),10/g.d); so=np.maximum(so,cons*(.62+.38*P_(a+b*.6,-.5,.6))); so=np.maximum(so*(.55+.75*P_(b*.6+c*.5+e*.25,-.55,.4)),.0); so=np.clip(so+P_(b*.55+c*.45+n(33,108)*.4,.72,1.15)*(1-fl*.4)*.6*(1-lw)*(slope<.35),0,1)
    sc=PAL['soil'][None,None]*(1+.22*a+.16*b+.14*c+.10*e)[...,None]; sc=L(sc,'soilg',P_(n(75,109)+b*.3,-.1,.7)*.75); sc=L(sc,'red',P_(n(110,110)+b*.2,.45,1.)*.5); sc=L(sc,'gravel',P_(n(24,111,4)+e*.3,.35,.85)*.8); sc=L(sc,'mud',P_(n(12,112,4),.65,1.1)*.6); C=L(C,sc,so)
    # 산과 숲 바닥
    hill=P_(Hq+a*4,15,26)*P_(slope+b*.03,.05,.13); okk=P_(ok,.90,.99); fo=np.clip(np.maximum(hill*(P_(gm+b*.12,.12,.45)*okk+1-okk),P_(gm+c*.1,.55,.9)*(db>8)*(1-lw)*(1-urb)*.85),0,1)*(1-so*.6); fc=PAL['litter'][None,None]*(1+.25*c+.2*e)[...,None]; fc=L(fc,PAL['olive']*.62,P_(b*.5+c*.5,-.6,.5)*.72); R=np.maximum(np.abs(X),np.abs(Y)); far=P_(np.hypot(X,Y)+a*160,1300,2300)*.9+.1; sp=P_(n(140,113,4)*.7+gy*2.2,-.1,.35); wc=L(np.broadcast_to(PAL['wood'],g.sh+(3,)),'pine',sp); wc=wc*(1+.34*nz(g.sh,max(13/g.d,1.6),114,2)+.12*a)[...,None]; fc=L(fc,wc,far); C=L(C,fc,fo)
    # 논밭: 시가지 바깥의 낮고 평평한 땅
    flat=P_(.075-slope,0,.03)*P_(26-Hq,0,8); fz=np.maximum(gblur(Z['farmland'].astype(F4),4/g.d),P_(np.hypot(X-150,Y+250)+a*160,1950,2150)*flat*(1-urb)*(dw>26))*(dr>3)*(1-fo)*(1-cons); h,ed,blk,_=parcels(g,X,Y); K=[(0,.62,'paddy',1.),(.62,.78,'fresh',1.02),(.78,.83,'gold',.62),(.83,.91,'soil',.62),(.91,.985,'olive',.95),(.985,1.01,'conc',1.1)]; pc=np.zeros(g.sh+(3,),F4)
    for lo,hi,k,m in K: z=(h>=lo)&(h<hi); pc[z]=PAL[k]*m
    pc=pc*(1+.18*np.sin(h*57)+.10*b+.08*c)[...,None]; bund=P_(1.9+.6*c-ed,0,1.6); pc=L(pc,'olive',bund*.9); C=L(C,pc,fz); wetp=fz*(h<.62)*(1-bund)*(.25+.75*(h*37%1>.55))
    # 물가: 모래, 자갈, 젖은 띠
    sh=P_(13+a*7+b*5-dw,0,7)*P_(1.9-(Hq-SEA)+b*.4,0,.9); bar=np.zeros(g.sh,F4)
    for x,y,p1,p2,_,_ in BARS: bar=np.maximum(bar,P_(1.6-np.hypot((X-x)/p1,(Y-y)/p1),0,.5)*(dw<8))
    sh=np.maximum(sh*(.35+.65*P_(n(120,115)+b*.3,-.35,.35)),bar*P_(3-(Hq-SEA),0,1.2)*.9); sd=L(PAL['sand'][None,None]*(1+.10*b+.10*c)[...,None],'gravel',P_(n(15,116,4),.0,.6)*.75); C=L(C,sd,sh); we=np.maximum(P_(.42-(Hq-SEA)+c*.10,0,.38)*(dw<20),P_(6.5-ds+c,0,3)*.7); C=C*(1-.50*we)[...,None]; C=L(C,C3(.060,.062,.034),P_(SEA-.15-Hq,0,1.2)*.75)
    st_=P_(16-ds+b*3,0,9); C=L(C,'straw',st_*P_(b*.5+c*.6,.1,.9)*.5); C=L(C,'fresh',st_*P_(-b*.5+c*.4,.0,.7)*.5)
    # 시가지 바탕: 건물 둘레의 포장, 단지 뜰
    res=gblur(Z['residential'].astype(F4),2/g.d)*(1-fo); pv=np.clip(np.maximum(res*P_(b*.7+c*.25,.6,1.)*.7,P_(5.-db+b*1.5,0,1.5))*(dr>0),0,1); C=L(C,'lawn',res*.7*(1-pv)); C=L(C,PAL['conc'][None,None]*(.82+.07*b+.05*c)[...,None],pv*.85*(1-fo)*np.where(res>.3,1,.6))
    # 길 어깨: 흙먼지, 밟혀 다져진 가장자리. 산책로 바탕
    sho=P_(1.8+.8*c-dr,0,1.6)*(1-res); C=L(C,'soilg',sho*.75); tr=P_(.9+.55*c-df,0,1.1); C=L(C,'soilg',tr*.8); C=L(C,'gravel',P_(-dr,0,.6))
    if near: C,xs=near_paint(g,X,Y,C,L,P_,n,b,c,e,dict(dr=dr,dc=dc,db=db,Hq=Hq)); so=np.maximum(so*(1-xs[1]),xs[0]); lw=lw*(1-xs[0])
    if near: hm=SH.mask(X,Y); C=SH.tone(X,Y,C,b,c,PAL['straw']); so=so*(1-hm); fo=fo*(1-hm); lw=np.maximum(lw*(1-hm),hm*.55)
    v=1+.07*d+.05*a; C=np.clip(C*v[...,None],.004,.9); hard=np.clip(pv*.9+P_(-dr,0,.6),0,1); so=np.clip(np.maximum(np.maximum(so,sh),np.maximum(sho*.7,tr*.8))*(1-fo),0,1); W['gr']=np.clip((1-so)*(1-fo)*(1-hard)*(1-.55*lw),0,1); W['so']=np.maximum(so,hard*.5); W['li']=fo; W['we']=np.clip(we+wetp*.8,0,1); log('색',g.d,round(time.time()-t,1)); return C,np.stack([W[k] for k in('gr','so','li','we')],-1)
PARK=[[(-342,-88),(-306,-16),(-276,34),(-252,56),(-226,40),(-208,2),(-222,-14),(-250,-50),(-276,-86),(-300,-116),(-322,-106)],[(-262,-96),(-232,-100),(-205,-104),(-172,-118),(-140,-160),(-142,-190),(-165,-212),(-190,-212),(-222,-196),(-245,-168),(-264,-150)]]
def segd(X,Y,p):
    o=np.full(X.shape,1e3,F4)
    for a,b in zip(p,p[1:]): a,b=np.array(a,float),np.array(b,float); l=np.hypot(*(b-a)); u=(b-a)/l; t=np.clip((X-a[0])*u[0]+(Y-a[1])*u[1],0,l); o=np.minimum(o,np.hypot(X-a[0]-t*u[0],Y-a[1]-t*u[1]))
    return o
TRACK=[[(194,14),(187,2),(181,-20),(173,-48),(163,-76),(150,-106),(133,-140)],[(187,2),(191,-22),(188,-58),(174,-92),(154,-126),(136,-148)],[(173,-48),(181,-68),(172,-90),(150,-106)]]      # 공사장 안의 바퀴 자국
def near_paint(g,X,Y,C,L,P_,n,b,c,e,q):
    """단지 둘레: 공사장 흙과 바퀴 자국, 산자락의 덤불 비탈, 빈 땅의 샛길, 주차장과 테니스장 바닥"""
    # 괴화산 서쪽 자락: 짙은 덤불과 덩굴, 군데군데 갈색
    w=g.dist([loop(p) for p in SCRUB],14)*np.where(g.fill(SCRUB),1,-1); w=P_(w+b*3+c*2,-1,4)*P_(q['dr'],1,3); s=PAL['fresh'][None,None]*(.72+.16*b+.12*c)[...,None]; s=L(s,'wood',P_(n(9,141,3)+b*.4,.0,.7)*.62); s=L(s,'olive',P_(n(15,142,3),.2,.9)*.55); s=L(s,'rust',P_(n(23,143,4)+c*.3,.45,1.)*.50); C=L(C,s,w*.92); sc=w
    dy=g.dist([loop(YARD)],12); dy=np.where(g.fill([YARD]),-dy,dy); y=P_(.4-dy,0,.9); H_=q['Hq']
    s=PAL['soil'][None,None]*(.90+.12*b+.10*c+.08*e)[...,None]; s=L(s,'red',P_(n(26,121)+c*.3,.0,.8)*.50); s=L(s,'soilg',P_(n(18,122)+e*.2,.2,.9)*.55); tt=(X-A0[0])*UY[0]+(Y-A0[1])*UY[1]; s=L(s,'gravel',np.maximum(P_(n(30,123)+c*.35,.35,.8)*.55,P_(34-tt+b*8,0,14)*.72)); s=L(s,'mud',P_(n(9,124,4)-.1,.45,.95)*.6)
    o=np.zeros(g.sh,F4)
    for p in TRACK: d=segd(X,Y,p)+c*.35; w=.5+.5*np.cos(np.clip(np.abs(d-1.05)/.42,0,1)*math.pi); o=np.maximum(o,w*(d<2.2)); s=L(s,'soilg',P_(3.6-d,0,1.8)*.50)
    s=L(s,'wet',o*(.18+.34*P_(n(14,125),-.2,.6))); C=L(C,s,y)
    TR=[[(194,-112),(212,-116),(228,-121),(243,-123)],[(-262,40),(-246,66),(-222,92)],[(-160,215),(-190,250),(-215,300),(-218,352)],[(-250,120),(-300,140),(-350,120),(-395,70),(-420,0)],[(-215,300),(-260,330),(-330,322)],[(-40,-560),(10,-610),(60,-690),(40,-770)],[(-110,-600),(0,-640),(110,-660)]]; t=np.zeros(g.sh,F4)
    for p in TR: d=segd(X,Y,p)+c*.35+n(22,126)*1.0; t=np.maximum(t,P_(.85-d,0,.55))
    C=L(C,'soilg',t*.75); lo=np.zeros(g.sh,F4); bank=np.zeros(g.sh,F4)
    # 남쪽 운동장 둘레의 풀 비탈
    d=np.where(g.fill([FLD]),0,g.dist([loop(FLD)],24)); bank=P_(15-d+b*2,0,5)*P_(q['dr'],.6,2.4); s=PAL['lawn'][None,None]*(1.05+.16*b+.13*c)[...,None]; s=L(s,'straw',P_(c*.5+b*.5,.35,1.)*.30); C=L(C,s,bank*.94)
    dp=np.minimum.reduce([np.where(g.fill([p]),-1,1)*g.dist([loop(p)],6) for p in PAVE])      # 이어진 포장은 한 덩어리로 본다
    for k,P in(('gravel',[PARKLOT]),('clay',[CLAY]),('pave',PAVE)):
        if k=='pave': d=dp
        else: d=g.dist([loop(P[0])],12); d=np.where(g.fill(P),-d,d)
        d=d+c*(.5 if k=='gravel' else .12); w=P_(-d,-.6,.8)*(P_(q['dr'],.5,1.5) if k!='pave' else 1.); s=(PAL[k]*(1.12 if k=='gravel' else 1.))[None,None]*(1+.06*b+.05*c+.05*e+.05*n(48,131))[...,None]
        if k=='gravel': s=L(s,'soilg',P_(n(20,132)+c*.3,.1,.9)*.5); s=L(s,'soil',P_(n(31,134)+b*.3,.35,1.)*.35); s=L(s,'mud',P_(n(11,133,4),.95,1.4)*.35); s=L(s,'olive',P_(d+1.7+b*.9+c,0,1.4)*.8)
        if k=='clay': s=L(s,'soil',P_((X-14.)*.0105+(Y+162.)*.017+b*.15,-.12,.12)*.55); s=L(s,'soilg',P_(n(8,135,3),.4,1.)*.22)
        if k=='pave': s=L(s,'soilg',P_(n(17,136)+c*.3,.3,1.)*.35); s=L(s,'olive',P_(d+1.1+b*.8+c*.6,0,1.2)*.7)
        C=L(C,s,w); lo=np.maximum(lo,w)
    return C,(np.maximum(np.maximum(y,t*.7),lo*.95),np.maximum(np.maximum(y,lo),np.maximum(bank*(1-lo),sc*(1-t))))
def horizon_colors():
    g=G(-36846.,2048,36.); F=np.load(CACHE+'demfar.npz'); z=g.of(F['h2'],-40000.,160.)-area.BASE; r=np.maximum(*[np.abs(a) for a in g.xy()]); z1=G(-16000.,801,40.); z=np.where(r<15500,g.of(F['h1'],-16000.,40.)-area.BASE,z); gy,gx=np.gradient(z,36.); s=np.hypot(gx,gy); n=lambda m,q,o=4:nz(g.sh,m/36,q,o,.6); w=sm(s+n(500,1)*.03,.07,.13); L=lambda o,k,t:o*(1-t[...,None])+PAL[k]*t[...,None]; C=np.broadcast_to(PAL['olive'],g.sh+(3,)).copy(); C=L(C,'paddy',sm(n(260,2),-.2,.3)*.8); C=L(C,'soil',sm(n(200,3),.5,.9)*.5); C=L(C,'conc',sm(n(700,4)+n(160,5)*.5,.75,1.1)*.7); C=C*(1+.25*n(90,6,1))[...,None]; f=L(np.broadcast_to(PAL['wood'],g.sh+(3,)),'pine',sm(n(700,7)+gy*2,-.2,.4)); f=f*(1+.22*n(110,8,2))[...,None]; return np.clip(C*(1-w[...,None])+f*w[...,None],.004,.9),w
def srgb(c): c=np.clip(c,0,1); return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
def save(a,f): Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8')[::-1]).save(f+'.tmp.png',compress_level=3); os.replace(f+'.tmp.png',f)
def cpath(k): return f"{CACHE}{k}_{VER}{'' if LOW==1 else '_low'}.png"
def bake_c(only=None,force=False):
    ds={'near':(CN,NEAR),'far':(CF,None)}; Z=None; ds={k:v for k,v in ds.items() if only in(None,k)}
    for k,(g,s) in ds.items():
        if os.path.exists(cpath('w_'+k)) and not force: continue
        Z=Z or hs(); X,Y=g.xy(); Hq=HH(X,Y); q={}
        for v in('dr','df','db','dc','dw','ds'):
            if k=='near': q[v]=g.of(Z['near_'+v].astype(F4),-820.,1.)
            else: m=g.of(Z['mid_'+v].astype(F4),-2400.,4.); f=g.of(Z['far_'+v].astype(F4),-4600.,10.); q[v]=np.where(np.maximum(np.abs(X),np.abs(Y))<2390,m,f)
        C,W=colors(g,Hq,q); save(srgb(C),cpath('c_'+k)); save(W,cpath('w_'+k))
    if only: return
    if not os.path.exists(f'{CACHE}c_hor_{VER}.png'): C,w=horizon_colors(); save(srgb(C),f'{CACHE}c_hor_{VER}.png')
    if not os.path.exists(f'{CACHE}depth_{VER}.png'): g=CF; X,Y=g.xy(); save(np.clip((SEA-gblur(HH(X,Y),.8))/6,0,1),f'{CACHE}depth_{VER}.png')
# ================================================================ 결 무늬(이어 붙는 타일): r 풀잎, g 흙과 돌, b 낙엽과 잔가지, a 풀 무더기의 높낮이
def tnoise(n,cell,seed,oct=3,g=.55):
    o=np.zeros((n,n),F4); a=1.
    for i in range(oct):
        k=max(2,int(round(n/cell*2**i))); q=np.tile((rng(seed+i).rand(k,k)*2-1).astype(F4),(3,3)); im=Image.fromarray(q).resize((n,n),Image.BICUBIC,box=(k,k,2*k,2*k)); o+=a*np.asarray(im); a*=g
        if n/k<3: break
    return o
def eq(a):
    """고르게 편 0..1 값(평균 .5)"""
    q=np.quantile(a[::7,::7],np.linspace(0,1,65)); return np.interp(a,q,np.linspace(0,1,65)).astype(F4)
def bake_tile():
    f=f'{CACHE}tile_{VER}.png'
    if os.path.exists(f): return f
    n=2048; r=rng(5); mc=tnoise(n,150,1,4)+.6*tnoise(n,46,9,3); P=400
    def strokes(m,ln,wd,seed,dens=None,lo=30,hi=225,crv=.5):
        im=Image.new('L',(n+2*P,n+2*P),0); d=ImageDraw.Draw(im); q=rng(seed); x,y=q.rand(m)*n,q.rand(m)*n; 
        if dens is not None: k=q.rand(m)<dens[y.astype(int)%n,x.astype(int)%n]; x,y=x[k],y[k]
        a=q.rand(len(x))*6.283; l=q.uniform(*ln,len(x)); c=q.randint(lo,hi,len(x)); w=q.randint(wd[0],wd[1]+1,len(x)); b=a+q.normal(0,crv,len(x)); o=np.sort(c); c=o                   # 밝은 잎이 위로
        x1,y1=x+np.cos(a)*l*.5,y+np.sin(a)*l*.5; x2,y2=x1+np.cos(b)*l*.5,y1+np.sin(b)*l*.5
        for X_,Y_,A,B,E_,F_,g,z in zip(x+P,y+P,x1+P,y1+P,x2+P,y2+P,c,w): d.line([(X_,Y_),(A,B),(E_,F_)],fill=int(g),width=int(z))
        u=np.asarray(im,F4); o=u[P:P+n,P:P+n].copy()
        for dy in(-1,0,1):
            for dx in(-1,0,1):
                if dx or dy: q_=np.zeros((n,n),F4); ys=slice(max(0,-dy*n),0); a0,a1=(P+n if dy==1 else 0 if dy==-1 else P),(P+n+P if dy==1 else P if dy==-1 else P+n); b0,b1=(P+n if dx==1 else 0 if dx==-1 else P),(P+n+P if dx==1 else P if dx==-1 else P+n); s=u[a0:a1,b0:b1]; ty=slice(0,P) if dy==1 else slice(n-P,n) if dy==-1 else slice(0,n); tx=slice(0,P) if dx==1 else slice(n-P,n) if dx==-1 else slice(0,n); o[ty,tx]=np.maximum(o[ty,tx],s)
        return o/255
    den=np.clip(.55+.5*mc,.12,1); gr=np.maximum(strokes(210000,(7,17),(1,1),2,den),.8*strokes(26000,(14,34),(1,2),3,np.clip(mc,0,1)));  gr=eq(gblur(gr,.6)+.35*mc+.05*tnoise(n,6,20,2))
    so=tnoise(n,60,30,5,.7)*.45+tnoise(n,5,31,2)*.4; im=Image.new('L',(n,n),0); d=ImageDraw.Draw(im); q=rng(8); 
    for x,y,s,c in zip(q.rand(26000)*n,q.rand(26000)*n,np.minimum(.9+q.pareto(2.4,26000)*1.1,8),q.randint(70,255,26000)):
        for X_ in((x,x-n) if x>n-9 else (x,)):
            for Y_ in((y,y-n) if y>n-9 else (y,)): d.ellipse((X_-s,Y_-s*.75,X_+s,Y_+s*.75),fill=int(c))
    so=eq(so+1.3*np.asarray(im,F4)/255*(.6+.6*np.clip(tnoise(n,170,33,3),-.6,1))); li=eq(strokes(150000,(3,7),(1,3),41,None,20,250)+.5*tnoise(n,90,42,4)+.25*tnoise(n,20,45,2)); a=eq(mc+.35*tnoise(n,22,50,2)); save(np.stack([gr,so,li,a],-1),f); return f
# ================================================================ 재질
def img(k,cs='Non-Color'):
    f=cpath(k) if k[:2] in('c_','w_') and k!='c_hor' else f'{CACHE}{k}_{VER}.png'; im=bpy.data.images.load(f,check_existing=True); im.alpha_mode='CHANNEL_PACKED'; im.colorspace_settings.name=cs; return im
class NN(NT):
    def v(s,op,a,b=(0,0,0),c=None): k={'i0':a,'i1':b}; return s.n('ShaderNodeVectorMath',{'operation':op},**k).outputs[0]
    def sc(s,a,f): x=s.n('ShaderNodeVectorMath',{'operation':'SCALE'},i0=a); (s.t.links.new(f,x.inputs['Scale']) if isinstance(f,bpy.types.NodeSocket) else setattr(x.inputs['Scale'],'default_value',f)); return x.outputs[0]
    def tex(s,im,vec,ext='REPEAT',ip='Linear'): x=s.n('ShaderNodeTexImage',{'extension':ext,'interpolation':ip},Vector=vec); x.image=im; return x
    def sep(s,c): return s.n('ShaderNodeSeparateColor',i0=c).outputs
    def rng_(s,v,a,b,c=0.,d=1.,smooth=True): return s.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP' if smooth else 'LINEAR','clamp':True},Value=v,From_Min=a,From_Max=b,To_Min=c,To_Max=d).outputs[0]
    def mul(s,*a):
        o=a[0]
        for q in a[1:]: o=s.math('MULTIPLY',o,q)
        return o
    def add(s,*a):
        o=a[0]
        for q in a[1:]: o=s.math('ADD',o,q)
        return o
    def tint(s,f,c,t): return s.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=f,i6=c,i7=t).outputs[2]
def canopy(N,pos,dist):
    """멀리 보이는 숲: 수관 하나하나의 둥근 높낮이와 나무마다 다른 색 → (밝기 배수, 높이 m)"""
    w=N.v('ADD',pos,N.sc(N.v('SUBTRACT',N.n('ShaderNodeTexNoise',Vector=pos,Scale=.11,Detail=1.).outputs['Color'],(.5,.5,.5)),7.)); fl=N.v('MULTIPLY',w,(1,1,.4)); v=N.n('ShaderNodeTexVoronoi',{'feature':'F1'},Vector=fl,Scale=.135); d=v.outputs['Distance']; r=N.sep(v.outputs['Color'])[0]; h=N.math('SUBTRACT',1,N.mul(d,d,1.5)); v2=N.n('ShaderNodeTexVoronoi',{'feature':'F1'},Vector=fl,Scale=.42); h2=N.math('SUBTRACT',1,v2.outputs['Distance']); br=N.add(.42,N.mul(h,.42),N.mul(r,.42),N.mul(h2,.10)); return br,N.add(N.mul(h,4.2),N.mul(h2,.9),N.mul(r,1.6)),r
def ground_mat():
    if 'sl_ground' in M: return M['sl_ground']
    m=mat('sl_ground','#6d6a45',.95); T=m.node_tree; N=NN(T); p=T.nodes['Principled BSDF']; pos=N.n('ShaderNodeNewGeometry').outputs['Position']; dist=N.n('ShaderNodeCameraData').outputs['View Distance']
    ti=img('tile'); t1=N.tex(ti,N.v('MULTIPLY',pos,(1/37.,1/37.,0))); rot=N.n('ShaderNodeVectorRotate',{'rotation_type':'Z_AXIS'},Vector=pos,Angle=.71).outputs[0]; t2=N.tex(ti,N.v('MULTIPLY',rot,(1/13.7,1/13.7,0))); A,B=N.sep(t1.outputs[0]),N.sep(t2.outputs[0])
    h0=lambda s,a:N.mul(N.math('SUBTRACT',s,.5),a); uv=lambda g:N.v('MULTIPLY',N.v('SUBTRACT',pos,(g.x0-g.d/2,g.x0-g.d/2,0)),(1/(g.n*g.d),1/(g.n*g.d),0)); jit=N.n('ShaderNodeCombineXYZ',i0=N.mul(N.add(N.math('SUBTRACT',A[0],.5),N.mul(N.math('SUBTRACT',B[1],.5),.8)),1.9),i1=N.mul(N.add(N.math('SUBTRACT',A[1],.5),N.mul(N.math('SUBTRACT',B[0],.5),.8)),1.9)).outputs[0]; un,uf=N.v('ADD',uv(CN),N.v('MULTIPLY',jit,(1/(CN.n*CN.d),1/(CN.n*CN.d),0))),N.v('ADD',uv(CF),N.n('ShaderNodeCombineXYZ',i0=N.mul(N.add(N.math('SUBTRACT',t1.outputs[1],.5),h0(A[1],.5)),9./(CF.n*CF.d)),i1=N.mul(N.add(N.math('SUBTRACT',t2.outputs[1],.5),h0(A[0],.5)),9./(CF.n*CF.d))).outputs[0]); ab=N.v('ABSOLUTE',pos); q=N.n('ShaderNodeSeparateXYZ',i0=ab); wob=N.mul(N.noise(pos,.05,2),60); k=N.rng_(N.add(N.math('MAXIMUM',q.outputs[0],q.outputs[1]),wob),720,800)
    ip='Cubic'; c=N.mix(k,N.tex(img('c_near','sRGB'),un,'EXTEND',ip).outputs[0],N.tex(img('c_far','sRGB'),uf,'EXTEND').outputs[0]); wn,wf=N.tex(img('w_near'),un,'EXTEND'),N.tex(img('w_far'),uf,'EXTEND'); W=N.sep(N.mix(k,wn.outputs[0],wf.outputs[0])); wet=N.n('ShaderNodeMix',i0=k,i2=wn.outputs[1],i3=wf.outputs[1]).outputs[0]
    h=lambda s,a:N.mul(N.math('SUBTRACT',s,.5),a)
    f1,f2,f3=N.rng_(dist,90,520,1,.12),N.rng_(dist,25,190,1,0.),N.rng_(dist,300,1500,1,.25); mac=N.math('SUBTRACT',t1.outputs[1],.5); mac2=N.math('SUBTRACT',N.tex(ti,N.v('MULTIPLY',rot,(1/163.,1/163.,0))).outputs[1],.5)
    ch=lambda i:N.add(N.mul(h(A[i],1.),f1),N.mul(h(B[i],1.),f2)); g_,s_,l_=ch(0),ch(1),ch(2); det=N.add(N.mul(W[0],g_,1.05),N.mul(W[1],s_,.62),N.mul(W[2],l_,1.1)); mm=N.add(N.mul(W[0],N.add(N.mul(mac,.36,f3),N.mul(mac2,.30))),N.mul(W[1],N.add(N.mul(mac,.16),N.mul(mac2,.26)))); lum=N.math('MAXIMUM',N.add(1,det,mm),.12)
    cb,ch_,cr=canopy(N,pos,dist); tr=N.mul(W[2],N.rng_(dist,1500,2600)); lum=N.n('ShaderNodeMix',i0=tr,i2=lum,i3=cb).outputs[0]
    c=N.sc(c,lum); tip=N.math('MAXIMUM',N.add(N.mul(g_,.8),N.mul(mac,.5)),0); c=N.mix(N.math('MINIMUM',N.mul(W[0],tip,.75),.5),c,N.v('MULTIPLY',c,(1.45,1.20,.98))); dk=N.math('MAXIMUM',N.mul(N.add(N.mul(mac,-1),N.mul(mac2,-.8)),1.3),0); c=N.mix(N.math('MINIMUM',N.mul(W[0],dk),.5),c,N.v('MULTIPLY',c,(.76,.98,.76))); c=N.n('ShaderNodeHueSaturation',Saturation=.86,Value=1.,Color=c).outputs[0]; T.links.new(c,p.inputs['Base Color'])
    pud=N.mul(wet,N.rng_(N.noise(pos,.16,3),.42,.60)); T.links.new(N.n('ShaderNodeMix',i0=pud,i2=N.add(.97,N.mul(wet,-.45)),i3=.10).outputs[0],p.inputs['Roughness']); T.links.new(N.add(.14,N.mul(wet,.36)),p.inputs['Specular IOR Level'])
    ht=N.add(N.mul(W[0],N.add(N.mul(g_,.10),N.mul(mac,.42,f3))),N.mul(W[1],N.add(N.mul(s_,.035),N.mul(mac,.05,f3))),N.mul(W[2],N.add(N.mul(l_,.08),N.mul(mac,.25,f3)))); ht=N.n('ShaderNodeMix',i0=tr,i2=ht,i3=ch_).outputs[0]; ht=N.mul(ht,N.math('SUBTRACT',1,N.mul(pud,.9))); b=N.n('ShaderNodeBump',Strength=.85,Distance=1.,Height=ht); T.links.new(b.outputs[0],p.inputs['Normal']); return m
def horizon_mat():
    if 'sl_far' in M: return M['sl_far']
    m=mat('sl_far','#3d4a30',.95,spec=.1); T=m.node_tree; N=NN(T); p=T.nodes['Principled BSDF']; pos=N.n('ShaderNodeNewGeometry').outputs['Position']; g=G(-36846.,2048,36.); t=N.tex(img('c_hor','sRGB'),N.v('MULTIPLY',N.v('SUBTRACT',pos,(g.x0-18,g.x0-18,0)),(1/(g.n*g.d),1/(g.n*g.d),0)),'EXTEND','Cubic'); gr=N.sep(t.outputs[0]); f=N.rng_(gr[1],.045,.075,1,0); br,h,r=canopy(N,N.sc(pos,.55),None); lum=N.n('ShaderNodeMix',i0=f,i2=N.add(.75,N.mul(N.noise(pos,.011,4),.5)),i3=br).outputs[0]; T.links.new(N.sc(t.outputs[0],lum),p.inputs['Base Color']); b=N.n('ShaderNodeBump',Strength=.7,Distance=1.,Height=N.mul(h,f,2.)); T.links.new(b.outputs[0],p.inputs['Normal']); return m
FLOW=math.radians(58)                                                      # 강이 흐르는 방향의 축
def water_mat(name='sl_water',river=True,cols=('#6e6a48','#3f4d38','#1d3530')):
    """강물: 하늘과 산을 비추고, 얕은 곳은 바닥이 비친다. 바람이 스친 자리와 잔잔한 띠가 물길을 따라 길게 갈린다"""
    if name in M: return M[name]
    m=bpy.data.materials.new(name); M[name]=m; m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NN(T); pos=N.n('ShaderNodeNewGeometry').outputs['Position']; dist=N.n('ShaderNodeCameraData').outputs['View Distance']; r=N.n('ShaderNodeVectorRotate',{'rotation_type':'Z_AXIS'},Vector=pos,Angle=-FLOW).outputs[0]; w=N.v('ADD',r,N.sc(N.v('SUBTRACT',N.n('ShaderNodeTexNoise',Vector=pos,Scale=.012,Detail=2.).outputs['Color'],(.5,.5,.5)),40.))
    if river: dp=N.mul(N.sep(N.tex(img('depth'),N.v('MULTIPLY',N.v('SUBTRACT',pos,(CF.x0-2,CF.x0-2,0)),(1/9216.,1/9216.,0)),'EXTEND','Cubic').outputs[0])[0],6.)
    else: dp=N.mul(.55,1.)
    streak=N.noise(N.v('MULTIPLY',w,(.0045,.028,0)),1.,4,.6); wind=N.rng_(N.add(N.mul(streak,.72),N.mul(N.noise(N.v('MULTIPLY',w,(.020,.10,0)),1.,3,.6),.28)),.43,.58)                       # 0 잔잔, 1 바람
    n1=N.noise(N.v('MULTIPLY',w,(.62,.24,0)),1.,2,.5); n2=N.noise(N.v('MULTIPLY',w,(2.3,1.0,0)),1.,2,.5); n3=N.noise(N.v('MULTIPLY',w,(.10,.05,0)),1.,2,.5); f1,f2=N.rng_(dist,150,1100,1,.15),N.rng_(dist,40,320,1,0)
    h=N.add(N.mul(n1,.085,f1),N.mul(n2,.022,f2),N.mul(n3,.16)); b=N.n('ShaderNodeBump',Strength=1.,Distance=1.,Height=N.mul(h,N.add(.07,N.mul(wind,1.05)),1. if river else .22)).outputs[0]
    k=N.math('SUBTRACT',1,N.math('EXPONENT',N.mul(dp,-1.15))); body=N.ramp(N.mul(dp,.30),[(0,cols[0]),(.35,cols[1]),(1,cols[2])]); mott=N.add(.8,N.mul(N.noise(N.v('MULTIPLY',w,(.006,.02,0)),1.,3),.4)); di=N.n('ShaderNodeBsdfDiffuse',Color=N.sc(body,N.mul(mott,.55))); tr=N.n('ShaderNodeBsdfTransparent',Color=(.80,.86,.74,1)); a=N.n('ShaderNodeMixShader',i0=k,i1=tr.outputs[0],i2=di.outputs[0])
    rough=N.add(.038,N.mul(wind,.05),N.mul(N.rng_(dist,150,1600),N.add(.02,N.mul(wind,.15)))); gl=N.n('ShaderNodeBsdfGlossy',Color=(.94,.97,1,1),Roughness=rough,Normal=b); fr=N.n('ShaderNodeFresnel',IOR=1.333,Normal=b).outputs[0]; s=N.n('ShaderNodeMixShader',i0=N.math('MINIMUM',N.mul(fr,1.05),1),i1=a.outputs[0],i2=gl.outputs[0]); N.n('ShaderNodeOutputMaterial',Surface=s.outputs[0]); return m
# ================================================================ 공사장: 가림막, 흙막이, 굴착기, 덤프, 항타기, 현장 사무소, 자재
def Y(t,v): p=A0+UY*t+VY*v; return float(p[0]),float(p[1])
def paint(name,col,rough=.45,metal=0.,dirt=.45,rib=0.):
    """장비 칠: 흙먼지가 아래와 윗면에 앉고 군데군데 벗겨진다"""
    if name in M: return M[name]
    m=mat(name,col,rough,metal=metal); N,p=nt(m); g=N.n('ShaderNodeNewGeometry'); o=N.n('ShaderNodeTexCoord').outputs['Object']; oi=N.n('ShaderNodeObjectInfo').outputs['Random']; n=N.noise(N.n('ShaderNodeVectorMath',i0=o,i1=(3.,1.,7.)).outputs[0],1.7,5,.65); n2=N.noise(o,9.,3,.6); nz_=N.n('ShaderNodeSeparateXYZ',i0=g.outputs['Normal']).outputs[2]; hz=N.n('ShaderNodeSeparateXYZ',i0=o).outputs[2]
    f=N.math('MULTIPLY',N.math('ADD',N.math('MULTIPLY',N.math('SUBTRACT',n,.42),2.6),N.math('ADD',N.math('MULTIPLY',N.math('MAXIMUM',nz_,0),.45),N.math('MAXIMUM',N.math('SUBTRACT',.55,N.math('MULTIPLY',hz,.42)),0))),dirt); f=N.n('ShaderNodeClamp',Value=f,Max=.9).outputs[0]; c=N.n('ShaderNodeHueSaturation',Value=N.math('ADD',.88,N.math('MULTIPLY',oi,.24)),Color=hexc(col)).outputs[0]; c=N.mix(N.math('MULTIPLY',f,N.math('ADD',.55,N.math('MULTIPLY',n2,.6))),c,(.21,.165,.115,1)); N.t.links.new(c,p.inputs['Base Color']); N.t.links.new(N.math('ADD',rough,N.math('MULTIPLY',f,.45)),p.inputs['Roughness']); return m
def yardmats():
    paint('y_yel','#d99a1c',.38); paint('y_org','#c9561c',.40); paint('y_blk','#1d1e20',.6,dirt=.5); paint('y_gry','#6f7478',.5); paint('y_whi','#d9dbd9',.42,dirt=.28); paint('y_blu','#24508c',.38); paint('y_grn','#3c6b46',.5); paint('y_stl','#59544e',.55,.5,.4); paint('y_rst','#6b4028',.85,.2,.25); paint('y_tmb','#8f7350',.85,dirt=.35); paint('y_con','#a5a19a',.9,dirt=.35); paint('y_tarp','#2f63a3',.55,dirt=.3); paint('y_net','#44604a',.9,dirt=.35); paint('y_panb','#6d8794',.45,.1,.2); paint('y_red','#b03222',.5); paint('y_lime','#a9c23a',.8,dirt=.15); paint('y_navy','#27303f',.85,dirt=.3); paint('y_skin','#a8795a',.7,dirt=.1)
    mat('y_soil','#8c7354',.98,spec=.1); mat('y_led','#fff0d8',.4,emit=22)
    if 'y_gls' not in M: glass('y_gls','#7f9093',.10,.03,.62)
def exz(k,P,y0,y1,m,mx=None):
    """(x,z) 단면을 y 로 돌출"""
    n=len(P); a=sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n)); P=P if a>0 else P[::-1]; f=(lambda v:mx@Vector(v)) if mx else (lambda v:v); vs=[f((x,y0,z)) for x,z in P]+[f((x,y1,z)) for x,z in P]; k.add(vs,[(i+n,(i+1)%n+n,(i+1)%n,i) for i in range(n)][::-1] and [((i+1)%n,i,i+n,(i+1)%n+n)[::-1] for i in range(n)]+[tuple(range(n)),tuple(range(2*n-1,n-1,-1))],m)
def bx(k,x0,x1,y0,y1,z0,z1,m,mx=None):
    if mx is None: return k.cb(x0,x1,y0,y1,z0,z1,m,min(.015,(x1-x0)*.3,(y1-y0)*.3,(z1-z0)*.3))
    vs=[mx@Vector((x,y,z)) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]; k.add(vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def cylx(k,a,b,r,m,n=10): k.rod(a,b,r,M[m],n)
def tracks(k,L=4.3,W=2.95,w=.6,H_=.92):
    r=H_/2
    for sd in(-1,1):
        y0,y1=sorted((sd*(W/2),sd*(W/2-w))); c=[(L/2-r+r*math.cos(a),r+r*math.sin(a)) for a in np.linspace(-math.pi/2,math.pi/2,7)]+[(-L/2+r+r*math.cos(a),r+r*math.sin(a)) for a in np.linspace(math.pi/2,1.5*math.pi,7)]; exz(k,[(x*.965,(z-r)*.90+r) for x,z in c],y0+.09,y1-.09,'y_blk'); P=np.array(c+[c[0]]); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; n=int(d[-1]/.19)
        for i in range(n):
            s=(i+.5)/n*d[-1]; x,z=np.interp(s,d,P[:,0]),np.interp(s,d,P[:,1]); x2,z2=np.interp((s+.02)%d[-1],d,P[:,0]),np.interp((s+.02)%d[-1],d,P[:,1]); bx(k,-.085,.085,y0,y1,-.05,.012,'y_blk',Matrix.Translation((x,0,z))@Matrix.Rotation(-math.atan2(z2-z,x2-x),4,'Y'))
        for i in range(7): k.cyl((-L/2+.65+i*(L-1.3)/6,y0+.05,.22),.17,.5,M['y_gry'],12,axis=Vector((0,1,0)))
        for x in(-L/2+r,L/2-r): k.cyl((x,y0+.04,r),.30,.52,M['y_gry'],14,axis=Vector((0,1,0)))
        bx(k,-L/2+.6,L/2-.6,min(sd*(W/2-w-.02),sd*(W/2-w+.12)),max(sd*(W/2-w-.02),sd*(W/2-w+.12)),.3,.72,'y_gry')
    bx(k,-1.1,1.1,-W/2+w,W/2-w,.45,.85,'y_gry'); k.cyl((0,0,.85),.72,.2,M['y_blk'],20)
def excavator(k,col='y_yel',sw=0.,b1=48,a1=-100,c1=-70):
    """21톤급. sw 선회각, b1 붐 각도, a1 암 각도(붐에서), c1 버킷 각도"""
    tracks(k); S=Matrix.Rotation(math.radians(sw),4,'Z'); B=lambda *a:bx(k,*a,S)
    B(-2.0,1.55,-1.33,1.33,1.05,1.28,'y_blk'); exz(k,[(-2.75,1.18),(-2.82,1.5),(-2.75,2.12),(-2.5,2.28),(-1.95,2.28),(-1.95,1.12)],-1.36,1.36,col,S); B(-1.95,-.35,-1.33,1.33,1.28,2.18,col); B(-1.9,-.4,-1.345,1.345,1.5,2.0,'y_blk'); B(-1.7,-.7,-.9,.6,2.18,2.36,col); B(-.35,1.45,-1.33,-.55,1.28,1.98,col); B(-.2,1.3,-1.345,-1.32,1.42,1.85,'y_blk'); k.rod(S@Vector((-1.3,.75,2.18)),S@Vector((-1.3,.75,2.85)),.06,M['y_blk'],10); [k.rod(S@Vector((x,-1.25,1.98)),S@Vector((x,-1.25,2.75)),.018,M['y_yel' if col!='y_yel' else 'y_blk'],6) for x in(-.3,.5,1.35)]; k.rod(S@Vector((-.3,-1.25,2.75)),S@Vector((1.35,-1.25,2.75)),.018,M['y_yel' if col!='y_yel' else 'y_blk'],6)
    # 운전실
    x0,x1,y0,y1,z0,z1=-.35,1.55,.38,1.34,1.28,2.98; P=[(x0,z0),(x1-.05,z0),(x1,z0+.75),(x1-.28,z1),(x0,z1)]; exz(k,[(x0+.02,z0),(x1-.07,z0),(x1-.03,z0+.62),(x0+.02,z0+.62)],y0,y1,col,S); exz(k,[(x0+.05,z0+.6),(x1-.05,z0+.62),(x1-.06,z0+.78),(x1-.32,z1-.05),(x0+.05,z1-.05)],y0+.04,y1-.04,'y_gls',S); exz(k,[(x0-.03,z1-.07),(x1-.24,z1-.07),(x1-.26,z1+.03),(x0-.03,z1+.03)],y0-.02,y1+.02,col,S)
    for x in(x0+.02,.55): [B(x,x+.07,y,y+.05,z0+.55,z1-.05,'y_blk') for y in(y0,y1-.05)]
    for y in(y0,y1-.05): k.rod(S@Vector((x1-.03,y+.025,z0+.7)),S@Vector((x1-.29,y+.025,z1-.05)),.035,M['y_blk'],6)
    B(-.05,.45,.6,1.1,z0+.6,z0+1.0,'y_navy'); B(-.1,.03,.6,1.1,z0+.9,z0+1.5,'y_navy')
    # 붐, 암, 버킷
    R=lambda a:Matrix.Rotation(-math.radians(a),4,'Y'); F0=S@Matrix.Translation((.55,-.12,1.72))@R(b1); prof=[(-.18,-.12),(.0,-.24),(1.6,-.28),(2.55,-.02),(5.35,-1.52),(5.72,-1.62),(5.80,-1.40),(5.5,-1.12),(3.1,.55),(2.3,.72),(1.3,.42),(.0,.22),(-.16,.12)]; exz(k,prof,-.27,.27,col,F0); tip=Vector((5.65,0,-1.5)); F1=F0@Matrix.Translation(tip)@R(a1); exz(k,[(-.75,.18),(-.55,.52),(.1,.34),(2.75,.14),(2.86,0),(2.75,-.13),(.2,-.24),(-.2,-.18)],-.2,.2,col,F1); E_=Vector((2.78,0,0)); F2=F1@Matrix.Translation(E_)@R(c1); arc=[(1.30*math.cos(a)*.92+.12,-.62+.72*math.sin(a)) for a in np.linspace(2.6,-1.5,12)]; sh=[(0,.12)]+[(.05,.2),(.55,.22),(1.0,.02),(1.28,-.4),(1.25,-.85),(.95,-1.2),(.62,-1.32)]; inn=[(.62,-1.24),(.9,-1.13),(1.17,-.82),(1.2,-.42),(.95,-.05),(.55,.14),(.1,.1)]; exz(k,sh+inn,-.58,.58,'y_stl',F2)
    for y in(-.6,.56): exz(k,sh+[(.35,-.75),(-.02,-.05)],y,y+.04,'y_stl',F2)
    for i in range(5): y=-.52+i*.26; bx(k,.40,.68,y-.045,y+.045,-1.36,-1.26,'y_gry',F2)
    q=lambda F,x,y,z:F@Vector((x,y,z))
    for y in(-.42,.42): a,b=S@Vector((1.25,-.12+y,1.35)),q(F0,2.45,y*.8,.25); m_=a.lerp(b,.58); k.rod(a,m_,.085,M[col],10); k.rod(m_,b,.05,M['k_sus'],8)
    for a,b,r,ra in((q(F0,2.0,0,.80),q(F1,-.62,0,.42),.08,.05),(q(F1,-.35,0,.55),q(F1,2.2,0,.38),.07,.045)): m_=a.lerp(b,.6); k.rod(a,m_,r,M[col],10); k.rod(m_,b,ra,M['k_sus'],8)
    k.rod(q(F1,2.2,0,.38),q(F2,.30,0,.22),.05,M['y_stl'],6); k.rod(q(F1,2.2,0,.38),q(F1,2.45,0,.05),.05,M['y_stl'],6)
def dump(k,col='y_blu',load=True):
    """25톤 덤프. +x 앞. 길이 8.6"""
    def wheel(x,y,w=.32,r=.53): k.cyl((x,y-w/2,r),r,w,M['y_blk'],22,axis=Vector((0,1,0))); k.cyl((x,y-w/2-.012,r),r*.55,w+.024,M['y_gry'],16,axis=Vector((0,1,0))); k.cyl((x,y-w/2-.03,r),.11,w+.06,M['y_stl'],10,axis=Vector((0,1,0)))
    for x in(3.05,1.15): [wheel(x,y) for y in(-1.04,1.04)]
    for x in(-1.75,-3.1): [wheel(x,y,.62) for y in(-.93,.93)]
    [bx(k,-4.1,4.0,y-.06,y+.06,.72,1.02,'y_blk') for y in(-.42,.42)]; bx(k,-.6,.3,.55,1.2,.55,1.05,'y_gry'); bx(k,-.6,.3,-1.2,-.55,.55,1.05,'y_blk')
    exz(k,[(2.15,1.0),(4.28,1.0),(4.36,1.75),(4.22,2.62),(4.0,3.02),(2.15,3.05)],-1.24,1.24,col); bx(k,2.2,4.42,-1.25,1.25,.45,1.02,'y_blk'); bx(k,4.33,4.42,-1.2,1.2,.55,.85,col); bx(k,4.30,4.385,-.95,.95,1.12,1.5,'y_blk')
    exz(k,[(4.375,1.80),(4.40,1.80),(4.27,2.60),(4.245,2.60)],-1.1,1.1,'k_dark'); 
    for y in(-1.255,1.235): exz(k,[(2.95,1.85),(4.15,1.85),(4.08,2.5),(3.9,2.68),(2.95,2.68)],y,y+.02,'k_dark')
    for y in(-1.42,1.36): bx(k,4.18,4.26,y,y+.06+.0,1.95,2.55,'y_blk')
    for y in(-.95,.95): bx(k,4.41,4.45,y-.18,y+.18,.62,.78,'y_whi')
    bx(k,2.5,4.0,-1.1,1.1,3.05,3.12,'y_blk'); k.b(4.02,4.06,-.7,.7,3.03,3.14,M['y_org'])
    # 적재함
    z0,z1=1.12,2.55; bx(k,-4.25,1.95,-1.24,1.24,z0,z0+.09,col); [bx(k,-4.25,1.95,*sorted((s*1.24,s*1.17)),z0,z1,col) for s in(-1,1)]; bx(k,1.88,1.95,-1.24,1.24,z0,z1+.35,col); bx(k,-4.3,-4.22,-1.22,1.22,z0+.02,z1-.05,col); bx(k,1.9,2.6,-1.2,1.2,z1+.3,z1+.36,col)
    for i in range(9): x=-4.1+i*.72; [bx(k,x,x+.09,*sorted((s*1.31,s*1.235)),z0,z1,col) for s in(-1,1)]
    [bx(k,-4.27,1.95,*sorted((s*1.33,s*1.16)),z1-.02,z1+.09,col) for s in(-1,1)]
    if load:
        n,m_=14,7; P=[(-4.18+6.02*i/(n-1),-1.16+2.32*j/(m_-1),z1-.28+.72*math.sin(math.pi*min(max((i+.35)/(n-.3),0),1))**.6*math.sin(math.pi*(j+.6)/(m_+.2))**.8+.07*math.sin(i*2.7+j*4.1)) for i in range(n) for j in range(m_)]; k.add(P,[(i*m_+j,(i+1)*m_+j,(i+1)*m_+j+1,i*m_+j+1) for i in range(n-1) for j in range(m_-1)],'y_soil')
    else: k.b(-4.2,1.88,-1.16,1.16,z0+.09,z0+.12,M['y_stl'])
def office(k):
    """2층 현장 사무소 한 칸(6 x 2.5 m)"""
    for f in(0,1):
        z=.25+f*2.75; bx(k,-3,3,-1.25,1.25,z,z+2.6,'y_whi'); [bx(k,x-.02,x+.02,*q,z+.12,z+2.48,'y_whi') for x in np.arange(-2.85,2.9,.15) for q in((-1.275,-1.24),(1.24,1.275))]
        for x in(-3,2.9): [bx(k,x,x+.1,y,y+.1,z,z+2.6,'y_panb') for y in(-1.29,1.19)]
        for zz in(z,z+2.48): [bx(k,-3,3,*q,zz,zz+.14,'y_panb') for q in((-1.3,-1.22),(1.22,1.3))]
        for x in(-2.0,.4): bx(k,x-.06,x+1.36,1.27,1.30,z+.85,z+1.95,'y_gry'); bx(k,x,x+1.3,1.285,1.31,z+.92,z+1.88,'k_dark'); bx(k,x+.63,x+.67,1.29,1.32,z+.9,z+1.9,'y_gry')
        bx(k,2.0,2.8,1.27,1.31,z+.1,z+2.1,'y_gry')
    bx(k,-3.1,3.1,-1.35,1.35,5.6,5.72,'y_gry'); [bx(k,x-.03,x+.03,-1.33,1.33,5.72,5.77,'y_gry') for x in np.arange(-3.,3.1,.3)]; bx(k,-2.2,-1.2,-.6,.5,5.8,6.6,'y_whi'); bx(k,.9,1.7,-.4,.4,5.8,6.4,'y_whi'); [k.cyl((x,-.05,y),.34,.03,M['y_blk'],14) for x,y in((-1.7,6.6),(1.3,6.4))]; bx(k,-3.,3.,1.3,2.3,2.92,3.0,'y_stl'); [k.rod((x,2.25,.0),(x,2.25,4.05),.03,M['y_stl'],6) for x in(-2.95,0,2.95)]; [k.rod((-3,2.25,z),(3,2.25,z),.02,M['y_stl'],6) for z in(3.5,4.05)]; bx(k,-2.7,-1.9,-1.62,-1.3,.4,1.0,'y_gry'); bx(k,1.2,2.0,-1.62,-1.3,3.2,3.8,'y_gry')
def officestair(k):
    for i in range(13): bx(k,i*.27,i*.27+.3,-.45,.45,.2+i*.215,.24+i*.215,'y_stl')
    for y in(-.47,.47): k.rod((0,y,.2),(3.5,y,3.0),.045,M['y_stl'],6); k.rod((0,y,1.15),(3.5,y,3.95),.02,M['y_stl'],6); [k.rod((i*.875,y,.2+i*.7),(i*.875,y,1.15+i*.7),.016,M['y_stl'],5) for i in range(5)]
HB=3.4                                                                       # 가림막 높이
def hoard(k,W=2.):
    """가림막 한 칸: 골진 흰 강판, 위 초록 띠와 아래 적갈색 띠(2026-12-22 착공식 사진), 뒤쪽 기둥과 버팀대. +y 가 바깥"""
    n=10; w=W/n; P=[]
    for i in range(n): x=-W/2+i*w; P+=[(x,.0),(x+w*.35,.0),(x+w*.45,.028),(x+w*.9,.028)]
    P.append((W/2,.0))
    for a,b,m in((-1.2,.5,'y_hbr'),(.5,HB-.72,'y_hwh'),(HB-.72,HB,'y_hgr')): k.add([(x,y,a) for x,y in P]+[(x,y,b) for x,y in P],[(i+1,i,i+len(P),i+1+len(P)) for i in range(len(P)-1)],m)
    k.cb(-W/2,W/2,-.03,.045,HB-.03,HB+.05,'y_hgr',.005); k.rod((W/2,-.06,-.6),(W/2,-.06,HB),.03,M['y_stl'],8); [k.rod((-W/2,-.045,z),(W/2,-.045,z),.022,M['y_stl'],6) for z in(.5,1.6,HB-.72)]
    k.rod((W/2,-.08,2.5),(W/2,-1.5,-.05),.024,M['y_stl'],6); k.cb(W/2-.25,W/2+.25,-1.7,-1.25,-.2,.22,'y_con',.02)
def slogan(body):
    """가림막 띠의 흰 안전 문구(메시로 굳힌 글자)"""
    n='y_say_'+str(len(body)); 
    if n in bpy.data.meshes: return bpy.data.meshes[n]
    cu=bpy.data.curves.new(n,'FONT'); cu.body=body; cu.font=bpy.data.fonts.load('/usr/share/fonts/truetype/nanum/NanumSquareRoundB.ttf',check_existing=True); cu.size=.52; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.resolution_u=3; o=bpy.data.objects.new(n,cu); bpy.context.scene.collection.objects.link(o); dg=bpy.context.evaluated_depsgraph_get(); dg.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.name=n; me.materials.clear(); me.materials.append(M['y_say']); bpy.data.objects.remove(o); return me
def worker(k,pose=0,vest='y_lime',hat='y_whi'):
    a=(.0,.28,-.18)[pose]; [k.rod((s*.09,0,.82),(s*.11,a*s,.08),.075,M['y_navy'],7) or k.cb(s*.11-.05,s*.11+.05,a*s-.1,a*s+.17,0,.09,'y_blk',.02) for s in(-1,1)]; k.lathe((0,0,.80),[(.15,0),(.18,.1),(.2,.35),(.21,.5),(.12,.60),(.06,.64)],M[vest],10); k.sph((0,.02,1.55),.105,M['y_skin'],7,1.15); k.lathe((0,.02,1.59),[(.165,-.01),(.135,.02),(.13,.08),(.08,.14),(.01,.155)],M[hat],10)
    for s in(-1,1): e=(s*.27,.05+.12*pose,1.06); h=(s*(.24-.06*pose),.24,1.02+.12*pose); k.rod((s*.21,0,1.34),e,.052,M[vest],6); k.rod(e,h,.042,M['y_navy'],6)
def yard():
    """제2연구청사 터(2026-12-22 착공): 평평한 흙바닥, 가림막, 굴착기 두 대, 덤프 한 대, 현장 사무소"""
    import facade as K
    K.mats(); yardmats(); paint('y_hwh','#dfe2e0',.42,.05,.16); paint('y_hgr','#2c7a55',.45,.05,.14); paint('y_hbr','#8a4836',.5,.05,.22); mat('y_say','#eef1ee',.6)
    r=random.Random(12); C=bpy.data.collections.new('SurYard'); bpy.context.scene.collection.children.link(C); cnt=[0]
    def P_(me,x,y,z=None,a=0.,lg=None,mx=None,sc=1.):
        o=bpy.data.objects.new(f'Yard{cnt[0]}',me); cnt[0]+=1; o.matrix_world=Matrix.Translation((x,y,H(x,y) if z is None else z))@Matrix.Rotation(a,4,'Z')@(mx or Matrix())@Matrix.Scale(sc,4); C.objects.link(o)
        if lg: o['lg']=lg
        return o
    me=lambda *k,fn,smooth=True:K.cached(('sl',)+k,fn,smooth,'')
    ay=math.atan2(UY[1],UY[0])                                    # t 축의 방위
    SAY=('안전하지 않으면 작업하지 마세요','현장은 깨끗하게, 작업은 안전하게','내 안전은 내가 먼저 확인합니다'); ns=0
    # 가림막: 바닥의 기울기를 따라 기운다
    n=len(YARD)
    for i in range(n):
        a,b=np.array(YARD[i]),np.array(YARD[(i+1)%n]); L=np.hypot(*(b-a)); u=(b-a)/L; g=math.atan2(u[1],u[0]); s0=9.2 if i==0 else 0.            # 북쪽 정문
        m=max(1,round((L-s0)/2.)); w=(L-s0)/m
        for j in range(m):
            q=a+u*(s0+(j+.5)*w); z=float(yz(*q)); tl=float(yz(*(q+u*.5*w))-yz(*(q-u*.5*w)))/w; P_(me('hoard2',fn=hoard,smooth=False),*q,z,g,mx=Matrix(((w/2.*1.001,0,0,0),(0,1,0,0),(tl*w/2.,0,1,0),(0,0,0,1))))
            if j%11==5 and m-j>3:                                      # 안쪽 면의 문구(착공식 사진에서 안쪽을 본다)
                nrm=np.array((-u[1],u[0])); P_(slogan(SAY[ns%3]),*(q-nrm*.075),z+HB-.37,g+math.pi,mx=Matrix.Rotation(-math.atan(tl),4,'Y').inverted()@Matrix.Rotation(math.pi,4,'Z')@Matrix.Rotation(math.pi/2,4,'X')); ns+=1
    # 정문: 문틀, 접이문
    a,b=np.array(YARD[0]),np.array(YARD[1]); u=(b-a)/np.hypot(*(b-a)); g=math.atan2(u[1],u[0]); q=a+u*4.6; zg=H(*q)
    def gate(k): [k.cb(x-.12,x+.12,-.12,.12,-.4,HB,'y_hwh',.01) for x in(-4.4,4.4)]; [k.rod((x,.02,.12),(x,.02,2.2),.02,M['y_stl'],5) for x in np.arange(-4.2,-1.2,.16)]; [k.rod((-4.3,.02,z),(-1.2,.02,z),.03,M['y_yel'],6) for z in(.15,1.2,2.2)]
    P_(me('gate2',fn=gate),*q,zg,g)
    # 장비
    S=lambda t,v,a,f,*k,z=None: P_(me(*k,fn=f),*Y(t,v),z,ay+a)
    P_(me('ex2',0,fn=lambda k:excavator(k,'y_yel',14,40,-92,-60)),158.6,-50.5,None,.12); P_(me('ex2',1,fn=lambda k:excavator(k,'y_org',-20,46,-86,-66)),136.5,-117.,None,-.45); S(66,16.5,math.pi*.96,lambda k:dump(k,'y_blu',True),'du',0)
    # 사무소와 작은 자재
    for i in range(2): S(151.5,-9.5+i*6.1,-math.pi/2,office,'of')
    S(146.4,-12.6,math.pi*.5,officestair,'ofs',z=H(*Y(146.4,-12.6))-.1)
    def tim(k):
        q=random.Random(5)
        for l in range(7):
            for i in range(9): k.cb(-1.8+q.uniform(-.05,.05),1.8+q.uniform(-.05,.05),-.95+i*.21,-.95+i*.21+.195,.1+l*.13,.1+l*.13+.115,'y_tmb',.008)
        [k.cb(x-.06,x+.06,-1.,1.,-.05,.1,'y_tmb',.01) for x in(-1.2,1.2)]
    def gen(k): k.cb(-1.6,1.6,-.65,.65,.12,1.75,'y_grn',.03); k.cb(-1.55,.2,-.665,.665,.5,1.5,'y_blk',.01); k.rod((1.2,0,1.75),(1.2,0,2.2),.05,M['y_stl'],8); [k.cb(x-.1,x+.1,-.7,.7,0,.14,'y_stl',.01) for x in(-1.2,1.2)]
    def wc(k): k.cb(-.55,.55,-.6,.6,.05,2.3,'y_blu',.03); k.cb(-.4,.4,.6,.62,.2,2.0,'y_whi',.01); k.cb(-.6,.6,-.65,.65,2.3,2.4,'y_whi',.02)
    def barrier(k): exz(k,[(-.3,0),(.3,0),(.22,.25),(.1,.8),(-.1,.8),(-.22,.25)],-.98,.98,'y_con'); [k.cb(-.11,.11,y,y+.3,.55,.7,'y_yel',.01) for y in(-.8,-.1,.5)]
    def cone(k): k.lathe((0,0,0),[(.19,.0),(.19,.03),(.13,.035),(.02,.7),(.001,.71)],M['y_org'],12); k.lathe((0,0,0),[(.092,.28),(.066,.44)],M['y_whi'],12)
    S(141,-13,.3,tim,'tm'); S(140,17.4,.2,gen,'gen'); [S(154.4,6.4+i*1.4,math.pi/2,wc,'wc') for i in range(2)]
    for i in range(6): S(-6.+i*2.1,17.6+i*.62,.27,barrier,'bar')
    for t,v in[(-8,1),(-11,1.6),(-14,2.6),(-17,4),(74,20.6),(80,20.3),(58,20.8)]: S(t,v,r.random()*6,cone,'cone')
    # 바퀴와 궤도 자국
    if 'y_rut' not in M:
        m=mat('y_rut','#5a4732',.9,spec=.2); N,p=nt(m); uv=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); s_,w_=uv.outputs[0],uv.outputs[1]; g_=N.n('ShaderNodeNewGeometry').outputs['Position']; lug=N.math('GREATER_THAN',N.math('FRACT',N.math('ADD',N.math('MULTIPLY',s_,3.6),N.math('MULTIPLY',N.math('ABSOLUTE',w_),.9))),.45); ed=N.math('SUBTRACT',1,N.math('POWER',N.math('ABSOLUTE',w_),3.)); f=N.math('MULTIPLY',ed,N.math('MULTIPLY',N.n('ShaderNodeMapRange',Value=N.noise(g_,.33,4,.6),From_Min=.38,From_Max=.58).outputs[0],N.math('ADD',.30,N.math('MULTIPLY',lug,.35)))); N.t.links.new(f,p.inputs['Alpha']); wt=N.n('ShaderNodeMapRange',Value=N.noise(g_,.21,3),From_Min=.52,From_Max=.66).outputs[0]; N.t.links.new(N.mix(wt,hexc('#5c5143'),hexc('#463a2c')),p.inputs['Base Color'])
    V=[];Q_=[];UV=[]
    for path,off,wd in[(TRACK[0],1.0,.30),(TRACK[0],1.5,.26),(TRACK[1],1.0,.30),(TRACK[1],1.8,.28),(TRACK[2],1.1,.30),(TRACK[2],1.6,.26)]:
        q=[np.array(path[0],float)]
        for a,b in zip(path,path[1:]): a,b=np.array(a,float),np.array(b,float); n_=max(1,int(math.dist(a,b)/.8)); q+=[a+(b-a)*(i+1)/n_ for i in range(n_)]
        q=np.array(q)
        for _ in range(26): q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
        d=np.gradient(q,axis=0); d/=np.hypot(*d.T)[:,None]; nn=np.stack([-d[:,1],d[:,0]],1); sa=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; kx=np.arange(0,sa[-1]+9,8.); wv=np.interp(sa,kx,rng(int(off*10+sa[-1])).normal(0,.35,len(kx)))
        for sd in(-1,1):
            c=q+nn*(sd*off+wv)[:,None]; b0=len(V); P=np.stack([c-nn*wd,c,c+nn*wd],1); Zt=HH(P[...,0],P[...,1])+.035; m3=len(c)
            for i in range(m3): V+=[(*P[i,j],Zt[i,j]) for j in range(3)]
            for i in range(m3-1):
                if max(Zt[i:i+2].max()-Zt[i:i+2].min(),0)>.8: continue
                for j in(0,1): Q_.append((b0+i*3+j,b0+i*3+j+1,b0+i*3+j+4,b0+i*3+j+3)); UV+=[(sa[i],j-1),(sa[i],j),(sa[i+1],j),(sa[i+1],j-1)]
    me_=mesh('YardRut',V,np.array(Q_),np.zeros((0,3),'i4'),[M['y_rut']]); me_.uv_layers.new(name='UVMap').data.foreach_set('uv',np.array(UV,F4).ravel()); o=bpy.data.objects.new('YardRut',me_); o.visible_shadow=False; C.objects.link(o)
    # 일하는 사람
    for i,(t,v) in enumerate(((52,1.5),(62,12.5),(118,-9),(144,2.),(143.4,3.2),(-24,2.4))): S(t,v,r.random()*6.28,lambda k:worker(k,i%3,('y_lime','y_org')[i%4==1],('y_whi','y_yel')[i%5==2]),'wk',i%3,i%4==1,i%5==2)
    log('공사장 물체',cnt[0])
# ================================================================ 수변공원: 운동장, 나무 데크, 태양광 주차장, 쉼터
def quadframe(P):
    """네 꼭짓점 → 가운데, 긴 축 방위, 길이, 폭"""
    P=[np.array(p,float) for p in P]; a,b=(P[0]+P[1])/2,(P[2]+P[3])/2; c,d=(P[1]+P[2])/2,(P[3]+P[0])/2; L1,L2=np.hypot(*(a-b)),np.hypot(*(c-d)); u=(a-b)/L1 if L1>=L2 else (c-d)/L2; return sum(P)/4,math.atan2(u[1],u[0]),max(L1,L2),min(L1,L2)
def urethane(name,col):
    if name in M: return M[name]
    m=mat(name,col,.85,spec=.2); N,p=nt(m); g=N.n('ShaderNodeNewGeometry').outputs['Position']; n=N.noise(g,.09,5,.6); s=N.noise(g,2.2,4,.7); c=N.n('ShaderNodeHueSaturation',Saturation=N.math('ADD',.72,N.math('MULTIPLY',n,.3)),Value=N.math('ADD',.72,N.math('ADD',N.math('MULTIPLY',n,.45),N.math('MULTIPLY',s,.12))),Color=hexc(col)).outputs[0]; N.t.links.new(c,p.inputs['Base Color']); return m
def parkmats():
    urethane('p_red','#96382a'); urethane('p_grn','#3d5a40'); urethane('p_vio','#6a6190'); urethane('p_tur','#5a7a3c'); mat('p_line','#d8d8d2',.7); paint('p_wood','#8a6a4a',.75,dirt=.18); paint('p_post','#5f646a',.45,.5,.12); mat('p_pv','#474a50',.48,spec=.3); paint('p_steel','#b9bec2',.4,.6,.12); mat('p_lamp','#ffe2b0',.4,emit=16)
    if 'p_net' not in M: m=mat('p_net','#4f6a58',.6,metal=.3); N,p=nt(m); o=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']); a=N.math('ADD',o.outputs[0],o.outputs[2]); b=N.math('SUBTRACT',o.outputs[0],o.outputs[2]); w=lambda v:N.math('GREATER_THAN',N.math('FRACT',N.math('MULTIPLY',v,9.)),.86); N.t.links.new(N.math('MAXIMUM',w(a),w(b)),p.inputs['Alpha'])
def fence_mod(k,h=4.):
    k.rod((-1.25,0,-.3),(-1.25,0,h),.04,M['p_post'],7); [k.rod((-1.25,0,z),(1.25,0,z),.022,M['p_post'],6) for z in(.12,h/2,h)]; k.add([(-1.25,0,.1),(1.25,0,.1),(1.25,0,h),(-1.25,0,h)],[(0,1,2,3)],'p_net')
def deckmod(k,W=2.4,rail=True):
    """나무 데크 2 m 한 칸: 널, 장선, 기둥, 난간"""
    q=random.Random(3)
    for i in range(13): x=-1+i*.1539; k.cb(x+.004,x+.149,-W/2,W/2,-.05+q.uniform(-.002,.002),q.uniform(-.002,.002),'p_wood',.004)
    [k.cb(-1,1,y-.05,y+.05,-.22,-.05,'p_wood',.005) for y in(-W/2+.15,0,W/2-.15)]; [k.cyl((0,y,-2.6),.09,2.45,M['p_wood'],8) for y in(-W/2+.2,W/2-.2)]
    if rail:
        for y in(-W/2+.05,W/2-.05): k.cb(-.95,-.86,y-.045,y+.045,-.05,1.08,'p_wood',.006); k.cb(-1,1,y-.06,y+.06,1.08,1.13,'p_wood',.006); [k.rod((-1,y,z),(1,y,z),.007,M['p_steel'],5) for z in(.2,.4,.6,.8,.98)]
def pergola_(k):
    [k.cb(x-.09,x+.09,y-.09,y+.09,-.3,2.6,'p_wood',.01) for x in(-2.2,2.2) for y in(-1.5,1.5)]; [k.cb(-2.7,2.7,y-.06,y+.06,2.6,2.8,'p_wood',.01) for y in(-1.5,1.5)]; [k.cb(x-.035,x+.035,-2.,2.,2.8,2.94,'p_wood',.006) for x in np.arange(-2.5,2.6,.33)]; k.cb(-1.9,1.9,-1.35,-.85,.38,.46,'p_wood',.01); [k.cb(x-.05,x+.05,-1.3,-.9,-.2,.38,'p_steel',.01) for x in(-1.5,0,1.5)]; k.cb(-.8,.8,-.1,.6,.68,.74,'p_wood',.01); k.cb(-.1,.1,.15,.35,-.2,.68,'p_steel',.01)
def lamp_mod(k): k.lathe((0,0,-.2),[(.10,0),(.10,.35),(.055,.4),(.045,4.2),(.001,4.21)],M['p_post'],10); k.cb(-.06,.7,-.07,.07,3.96,4.04,'p_post',.01)
def lamp_led(k): k.b(.2,.66,-.05,.05,3.948,3.958,M['p_lamp'])
DECK=[[(-268,330),(-240,352),(-216,372),(-200,392),(-182,404),(-160,408),(-138,402),(-122,416)],[(-160,408),(-152,396)],[(-352,214),(-372,222),(-388,232)]]
def park():
    import facade as K
    K.mats(); parkmats(); C=bpy.data.collections.new('SurPark'); bpy.context.scene.collection.children.link(C); n=[0]
    def P_(me,x,y,z,a=0.,mx=None,lg=None):
        o=bpy.data.objects.new(f'Park{n[0]}',me); n[0]+=1; o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z')@(mx or Matrix()); C.objects.link(o)
        if lg: o['lg']=lg
        return o
    me=lambda *k,fn,smooth=True:K.cached(('pk',)+k,fn,smooth,'')
    for P,kind,cn in GAME:
        c,a,L,W=quadframe(P); R=Matrix.Rotation(a,3,'Z'); w=lambda x,y:tuple(c+np.array((R@Vector((x,y,0)))[:2])); z=float(np.median([H(*w(x,y)) for x in np.linspace(-L/2,L/2,9) for y in np.linspace(-W/2,W/2,5)]))+.12; k=K.Kit(); base,fld=('p_red','p_grn') if kind=='red' else ('p_vio','p_vio'); bx(k,-L/2,L/2,-W/2,W/2,-1.2,0,base); m_=cn; l=(L-6*(m_+1)*.6)/m_; ww=W*(.62 if W>25 else .74)
        for i in range(m_):
            x0=-L/2+3.6+i*(l+3.6); x1=x0+l; q=lambda a0,a1,b0,b1,zz,mt:k.quad([(a0,b0,zz),(a1,b0,zz),(a1,b1,zz),(a0,b1,zz)],mt); q(x0-1.2,x1+1.2,-ww/2-1.2,ww/2+1.2,.008,fld if cn>1 else 'p_tur')
            for a0,a1,b0,b1 in((x0,x1,-ww/2,-ww/2+.07),(x0,x1,ww/2-.07,ww/2),(x0,x0+.07,-ww/2,ww/2),(x1-.07,x1,-ww/2,ww/2),((x0+x1)/2-.035,(x0+x1)/2+.035,-ww/2,ww/2)): q(a0,a1,b0,b1,.016,'p_line')
            t=np.linspace(0,2*math.pi,37); 
            for e0,cx,r_,t0,t1 in((0,(x0+x1)/2,2.4,0,2*math.pi),(1,x0+.3,5.2,-math.pi/2,math.pi/2),(2,x1-.3,5.2,math.pi/2,1.5*math.pi)):
                t=np.linspace(t0,t1,33); r_=min(r_,ww/2-.6); V=[(cx+rr*math.cos(b),rr*math.sin(b),.017) for b in t for rr in(r_,r_+.07)]; k.add(V,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(32)],'p_line')
            for x,s in((x0-.7,1),(x1+.7,-1)): k.rod((x,0,0),(x,0,3.1),.07,M['p_post'],8); k.rod((x,0,3.),(x+s*1.1,0,3.1),.05,M['p_post'],6); k.cb(x+s*1.1-.03,x+s*1.1+.03,-.9,.9,2.85,3.95,'y_whi' if 'y_whi' in M else 'p_line',.01)
        P_(k.mesh('Court',True,''),*c,z,a)
        for x0,y0,x1,y1 in((-L/2,-W/2,L/2,-W/2),(L/2,-W/2,L/2,W/2),(L/2,W/2,-L/2,W/2),(-L/2,W/2,-L/2,-W/2)):
            d=math.hypot(x1-x0,y1-y0); m_=max(1,round(d/2.5)); b=math.atan2(y1-y0,x1-x0)
            for i in range(m_):
                if y0==y1==W/2 and i in(m_//2,): continue
                t=(i+.5)/m_; P_(me('fence',fn=fence_mod),*w(x0+(x1-x0)*t,y0+(y1-y0)*t),z,a+b,Matrix.Diagonal((d/m_/2.5,1,1,1)))
    for p in DECK:
        Q_=[np.array(p[0],float)]
        for a,b in zip(p,p[1:]): a,b=np.array(a,float),np.array(b,float); k=max(1,round(math.dist(a,b)/2)); Q_+=[a+(b-a)*(i+1)/k for i in range(k)]
        Q_=np.array(Q_); z=np.array([H(*q) for q in Q_]); z=np.maximum(z+.45,SEA+1.0); k=np.ones(7)/7; z=np.convolve(np.pad(z,3,'edge'),k,'valid'); z=np.maximum(z,[H(*q)+.25 for q in Q_])
        for i in range(len(Q_)-1): d=Q_[i+1]-Q_[i]; l=math.hypot(*d); P_(me('deck',fn=deckmod),*((Q_[i]+Q_[i+1])/2),(z[i]+z[i+1])/2,math.atan2(d[1],d[0]),Matrix.Rotation(-math.atan2(z[i+1]-z[i],l),4,'Y')@Matrix.Diagonal((l/2*1.01,1,1,1)))
        for q in(Q_[-1],): d=Q_[-1]-Q_[-2]; a=math.atan2(d[1],d[0]); u=d/math.hypot(*d); P_(me('deckend',fn=lambda k:deckmod(k,5.)),*(q+u*1.),z[-1],a); P_(me('deckend',fn=lambda k:deckmod(k,5.)),*(q+u*3.),z[-1],a)
    # 강변 태양광 주차장: 묶음마다 지붕 세 줄. 두 줄은 붙고 한 줄은 찻길 건너 떨어진다. 바닥은 땅에 칠한다(PAVE)
    for P in SOLAR:
        c,a,L,W=quadframe(P); R=Matrix.Rotation(a,3,'Z'); z=H(*c)
        def sol(k):
            for y0,y1 in((W/2-6.,W/2),(W/2-12.2,W/2-6.2),(-W/2,-W/2+5.8)):
                y=(y0+y1)/2; w_=y1-y0; nx=int(L/1.05); zz=lambda yy:3.35+(yy-y)*.10
                for i in range(nx):
                    x=-L/2+(i+.5)*L/nx
                    for j in range(5): b0,b1=y0+(j+.05)*w_/5,y0+(j+.95)*w_/5; k.add([(x-.485,b0,zz(b0)),(x+.485,b0,zz(b0)),(x+.485,b1,zz(b1)),(x-.485,b1,zz(b1))],[(0,1,2,3)],'p_pv')
                k.add([(-L/2,y0,zz(y0)-.05),(L/2,y0,zz(y0)-.05),(L/2,y1,zz(y1)-.05),(-L/2,y1,zz(y1)-.05)],[(0,1,2,3)],'p_steel')      # 패널 사이로 보이는 받침
                for x in np.linspace(-L/2+1.2,L/2-1.2,max(2,int(L/7.4))): k.cb(x-.1,x+.1,y-.1,y+.1,-.3,3.2,'p_steel',.01); k.cb(x-.08,x+.08,y0+.2,y1-.2,3.02,3.18,'p_steel',.01)
                [k.cb(-L/2,L/2,yy-.05,yy+.05,zz(yy)-.18,zz(yy)-.06,'p_steel',.01) for yy in(y0+.3,y,y1-.3)]
        k=K.Kit(); sol(k); P_(k.mesh('Solar',False,''),*c,z,a)
    for x,y,a in((-206,150,.9),(-176,186,.9),(-300,60,.9),(-330,8,1.),(-222,318,.6),(-395,-110,1.)):
        if D.near('road',x,y,3): continue
        P_(me('perg',fn=pergola_),x,y,H(x,y),a)
    log('수변공원 물체',n[0])
# ================================================================ 단지 남쪽: 잔디 운동장과 흙 테니스장. 강변 태양광 주차장의 차
def turfmat():
    if 'f_turf' in M: return M['f_turf']
    m=mat('f_turf','#587d31',.92,spec=.15); N,p=nt(m); g=N.n('ShaderNodeNewGeometry').outputs['Position']; c0,a,_,_=quadframe(TURF); q=N.n('ShaderNodeVectorRotate',{'rotation_type':'Z_AXIS'},Vector=N.n('ShaderNodeVectorMath',{'operation':'SUBTRACT'},i0=g,i1=(*c0,0)).outputs[0],Angle=-a).outputs[0]; s=N.n('ShaderNodeSeparateXYZ',i0=q); x=s.outputs[0]; y=s.outputs[1]
    n=N.noise(g,.06,5,.6); n2=N.noise(g,.55,5,.65); n3=N.noise(g,9.,3,.7); st_=N.math('GREATER_THAN',N.math('FRACT',N.math('MULTIPLY',x,1/9.)),.5)      # 깎은 결
    c=N.mix(N.n('ShaderNodeMapRange',Value=n,From_Min=.32,From_Max=.68).outputs[0],hexc('#3d5a27'),hexc('#546c31')); c=N.mix(N.math('MULTIPLY',N.n('ShaderNodeMapRange',Value=n2,From_Min=.56,From_Max=.78).outputs[0],.55),c,hexc('#6c7040'))
    e=lambda cx,rx,ry:N.math('SUBTRACT',1.15,N.n('ShaderNodeVectorMath',{'operation':'LENGTH'},i0=N.n('ShaderNodeCombineXYZ',i0=N.math('DIVIDE',N.math('SUBTRACT',x,cx),rx),i1=N.math('DIVIDE',y,ry)).outputs[0]).outputs['Value']); wear=N.math('MAXIMUM',N.math('MAXIMUM',e(26.,5.,7.),e(-26.,5.,7.)),N.math('MULTIPLY',e(0.,5.,5.),.6))      # 골대 앞과 가운데는 닳았다
    wear=N.n('ShaderNodeClamp',Value=N.math('MULTIPLY',N.math('ADD',wear,N.math('MULTIPLY',N.math('SUBTRACT',n2,.5),1.6)),.9),Max=.62).outputs[0]; c=N.mix(wear,c,hexc('#80744e')); v=N.math('ADD',.74,N.math('ADD',N.math('MULTIPLY',st_,.07),N.math('MULTIPLY',n3,.42))); c=N.n('ShaderNodeHueSaturation',Saturation=.95,Value=v,Color=c).outputs[0]; N.t.links.new(c,p.inputs['Base Color']); b=N.n('ShaderNodeBump',Strength=.5,Distance=.05,Height=n3); N.t.links.new(b.outputs[0],p.inputs['Normal']); return m
def claymat():
    if 'f_clay' in M: return M['f_clay']
    m=mat('f_clay','#c98a55',.95,spec=.12); N,p=nt(m); g=N.n('ShaderNodeNewGeometry').outputs['Position']; c0,a,_,_=quadframe(CLAY); q=N.n('ShaderNodeVectorRotate',{'rotation_type':'Z_AXIS'},Vector=N.n('ShaderNodeVectorMath',{'operation':'SUBTRACT'},i0=g,i1=(*c0,0)).outputs[0],Angle=-a).outputs[0]; x=N.n('ShaderNodeSeparateXYZ',i0=q).outputs[0]
    n=N.noise(g,.16,5,.6); n2=N.noise(g,1.3,5,.65); br=N.noise(N.n('ShaderNodeVectorMath',{'operation':'MULTIPLY'},i0=q,i1=(.12,5.,1.)).outputs[0],1.,3,.6); c=N.mix(N.math('GREATER_THAN',x,0.),hexc('#a97a4a'),hexc('#9f6c4c')); c=N.mix(N.n('ShaderNodeMapRange',Value=n,From_Min=.42,From_Max=.72,To_Max=.6).outputs[0],c,hexc('#b4946c')); c=N.n('ShaderNodeHueSaturation',Saturation=.70,Value=N.math('ADD',.66,N.math('ADD',N.math('MULTIPLY',n2,.28),N.math('MULTIPLY',br,.26))),Color=c).outputs[0]; N.t.links.new(c,p.inputs['Base Color']); return m
def tilted(x,y,a,z=None,d=2.):
    """땅의 기울기를 따라 놓는 행렬"""
    n=Vector(((H(x-d,y)-H(x+d,y))/(2*d),(H(x,y-d)-H(x,y+d))/(2*d),1)).normalized(); f=Vector((math.cos(a),math.sin(a),0)); f=(f-n*f.dot(n)).normalized(); l=n.cross(f); return Matrix.Translation((x,y,H(x,y) if z is None else z))@Matrix((f,l,n)).transposed().to_4x4()
def clearplants(P,d=1.5):
    """단지 조경(land.py)의 나무·화초·시설 가운데 이 자리에 걸리는 것을 뺀다"""
    import land as Ld
    c=bpy.data.collections.get('T_land'); n=0
    if not c: return
    Q=grown(P,d); O_=[o for o in c.objects if o.type=='MESH']; L=np.array([tuple(o.matrix_world.translation)[:2] for o in O_],float).reshape(-1,2); near=np.nonzero((np.abs(L-np.mean(Q,0))<60).all(1))[0]
    for i in near:
        o=O_[i]; b=o.bound_box; sz=max(b[6][j]-b[0][j] for j in(0,1)); up=b[6][2]-b[0][2]
        if(o.get('k')=='tree' or (sz<9 and up>.12)) and Ld.pip(L[i:i+1,0],L[i:i+1,1],Q)[0]: bpy.data.objects.remove(o); n+=1
    log('운동장 자리에서 뺀 단지 조경',n)
def field():
    """단지 남쪽 모서리: 축구장 크기의 잔디 운동장과 흙 테니스장 두 면(2025년 9월 사진, 위성사진). 바닥은 fz() 한 평면"""
    import facade as K,land as Ld
    K.mats(); yardmats(); parkmats(); turfmat(); claymat(); mat('f_line','#e6e8e2',.8); mat('f_curb','#b9b4a8',.9)
    if 'f_net' not in M: m=mat('f_net','#35784c',.6); N,p=nt(m); o=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']); a=N.math('ADD',o.outputs[0],o.outputs[2]); b=N.math('SUBTRACT',o.outputs[0],o.outputs[2]); w=lambda v:N.math('GREATER_THAN',N.math('FRACT',N.math('MULTIPLY',v,9.)),.87); N.t.links.new(N.math('MAXIMUM',w(a),w(b)),p.inputs['Alpha'])
    paint('f_post','#3f7f56',.5,dirt=.12); C=bpy.data.collections.new('SurField'); bpy.context.scene.collection.children.link(C); clearplants(FLD); cnt=[0]
    def P_(me,x,y,z,a=0.,mx=None): o=bpy.data.objects.new(f'Field{cnt[0]}',me); cnt[0]+=1; o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z')@(mx or Matrix()); C.objects.link(o); return o
    me=lambda *k,fn,smooth=True:K.cached(('fd',)+k,fn,smooth,''); F=lambda x,y,dz=0.:(float(x),float(y),float(fz(x,y))+dz); B=MB(); ccw=lambda P:P if sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P)))>0 else P[::-1]
    for P,m,dz in((TURF,'f_turf',.05),(CLAY,'f_clay',.045)): q=ccw(P); B.add([F(*p,dz) for p in q],[tuple(range(len(q)))],M[m])
    # 둘레의 풀 턱: 단지 안 잔디(높이 0)와 만나는 쪽은 비탈로 내려가고, 나머지는 땅에 묻힌다
    x0,y0=np.min(FLD,0)-5; x1,y1=np.max(FLD,0)+5; X,Y_=np.meshgrid(np.arange(x0,x1,.8),np.arange(y0,y1,.8)); g=G(x0,max(X.shape),.8,y0); d=np.where(g.fill([FLD]),0,g.dist([loop(FLD)],9))[:X.shape[0],:X.shape[1]]; ins=np.zeros(X.shape,bool); s_,t_=[(X-O[0])*W[0]+(Y_-O[1])*W[1] for W in(U,V)]; ins=(s_<180.6)&(t_>-48.6); z0=np.where(ins,-.10,HH(X,Y_)-.05); wob=nz(X.shape,6,5,2)*.05; k=sm(d,.1,3.4); Z_=(fz(X,Y_)+.02+wob*sm(d,.2,1.))*(1-k)+z0*k; ok=(d<3.8); tf=g.fill([TURF,CLAY])[:X.shape[0],:X.shape[1]]; Z_=np.where(tf,Z_-.12,Z_); f=ok[:-1,:-1]&ok[1:,:-1]&ok[:-1,1:]&ok[1:,1:]; j,i=np.nonzero(f); n=X.shape[1]
    link('FieldBank',mesh('FieldBank',np.stack([X,Y_,Z_],-1).reshape(-1,3),np.stack([j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i],1),np.zeros((0,3),'i4'),[M['l_lawn'] if 'l_lawn' in M else M['f_turf']]))
    def frame(P): c,a,L,W=quadframe(P); R=Matrix.Rotation(a,3,'Z'); return c,a,L,W,(lambda x,y:tuple(np.array(c)+np.array((R@Vector((x,y,0)))[:2])))
    def quad(w,a0,a1,b0,b1,dz=.075): B.add([F(*w(a,b),dz) for a,b in((a0,b0),(a1,b0),(a1,b1),(a0,b1))],[(0,1,2,3)],M['f_line'])
    def rect(w,a0,a1,b0,b1,t=.1): quad(w,a0,a1,b0,b0+t); quad(w,a0,a1,b1-t,b1); quad(w,a0,a0+t,b0,b1); quad(w,a1-t,a1,b0,b1)
    # 축구장
    c,a,L,W,w=frame(TURF); hl,hw=L/2-3.2,W/2-3.; rect(w,-hl,hl,-hw,hw,.12); quad(w,-.06,.06,-hw,hw); ring=[(6.*math.cos(t),6.*math.sin(t),t) for t in np.linspace(0,2*math.pi,49)]; B.add([F(*w(r*math.cos(t),r*math.sin(t)),.075) for _,_,t in ring for r in(5.94,6.06)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(48)],M['f_line'])
    for s in(-1,1): rect(w,*sorted((s*hl,s*(hl-9.5))),-11,11,.12); rect(w,*sorted((s*hl,s*(hl-3.6))),-5,5,.12)
    def goal(k): [k.rod((0,y,-.2),(0,y,2.2),.06,M['p_line'],10) for y in(-3,3)]; k.rod((0,-3,2.2),(0,3,2.2),.06,M['p_line'],10); [(k.rod((0,y,2.2),(-.9,y,2.1),.03,M['p_line'],6),k.rod((-.9,y,2.1),(-1.9,y,0),.03,M['p_line'],6),k.rod((0,y,.03),(-1.9,y,.03),.03,M['p_line'],6)) for y in(-3,3)]; k.rod((-1.9,-3,.03),(-1.9,3,.03),.03,M['p_line'],6); k.add([(0,-3,2.2),(0,3,2.2),(-.9,3,2.1),(-.9,-3,2.1),(-1.9,3,0),(-1.9,-3,0)],[(0,1,2,3),(3,2,4,5)],'g_net'); [k.add([(0,y,2.2),(-.9,y,2.1),(-1.9,y,0),(0,y,0)],[(0,1,2,3)],'g_net') for y in(-3,3)]
    if 'g_net' not in M: m=mat('g_net','#e4e6e4',.6); N,p=nt(m); o=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']); q=lambda v:N.math('GREATER_THAN',N.math('FRACT',N.math('MULTIPLY',v,8.)),.86); N.t.links.new(N.math('MAXIMUM',q(o.outputs[1]),N.math('MAXIMUM',q(o.outputs[2]),q(o.outputs[0]))),p.inputs['Alpha'])
    for s in(-1,1): x,y=w(s*hl,0); P_(me('goal',fn=goal),x,y,float(fz(x,y))+.05,a+(math.pi if s<0 else 0)+0.)
    # 테니스장 두 면
    c,a2,L2,W2,w2=frame(CLAY)
    def tnet(k): [k.rod((0,y,-.1),(0,y,1.07),.05,M['f_post'],8) for y in(-6.4,6.4)]; k.add([(0,-6.4,.05),(0,6.4,.05),(0,6.4,1.0),(0,-6.4,1.0)],[(0,1,2,3)],'f_net'); k.cb(-.03,.03,-6.4,6.4,.96,1.04,'f_line',.005)
    for s in(-1,1):
        q=lambda x,y,s=s:w2(x+s*L2/4,y); A_,b=11.885,min(5.485,W2/2-1.6); rect(q,-A_,A_,-b,b,.06); [quad(q,-A_,A_,y-.03,y+.03) for y in(-b*.75,b*.75)]; [quad(q,x-.03,x+.03,-b*.75,b*.75) for x in(-6.4,6.4)]; quad(q,-6.4,6.4,-.03,.03); x,y=q(0,0); P_(me('tnet',fn=tnet),x,y,float(fz(x,y))+.045,a2)
    B.obj('FieldGround',coll=C)
    # 초록 그물 울타리: 바닥의 기울기를 따라간다
    def fm(k,h): k.rod((-1.25,0,-.6),(-1.25,0,h),.045,M['f_post'],8); [k.rod((-1.25,0,z),(1.25,0,z),.024,M['f_post'],6) for z in(.1,h/2,h)]; k.add([(-1.25,0,.1),(1.25,0,.1),(1.25,0,h),(-1.25,0,h)],[(0,1,2,3)],'f_net')
    def fence(p,q,h,gap=()):
        p,q=np.array(p,float),np.array(q,float); d=math.dist(p,q); m_=max(1,round(d/2.5)); b=math.atan2(q[1]-p[1],q[0]-p[0])
        for i in range(m_):
            if i in gap: continue
            u,v=p+(q-p)*i/m_,p+(q-p)*(i+1)/m_; e=(u+v)/2; tl=float(fz(*v)-fz(*u))/2.5; P_(me('fence',h,fn=lambda k:fm(k,h)),*e,float(fz(*e))+.03,b,Matrix(((d/m_/2.5,0,0,0),(0,1,0,0),(tl,0,1,0),(0,0,0,1))))
    T_,C_=ccw(TURF),ccw(CLAY); T0=[np.array(p) for p in TURF]; K0=[np.array(p) for p in CLAY]; fence(T0[0],T0[1],4.,(1,2)); fence(T0[2],T0[3],4.); fence(T0[3],T0[0],4.); fence(T0[1],T0[2],4.,(12,)); fence(K0[0],K0[1],4.); fence(K0[1],K0[2],4.); fence(K0[2],K0[3],4.); fence(K0[3],K0[0],4.,(8,18)); fence((K0[1]+K0[2])/2,(K0[3]+K0[0])/2,4.,(3,))
    # 조명탑 네 개
    def mast(k): k.lathe((0,0,-.4),[(.26,0),(.26,.5),(.15,.56),(.085,13.4),(.001,13.42)],M['p_steel'],14); [k.cb(-.05,.05,-1.5,1.5,z-.05,z+.05,'p_steel',.01) for z in(12.3,13.2)]; [(k.cb(.06,.30,y-.27,y+.27,z-.26,z+.26,'y_blk',.03),k.cb(.29,.315,y-.23,y+.23,z-.22,z+.22,'f_line',.004)) for y in(-1.15,0,1.15) for z in(12.3,13.2)]
    for p,q,sg in((T0[1],T0[2],-1),(T0[0],T0[3],1)):
        u=(q-p)/np.hypot(*(q-p)); nn=np.array((-u[1],u[0]))*-sg; nn=nn if (np.mean(T0,0)-p)@nn<0 else -nn
        for f_ in(.24,.76): e=p+(q-p)*f_+nn*.9; P_(me('mast',fn=mast),*e,float(fz(*e)),math.atan2(-nn[1],-nn[0]))
    # 울타리 밖의 소나무 줄
    Ld.plantmats(); r=random.Random(9); dr=hs()['near_dr'].astype(F4); nt_=0
    for p,q,f0,f1,n_,off in((K0[2],K0[3],.0,.95,5,3.6),(K0[2],K0[1],.02,.16,3,3.8),(K0[2],K0[1],.34,.62,5,3.8),(T0[3],T0[2],.0,.42,5,3.8)):
        u=(q-p)/np.hypot(*(q-p)); nn=np.array((-u[1],u[0])); nn=nn if (np.mean(FLD,0)-p)@nn<0 else -nn
        for i in range(n_):
            e=p+(q-p)*(f0+(f1-f0)*(i+.5)/n_)+nn*(off+r.uniform(-.6,1.1))+u*r.uniform(-.5,.5)
            if NEAR.samp(dr,*e)<4.5: continue
            sc=r.uniform(.72,.98); P_(Ld.tree('pine',r.randrange(3)),*e,H(*e)-.08,r.random()*6.28,Matrix.Scale(sc,4)); nt_+=1
    log('남쪽 운동장 물체',cnt[0],'소나무',nt_)
def lots():
    """강변 태양광 주차장의 차, 산자락 비탈의 낮은 옹벽. 법제연구원 옆 임시 주차장의 차는 sur_road.lotcars 가 세운다"""
    import facade as K,life; from life import PAINT
    K.mats(); parkmats(); r=random.Random(77); n=[0]; KD=['ksedan']*5+['ksuv']*5+['kev']*3+['kmini']*2; CL=['white']*7+['pearl']*2+['black']*4+['dark']*3+['gray']*3+['silver']*2+['navy','blue','red']
    V_=life._veh()
    def far(kd,x,y,a,cl): d=V_.make(kd,r.randrange(3)); c,m=PAINT[cl]; o=K.put(d.body,tilted(x,y,a),'sland',0,'car',1.,lg='parked'); o.color=(*c,0.); o['metal']=m; o['dirt']=.3; n[0]+=1
    # 태양광 지붕 밑
    for P in SOLAR:
        c,a,L,W=quadframe(P); R=Matrix.Rotation(a,3,'Z')
        for y,s in((W/2-3.,1),(W/2-9.2,-1),(-W/2+2.9,1)):
            for i in range(int(L/2.6)):
                if r.random()<.45: continue
                v=R@Vector((-L/2+1.6+i*2.6,y+r.uniform(-.3,.3),0)); far(r.choice(KD),c[0]+v.x,c[1]+v.y,a+s*math.pi/2,r.choice(CL))
    # 5로 남쪽 끝의 비탈을 받치는 낮은 옹벽
    B=MB(); m=paint('p_wall','#8c897f',.9,dirt=.45)
    for p,q in(((177.4,-226.),(178.2,-240.5)),((176.6,-265.),(176.2,-277.)),((196.,-150.),(188.5,-170.))):
        p,q=np.array(p),np.array(q); u=(q-p)/math.dist(p,q); nn=np.array((-u[1],u[0])); nn=nn if nn[0]>0 else -nn; k=max(1,round(math.dist(p,q)/2.4))
        for i in range(k): e=p+(q-p)*(i+.5)/k; l=math.dist(p,q)/k; z1=H(*(e+nn*1.3))+.22; z0=H(*(e-nn*1.6))-.8; B.box((*e,(z0+z1)/2),(l-.02,.38,z1-z0),m,math.atan2(u[1],u[0])); B.box((*e,z1+.04),(l-.02,.46,.09),m,math.atan2(u[1],u[0]))
    B.obj('SlopeWalls'); log('태양광 주차장 차',n[0])
# ================================================================ 산책로: 지도의 보행로를 땅에 붙여 깐다. 금강의 둥근 보행교
def pathmat(name,cols,kind):
    if name in M: return M[name]
    m=mat(name,cols[0],.85,spec=.25); N,p=nt(m); uv=N.n('ShaderNodeUVMap').outputs[0]; g=N.n('ShaderNodeNewGeometry').outputs['Position']; n=N.noise(g,.35,5,.6); n2=N.noise(g,6.,3,.7); n3=N.noise(g,.05,3); s=N.n('ShaderNodeSeparateXYZ',i0=uv); e=N.math('ABSOLUTE',s.outputs[1]); c=N.mix(N.n('ShaderNodeClamp',Value=N.math('ADD',N.math('MULTIPLY',N.math('SUBTRACT',n,.5),1.6),.5)).outputs[0],hexc(cols[0]),hexc(cols[1]))
    if kind=='block': b=N.n('ShaderNodeTexBrick',{'offset':.5},Vector=N.n('ShaderNodeVectorMath',{'operation':'MULTIPLY'},i0=uv,i1=(1.,1.,1.)).outputs[0],Color1=(1.08,1.06,1.03,1),Color2=(.84,.84,.86,1),Mortar=(.5,.48,.45,1),Scale=1.,Mortar_Size=.006,Brick_Width=.4,Row_Height=.2); c=N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=.9,i6=c,i7=b.outputs[0]).outputs[2]
    if kind=='line': w=N.n('ShaderNodeMath',{'operation':'COMPARE'},i0=s.outputs[1],i1=.25,i2=.045).outputs[0]; dash=N.math('LESS_THAN',N.math('FRACT',N.math('MULTIPLY',s.outputs[0],.25)),.55); c=N.mix(N.math('MULTIPLY',N.math('MULTIPLY',w,dash),N.math('GREATER_THAN',n2,.36)),c,(.62,.61,.57,1))
    v=N.math('ADD',.78,N.math('ADD',N.math('MULTIPLY',n2,.22),N.math('MULTIPLY',n3,.24))); c=N.n('ShaderNodeHueSaturation',Value=v,Color=c).outputs[0]; ed=N.n('ShaderNodeMapRange',Value=N.math('ADD',e,N.math('MULTIPLY',N.math('SUBTRACT',n,.5),.55)),From_Min=.93,From_Max=1.10).outputs[0]; c=N.mix(N.math('MULTIPLY',ed,.75),c,(.12,.105,.06,1)); N.t.links.new(c,p.inputs['Base Color']); return m
def pathmats():
    import facade as K; K.mats(); yardmats(); parkmats(); return pathmat('t_perm',('#a39a88','#8d8576'),'plain'),pathmat('t_blk',('#a7a29a','#918d88'),'block'),pathmat('t_bike',('#7f6a5c','#8d7768'),'line'),pathmat('t_soil',('#8a7657','#9b8765'),'plain')
def paths():
    P_G,P_B,P_L,P_S=pathmats(); Z=hs(); rm=roadmask(); ap=NEAR.of(MID.fill([CAMP]).astype(F4),-2400.,4.); zr=MID.fill([[tuple(ll(q['lon'],q['lat'])) for q in e['geometry'] if q] for e in area.J('wide_poi.json')['elements'] if e.get('geometry') and e.get('tags',{}).get('landuse')=='residential']).astype(F4)
    V=[];Q_=[];UV=[];MI=[]; mats=[P_G,P_B,P_L,P_S]; ln=0
    for w in D.ROADS:
        if w['cls'] not in FOOT or w['bridge'] or w['id'] in SH.WAYS: continue      # 언덕의 길은 sur_hill 이 만든다
        p=np.array(w['p'],float); q=[p[0]]; r=float(np.hypot(*p.mean(0))); st_=1.6 if r<700 else 3.2 if r<1600 else 6.
        for a,b in zip(p,p[1:]): k=max(1,int(math.ceil(math.dist(a,b)/st_))); q+=[a+(b-a)*(i+1)/k for i in range(k)]
        q=np.array(q); L_=len(q)
        if L_<3: continue
        cl=np.hypot(*(q[0]-q[-1]))<.5
        for _ in range(5 if r<1600 else 2):
            if cl: q=(np.roll(q[:-1],1,0)+2*q[:-1]+np.roll(q[:-1],-1,0))/4; q=np.r_[q,q[:1]]
            else: q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
        d=np.gradient(q,axis=0); d[[0,-1]]=(q[1]-q[-2],)*2 if cl else (q[1]-q[0],q[-1]-q[-2]); d/=np.maximum(np.hypot(*d.T),1e-6)[:,None]; n=np.stack([-d[:,1],d[:,0]],1); x,y=q[:,0],q[:,1]; ok=np.maximum(np.abs(x),np.abs(y))<2300
        i,j=np.clip(((x+2400)/2).astype(int),0,2399),np.clip(((y+2400)/2).astype(int),0,2399); ok&=(MID.samp(Z['mid_dr'].astype(F4),x,y)>1.2)&(MID.samp(Z['mid_dc'].astype(F4),x,y)>1.)&(MID.samp(zr,x,y)<.5)&(D.mask('site')[j,i]==0)&(MID.samp(Z['mid_db'].astype(F4),x,y)>.8)
        if rm is not None: ok&=(rm[j,i]<130)
        wd={'pedestrian':3.0,'cycleway':3.}.get(w['cls'],2.2)/2; zc=HH(x,y); s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; river_=zc.mean()<-6; mi=3 if zc.mean()>24 else (2 if river_ and s[-1]>260 else 0) if river_ else (0 if cl or s[-1]<60 else 1); wd=wd*1.35 if mi==2 else wd
        off=[-wd-.12,-wd,-wd*.35,wd*.35,wd,wd+.12]; X_=x[:,None]+n[:,:1]*off; Y_=y[:,None]+n[:,1:]*off; H_=HH(X_,Y_); O_=np.array(off,F4); sl=(H_[:,4]-H_[:,1])/(2*wd); sl=np.convolve(np.pad(sl,3,'edge'),np.ones(7)/7,'valid'); top=(H_[:,1:5]-sl[:,None]*O_[1:5]).max(1)+.035; top=np.maximum(np.convolve(np.pad(top,2,'edge'),np.ones(5)/5,'valid'),top-.02); Zt=top[:,None]+sl[:,None]*O_; Zt[:,[0,5]]=np.minimum(H_[:,[0,5]],Zt[:,[0,5]])-.10; b0=len(V); V+=np.stack([X_,Y_,Zt],-1).reshape(-1,3).tolist(); uu=[-wd-.12,-wd,-wd*.35,wd*.35,wd,wd+.12] if mi==1 else [-1.02,-1.,-.35,.35,1.,1.02]
        for a in np.nonzero(ok[:-1]&ok[1:])[0]:
            for c in range(5): Q_.append((b0+a*6+c,b0+a*6+c+1,b0+a*6+c+7,b0+a*6+c+6)); UV+=[(s[a],uu[c]),(s[a],uu[c+1]),(s[a+1],uu[c+1]),(s[a+1],uu[c])]; MI.append(mi)
        ln+=s[-1]
    Q_=np.array(Q_)[:,::-1]; UV=np.array(UV,F4).reshape(-1,4,2)[:,::-1].reshape(-1,2); me=mesh('Paths',V,Q_,np.zeros((0,3),'i4'),mats,mi=MI); me.uv_layers.new(name='UVMap').data.foreach_set('uv',UV.ravel()); link('Paths',me); log('산책로',round(ln),'m, 면',len(Q_))
def ringbridge():
    """금강의 둥근 보행교: 두 층, 둘레 약 1.45 km"""
    ps=[np.array(w['p'],float) for w in D.ROADS if w['bridge'] and w['cls']=='pedestrian' and len(w['p'])>20]
    if not ps: return
    a=np.concatenate(ps); A=np.c_[2*a,np.ones(len(a))]; c=np.linalg.lstsq(A,(a**2).sum(1),rcond=None)[0]; cx,cy=c[0],c[1]; R=math.sqrt(c[2]+cx*cx+cy*cy); log('보행교',round(cx),round(cy),round(R))
    pathmats(); k=MB(); wh,gr,wd=paint('p_white','#d4d7d8',.45,.1,.10),M['p_steel'],M['p_wood']; n=300; ang=np.arange(n)/n*2*math.pi; sec=[(-6.2,0,-7.6,wd),(6.2,0,0,wd)]; z0=-4.6
    def band(prof,m):
        """(반지름 방향, 높이) 단면을 둘레로 돌린다"""
        v=[(cx+(R+r)*math.cos(t),cy+(R+r)*math.sin(t),z0+z+.9*math.sin(t*2+.6)) for t in ang for r,z in prof]; m_=len(prof); k.add(v,[(i*m_+j,((i+1)%n)*m_+j,((i+1)%n)*m_+(j+1)%m_,i*m_+(j+1)%m_) for i in range(n) for j in range(m_)],m)
    band([(-6.3,0),(6.3,0),(6.3,-.35),(3.2,-1.5),(-3.2,-1.5),(-6.3,-.35)],wh); band([(-6.0,.03),(6.0,.03),(6.0,-.02),(-6.0,-.02)],wd); band([(-3.6,-5.2),(3.6,-5.2),(3.6,-5.5),(1.6,-6.1),(-1.6,-6.1),(-3.6,-5.5)],wh); band([(-3.4,-5.17),(3.4,-5.17),(3.4,-5.22),(-3.4,-5.22)],M['t_bike'])
    for r in(-6.25,6.25): [band([(r-w,z),(r+w,z),(r+w,z+h),(r-w,z+h)],gr) for z,h,w in((1.15,.07,.05),(.85,.02,.012),(.6,.02,.012),(.35,.02,.012))]
    for r in(-3.5,3.5): [band([(r-w,z),(r+w,z),(r+w,z+h),(r-w,z+h)],gr) for z,h,w in((-4.05,.07,.05),(-4.4,.02,.012),(-4.8,.02,.012))]
    for i in range(n):
        t=ang[i]; e=Vector((math.cos(t),math.sin(t),0)); zz=z0+.9*math.sin(t*2+.6); c0=Vector((cx,cy,zz))+e*R
        for r in(-6.25,6.25): k.rod(c0+e*r+Vector((0,0,0)),c0+e*r+Vector((0,0,1.2)),.03,gr,5)
        if i%10==0:
            for s in(-1,1): k.rod(c0+e*s*4.6+Vector((0,0,-1.2)),c0+e*s*1.4+Vector((0,0,-6.2)),.32,wh,10); k.rod(c0+e*s*1.4+Vector((0,0,-6.0)),c0+e*s*1.0+Vector((0,0,-21.)),.62,wh,12)
            k.box(tuple(c0+Vector((0,0,-6.3))),(4.4,1.3,.9),wh,t); k.cyl(tuple(c0+Vector((0,0,-24.)))[:2]+(-24.5,),2.6,5.4,M['y_con'] if 'y_con' in M else gr,16)
    k.obj('RingBridge',smooth=True); b=MB(); [b.box((cx+(R+5.6)*math.cos(t),cy+(R+5.6)*math.sin(t),z0+.9*math.sin(t*2+.6)+.9),(.12,.5,.10),M['p_lamp'],t) for t in ang[::3]]; b.obj('RingLamps')['lg']='city'
# ================================================================ 빈 땅의 풀 무더기(가까운 곳만 형태로)
def g_weed(R,h,n,rs,seg=3,w=.012,lean=.35,bend=.9,stalk=0.):
    import land as Ld
    r=R*np.sqrt(rs.rand(n)); r=r*(.55+.45*rs.rand(n)); b=rs.rand(n)*6.283; nc=max(3,n//22); cc=np.stack([R*.8*np.sqrt(rs.rand(nc))*np.cos(q:=rs.rand(nc)*6.283),R*.8*np.sqrt(rs.rand(nc))*np.sin(q)],1); I=rs.randint(0,nc,n); P=np.c_[cc[I]+rs.normal(0,.09,(n,2)),np.zeros(n)-.02]; H_=h*rs.uniform(.6,1.15,nc)[I]*rs.uniform(.55,1.1,n); v,f,g=Ld.blades(P,rs.rand(n)*6.283,H_,np.full(n,w),rs,seg,lean,bend,.15); return v,f
def weedmat(name,c0,c1,c2):
    if name in M: return M[name]
    m=mat(name,c1,.8,spec=.25); T=m.node_tree; N=NT(T); p=T.nodes['Principled BSDF']; o=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']).outputs[2]; r=N.n('ShaderNodeObjectInfo').outputs['Random']; g=N.n('ShaderNodeNewGeometry').outputs['Random Per Island']; f=N.math('MULTIPLY',o,1.6); c=N.ramp(f,[(0.,c0),(.35,c1),(1.,c2)]); c=N.n('ShaderNodeHueSaturation',Hue=N.math('ADD',.485,N.math('MULTIPLY',r,.03)),Saturation=N.math('ADD',.72,N.math('MULTIPLY',g,.4)),Value=N.math('ADD',.62,N.math('ADD',N.math('MULTIPLY',r,.4),N.math('MULTIPLY',g,.45))),Color=c).outputs[0]; T.links.new(c,p.inputs['Base Color']); tl=N.n('ShaderNodeBsdfTranslucent',Color=c); x=N.n('ShaderNodeMixShader',i0=.32,i1=p.outputs[0],i2=tl.outputs[0]); T.links.new(x.outputs[0],T.nodes['Material Output'].inputs[0]); return m
def weeds():
    import land as Ld
    weedmat('sl_wg','#2c3a18','#5d7034','#8f9a58'); weedmat('sl_ws','#4a4228','#8f7d4e','#c4b083'); rs=rng(3); pr=[]
    for i,(R,h,n,m,w) in enumerate(((.95,.42,230,'sl_wg',.013),(1.2,.30,300,'sl_wg',.012),(.75,.75,170,'sl_wg',.017),(1.0,.55,200,'sl_ws',.010),(.8,.85,150,'sl_ws',.010),(1.3,.22,260,'sl_wg',.014))): v,f=g_weed(R,h,n,rs,3,w); pr.append((bpy.data.objects.new(f'weed{i}',Ld.npmesh(f'weed{i}',v,f,np.zeros(len(f),int),[m])),m))
    Wn=np.asarray(Image.open(cpath('w_near')))[::-1].astype(F4)/255; Cn=np.asarray(Image.open(cpath('c_near')))[::-1].astype(F4)/255; Z=hs(); N_=270000; r_=rs.rand(N_); a=rs.rand(N_)*6.283; ev=np.array([(70.,-20.),(235.,-150.),(130.,-150.)])[rs.randint(0,3,N_)]; x=ev[:,0]+np.cos(a)*r_**.62*330; y=ev[:,1]+np.sin(a)*r_**.62*330; ok=np.maximum(np.abs(x),np.abs(y))<780; x,y=x[ok],y[ok]; g=CN; wr=g.samp(Wn[...,0],x,y); ws=g.samp(Wn[...,1],x,y); s=lambda k:NEAR.samp(Z['near_'+k].astype(F4),x,y); nn=nz((512,512),14,77,3); q=nn[(np.floor(y/1.6).astype(int))%512,(np.floor(x/1.6).astype(int))%512]; si=np.array([D.at('site',u,v) for u,v in zip(x,y)])==0; keep=(wr*(1-.45*ws)*(.42+.5*q)>rs.rand(len(x))*.80)&(s('dr')>1.4)&(s('df')>1.2)&(s('db')>1.5)&(s('dc')>.6)&si&(g.samp(gblur(g.fill([c[0] for c in COURT]+[grown(FLD,2.5)]+PAVE+SH.zone()).astype(F4),.8),x,y)<.05)
    x,y=x[keep],y[keep]; z=HH(x,y); c=g.samp(Cn[...,0],x,y)-g.samp(Cn[...,1],x,y); dry=(c+rs.normal(0,.05,len(x)))>.045; d=np.minimum(np.hypot(x-70,y+20),np.hypot(x-235,y+150)); S_=rs.uniform(.65,1.25,len(x))*(1+d/900); P=list(zip(x,y,z,S_)); log('풀 무더기',len(P),'마른 것',int(dry.sum()))
    for nm,k,m in(('WeedG',~dry,'sl_wg'),('WeedS',dry,'sl_ws')): scatter(nm,[p for p,b in zip(P,k) if b],[o for o,mm in pr if mm==m],7)
# ================================================================ 조립
def terrain():
    o=bpy.data.objects.get('FarRidges')                              # sur_sky 의 지어낸 먼 산줄기는 끈다(실제 고도 자료로 만든 LandFar 가 대신한다)
    if o: o.hide_render=o.hide_viewport=True; log('FarRidges 를 끄고 LandFar 를 쓴다')
    V,Q,T,V2,Q2,T2=terrain_mesh(); link('Land',mesh('Land',V,Q,T,[ground_mat()])); link('LandFar',mesh('LandFar',V2,Q2,T2,[horizon_mat()])); log('땅 면',len(Q)*2+len(T)+len(Q2)*2+len(T2),'삼각형')
def water():
    z=SEA; link('River',mesh('River',[(-E1,-E1,z),(E1,-E1,z),(E1,E1,z),(-E1,E1,z)],np.array([[0,1,2,3]]),np.zeros((0,3),'i4'),[water_mat()],False))
    p,sz=stream(); t=np.gradient(p,axis=0); t/=np.hypot(*t.T)[:,None]; n=np.stack([-t[:,1],t[:,0]],1); k=len(p); V=np.concatenate([np.c_[p+n*7.5,sz],np.c_[p-n*7.5,sz]]); i=np.arange(k-1); link('Stream',mesh('Stream',V,np.stack([i,i+k,i+k+1,i+1],1),np.zeros((0,3),'i4'),[water_mat('sl_stream',False)]))
    b=MB()
    for w,z in ponds():
        if z>SEA+.01: c=np.mean(w,0); q=[tuple(c+(np.array(v)-c)*(1+5/max(np.hypot(*(np.array(v)-c)),1))) for v in w]; b.add([(x,y,z) for x,y in q],[tuple(range(len(q)))],M['sl_stream'])
    if b.f: b.obj('Ponds')
def bake(): D.load(); hs(); terrain_mesh(); bake_c(); bake_tile()
def build(parts=None):
    bake()
    for n,f in PARTS.items():
        if parts and n not in parts: continue
        t=time.time(); f(); log(n,round(time.time()-t,1),'초')
PARTS=dict(terrain=terrain,water=water,yard=yard,park=park,field=field,lots=lots,paths=paths,ringbridge=ringbridge,weeds=weeds)
if __name__=='__main__' and 'bake' in __import__('sys').argv: bake()
