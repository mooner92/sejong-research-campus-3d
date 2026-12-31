"""법제연구원(KLRI) 청사와 부지.  build() / STOP
===============================================================================
[좌표] bld_kipf.py 와 같은 부지 좌표 (u,v). 건물은 u 0..72, v -39.7..0 의 네모 고리, 가운데 중정 u 17.7..63.4, v -31.2..-8.7
  Z2 1층 바닥(9.30). 층 바닥은 0 / 5.5 / 9.3, 옥상 13.1, 난간벽 13.7 (Z2 에서 잰 높이, 당선안 단면 값)
[바깥벽] 돌기둥 .40 + 홈 .538 (한 칸 .9375), 홈 깊이 .42. 홈 안의 창은 검은 틀, 위아래는 옥색 유리, 가운데는 투명 유리(여닫이가 섞임). 네 면이 같은 규칙
  남동면 왼쪽(남쪽) 1층은 비스듬히 파인 현관, 북동면 1층은 필로티(중정이 들여다보임)
[중정] 옥색 유리벽에 흰 세로 막대(.83 m). 남서쪽은 한 층 높이 로비, 흰 루버 상자(남동쪽), 한 기둥 위의 흰 원통(북쪽), 검은 돌 테의 물, 잔디 둔덕
[땅] 조세연과의 사이 비탈과 계단은 bld_kipf.py 가 만든다. 이 파일은 건물 둘레 포장, 주차장, 길가 화단을 만든다
===============================================================================
"""
from lib import *
import facade as K, land as L, bld_kipf as F
from bld_kipf import w2,G,plate,chain,E_,stone,cw,bar,seam,rail,text,signmx,site,line,car,tr,shrubs,hedge,planter,bx,odu,drainpipe,W,Z2,A2
b_='KLRI'; PIT=.9375; SW_=.538; YG=-.40
STOP=((*w2(-5.,-61.5),11.4),(*w2(16.5,-31.5),14.8),22.)
ZF=[0,5.5,9.3,13.1]; A,B,C,D=(0.,0.),(.1,-39.7),(72.15,-39.7),(72.07,0.)
UI0,UI1,VI0,VI1=17.7,63.4,-31.2,-8.7; UL=23.1
def slots(n,zs,zh,ztr,var,lo=None):
    """홈 n 개 속의 창 묶음 → 메시. zs,zh 아래위, ztr=(아래 가로대, 위 가로대)"""
    def fn(k):
        r=random.Random(f'kl{n}{zs}{var}')
        for i in range(n):
            x=(i-(n-1)/2)*PIT; a,b=x-SW_/2+.004,x+SW_/2-.004; k.ring(a,b,zs,zh,.030,YG-.10,YG+.018,'k_frame'); Q=[zs]+list(ztr)+[zh]
            for z in ztr: k.cb(a+.03,b-.03,YG-.09,YG+.016,z-.022,z+.022,'k_frame',.003)
            k.b(a,b,YG-.11,YG-.10,zs,zh,'k_dark') if 0 else None; op=r.random()<.42; tm=len(Q)-1
            for j,(c,d) in enumerate(zip(Q,Q[1:])):
                clear=(j==1) or (tm>3 and j==2); c+=.022; d-=.022
                if clear and op and j==1:                                                   # 여닫이창: 한 겹 앞으로 나온 틀과 손잡이, 가끔 열려 있다
                    if r.random()<.10: k.at(Matrix.Translation((0,YG+.02,d))@Matrix.Rotation(-math.radians(r.choice((9,14,18))),4,'X')@Matrix.Translation((0,-YG-.02,-d)))
                    k.ring(a+.034,b-.034,c+.004,d-.004,.040,YG-.03,YG+.034,'k_frame',.004); k.pane(a+.07,b-.07,c+.04,d-.04,YG+.012,'k_glass'); k.cb(a+.055,a+.075,YG-.02,YG+.06,(c+d)/2-.05,(c+d)/2+.05,'k_sus',.003); k.at()
                else: k.pane(a+.03,b-.03,c,d,YG,'k_glass' if clear else 'k_teal')
                if not clear: k.b(a+.03,b-.03,YG-.10,YG-.09,c,d,'k_dark')
            for x0,sg in((x-SW_/2+.0016,1),(x+SW_/2-.0016,-1)): k.quad([(x0,YG+.02,zs+.004),(x0,-.012,zs+.004),(x0,-.012,zh-.004),(x0,YG+.02,zh-.004)],'k_spill',[(1,0),(0,0),(0,1),(1,1)])      # 방 불빛이 홈의 옆면에 번진 것
            for z0 in(zs+.006,zh-.0016): k.quad([(a,YG+.02,z0),(b,YG+.02,z0),(b,-.012,z0),(a,-.012,z0)],'k_spill',[(1,0),(1,1),(0,1),(0,0)])
            if r.random()<.42: h=r.choice((.2,.35,.35,.5,.7)); zt=Q[2]; k.pane(a+.035,b-.035,zt-(zt-Q[1])*h,zt,YG-.13,'k_blind')
    return K.cached(('klsl',n,zs,zh,tuple(ztr),var),fn,origin='')
def wallrun(E,f,z,h,s0,s1,sill,head,ztr,blank=(0.,0.),grp=4,R=None,mids=None):
    """세로 홈 벽 한 층. blank=양 끝의 민벽 길이"""
    a,c=s0+blank[0],s1-blank[1]; n=int((c-a+.40)/PIT); m0=a+((c-a)-(n*PIT-.40))/2; cs=[m0+SW_/2+i*PIT for i in range(n)]; ops=[(W(q-SW_/2),W(q+SW_/2)) for q in cs]
    stone(E,f,z,h,s0,s1,ops,sill,head,'k_kl',yr=-YG,mids=mids or [(sill+head)/2-.35],split=1.2,gap=.0032); r=random.Random(f'kw{E.i}{f}'); i=0
    while i<n: g=min(grp,n-i); q=(cs[i]+cs[i+g-1])/2; K.put(slots(g,sill,head,ztr,r.randrange(10)),E.mx(q,z),b_,f,'bay',E.u(q),lit=(lambda l:(l[0]*(0 if r.random()<.07 else r.uniform(.72,1.12)),l[1]))(K._litat(R or [],q) or (0,.5))); i+=g
def rm(E,f,z,s0,s1,**k):
    """홈이 깊어서 방을 .3 더 안쪽에 두고, 모퉁이에서도 옆면의 홈 뒤로 물린다"""
    e=K.Edge(E.p(0),E.p(E.L-.45),b_,E.u0,E.u1,E.t0,E.t1,E.i); return K.rooms(e,f,s0,e.L if s1>E.L-.5 else s1,z=z,col=False,**{**dict(depth=5.4,y=-.30,prob=.86),**k})
def outer():
    e=chain([A,B,C,D],b_,True); z=lambda f:Z2+ZF[f]; T2=(.75,2.60)
    for f in(1,2):
        h=3.8 if f==1 else 4.4
        for i,E in enumerate(e): R=rm(E,f,z(f),0,E.L,kinds=('cell','cell','open','meet','exec','lib') if 'cell' in K.ROOMS else None,prob=.82); wallrun(E,f,z(f),h,0,E.L,0.,3.4,T2,((1.3,5.6),(.35,.35),(.35,.35),(.35,.9))[i],R=R)
    e0,e1,e2,e3=e; base=.55; h=5.5+base; zb=Z2-base; T1=(base+.75,base+2.6,base+4.2)
    R=rm(e0,0,Z2,0,35.,kinds=('meet','open','corr')); wallrun(e0,0,zb,h,0,e0.L,base+.012,base+5.1,T1,(1.3,5.6),R=R,mids=[base+1.6,base+3.4])
    R=rm(e3,0,Z2,0,e3.L,kinds=('meet','open','cell','corr') if 'cell' in K.ROOMS else None); wallrun(e3,0,zb,h,0,e3.L,base+.012,base+5.1,T1,(.35,.9),R=R,mids=[base+1.6,base+3.4])
    R=rm(e1,0,Z2,20.9,e1.L,kinds=('lib','lib','open'),prob=.8); wallrun(e1,0,zb,h,20.75,e1.L,base+.012,base+5.1,T1,(.35,.35),R=R,mids=[base+1.6,base+3.4]); stone(e1,0,Z2+4.5,1.,0,20.75,mt='k_kl')
    s=e2.L-8.7; R=rm(e2,0,Z2,s+.2,e2.L,kinds=('open',)); wallrun(e2,0,zb,h,s,e2.L,base+.012,base+5.1,T1,(.3,.35),R=R,mids=[base+1.6,base+3.4]); stone(e2,0,Z2+4.5,1.,0,s,mt='k_kl')
    # 현관: 비스듬한 돌벽, 흰 틀 유리 현관
    q=E_(*B,14.2,-33.5,b_); stone(q,0,Z2-.1,4.62,.12,q.L,mt='k_kl',split=1.4); g=E_(14.2,-33.5,20.6,-33.5,b_); lr=[(.04,2.75,'v'),(2.75,3.35,'v'),(3.35,4.5,'s')]; vv=dict(vcap=(.07,.06,'k_white'),hcap=(.06,.05,'k_white'),opens=0,blinds=0)
    cw(g,0,Z2,.02,1.45,lr,1.4,0,[(0,9,(1.,.45))],'k_glass',**vv); K.put(vest(),g.mx(3.3,Z2,0),b_,0,'bay',.5); cw(g,0,Z2,5.15,g.L,lr,1.2,0,[(0,9,(1.,.45))],'k_glass',**vv); K.put(K.room('lounge',6.4,1),g.mx(3.2,Z2,-.1),b_,0,'room',.5,lit=(1.15,.4))
    q=E_(20.6,-33.5,20.6,-39.7,b_); cw(q,0,Z2,.0,3.6,lr,1.2,0,[(0,9,(.9,.45))],'k_glass',**vv); stone(q,0,Z2-.1,4.62,3.6,q.L,mt='k_kl'); K.put(K.room('corr',3.2,1,2.),q.mx(1.8,Z2,-.1),b_,0,'room',.5,lit=(.9,.4))
    F.plate([B,(20.8,-39.7),(20.8,-33.3),(14.1,-33.3)],Z2+4.48,Z2+4.56,'k_sofw',b_,0,'soffit',name='kls')
    for u,v in((9.,-37.6),(13.,-36.6),(17.,-37.8),(17.,-35.2),(13.4,-38.4)): K.put(dlight(),Matrix.Translation((*w2(u,v),Z2+4.478)),b_,0,'light',.5,lg='city')
    K.put(K.cached(('klmat',),lambda k:(k.cb(-3.,3.,.2,1.5,0,.014,'k_dark',.004),)),g.mx(3.3,Z2+.03,0),b_,0,'land',.5)
    mark(e1,17.2,Z2+4.98); mark(e2,e2.L-15.,Z2+4.98); return e
def dlight():
    r=.09; return K.cached(('kldl',),lambda k:(k.lathe((0,0,0),[(r,0),(r+.02,-.006),(r+.025,.0)],M['k_white'],16),k.add([(r*math.cos(-6.283*q/16),r*math.sin(-6.283*q/16),-.002) for q in range(16)],[tuple(range(16))],'l_upl')),False,'')
def vest():
    """양여닫이 두 쌍이 달린 흰 틀 현관"""
    def fn(k):
        H=4.5; w=3.7; y=.35
        for x in(-w/2+.04,-.04,.04,w/2-.04): k.cb(x-.04,x+.04,-.1,y+.05,0,H,'k_white',.005)
        for z in(2.45,3.35,H-.04): k.cb(-w/2,w/2,-.08,y+.045,z-.035,z+.035,'k_white',.005)
        for c in(-w/4,w/4):
            for sg in(-1,1): a,b=sorted((c+sg*.006,c+sg*(w/4-.09))); k.ring(a,b,.02,2.41,.06,y-.03,y+.02,'k_white'); k.pane(a+.06,b-.06,.08,2.35,y,'k_clear'); x=c+sg*.10; k.rod((x,y+.08,.8),(x,y+.08,1.6),.014,M['k_sus'],8); k.pane(a+.06,b-.06,1.18,1.21,y+.004,'k_white')
            k.pane(c-w/4+.08,c+w/4-.08,2.5,3.3,y,'k_clear'); k.pane(c-w/4+.08,c+w/4-.08,3.4,H-.08,y,'k_teal')
        for s in(-1,1): k.b(s*w/2-.02,s*w/2+.02,-.1,y,0,H,'k_white')
    return K.cached(('klvest',),fn,True,'')
def mark(E,s,z):
    """돌벽 위의 기관 이름과 금색 막대 문양"""
    K.put(K.cached(('klmark',),lambda k:([k.cb(-.62+i*.2-.082,-.62+i*.2+.082,.02,.07,-.34,.12,'k_kgold',.006) for i in range(6)],k.cb(.70-1.6,.70,.02,.08,.17,.27,'l_dgr',.006)),origin=''),E.mx(s,z),b_,1,'panel',.5); text('한국법제연구원',.52,'l_dgr',signmx(E,s+.98,z-.24,.03),b_,1,.02)
# ================================================================ 중정
def body():
    z=lambda f:Z2+ZF[f]
    r={'nw':[(.4,-.4),(71.7,-.4),(71.7,VI1),(.4,VI1)],'se':[(.5,-39.3),(71.7,-39.3),(71.7,VI0),(.5,VI0)],'sw':[(.4,VI1),(UI0,VI1),(UI0,VI0),(.4,VI0)],'ne':[(UI1,VI1),(71.7,VI1),(71.7,VI0),(UI1,VI0)]}
    for f in(1,2):
        for k,p in r.items(): plate(p,z(f)-.32,z(f)+.03,'k_conc',b_,f,'slab',name='kl'+k)
    for f in(0,1,2):                                                                      # 방과 복도 사이의 어두운 벽
        h=ZF[f+1]-ZF[f]-.35
        for p in([(5.6,-6.3),(66.5,-6.3),(66.5,-6.1),(5.6,-6.1)],[(5.6 if f else 21.,-33.6),(66.5 if f else 61.,-33.6),(66.5 if f else 61.,-33.4),(5.6 if f else 21.,-33.4)],[(6.,-33.5),(6.2,-33.5),(6.2,-6.2),(6.,-6.2)])+(([(66.,-33.5),(66.2,-33.5),(66.2,-6.2),(66.,-6.2)],) if f else ()): plate(p,z(f)+.03,z(f)+h,'k_dark',b_,f,'core',name='klc')
    plate([(22.,-31.2),(UL,-31.2),(UL,-8.7),(6.4,-8.7),(6.4,-31.2)],Z2-.3,Z2+.02,'k_conc',b_,0,'slab',name='kl0'); plate([(.4,-6.2),(71.7,-6.2),(71.7,-.4),(.4,-.4)],Z2-.4,Z2+.02,'k_conc',b_,0,'slab',name='kl01'); plate([(20.7,-39.3),(71.5,-39.3),(63.,-31.3),(20.7,-31.3)],Z2-.4,Z2+.02,'k_conc',b_,0,'slab',name='kl02')
def inner():
    CWR=[(.03,.75,'v'),(.75,1.20,'o'),(1.20,2.80,'v'),(2.80,3.80,'s')]; cap=dict(vcap=(.06,.17,'k_white'),hcap=(.04,.02,'k_mull'),blinds=.12,opens=.05); z=lambda f:Z2+ZF[f]
    c=chain([(UI0,VI1),(UI1,VI1),(UI1,VI0),(UI0,VI0)],b_,True); I=chain([(UI0,VI1),(UI1,VI1),(UI1,VI0),(UI0,VI0),(UI0,VI1)],b_)
    # 중정은 시계 방향으로 돌아야 바깥이 중정 쪽이 된다. chain 은 바깥 외곽용이라 변을 직접 만든다
    N_=K.Edge(w2(UI0,VI1),w2(UI1,VI1),b_,.0,.3); E2=K.Edge(w2(UI1,VI1),w2(UI1,VI0),b_,.3,.5); S_=K.Edge(w2(UI1,VI0),w2(UI0,VI0),b_,.5,.8); W_=K.Edge(w2(UI0,VI0),w2(UI0,VI1),b_,.8,1.)
    for i,E in enumerate((N_,E2,S_,W_)): E.i=10+i
    for f in(1,2):
        for E in(N_,E2,S_,W_):
            cut=[(0,E.L)]
            if E is S_: cut=[(0,UI1-51.),(UI1-36.,E.L)]
            for a,b in cut: R=K.rooms(E,f,a+.05,b-.05,z=z(f),col=False,depth=2.3,kinds=('corr',),prob=.93); cw(E,f,z(f),a+.0,b,CWR if f==1 else CWR[:-1]+[(2.80,4.35,'s')],.833,0,R,'k_glass',grp=4,**cap)
    # 1층
    R1=[(.03,.75,'v'),(.75,1.20,'o'),(1.20,3.2,'v'),(3.2,4.5,'v'),(4.5,5.5,'s')]
    n1=K.Edge(w2(UL,VI1),w2(72.,VI1),b_,0,.4); s1=K.Edge(w2(63.2,VI0),w2(UL,VI0),b_,.5,.9); l1=K.Edge(w2(UL,VI0),w2(UL,VI1),b_,.9,1.); n1.i,s1.i,l1.i=20,21,22
    R=K.rooms(n1,0,.05,n1.L-.1,z=Z2,col=False,depth=2.3,kinds=('corr',),prob=1.); cw(n1,0,Z2,0,n1.L,R1,.833,0,R,'k_glass',grp=4,**cap)
    R=K.rooms(s1,0,.3,s1.L-.05,z=Z2,col=False,depth=5.4,kinds=('lib','lib','lounge'),prob=1.); cw(s1,0,Z2,0,s1.L,R1,.833,0,R,'k_glass',grp=4,**cap)
    LR=[(.04,2.6,'v'),(2.6,3.6,'v'),(3.6,4.95,'s')]; R=K.rooms(l1,0,.05,l1.L-.05,z=Z2,col=False,depth=5.4,kinds=('lounge',),prob=1.); m=l1.L/2; vv=dict(vcap=(.07,.08,'k_white'),hcap=(.05,.04,'k_white'),opens=0,blinds=0); cw(l1,0,Z2,0,m-1.85,LR,1.25,0,R,'k_glass',**vv); cw(l1,0,Z2,m+1.85,l1.L,LR,1.25,0,R,'k_glass',**vv); K.put(vest(),l1.mx(m,Z2),b_,0,'bay',.5)
    # 로비 지붕 데크(한 층 높이), 흰 처마 띠
    dk=[(UI0,VI0),(UL+.9,VI0),(UL+.9,VI1),(UI0,VI1)]; plate(dk,Z2+4.95,Z2+5.45,'k_sofw',b_,1,'slab',name='kldk'); E=K.Edge(w2(UL+.9,VI0),w2(UL+.9,VI1),b_); seam_(E,Z2+4.93,.62); q=E_(UI0+.2,VI0+.2,UI0+.2,VI1-.2,b_); F.deck(K.Edge(w2(UL+.8,VI0+.1),w2(UL+.8,VI1-.1),b_),1,Z2+5.42,.1,22.2,-5.8,-.25,b_); rail(E,1,Z2+5.53,.1,E.L-.1,-.25,1.1)
    for i,(a,b) in enumerate(((1.,7.),(15.,21.))): planter(E,1,Z2+5.5,a,b,-2.,-.6,b_,seed=i,n=5,h=.4)
    # 남서쪽 2·3층 앞의 흰 세로 루버(퍼걸러까지 이어진다)
    louvre(W_,1,Z2+5.6,.2,W_.L-.2,11.4,.62)
    # 남동쪽 루버 상자
    bx0,bx1,bv=36.,51.,-28.4; f=1; b=chain([(bx1,VI0),(bx1,bv),(bx0,bv),(bx0,VI0)],b_); zz=Z2+5.15; hh=8.6; plate([(bx0,VI0),(bx1,VI0),(bx1,bv),(bx0,bv)],zz,zz+.35,'k_sofw',b_,1,'soffit',name='klbx'); plate([(bx0,VI0),(bx1,VI0),(bx1,bv),(bx0,bv)],zz+hh-.3,zz+hh,'k_white',b_,3,'roof',name='klbt'); plate([(bx0,VI0),(bx1,VI0),(bx1,bv),(bx0,bv)],Z2+9.1,Z2+9.4,'k_conc',b_,2,'slab',name='klbm')
    for i,e in enumerate(b):
        for f in(1,2): R=[(0,99,((1.,.5),(.9,.6))[f-1])]; cw(e,f,z(f)+(.03 if f==2 else 0),0,e.L,CWR,1.25,-.12,R,'k_glass',vcap=(.04,-.08,'k_mull'),hcap=(.04,.02,'k_mull'),blinds=.1)
        louvre(e,1,zz+.05,.05,e.L-.05,hh-.1,.42,y=.05)
    e=b[1]; [K.put(K.room('lounge' if f==1 else 'meet',6.4,q,2.6),e.mx(3.6+q*7.6,z(f),-.2),b_,f,'room',.5,lit=(1.,.5)) for f in(1,2) for q in(0,1)]
    for u in(37.5,43.5,49.5): K.put(K.round_col(.36,5.2,'k_white',5.),Matrix.Translation((*w2(u,bv-.8),Z2)),b_,0,'col',.5)
    drum()
def seam_(E,z,h): bar(E,1,z,0,E.L,h,.06,-.3,'k_white',2.6)
def louvre(E,f,z,s0,s1,h,pitch=.42,y=.55,w=.05,d=.16):
    """흰 세로 루버 띠: 세로 각재와 위아래 가로대, 층마다 받침"""
    n=max(1,round((s1-s0)/(pitch*8))); L_=(s1-s0)/n; m=8 if L_>2 else max(2,int(L_/pitch))
    def fn(k):
        for i in range(m): x=-L_/2+L_*(i+.5)/m; k.cb(x-w/2,x+w/2,0,d,0,h,'k_white',.004)
        for q in np.linspace(.15,h-.15,4): k.b(-L_/2,L_/2,-.06,.0,q-.05,q+.05,'k_white')
    for i in range(n): K.put(K.cached(('kllv',W(L_),W(h),m,w,d),fn),E.mx(s0+L_*(i+.5),z,y),b_,f,'fin',.5)
def drum():
    """한 기둥 위에 뜬 흰 원통 휴게실"""
    c=(52.,-13.); R=3.05; z0=Z2+5.0; H=7.75; n=28; T=Matrix.Translation((*w2(*c),z0))@Matrix.Rotation(A2,4,'Z'); K.put(K.round_col(.55,5.0,'k_white',5.),Matrix.Translation((*w2(*c),Z2)),b_,0,'col',.5)
    k=K.Kit(); win=lambda i:i%2==0; q=lambda a,r_:(r_*math.cos(a),r_*math.sin(a))
    for i in range(n):
        a0,a1=2*math.pi*i/n,2*math.pi*(i+1)/n; g=.0016; rows=[(0,.95,0),(.95,3.35,1),(3.35,4.65,0),(4.65,7.05,1),(7.05,H,0)] if win(i) else [(0,2.1,0),(2.1,4.,0),(4.,5.9,0),(5.9,H,0)]
        for z,e,o in rows:
            p,s=q(a0+g,R),q(a1-g,R)
            if not o: k.add([(*p,z+.005),(*s,z+.005),(*s,e-.005),(*p,e-.005)],[(0,1,2,3)],'k_white'); continue
            u,v=q(a0+.055,R-.02),q(a1-.055,R-.02); k.add([(*p,z),(*u,z),(*u,e),(*p,e),(*v,z),(*s,z),(*s,e),(*v,e)],[(0,1,2,3),(4,5,6,7)],'k_white'); iu,iv=q(a0+.055,R-.22),q(a1-.055,R-.22); k.add([(*iu,z),(*iv,z),(*iv,e),(*iu,e)],[(0,1,2,3)],'k_glass',); k.add([(*u,z),(*iu,z),(*iu,e),(*u,e),(*iv,z),(*v,z),(*v,e),(*iv,e)],[(0,1,2,3),(4,5,6,7)],'k_frame')
    k.cyl((0,0,-.02),R-.01,.05,M['k_sofw'],56); k.lathe((0,0,0),[(R+.03,H-.02),(R+.03,H+.10),(R-.22,H+.10),(R-.22,H-.5)],M['k_white'],56); k.cyl((0,0,H-.5),R-.2,.05,M['k_roof'],48); k.lathe((0,0,0),[(R-.03,.0),(R-.03,H-.1)],M['k_sealL'],56) if 0 else None; K.put(k.mesh('kl_drum',False,''),T,b_,1,'panel',.5)
    k=K.Kit(); k.cyl((0,0,0),R-.45,.12,M['k_room'] if 0 else M['k_deck'],40); [k.cyl((0,0,z),R-.45,.1,M['k_conc'],40) for z in(3.9,)]; k.cyl((0,0,0),.5,H-.6,M['k_deck'],20); K.put(k.mesh('kl_drumi',False,''),T@Matrix.Translation((0,0,.05)),b_,1,'slab',.5); [K.put(dlight(),T@Matrix.Translation((1.6*math.cos(a),1.6*math.sin(a),z)),b_,1,'light',.5,lg='city') for a in np.arange(0,6.2,1.05) for z in(3.86,7.1)]
    plate([(50.9,-10.6),(53.1,-10.6),(53.1,-8.7),(50.9,-8.7)],Z2+5.2,Z2+5.5,'k_white',b_,1,'slab',name='klbr'); plate([(50.9,-10.6),(53.1,-10.6),(53.1,-8.7),(50.9,-8.7)],Z2+12.2,Z2+12.45,'k_white',b_,2,'slab',name='klbr'); [cw(E_(*p,b_),1,Z2+5.5,0,2.,[(0,2.2,'v'),(2.2,4.,'s'),(4.,6.7,'v')],1.,0,[(0,9,(.9,.5))],vcap=(.05,.05,'k_white')) for p in((50.9,-8.7,50.9,-10.7),(53.1,-10.7,53.1,-8.7))]
def piloti():
    """북동 필로티: 네모 돌기둥, 비스듬한 돌벽, 흰 천장과 매입등"""
    q=K.Edge(w2(*C),w2(63.2,-31.2),b_); stone(q,0,Z2-.1,4.62,.1,q.L,mt='k_kl',split=1.4); s=K.Edge(w2(72.,-8.7),w2(71.95,-8.75),b_)
    F.plate([(72.0,-39.5),(72.0,-8.7),(UI1-.02,-8.7),(UI1-.02,-31.2)],Z2+4.48,Z2+4.58,'k_sofw',b_,0,'soffit',name='klps'); bar(K.Edge(w2(UI1,VI1),w2(UI1,VI0),b_),1,Z2+4.46,0,VI1-VI0,1.07,.05,-.3,'k_white',2.8)
    for u,v in((71.55,-14.8),(71.55,-22.4),(71.55,-30.6),(64.4,-15.4),(64.4,-23.4)): K.put(K.column(.86,4.5,0,'k_kl',1.5),Matrix.Translation((*w2(u,v),Z2))@Matrix.Rotation(A2,4,'Z'),b_,0,'col',.5)
    for u in(65.8,69.6):
        for v in(-11.5,-16.6,-21.6,-26.8): K.put(dlight(),Matrix.Translation((*w2(u,v),Z2+4.478)),b_,0,'light',.5,lg='city')
# ================================================================ 옥상
def top(e):
    f=3; zr=Z2+13.12
    plate([(.4,-.4),(71.7,-.4),(71.7,VI1),(.4,VI1)],zr-.34,zr,'k_roofg',b_,f,'slab',name='klr1'); plate([(.4,-39.3),(71.7,-39.3),(71.7,VI0),(.4,VI0)],zr-.34,zr,'k_roofg',b_,f,'slab',name='klr2'); plate([(.4,VI1),(UI0,VI1),(UI0,VI0),(.4,VI0)],zr-.34,zr,'k_roofg',b_,f,'slab',name='klr3'); plate([(UI1,VI1),(71.7,VI1),(71.7,VI0),(UI1,VI0)],zr-.34,zr,'k_roofg',b_,f,'slab',name='klr4')
    for E in e:                                                                           # 화강석 두겁, 안쪽 벽, 가는 난간
        K.put_run(E,f,Z2+13.7,0,E.L,lambda Lg,a,c:K.cached(('klcop',W(Lg),W(a),W(c)),lambda k:k.ext([(-.44,-.02),(.016,-.02),(.02,-.016),(.02,.05),(.012,.058),(-.44,.040)],-Lg/2+.003,Lg/2-.003,'k_kl',a,c)),'roof',1.5); K.put_run(E,f,Z2+13.0,0,E.L,lambda Lg,a,c:K.cached(('klin',W(Lg),W(a),W(c)),lambda k:k.ext([(-.40,-.2),(-.12,-.2),(-.12,.69),(-.40,.69)],-Lg/2,Lg/2,'k_conc',a,c)),'roof',12.); rail(E,f,Z2+13.75,.2,E.L-.2,-.2,.9,rails=3)
    I=[K.Edge(w2(*p),w2(*q),b_) for p,q in(((UI0,VI1),(UI1,VI1)),((UI1,VI1),(UI1,VI0)),((UI1,VI0),(UI0,VI0)),((UI0,VI0),(UI0,VI1)))]
    for E in I: bar(E,f,zr-.1,0,E.L,1.12,.02,-.30,'k_kwall',3.,'roof'); bar(E,f,zr+1.02,-.0,E.L,.07,.06,-.36,'k_white',3.,'roof')
    e0,e1,e2,e3=e
    for i,(E,a,c,y0,y1) in enumerate(((e3,2.,19.,-4.3,-1.2),(e3,21.,38.,-4.3,-1.2),(e3,40.,47.5,-4.3,-1.2),(e2,3.,17.5,-4.2,-1.2),(e2,20.,36.5,-4.2,-1.2),(e1,24.,38.,-4.4,-1.2),(e1,40.,54.,-4.4,-1.2),(e1,56.,67.,-4.4,-1.2),(e0,9.,26.,-5.4,-1.6))): planter(E,f,zr,a,c,y0,y1,b_,'k_sedum' if i%3!=1 else 'k_brown',.34,seed=i,n=11 if i%2 else 16)
    # 흰 각재 퍼걸러 + 냉각탑, 탁자
    pg=(10.4,17.0,-30.6,-9.0); w_,d=pg[1]-pg[0],pg[3]-pg[2]; H=3.7
    def fn(k):
        for y in np.linspace(-d/2+.15,d/2-.15,5):
            for x in(-w_/2+.15,w_/2-.15): k.cb(x-.13,x+.13,y-.13,y+.13,0,H,'k_white',.008)
            k.cb(-w_/2,w_/2,y-.1,y+.1,H-.32,H,'k_white',.006)
        for x in(-w_/2+.15,0,w_/2-.15): k.cb(x-.09,x+.09,-d/2,d/2,H-.30,H-.02,'k_white',.006)
        for y in np.arange(-d/2+.1,d/2,.30): k.cb(-w_/2,w_/2,y-.025,y+.025,H,H+.14,'k_white',.003)
        for x in(-w_/2+.02,w_/2-.02):
            for y in np.arange(-d/2+.1,d/2,.42 if x<0 else .30): k.cb(x-.045,x+.045,y-.025,y+.025,.25,H,'k_white',.003)
            for q in(.55,2.2): k.cb(x-.03,x+.03,-d/2,d/2,q-.05,q+.05,'k_white',.004)
        for y in(-d/2+.02,d/2-.02):
            for x in np.arange(-w_/2+.1,w_/2,.42): k.cb(x-.025,x+.025,y-.045,y+.045,.25,H,'k_white',.003)
    q=K.Kit(); fn(q); T=lambda u,v:Matrix.Translation((*w2(u,v),zr))@Matrix.Rotation(A2,4,'Z'); K.put(q.mesh('kl_perg',origin=''),T((pg[0]+pg[1])/2,(pg[2]+pg[3])/2),b_,f,'roof',.5); [K.put(K.cooling(3.,2.8,2.8),T(13.8,v),b_,f,'roof',.5) for v in(-13.5,-17.6)]; [K.put(K.furniture()[2],T(13.6,v),b_,f,'rail',.5) for v in(-23.,-26.5)]
    # 계단실 상자 두 개
    for i,(u0,u1,v0,v1) in enumerate(((13.8,21.4,-7.,-1.),(13.8,21.4,-38.8,-32.4))):
        P=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]; ee=chain(P,b_,True); plate(P,zr,zr+2.95,'k_sealL',b_,f,'roof',name='klst')
        for E in ee: stone(E,f,zr,3.05,0,E.L,mt='k_kl',k='roof',y=.03); 
        plate([(u0-.1,v0-.1),(u1+1.3,v0-.1),(u1+1.3,v1+.1),(u0-.1,v1+.1)],zr+3.02,zr+3.30,'k_white',b_,f,'roof',name='klsr'); E=ee[1]; K.put(K.cached(('kldoor',),lambda k:(k.ring(-.55,.55,0,2.2,.06,-.02,.07,'k_white'),k.cb(-.49,.49,.0,.05,.02,2.14,'k_steelr',.004),k.cb(.34,.42,.05,.10,1.0,1.03,'k_sus',.003))),E.mx(1.2,zr,.03),b_,f,'roof',.5); K.put(F.glz(1.8,2,[(.1,2.6,'v')],1,vcap=(.05,.02,'k_white')),E.mx(E.L-1.6,zr,.12),b_,f,'bay',.5,lit=(.8,.5))
    for u,v in((5.,-3.),(7.,-3.),(9.,-3.),(5.,-5.),(7.,-5.)): K.put(odu(),T(u,v),b_,f,'roof',.5)
    for u,v in((69.,-9.),(24.,-35.),(8.,-36.)): K.put(K.vent(),T(u,v),b_,f,'roof',.5)
    for u,v in((1.,-1.),(71.,-1.),(71.,-38.7),(1.,-38.7),(36.,-1.)): K.put(K.mast(3.),T(u,v)@Matrix.Translation((0,0,.6)),b_,f,'roof',.5)
    for E,S in((e1,(12,39,55)),(e3,(20,39,60)),(e0,(6,30)),(e2,(18.6,))): [K.put(drainpipe(),E.mx(s,zr,-.7),b_,f,'roof',.5) for s in S]
# ================================================================ 바깥 공간
def yard():
    z=Z2+.03; pp=lambda S,T,I,J,r:np.where(r.rand(len(S))<.08,'gc',np.where(r.rand(len(S))<.34,'gb','ga')); F.pcol(ga='#b4b0a8',gb='#a4a098',gc='#8d8a84',ba='#c2ab92',bb='#b59b84',bc='#9c6653',bd='#6f6761',be='#cdbca8')
    brick=lambda S,T,I,J,r:(lambda q:np.where(q<.42,'ba',np.where(q<.76,'be',np.where(q<.91,'bb',np.where(q<.965,'bc','bd')))))(r.rand(len(S)))
    with site(b_,Z2+.02):
        L.pave([(20.6,-33.45),(14.2,-33.45),(.1,-39.65),(.1,-40.6),(24.,-40.6),(24.,-39.75),(20.6,-39.75)],pp,.6,.6,0)
        L.pave([(UL,VI0+.05),(UL,VI1-.05),(72.,VI1-.05),(77.2,-8.6),(77.2,-39.),(72.2,-39.75),(63.3,-31.2)],pp,.6,.6,.5)
        L.pave([(-24.4,.25),(-24.4,2.5),(77.2,2.5),(77.2,-8.6),(72.2,-8.6),(72.2,.15),(-.2,.15),(-.2,-41.05),(-1.45,-41.05),(-1.45,.25)],brick,.1,.2,.5)
        L.guide_(17.4,-34.2,17.4,-40.4,.012); L.drain(24.2,-33.,24.2,-9.); L.drain(74.9,-38.,74.9,1.)
        # 중정: 검은 돌 테의 물, 잔디 둔덕
        w1=[(31.,-30.7),(61.6,-30.7),(57.4,-25.6),(31.,-26.4)]; w0=[(36.4,-30.7),(52.4,-30.7),(52.4,-28.9),(36.4,-28.9)]; L.flat(w1,'l_water',.30,40.); L.sweep(w1,[(-.34,-.1),(.0,-.1),(.0,.42),(-.34,.42)],'k_blkst',0,1.2,True); L.flat(w0,'l_water',.52,40.); L.sweep(w0,[(-.16,-.1),(.14,-.1),(.14,.60),(-.16,.60)],'k_blkst',0,1.2,True)
        lw=[(36.,-9.6),(62.4,-9.6),(62.4,-19.6),(44.,-18.6),(36.,-15.4)]; hz=L.lawn(lw,.10,.55,5.,mt='k_blkst',w=.3); 
        for k,u,v,s,l in(('pine',59.,-12.4,.85,None),('maple',56.4,-16.8,1.0,'l_leafr'),('maple',47.6,-15.6,1.05,None),('fringe',44.,-12.6,.8,None),('bansong',40.6,-13.4,1.2,None),('pine',49.4,-11.4,.0,None),('maple',60.6,-17.,.9,None)):
            if s: tr(k,u,v,s,b_,Z2+.02+float(hz(u,v)),leaf=l)
        [L.P(L.rock(i,4),u,v,float(hz(u,v))-.12,i*1.3,sc=c) for i,(u,v,c) in enumerate(((42.4,-14.6,.45),(54.,-17.6,.5),(58.,-14.4,.4)))]; [L.P(F.lampcol(3.4),u,v) for u,v in((33.,-20.5),(34.2,-12.),(62.6,-21.4))]; [L.P(L.flatbench(),u,v,0,a) for u,v,a in((30.,-14.,1.57),(30.,-19.,1.57))]
        for i in range(7): L.P(K.cached(('klbol',),lambda k:k.cb(-.24,.24,-.24,.24,-.02,.62,'k_blkst',.012),origin=''),76.2,-11.5-i*3.1,.0)
        # 북동 보도에서 내려오는 계단
        zz=F.zNE(-5.)-Z2; n=7; L.stairs(77.3,-5.,0.,6.6,n,(zz-.02)/n,.62,{n:3.1},0.,'l_gl'); L.pave([(81.06,-8.3),(84.1,-8.3),(84.1,-1.7),(81.06,-1.7)],pp,.3,.6,.5,z=zz-.02+.006); [L.rail((77.4,v),(77.4+.62*(n-1),v),None,.05,zz,1.0) for v in(-8.3,-1.7)]
    # 현관 앞에서 보도까지 완만하게 기운 바닥(블록)
    sv=(Z2-F.zSE(10.))/3.3
    with site(b_,Z2+.012,0,sv,0,-40.6): L.flat([(-.6,-40.),(-.6,-44.05),(24.1,-44.05),(24.1,-40.)],'l_gl',-.012,60.,thick=.6); L.pave([(-.5,-40.5),(-.5,-43.95),(24.,-43.95),(24.,-40.5)],brick,.1,.2,.5)
    TR=-math.pi+.2                                                                    # 문패 기둥은 길 건너에서 읽히게 남쪽을 본다
    with site(b_,Z2+.02,0,sv,0,-40.6): L.guide_(17.4,-40.4,17.4,-43.7,.012); L.P(tag(),.7,-42.7,0,TR)
    for i,q in enumerate('한국법제연구원'): text(q,.40,'l_dgr',Matrix.Translation((*w2(.7,-42.7),Z2-.08))@Matrix.Rotation(A2+TR+math.pi,4,'Z')@Matrix.Translation((0,-.135,3.12-i*.40)),b_,0,.006,align='CENTER')
    parking()
    # 길가 화단: 소나무, 어린 가로수, 산울타리
    shrubs([(25.,-40.5),(25.,-43.),(71.,-43.2),(71.,-40.5)],'azalea',1.05,b_,.15,seed=3); [tr(k,u,-41.9,s,b_) for u,k,s in((28.6,'pine',.72),(33.6,'pine',.66),(39.8,'fringe',.72),(46.4,'zelkova',.6),(53.4,'fringe',.72),(60.2,'pine',.7),(66.6,'fringe',.7))]
    shrubs([(78.,-12.),(78.,-39.),(83.8,-41.),(83.8,-12.)],'azalea',1.25,b_,.4,seed=4); [tr(k,u,v,s,b_,leaf=l) for k,u,v,s,l in(('maple',80.4,-14.6,.95,'l_leafr'),('maple',79.6,-20.6,1.,None),('zelkova',81.4,-27.,.75,None),('maple',80.,-33.4,.95,'l_leafr'),('fringe',81.6,-38.8,.8,None),('pine',80.8,2.6,.9,None))]; hedge([(83.4,-12.6),(83.4,-40.4)],.8,.7,b_,2)
def tag():
    """세로로 긴 흰 문패 기둥"""
    def fn(k): k.cb(-.42,.42,-.13,.13,0,3.7,'k_white',.012); k.cb(-.5,.5,-.2,.2,-.1,.05,'l_gd',.01)
    return K.cached(('kltag',),fn,origin='')
def parking():
    """남서 주차장: 태양광 지붕 두 줄과 그 아래 차"""
    z=Z2; r=random.Random(77)
    with site(b_,z):
        L.flat([(-25.4,.2),(-19.8,-41.),(-1.4,-41.),(-1.4,.2)],'l_asph',.0,12.); sv=(z-F.zSE(-3.))/3.
    with site(b_,z,0,sv,0,-41.): L.flat([(-7.6,-41.),(-7.6,-43.95),(-.4,-43.95),(-.4,-41.)],'l_asph',.0,12.,thick=.6)
    with site(b_,z):
        L.curb([(-25.5,.3),(-19.9,-41.1),(-7.7,-41.1)],.15,.13,'l_gl',False); L.curb([(-1.3,.2),(-1.3,-39.6)],.15,.13,'l_gl',False)
        for u0,ang in((-17.0,0),(-7.0,math.pi)):                                       # 태양광 지붕 아래 두 줄. 칸은 v 방향으로 늘어선다
            q=K.Kit(); vm=-2.-17.5
            for i in range(15): y=-2.-i*2.5-vm; q.quad([(-2.5,y-.06,.012),(2.5,y-.06,.012),(2.5,y+.06,.012),(-2.5,y+.06,.012)],'l_line')
            for i in range(14):
                v=-2.-i*2.5; y=v-1.25-vm; x=-1.8 if ang else 1.8; q.cb(x-.07,x+.07,y-.85,y+.85,.01,.11,'l_rubber',.02); [q.b(x-.072,x+.072,y+a-.09,y+a+.09,.03,.111,'l_yel') for a in(-.6,-.2,.2,.6)]
                if r.random()<.86: car(u0+2.5,v-1.25,ang+(math.pi if r.random()<.4 else 0),z,r,b_)
            L.P(q.mesh('kl_stall',origin=''),u0+2.5,vm)
    # 지붕: 서쪽으로 갈수록 높다. v 방향으로 길다
    for u0,ncol in((-17.4,8),(-7.4,8)):
        mx=Matrix.Translation((*w2(u0+6.3,-1.8),z))@Matrix.Rotation(A2+math.pi/2+math.pi,4,'Z'); Lg=34.; nb=8; w=Lg/nb; t=math.radians(11); D_=6.2
        def tb(k):
            k.at(Matrix.Rotation(-t,4,'X')); nx=4; ny=4
            for i in range(nx):
                for j in range(ny): a,c,p,q=w*i/nx+.012,w*(i+1)/nx-.012,-D_/2+D_*j/ny+.012,-D_/2+D_*(j+1)/ny-.012; k.cb(a,c,p,q,.0,.04,'k_pvf',.002); k.quad([(a+.022,p+.022,.0405),(c-.022,p+.022,.0405),(c-.022,q-.022,.0405),(a+.022,q-.022,.0405)],'k_pv',[(0,0),(6,0),(6,9),(0,9)])
            for y in np.linspace(-D_/2+.3,D_/2-.3,6): k.cb(0,w,y-.03,y+.03,-.08,.0,'k_white',.003)
            k.at()
        me=K.cached(('klpv',W(w)),tb,origin='')
        T=Matrix.Translation((*w2(u0+3.1,-2.),z))@Matrix.Rotation(A2-math.pi/2,4,'Z')
        for i in range(nb): K.put(me,T@Matrix.Translation((i*w,0,3.95)),b_,1,'pv',.5)
        def tru(k):                                                                      # 삼각 트러스와 기둥
            ct,s_=math.cos(t),math.sin(t); f=lambda y,dz:(0,y*ct,3.95-y*s_-.10+dz); Y=np.linspace(-D_/2+.1,D_/2-.1,9)
            for dz in(0,): k.rod(f(Y[0],0),f(Y[-1],0),.045,M['k_white'],8)
            k.rod(f(Y[0],-.12),f(0,-.95),.04,M['k_white'],8); k.rod(f(0,-.95),f(Y[-1],-.12),.04,M['k_white'],8)
            for i,y in enumerate(Y[1:-1]): h=-.12-.83*(1-abs(y)/(D_/2)); k.rod(f(y,0),f(y,h),.022,M['k_white'],6); k.rod(f(y,h),f(Y[i+2 if y<0 else i],0),.022,M['k_white'],6)
            k.cyl((0,0,0),.13,3.0,M['k_white'],16); k.cb(-.28,.28,-.28,.28,-.05,.35,'l_gl',.02)
        for i in range(0,nb+1,2): K.put(K.cached(('kltr',),tru,True,''),T@Matrix.Translation((min(max(i*w,.2),Lg-.2),0,0)),b_,0,'pv',.5)
        me=K.cached(('klpu',),lambda k:[k.rod((0,y,3.72-y*math.sin(t)),(Lg,y,3.72-y*math.sin(t)),.04,M['k_white'],8) for y in(-2.4,0,2.4)],True,''); K.put(me,T,b_,1,'pv',.5)
    for v in(-9.,-24.,-37.): K.put(L.lamp(6.,1),Matrix.Translation((*w2(-24.95-(v+.2)*.136,v),z))@Matrix.Rotation(A2,4,'Z'),b_,0,'light',.5,lg='city')
    hedge([(-26.5,1.),(-20.9,-40.6)],.8,.9,b_,5); shrubs([(-19.6,-41.4),(-19.6,-43.4),(-8.4,-43.4),(-8.4,-41.4)],'azalea',.95,b_,.2,seed=6); [tr(k,u,v,s,b_) for k,u,v,s in(('fringe',-17.,-42.5,.8),('fringe',-11.,-42.5,.8))]
def build(open_floors=()):
    with F.hold(b_): build_()
def build_():
    F.mats()
    if 'k_sofw' not in M or not _ok('k_sofw'):
        [M.pop(q) for q in('k_sofw','k_kwall','k_roofg','k_blkst','k_spill') if q in M]; mat('k_sofw','#d5d6d4',.7,spec=.3); mat('k_kwall','#6f777d',.7); L.granite('k_blkst','#26282b','#303336',70.,.30,.5,.2,.7)
        m=bpy.data.materials.new('k_spill'); M['k_spill']=m; m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); l,c=K._lit(N); u=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]).outputs[0]
        N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeAddShader',i0=N.n('ShaderNodeBsdfTransparent').outputs[0],i1=N.n('ShaderNodeEmission',Color=c,Strength=N.math('MULTIPLY',l,N.math('ADD',.012,N.math('MULTIPLY',N.math('POWER',u,2.),.23)))).outputs[0]).outputs[0]); m.cycles.emission_sampling='NONE'
        from assets import pbr
        pbr('k_roofg','brushed_concrete',4.,rough=.85,bump=.3,sat=.15,val=.95,tint='#c3cbd0')
    F.grade(); body(); e=outer(); inner(); piloti(); top(e); yard(); F.folk([('m3','talk',7,11.6,-40.9,Z2+.03,10),('f7','hear',5,12.9,-40.6,Z2+.03,195),('m8','talk',20,36.,-22.6,Z2+.03,150)],b_)
def _ok(n):
    try: M[n].name; return True
    except ReferenceError: return False
