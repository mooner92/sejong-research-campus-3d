"""KT&G세종타워A 외관. 치수는 2025년 9월 로드뷰·항공 화면 측량과 7층 평면도 격자(층별 띠 높이, 기둥 간격, 곡선 경계)를 따른다. 상호·로고·기관 이름은 없다
면: E 동쪽(한누리대로), C 남동 모서리 빗면, S 남쪽(도움1로), N 북쪽, W1·W2 서쪽(방축천)"""
from annex_kit import *
FZ={0:0.,1:4.3,2:9.0,3:13.7,4:17.7,5:21.7,6:25.7,7:29.7,8:33.6}                       # 층 바닥(0부터 센 층)
WIN={2:(9.2,12.3),3:(14.3,16.3),4:(18.4,20.3),5:(22.3,24.2)}                          # 창 아래·위
NL=85.4306; Nd=(.1486,.9889)                                                           # 북동 모서리, 북쪽 면 방향
E=Face((0,0),(1,0),NL); S=Face((0,0),(0,-1)); C=Face((0,CH),(1,-1),CH*2**.5); N_=Face((NL,0),Nd,80.6); W1=Face((97.4,79.7),(44-97.4,91.1-79.7),54.6); W2=Face((44,91.1),(-44,2.2),44.05)
Sy=lambda y:-y
OUT=[(0,CH),(CH,0),(NL,0),(97.4,79.7),(44,91.1),(0,93.3)]                              # 창 면 기준 외곽선(반시계)
def outline(f):
    """f 층 바닥판의 외곽선. 남쪽 루버 구간은 1.5 m 물러난 유리 뒤까지만, 7~8층 바닥과 옥상의 북·서쪽은 물러난 유리선까지만 나간다"""
    nw=[(97.4,79.7),(44,91.1)] if f<7 else [tuple(p) for p in(N_.p(22.45),N_.p(22.2,3.),N_.p(73.6,3.2),W1.p(26.,8.),W1.p(54.6,5.5),W2.p(16.,2.5),W2.p(16.))]
    return [(0,CH),(CH,0),(NL,0)]+nw+[(0,93.3),(0,86.05),(1.72,86.05),(1.72,22.3),(0,22.3)]
HOLE=[(28.5,70.8),(30.9,30.6),(32.3,26.9),(34.8,25.0),(68.4,23.8),(64.5,65.4),(63.2,67.8),(61.0,69.3)]
Ecol=[9.8,18.2,26.6,35.0,43.4,51.8,60.2,68.6,77.0]
K_L=[(.52,6.9),(.62,8.92),(.46,12.3),(.62,14.02),(.46,16.3),(.62,18.12),(.46,20.3),(.62,22.02),(.50,24.2),(.50,24.5)]      # 밝은 기둥: 층마다 배가 나온 물결
K_D=[(.10,8.93),(.36,9.18),(.34,12.3),(.49,14.02),(.34,16.3),(.49,18.12),(.34,20.3),(.49,22.02),(.38,24.2),(.38,24.5)]    # 어두운 벽기둥
SEG=[(2,6.9,13.3),(3,13.3,17.35),(4,17.35,21.3),(5,21.3,24.5)]
def cutk(k,z0,z1):
    z0=max(z0,k[0][1]); f=lambda z:float(np.interp(z,[q[1] for q in k],[q[0] for q in k])); return [(f(z0),z0)]+[q for q in k if z0+.01<q[1]<z1-.01]+[(f(z1),z1)]
def straight(w): return [(-w/2,0),(w/2,0)]
def u_of(F,s): return {id(S):.05,id(C):.1,id(E):.15,id(N_):.5,id(W1):.7,id(W2):.85}[id(F)]+.35*min(abs(s)/85,1)*(1 if F in(E,) else .4)
# ================================================================== 창
def window(w,h,kind='a',glass='an_glass',var=0):
    """창 한 칸: 은색 틀, 세로 3분할, 양옆 짝 아래 가로대, 검은 개스킷, 여는 창. z 0 = 창턱, y 0 = 유리 면"""
    def fn(k):
        F='an_frame'; b=lambda x0,x1,z0,z1,y0=-.05,y1=.07,m=F:k.b(x0,x1,y0,y1,z0,z1,M[m]); a=w/2; t=.055
        b(-a,-a+t,0,h); b(a-t,a,0,h); b(-a+t,a-t,0,t); b(-a+t,a-t,h-t,h); X_=[-a+t+(w-2*t)*q for q in((.30,.70) if kind!='c' else(.2,.4,.6,.8))]; xs=[-a+t]+X_+[a-t]
        for x in X_: b(x-.03,x+.03,t,h-t)
        op=[None,None,0,2][var%4] if kind=='a' else None
        for i,(x0,x1) in enumerate(zip(xs,xs[1:])):
            x0+=.03*(i>0); x1-=.03*(i<len(xs)-2); hs=[t]+([.45] if kind=='c' or i!=1 else [])+([h-.60] if h>2.5 else [])+[h-t]
            for z in hs[1:-1]: b(x0,x1,z-.025,z+.025)
            for j,(z0,z1) in enumerate(zip(hs,hs[1:])):
                z0+=.025*(j>0); z1-=.025*(j<len(hs)-2)
                if op==i and j==1:                                               # 옆으로 밀어 연 창
                    sg=1 if i==0 else -1; hx=x0 if i==0 else x1; R=Matrix.Translation((hx,-.05,0))@Matrix.Rotation(-sg*.5,4,'Z')@Matrix.Translation((-hx,.05,0)); q=k.fr; k.fr=R; b(x0,x1,z0,z0+.045,-.07,-.03); b(x0,x1,z1-.045,z1,-.07,-.03); b(x0,x0+.045,z0,z1,-.07,-.03); b(x1-.045,x1,z0,z1,-.07,-.03); k.pane(x0+.045,x1-.045,z0+.045,z1-.045,-.05,glass); k.fr=q; continue
                sash=kind!='c' and i!=1 and j==1
                if sash: b(x0,x0+.03,z0,z1,-.035,.05); b(x1-.03,x1,z0,z1,-.035,.05); b(x0+.03,x1-.03,z0,z0+.03,-.035,.05); b(x0+.03,x1-.03,z1-.03,z1,-.035,.05); x0_,x1_,z0_,z1_=x0+.03,x1-.03,z0+.03,z1-.03
                else: x0_,x1_,z0_,z1_=x0,x1,z0,z1
                k.pane(x0_,x1_,z0_,z1_,0,glass); g=.012
                for p,q_,r,s_ in((x0_,x0_+g,z0_,z1_),(x1_-g,x1_,z0_,z1_),(x0_,x1_,z0_,z0_+g),(x0_,x1_,z1_-g,z1_)): b(p,q_,r,s_,-.008,.012,'an_gask')
    return cached(('win',round(w,2),round(h,2),kind,glass,var%4),fn)
def apron(path,zh,zs,m='an_taupe',nose=.45):
    """창 아래 벽: 창턱에서 0.28 m 만에 바깥으로 꺾여 나왔다가 아래층 창 머리까지 서서히 들어간다"""
    k=K(); k.sweep(path,[(.15,zh),(nose,zs-.28),(nose,zs-.262),(.09,zs)],m,.055); k.sweep(path,[(.10,zs-.001),(.10,zs+.018)],'an_frame',.03); return k
def straight_apron(w,zh,zs):
    k=('apr',round(w,2),zh,zs)
    if k not in _P or not alive(_P[k]): _P[k]=apron(straight(w),zh,zs).mesh('k_apron')
    return _P[k]
_P={}
def alive(m):
    try: m.name; return True
    except ReferenceError: return False
def pier(w,z0,z1,kind):
    k=('pier',w,z0,z1,kind); prof=cutk(K_L if kind=='L' else K_D,z0,z1); return cached(k,lambda b:b.sweep(straight(w),prof,'an_col' if kind=='L' else 'an_pier',.055),.012)
def corner(path,z0,z1,kind,name):
    b=K(B0); b.sweep(path,cutk(K_L if kind=='L' else K_D,z0,z1),'an_col' if kind=='L' else 'an_pier',.055); return b.mesh(name)
def lining(F,s0,s1,z0,z1,holes,name,m='an_wall'):
    """실내 쪽 마감판(창 구멍만 뚫림): 빛이 벽 뒤로 새지 않게 한다"""
    b=K(); b.plate([(s0,z0),(s1,z0),(s1,z1),(s0,z1)],holes,-.065,.105,m); return b.mesh(name)
# ---------------------------------------------------------------- 층별 창 자리
def bays(F):
    """면마다 (창 중심, 창 폭) 과 어두운 벽기둥 중심, 밝은 기둥 중심"""
    if F is E:
        w=[(5.9,1.65),(8.3,1.65)]+[(c+4.2+d,1.85) for c in Ecol for d in(-2.65,0,2.65)]; w=w[:-1]; return w,[(7.1,.75)]+[(c+4.2+d,.80) for c in Ecol for d in(-1.325,1.325)],Ecol
    if F is S: return [(Sy(y),1.85) for y in(6.4,9.05,11.7,14.75,17.45,20.15)],[(Sy(y),.80) for y in(7.725,10.375,16.1,18.8)],[Sy(13.225)]
    if F is N_: return [(3.1,1.80)]+[(c+4.2+d,1.85) for c in(4.9,13.3) for d in(-2.65,0,2.65)],[(1.68,.80)]+[(c+4.2+d,.80) for c in(4.9,13.3) for d in(-1.325,1.325)],[4.85,13.3,21.7]
CW=(.45,5.65)                                                                          # 빗면 띠창 구간
def midrise(clear):
    """3~6층: 창, 물결 벽, 벽기둥"""
    r=random.Random(5)
    for F in(E,S,N_):
        win,dk,lt=bays(F)
        for f,(z0,z1) in WIN.items():
            h=z1-z0; g=lambda s:('an_clear' if F is S and abs(s+11.7)<.1 else 'an_clear2') if f==4 and clear and ((F is E and s<36.4) or (F is S and -s<20.6)) else 'an_glass'
            for s,w in win:
                put(window(w,h,'a',g(s),0 if g(s)!='an_glass' else r.choice([0,0,0,0,1,1,2,3])),F.mx(s,z0),f,'bay',u_of(F,s))
                if f>2: put(straight_apron(w+.04,WIN[f-1][1],z0),F.mx(s),f,'panel',u_of(F,s))
        for i,a,b in SEG:
            for s,w in dk: put(pier(w,a,b,'D'),F.mx(s),i,'panel',u_of(F,s))
            for s in lt: put(pier(1.15,a,b,'L'),F.mx(s),i,'col',u_of(F,s))
        for s,w in win:                                                                  # 6층 창 머리 위 좁은 띠
            put(cached(('hd',w),lambda k:k.b(-w/2,w/2,-.2,.055,24.2,24.5,M['an_taupe'])),F.mx(s),5,'panel',u_of(F,s))
    # 남동 모서리: 왼쪽 밝은 기둥, 5분할 띠창, 오른쪽 어두운 벽기둥
    p=lambda s:tuple(C.p(s)); w=CW[1]-CW[0]; mid=(CW[0]+CW[1])/2
    for f,(z0,z1) in WIN.items():
        put(window(w,z1-z0,'c','an_clear2' if f==4 and clear else 'an_glass'),C.mx(mid,z0),f,'bay',.1)
        if f>2: put(straight_apron(w+.04,WIN[f-1][1],z0),C.mx(mid),f,'panel',.1)
    put(cached(('hdc',),lambda k:k.b(-w/2,w/2,-.2,.055,24.2,24.5,M['an_taupe'])),C.mx(mid),5,'panel',.1)
    for i,a,b in SEG:
        put(corner([(0,5.5),(0,CH),p(CW[0]+.02)],a,b,'L','c_SC'),Matrix(),i,'col',.1); put(corner([p(CW[1]-.02),(CH,0),(5.1,0)],a,b,'D','c_CE'),Matrix(),i,'panel',.12)
    # 북동 모서리: 창이 감아 돈다
    e0=82.92; q=lambda s:tuple(N_.p(s))
    for f,(z0,z1) in WIN.items():
        put(window(NL-e0,z1-z0,'d'),E.mx((e0+NL)/2,z0),f,'bay',.5); put(window(1.28,z1-z0,'d'),N_.mx(.64,z0),f,'bay',.5)
        if f>2: put(apronC([(e0-.02,0),(NL,0),q(1.30)],WIN[f-1][1],z0),Matrix(),f,'panel',.5)
    b=K(B0); b.sweep([(e0,0),(NL,0),q(1.28)],[(.2,24.2),(.2,24.5)],'an_taupe',.055); put(b.mesh('hd_ne'),Matrix(),5,'panel',.5)
    # 실내 쪽 마감판
    for F,(s0,s1) in((E,(5.0,NL-.1)),(S,(-21.4,-CH-.05)),(N_,(.1,22.)),(C,(.06,CH*2**.5-.06))):
        W_=bays(F)[0] if F is not C else [(mid,w)]
        for f,(z0,z1) in WIN.items():
            H=[[(s-w/2+.03,z0+.03),(s+w/2-.03,z0+.03),(s+w/2-.03,z1-.03),(s-w/2+.03,z1-.03)] for s,w in W_]
            if F is E: H.append([(e0+.03,z0+.03),(NL-.13,z0+.03),(NL-.13,z1-.03),(e0+.03,z1-.03)])
            put(lining(F,s0,s1,FZ[f],FZ[f+1]-.3,H,'lin'),F.mx(),f,'core',.2)
def apronC(path,zh,zs): b=apron(path,zh,zs); b.v=[tuple(B0@Vector(v)) for v in b.v]; return b.mesh('apC')
# ================================================================== 3층 아래 벽, 밝은 띠, 난간 띠
def pieces(path,L=8.4):
    """꺾은선을 약 L 미터 조각으로 자른다(모서리는 조각 안에 둔다)"""
    P=[np.array(p,float) for p in path]; d=[0];
    for a,b in zip(P,P[1:]): d.append(d[-1]+np.linalg.norm(b-a))
    n=max(1,round(d[-1]/L)); C_=[d[-1]*i/n for i in range(n+1)]
    for i in range(1,n):
        for q in d[1:-1]:
            if abs(C_[i]-q)<1.6: C_[i]=q+1.6 if C_[i]>=q else q-1.6
    at=lambda s:next(P[i]+(P[i+1]-P[i])*(s-d[i])/(d[i+1]-d[i]) for i in range(len(P)-1) if s<=d[i+1]+1e-6)
    return [([tuple(at(a))]+[tuple(P[i]) for i in range(1,len(P)-1) if a+.01<d[i]<b-.01]+[tuple(at(b))],(a+b)/2/d[-1]) for a,b in zip(C_,C_[1:])]
def bands():
    n=lambda s:tuple(N_.p(s)); hi=[(0,86.),(0,CH),(CH,0),(NL,0),n(22.3)]
    def run(path,prof,m,f,k,back=.3,L=8.4):
        for p,u in pieces(path,L): b=K(B0); b.sweep(p,prof,m,back); put(b.mesh('band'),Matrix(),f,k,u)
    run([(0,21.2),(0,CH),(CH,0),(NL,0),n(22.3)],[(.36,6.9),(.36,6.95),(.45,8.92),(.45,8.94),(.09,9.2)],'an_taupe',2,'panel',.25)
    run([(0,24.9),(0,CH),(CH,0),(NL,0),n(22.3)],[(.72,24.5),(.80,24.53),(.80,26.77),(.74,26.8)],'an_ivory',6,'panel',.9)
    run([(0,93.2),(0,CH),(CH,0),(NL,0),n(22.3)],[(.72,33.7),(.80,33.73),(.80,34.84),(.76,34.87)],'an_ivory',8,'panel',.35)
    run([(0,93.2),(0,CH),(CH,0),(NL,0),n(22.3)],[(.84,34.87),(.84,34.93)],'an_wmet',8,'panel',.38)
    run([(0,93.2),(0,CH),(CH,0),(NL,0),n(22.3)],[(-.30,33.3),(-.30,33.72)],'an_soff',8,'panel',1.6)                       # 난간 띠 아래 그늘
def louvers():
    """7~8층: 같은 기둥 리듬 사이에 수평 타공 날개 8장, 뒤는 짙은 유리"""
    def blade(k,w,z,y0=-.60,y1=-.02,t=.028):
        a=.13; k.ext([(y0,z-t),(y0,z),(y1,z+a),(y1,z+a-t)],-w/2,w/2,'an_louv'); k.b(-w/2,w/2,y0-.012,y0+.012,z-.055,z+.02,M['an_louv'])
        for x in((-w/2+.03),(w/2-.03),0): k.ext([(y0+.02,z-t-.02),(y0+.02,z-t),(y1,z+a-t),(y1,z-.10)],x-.012,x+.012,'an_mull')
    def fn(w): return cached(('lv',round(w,2)),lambda k:[blade(k,w,27.2+.77*i) for i in range(8)]+[k.b(x-.03,x+.03,-.05,.02,26.9,33.6,M['an_mull']) for x in(-w/2+.03,w/2-.03,0)])
    def back(w,n):
        def f(k):
            zs=[26.8,28.9,29.9,32.6,33.6]
            for i in range(n):
                a,b=-w/2+w*i/n,-w/2+w*(i+1)/n
                for j,(z0,z1) in enumerate(zip(zs,zs[1:])): k.pane(a+.02,b-.02,z0+.02,z1-.02,.22,'an_teal' if j%2==0 else 'an_span')
                k.b(a-.025,a+.025,.16,.30,26.8,33.6,M['an_black'])
            for z in zs[1:-1]: k.b(-w/2,w/2,.17,.30,z-.025,z+.025,M['an_black'])
        return cached(('lb',round(w,2),n),f)
    for F in(E,S,N_):
        win,dk,lt=bays(F)
        for s,w in win: put(fn(w+.06),F.mx(s),6,'fin',u_of(F,s)); put(back(w+.3,2),F.mx(s),6,'bay',u_of(F,s))
        for s,w in dk: put(cached(('dkup',w),lambda k:k.b(-w/2,w/2,-.42,.3,26.8,33.72,M['an_pier']),.012),F.mx(s),6,'panel',u_of(F,s))
        for s in lt: put(cached(('ltup',),lambda k:k.b(-.575,.575,-.55,.3,26.8,33.72,M['an_col']),.012),F.mx(s),6,'col',u_of(F,s))
    mid=sum(CW)/2; w=CW[1]-CW[0]; put(cached(('lvc',),lambda k:[blade(k,w+.1,27.2+.77*i,-.70) for i in range(8)]+[k.b(x-.03,x+.03,-.05,.02,26.9,33.6,M['an_mull']) for x in np.linspace(-w/2+.05,w/2-.05,5)]),C.mx(mid),6,'fin',.1); put(back(w+.4,5),C.mx(mid),6,'bay',.1)
    p=lambda s:tuple(C.p(s)); up=[(.50,26.8),(.50,33.72)]
    for path,m in(([(0,5.5),(0,CH),p(CW[0])],'an_col'),([p(CW[1]),(CH,0),(5.1,0)],'an_pier')): b=K(B0); b.sweep(path,up,m,.3); put(b.mesh('cup'),Matrix(),6,'col',.1)
    w=NL-82.92; q=N_.p(1.3)                                                             # 북동 모서리: 날개가 감아 돌고 끝이 튀어나온다
    b=K(B0)
    for i in range(8): z=27.2+.77*i; b.sweep([(82.9,0),(NL,0),tuple(q)],[(.60,z-.05),(.60,z+.02),(.02,z+.13)],'an_louv',.0)
    put(b.mesh('lvne'),Matrix(),6,'fin',.5); put(back(w,2),E.mx(NL-w/2),6,'bay',.5); put(back(1.3,1),N_.mx(.65),6,'bay',.5)
# ================================================================== 저층부
SIGN=['#d8432f','#f0b429','#3a8f6a','#2f6fb2','#e9e5da','#d86f3a','#7a5aa8','#2aa3a0','#c93a5e']
def bar(q,mx,x0,x1,y,z,h,seed,e=5.):
    """글자 없는 간판: 폭이 다른 색 막대를 이어 붙인다"""
    r=random.Random(seed); c=[hexc(k)[:3] for k in r.sample(SIGN,3)]; x=x0
    while x<x1-.05: w=min(r.uniform(.12,.9),x1-x); q.q([(x,y,z),(x+w-.04,y,z),(x+w-.04,y,z+h),(x,y,z+h)],'an_lamp',e*r.uniform(.6,1.1),r.choice(c+[(1,.96,.88)]),mx); x+=w
def shopfit(q,mx,x0,x1,y0,y1,z0,z1,seed,hue=None):
    """상점 안: 색 벽, 매대, 옷걸이, 상자, 천장 조명. 글자와 상표는 없다"""
    r=random.Random(seed); wall=hue or r.choice([(.86,.83,.78),(.90,.88,.84),(.55,.12,.10),(.12,.13,.15),(.78,.60,.38),(.88,.86,.80),(.18,.30,.28)]); fl=r.choice([(.55,.50,.44),(.70,.68,.64),(.38,.28,.20)]); g=lambda a,b:(a,a,b,b); A='an_room'; k=r.uniform(.8,1.25)
    q.q([(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)],A,g(.55*k,1.5*k),wall,mx); q.q([(x0,y0,z0),(x0,y1,z0),(x0,y1,z1),(x0,y0,z1)],A,g(.4*k,1.*k),wall,mx); q.q([(x1,y1,z0),(x1,y0,z0),(x1,y0,z1),(x1,y1,z1)],A,g(.4*k,1.*k),wall,mx)
    q.q([(x0,y0,z0+.02),(x1,y0,z0+.02),(x1,y1,z0+.02),(x0,y1,z0+.02)],A,.55*k,fl,mx); q.q([(x0,y1,z1),(x1,y1,z1),(x1,y0,z1),(x0,y0,z1)],A,.5*k,(.75,.73,.7),mx)
    for y in np.arange(y0+.8,y1-.3,1.5): q.box(x0+.5,x1-.5,y-.05,y+.05,z1-.06,z1-.03,'an_lamp',11.,(1,.86,.68),mx)
    for i in range(int((x1-x0)/.62)):                                                     # 안쪽 벽 선반
        x=x0+.2+i*.62
        for z in np.arange(z0+.4,min(z1-.6,z0+2.4),.42): q.box(x,x+r.uniform(.3,.56),y1-.45,y1-.1,z,z+r.uniform(.14,.36),A,.9*k*r.uniform(.5,1.2),r.choice([hexc(c)[:3] for c in SIGN]+[(.8,.78,.74)]*6+[(.12,.12,.13)]*3),mx)
    q.box(x0+.6,x1-.6,y1-.5,y1-.05,z0+2.62,z0+2.68,'an_lamp',8.,(1,.80,.56),mx)
    for _ in range(int((x1-x0)*(y1-y0)/5)):                                               # 매대와 옷걸이
        x,y=r.uniform(x0+.7,x1-1.3),r.uniform(y0+.7,y1-1.4); h=r.choice([.45,.75,.9,1.3]); w=r.uniform(.5,1.5); q.box(x,x+w,y,y+r.uniform(.4,.8),z0,z0+h,A,.38*k,r.choice([(.75,.62,.45),(.9,.89,.86),(.16,.16,.17),(.62,.60,.57)]),mx,(0,))
        for j in range(int(w/.14)):
            if r.random()<.8: a=x+.04+j*.14; q.box(a,a+.10,y+.1,y+.35,z0+h,z0+h+r.uniform(.08,.5),A,.7*k,r.choice([hexc(c)[:3] for c in SIGN]+[(.85,.84,.80),(.12,.13,.16),(.5,.42,.34)]),mx,(0,))
    for _ in range(max(1,int((x1-x0)/4))):                                                # 마네킹 자리의 서 있는 형태
        x=r.uniform(x0+.6,x1-.6); y=y0+r.uniform(.5,.9); c=r.choice([(.12,.13,.17),(.7,.66,.58),(.45,.12,.12),(.2,.26,.36)]); q.box(x-.19,x+.19,y-.1,y+.1,z0+.85,z0+1.5,A,.8*k,c,mx); q.box(x-.15,x+.15,y-.08,y+.08,z0+.08,z0+.85,A,.6*k,(.12,.12,.14),mx); q.box(x-.08,x+.08,y-.09,y+.09,z0+1.56,z0+1.8,A,.8*k,(.7,.55,.45),mx)
def front(F,s0,s1,y,z0,z1,q,seed,step=1.12,door=True,frost=True,fit=True):
    """물러난 유리 상점 앞면: 검은 세로대, 불투명 띠(z 2.7~4.2), 문"""
    r=random.Random(seed); w=s1-s0; n=max(1,round(w/step)); k=K(); zs=[z0+.12,2.7,4.2,z1] if frost and z1>4.6 else [z0+.12,2.6,z1]
    for i in range(n+1): x=-w/2+w*i/n; k.b(x-.03,x+.03,y-.07,y+.09,z0,z1,M['an_black'])
    for z in zs: k.b(-w/2,w/2,y-.05,y+.07,z-.03,z+.03,M['an_black'])
    k.b(-w/2,w/2,y-.1,y+.1,z0,z0+.1,M['an_sus']); dr=r.randrange(1,max(2,n-2)) if door else -9
    for i in range(n):
        a,b=-w/2+w*i/n+.03,-w/2+w*(i+1)/n-.03
        for j,(c,d) in enumerate(zip(zs,zs[1:])): k.pane(a,b,c+.03,d-.03,y,'an_frost' if frost and z1>4.6 and j==1 and r.random()<.75 else 'an_shop')
        if i in(dr,dr+1): x=b-.12 if i==dr else a+.12; k.b(x-.018,x+.018,y-.13,y-.10,.8,1.9,M['an_sus']); k.b(a,b,y-.02,y+.02,z0+.12,z0+.24,M['an_sus'])
    put(k.mesh('front'),F.mx((s0+s1)/2),0,'bay',u_of(F,s0))
    if fit:
        shopfit(q,F.mx(),s0+.05,s1-.05,y+.15,y+7.2,0,min(4.0,z1),seed*7+1)
        if z1>5: shopfit(q,F.mx(),s0+.05,s1-.05,y+.15,y+6.2,4.3,z1-.02,seed*7+2)
def podium(q):
    """1~2층: 사각 열주, 3 m 물러난 상점 유리, 검은 처마 밑, 배너"""
    r=random.Random(8); col=lambda w,d:cached(('gc',w,d),lambda k:(k.b(-w/2,w/2,-.50,d,.12,6.9,M['an_col']),k.b(-w/2-.02,w/2+.02,-.52,d+.02,0,.12,M['an_gun'])),.015)
    for F,cs in((E,[5.6]+Ecol+[84.6]),(N_,[4.85,13.3,21.7]),(S,[-5.6,-13.225,-21.7])):
        for s in cs: put(col(1.4,1.3),F.mx(s),0,'col',u_of(F,s))
    b=[6.3]+Ecol+[84.4]
    for i,(a,c) in enumerate(zip(b,b[1:])):
        front(E,a+.35,c-.35,3.0,0,6.75,q,i+3); m=(a+c)/2
        if i%3!=1: bar(q,E.mx(),m-1.6,m+1.6,2.86,4.45,.62,i,3.2)
        if i in(1,3,4,6,8):                                                               # 기둥의 세로 배너(추상 색면)
            x=c; h=[hexc(k)[:3] for k in r.sample(SIGN,2)]; E_=E.mx(x-.95); q.box(-.02,.02,-.55,.28,2.4,2.44,'an_sus',0,(1,1,1),E_)
            for y0,y1,z0,z1,c_ in((-.5,.25,2.5,5.,h[0]),(-.5,.25,3.1+.2*(i%3),3.18+.2*(i%3),(.95,.93,.88)),(-.36,.11,3.6,4.6,h[1])): e=.004*(c_!=h[0]); [q.q([(e*g,y0,z0),(e*g,y1,z0),(e*g,y1,z1),(e*g,y0,z1)][::g],'an_room',.30,c_,E_) for g in(1,-1)]
    front(S,-20.9,-13.9,3.0,0,6.75,q,41); front(S,-12.5,-6.4,3.0,0,6.75,q,42); front(N_,1.,12.6,3.,0,6.75,q,43); front(N_,14.,21.,3.,0,6.75,q,44)
    # 빗면: 2개 층 높이 유리 상자가 물러난 주 출입구
    k=K(B0); g=[(4.6,8.6),(8.6,4.6)]; t=Vector((.7071,-.7071,0)); n=Vector((-.7071,-.7071,0)); o=Vector((*g[0],0)); L=math.dist(*g)
    for i in range(6): p=o+t*L*i/5; k.box((*p[:2],3.4),(.07,.16,6.7),M['an_black'],-math.pi/4)
    for z in(.1,2.7,4.2,6.7): k.box((*(o+t*L/2)[:2],z),(L,.12,.07),M['an_black'],-math.pi/4)
    for i in range(5):
        for j,(z0,z1) in enumerate(((.13,2.67),(2.73,4.17),(4.23,6.67))): a,c=o+t*(L*i/5+.04),o+t*(L*(i+1)/5-.04); k.q((a.x,a.y,z0),(c.x,c.y,z0),(c.x,c.y,z1),(a.x,a.y,z1),'an_shop' if j!=1 or i in(1,3) else 'an_frost')
    put(k.mesh('entry'),Matrix(),0,'bay',.1); shopfit(q,C.mx(),.2,6.4,5.7,12.,0,6.7,77,(.80,.74,.64));
    for x in(2.2,4.4): q.box(x-.9,x+.9,8.4,8.44,6.0,6.04,'an_lamp',14.,(1,.82,.6),C.mx())
    k=K(B0); k.add([(x,y,6.86) for x,y in((0,21.2),(4.2,21.2),(4.2,9),(9,4.2),(NL-1,4.2),(NL,0),(CH,0),(0,CH))],[tuple(range(7,-1,-1))],'an_soff')
    for x in np.arange(6,NL-1,2.1): k.b(x-.03,x+.03,-.3,3.,6.82,6.87,M['an_gun'])
    for y in(.6,1.8): k.b(5,NL-1,y-.03,y+.03,6.82,6.87,M['an_gun'])
    put(k.mesh('soffit'),Matrix(),1,'soffit',.3)
    for x in np.arange(7,NL-1,2.1): q.box(x+.98,x+1.12,1.13,1.27,6.80,6.83,'an_lamp',26.,(1,.83,.62),B0)
    for y in np.arange(7,20,2.1): q.box(1.13,1.27,y+.9,y+1.05,6.80,6.83,'an_lamp',26.,(1,.83,.62),B0)
    # 깃대 세 개(깃발은 무늬 없이 흰색)
    for i,(s,d) in enumerate(((1.1,-3.4),(3.3,-3.9),(5.5,-3.4))):
        p=C.p(s,d); k=K(B0); k.cyl((*p,0),.075,8.2+.6*(i==1),M['an_sus'],14,.035); k.cyl((*p,0),.14,1.1,M['an_sus'],14); k.sph((*p,8.25+.6*(i==1)),.07,M['an_gold'],8); put(k.mesh('pole',0,True),Matrix(),0,'rail',.1)
        k=K(B0); a=Vector((*p,7.9+.6*(i==1))); pts=[[a+Vector((.05+.075*j,.07*math.sin(j*1.9+i)*(.4+z*.4),-z*.62-.05*j*(1-.2*z))) for j in range(9)] for z in(0,1,2)]
        for z in range(2):
            for j in range(8): k.q(pts[z+1][j],pts[z+1][j+1],pts[z][j+1],pts[z][j],'an_wall')
        put(k.mesh('flag',0,True),Matrix(),0,'light',.1)
# ================================================================== 남쪽 면: 상아색 석재 곡선 벽 + 대형 루버
CURVE=[(24.9,26.8),(25.,26.3),(26,24),(27,21),(28,18.5),(29,15.8),(30,13),(30.8,11.5),(32,10.3),(33.5,9.5),(35,9.15),(37.5,9.0)]
def smooth(P,n=6):
    P=np.array(P,float); Q_=[]
    for i in range(1,len(P)-2):
        a,b,c,d=P[i-1],P[i],P[i+1],P[i+2]
        for t in np.linspace(0,1,n,endpoint=False): Q_.append(tuple(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    return [tuple(P[0])]+Q_+[tuple(P[-2]),tuple(P[-1])]
def south(q):
    cv=smooth(CURVE); cz=np.array([p[1] for p in cv])[::-1]; cy=np.array([p[0] for p in cv])[::-1]; edge=lambda z:float(np.interp(z,cz,cy)) if z<26.75 else 22.3
    o=[(21.15,2.9),(21.15,26.8)]+cv+[(86.05,9.0),(86.05,6.4),(61,4.6),(39,3.5)]; rc=lambda y0,y1,z0,z1:[(-y1,z0),(-y0,z0),(-y0,z1),(-y1,z1)]
    H=[rc(21.95,24.45,*WIN[f][:1],WIN[f][1]-.05) for f in(3,4,5)]+[rc(22.1,22.75,9.4,12.),rc(24.2,24.85,9.4,12.)]+[rc(y,y+.63,5.3,6.95) for y in list(np.arange(24.4,41,1.72))+list(np.arange(63.,84,1.72))]
    b=K(); b.plate([(-y,z) for y,z in o],H,.60,1.5,'an_ivory'); put(b.mesh('stoneS'),S.mx(),3,'panel',.2)
    k=K()                                                                                 # 곡선을 따라가는 어두운 금속 테두리
    for (y0,z0),(y1,z1) in zip(cv,cv[1:]): k.q((-y0,-.62,z0),(-y0,1.5,z0),(-y1,1.5,z1),(-y1,-.62,z1),'an_ivory')
    for f in(3,4,5): z0,z1=WIN[f][0],WIN[f][1]-.05; put(window(2.5,z1-z0,'a'),S.mx(-23.2,z0,.55),f,'bay',.2); q.box(-24.45,-21.95,1.5,1.52,z0,z1,'an_room',.25,(.5,.48,.44),S.mx())
    for h in H[3:]: x0,x1,z0,z1=h[0][0],h[1][0],h[0][1],h[2][1]; k.pane(x0,x1,z0,z1,.75,'an_glass'); k.b(x0,x1,.70,.80,(z0+z1)/2-.03,(z0+z1)/2+.03,M['an_frame']); k.b(x0,x0+.05,.70,.80,z0,z1,M['an_frame']); k.b(x1-.05,x1,.70,.80,z0,z1,M['an_frame'])
    put(k.mesh('slots'),S.mx(),2,'bay',.2)
    # 유리 커튼월(석재 면보다 2 m 뒤)
    Y0,Y1=22.3,86.; n=30; xs=np.linspace(Y0,Y1,n+1); zs=[9.0,12.3,13.7,16.4,17.7,20.4,21.7,24.4,25.7,28.4,29.7,32.4,33.6]; k=K()
    for i,(a,c) in enumerate(zip(xs,xs[1:])):
        for j,(z0,z1) in enumerate(zip(zs,zs[1:])):
            if edge(z0)>c+.2: continue
            k.pane(-c+.03,-a-.03,z0+.03,z1-.03,1.5,'an_tealS' if j%2==0 else 'an_spanS')
        k.b(-a-.035,-a+.035,1.38,1.58,9,33.6,M['an_black'])
    for z in zs: k.b(-Y1,-max(edge(z),Y0),1.40,1.58,z-.035,z+.035,M['an_black'])
    put(k.mesh('curtS'),S.mx(),4,'bay',.3); k=K()
    for y0,y1 in((38.,41.),(43.,46.)):                                                     # 세로 환기 그릴 묶음
        for z0,z1 in((14.2,17.4),(18.2,21.4),(22.2,25.4)):
            for t in range(3):
                a=y0+t*1.02; k.b(-a-.96,-a,.95,1.0,z0,z1,M['an_dark']); [k.ext([(.78,z),(.78,z+.02),(.95,z+.07),(.95,z+.05)],-a-.94,-a-.02,'an_gun') for z in np.arange(z0+.05,z1-.08,.12)]; k.b(-a-.98,-a-.94,.74,.97,z0,z1,M['an_mull']); k.b(-a-.02,-a+.02,.74,.97,z0,z1,M['an_mull'])
    put(k.mesh('vents'),S.mx(),4,'panel',.3)
    # 가로 날개 31장(간격 0.79 m)과 세로 받침
    for i in range(31):
        z=9.55+.79*i; a=edge(z)+.05; j=0
        while a<85.9:
            c=min(85.95,24.9+8.4*math.ceil((a-24.9+.5)/8.4)); w=c-a-.02; me=cached(('sb',round(w,2)),lambda k:(k.ext([(.22,-.03),(.22,0),(.74,.12),(.74,.09)],-w/2,w/2,'an_louv'),k.b(-w/2,w/2,.205,.235,-.07,.02,M['an_louv']),[k.ext([(.24,-.05),(.24,-.03),(.95,.13),(.95,-.12)],x-.01,x+.01,'an_mull') for x in np.arange(-w/2+.4,w/2,2.1)]))
            put(me,S.mx(-(a+c)/2,z),int(np.searchsorted([13.7,17.7,21.7,25.7,29.7],z))+2,'fin',.2+.6*(a-22)/64); a=c; j+=1
    for y in np.arange(24.9+8.4,86,4.2): put(cached(('sp',),lambda k:k.b(-.04,.04,.84,1.0,9.05,33.6,M['an_mull'])),S.mx(-y),4,'col',.3)
    # 루버 위 처마, 남서 끝의 떠 있는 석재 덩어리
    k=K(); k.b(-86,-22.3,-.55,1.6,33.55,33.72,M['an_ivory']); k.plate([(-93.3,12.7),(-86.0,12.7),(-86.0,33.72),(-93.3,33.72)],[],.60,3.,'an_ivory'); k.b(-86.0,-22.35,1.6,1.7,8.7,33.6,M['an_dark']); put(k.mesh('swmass'),S.mx(),6,'panel',.9)
    put(cached(('c217',),lambda k:k.b(-.57,.57,-.55,1.5,26.8,33.72,M['an_ivory'])),S.mx(-21.75),6,'col',.2)
    # 1층: 기둥, 물러난 유리, 목재 계단 자리, 지하주차장 입구
    bt=lambda y:float(np.interp(y,[21,39,61,86],[2.95,3.5,4.6,6.4])); cs=[30.1,38.5,46.9,55.3,63.7,72.1,80.5,90.9]
    for y in cs: h=bt(min(y,86))+.3 if y<86 else 8.8; put(cached(('gcS',round(h,2)),lambda k:k.b(-.75,.75,-.5,1.9,0,h,M['an_col']),.015),S.mx(-y),0,'col',.4)
    for i,(a,c) in enumerate(zip([22.4]+cs,cs)):
        h=bt((a+c)/2)+.2
        if i==4:                                                                          # 주차장 입구: 검은 안쪽, 노란 선조명
            q.box(-c,-a,5.,14.,-.5,h,'an_dark',0,(1,1,1),S.mx(),(2,)); [q.box(-c+.9,-a-.9,y,y+.12,h-.25,h-.2,'an_lamp',9.,(1,.72,.32),S.mx()) for y in(1.5,4.,7.,10.)]; q.box(-c+.8,-a-.8,-.3,-.26,h-.75,h-.45,'an_lamp',3.,(1,.75,.1),S.mx()); continue
        front(S,-c+.8,-a-.8,4.6,0,h,q,60+i,frost=False,fit=i in(0,1,2,5))
        if i in(0,1,2):
            k=K()
            for t in range(4): k.b(-c+.8,-a-.8,1.2+.75*t,4.4,.0+.36*t,.36*(t+1)-.03,M['an_ivory']); k.b(-c+.8,-a-.8,1.17+.75*t,1.95+.75*t,.36*(t+1)-.03,.36*(t+1)+.02,M['an_deck'])
            put(k.mesh('steps'),S.mx(),0,'land',.3)
    k=K(); [k.b(-86,-21.2,-.55,4.7,bt(y)+.2,bt(y)+.25,M['an_soff']) for y in(30,)]; put(k.mesh('soffS'),S.mx(),1,'soffit',.4)
# ================================================================== 북쪽 낮은 날개, 서쪽 면
def ribbons(F,L,s0,s1,zt,seed,bot=6.9,taper=0,top=None,q=None):
    """밝은 석재에 가로 띠창 네 줄"""
    rows=[(9.6,12.2),(14.8,16.6),(18.6,20.4),(22.3,24.1)]; out=top or [(0,bot),(L,bot),(L,zt),(0,zt)]; H=[]
    for i,(a,b) in enumerate(rows):
        if out[0][1]>a: continue
        x0=s0+(1.2*i if taper==1 else 0); x1=s1
        H.append([(x0,a),(x1,a),(x1+(3 if taper==2 else 0),b),(x0,b)] if taper==2 else [(x0,a),(x1,a),(x1,b),(x0,b)])
    k=K(); k.plate(out,H,.5,.75,'an_ivory'); put(k.mesh('rib'),F.mx(),3,'panel',u_of(F,L/2)); k=K(); r=random.Random(seed)
    for h in H:
        x0,x1,a,b=h[0][0],h[1][0],h[0][1],h[2][1]; n=max(1,round((x1-x0)/1.15))
        for i in range(n): u,v=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n; k.pane(u+.02,v-.02,a,b,.45,'an_glass'); k.b(u-.03 if i%7 else u-.3,u+.03 if i%7 else u+.3,.05 if i%7==0 else .38,.5,a,b,M['an_frame' if i%7 else 'an_ivory'])
        k.b(x0,x1,.38,.5,a,a+.05,M['an_frame']); k.b(x0,x1,.38,.5,b-.05,b,M['an_frame'])
        if q: rooms(q,F,[x0+(x1-x0)*i/max(1,round((x1-x0)/8.4)) for i in range(max(1,round((x1-x0)/8.4))+1)],a-.9,b+.35,.8,6.,seed+int(a))
    put(k.mesh('ribw'),F.mx(),3,'bay',u_of(F,L/2))
def northwest(q):
    L=80.6; ribbons(N_,L,24.5,L-3.5,26.6,31,top=[(22.,6.9),(L,6.9),(L,26.6),(22.,26.6)],q=q)
    ribbons(W1,54.6,2.,54.5,26.6,32,bot=6.9,q=q); Lw=44.05; ribbons(W2,Lw,0.05,Lw-7.5,0,33,top=[(0,9.),(Lw-9,9.),(Lw-7,12.7),(Lw,12.7),(Lw,33.72),(Lw-26.6,33.72),(3.,26.6),(0,26.6)],taper=2,q=q)
    for F,L_,a in((N_,L,30.3),(W1,54.6,4.),(W2,Lw,2.)):
        for s in np.arange(a,L_,8.4): put(cached(('gcN',),lambda k:k.b(-.6,.6,-.4,1.0,0,7.,M['an_col']),.015),F.mx(s),0,'col',u_of(F,s))
        s0=22.3 if F is N_ else .5; n=round((L_-s0)/8.4)
        for i in range(n): front(F,s0+(L_-s0)*i/n,s0+(L_-s0)*(i+1)/n,2.2,0,6.8,q,90+i+int(L_),fit=F is not W2)
    # 물러난 7~8층 유리와 그 위 옥상정원 가장자리
    P=[N_.p(22.2,3.),N_.p(L-7.,3.2),W1.p(26.,8.),W1.p(54.6,5.5),W2.p(16.,2.5)]; k=K(B0)
    for e_,(a,b) in enumerate(zip(P,P[1:])):
        a,b=np.array(a),np.array(b); d=b-a; Ld=np.linalg.norm(d); n=max(1,round(Ld/1.5)); g=math.atan2(d[1],d[0]); m_=max(1,round(Ld/7)); X_=[.1+(Ld-.2)*i/m_ for i in range(m_+1)]; [rooms(q,Face(a,d),X_,z0,z1,.20,4.6,700+e_*10+j,.74) for j,(z0,z1) in enumerate(((26.05,29.1),(30.2,32.9)))]
        for i in range(n):
            u,v=a+d*(i+.02)/n,a+d*(i+.98)/n
            for z0,z1,m in((26.0,29.2,'an_blue'),(29.2,30.2,'an_span'),(30.2,33.0,'an_blue')): k.q((*u,z0+.03),(*v,z0+.03),(*v,z1-.03),(*u,z1-.03),m)
            k.box((*(a+d*i/n),29.5),(.06,.12,7.),M['an_mull'],g)
        for z in(29.2,30.2,33.0): k.box((*((a+b)/2),z),(Ld,.14,.07),M['an_mull'],g)
        k.box((*((a+b)/2),33.75),(Ld+.3,.5,1.4),M['an_ivory'],g)
    put(k.mesh('setback'),Matrix(),6,'bay',.7)
    b=K(B0); b.sweep([N_.p(22.3),(97.4,79.7),(44,91.1),W2.p(2.)],[(.62,26.6),(.62,26.68)],'an_wmet',1.0); put(b.mesh('nwcap'),Matrix(),6,'panel',.7)
# ================================================================== 실내(창 너머)
def rooms(q,F,xs,z0,z1,y0,depth,seed,on=.68,wins=(),gain=1.):
    """창 너머로 보이는 방: 벽·천장·책상·모니터·책장·사람 그림자와 천장 조명. 방마다 켜짐·색온도가 다르다"""
    r=random.Random(seed); A='an_room'; mx=F.mx()
    for x0,x1 in zip(xs,xs[1:]):
        L=gain*(r.uniform(.75,1.3) if r.random()<on else r.choice([.02,.03,.12])); w=r.random(); T=(1.,.80+.12*w,.58+.34*w); wl=r.choice([(.86,.85,.82),(.82,.80,.76),(.88,.88,.88),(.62,.66,.68),(.72,.60,.46)]); c=lambda k:tuple(a*b for a,b in zip(k,T)); g=lambda a,b:(a*L,a*L,b*L,b*L); y1=y0+depth*r.uniform(.75,1.)
        q.q([(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)],A,g(.55,1.15),c(wl),mx); q.q([(x0,y0,z0),(x0,y1,z0),(x0,y1,z1),(x0,y0,z1)],A,g(.45,.95),c(wl),mx); q.q([(x1,y1,z0),(x1,y0,z0),(x1,y0,z1),(x1,y1,z1)],A,g(.45,.95),c(wl),mx)
        q.q([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)],A,.40*L,c((.36,.36,.36)),mx); q.q([(x0,y1,z1),(x1,y1,z1),(x1,y0,z1),(x0,y0,z1)],A,.62*L,c((.86,.86,.85)),mx)
        for x in np.arange(x0+1.,x1-.8,2.1):
            for y in np.arange(y0+.9,y1-.5,2.3): q.box(x-.15,x+.15,y-.62,y+.62,z1-.035,z1-.01,'an_lamp',9.5*L if L>.2 else .15,c((1,1,1)),mx,(1,))
        for x in np.arange(x0+.7,x1-1.5,1.75):                                             # 책상과 화면
            for y in(y0+1.3,y0+3.7):
                if y>y1-1. or r.random()<.2: continue
                q.box(x,x+1.45,y,y+.7,z0+.70,z0+.74,A,.55*L,c((.70,.60,.46)),mx); q.box(x+.05,x+.1,y,y+.7,z0,z0+.7,A,.3*L,(.2,.2,.2),mx); q.box(x+.4,x+1.05,y+.42,y+.45,z0+.9,z0+1.28,A,.9*min(L,1)*r.choice([.2,1,1.4]),r.choice([(.35,.55,.85),(.75,.82,.9),(.1,.12,.14)]),mx)
                if r.random()<.55: q.box(x+.5,x+.95,y-.55,y-.25,z0+.45,z0+1.0,A,.35*L,(.12,.13,.15),mx); q.box(x+.52,x+.92,y-.42,y-.2,z0+.8,z0+1.22,A,.5*L,r.choice([(.2,.26,.38),(.75,.74,.7),(.35,.2,.2),(.1,.1,.12)]),mx); q.box(x+.63,x+.81,y-.38,y-.2,z0+1.26,z0+1.48,A,.5*L,(.08,.06,.05),mx)
        x=x0+.3
        while x<x1-1.2:                                                                    # 안쪽 벽 책장
            w_=r.uniform(.8,1.6)
            if r.random()<.6: q.box(x,x+w_,y1-.4,y1-.05,z0,z0+r.choice([1.2,1.9,2.2]),A,.5*L,c(r.choice([(.52,.40,.28),(.80,.79,.76),(.30,.31,.33)])),mx)
            x+=w_+.1
    for s,w,a,b in wins:                                                                   # 블라인드
        if r.random()<.5: h=r.choice([.25,.4,.4,.6,.9])*(b-a); k=.32*gain if r.random()<on else .03; q.q([(s-w/2+.07,y0-.02,b-h),(s+w/2-.07,y0-.02,b-h),(s+w/2-.07,y0-.02,b),(s-w/2+.07,y0-.02,b)],A,(k*.7,k*.7,k,k),(.92,.86,.76),mx)
def interiors(q,clear,filled):
    r=random.Random(3)
    for F,xs in((E,[5.2]+[c-.1 for c in Ecol]+[NL-.2]),(S,[-21.,-13.2,-6.0]),(N_,[2.2,4.9,13.3,21.8]),(C,[.5,6.2])):
        w=bays(F)[0] if F is not C else [(sum(CW)/2,CW[1]-CW[0])]
        for f,(a,b) in WIN.items():
            if f==4 and filled and F is C: continue
            X_=xs
            if f==4 and filled: X_=[x for x in xs if x>36.6] if F is E else ([] if F is S else xs); X_=([36.7]+X_) if F is E else X_
            if len(X_)>1: rooms(q,F,X_,FZ[f]+.02,min(FZ[f]+2.72,FZ[f+1]-.4) if f>2 else FZ[f]+3.5,.13,6.8 if F is not C else 4.,f*100+len(xs)+int(abs(xs[0])),.55 if f in(3,5) else .97 if f==4 else .72,[(s,w_,a,b) for s,w_ in w if not(f==4 and (F is S or F is C or s<37))],.38 if f in(3,5) and F is not E else .54 if f in(3,5) else 1.65 if f==4 else 1.)
        for f in(6,7): rooms(q,F,xs,FZ[f]+.02,FZ[f]+2.7,.42,6.,f*90+int(abs(xs[-1])),.62)
    for f in range(2,8): rooms(q,S,[-86+i*8.4 for i in range(8 if f>2 else 6)]+[-22. if f>2 else -37.4],FZ[f]+.05,FZ[f]+2.75,1.75,6.5,f*70,.90,gain=2.7)
def slabs():
    for f in range(2,9):
        k=K(B0); V,Fc,O=cdt([outline(f),HOLE]); z=FZ[f]-(.012 if f<8 else 0)
        for t,o in zip(Fc,O):
            if 1 in o: continue
            a,b,c=[V[i] for i in t]; t=t if (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])>0 else t[::-1]; k.add([(*V[i],z) for i in t],[(0,1,2)],'an_wall' if f<8 else 'an_dark'); k.add([(*V[i],z-.32) for i in t[::-1]],[(0,1,2)],'an_wall')
        put(k.mesh('slab'),Matrix(),f,'slab',0)
    k=K(B0); V,Fc,O=cdt([outline(6),outline(7)])                                          # 26 m 높이의 좁은 테라스
    for t,o in zip(Fc,O):
        a,b,c=[V[i] for i in t]
        if o==[0] or list(o)==[0]: t=t if (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])>0 else t[::-1]; k.add([(*V[i],FZ[6]+.16) for i in t],[(0,1,2)],'an_plaza')
    if k.v: put(k.mesh('terrace'),Matrix(),6,'roof',.6)
# ================================================================== 안마당
def court(q):
    H=ccw(HOLE)[::-1]; m=[(H[0][0]+H[-1][0])/2,(H[0][1]+H[-1][1])/2]; ring=[tuple(m)]+H+[tuple(m)]; R_=np.array(ring); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(R_,axis=0),axis=1))]; L=d[-1]; at=lambda s:np.array([np.interp(s%L,d,R_[:,i]) for i in(0,1)])
    for f in(4,5,6,7,8):
        b=K(B0); b.sweep(ring,[(.30,FZ[f]-.95),(.34,FZ[f]-.92),(.34,FZ[f]+.32),(.28,FZ[f]+.36)] if f<8 else [(.42,32.7),(.45,32.75),(.45,34.6),(.40,34.65)],'an_white',.2); put(b.mesh('cw'),Matrix(),f,'panel',.8)
    k=K(B0); n=round(L/1.5); r=random.Random(9)
    for i in range(n):
        a,b=at(L*(i+.02)/n),at(L*(i+.98)/n)
        for f in(4,5,6,7): k.q((*a,FZ[f]+.36),(*b,FZ[f]+.36),(*b,FZ[f+1]-.95),(*a,FZ[f+1]-.95),'an_blue')
        c=at(L*i/n); k.cyl((*c,14),.035,19,M['an_mull'],4)
    put(k.mesh('cglass'),Matrix(),5,'bay',.8)
    for f in(4,5,6,7):                                                                    # 유리 뒤 밝은 방
        for i in range(0,n,5):
            a,b=at(L*i/n),at(L*(i+5)/n); v=np.array([-(b-a)[1],(b-a)[0]])/np.linalg.norm(b-a); a,b=a+v*2.6,b+v*2.6; e=r.uniform(.5,1.2) if r.random()<.66 else .03; w=r.random(); T=(1,.82+.1*w,.62+.3*w); z=FZ[f]; q.q([(*a,z),(*b,z),(*b,z+2.7),(*a,z+2.7)],'an_room',(.4*e,.4*e,1.1*e,1.1*e),tuple(.8*x for x in T),B0); q.q([(*a,z+2.7),(*b,z+2.7),(*(b-v*2.5),z+2.7),(*(a-v*2.5),z+2.7)],'an_room',.7*e,T,B0); c=(a+b)/2-v*1.2; q.box(c[0]-.9,c[0]+.9,c[1]-.12,c[1]+.12,z+2.62,z+2.65,'an_lamp',9*e,T,B0)
    # 1~3층: 물결치는 흰 띠, 난간, 원기둥, 상점
    wav=lambda s,p:1.7+.9*math.sin(s/L*2*math.pi*3+p)+.5*math.sin(s/L*2*math.pi*5+p*2)
    for f,z in((1,4.3),(2,9.0),(3,13.6)):
        W_=[]
        for i in range(161): s=L*i/160; a,b=at(s-.6),at(s+.6); t=(b-a)/np.linalg.norm(b-a); W_.append(tuple(at(s)+np.array([t[1],-t[0]])*wav(s,f*.8)))
        b=K(B0); b.sweep(W_,[(0,z-1.0),(.08,z-.95),(.08,z-.62),(.0,z-.60),(.0,z-.56),(.08,z-.54),(.08,z-.2),(0,z-.18),(0,z-.14),(.08,z-.12),(.08,z+.25),(0,z+.28)],'an_white',3.2); put(b.mesh('cs'),Matrix(),f,'slab',.8)
        k=K(B0); [k.q((*W_[i],z+.3),(*W_[i+1],z+.3),(*W_[i+1],z+1.25),(*W_[i],z+1.25),'an_rail') for i in range(160)]; k.sweep(W_,[(.03,z+1.25),(.03,z+1.30)],'an_sus',.03); put(k.mesh('cr'),Matrix(),f,'rail',.8)
        for i in range(0,160,4): a,b=np.array(W_[i]),np.array(W_[i+4]); v=np.array([-(b-a)[1],(b-a)[0]]); v/=np.linalg.norm(v); c=(a+b)/2+v*.9; q.box(c[0]-.5,c[0]+.5,c[1]-.05,c[1]+.05,z-1.05,z-1.02,'an_lamp',16.,(1,.80,.55),B0)
    for f,(z,h) in enumerate(((0,3.3),(4.35,3.6),(9.05,3.5))):
        for i in range(0,n,4):
            a,b=at(L*i/n),at(L*(i+4)/n); v=np.array([-(b-a)[1],(b-a)[0]])/np.linalg.norm(b-a); a,b=a+v*2.2,b+v*2.2; c=r.choice([(.9,.84,.74),(.86,.60,.34),(.30,.45,.42),(.92,.88,.80),(.62,.18,.14)]); e=r.uniform(.8,1.4); q.q([(*a,z),(*b,z),(*b,z+h),(*a,z+h)],'an_room',(.7*e,.7*e,1.5*e,1.5*e),c,B0)
            k=K(B0); a,b=a-v*1.2,b-v*1.2; k.q((*a,z),(*b,z),(*b,z+h),(*a,z+h),'an_shop'); put(k.mesh('csh'),Matrix(),f,'bay',.8)
    for i in range(24): c=at(L*(i+.5)/24); a=at(L*(i+.5)/24+.5)-c; v=np.array([a[1],-a[0]])/np.linalg.norm(a); put(cached(('cc',),lambda k:k.cyl((0,0,0),.5,13.6,M['an_white'],28),0,True),B0@Matrix.Translation((*(c+v*.6),0)),0,'col',.8)
    # 바닥: 원형 바닥분수와 동심원 포장, 노란 파라솔
    cx,cy=Lc((-36,11.6)); k=K(B0)
    for j,(r0,r1,m) in enumerate([(0,5.8,'an_gun'),(5.8,6.4,'an_white'),(6.4,8.2,'an_plaza'),(8.2,8.6,'an_gun'),(8.6,11.,'an_brick'),(11.,11.4,'an_gun'),(11.4,15.,'an_plaza'),(15.,15.4,'an_white')]):
        for i in range(72): a,b=i*math.pi/36,(i+1)*math.pi/36; p=lambda r_,t:(cx+r_*math.cos(t),cy+r_*math.sin(t),.19); k.add([p(r0,a),p(r1,a),p(r1,b),p(r0,b)],[(0,1,2,3)],m)
    for i in range(24): a=i*math.pi/12; q.box(cx+4*math.cos(a)-.08,cx+4*math.cos(a)+.08,cy+4*math.sin(a)-.08,cy+4*math.sin(a)+.08,.20,.23,'an_lamp',30.,(.75,.9,1.),B0)
    put(k.mesh('cplaza'),Matrix(),0,'land',.8)
    for i in range(10):
        a=i*.6283+.2; put(cached(('par',),lambda k:(k.cyl((0,0,0),.03,2.7,M['an_wmet'],10),k.lathe((0,0,2.35),[(1.75,0),(1.72,.04),(.8,.42),(.1,.66)],M['an_yel2'],8),k.lathe((0,0,2.95),[(.75,0),(.1,.28)],M['an_yel2'],8),k.cyl((0,0,.72),.5,.03,M['an_gun'],20),k.cyl((0,0,0),.3,.06,M['an_gun'],16),[k.b(1.0*math.cos(t)-.22,1.0*math.cos(t)+.22,1.0*math.sin(t)-.22,1.0*math.sin(t)+.22,.42,.46,M['an_gun']) for t in(0,1.57,3.14,4.71)])),B0@Matrix.Translation((cx+13.3*math.cos(a),cy+13.3*math.sin(a),.2)),0,'land',.8)
# ================================================================== 옥상
def roof(q):
    zr=33.62; se=[(84.6,1.2),(9.5,1.2),(33.4,23.9),(34.6,24.4),(68.6,23.0),(88.2,19.6)]; nw=[(89.5,24.5),(69.8,24.0),(65.6,66.),(62.,70.8),(27.6,72.),(25.6,86.),(41.,86.5),(66,79.),(92.,74.)]
    ex=[(60,.0)]; pts=smooth([(12,3.),(20,8.),(32,13.),(46,11.),(60,14.5),(74,11.),(84,7.),(90,2.)],8); pth=strip(pts,.9); g2=smooth([(24,82),(34,80.5),(46,81),(58,77),(68,72),(76,62),(80,48),(78,34),(84,26),(92,22)],8); pg=strip(g2,1.5); c=[(83.5+6.6*math.cos(t),66+6.6*math.sin(t)) for t in np.arange(0,6.28,.26)]; c2=[(83.5+4.2*math.cos(t),66+4.2*math.sin(t)) for t in np.arange(0,6.28,.35)]
    LO=[outline(8),HOLE,se,nw,pth,pg,c,c2]; mt=['an_membr',None,'an_sedum','an_lawn','an_plaza','an_brick','an_plaza','an_lawn']; V,F,O=cdt(LO); k=K(B0)
    for t,o in zip(F,O):
        if 1 in o or 0 not in o: continue
        i=max(o);
        if i==4 and 2 not in o: i=0
        if i==5 and 3 not in o: i=0
        a,b,d=[V[j] for j in t]; t=t if (b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0])>0 else t[::-1]; k.add([(*V[j],zr+(.10 if i in(2,3) else .12 if i>3 else 0)) for j in t],[(0,1,2)],mt[i])
    put(k.mesh('roof'),Matrix(),8,'roof',0)
    k=K(B0); k.sweep([N_.p(22.3),(69.2,23.2)],[(.2,zr),(.2,34.9)],'an_ivory',.2); k.sweep([(8.2,.75),(33.2,24.6)],[(.15,zr),(.15,34.1)],'an_ivory',.15); k.sweep([W2.p(17.),(27.2,71.5)],[(.2,zr),(.2,34.9)],'an_ivory',.2); put(k.mesh('rwall'),Matrix(),8,'roof',.1)
    # 태양광 60x12 m: 낮은 각도로 여섯 줄
    for j in range(6):
        for i in range(8): put(cached(('pv',),lambda b:(b.box((0,0,.62),(1.62,6.3,.04),M['an_pv'],0,(.20,'Y')),[b.rod((x,y,0),(x,y,.62+(x*-.2)),.025,M['an_steel'],6) for x in(-.6,.6) for y in(-2.8,0,2.8)],[b.b(x-.03,x+.03,-3.1,3.1,.5+(x*-.2),.55+(x*-.2),M['an_steel']) for x in(-.6,.6)])),B0@Matrix.Translation((4.3+j*2.0,15.5+i*6.7,zr)),8,'pv',i/8)
    import ccb.assets.kit_roof as KR
    c=bpy.data.collections.get('T_K'); T=lambda x,y,a=0.,z=zr:np.array(B0@Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z'))
    def kr(kind,x,y,a=0.,sd=0,z=zr,**p):
        for o in KR.put(kind,c,T(x,y,a,z),sd,**p): o['b']='K'; o['f']=8; o['k']='roof'; o['u']=.5
    for i,(x,y) in enumerate(((19.5,34),(19.5,42),(20,55),(20.5,61),(74,17.),(78.5,16.5),(70,18.))): kr('rtu',x,y,math.pi/2*(i%2),i)
    for x,y in((23,28),(23,48),(55,20.),(62,18.),(82,14.)): kr('condenser',x,y,0,int(x)); kr('condenser',x+1.3,y,0,int(x)+1)
    for x,y in((24.5,38),(16.5,20),(24,58),(50,17),(40,5),(66,4),(22,66)): kr('vent_mushroom',x,y,0,int(y)); kr('vent_pipe',x+1.,y+.6,0,int(y))
    for i in range(3):                                                                    # 남서쪽 오목한 칸의 냉각탑
        for j in range(2): kr('cooling_tower',5.2+i*7.4,78.5+j*7.2,0,i*2+j,33.0,w=6.2,d=6.2,h=2.6,nx=2,ny=2,ladder=False)
    k=K(B0); [k.sweep(p,[(.12,zr),(.12,35.2)],'an_wmet',.12) for p in([(1.2,74.3),(26.2,74.3)],[(26.2,74.3),(26.2,91.)])]
    for x,y in((4,4.8),(4.,30),(4,60),(NL-3,2),(50,2.),(89,60),(31,86)): k.cyl((x,y,zr),.03,6.2,M['an_steel'],8,.01); k.b(x-.25,x+.25,y-.25,y+.25,zr,zr+.12,M['conc'])
    for x,y,w,d in((82.,40.,8.,9.),(80.5,29.,6.,5.)): k.b(x-w/2,x+w/2,y-d/2,y+d/2,zr,zr+3.6,M['an_wmet']); k.b(x-w/2-.15,x+w/2+.15,y-d/2-.15,y+d/2+.15,zr+3.6,zr+3.8,M['an_mull'])
    R_=[(.9,86.),(.9,5.4),(5.4,.9),(NL-.6,.9),tuple(N_.p(21.5,1.))]                          # 안전 난간
    for (x0,y0),(x1,y1) in zip(R_,R_[1:]):
        n=max(1,int(math.dist((x0,y0),(x1,y1))/2)); [k.rod((x0+(x1-x0)*i/n,y0+(y1-y0)*i/n,34.8),(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n,35.75),.02,M['an_steel'],6) for i in range(n+1)]; [k.rod((x0,y0,z),(x1,y1,z),.018,M['an_steel'],6) for z in(35.3,35.75)]
    put(k.mesh('rmisc'),Matrix(),8,'roof',.6)
    # 옥상정원 난간 유리
    k=K(B0); P=[N_.p(24,3.6),N_.p(73.,3.9),W1.p(27.,8.6),W1.p(54.,6.2)]
    for a,b in zip(P,P[1:]): k.q((*a,34.45),(*b,34.45),(*b,35.3),(*a,35.3),'an_rail'); k.q((*b,34.45),(*a,34.45),(*a,35.3),(*b,35.3),'an_rail'); k.rod((*a,35.32),(*b,35.32),.025,M['an_sus'],8)
    put(k.mesh('rrail'),Matrix(),8,'rail',.7)
    return se,nw,pts,g2
def strip(P,w):
    """꺾은선을 폭 w 띠 다각형으로"""
    P=np.array(P,float); t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.stack([-t[:,1],t[:,0]],-1); return [tuple(p) for p in P-n*w]+[tuple(p) for p in (P+n*w)[::-1]]
def accents(q):
    """밤 풍경(창작): 밝은 띠를 스치는 선조명, 저층 처마 선, 곡선 벽을 따라가는 빛"""
    n=lambda s:tuple(N_.p(s))
    k=K(B0); k.sweep([(0,24.9),(0,CH),(CH,0),(NL,0),n(22.3)],[(.86,26.83),(.86,26.87)],'an_led',-.80); k.sweep([(0,93.2),(0,CH),(CH,0),(NL,0),n(22.3)],[(.70,33.64),(.70,33.68)],'an_led',-.62); put(k.mesh('led'),Matrix(),8,'light',.3,'city')
    cv=smooth(CURVE); k=K()
    for (y0,z0),(y1,z1) in zip(cv,cv[1:]): k.q((-y0,.86,z0+.03),(-y0,.92,z0+.03),(-y1,.92,z1+.03),(-y1,.86,z1+.03),'an_led')
    k.b(-85.9,-37.5,.86,.92,9.03,9.06,M['an_led']); put(k.mesh('ledS'),S.mx(),4,'light',.3,'city')
def washers():
    """밤 벽 조명(창작): 기둥 발치에서 위로, 밝은 띠 아래에서 아래로 스쳐 한 줄기로 이어진다. 남쪽 루버는 유리와 날개 사이에서 층마다 은은하게 비춘다"""
    def sp(F,s,z,y,tz,ty,e,a,b=1.):
        l=bpy.data.lights.new('wash','SPOT'); l.energy=e; l.spot_size=a; l.spot_blend=b; l.shadow_soft_size=.30; l.color=(1,.76,.50); o=bpy.data.objects.new('wash',l); bpy.context.scene.collection.objects.link(o); o['lg']='city'
        d=Vector((0,ty-y,tz-z)).normalized(); o.matrix_world=F.mx(s,z,y)@d.to_track_quat('-Z','Y').to_matrix().to_4x4()
    def col(F,s,k=1.,top=24.35):                                                          # 보도에 묻은 등 셋(아래·가운데·위)과 밝은 띠 밑의 내려 비추는 등이 이어진다
        sp(F,s,.30,-2.2,3.6,-.5,560*k,.80); sp(F,s,.30,-2.2,8.2,-.52,3600*k,.27); sp(F,s,.30,-2.2,16.5,-.52,23000*k,.150); sp(F,s,top,-1.02,top-10,-.5,3300*k,.25)
    for s in Ecol: col(E,s)
    col(S,-13.225); col(S,-5.2,.8); sp(C,.0,.30,-3.4,14.,-.52,9500,.17); sp(C,6.65,.30,-3.4,14.,-.5,8000,.17); sp(S,-23.2,.35,-2.4,13.,-.6,16000,.40); sp(S,-89.6,8.9,-2.4,24.,-.6,9000,.36)
    cv=smooth(CURVE); cz=np.array([p[1] for p in cv])[::-1]; cy=np.array([p[0] for p in cv])[::-1]
    for z in(9.35,13.7,17.7,21.7,25.7,29.7,33.3):                                         # 층마다 유리 앞 바닥 끝에 숨긴 긴 등: 층간 판을 비춰 날개가 실루엣으로 뜬다
        a=float(np.interp(z,cz,cy)) if z<26.7 else 22.3; a+=.6; w=85.8-a; l=bpy.data.lights.new('fin','AREA'); l.shape='RECTANGLE'; l.size=w; l.size_y=.10; l.energy=11.*w; l.color=(1,.79,.55); o=bpy.data.objects.new('fin',l); bpy.context.scene.collection.objects.link(o); o['lg']='city'; o.visible_camera=False; o.visible_glossy=False
        d=Vector((0,.62,-.78 if z>10 else .78)); o.matrix_world=S.mx(-(a+w/2),z+(.02 if z>10 else 0),1.12)@d.to_track_quat('-Z','Y').to_matrix().to_4x4()
def build(clear=True,filled=False):
    """clear: 5층 남쪽 끝과 동쪽 앞 36 m 를 맑은 유리로. filled: 5층에 내부 장면이 들어온다(방 모형을 두지 않음)"""
    mat('an_led','#ffcf96',.5,emit=9.); q=Q(); midrise(clear); bands(); louvers(); podium(q); south(q); northwest(q); interiors(q,clear,filled); slabs(); court(q); g=roof(q); accents(q); washers()
    o=q.build('K_rooms','city'); o['b']='K'; o['f']=4; o['k']='room'; o['u']=.5; print('타워 부품',len(bpy.data.collections['T_K'].objects),flush=True); return g
