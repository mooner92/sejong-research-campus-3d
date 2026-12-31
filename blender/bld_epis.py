"""농림수산식품교육문화정보원(EPIS) 청사와 부지.  build() / LOT / STOP
===============================================================================
[좌표] 부지 좌표 (u,v): 원점은 건물 서쪽 모서리, u=정면(남서면)을 따라 남쪽 모서리로, v=뒤(북동)로. w2(u,v)→월드. 건물은 u 0..42.5, v 0..28.1
  변 e0 북서(한누리대로) e1 남서=정면(광장) e2 남동(주차장) e3 북동(뒷면). 변 위의 거리 s 는 밖에서 보아 왼쪽→오른쪽
  Z0 1층 바닥. 층 바닥은 0 / 4 / 8 / 12, 옥상 16.6, 지붕 띠 윗면 18.5 (Z0 에서 잰 높이. 사진 원근을 외곽선에 맞춰 역산한 값, 오차 약 1 m)
[바깥벽] 정면과 북서면 앞쪽은 폭 1.107 m 의 세로줄이 번갈아 선다: 짝수 줄은 3층에 창, 홀수 줄은 2·4층에 창. 창이 아닌 자리는 주황 가로줄 판이고 오른쪽 끝이 .26 앞으로 꺾여 나온다(톱니 그늘)
  정면 줄 13..18 은 2·3층이 뚫린 정문 위 테라스, 그 오른쪽 2층은 유리띠, 위와 오른쪽 끝은 회색 금속 테가 감싼다
  남동면은 금속 상자, 홈, 평평한 주황 벽, 쇠난간 발코니, 석재 계단탑. 뒷면은 밝은 석재에 진회색 띠돌
[땅] ground() 가 길가 보도 높이(sur_road)와 1층 바닥, 주차장 면을 얇은 막처럼 잇는다. G(u,v) 가 그 높이(월드 z), 결과는 CACHE 에 남긴다. 길이나 지형이 바뀌면 GV 를 올린다
  OUT 은 광장 포장의 바깥 선: 공공 보도와 1 m 쯤 겹쳐 틈을 덮는다. no_signal() 은 현장 사진에 없는 모퉁이 신호등을 땅 밑으로 치운다(길 만들기는 그대로 둔다)
[도구] bld_kipf.py 의 부품(돌벽, 유리면, 나무, 차 놓기)을 이 부지 좌표로 바꾼 사본 F 로 쓴다. 바닥 재료는 with gsite(): L.pave(..) 처럼 쓰면 땅 모양을 따라 깔린다
===============================================================================
"""
from lib import *
import facade as K, land as L, os, importlib.util as _iu
def _kit():
    sp=_iu.spec_from_file_location('kipf_epis',os.path.join(os.path.dirname(os.path.abspath(__file__)),'bld_kipf.py')); m=_iu.module_from_spec(sp); sp.loader.exec_module(m); return m
F=_kit(); b_='EPIS'; GV='e6'; CACHE=F.CACHE; W=F.W
F.O2=O2=np.array([58.2,-225.43]); F.UU=UU=np.array([37.47,-20.11])/math.hypot(37.47,20.11); F.VV=VV=np.array([-UU[1],UU[0]]); F.A2=A2=math.atan2(UU[1],UU[0]); w2=F.w2
Z0=11.30; BU,BV=42.5,28.1; PW=(BU-.45)/38; OA,OB=13*PW,19*PW; TOP=18.5; ZR=16.6                      # 1층 바닥, 건물 크기, 세로줄 폭, 뚫린 곳의 양 끝
SE=lambda v:62.35+(28.-v)*.0795; SW=lambda u:-17.75-(u+2.4)*.2005                                    # 남동쪽 보도와 남서쪽 보도의 안쪽 선
LOTUV=[(-7.7,36.2),(-7.7,-7.3),(-5.7,-7.4),(-5.7,-13.9),(-2.4,-14.1),(-2.4,-17.75),(66.9,SW(66.9)),(SE(31.),31.),(62.,37.8),(62.,45.),(-5.,45.)]; LOT=[w2(*p) for p in LOTUV]
SO=lambda u:SW(u)-1.15; OUT=[(-8.1,31.),(-8.1,-7.4),(-7.4,-8.2),(-7.4,-14.2),(-3.4,-15.2),(-2.6,SO(-2.6)),(66.9,SO(66.9))]      # 광장 포장의 바깥 선(보도와 1 m 쯤 겹친다)
STOP=((*w2(-9.,-27.),15.0),(*w2(16.,0.),18.9),21.)                                                     # 서쪽 모서리: 정면과 북서면이 함께 햇빛을 받는다
P_=lambda u,v,z=0.:Matrix.Translation((*w2(u,v),z))@Matrix.Rotation(A2,4,'Z')
# ================================================================ 재질
def mats():
    F.mats(); new=lambda q:q not in M or not _ok(q)
    if 'k_sanst' not in M or not _ok('k_sanst'): M.pop('k_sanst',None); L.granite('k_sanst','#a79c8c','#8f877b',14.,.8,.25,.35,.8)
    if not new('ep_terra'): return
    [M.pop(q) for q in list(M) if q[:3]=='ep_']
    K.metal('ep_terra','#966d50',.62,.0,jit=.02,tilt=.004,wave=.001,streak=.02,spec=.28); mat('ep_joint','#5e3a22',.9,spec=.1)
    K.metal('ep_met','#a0a7ab',.42,.35,jit=.03,tilt=.009,wave=.004,streak=.09); K.metal('ep_head','#737d83',.45,.35,jit=.04,tilt=.012,streak=.05); K.metal('ep_win','#d9dcda',.38,.15,jit=.02,streak=.02,tilt=.002,wave=0)
    L.granite('ep_st','#a3a7a8','#aeb1b1',62.,.62,.32,.06,.42); L.granite('ep_dk','#5d6771','#6b757e',70.,.55,.32,.06,.5); K.metal('ep_rail','#6e7478',.4,.6,jit=.02,streak=0,tilt=.002,wave=0)
    K.coated('ep_glass',.09,(.80,.90,1.),(.80,.88,.87))                                                  # 계단이 비치는 자리의 조금 더 맑은 유리
    mat('ep_red','#c8303a',.7); mat('ep_navy','#1f3f86',.7); mat('ep_blk','#1d1f22',.7); mat('ep_navyd','#2b3448',.5)
    mat('ep_sof','#c9cbca',.7,spec=.3); mat('ep_blue','#263c66',.42,spec=.3); mat('ep_org','#e06a26',.4); mat('ep_grn','#2f7f57',.4); mat('ep_hand','#7797a9',.8); mat('ep_flagw','#ecebe6',.7); mint(); mat('ep_perg','#a8582c',.6)
    from assets import pbr
    pbr('ep_roof','brushed_concrete',5.,rough=1.1,bump=.35,sat=.35,val=2.45,tint='#ece2d0')
def mint():
    """유리 너머 계단의 옅은 민트색. 방과 같은 불빛 값을 받아 조금 스스로 밝다"""
    m=mat('ep_mint','#dcebe1',.7); N,p=nt(m); l,c=K._lit(N); N.t.links.new(K._vm(N,'MULTIPLY',c,(.60,.80,.70)),p.inputs['Emission Color']); N.t.links.new(N.math('MULTIPLY',l,.34),p.inputs['Emission Strength']); m.cycles.emission_sampling='NONE'
def _ok(n):
    try: M[n].name; return True
    except (ReferenceError,KeyError): return False
# ================================================================ 땅
_G=None; GA,GB=(-14,-40),(86,90)
PK=lambda v:Z0-.18-(v+7.)*.0415                                                                       # 주차장 면: 북동쪽으로 완만하게 내려간다
def ground():
    global _G
    f=CACHE+f'epis_{GV}.npy'
    if os.path.exists(f): _G=np.load(f); F._G=_G; return _G
    import sur_land as SL; us=np.arange(GB[0])+GA[0]; vs=np.arange(GB[1])+GA[1]; UA,VA=np.meshgrid(us.astype(float),vs.astype(float)); XY=O2+UA[...,None]*UU+VA[...,None]*VV; H=np.array(SL.HH(XY[...,0].ravel(),XY[...,1].ravel()),float).reshape(UA.shape)+.10
    from PIL import Image
    import glob; R=sorted(glob.glob('/srv/render/sur_cache/road/geo_*_z.npy'),key=os.path.getmtime)[-1][:-5]; rz=np.load(R+'z.npy'); rm_=np.asarray(Image.open(R+'mask.png')); I=((XY+2399)/2).round().astype(int); ZR_=rz[I[...,1],I[...,0]]; MK=rm_[I[...,1],I[...,0]]
    Fx=np.zeros(H.shape,bool); Z=np.maximum(H,9.6)
    def fix(m,z): Fx[m]=True; Z[m]=np.broadcast_to(z,H.shape)[m]
    ins=L.pip(UA,VA,LOTUV)&(L.pdist(UA,VA,LOTUV)>.6); lane=(VA>30.5)&(VA<41)&(UA>1)&(UA<61.5); road=np.isfinite(ZR_)&np.isin(MK,(180,140,255,120)); fix(road&~ins&~lane,ZR_-.03); OB_=L.pip(UA,VA,OUT+[(66.9,31.)]); fix(road&~ins&~lane&OB_,ZR_+.045)      # 광장 가장자리는 보도와 그 옆 흙턱보다 조금 높다
    # 보도 안쪽 선에서는 보도 높이와 만난다(가장 가까운 보도 칸의 값)
    pu,pv,pz=UA[road&~lane&(ZR_>0)],VA[road&~lane&(ZR_>0)],ZR_[road&~lane&(ZR_>0)]; edge=~ins&~Fx&~lane&(VA<44)
    for j,i in np.argwhere(edge): d=np.hypot(pu-UA[j,i],pv-VA[j,i]); k=int(d.argmin()); (d[k]<5) and (Fx.__setitem__((j,i),True),Z.__setitem__((j,i),pz[k]+(.045 if OB_[j,i] else -.03)))
    fix(L.pip(UA,VA,[(-1.2,-5.2),(43.,-5.2),(43.,.6),(39.,.6),(39.,29.),(12.,29.),(12.,19.),(-.6,19.)]),Z0); fix(L.pip(UA,VA,[(43.4,-8.2),(60.2,-8.2),(60.2,30.2),(43.4,30.2)])|L.pip(UA,VA,[(39.4,3.),(44.,3.),(44.,20.5),(39.4,20.5)]),PK(VA)); lz=lambda u:9.12+(np.clip(u,0,62)/62.)*.40
    fix((VA>=31.4)&(VA<=44.4)&(UA>=2)&(UA<=61),lz(UA)); fix((VA>=47)|(UA<-9.5)&(VA>40),H-.35)
    for i in range(5000):
        q=np.pad(Z,1,'edge'); n=(q[:-2,1:-1]+q[2:,1:-1]+q[1:-1,:-2]+q[1:-1,2:])/4; n=np.maximum(n,np.where(VA<44,H,-99)); n[Fx]=Z[Fx]
        if i%200==199 and np.abs(n-Z).max()<2e-4: break
        Z=n
    os.makedirs(CACHE,exist_ok=True); np.save(f,Z); print('   농정원 땅 고르기',i,'지형보다 낮은 칸',int(((Z<H-.12)&ins).sum()),flush=True); _G=Z; F._G=Z; return Z
def G(u,v):
    """부지 땅 높이(월드 z). 숫자나 배열"""
    if _G is None: ground()
    fx=np.clip(np.asarray(u,float)-GA[0],0,GB[0]-1.001); fy=np.clip(np.asarray(v,float)-GA[1],0,GB[1]-1.001); i,j=fx.astype(int),fy.astype(int); p,q=fx-i,fy-j; Z=_G; r=Z[j,i]*(1-p)*(1-q)+Z[j,i+1]*p*(1-q)+Z[j+1,i]*(1-p)*q+Z[j+1,i+1]*p*q; return float(r) if np.ndim(u)==0 else r
F.G=G
class gsite(F.site):
    """with gsite(dz): land.py 의 (s,t) 가 (u,v) 이고, 바닥 재료는 땅 높이 G 를 따라 휘어 깔린다. 물체는 그 자리 높이에 곧게 선다"""
    def __init__(s,dz=0.): s.dz=dz; super().__init__(b_,0.)
    def __enter__(s):
        super().__enter__(); dz=s.dz; L.FST=Matrix.Translation((O2[0],O2[1],0))@Matrix.Rotation(A2,4,'Z')
        def P(me,a,c,z=0.,rot=0.,k='land',u=None,sc=1.,lg=None,mx=None):
            if lg is None and any(q and q.name.split('.')[0] in('l_lens','l_lampw','l_upl') for q in me.materials): lg='city'
            if me.name[:4] in('l_pv','l_fl','l_sw','l_la','ep_g'):
                n=len(me.vertices); V=np.empty(n*3,'f4'); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); h=G(a+V[:,0].astype(float),c+V[:,1].astype(float)); g=float(h.mean()); V[:,2]+=(h-g).astype('f4'); me.vertices.foreach_set('co',V.ravel()); me.update(); return K.put(me,P_(a,c,g+z+dz),b_,0,k,.5)
            m=P_(a,c,G(a,c)+z+dz)@Matrix.Rotation(rot,4,'Z')
            if mx is not None: m=m@mx
            if sc!=1: m=m@(Matrix.Scale(sc,4) if not isinstance(sc,tuple) else Matrix.Diagonal((*sc,1)))
            return K.put(me,m,b_,0,k,.5 if u is None else u,lg=lg)
        L.P=P; return s
# ================================================================ 외벽 부품
plate=lambda P,z0,z1,mt,f=0,k='slab',name='ep',top=None:F.plate(P,Z0+z0,Z0+z1,mt,b_,f,k,top,name=name)
chain=lambda p,c=False:F.chain(p,b_,c); E_=lambda *a:F.E_(*a,b_); BP=.285; DW=.26
def rows_(z0,z1): n0=math.ceil((z0-4.)/BP+.12); q=[z0]+[4.+i*BP for i in range(n0,n0+80) if 4.+i*BP<z1-.03]+[z1]; return list(zip(q,q[1:]))
def wedge(w,z0,z1):
    """주황 가로줄 판 한 줄: 왼쪽은 벽에 붙고 오른쪽 끝이 DW 만큼 나온다. 널마다 아래가 조금 나와 가는 그늘이 진다"""
    def fn(k):
        a,c=w/2-.002,-w/2+.002; ch=.012; yl,yr=.02,.02+DW; g=.004; lp=.011
        for z,e in rows_(z0,z1):
            z+=g; e-=g; V=[(a,yl+lp,z),(c+ch,yr+lp,z),(c+ch,yr,e),(a,yl,e),(c,yr-ch+lp,z),(c,yr-ch,e),(c,-.2,z),(c,-.2,e),(a,yl-.03,z),(c+ch,yr-.03,z),(a,-.2,z),(a,-.2,e)]; k.add(V,[(0,1,2,3),(1,4,5,2),(4,6,7,5),(8,9,1,0),(10,0,3,11)],'ep_terra')
        k.quad([(a-.001,yl-.016,z0),(c+.014,yr-.016,z0),(c+.014,yr-.016,z1),(a-.001,yl-.016,z1)],'ep_joint'); k.quad([(c+.014,yr-.016,z0),(c+.014,-.2,z0),(c+.014,-.2,z1),(c+.014,yr-.016,z1)],'ep_joint')
        for z in(z0+.002,z1-.002): k.quad([(a,yl,z),(a,-.2,z),(c,-.2,z),(c,yr,z)],'ep_terra')
    return K.cached(('epwg',W(w),W(z0),W(z1)),fn,origin='')
def boards(E,z0,z1,s0,s1,ops=(),y=0.,f=2,rv=.16,jo=(1.5,2.9)):
    """평평한 주황 벽(한 장의 메시). ops=[(a,b,아래,위)] 창 구멍, 높이는 널 줄에 맞춰 둔다"""
    m=(s0+s1)/2; r=random.Random(f'ep{E.i}{s0}{z0}'); k=K.Kit(); g=.004; lp=.011
    for z,e in rows_(z0,z1):
        cut=[s0]+sorted(v for o in ops if o[2]<(z+e)/2<o[3] for v in o[:2])+[s1]; j=s0-r.uniform(0,2.)
        for a,c in zip(cut[::2],cut[1::2]):
            X=[a]; q=j
            while q<c: q+=r.uniform(*jo); (a+.5<q<c-.5) and X.append(q)
            X.append(c)
            for p,t in zip(X,X[1:]): x1,x0=m-p-.002,m-t+.002; k.add([(x1,lp,z+g),(x0,lp,z+g),(x0,0,e-g),(x1,0,e-g),(x1,-.03,z+g),(x0,-.03,z+g),(x0,-.03,e-g),(x1,-.03,e-g)],[(0,1,2,3),(4,5,1,0),(1,5,6,2),(4,0,3,7)],'ep_terra'); k.pane(x0-.002,x1+.002,z,e,-.016,'ep_joint')
    for a,c,d,e in ops:
        x0,x1=m-c,m-a
        for x in(x0,x1): k.quad([(x,0,d),(x,-rv,d),(x,-rv,e),(x,0,e)],'ep_terra')
        for z in(d,e): k.quad([(x0,0,z),(x1,0,z),(x1,-rv,z),(x0,-rv,z)],'ep_terra')
        k.cb(x0,x1,-rv,.03,d-.02,d+.006,'ep_win',.004)
    return K.put(k.mesh('ep_bd',origin=''),E.mx(m,Z0,y),b_,f,'panel',E.u(m))
RW=lambda h:[(0,.47,'t'),(.47,.47+(h-.47)*.29,'v'),(.47+(h-.47)*.29,.47+(h-.47)*.60,'o'),(.47+(h-.47)*.60,h,'v')]
def win(w,h,var=0,yg=-.13,rows=None,fr='ep_win',fw=.045,op=.13,bl=.62):
    """흰 틀 창 한 짝: 맨 아래 칸은 옥색 유리, 가운데 칸은 밀어 여는 창, 뒤에 롤 블라인드"""
    rows=rows or RW(h)
    def fn(k):
        r=random.Random(f'epw{W(w)}{W(h)}{var}'); k.ring(-w/2,w/2,0,h,fw,yg-.08,yg+.05,fr,.004); a,b=-w/2+fw,w/2-fw
        for i,(z,e,t) in enumerate(rows):
            if i: k.cb(a,b,yg-.06,yg+.045,z-.02,z+.02,fr,.003)
            c,d=z+(fw if i==0 else .02),e-(fw if i==len(rows)-1 else .02)
            if t=='o' and r.random()<op:
                k.at(Matrix.Translation((0,yg+.03,d))@Matrix.Rotation(-math.radians(r.choice((12,18,24))),4,'X')@Matrix.Translation((0,0,-d))); k.ring(a+.004,b-.004,c+.004,d-.004,.045,-.03,.014,fr); k.pane(a+.045,b-.045,c+.045,d-.045,0.,'k_glass'); k.at(); k.pane(a,b,c,d,yg-.12,'k_dark'); continue
            k.pane(a,b,c,d,yg,'k_teal' if t=='t' else 'k_glass')
            if t=='o': k.ring(a+.006,b-.006,c+.006,d-.006,.028,yg-.03,yg+.02,fr); k.cb(-.05,.05,yg+.02,yg+.035,c+.03,c+.05,'k_sus',.002)
            for x0,x1,q0,q1 in((a,a+.01,c,d),(b-.01,b,c,d),(a,b,c,c+.01),(a,b,d-.01,d)): k.pane(x0,x1,q0,q1,yg+.003,'k_gask')
            if t=='t': k.b(a,b,yg-.10,yg-.09,c,d,'k_dark')
        zb=next((z for z,e,t in rows if t!='t'),0.)
        if r.random()<bl: q=h-(h-zb)*r.choice((.18,.3,.33,.33,.5,.62,.8,1.)); k.pane(a+.015,b-.015,q,h-.04,yg-.17,'k_blind'); k.cb(a+.015,b-.015,yg-.182,yg-.158,q-.02,q,'ep_win',.003)
    return K.cached(('epwin',W(w),W(h),var,W(yg),len(rows),fr,op),fn,origin='')
def head(w,h): return K.cached(('ephd',W(w),W(h)),lambda k:(k.cas(-w/2+.003,w/2-.003,.004,h-.004,-.055,'ep_head',.05),k.b(-w/2,w/2,-.2,-.11,0,h,'k_dark')),origin='')
EV=[('T',12.2,18.),('G',11.5,12.2),('W',8.7,11.5),('T',4.,8.7)]; OD=[('T',16.2,18.),('G',15.5,16.2),('W',12.7,15.5),('T',8.2,12.7),('G',7.5,8.2),('W',4.7,7.5),('T',4.,4.7)]
def column(E,s,segs,R,i):
    r=random.Random(f'epc{E.i}{i}')
    for t,a,c in segs:
        f=min(3,int((a+.3)//4)); u=E.u(s)
        if t=='T': K.put(wedge(PW,a,c),E.mx(s,Z0),b_,f,'panel',u)
        elif t=='G': K.put(head(PW,c-a),E.mx(s,Z0+a),b_,f,'panel',u)
        else: K.put(win(PW-.01,c-a,r.randrange(12),*((.035,) if t=='C' else ())),E.mx(s,Z0+a),b_,f,'bay',u,lit=K._litat(R.get(f,[]),s) or (0,.5)); K.put(K.cached(('epsl',),lambda k:k.cb(-PW/2+.003,PW/2-.003,-.13,.05,-.03,.012,'ep_win',.004),origin=''),E.mx(s,Z0+a),b_,f,'panel',u)
def rm(E,f,s0,s1,z=None,**k): return F.rm(E,f,Z0+(f*4. if z is None else z),s0,s1,**{**dict(y=-.12,prob=.84),**k})
CW=dict(vcap=(.055,.045,'ep_win'),hcap=(.05,.045,'ep_win'))
def cw(E,f,z,s0,s1,rows,mod,y=0.,R=None,**k): return F.cw(E,f,Z0+z,s0,s1,rows,mod,y,R,**{**CW,**dict(opens=.02,blinds=.35),**k})
def stone(E,f,z,h,s0,s1,ops=(),sill=0.,hd=0.,y=0.,mt='ep_st',pit=.64,split=1.25,yr=.2,k='panel'):
    """돌 붙임 벽(구멍 뚫린 한 장의 메시). ops=[(a,b)] 창 구간, sill·hd 는 벽 아래에서 잰 창의 아래·위. 가로 줄눈은 pit 간격이고 창 위아래에 맞춘다"""
    m=(s0+s1)/2; q=K.Kit(); g=.004; xs=sorted({W(s0),W(s1)}|{W(v) for o in ops for v in o}); X=[xs[0]]; n=max(1,round(h/pit)); Z={0.,h}|{h*i/n for i in range(1,n) if not ops or abs(h*i/n-sill)>.2 and abs(h*i/n-hd)>.2}|({v for v in(sill,hd) if .03<v<h-.03} if ops else set()); Z=sorted(Z)
    for a,c in zip(xs,xs[1:]): n=1 if any(abs(a-o[0])<.002 for o in ops) else max(1,math.ceil((c-a)/split-.15)); X+=[a+(c-a)*(i+1)/n for i in range(n)]
    for a,c in zip(X,X[1:]):
        hole=any(o[0]-.003<=a and c<=o[1]+.003 for o in ops); x0,x1=m-c,m-a
        for d,e in zip(Z,Z[1:]):
            if not(hole and d>=sill-.03 and e<=hd+.003): q.cas(x0+g,x1-g,d+g,e-g,0.,mt,.03,.003); q.pane(x0-.001,x1+.001,d,e,-.02,'k_sealL')
    for a,c in ops:
        x0,x1=m-c,m-a; N=[sill]+[v for v in Z if sill+.05<v<hd-.05]+[hd]
        for d,e in zip(N,N[1:]): [q.quad([(x,-.002,d+g),(x,-yr,d+g),(x,-yr,e-g),(x,-.002,e-g)],mt) for x in(x0,x1)]
        q.quad([(x0,-.002,hd),(x1,-.002,hd),(x1,-yr,hd),(x0,-yr,hd)],mt); sill>.03 and q.cb(x0,x1,-yr,.028,sill-.028,sill+.004,'k_steelr',.004)
    return K.put(q.mesh(f'ep_st{E.i}_{f}',origin=''),E.mx(m,Z0+z,y),b_,f,k,E.u(m))
def belt(E,z,s0,s1,h=.3,y=.0,mt='ep_dk',f=1):
    n=max(1,round((s1-s0)/1.25)); w=(s1-s0)/n
    for i in range(n): K.put(K.cached(('epbl',W(w),W(h),mt),lambda k:k.cas(-w/2+.003,w/2-.003,.003,h-.003,.008,mt,.03,.003),origin=''),E.mx(s0+w*(i+.5),Z0+z,y),b_,f,'panel',E.u(s0))
def vrail(E,z,s0,s1,h=1.1,y=0.,f=1,mt='ep_rail'):
    """세로살 쇠난간"""
    n=max(1,round((s1-s0)/2.)); w=(s1-s0)/n
    def fn(k):
        for x in(-w/2+.02,w/2-.02): k.cb(x-.02,x+.02,-.02,.02,0,h,mt,.003)
        k.cb(-w/2,w/2,-.03,.03,h-.03,h+.01,mt,.004); k.cb(-w/2,w/2,-.015,.015,.10,.13,mt,.003); m=round(w/.115); [k.b(x-.007,x+.007,-.007,.007,.12,h-.03,mt) for x in np.linspace(-w/2,w/2,m+1)[1:-1]]
    for i in range(n): K.put(K.cached(('epvr',W(w),W(h),mt),fn,origin=''),E.mx(s0+w*(i+.5),Z0+z,y),b_,f,'rail',E.u(s0))
def post(u,v,z0,z1,w=.8,d=.8,f=0):
    """석재를 붙인 네모 기둥"""
    h=z1-z0; n=max(1,round(h/1.0))
    def fn(k):
        k.b(-w/2+.02,w/2-.02,-d/2+.02,d/2-.02,0,h,'k_sealL'); [k.cb(-w/2,w/2,-d/2,d/2,h*i/n+.004,h*(i+1)/n-.004,'ep_st',.006) for i in range(n)]
    K.put(K.cached(('eppo',W(w),W(d),W(h)),fn,origin=''),P_(u,v,Z0+z0),b_,f,'col',.5)
def dl(u,v,z,f=0,lg='city'):
    r=.085; K.put(K.cached(('epdl',),lambda k:(k.lathe((0,0,0),[(r,0),(r+.02,-.006),(r+.025,.0)],M['k_white'],16),k.add([(r*math.cos(-6.283*q/16),r*math.sin(-6.283*q/16),-.002) for q in range(16)],[tuple(range(16))],'l_upl')),False,''),P_(u,v,Z0+z),b_,f,'light',.5,lg=lg)
def flight(run,rise,n,w=1.35,rail=1):
    """계단 한 줄: +x 로 갈수록 오른다"""
    def fn(k):
        d,h=run/n,rise/n
        for i in range(n): k.cb(i*d-.02,(i+1)*d,-w/2,w/2,(i+1)*h-.05,(i+1)*h,'l_gm',.004); k.b(i*d,i*d+.015,-w/2,w/2,i*h,(i+1)*h-.05,'ep_mint')
        t=.24; k.add([(0,-w/2,-t),(run,-w/2,rise-t),(run,w/2,rise-t),(0,w/2,-t),(0,-w/2,.02),(run,-w/2,rise),(run,w/2,rise),(0,w/2,.02)],[(0,3,2,1),(0,1,5,4),(2,3,7,6)],'ep_mint')
        for y in(-w/2+.03,w/2-.03)[:1+rail]:
            k.rod((0,y,1.0),(run,y,rise+1.0),.022,M['k_sus'],8); [k.cb(x-.008,x+.008,y-.008,y+.008,rise*x/run+.02,rise*x/run+1.0,'ep_rail',.002) for x in np.arange(.1,run,.24)]
    return K.cached(('epfl',W(run),W(rise),n,W(w),rail),fn,origin='')
# ================================================================ 건물
def front(E0,E1):
    """정면(e1)과 북서면 앞쪽(e0): 주황 톱니 벽, 뚫린 테라스, 유리띠, 금속 테"""
    R1={1:rm(E1,1,0,OA-.1),2:rm(E1,2,0,OA-.1)+rm(E1,2,OB+.2,41.9),3:rm(E1,3,0,OA)+rm(E1,3,OB,42.)}; R0={f:rm(E0,f,.6,E0.L,y=-.62 if 0 else -.12) for f in(1,2,3)}
    for i in range(38):
        s=PW*(i+.5); ev=i%2==0
        if i<13: g=EV if ev else OD
        elif i<19: g=[('T',11.7,18.)] if ev else [('T',15.6,18.),('T',11.7,13.)]
        else: g=EV[:3]+[('T',8.1,8.7)] if ev else OD[:3]+[('T',8.1,12.7)]
        if i in(0,12): g=[EV[0],('C',8.7,12.2),EV[3]]
        if i==19: g=[('T',16.2,18.),('W',12.7,16.2),('T',8.1,12.7)]
        column(E1,s,g,R1,i)
    for j in range(16):
        s=E0.L-PW*(j+.5); g=EV if j%2==0 else OD
        if j==0: g=[EV[0],('C',8.7,12.2),EV[3]]
        column(E0,s,g,R0,j)
    K.put(K.cached(('epcp',),lambda k:k.cb(-.05,.05,-.05,.05,0,3.5,'ep_win',.004),origin=''),P_(-.03,-.03,Z0+8.7),b_,2,'bay',.5)          # 서쪽 모서리 유리창의 기둥
    # 지붕 금속 띠와 오른쪽 세로 테
    F.bar(E1,4,Z0+17.95,0,42.95,.55,.50,-.35,'ep_met',1.22); F.bar(E0,4,Z0+17.95,E0.L-17.98,E0.L,.55,.50,-.35,'ep_met',1.22)
    def vt(k,h=9.85,a=.45,y0=-.45,y1=.5): n=7; [k.cb(-a,a,y0,y1,h*i/n+.004,h*(i+1)/n-.004,'ep_met',.006) for i in range(n)]
    K.put(K.cached(('epvt',),vt,origin=''),E1.mx(42.50,Z0+8.1),b_,2,'panel',1.); K.put(K.cached(('epvt0',),lambda k:vt(k,13.95,.14,-.6,.5),origin=''),E0.mx(E0.L-17.70-.14,Z0+4.),b_,2,'panel',.4)
    # 뚫린 곳(정문 위 테라스)과 4층 바람길
    D=2.6; e=E_(OA,0,OA,D); boards(e,4.9,8.7,.02,D,f=1); boards(e,8.7,11.7,1.32,D,f=2); cw(e,2,8.7,.05,1.3,[(0,.47,'s'),(.47,1.4,'v'),(1.4,2.3,'v'),(2.3,3.,'v')],1.25,.03,[(0,9,(.9,.5))]); e=E_(OB,D,OB,0); boards(e,8.1,11.7,0,D-.02,f=2)
    R=[(0,99,(1.05,.35))]; cw(E1,1,4.95,OA+.02,OB-.02,[(0,.85,'v'),(.85,1.75,'o'),(1.75,2.7,'v'),(2.7,3.65,'v'),(3.65,4.6,'o'),(4.6,5.6,'v'),(5.6,6.72,'v')],.83,-D,R,blinds=0,opens=.03)
    [K.put(K.room('lounge',6.4,q),E1.mx((OA+OB)/2,Z0+z,-D-.1),b_,f,'room',.4,lit=(1.05,.35)) for q,(f,z) in enumerate(((1,4.6),(2,8.0)))]
    plate([(OA,-.2),(OB,-.2),(OB,D+.05),(OA,D+.05)],11.62,11.70,'ep_sof',2,'soffit'); [dl(OA+1.4+q*2.,1.3,11.618,2) for q in range(3)]
    plate([(OA,.05),(OB,.05),(OB,D+.1),(OA,D+.1)],11.72,12.15,'k_conc',3,'slab'); plate([(OA,.05),(OB,.05),(OB,D+.1),(OA,D+.1)],15.95,16.05,'ep_sof',3,'soffit'); [dl(OA+1.6+q*2.2,1.4,15.94,3) for q in range(3)]
    for a in((OA,0,OA,D),(OB,D,OB,0)): stone(E_(*a),3,11.7,4.4,0,D,k='panel')
    cw(E1,3,12.15,OA,OB,[(0,.9,'v'),(.9,2.4,'v'),(2.4,3.8,'v')],1.1,-D,[(0,99,(.8,.4))],blinds=.3); vrail(E1,12.15,OA+.05,OB-.05,1.05,-.45,3)
    # 오른쪽 2층 유리띠: 상자 밑면보다 물러나 있고 석재 기둥이 유리에 붙어 선다
    q=E1.sub(OB,42.05); plate([(OB,-.24),(42.95,-.24),(42.95,.8),(OB,.8)],8.04,8.10,'ep_sof',2,'soffit'); R=[(0,99,(1.,.5))]; rw=[(0,.55,'s'),(.55,1.35,'v'),(1.35,2.2,'v'),(2.2,3.15,'v')]; cw(E1,1,4.95,OB,29.5,rw,1.0,-.5,R,blinds=.0,glass='ep_glass'); cw(E1,1,4.95,29.5,42.3,rw,1.06,-.5,R,blinds=.4); e=E_(OB,D,OB,.5); cw(e,1,4.95,0,D-.5,rw,1.05,0.,R)
    for u in(27.4,34.4,41.2): K.put(K.cached(('eppi',),lambda k:[k.cb(-.42,.42,-.5,.07,i*.79+.004,(i+1)*.79-.004,'ep_st',.005) for i in range(4)],origin=''),E1.mx(u,Z0+4.95,-.5),b_,1,'col',.6)
    F.rm(E1,1,Z0+4.6,29.8,42.,y=-.62,kinds=('open','meet','lounge'),prob=.95); K.put(K.room('lounge',8.,2),E1.mx(25.4,Z0+4.6,-3.4),b_,1,'room',.5,lit=(1.05,.5))
def ground_floor(E0,E1,E2):
    """1층: 물러난 유리벽, 석재 기둥, 정문, 처마"""
    rw=[(0,.62,'s'),(.62,1.55,'v'),(1.55,2.6,'v'),(2.6,3.55,'v'),(3.55,3.98,'s')]
    sf=[(.02,.02),(14.4,.02),(14.4,2.3),(2.9,2.3),(2.9,18.),(.02,18.)]; plate(sf,3.93,4.0,'ep_sof',0,'soffit'); [dl(u,1.2,3.928) for u in np.arange(1.4,14,2.5)]; [dl(1.45,v,3.928) for v in np.arange(3.8,17.5,2.6)]
    a=E_(2.8,2.2,14.45,2.2); b=E_(2.8,17.8,2.8,2.2); a.t0=b.t1=1.; a.c0=b.c1=True; R=F.rm(b,0,Z0,0,b.L,y=-.05,kinds=('meet','lib','lounge'),prob=.95); cw(b,0,0,0,b.L,rw,1.3,0.,R); R=F.rm(a,0,Z0,0,a.L,y=-.05,kinds=('meet','lib'),prob=.95); cw(a,0,0,0,a.L,rw,1.3,0.,R)
    for v in(.42,4.75,9.05,13.35,17.5): post(.42,v,-.6,3.95)
    for u in(7.4,14.1): post(u,.42,-.1,3.95)
    K.put(K.cached(('eplg',),lambda k:(k.rod((0,0,0),(0,.03,0),.21,M['k_white'],28),k.rod((0,.03,0),(0,.036,0),.17,M['ep_blue'],28),k.rod((0,.036,0),(0,.04,0),.09,M['k_white'],20),k.cb(-.17,.17,.0,.03,-.95,-.50,'k_kgold',.004)),True,''),E1.mx(14.1,Z0+2.15,-.02),b_,0,'panel',.4)      # 정문 옆 기둥의 둥근 표지와 문패
    # 정문
    h=4.2; ye=-1.5; dr=[(.0,2.45,'v'),(2.45,3.3,'v'),(3.3,h-.05,'v')]; R=[(0,99,(1.15,.3))]; cw(E1,0,0,14.55,15.35,dr,.8,ye,R,blinds=0); K.put(door(4.4,h-.05),E1.mx(17.6,Z0,ye),b_,0,'bay',.4); cw(E1,0,0,19.85,OB+.4,dr,.85,ye,R,blinds=0); K.put(K.room('lounge',8.,0),E1.mx(17.8,Z0,ye-.1),b_,0,'room',.4,lit=(1.2,.28)); cw(E_(OB+.4,1.5,OB+.4,.6),0,0,0,.9,dr,.9,0.,R,blinds=0); e=E_(14.5,.8,14.5,1.6); cw(e,0,0,0,.8,dr,.8,0.,R,blinds=0)
    # 정문 오른쪽: 계단이 비치는 유리, 이어서 석재 벽
    cw(E1,0,0,OB+.4,30.2,rw[:3]+[(2.6,h-.05,'v')],1.1,-.6,R,blinds=.12,glass='ep_glass'); K.put(K.room('open',8.,1),E1.mx(25.6,Z0,-3.3),b_,0,'room',.5,lit=(1.,.5)); [K.put(flight(7.2,4.3,26),P_(22.4,2.2,Z0+z),b_,f,'room',.5,lit=(1.1,.6)) for f,z in((0,.0),(1,4.6))]; plate([(29.6,.9),(31.,.9),(31.,4.),(29.6,4.)],4.05,4.3,'ep_mint',0,'slab')
    ops=[(33.2,34.35),(37.6,38.75)]; stone(E1,0,-1.,h+1.,30.2,42.5,ops,2.2,3.35,-.6,pit=.70); F.rm(E1,0,Z0,30.4,42.,y=-.7,kinds=('cell','meet','store'),prob=.9); [K.put(win(1.14,1.14,q,rows=[(0,.42,'o'),(.42,1.14,'v')]),E1.mx((o[0]+o[1])/2,Z0+1.2,-.6),b_,0,'bay',.5,lit=(.9,.5)) for q,o in enumerate(ops)]
    # 처마이자 2층 테라스: 금속 띠, 바닥, 밑면, 받침 기둥
    c=chain([(14.4,.0),(14.4,-1.5),(45.5,-1.5),(45.5,7.),(42.5,7.)])
    for e in c: F.bar(e,1,Z0+4.2,0,e.L,1.30,.0,-.22,'ep_met',1.55); F.bar(e,1,Z0+5.48,0,e.L,.035,.02,-.25,'ep_met',3.1)
    for P in([(14.5,-1.4),(45.4,-1.4),(45.4,.7),(14.5,.7)],[(14.42,.7),(OB+.05,.7),(OB+.05,2.75),(14.42,2.75)],[(42.,.7),(45.4,.7),(45.4,6.9),(42.,6.9)]): plate(P,4.22,4.95,'ep_sof',1,'slab',top='k_conc')
    plate([(14.42,.6),(30.6,.6),(30.6,1.7),(14.42,1.7)],4.18,4.215,'ep_sof',0,'soffit'); [dl(u,-.4,4.214) for u in np.arange(15.6,45,2.45)]; [dl(43.9,v,4.214) for v in(2.2,4.8)]
    for u,v in((44.75,-.75),(44.75,6.25)): post(u,v,-1.2,4.2,.9,.9)
    vrail(c[2],5.5,1.6,c[2].L,.75,-.1); vrail(c[3],5.5,0,c[3].L-.3,.75,-.1)
def door(w,H):
    """양여닫이 두 쌍의 유리문(은백색 틀, 긴 손잡이, 바닥 매트)"""
    def fn(k):
        for x in(-w/2+.04,0,w/2-.04): k.cb(x-.04,x+.04,-.12,.05,0,H,'ep_win',.005)
        for z in(2.45,3.3,H-.04): k.cb(-w/2,w/2,-.10,.045,z-.035,z+.035,'ep_win',.005)
        for c in(-w/4,w/4):
            for sg in(-1,1):
                a,b=sorted((c+sg*.006,c+sg*(w/4-.09))); k.ring(a,b,.02,2.41,.065,-.03,.02,'ep_win'); k.pane(a+.06,b-.06,.08,2.35,0,'k_clear'); x=c+sg*.11; k.rod((x,.08,.75),(x,.08,1.65),.015,M['k_sus'],8); [k.rod((x,.0,z),(x,.08,z),.008,M['k_sus'],6) for z in(.85,1.55)]; k.pane(a+.06,b-.06,1.16,1.20,.004,'k_white')
            k.pane(c-w/4+.08,c+w/4-.08,2.49,3.26,0,'k_clear'); k.pane(c-w/4+.08,c+w/4-.08,3.34,H-.08,0,'k_clear')
        k.cb(-1.7,1.7,.25,1.5,.002,.014,'k_dark',.003)
    return K.cached(('epdoor',W(w)),fn,True,'')
def side(E1,E2):
    """남동면(e2, 주차장 쪽): 금속 상자, 홈, 주황 벽, 발코니, 석재 계단탑"""
    BY=.45; z=8.1; h=TOP-z; op=[(.95,4.25)]
    F.stone(E2,2,Z0+z,h,0,5.2,op,.95,8.75,'ep_met',.25,[.95+7.8*i/5 for i in range(1,5)],1.15,'panel',BY); R=[(0,9,(1.,.5))]; cw(E2,2,z+.95,.95,4.25,[(7.8*i/7,7.8*(i+1)/7,'v') for i in range(7)],.825,BY-.2,R,blinds=0)
    [K.put(K.room('meet',4.8,q),E2.mx(3.,Z0+zz,-.2),b_,f,'room',.5,lit=(1.,.5)) for q,(f,zz) in enumerate(((2,8.1),(3,12.1)))]; s=E_(42.95,5.2,41.4,5.2); F.stone(s,2,Z0+z,h,0,s.L,(),0,0,'ep_met',.2,None,1.6); plate([(42.4,-.4),(42.95,-.4),(42.95,5.2),(42.4,5.2)],8.04,8.1,'ep_sof',2,'soffit')
    rw=[(0,2.3,'v'),(2.3,3.12,'v')]; cw(E2,1,4.95,.5,5.3,rw,1.2,-.3,R); K.put(K.room('lounge',4.8,1),E2.mx(3.,Z0+4.6,-.4),b_,1,'room',.5,lit=(1.,.5))
    # 홈
    g=(5.2,7.05); y=-1.05
    for f in(1,2,3): stone(E2,f,f*4.+(.9 if f==1 else 0),4.-(.9 if f==1 else 0),*g,[(5.75,6.65)],1.2-(.9 if f==1 else 0),2.9-(.9 if f==1 else 0),y,'ep_met',1.3,1.0); K.put(win(.88,1.68,f,rows=[(0,.55,'o'),(.55,1.68,'v')]),E2.mx(6.2,Z0+f*4+1.21,y),b_,f,'bay',.5,lit=(.8,.5))
    stone(E2,4,16.,1.6,*g,(),0,0,y,'ep_met',1.3,1.0)
    # 평평한 주황 벽, 두 개씩 짝지은 창
    s0,s1=7.05,17.8; n0=lambda q:4.+round((q-4.)/BP)*BP; ops=[]; c=(8.75,10.45,13.35,15.05)
    for f in(1,2,3): ops+=[(q-.46,q+.46,n0(f*4+1.15),n0(f*4+2.87)) for q in c]
    boards(E2,4.,17.6,s0,s1,ops); r=random.Random(5)
    for f in(1,2,3):
        R=rm(E2,f,s0,s1-.2,y=-.15,kinds=('cell','meet','open','exec'))
        for q in c:
            a,b=n0(f*4+1.15),n0(f*4+2.87); K.put(win(.91,b-a-.012,r.randrange(8),rows=[(0,.58,'o'),(.58,b-a-.012,'v')],fr='k_frame',op=.22),E2.mx(q,Z0+a+.006),b_,f,'bay',E2.u(q),lit=K._litat(R,q) or (.7,.5))
        for q in(8.1,9.6,12.6,14.2): K.put(cap(),E2.mx(q,Z0+f*4+3.28,.0),b_,f,'panel',.5)
    e=E_(41.4,s0,42.5,s0); boards(e,4.,17.6,0,e.L); e=E_(42.5,s1,40.6,s1); boards(e,4.,17.6,0,e.L); F.bar(E2,4,Z0+17.6,s0,s1,.07,.04,-.4,'ep_met',3.6,'roof')
    # 발코니
    a,c=s1,20.2; back=-1.85
    for f in(1,2,3,4):
        z=f*4.; plate([(40.6,a),(42.48,a),(42.48,c),(40.6,c)],z-.35,z+.02,'ep_st',f,'slab')
        F.stone(E2,f,Z0+z-.35,.95,a+.01,c-.01,(),0,0,'ep_st',.2,[.6],1.2,'panel',0.); plate([(42.25,a),(42.44,a),(42.44,c),(42.25,c)],z,z+.6,'ep_st',f,'panel'); vrail(E2,z+.6,a+.05,c-.05,.72,-.12,f)
        if f<4: stone(E2,f,z,3.65,a,c,[(18.3,19.25)],.02,2.2,back,yr=.08); K.put(K.cached(('epbd',),lambda k:(k.ring(-.47,.47,0,2.18,.06,-.10,-.02,'ep_win'),k.pane(-.41,.41,.06,2.1,-.06,'k_glass')),origin=''),E2.mx(18.775,Z0+z+.02,back),b_,f,'bay',.5,lit=(.8,.4)); dl(41.6,19.,z+3.64,f)
    for q in(18.55,19.35):                                                              # 3층 발코니에 놓인 공조 배관
        K.put(K.cached(('epdu',),lambda k:(k.rod((0,-1.1,0),(0,.35,.06),.20,M['k_galv'],20),[k.lathe((0,y,.03),[(.20,-.01),(.212,0),(.20,.01)],M['k_galv'],20) for y in()],k.rod((0,.35,.06),(0,.42,.0),.215,M['k_galv'],20),k.rod((0,-1.1,0),(0,-1.1,1.4),.2,M['k_galv'],16)),True,''),E2.mx(q,Z0+8+1.55),b_,2,'roof',.5)
    # 계단탑
    zb=-2.2; hh=18.9-zb; stone(E2,0,zb,hh,c,E2.L,[(22.3,26.05)],2.9,18.4,0.,yr=.2); rw=[(15.5*i/11,15.5*(i+1)/11,'v') for i in range(11)]; F.cw(E2,0,Z0+.7,22.31,26.04,rw,1.865,-.12,[(0,99,(.9,.75))],**{**CW,**dict(blinds=0,opens=0,glass='ep_glass')})
    e=E_(42.5,c+.01,40.4,c+.01)
    e=E_(40.6,c,42.5,c); stone(e,0,3.6,15.3,0,e.L); wl=(1.15,.72)
    K.put(K.cached(('epsw',),lambda k:(k.pane(-2.3,2.3,0,17.2,-3.6,'k_blind'),[k.quad([(x,-.3,0),(x,-3.6,0),(x,-3.6,17.2),(x,-.3,17.2)],'ep_mint') for x in(-2.0,2.0)]),origin=''),E2.mx(24.17,Z0-.2),b_,0,'room',.5,lit=wl)
    T=P_(41.4,22.6,0)@Matrix.Rotation(math.pi/2,4,'Z'); B_=P_(40.0,25.75,0)@Matrix.Rotation(-math.pi/2,4,'Z')
    for f in range(4): K.put(flight(3.1,2.,12),P_(41.35,25.75,Z0+f*4+2.)@Matrix.Rotation(-math.pi/2,4,'Z'),b_,f,'room',.5,lit=wl); K.put(flight(3.1,2.,12),P_(39.9,22.65,Z0+f*4)@Matrix.Rotation(math.pi/2,4,'Z'),b_,f,'room',.5,lit=wl); plate([(39.1,25.7),(42.1,25.7),(42.1,26.4),(39.1,26.4)],f*4+1.8,f*4+2.0,'ep_mint',f,'slab'); plate([(39.1,22.0),(42.1,22.0),(42.1,22.7),(39.1,22.7)],f*4+3.8,f*4+4.0,'ep_mint',f,'slab')
    for zz,a,b in((3.75,20.25,22.25),(3.75,26.1,28.0),(7.9,26.1,28.0),(12.1,20.25,21.6),(15.4,20.25,22.25),(15.4,26.1,28.)): belt(E2,zz,a,b)
    F.bar(E2,4,Z0+18.9,c,E2.L,.06,.03,-.4,'k_steelr',3.,'roof')
    # 1층 필로티: 물러난 석재 벽과 기둥, 밑면
    y=-3.; e=E_(39.5,-.0,39.5,20.2); stone(e,0,-1.6,5.6,.6,20.2,[(9.2,10.4),(13.,14.2)],2.9,4.1); [K.put(win(1.19,1.19,q,rows=[(0,.42,'o'),(.42,1.19,'v')]),e.mx(m,Z0+1.3),b_,0,'bay',.5,lit=(.8,.5)) for q,m in enumerate((9.8,13.6))]; plate([(39.45,.5),(42.45,.5),(42.45,20.2),(39.45,20.2)],3.93,4.0,'ep_sof',0,'soffit'); [dl(41.,v,3.928) for v in np.arange(3.,20,2.8)]
    for v in(7.4,17.4): post(42.05,v,-1.6,3.95,.7,.7)
    e=E_(42.5,20.2,39.5,20.2); stone(e,0,-2.,6.,0,e.L); e=E_(39.5,20.19,42.5,20.19); stone(e,0,-2.,6.,0,e.L)
    e=E_(42.5,.6,42.5,.7); K.put(K.cached(('eppk',),lambda k:(k.cb(-.35,.35,0,.02,0,.7,'ep_hand',.004),k.cb(-.09,.09,.02,.026,.42,.6,'l_line',.002),k.cb(-.05,.17,.02,.026,.12,.36,'l_line',.002)),origin=''),E_(39.5,0,39.5,20.2).mx(12.,Z0+.9,.01),b_,0,'panel',.5)
def cap(): return K.cached(('epcap',),lambda k:(k.lathe((0,0,0),[(.0,.0)],M['ep_met'],3) if 0 else None,k.rod((0,-.02,0),(0,.07,0),.075,M['ep_met'],16),k.rod((0,.07,0),(0,.075,0),.06,M['k_dark'],14)),True,'')
def rear(E0,E3):
    """뒷면(e3)과 북서면 뒤쪽(e0 앞 10 m): 밝은 석재, 진회색 띠돌, 작은 창, 앞으로 나온 코어"""
    r=random.Random(8); T=18.25; ST=[(4.95,.5),(8.0,.5),(11.7,.47),(13.45,.47),(17.4,.5),(20.4,.5),(23.6,.5)]
    zb=-2.4; stone(E3,0,zb,T-zb,0,3.3,[(1.35,2.55)],2.7,18.6,0.,pit=.64,split=1.1); F.cw(E3,0,Z0+.3,1.36,2.54,[(0,1.6,'v'),(1.6,3.2,'o'),(3.2,4.8,'v'),(4.8,6.6,'o'),(6.6,8.4,'v'),(8.4,10.2,'o'),(10.2,12.,'v'),(12.,13.8,'o'),(13.8,15.9,'v')],1.18,-.14,[(0,9,(.9,.6))],**{**CW,**dict(blinds=0,opens=.5)}); [K.put(K.room('corr',3.2,1),E3.mx(1.95,Z0+f*4,-.2),b_,f,'room',.5,lit=(.9,.6)) for f in range(4)]
    def wins(E,f,cs,R,s0,s1,y=0.,sl=1.15,hd=2.80,z=0.,h=4.):
        o=[(c-w,c+w) for c,w in cs]; stone(E,f,f*4.+z,h,s0,s1,o,sl-z,hd-z,y,yr=.16)
        for c,w in cs:
            K.put(win(2*w-.01,hd-sl-.012,r.randrange(8),rows=[(0,.62,'o'),(.62,hd-sl-.012,'v')],fr='k_frame',op=.25,bl=.7),E.mx(c,Z0+f*4+sl+.006,y),b_,f,'bay',E.u(c),lit=K._litat(R,c) or (.7,.5)); belt(E,f*4+hd+.02,c-w-.03,c+w+.03,.30,y,f=f); belt(E,f*4+sl-.33,c-w-.03,c+w+.03,.30,y,f=f)
    for f in range(4):
        R=rm(E3,f,3.4,25.8,y=-.12,kinds=('cell','meet','open','store','corr')); e=(4.,0.) if f else (0,0)
        if f: wins(E3,f,ST[:2],R,3.3,10.4);
        wins(E3,f,ST[2:],R,10.4,26.); R=rm(E3,f,35.2,41.8,y=-.12,kinds=('cell','store')); wins(E3,f,[(37.2,.5),(40.2,.5)],R,35.,42.)
        R=F.rm(E0,f,Z0+f*4,.3,9.9,y=-.66,kinds=('cell','meet','lib'),prob=.8); wins(E0,f,[(2.1,.48),(5.0,.48),(7.9,.48)],R,0.,10.05,-.5)
    for E,a,c,y in((E3,3.3,26.,0.),(E3,35.,42.,0.),(E0,0.,10.05,-.5)): stone(E,4,16.,T-16.,a,c,(),0,0,y); stone(E,0,zb,-zb,10.4 if a==3.3 else a,c,(),0,0,y)
    # 1층의 깊은 출입구 두 칸
    o=[(4.1,6.6),(7.35,9.85)]; stone(E3,0,zb,4.-zb,3.3,10.4,o,.02,2.75-zb,0.,yr=2.2); [(K.put(K.cached(('epgr',),lambda k:(k.b(-1.25,1.25,-2.25,-2.2,0,5.2,'ep_st'),k.cb(-.95,.95,-2.2,-2.13,1.0,3.4,'k_steelr',.006),k.cb(-.02,.02,-2.13,-2.11,1.0,3.4,'k_dark',.002),k.b(-1.25,1.25,-2.2,0,5.1,5.15,'ep_sof'),k.cb(-1.25,1.25,-2.2,.3,.75,1.0,'l_gl',.01)),origin=''),E3.mx((p+q)/2,Z0+zb),b_,0,'panel',.5),dl(*uvof(E3,(p+q)/2,-1.),2.68)) for p,q in o]
    bx=lambda s,y,z,w,d,h,mt:F.bx(b_,0,E3,s,y,z,w,d,h,mt)
    bx(12.2,1.0,Z0-2.2,3.6,1.9,2.5,'k_conc'); bx(12.2,1.0,Z0+.3,3.7,2.,.08,'k_steelr')
    # 코어: 1.4 m 앞으로, 지붕과 북쪽 옆을 감싼 ㄱ자 금속 테
    y=1.4; stone(E3,1,zb,T-zb-.35,26.35,34.6,[(28.2,28.85),(31.4,32.05)],3.4,18.3,y,yr=.2)
    for q in(28.525,31.725): F.cw(E3,1,Z0+1.,q-.32,q+.32,[(i*1.65,(i+1)*1.65,'v') for i in range(9)]+[(14.85,14.9,'v')] if 0 else [(i*1.655,(i+1)*1.655,'o' if i%3==1 else 'v') for i in range(9)],.64,y-.14,[(0,99,(.85,.6))],**{**CW,**dict(blinds=0,opens=.1)}); [K.put(K.room('corr',3.2,2),E3.mx(q,Z0+f*4,y-.2),b_,f,'room',.5,lit=(.85,.6)) for f in range(4)]
    a,b=uvof(E3,26.36,y),uvof(E3,26.36,0.); e=E_(*b,*a); stone(e,1,zb,T-zb-.35,0,e.L); a,b=uvof(E3,34.95,y+.35),uvof(E3,34.95,0.); e=E_(*a,*b); F.stone(e,1,Z0+zb,T-zb+.35,0,e.L,(),0,0,'ep_met',.2,None,1.6); F.bar(E3,4,Z0+T-.35,26.2,34.95,.72,y+.35,-.3,'ep_met',1.45)
    K.put(K.cached(('epcm',),lambda k:[k.cb(-.17,.17,-1.7,.0,i*1.47+.004,(i+1)*1.47-.004,'ep_met',.006) for i in range(14)],origin=''),E3.mx(34.78,Z0+zb,y+.35),b_,2,'panel',.5)
    for E,a,c,y0 in((E3,0,26.,0.),(E3,35.,42.,0.),(E0,0,10.,-.5)): F.bar(E,4,Z0+T,a,c,.06,.03+y0,-.38+y0,'k_steelr',3.,'roof')
    # 드문드문 박힌 띠돌, 홈통
    for z in(3.72,7.72,11.72,15.62,5.9,13.9):
        s=3.4+r.random()*2
        while s<41: w=r.choice((1.25,1.25,2.5,2.5,3.75)); (s+w<25.9 or s>35.1 and s+w<41.9) and all(not(s-.1<c+q and c-q<s+w+.1) or z in(3.72,7.72,11.72,15.62) for c,q in ST+[(37.2,.5),(40.2,.5)]) and (z>4 or s>10.5) and belt(E3,z-.02,s,s+w,.3); s+=w+r.uniform(1.6,5.)
    for z,a,c in((3.72,1.,3.5),(7.72,5.6,9.4),(11.72,.6,1.6),(11.72,6.,8.4),(15.62,3.2,6.6)): belt(E0,z,a,c,.3,-.5)
    for s in(.55,6.55,10.9,15.4,22.,25.5,36.,41.4): pipe(E3,s,0.)
def uvof(E,s,y=0.): p=E.p(s,y); return F.uv2(float(p[0]),float(p[1]))
def pipe(E,s,y,z0=-1.9,z1=16.9):
    def fn(k):
        h=z1-z0; k.rod((0,.09,0),(0,.09,h),.05,M['k_galv'],12); k.cb(-.12,.12,.0,.2,h-.02,h+.22,'k_galv',.01); [k.cb(-.07,.07,-.0,.15,z,z+.03,'k_galv',.004) for z in np.arange(.8,h,1.9)]
    K.put(K.cached(('eppp',W(z1-z0)),fn,True,''),E.mx(s,Z0+z0,y),b_,1,'panel',.5)
def slabs():
    P=[(.55,.4),(OA-.1,.4),(OA-.1,5.5),(OB+.1,5.5),(OB+.1,.6),(42.,.6),(42.,5.3),(41.3,5.3),(41.3,17.6),(40.5,17.6),(40.5,20.3),(38.9,20.3),(38.9,27.7),(.55,27.7)]; Q=[(.55,.4),(42.,.6),(42.,5.3),(41.3,5.3),(41.3,17.6),(40.5,17.6),(40.5,20.3),(38.9,20.3),(38.9,27.7),(.55,27.7)]
    plate(P,3.98,4.33,'k_conc',1); plate(P,7.98,8.33,'k_conc',2); plate(Q,12.15,12.33,'k_conc',3); plate(Q,11.75,12.16,'k_conc',3) if 0 else None
    plate([(2.9,2.3),(39.4,2.3),(39.4,27.6),(2.9,27.6)],-.35,.02,'k_conc',0)
    for z0,z1,f in((.05,3.9,0),(4.35,7.9,1),(8.35,11.6,2),(12.35,16.2,3)): plate([(9.6 if f==0 else 7.2,9.2),(33.5,9.2),(33.5,20.8),(9.6 if f==0 else 7.2,20.8)],z0,z1,'k_dark',f,'core',name='epc')
# ================================================================ 옥상
def roof(E0,E1,E2,E3):
    f=4; z=ZR; plate([(.6,.35),(42.2,.35),(42.2,27.8),(.6,27.8)],z-.4,z,'ep_roof',f,'slab',name='epr')
    # 난간벽 안쪽
    for P,h in(([(.3,.2),(42.3,.2),(42.3,.42),(.3,.42)],TOP-.05),([(.3,.4),(.52,.4),(.52,17.7),(.3,17.7)],TOP-.05),([(.66,17.7),(.9,17.7),(.9,27.8),(.66,27.8)],18.2),([(.9,27.5),(42.2,27.5),(42.2,27.72),(.9,27.72)],18.2),([(42.,.42),(42.22,.42),(42.22,5.2),(42.,5.2)],TOP-.05),([(41.2,5.2),(41.4,5.2),(41.4,7.05),(41.2,7.05)],17.55),([(42.,7.05),(42.22,7.05),(42.22,17.8),(42.,17.8)],17.58),([(40.4,20.2),(40.62,20.2),(40.62,17.8),(40.4,17.8)],16.7),([(42.,20.4),(42.22,20.4),(42.22,27.5),(42.,27.5)],18.85),([(.3,17.5),(.9,17.5),(.9,17.72),(.3,17.72)],18.4)): plate(P,z-.1,h,'ep_st',f,'roof',name='epw')
    F.bar(E2,4,Z0+TOP,0,5.2,.05,.47,-.35,'ep_met',2.6,'roof'); plate([(41.2,20.2),(42.45,20.2),(42.45,20.42),(38.8,20.42),(38.8,20.2)],z,18.85,'ep_st',f,'roof',name='epw')
    # ㄷ자 화단: 낮은 금속 테, 흙, 초화
    o=[(6.7,6.5),(28.8,6.5),(28.8,18.),(23.3,18.),(23.3,9.7),(12.6,9.7),(12.6,18.),(6.7,18.)]
    with F.site(b_,Z0+z): L.flat(o,'k_brown',.30,40.); L.sweep(o,[(-.06,-.02),(.08,-.02),(.08,.40),(-.06,.40)],'ep_st',0,1.5,True); [L.P(K.furniture()[i%3],u,v,0,a) for i,(u,v,a) in enumerate(((14.6,11.,0),(21.2,11.,0),(14.8,16.2,1.57)))]; [L.P(L.bollard(),u,v) for u,v in((12.0,19.2),(23.8,19.2),(5.8,5.6),(29.8,5.6))]
    r=random.Random(3)
    for a in([(6.9,6.7),(28.6,6.7),(28.6,9.5),(6.9,9.5)],[(6.9,9.5),(12.4,9.5),(12.4,17.8),(6.9,17.8)],[(23.5,9.5),(28.6,9.5),(28.6,17.8),(23.5,17.8)]):
        for p in L.poisson(L.ccw(a),1.05,len(a)+int(a[0][0]),.35):
            kd=r.choice(('azalea','azalea','azaler','lirio','reed')); q=dict(azalea=(.55,.62),azaler=(.55,.56),lirio=(.4,),reed=(.5,1.5))[kd]; K.put(L.plant(kd,r.randrange(3),*q),P_(p[0],p[1],Z0+z+.27)@Matrix.Rotation(r.random()*6,4,'Z')@Matrix.Scale(r.uniform(.55,.95)*(.6 if kd=='reed' else 1),4),b_,f,'tree',.5)
    for i,(u,v) in enumerate(((8.6,16.),(9.2,8.2),(26.2,8.),(26.6,15.6),(17.8,8.1))): F.tr('maple' if i%2 else 'bansong',u,v,.62,b_,Z0+z+.3,leaf='l_leafr' if i==1 else None)
    # 주황 퍼걸러와 나무 데크
    def pg(k):
        w,d,H=5.6,4.2,2.7
        for x in(-w/2+.1,0,w/2-.1):
            for y in(-d/2+.1,d/2-.1): k.cb(x-.07,x+.07,y-.07,y+.07,0,H,'ep_perg',.008)
        for y in(-d/2+.1,d/2-.1): k.cb(-w/2-.2,w/2+.2,y-.06,y+.06,H,H+.2,'ep_perg',.008)
        for x in np.arange(-w/2-.1,w/2+.15,.34): k.cb(x-.03,x+.03,-d/2-.25,d/2+.25,H+.2,H+.34,'ep_perg',.005)
    K.put(K.cached(('eppg',),pg,origin=''),P_(17.95,13.4,Z0+z),b_,f,'roof',.5); K.put(K.cached(('epdk',),lambda k:[k.cb(-3.1,3.1,-2.4+i*.145,-2.4+i*.145+.138,.03,.06,'k_deck',.003) for i in range(33)],origin=''),P_(17.95,13.4,Z0+z),b_,f,'roof',.5)
    # 계단탑 상자
    u0,u1,v0,v1=7.,16.,22.,27.95; P=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]; h=3.1; plate([(u0+.05,v0+.05),(u1-.05,v0+.05),(u1-.05,v1-.05),(u0+.05,v1-.05)],z,z+h,'k_sealL',f,'roof',name='epst'); ee=chain(P,True)
    for e in ee: stone(e,f,z,h+.35,0,e.L,(),0,0,.02,k='roof')
    plate([(u0+.1,v0+.1),(u1-.1,v0+.1),(u1-.1,v1-.1),(u0+.1,v1-.1)],z+h,z+h+.06,'ep_roof',f,'roof',name='epst'); [F.bar(e,f,Z0+z+h+.35,0,e.L,.06,.05,-.3,'k_steelr',3.,'roof') for e in ee]
    K.put(K.cached(('eprd',),lambda k:(k.ring(-.95,.95,0,2.2,.06,-.02,.07,'ep_win'),[k.cb(-.89+q*.9,-.01+q*.9,.0,.05,.02,2.14,'k_steelr',.004) for q in(0,1)],k.cb(-.15,-.07,.05,.10,1.0,1.03,'k_sus',.003),k.cb(-1.2,1.2,.0,1.1,2.4,2.5,'ep_met',.006)),origin=''),ee[0].mx(6.6,Z0+z,.04),b_,f,'roof',.5)
    # 설비, 배수구, 피뢰침, 점검 사다리
    for i in range(4): K.put(F.odu(),P_(19.2+i*1.7,25.6,Z0+z+.12),b_,f,'roof',.5)
    K.put(K.cached(('eppad',),lambda k:k.cb(-3.6,3.6,-.9,.9,0,.12,'k_conc',.01),origin=''),P_(21.75,25.6,Z0+z),b_,f,'roof',.5); [K.put(K.vent(),P_(u,v,Z0+z),b_,f,'roof',.5) for u,v in((30.5,24.6),(4.2,24.),(36.5,12.))]; [K.put(K.mast(2.6),P_(u,v,Z0+18.3),b_,f,'roof',.5) for u,v in((.5,.3),(42.1,.4),(42.1,27.6),(1.,27.6),(11.5,27.6))]
    for u,v in((3.,1.2),(15.,1.2),(27.,1.2),(39.,1.2),(5.5,26.8),(18.,26.9),(29.,26.9),(37.,26.9),(1.6,10.)): K.put(F.drainpipe(),P_(u,v,Z0+z),b_,f,'roof',.5)
    e=E_(40.6,20.1,40.6,17.9); vrail(E2,16.6,17.9,20.1,1.05,-.2,4)
def signs(E1,E3):
    """지붕 띠의 파란 글자(EPIS 와 깃발 모양, 기관 이름), 뒷면의 남색 글자"""
    ft='/usr/share/fonts/truetype/nanum/NanumSquareEB.ttf'; T,H,SL=.215,1.02,.20
    def stroke(k,x0,pts,t=T,r=.20,mt='ep_blue',d=.075,sl=SL):
        """둥근 모서리의 굵은 선 하나를 두께 있는 글자 획으로 만든다(글자 좌표 x 오른쪽, z 위)"""
        q=[np.array(p,float) for p in pts]; C=[q[0]]
        for a,b,c in zip(q,q[1:],q[2:]):
            u,v=(a-b)/np.linalg.norm(a-b),(c-b)/np.linalg.norm(c-b); C+=[(1-f)**2*(b+u*r)+2*f*(1-f)*b+f*f*(b+v*r) for f in np.linspace(0,1,7)]
        C=np.array(C+[q[-1]]); g=np.gradient(C,axis=0); g[0]=C[1]-C[0]; g[-1]=C[-1]-C[-2]; g/=np.linalg.norm(g,axis=1)[:,None]; n=np.c_[-g[:,1],g[:,0]]*t/2; m=len(C); P=[(*(p+e),y) for y in(d,-d) for p,o in zip(C,n) for e in(o,-o)]
        k.add([(-(x0+x+sl*z),y,z) for x,z,y in P],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(m-1)]+[(2*i+e,2*i+2+e,2*m+2*i+2+e,2*m+2*i+e) for i in range(m-1) for e in(0,1)]+[(0,1,2*m+1,2*m),(2*m-2,2*m-1,4*m-1,4*m-2)],mt)
    def logo(k):
        h,w,t=H,.98,T; a,b=t/2,h-t/2
        stroke(k,0,[(w,b),(a,b),(a,a),(w-.05,a)]); stroke(k,0,[(a,h/2),(w-.06,h/2)],t*.86); x=w+.16
        stroke(k,x,[(a,0),(a,b),(w-a,b),(w-a,h*.40),(a+.12,h*.40)],r=.19); x+=w+.14
        stroke(k,x,[(a,0),(a,h)]); x+=t+.17
        stroke(k,x,[(w,b),(a,b),(a,h/2),(w-a,h/2),(w-a,a),(0,a)],t*.95,.15); x+=w
        # 글자 위 깃발: 깃대에서 솟아 오른쪽으로 말려 내려오는 초승달 꼴. 바깥은 주황, 안쪽은 초록, 사이는 흰 선
        F0=np.array([(.0,.50),(.24,.70),(.56,.70),(.84,.46),(.92,.10)]); f=np.linspace(0,4,25); C=np.c_[np.interp(f,range(5),F0[:,0]),np.interp(f,range(5),F0[:,1])]
        for _ in range(6): C[1:-1]=(C[:-2]+2*C[1:-1]+C[2:])/4
        g=np.gradient(C,axis=0); g/=np.linalg.norm(g,axis=1)[:,None]; n=np.c_[-g[:,1],g[:,0]]; u=f/4; W_=.47*np.clip(np.minimum(u*7+.35,(1-u)*2.1),0,1); fx=x-.62; C=C*1.22; mid=.62-.55*u
        for lo,hi,mt,y in((-.5+0*u,.5-mid-.05,'ep_grn',.05),(.5-mid,.5+0*u,'ep_org',.05),(-.56+0*u,.56+0*u,'ep_flagw',.035)):
            V=[(-(fx+c[0]+e[0]*q*w_),y_,H+.02+c[1]+e[1]*q*w_) for y_ in(y,y-.03) for c,e,w_,a_,b__ in zip(C,n,W_,lo,hi) for q in(a_,b__)]; m=len(C)
            k.add(V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(m-1)]+[(2*i+e,2*i+2+e,2*m+2*i+2+e,2*m+2*i+e) for i in range(m-1) for e in(0,1)],mt)
        k.rod((-(fx+.0),.03,H-.08),(-(fx-.02),.03,H+.68),.022,M['ep_win'],8)
        for q in(.5,1.6,2.35,3.1): k.cb(-q-.02,-q+.02,-.40,-.06,.30,.36,'ep_rail',.003)                                 # 벽에 붙드는 받침대
    K.put(K.cached(('eplogo',),logo,origin=''),E1.mx(1.55,Z0+17.72,.60),b_,4,'panel',.1)
    F.text('농림수산식품교육문화정보원',.98,'ep_blue',F.signmx(E1,6.15,Z0+17.76,.58),b_,4,.06,font=ft,track=1.09); F.text('농림수산식품교육문화정보원',.86,'ep_navyd',F.signmx(E3,2.9,Z0+16.95,.05),b_,3,.03,font=ft,track=1.05)
# ================================================================ 바깥 공간
def marks(Q,mt='l_line',w=.12,name='ep_mk',dz=.022):
    """바닥에 그은 선들. Q=[(u0,v0,u1,v1[,폭])]. 땅 기울기를 따라 1 m 마다 나눈다"""
    k=K.Kit(); c=np.mean([(q[0]+q[2])/2 for q in Q]),np.mean([(q[1]+q[3])/2 for q in Q]); g=G(float(c[0]),float(c[1]))
    for q in Q:
        a,b=np.array(q[:2],float),np.array(q[2:4],float); d=np.linalg.norm(b-a); t=(b-a)/d; n=np.array([-t[1],t[0]])*(q[4] if len(q)>4 else w)/2; m=max(1,round(d/1.))
        for i in range(m): p,e=a+t*d*i/m,a+t*d*(i+1)/m; k.quad([(*(x-c),G(*x)-g+dz) for x in(p-n,e-n,e+n,p+n)],mt)
    K.put(k.mesh(name,origin=''),P_(c[0],c[1],g),b_,0,'land',.5)
def yard():
    F.pcol(ea='#8a8a88',eb='#838382',ec='#919190',ed='#4c4e52',ee='#c2c1bc',ef='#585a5e',eg='#94826f',eh='#a3907b'); r=random.Random(21); an=math.atan(-.2005)
    def dots(I,J,n=8):                                                                   # 흰 블록은 2.4 m 칸마다 하나씩, 자리는 칸마다 다르다
        h=((I//n)*73856093^(J//n)*19349663)&0x7fffffff; return (I%n==h%n)&(J%n==(h//97)%n)&(h%11<9)
    def plaza(S,T,I,J,rs):
        q=S-.2005*T; n=np.floor((q-1.2)/6.2).astype(int); k=np.mod(q-1.2,6.2); x=rs.rand(len(S)); a=np.where(dots(I,J),'ee',np.where(x<.25,'ec',np.where(x<.6,'eb','ea'))); cr=(np.abs(T+.2005*S+9.2+(n%3)*2.6)<.3)&((n*5+2)%4<2); return np.where(((k<.9)|cr)&(S>-1.2),np.where(x<.35,'ef','ed'),a)
    walk=lambda S,T,I,J,rs:(lambda x:np.where(dots(I,J),'ee',np.where(x<.25,'ec',np.where(x<.6,'eb','ea'))))(rs.rand(len(S)))
    tan=lambda S,T,I,J,rs:np.where(rs.rand(len(S))<.4,'eg','eh')
    PL=[(1.6,-.9),(13.0,-.9),(14.1,-1.6),(14.5,-2.9),(13.9,-4.2),(12.4,-4.9),(3.2,-4.9),(1.6,-4.3),(1.0,-3.0)]; PL=L.rnd(PL,1.2,5)                                         # 정문 서쪽의 둥근 화단
    B1=[(15.6,-7.9),(29.6,-8.6),(29.8,-13.2),(27.6,-13.9),(16.6,-12.4)]; B2=[(29.4,-3.4),(42.6,-3.4),(42.6,-6.4),(29.4,-6.0)]; B3=[(31.6,-12.6),(44.4,-15.4),(56.,-17.6),(55.4,-21.4),(43.,-18.7),(31.4,-15.9)]; B4=[(45.4,-9.4),(60.6,-9.4),(62.6,-18.2),(59.,-18.9),(46.,-13.6)]; beds=[B1,B2,B3,B4]
    with gsite():
        L.pave(OUT[1:-1]+[(66.8,SO(66.8)),(66.8,SW(66.8)+.05),(SE(-8.6)-.1,-8.6),(43.2,-8.6),(43.2,-.4),(39.4,.7),(20.6,1.6),(14.4,2.3),(2.75,2.3),(2.75,17.8),(-.4,17.8),(-.6,-.5)],plaza,.3,.3,.5,an,z=.018)
        L.pave([(-8.1,-7.4),(-.6,-.5),(-.4,17.8),(-.4,28.),(-8.1,31.)],walk,.3,.3,.5,0.,z=.016); L.pave([(-7.6,31.),(-.4,28.),(1.6,31.4),(1.6,44.4),(-4.9,44.4),(-4.9,36.),(-7.6,36.)],walk,.3,.3,.5,0.,z=.016); L.pave([(1.6,38.6),(29.6,38.6),(29.6,44.4),(1.6,44.4)],tan,.2,.2,.5,0.,z=.016)
        L.pave([(43.4,20.4),(48.6,20.4),(48.9,28.6),(46.,31.),(42.55,31.),(42.55,28.2),(42.55,20.4)],walk,.3,.3,.5,0.,z=.10); L.pave([(-.3,28.15),(42.5,28.15),(42.5,30.4),(-.3,30.4)],walk,.3,.3,.5,0.,z=.05)
        # 주차장, 뒤쪽 길
        L.flat([(39.45,.75),(43.2,-.4),(43.2,-8.55),(59.9,-8.55),(59.9,30.6),(39.45,30.6)],'l_asph',.012,2.5); L.flat([(1.6,30.4),(62.,30.4),(62.,38.4),(1.6,38.4)],'l_asph',.012,2.5); L.flat([(29.6,38.3),(61.,38.3),(61.,44.4),(29.6,44.4)],'l_asph',.012,2.5)
        L.curb([(43.3,20.3),(48.7,20.3),(49.0,28.7),(46.1,31.1),(42.6,31.1)],.15,.12,'l_gl',False,z=.02); L.curb([(43.3,-.4),(43.3,-8.6),(59.9,-8.6)],.15,.12,'l_gl',False,z=.02); L.curb([(60.,-8.6),(60.,29.6)],.15,.14,'l_gl',False,z=.02); L.curb([(-.3,30.45),(42.6,30.45)],.15,.10,'l_gl',False,z=.02); L.curb([(1.6,38.5),(29.6,38.5),(29.6,44.4),(61.,44.4)],.15,.10,'l_gl',False,z=.02)
        L.curb([*OUT[:-1],(20.,SO(20.)),(42.,SO(42.)),(66.8,SO(66.8))],.20,.04,'l_gl',False,z=.012)      # 공공 보도와 만나는 자리의 화강석 띠
        # 화단 바탕과 경계석
        for i,p in enumerate(beds): L.flat(p,'k_lawnk',.045,1.5); L.curb(p,.12,.10,'l_gl')
        for p in STR: L.flat(p,'k_lawnk',.045,1.5); L.curb(p,.10,.08,'l_gl')
        L.flat([(60.1,-8.6),(SE(-8.6)-.05,-8.6),(SE(29.8)-.05,29.8),(60.1,29.8)],'k_lawnk',.03,1.5)
        L.drain(14.8,-2.6,42.8,-2.6,.02); [L.P(L.manhole(),u,v,.022) for u,v in((52.,6.),(51.,33.6),(18.,-15.8),(-4.,8.))]
        [L.P(L.backbench(),u,v,.02,a) for u,v,a in((18.6,-14.6,math.pi+an),(22.4,-15.4,math.pi+an),(36.5,-10.6,an),(40.4,-11.4,an))]; [L.P(L.lamp(4.6,1),u,v,.0,a) for u,v,a in((12.6,-9.6,-1.2),(30.6,-9.8,-1.6),(47.6,-15.6,-1.6),(-4.6,3.),(-4.6,19.)) if 1] if 0 else [L.P(L.lamp(4.8,1),u,v,.0,a) for u,v,a in((22.8,-7.7,-1.6),(30.7,-10.2,-1.6),(45.2,-15.,-1.6),(-3.6,6.,3.1),(-3.6,21.,3.1),(60.6,3.,3.1),(60.6,20.,3.1),(30.,38.9,-1.57))]
        L.P(L.bin_(),25.6,-15.7,.02,an); [L.P(F.bollard(),u,v,.02) for u,v in((15.2,-4.4),(20.6,-4.4),(25.8,-4.4))]
        [L.P(flag(i),36.6+i*1.7,-4.6,.05,.0) for i in range(3)]
        for u,v in((49.9,-18.5),(9.,-9.),(9.,-14.5)): pass
    # 둥근 화단: 낮은 석재 담
    with F.site(b_,Z0): L.flat(PL,'l_soil',.42,40.); L.sweep(PL,[(-.30,-.6),(.0,-.6),(.0,.50),(-.30,.50)],'ep_st',0,1.1,True); L.flat(L.ccw([(p[0]*.96+.3,p[1]*.9-.3) for p in PL]),'k_lawnk',.425,40.)
    stonesign(); planting(PL,beds,r); lot(r)
STR=[[(-4.4,-4.4),(-2.4,-4.4),(-2.4,1.6),(-4.4,1.6)],[(-4.4,3.6),(-2.4,3.6),(-2.4,10.),(-4.4,10.)],[(-4.4,12.),(-2.4,12.),(-2.4,18.6),(-4.4,18.6)],[(-4.4,20.6),(-1.2,20.6),(-1.2,27.4),(-4.4,27.4)]]                      # 북서쪽 넓은 보도의 띠 화단
def stonesign():
    """정문 서쪽 화단의 큰 돌 표지석: 앞면을 갈아 낸 둥근 네모꼴 자연석과 받침돌 둘. 글자는 앞면에 얕게 앉힌다"""
    if 'ep_rock' not in M: L.granite('ep_rock','#a7a39b','#b3aea5',26.,.74,.25,.22,.7)
    FY=.36
    def boulder(k):
        import bmesh
        bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=6,radius=1.); V=[]
        for v in bm.verts:
            p=np.array(v.co); q=p*(np.abs(p)**3.4).sum()**(-1/3.4); N_=noise.noise(Vector(p*1.3+Vector((3.1,.7,1.9))))*.13+noise.noise(Vector(p*3.4))*.045+noise.noise(Vector(p*11.))*.010; q=q*(1+N_)*np.array((1.02,.52,.80)); q[0]+=.10*q[2]; q[0]*=1-.10*max(q[2],0)
            if q[1]<-FY: q[1]=-FY+.05*noise.noise(Vector((q[0]*2.,q[2]*2.,4.)))*.12                                  # 갈아 낸 앞면
            V.append(tuple(q))
        bm.verts.index_update(); k.add(V,[tuple(v.index for v in f.verts) for f in bm.faces],'ep_rock'); bm.free()
    me=K.cached(('epmon',),boulder,True,''); u,v,z=4.4,-3.05,Z0+1.52; me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); K.put(me,P_(u,v,z),b_,0,'land',.5)
    for a,c,q,sd,sc in((-.62,-.02,.3,2,.62),(.66,.04,-.5,3,.60),(1.35,-.28,1.2,5,.34)): K.put(L.rock(sd,4,(1.,.72,.62),.20,'ep_rock',5),P_(u+a,v+c,Z0+.36)@Matrix.Rotation(q,4,'Z')@Matrix.Scale(sc,4),b_,0,'land',.5)
    e=chain([(0,0),(BU,0)])[0]; [F.text(q,c,'k_dark',F.signmx(e,u,z+dz,-v+FY+.004),b_,0,.008,align='CENTER') for q,c,dz in(('농림수산식품',.215,.10),('교육문화정보원',.215,-.24))]
def flag(i):
    """국기, 기관기 둘. 천은 바람에 조금 접혀 늘어진다. 무늬는 천의 곡면 위에 얇게 얹는다"""
    w,h=1.5,1.0
    def P(x,z,y=0.):                                                                    # 천 위의 점: x 0..w 깃대에서, z 0..h 아래에서
        a=x/w; return (.05+x*.93,.13*math.sin(a*5.2+i*1.3)*(.25+a)+y,6.42+z-.26*a**1.6)
    def fn(k):
        k.lathe((0,0,0),[(.15,0),(.15,.05),(.055,.09),(.05,3.),(.028,7.6),(.045,7.64),(.0,7.72)],M['k_sus'],14); n,m=16,6
        def patch(F_,nu,nv,mt,y): k.add([P(*F_(a/nu,b/nv),y) for a in range(nu+1) for b in range(nv+1)],[(a*(nv+1)+b,a*(nv+1)+b+1,(a+1)*(nv+1)+b+1,(a+1)*(nv+1)+b) for a in range(nu) for b in range(nv)],mt)
        patch(lambda a,b:(a*w,b*h),n,m,'ep_flagw',0.); c=(w/2,h/2); R=h/4; an=-math.atan2(2,3)
        for y in(-.004,.004):
            if i==0:
                rot=lambda x,z:(c[0]+x*math.cos(an)-z*math.sin(an),c[1]+x*math.sin(an)+z*math.cos(an)); mid=lambda x:(1 if x<0 else -1)*math.sqrt(max(0.,(R/2)**2-(abs(x)-R/2)**2))      # 태극의 물결 선
                X=lambda a:-R*math.cos(a*math.pi); top=lambda x:math.sqrt(max(0.,R*R-x*x))
                patch(lambda a,b:rot(X(a),-mid(X(a))+(top(X(a))+mid(X(a)))*b),24,4,'ep_red',y); patch(lambda a,b:rot(X(a),-top(X(a))+(top(X(a))-mid(X(a)))*b),24,4,'ep_navy',y)
                for sx,sz,br in((-1,1,(0,0,0)),(1,1,(1,0,1)),(-1,-1,(0,1,0)),(1,-1,(1,1,1))):               # 건 감 리 곤
                    g=math.atan2(sz*2,sx*3); D=R*1.95
                    for q in range(3):
                        d=D+(q-1)*R*.27
                        for u0,u1 in(((-.5,-.04),(.04,.5)) if br[q] else ((-.5,.5),)): patch(lambda a,b:(c[0]+math.cos(g)*(d+(a-.5)*R*.17)-math.sin(g)*(u0+(u1-u0)*b)*R,c[1]+math.sin(g)*(d+(a-.5)*R*.17)+math.cos(g)*(u0+(u1-u0)*b)*R),1,3,'ep_blk',y)
            else: patch(lambda a,b:(w*(.30+.40*a),h*(.36+.24*b+.05*math.sin(a*5))),8,2,('ep_blue','ep_blue','ep_grn')[i],y); patch(lambda a,b:(w*(.56+.16*a),h*(.66+.07*b+.05*math.sin(a*4))),6,1,'ep_org',y)
    return K.cached(('epflg',i),fn,True,'')
def planting(PL,beds,r):
    B1,B2,B3,B4=beds; tr=lambda k,u,v,s=1.,l=None,z=None,**q:F.tr(k,u,v,s,b_,z,leaf=l,**q)
    for i,p in enumerate(beds): F.turf(p,b_,(),3.,.05,.75,i)
    for i,p in enumerate(STR): F.turf(p,b_,(),2.,.05,1.,9+i)
    # 둥근 화단: 철쭉과 억새, 배롱나무처럼 낮게 갈라진 나무 셋
    for p in L.poisson(L.ccw(PL),.72,2,.42):
        kd=r.choice(('azalea','azalea','azalea','reed','lirio')); q=dict(azalea=(.55,.62),lirio=(.4,),reed=(.5,1.5))[kd]
        if abs(p[0]-4.4)<1.6 and p[1]<-2.5: continue
        K.put(L.plant(kd,r.randrange(3),*q),P_(p[0],p[1],Z0+.40)@Matrix.Rotation(r.random()*6,4,'Z')@Matrix.Scale(r.uniform(.75,1.05)*(.62 if kd=='reed' else 1),4),b_,0,'tree',.5)
    [tr('maple',u,v,s,l,Z0+.42) for u,v,s,l in((8.0,-2.6,.86,None),(10.9,-3.2,.92,None),(13.2,-2.3,.8,None))]
    # 광장 화단
    for k,u,v,s in(('fringe',17.4,-10.2,.82),('pine',20.6,-11.4,.62),('fringe',23.6,-9.8,.88),('pine',26.2,-12.2,.66),('maple',28.4,-10.4,.95),('bansong',18.9,-11.9,.8)): tr(k,u,v,s)
    for k,u,v,s in(('pine',31.4,-4.8,.52),('maple',34.4,-5.,.8),('fringe',41.4,-5.2,.66)): tr(k,u,v,s)
    for k,u,v,s in(('fringe',33.8,-14.6,.86),('fringe',39.6,-15.9,.9),('pine',44.2,-17.1,.7),('zelkova',49.2,-18.,.62),('fringe',53.8,-19.4,.86)): tr(k,u,v,s)
    for k,u,v,s in(('zelkova',49.2,-11.6,.7),('zelkova',55.,-12.4,.78),('fringe',59.4,-15.6,.95),('maple',52.2,-13.8,1.)): tr(k,u,v,s)
    for u,v,s in((-2.2,-9.8,.60),(10.4,-11.4,.58),(37.4,-22.2,.74),(47.6,-24.4,.78),(58.,-25.8,.8)): pit(u,v,s)
    F.shrubs([(16.4,-8.4),(29.,-9.),(29.2,-10.2),(16.6,-9.6)],'azalea',1.0,b_,.25,seed=2,drift=-.05); F.shrubs(B2,'azalea',.95,b_,.3,seed=3,drift=-.1); F.shrubs(B3,'azalea',1.15,b_,.2,seed=4,drift=.05); F.shrubs(B4,'azalea',1.1,b_,.2,seed=5,drift=-.05); F.shrubs([(46.,-10.),(60.,-10.),(60.6,-13.),(47.,-12.)],'reed',1.5,b_,0,(.5,.8),6,drift=.1)
    # 북서쪽 띠 화단과 가로수
    for i,(u,v) in enumerate(((-3.4,-2.6),(-3.4,5.4),(-3.4,8.8),(-3.4,14.),(-3.4,17.4),(-2.8,23.),(-2.8,26.6))): tr('fringe' if i%3 else 'zelkova',u,v,.8 if i%3 else .56)
    for i,p in enumerate(STR): F.hedge([(p[0][0]+.45,p[0][1]+.3),(p[0][0]+.45,p[2][1]-.3)],.7,.5,b_,i)
    # 주차장 바깥 띠: 생울타리와 나무
    F.hedge([(61.0,-8.),(61.0,28.8)],.8,.9,b_,3); [tr(k,SE(v)-1.0 if v<8 else 61.9,v,s) for k,v,s in(('fringe',-4.,.8),('zelkova',2.6,.66),('fringe',9.,.8),('fringe',16.,.76),('zelkova',22.6,.62))]
def pit(u,v,s):
    """보도 위 나무: 사각 흙 자리와 지주목"""
    with gsite(): L.flat([(u-.7,v-.7),(u+.7,v-.7),(u+.7,v+.7),(u-.7,v+.7)],'l_soil',.03,4.); L.curb([(u-.7,v-.7),(u+.7,v-.7),(u+.7,v+.7),(u-.7,v+.7)],.1,.05,'l_gm',z=.01)
    F.tr('zelkova' if int(u)%2 else 'fringe',u,v,s,b_)
def lot(r):
    """주차 칸, 차, 차단기, 보도 끝의 쇠울타리"""
    Q=[]; A=(43.5,48.4); V0=-8.2
    for i in range(9): v=V0+2.5*i; Q.append((A[0],v,A[1],v))                                                                   # 건물 쪽 줄(앞 여덟 칸)
    for i in range(16): v=-8.2+2.5*i; v<29.8 and Q.append((54.8,v,59.8,v))
    Q+=[(48.4,12.1,48.4,19.9)];
    for i in range(12): u=30.9+2.5*i; Q.append((u,39.2,u,44.2))
    marks(Q); H=[(A[0]+.06,12.1+3.9*i+.12,A[1]-.06,12.1+3.9*i+.12) for i in range(3)]; marks([(43.6,14.05,48.3,14.05,3.55),(43.6,17.95,48.3,17.95,3.55)],'ep_hand',name='ep_mh',dz=.018); marks([(44.3,14.05,46.4,14.05,.25),(45.3,13.4,45.3,14.7,.22),(44.3,17.95,46.4,17.95,.25),(45.3,17.3,45.3,18.6,.22)],'l_line',name='ep_mw',dz=.026)
    marks([(51.6,-6.,51.6,-3.2,.16),(51.6,24.,51.6,21.2,.16),(8.,34.2,60.,34.2,.12)],'l_line',name='ep_ma')
    st=K.cached(('epws',),lambda k:(k.cb(-.07,.07,-.85,.85,.0,.11,'l_rubber',.02),[k.b(-.072,.072,a-.09,a+.09,.02,.111,'l_yel') for a in(-.6,-.2,.2,.6)]),origin='')
    def bay(u,v,ang,p,wu):
        K.put(st,P_(wu,v,G(wu,v)+.01),b_,0,'land',.5)
        if r.random()<p: F.car(u,v,ang+(math.pi if r.random()<.35 else 0),G(u,v)+.012,r,b_)
    for i in range(8): (0<=i) and bay(45.95,V0+2.5*(i+.5),math.pi,.0 if abs(V0+2.5*(i+.5)+.7)<1.2 or abs(V0+2.5*(i+.5)-6.2)<1.2 else .82,43.9)
    for i in range(15): bay(57.2,-8.2+2.5*(i+.5),0.,.62,59.3)
    for i in range(11): u=30.9+2.5*(i+.5); K.put(st,P_(u,43.7,G(u,43.7)+.01)@Matrix.Rotation(math.pi/2,4,'Z'),b_,0,'land',.5); r.random()<.72 and F.car(u,41.8,math.pi/2+(math.pi if r.random()<.4 else 0),G(u,41.8)+.012,r,b_)
    for u,v in((44.6,26.6),(47.,26.8)): pass
    # 차단기와 정산기(북동쪽 어귀)
    def gate(k): k.cb(-.2,.2,-.17,.17,0,1.12,'ep_met',.01); k.cb(-.21,.21,-.18,.18,1.12,1.16,'l_dgr',.006); k.at(Matrix.Translation((0,.2,.95))@Matrix.Rotation(-1.32,4,'Y')); [k.cb(i*.5,(i+1)*.5-.002,-.02,.02,-.05,.05,'l_red' if i%2 else 'k_white',.003) for i in range(7)]; k.at()
    with gsite(): L.P(K.cached(('epgate',),gate,True,''),54.4,31.9,.02,math.pi/2); L.P(K.cached(('epkio',),lambda k:(k.cb(-.24,.24,-.2,.2,0,1.35,'l_dgr',.012),k.cb(-.18,.18,-.206,-.2,.85,1.2,'k_dark',.003)),origin=''),53.7,31.6,.02,0.)
    cone=K.cached(('epcn',),lambda k:(k.lathe((0,0,0),[(.12,0),(.12,.03),(.045,.05),(.042,.72),(.0,.74)],M['ep_org'],14),k.lathe((0,0,.42),[(.0455,0),(.0455,.08)],M['k_white'],14),k.lathe((0,0,.57),[(.0455,0),(.0455,.08)],M['k_white'],14)),True,''); [K.put(cone,P_(u,v,G(u,v)+.02),b_,0,'rail',.5) for u,v in((60.8,31.4),(58.8,31.6),(56.9,31.8))]
    for a,c in((1.4,29.),(33.,60.)):                                                          # 차도 쪽 풀 띠와 그 안의 쇠울타리
        q=[(a,SW(a)-1.95),(c,SW(c)-1.95),(c,SW(c)-2.8),(a,SW(a)-2.8)]
        with gsite(): L.flat(q,'k_lawnk',.075,1.5); L.curb(q,.1,.11,'l_gl')
        F.turf(L.ccw(q),b_,(),.8,.08,.4,int(a)); fence([(a+.2,SW(a+.2)-2.38),(c-.2,SW(c-.2)-2.38)])
    F.folk([('m1','talk',5,19.4,-6.9,G(19.4,-6.9)+.02,20),('f1','hear',9,20.6,-6.4,G(20.6,-6.4)+.02,200),('f3','phone',12,24.6,-6.4,G(24.6,-6.4)+.02,-70),('m6','look',4,34.,-9.4,G(34.,-9.4)+.02,120)],b_)
def fence(path):
    """보도 끝의 낮은 쇠울타리(노란 반사판). 높이는 보도를 따라간다"""
    a,c=np.array(path[0]),np.array(path[1]); d=np.linalg.norm(c-a); n=round(d/2.); t=(c-a)/d; w=d/n; g=math.atan2(t[1],t[0])
    def fn(k):
        for x in(-w/2,): k.cb(x-.03,x+.03,-.03,.03,-.05,1.0,'ep_rail',.004)
        for z in(.18,.94): k.cb(-w/2,w/2,-.02,.02,z-.02,z+.02,'ep_rail',.003)
        [k.b(x-.009,x+.009,-.009,.009,.2,.92,'ep_rail') for x in np.linspace(-w/2,w/2,15)[1:-1]]
    me=K.cached(('epfn',W(w)),fn,origin=''); mk=K.cached(('epfm',),lambda k:k.cb(-.1,.1,-.03,.03,.5,.72,'l_yel',.004),origin='')
    X=np.arange(n+1)*w; pf=np.polyfit(X,[rz(*(a+t*x)) for x in X],2)                          # 땅의 잔굴곡은 버리고 완만한 선으로
    for i in range(n):
        p=a+t*w*(i+.5); z0,z1=np.polyval(pf,(X[i],X[i+1])); sl=(z1-z0)/w; T=P_(p[0],p[1],(z0+z1)/2)@Matrix.Rotation(g,4,'Z')@Matrix.Rotation(-math.atan(sl),4,'Y'); K.put(me,T,b_,0,'rail',.5); i%2 and K.put(mk,T,b_,0,'rail',.5)
def rz(u,v): return G(u,v)+.03
def build(open_floors=()):
    with F.hold(b_): build_()
def no_signal():
    """광장 서쪽 모퉁이의 차량 신호등 치우기: 길 만들기가 규칙으로 세운 것인데 2023-08 현장 사진(ref 04)의 정지선 옆에는 없다"""
    p=w2(-1.9,-19.1)
    for o in bpy.data.objects:
        if o.type=='MESH' and o.data.name.startswith('k_r_sig') and math.dist(o.matrix_world.translation[:2],p)<3.: o.matrix_world=Matrix.Translation((0,0,-80))@o.matrix_world; print('   신호등 치움',o.name,flush=True)
def build_():
    no_signal()
    mats(); ground(); E0,E1,E2,E3=chain([(0,BV),(0,0),(BU,0),(BU,BV)],True); front(E0,E1); ground_floor(E0,E1,E2); side(E1,E2); rear(E0,E3); slabs(); roof(E0,E1,E2,E3); signs(E1,E3); yard()
