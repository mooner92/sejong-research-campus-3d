"""C동(경제정책동) 외부. 연두색 상자가 달린 동
치수는 사진 네 장(jl_05, kei_00, aer_02, jl_04)의 카메라 위치를 지도 외곽선으로 역산해 잰 값이다(층고 4.0 m 환산).
면 이름(밖에서 볼 때 s 는 왼쪽에서 오른쪽):
  W1,W2  남서쪽 긴 면(어린이집·운동장 쪽). 안으로 꺾임. 한 칸 2.84 m, 아래로 갈수록 앞으로 나오는 흰 패널 기둥, 3~6층(0부터) 큰 유리 상자
  G1,G2  북동쪽 긴 면(마당·D동 쪽). 한 칸 2.87 m, 앞으로 나온 층간 띠, 액자 창, 작은 유리 상자. G2 의 광장 쪽 21.7 m 는 평평한 유리 + 연두 상자
  PE     광장 쪽 끝면. 유리 9.3 m + 민무늬 은색 벽      PN,PS   끝면 옆의 돌출 벽과 가로 홈 벽(어두운 세로 띠창)
  annex  남서쪽 마당의 한 층짜리 별동(잔디 지붕)
  RL,RR  도로 쪽 끝의 두 날개(층마다 겹친 은색 패널)    RC     그 사이의 유리와 보, 위쪽 옥외 데크
외곽선은 지도 그대로이고, W1 의 북서쪽 끝 5 m 만 외벽을 2.6 m 앞으로 내어 긴 면을 한 평면으로 잇는다(실제 모습)."""
import facade as K, signs as SG
from facade import *
import exterior as X
B='C'; NF=12; Z=lambda f:f*4.
ROWW=[(.40,.98,'f'),(.98,1.40,'o'),(1.40,3.36,'v'),(3.36,3.99,'s')]          # 창 가로선(긴 면)
ROWB=[(.38,1.02,'f'),(1.02,1.56,'o'),(1.56,3.0,'v'),(3.0,3.98,'s')]            # 큰 유리 상자
ROWL=[(.0,.80,'s'),(.80,1.60,'v'),(1.60,2.40,'v'),(2.40,3.20,'v'),(3.20,4.0,'s')]
ZW=[.42,1.40,3.36,3.98]; ZL=[.11,1.37,2.68,3.99]
def cmats():
    K.mats()
    metal('kc_alu','#b6b9b8',.42,.45,jit=.035,tilt=.010,streak=.05); metal('kc_band','#85898a',.38,.55,jit=.03,streak=.10); metal('kc_band2','#66625f',.38,.5,jit=.04,streak=.10)
    metal('kc_frame','#bcb8b0',.44,.3,jit=.03,tilt=.008,streak=.22); metal('kc_green','#a2af8f',.38,.3,jit=.025,tilt=.010,streak=.10); metal('kc_sign','#b4532f',.4,.2,streak=0)
    metal('kc_grn','#1f7a55',.7,0.,jit=.05,streak=0); metal('kc_ter','#c08a68',.7,0.,jit=.08,streak=.1); metal('kc_duct','#c3c8cc',.26,.95,jit=.05,tilt=.012,streak=.04); metal('kc_wsteel','#d4d5d2',.4,.2,streak=.08)
    if 'kc_pv' not in M:
        m=mat('kc_pv','#0b0d16',.36,.0,spec=.10); N,p=nt(m); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); ln=lambda a,k,w:N.math('GREATER_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',N.math('MULTIPLY',a,k)),.5)),.5-w)
        g=N.math('MAXIMUM',ln(q.outputs[0],1.,.012),ln(q.outputs[1],1.,.012)); N.t.links.new(N.mix(g,N.mix(K._hash(N)[0],hexc('#0b0d17'),hexc('#141726')),hexc('#3a4048')),p.inputs['Base Color'])
# ---------------------------------------------------------------- 부품
def qn(k,p,m,n):
    """법선이 n 쪽을 보게 놓는 사각면"""
    a,b,c=map(Vector,p[:3]); p=p if (b-a).cross(c-b).dot(Vector(n))>0 else p[::-1]; k.add(p,[(0,1,2,3)],m)
def lap(w,zs,yt,yb,mat='kc_alu',cols=1,back=-.14):
    """층마다 겹친 쟁반 모양 금속판: 위는 벽에 붙고 아래는 앞으로 나온다. 밑면이 그늘을 만든다"""
    def fn(k):
        z0,z1=zs[0],zs[-1]; H=z1-z0; a=math.atan2(yb-yt,H); c=1/math.cos(a); k.at(Matrix.Translation((0,yb,z0))@Matrix.Rotation(a,4,'X')); g=.006; k.pane(-w/2+.01,w/2-.01,.01,H*c-.01,-.012,'k_seal')
        for i in range(cols):
            for j in range(len(zs)-1): k.cas(-w/2+w*i/cols+g*(i>0),-w/2+w*(i+1)/cols-g*(i<cols-1),(zs[j]-z0)*c+g*(j>0),(zs[j+1]-z0)*c-g*(j<len(zs)-2),0,mat,.03)
        k.at(); k.ext([(back,z0+.002),(yb-.02,z0+.002),(yt-.02,z1-.002),(back,z1-.002)],-w/2+.003,w/2-.003,mat)
    return cached(('c_lap',round(w,3),tuple(zs),yt,yb,mat,cols,back),fn)
def lapcorner(w,zs,yt,yb,xt,xb,sg=1,mat='kc_alu',back=-.14):
    """모퉁이를 감싸는 겹친 판. sg=1 이면 변의 시작(로컬 +x 쪽이 모퉁이 밖), -1 이면 끝. xt,xb: 옆면이 모퉁이 밖으로 나온 거리(위,아래)"""
    def fn(k):
        z0,z1=zs[0],zs[-1]; t=lambda z:(z-z0)/(z1-z0); Y=lambda z:yb+(yt-yb)*t(z); XX=lambda z:sg*(xb+(xt-xb)*t(z)); xi=-sg*w; g=.006; e=.005
        for j in range(len(zs)-1):
            a,b=zs[j]+g*(j>0),zs[j+1]-g*(j<len(zs)-2)
            qn(k,[(xi,Y(a),a),(XX(a)-sg*e,Y(a),a),(XX(b)-sg*e,Y(b),b),(xi,Y(b),b)],mat,(0,1,0)); qn(k,[(XX(a),Y(a)-e,a),(XX(a),back,a),(XX(b),back,b),(XX(b),Y(b)-e,b)],mat,(sg,0,0)); qn(k,[(XX(a)-sg*e,Y(a),a),(XX(a),Y(a)-e,a),(XX(b),Y(b)-e,b),(XX(b)-sg*e,Y(b),b)],mat,(sg,1,0))
        s=.014; qn(k,[(xi,Y(z0)-s,z0),(XX(z0)-sg*s,Y(z0)-s,z0),(XX(z1)-sg*s,Y(z1)-s,z1),(xi,Y(z1)-s,z1)],'k_seal',(0,1,0)); qn(k,[(XX(z0)-sg*s,Y(z0)-s,z0),(XX(z0)-sg*s,back,z0),(XX(z1)-sg*s,back,z1),(XX(z1)-sg*s,Y(z1)-s,z1)],'k_seal',(sg,0,0))
        for z,n in((z0,-1),(z1,1)): qn(k,[(xi,back,z),(XX(z),back,z),(XX(z),Y(z),z),(xi,Y(z),z)],mat,(0,0,n))
        qn(k,[(xi,back,z0),(xi,Y(z0),z0),(xi,Y(z1),z1),(xi,back,z1)],mat,(-sg,0,0))
    return cached(('c_lapc',round(w,3),tuple(zs),yt,yb,xt,xb,sg,mat),fn)
def fill(sg): return cached(('c_fill',sg),lambda k:k.cb(min(-sg*.92,sg*.012),max(-sg*.92,sg*.012),-.15,.062,-.03,.43,'kc_band',.004),origin='')
def bar(L,h,y0,y1,mat='kc_frame',t0=0.,t1=0.,j=.012): c=.006; return cached(('c_bar',round(L,3),round(h,3),round(y0,3),round(y1,3),mat,round(t0,3),round(t1,3)),lambda k:k.ext([(y0,0),(y1-.10,0),(y1-.10,.012),(y1-.085,.012),(y1-.085,0),(y1-c,0),(y1,c),(y1,h-c),(y1-c,h),(y0,h)],-L/2+j/2*(not t0),L/2-j/2*(not t1),mat,t0,t1))
def bars(E,f,z,s0,s1,h,y0,y1,mat='kc_frame',seg=1.42,k='panel'): return K.put_run(E,f,z,s0,s1,lambda L,a,c:bar(L,h,y0,y1,mat,a,c),k,seg)
def flat(E,f,s0,s1,zs,cols=None,mat='kc_alu',y=0.,z=None):
    """평평한 금속 패널 벽. 판 폭 약 1.3 m"""
    n=cols or max(1,round((s1-s0)/1.33)); w=(s1-s0)/n
    for i in range(n): c=s0+w*(i+.5); q=round(w,2); put(K.panels(q,1,zs,mat),E.mx(c,Z(f) if z is None else z,y,w/q),B,f,'panel',E.u(c))
def lapwall(E,f,s0,s1,yt=.02,yb=.13,mat='kc_alu',zs=ZL):
    n=max(1,round((s1-s0)/1.22)); w=(s1-s0)/n
    for i in range(n): c=s0+w*(i+.5); q=round(w,2); put(lap(q,zs,yt,yb,mat),E.mx(c,Z(f),0,w/q),B,f,'panel',E.u(c))
    K.put_run(E,f,Z(f)-.02,s0,s1,lambda L,a,c:cached(('c_flash',round(L,3)),lambda k:k.ext([(-.14,0),(.0,0),(.0,.02),(-.02,.03),(-.02,.14),(-.14,.14)],-L/2,L/2,'k_flash')),'panel',4.8)
def lit(segs,c): return K._litat(segs,c) or (0,.5)
def cwrun(E,f,s0,s1,segs=(),per=.945,rows=ROWB,clear=None,vcap=(.05,.05,'k_mull'),hcap=(.04,.045,'k_mull'),yg=-.08,y=0.,z=None,band=None,opens=.07,blinds=.5,seed=0,k='bay',nv=10,glass='k_glass'):
    """유리면: 세 장이 한 물체. band=(높이,돌출,재질,아래 오프셋)"""
    z=Z(f) if z is None else z; n=max(1,round((s1-s0)/per)); w=(s1-s0)/n; r=random.Random(f'C{f}{E.i}{s0:.1f}{seed}'); j=0
    if band: K.put_run(E,f,z+band[3],s0,s1,lambda L,a,c:K.band(L,band[0],band[1],band[2],a,c),'fin',2.84,y)
    while j<n:
        nc=min(3,n-j); c=s0+w*(j+nc/2); q=round(w*nc,2); g='k_clear' if clear and clear[0]<=c<=clear[1] else glass
        put(K.glazing(q,nc,rows,r.randrange(nv),g,yg=yg,vcap=vcap,hcap=hcap,blinds=blinds,opens=opens,ends='one' if j else 'full'),E.mx(c,z,y,w*nc/q),B,f,k,E.u(c),lit=lit(segs,c)); j+=nc
def win(E,f,a,b,n,segs,clear=None,deep=.12,rows=ROWW,r=random,opens=.09,cap='k_mull'):
    c=(a+b)/2; w=b-a; q=round(w,2); g='k_clear' if clear and clear[0]<=c<=clear[1] else 'k_glass'
    put(K.glazing(q,n,rows,r.randrange(12),g,yg=-.10,vcap=(.045,deep,cap),hcap=(.04,.045,'k_mull'),blinds=.5,opens=opens),E.mx(c,Z(f),0,w/q),B,f,'bay',E.u(c),lit=lit(segs,c))
def rooms(E,f,cuts,clear=None,y=0.,**a):
    o=[]
    for s0,s1 in cuts:
        for p,q in([(s0,s1)] if not clear else [(s0,min(s1,clear[0])),(max(s0,clear[1]),s1)]):
            if q-p>1.5: o+=K.rooms(E,f,p,q,y,**a)
    return o
def west(E,f,cs,P,a0,a1,segs,clear=None,skip=()):
    """흰 패널 기둥이 층마다 앞으로 나온 긴 면. cs 기둥 중심, [a0,a1] 유리 구간의 양끝. 맨 위층은 기둥이 두 배로 촘촘하다"""
    r=random.Random(f'w{f}{E.i}'); top=f==11; H=[(c,.80 if top else .62) for c in cs if a0<c<a1]
    if top: H+=[(c-P/2,.42) for c in list(cs)+[cs[-1]+P] if a0+.35<c-P/2<a1-.35]
    H=sorted(H); e=[a0]+[q for c,w in H for q in(c-w/2,c+w/2)]+[a1]; ok=lambda c:not any(a<c<b for a,b in skip)
    for c,w in H:
        if ok(c): put(lap(w,ZW,.14,.29),E.mx(c,Z(f)),B,f,'fin',E.u(c))
    for a,b in zip(e[::2],e[1::2]):
        if b-a>.3 and ok((a+b)/2): win(E,f,a,b,1 if b-a<1.3 else 2,segs,clear,r=r)
def east(E,f,cs,lo,hi,segs,part=None,skip=()):
    """층간 띠가 앞으로 나온 긴 면. 창 1.78, 패널은 벽과 같은 면"""
    r=random.Random(f'e{f}{E.i}'); W=[(c-.89,c+.89,2) for c in sorted(cs)]+([part] if part else []); W=sorted(W); e=[lo]+[q for w in W for q in w[:2]]+[hi]; ok=lambda c:not any(a<c<b for a,b in skip)
    for a,b,n in W:
        if ok((a+b)/2): win(E,f,a,b,n,segs,None,.07,r=r,opens=.10,cap='k_fin')
    for a,b in zip(e[::2],e[1::2]):
        if b-a>.06 and ok((a+b)/2): c=(a+b)/2; q=round(b-a,2); put(K.panels(q,2 if q>1.6 else 1,ZW,'kc_alu',y=.02),E.mx(c,Z(f),0,(b-a)/q),B,f,'panel',E.u(c))
def isect(a,da,b,db): t=np.linalg.solve(np.array([da,-db]).T,b-a); return a+da*t[0]
def chain(P,u0,u1,i):
    """열린 꺾은선 → 연귀 값을 가진 Edge 들"""
    D=[(b-a)/np.linalg.norm(b-a) for a,b in zip(P,P[1:])]; T=[0]+[math.tan(math.atan2(a[0]*c[1]-a[1]*c[0],float(a@c))/2) for a,c in zip(D,D[1:])]+[0]; n=len(D)
    return [Edge(P[j],P[j+1],B,u0+(u1-u0)*j/n,u0+(u1-u0)*(j+1)/n,T[j],T[j+1],i+j) for j in range(n)]
def pilotis(E,s0,s1,d,n,ends=True,door=None,w=.62,i0=0.,i1=0.):
    """1층: 유리벽을 d 만큼 물리고 앞에 기둥, 위에 처마와 띠. i0,i1: 물린 유리벽만 양끝에서 더 짧게(모퉁이가 트인 곳)"""
    I=E.sub(s0+i0,s1-i1,-d); I.c0=I.c1=False; I.t0=I.t1=0; L=s1-s0
    if door is None: q=.0 if not i0 else 1.8; q and K.edge_run(I,0,'lobby',0,q,bandon=False,rooms_=False); K.edge_run(I,0,'lobby',q,I.L-(1.8 if i1 else 0),bandon=False,depth=4.); i1 and K.edge_run(I,0,'lobby',I.L-1.8,I.L,bandon=False,rooms_=False)
    else:
        K.edge_run(I,0,'lobby',0,door-1.8,bandon=False,depth=4.); K.edge_run(I,0,'lobby',door+1.8,L,bandon=False,depth=4.); put(K.door(3.6),I.mx(door,0),B,0,'bay',I.u(door)); put(K.room('corr',3.2,1),I.mx(door,0,0,3.6/3.2),B,0,'room',I.u(door),lit=(1.1,.4))
    K.put_soffit(E,s0,s1,-d,-.05,3.52,0,lamps=1); K.put_run(E,0,3.52,s0,s1,lambda L,a,c:K.flatband(L,.46,'kc_alu',a,c),'panel',1.43)
    for i in range(n): x=s0+(L*(i+.5)/n if not ends else .45+(L-.9)*i/max(1,n-1)); put(K.column(w,3.52,mat='kc_alu'),E.mx(x,0,-.45),B,0,'col',E.u(x))
def letterC(r=.62,t=.17,d=.07):
    def fn(k):
        n=40; A=[math.radians(42+276*i/n) for i in range(n+1)]
        for a,b in zip(A,A[1:]):
            q=lambda u,s,y:(-s*math.cos(u)*.92,y,s*math.sin(u)); f=[q(a,r,d),q(b,r,d),q(b,r-t,d),q(a,r-t,d)]; qn(k,f,'kc_sign',(0,1,0))
            for s,sg in((r,1),(r-t,-1)): m=(a+b)/2; qn(k,[q(a,s,0),q(b,s,0),q(b,s,d),q(a,s,d)],'kc_sign',(-math.cos(m)*sg,0,math.sin(m)*sg))
        for u in(A[0],A[-1]): qn(k,[(-s*math.cos(u)*.92,y,s*math.sin(u)) for s,y in((r,0),(r-t,0),(r-t,d),(r,d))],'kc_sign',(-1,0,0))
    return cached(('c_let',r,t),fn,origin='')
# ---------------------------------------------------------------- 옥상 부품
def duct(pts,w=.9,h=.6,mat='kc_duct'):
    """각진 덕트: 이음 플랜지가 있는 관. pts 는 중심선(로컬)"""
    def fn(k):
        P=[Vector(p) for p in pts]
        for i,(a,b) in enumerate(zip(P,P[1:])):
            v=b-a; L=v.length; d=v/L; vert=abs(d.z)>.9; s=(Vector((0,0,1)).cross(d).normalized() if not vert else Vector((1,0,0))); u=d.cross(s); F=Matrix.Translation(a)@Matrix((s,d,u)).transposed().to_4x4(); k.at(F); e=w/2 if 0<i else 0; g=w/2 if i<len(P)-2 else 0
            k.cb(-w/2,w/2,-e,L+g,-h/2,h/2,mat,.012); n=max(1,int(L/1.25)); [k.ring(-w/2-.03,w/2+.03,-h/2-.03,h/2+.03,.035,L*(j+.5)/n-.018,L*(j+.5)/n+.018,'k_galv') for j in range(n)]
        k.at()
    return cached(('c_duct',tuple(tuple(round(q,2) for q in p) for p in pts),w,h),fn,origin='')
def ahu(w=5.2,d=2.4,h=2.3):
    """공조기: 점검문이 나뉜 상자, 흡입 루버, 받침"""
    def fn(k):
        k.cb(-w/2,w/2,-d/2,d/2,.18,h,'k_galv',.015); [k.cb(x-.06,x+.06,-d/2-.05,d/2+.05,0,.18,'k_steel',.004) for x in np.linspace(-w/2+.3,w/2-.3,4)]; n=5
        for sg in(1,-1):
            k.at(Matrix.Rotation(0 if sg>0 else math.pi,4,'Z'))
            for i in range(n):
                a,b=-w/2+w*i/n+.02,-w/2+w*(i+1)/n-.02
                if i==n-1: [k.cb(a+.03,b-.03,d/2,d/2+.03,.35+j*.11,.39+j*.11,'k_steel',.004) for j in range(15)]; k.pane(a+.03,b-.03,.32,h-.15,d/2+.004,'k_dark')
                else: k.cas(a,b,.24,h-.06,d/2+.02,'kc_wsteel',.02); k.cb(b-.09,b-.06,d/2+.02,d/2+.05,1.0,1.15,'k_dark',.003)
        k.at()
    return cached(('c_ahu',w,d,h),fn,origin='')
def umbrella():
    def fn(k):
        k.cyl((0,0,0),.3,.08,M['k_conc'],16); k.cyl((0,0,0),.022,2.5,M['k_sus'],8); n=8; R=1.35
        for i in range(n):
            a,b=2*math.pi*i/n,2*math.pi*(i+1)/n; p=lambda q,r,z:(r*math.cos(q),r*math.sin(q),z); k.add([p(a,R,2.05),p(b,R,2.05),(0,0,2.52)],[(0,1,2),(2,1,0)],'kc_grn'); k.add([p(a,R,2.05),p(b,R,2.05),p(b,R,1.9),p(a,R,1.9)],[(0,1,2,3),(3,2,1,0)],'kc_grn')
    return cached(('c_umb',),fn,origin='')
def tent(w=5.6,d=2.6,h=2.5):
    def fn(k):
        for x in(-w/2,0,w/2): [k.cyl((x,y,0),.035,h,M['kc_wsteel'],8) for y in(-d/2,d/2)]
        n=10; F=lambda i:(-d/2-.2+(d+.4)*i/n,h+.55*math.sin(math.pi*i/n))
        for i in range(n): (y0,z0),(y1,z1)=F(i),F(i+1); k.add([(-w/2-.2,y0,z0),(w/2+.2,y0,z0),(w/2+.2,y1,z1),(-w/2-.2,y1,z1)],[(0,1,2,3),(3,2,1,0)],'k_white')
    return cached(('c_tent',w,d),fn,True,'')
def deck(w,d,mat='k_deck',p=.145):
    if mat!='k_deck': return K.floor_tiles(w,d,mat,.6)
    return cached(('c_deck',round(w,1),round(d,1)),lambda k:[k.cb(-w/2,w/2,-d/2+i*p,-d/2+i*p+p-.008,0,.03,'k_deck',.003) for i in range(int(d/p))],origin='')
def sedum(w,d): return cached(('c_sed',round(w,1),round(d,1)),lambda k:(k.cb(-w/2,w/2,-d/2,d/2,0,.10,'k_galv',.006),k.b(-w/2+.03,w/2-.03,-d/2+.03,d/2-.03,.08,.15,'k_sedum')),origin='')
def screen(E,z,H=5.1,f=NF,seg=3.4,pitch=.19):
    """설비 마당의 가로 루버 가림막: 각관 날개, 기둥, 윗보 두 줄, 두 칸마다 뒤쪽 버팀대"""
    n=max(1,round(E.L/seg)); w=E.L/n
    def fn(k,q=round(w,2)):
        for x in(-q/2,q/2-.0): k.cb(x-.05,x+.05,-.20,-.06,0,H,'k_steel',.005)
        for a in(.12,H-.42,H-.06): k.cb(-q/2,q/2,-.17,-.07,a-.05,a+.05,'k_steel',.005)
        for i in range(int((H-.55)/pitch)): a=.26+i*pitch; k.b(-q/2,q/2,-.06,-.015,a,a+.095,'k_steel')
    br=cached(('c_brc',H),lambda k:(k.rod((0,-.18,H-.5),(0,-2.3,.05),.055,M['k_steel'],8),k.rod((0,-.18,H*.45),(0,-1.35,1.95),.035,M['k_steel'],6),k.cb(-.12,.12,-2.45,-2.15,0,.05,'k_galv',.004)),origin='')
    for i in range(n):
        put(cached(('c_scr',round(w,2),H,pitch),fn),E.mx(w*(i+.5),z,0,w/round(w,2)),B,f,'roof',E.u(w*(i+.5)))
        if i%2: put(br,E.mx(w*i,z),B,f,'roof',E.u(w*i))
# ---------------------------------------------------------------- 건물
def outline():
    """지도 외곽선(0,1 번 다음의 5 m 홈을 메운 외벽선)과, 옥상 데크 때문에 도로 쪽 홈이 깊어진 위층 외벽선"""
    P=[np.array(p,float) for p in X.footprints()[B]]; e4=(P[5]-P[4])/np.linalg.norm(P[5]-P[4]); e1=(P[2]-P[1])/np.linalg.norm(P[2]-P[1]); Q=isect(P[1],e1,P[4],e4)
    F=[P[0],P[1],Q,*P[5:14]]; E=K.edges(F,B); n=E[6].n; U_=list(F); U_[6]=F[6]-E[5].d*(-1)*5.4*0+(-n)*5.4; U_[7]=F[7]+(-n)*5.4; return P,F,U_
AX=[(109.3,-22.5),(116.,-35.),(141.5,-35.),(141.5,-21.),(110.9,-21.)]                       # 남서쪽 별동의 자리(s,t)
def annex():
    """C동 남서쪽의 한 층짜리 별동: 어두운 유리와 가로 루버 위로 흰 패널 난간벽이 한 자 남짓 내밀고, 지붕은 잔디와 나무 데크. 높이(5.8 m)는 드론 사진에서 옆 건물 층고와 견주어 어림한 값이다"""
    import land as L; L.plantmats(); 'l_lawn' in M or L.hardmats()
    ZG,ZP_=4.15,5.8; b=B; ov=.55; P=[st(*q) for q in AX]; E=K.edges(P,B)
    k=Kit(); c=np.mean(P,0); ins=lambda d:[tuple(isect(E[i-1].p(0,-d),E[i-1].d,E[i].p(0,-d),E[i].d)) for i in range(len(E))]
    k.prism(ins(.02),ZG+.0,ZG+.30,M['k_dark']); k.prism(ins(.25),ZP_-.95,ZP_-.62,M['l_lawn']); put(k.mesh('c_axroof',origin=''),Matrix(),b,0,'roof',.6)
    k=Kit(); k.prism(ins(.45),-.3,.02,M['k_conc']); put(k.mesh('c_axslab',origin=''),Matrix(),b,0,'slab',.6)
    for e in E:
        K.edge_run(e,0,'lobby',s0=.9*abs(e.t0),s1=e.L-.9*abs(e.t1),y=-.35,z=.02,top=ZG-.02,rooms_=True,bandon=False,depth=4.,kinds=('lounge','pantry','corr'),lit=(.8,.4)); n=max(1,round(e.L/3.4)); w=e.L/n
        def lv(k,q=round(w,2)):                                                  # 가로 루버: 유리 앞의 얇은 날개와 세로대
            for x in(-q/2+.03,0.): k.cb(x-.03,x+.03,-.16,-.04,.05,ZG,'kc_band2',.004)
            for i in range(13): a=.30+i*.30; k.cb(-q/2,q/2,-.03,.13,a,a+.035,'kc_band2',.003)
        for i in range(n): put(cached(('c_axlv',round(w,2)),lv,origin=''),e.mx(w*(i+.5),0,0,w/round(w,2)),b,0,'fin',e.u(w*(i+.5)))
        K.put_run(e,0,0,0,e.L,lambda L,a,c:cached(('c_axb',round(L,2),round(a,2),round(c,2)),lambda k:k.ext([(-.30,-.2),(.10,-.2),(.10,.24),(.06,.28),(-.30,.28)],-L/2+.003,L/2-.003,'k_conc',a,c)),'panel',3.2)
        K.put_run(e,0,0,0,e.L,lambda L,a,c:cached(('c_axf',round(L,3),round(a,3),round(c,3)),lambda k:(k.ext([(-.30,ZG),(ov-.03,ZG),(ov-.03,ZP_-.04),(-.30,ZP_-.04)],-L/2+.002,L/2-.002,'k_seal',a,c),k.ext([(-.32,ZP_-.05),(ov+.03,ZP_-.05),(ov+.03,ZP_+.02),(-.32,ZP_+.05)],-L/2+.003,L/2-.003,'k_alu2',a,c),k.ext([(-.02,ZG-.05),(ov,ZG-.05),(ov,ZG+.10),(-.02,ZG+.10)],-L/2+.003,L/2-.003,'k_alu2',a,c))),'roof',2.6)
        t0,t1=ov*e.t0,ov*e.t1; m=max(1,round((e.L+t0+t1)/2.6)); w=(e.L+t0+t1)/m
        for i in range(m): c_=w*(i+.5)-t0; put(K.panels(round(w,2),2,[ZG+.11,(ZG+ZP_)/2,ZP_-.06],'k_alu2'),e.mx(c_,0,ov,w/round(w,2)),b,0,'panel',e.u(min(max(c_,0),e.L)))
    T=lambda s,t,q,rot=0.:Matrix.Translation((*st(s,t),q))@Matrix.Rotation(ANG+rot,4,'Z'); z=ZP_-.62
    roof=[to_st(*p) for p in ins(.4)]
    for i in range(11):                                                          # 지붕 잔디
        for j in range(4):
            for q in((0,0,3.),) if all(bool(L.pip(108.7+i*3+a*2.9,-34.2+j*3.2+c*2.9,roof)) for a in(0,1) for c in(0,1)) else [(a,c,1.5) for a in(0,1.5) for c in(0,1.5)]:
                s,t=108.7+i*3+q[0]+q[2]/2,-34.2+j*3.2+q[1]+q[2]/2
                if bool(L.pip(s,t,roof)) and float(L.pdist(s,t,roof))>q[2]*.45: put(L.plant('turf',(i+j)%3,q[2]),T(s,t,z+.0,0.)@Matrix.Diagonal((1.02,1.08,1.,1.)),b,0,'land',.6)
    put(deck(12.,4.2),T(127.,-25.6,z+.01),b,0,'roof',.6); put(deck(4.4,6.4),T(135.8,-29.6,z+.01),b,0,'roof',.6); fur=K.furniture(); [put(fur[(1,2,0)[i%3]],T(123.+i*2.6,-25.4,z+.05,.5*i),b,0,'rail',.6) for i in range(4)]
    for s,t in((114.2,-24.),(139.4,-23.2),(131.,-33.4)): put(K.vent(),T(s,t,z),b,0,'roof',.5)
    put(K.door(3.2,2.4,H=ZG-.1),E[2].mx(7.,.02,.16),b,0,'bay',.6)
def build(open_floors=()):
    cmats(); annex(); P0,F,FU=outline(); E=K.edges(F,B); EU=K.edges(FU,B); PN,PS,W1,W2,RL,RCa,RC,RCb,RR,G1,G2,PE=E; r=random.Random(5); OPEN=set(open_floors)
    W1.c0=False; RL.c0=False; RR.c0=RR.c1=False; G1.c0=False; PN.c0=PS.c0=False; PS.c1=W2.c1=False; RC.c0=RC.c1=False
    P2=2.843; C1=[3.46+P2*k for k in range(17)]; C2=[1.18+2.833*k for k in range(11)]; L1,L2=W1.L,W2.L
    CG2=[2.97+2.87*k for k in range(12)]; CG1=[31.94-2.93*k for k in range(11)]; DV=35.45; FX=36.1; LG=G2.L; SP=(LG-FX)/17
    n6=RC.n; simple=[F[0],F[2],F[3],F[4]-n6*3.6,F[9]-n6*3.6,F[10],F[11]]                       # 속통은 도로 쪽 데크 뒤로 물린다
    # 큰 유리 상자의 선(W1 → W2 → RL 을 감싼다)
    yb,yr=1.5,1.1; A=W1.p(9.1,yb); B_=isect(A,W1.d,W2.p(0,yb),W2.d); C_=isect(W2.p(0,yb),W2.d,RL.p(0,yr),RL.d); D_=RL.p(9.84,yr); BX=chain([A,B_,C_,D_],W1.u(9.1),RL.u(9.84),20); BX[0].c0=False; BX[1].c0=False; BX[2].c1=False
    for f in range(NF):
        z=Z(f); op=f in OPEN; cW=(0,5.15+18) if op else None; cG=(LG-18,LG) if op else None
        me=K.slab(FU if f>=9 else F,z,B,f)
        if not op: K.core(simple,B,f)
        # ---- 광장 쪽 끝: 돌출 벽(PN), 세로 띠창 + 가로 홈 벽(PS)
        flat(PN,f,0,PN.L,[0,1.333,2.667,4.],2); slotw=1.75
        put(K.glazing(1.65,2,[(0,1.,'v'),(1.,2.,'v'),(2.,3.,'v'),(3.,4.,'s')],f%4,'k_glassd',yg=-.62,vcap=(.045,.05,'k_mull'),hcap=(.04,.045,'k_mull'),blinds=0,opens=0),PS.mx(.05+slotw/2,z,0),B,f,'bay',PS.u(1),lit=(0,.5))
        for q in(0,1): e=K._side(PS,slotw if q else .05,-.7,.02,bool(q)); put(K.panels(.71,1,[0,1.333,2.667,4.],'kc_alu'),e.mx(e.L/2,z,0,e.L/.71),B,f,'panel',PS.u(1))
        put(K.room('corr',3.2,f%3),PS.mx(.05+slotw/2,z,-.6,1.7/3.2),B,f,'room',PS.u(1),lit=(r.choice([0,.5,.9]),.5)) if not op else None
        lapwall(PS,f,slotw,PS.L-.135)
        # ---- 광장 쪽 끝면(PE): 평평한 유리 0~9.3, 민무늬 벽
        g=9.3; sg=rooms(PE,f,[(0,g)],(0,99) if op else None); kw=dict(top=4. if f==11 else None,base=0. if f==0 else None); n=7; J=(1,3,5) if f%2 else (2,4,6)
        def flush(E_,s0,n_,w,J_,clear,segs_,skip=None):
            j=0
            while j<n_:
                nc=min(3,n_-j); c=s0+w*(j+nc/2); q=round(w*nc,2)
                if not(skip and skip[0]<c<skip[1]): put(K.flush(q,nc,tuple(i for i in range(nc) if j+nc-i in J_),r.randrange(12),'k_clear' if clear and clear[0]<=c<=clear[1] else 'k_glass',ends='one' if j else 'full',**kw),E_.mx(c,z,0,w*nc/q),B,f,'bay',E_.u(c),lit=lit(segs_,c))
                j+=nc
        if f: flush(PE,0,n,g/n,J,(0,99) if op else None,sg)
        else:
            flush(PE,0,3,1.15,(1,),None,sg); K.edge_run(PE,0,'lobby',7.05,g,bandon=False,rooms_=False); put(K.door(3.6),PE.mx(5.25,0),B,0,'bay',PE.u(5)); put(K.room('corr',3.2,2),PE.mx(5.25,0,0,3.6/3.2),B,0,'room',PE.u(5),lit=(1.1,.4)); K.canopy(PE,5.25,5.4,2.6,3.15)
        pw=(PE.L-g)/7; Zr=[0,1.333,2.667,4.]
        if op:                                                                         # 내부로 들어가는 층: 민무늬 벽 가운데 네 칸이 맑은 유리
            flat(PE,f,g,g+2*pw,Zr,2); flat(PE,f,PE.L-pw,PE.L,Zr,1); cwrun(PE,f,g+2*pw,PE.L-pw,rows=[(0,.36,'s'),(.36,3.42,'v'),(3.42,4.,'s')],clear=(0,99),per=pw,vcap=(.05,.06,'k_mull'),opens=0)
        else: flat(PE,f,g,PE.L,Zr,7)
        # ---- 북동쪽 긴 면(G2 의 광장 쪽): 평평한 유리와 흰 세로판
        J=(3,6,9,13,15) if f%2 else (2,5,7,9,11,14,16)
        # ---- 북동쪽 창 면
        full=f in(4,5); fr2=(10.6,18.25) if f in(10,11) else None; bx=(13.6,18.35) if f in(5,6) else None; wide=(27.95,DV) if f in(6,7,8) else None; fr1=(7.45,15.4) if f==9 else None
        if f==0:
            s2=rooms(G2,f,[(FX,LG)]); flush(G2,FX,17,SP,J,None,s2); pilotis(G2,0,DV,2.4,7,door=26.); pilotis(G1,0,G1.L,2.4,7,i0=2.6)
        else:
            g0=4.2 if full else 1.1; s1_=rooms(G1,f,[(g0,G1.L)] if not fr1 else [(g0,fr1[0]),(fr1[1],G1.L)]); s2=rooms(G2,f,[(0,LG)] if not(bx or fr2) else [(0,(bx or fr2)[0]),((bx or fr2)[1],LG)],cG); flush(G2,FX,17,SP,J,cG,s2)
            bd=lambda E_,a,b:K.put_run(E_,f,z-.02,a,b,lambda L,p,q:K.band(L,.42,.20,'kc_band2',p,q),'fin',2.87)
            sk=[q for q in(fr2,bx,wide) if q]; cutb=(fr2 if f==11 else None) or bx
            [bd(G2,a,b) for a,b in([(0,DV)] if not cutb else [(0,cutb[0]),(cutb[1],DV)])]; bd(G1,0,G1.L)
            if full: [cwrun(G2,f,a,b,s2,.957,ROWB,yg=-.07) for a,b in([(0,DV)] if not bx else [(0,bx[0]),(bx[1],DV)])]; cwrun(G1,f,0,G1.L,s1_,.957,ROWB,yg=-.07)
            else:
                east(G2,f,CG2,0,DV,s2,(.12,1.0,1),sk); east(G1,f,CG1,0,G1.L,s1_,(33.95,34.98,1),[fr1] if fr1 else [])
                if wide: cwrun(G2,f,wide[0],wide[1],s2,.94,ROWB,yg=-.07)
        if f<3: put(lapcorner(.10,ZL,.03,.03,.02,.13),W1.mx(0,z),B,f,'panel',W1.u(0))
        # ---- 두 면을 가르는 세로 기둥
        put(cached(('c_div',),lambda k:[(k.cas(-.29,.29,a+.006,b-.006,.30,'kc_alu',.03),k.b(-.27,.27,-.12,.285,a+.002,b-.002,'k_fin')) for a,b in((0,2.),(2.,4.))]),G2.mx((DV+FX)/2,z),B,f,'panel',G2.u(DV))
        # ---- 남서쪽 긴 면
        up=f>=7; bxf=3<=f<=6
        if up or bxf:
            a1=L1 if up else 9.12; s3=rooms(W1,f,[(.9,a1)],cW); K.put_run(W1,f,z-.02,.9,a1,lambda L,a,c:K.band(L,.42,.06,'kc_band',a,c),'fin',P2)
            put(fill(1),W1.mx(0,z),B,f,'fin',W1.u(0)); west(W1,f,C1,P2,1.0 if f==11 else 1.1,a1,s3,cW); put(lapcorner(1.0 if f==11 else 1.1,ZW,.14,.28,.02,.13),W1.mx(0,z),B,f,'fin',W1.u(0))
        if up:
            te=(3.83,10.12) if f==9 else None; s4=rooms(W2,f,[(0,L2)] if not te else [(0,te[0]),(te[1],L2)]); [K.put_run(W2,f,z-.02,a,b,lambda L,p,q:K.band(L,.42,.06,'kc_band',p,q),'fin',2.833) for a,b in([(0,L2)] if not te else [(0,te[0]),(te[1],L2)])]
            put(fill(-1),W2.mx(L2,z),B,f,'fin',W2.u(L2)); west(W2,f,C2,2.833,0,32.04,s4,None,[te] if te else []); put(lapcorner(L2-32.04,ZW,.14,.28,.02,.13,-1),W2.mx(L2,z),B,f,'fin',W2.u(L2))
        if bxf:                                                                        # 앞으로 나온 큰 유리 상자
            c5=(0,18) if op else None
            for i,e in enumerate(BX):
                s5=rooms(e,f,[(0,e.L)],c5 if i==0 else None) if i<2 else []
                cwrun(e,f,0,e.L,s5,.935,ROWB,clear=c5 if i==0 else None,vcap=(.05,.16,'k_mull'),yg=-.10,band=(.40,.24,'kc_band',-.02) if f>3 else None,seed=i)
                K.put_run(e,f,z,0,e.L,lambda L,a,c:cached(('c_fs',round(L,2),round(a,2),round(c,2)),lambda k:k.ext([(-1.75,0),(-.24,0),(-.24,.35),(-1.75,.35)],-L/2,L/2,'k_conc',a,c)),'slab',6.)
            put(cached(('c_cp',),lambda k:k.cb(-.09,.09,-.09,.09,.36,3.98,'k_mull',.004)),BX[1].mx(BX[1].L-.03,z,-.03),B,f,'fin',BX[1].u(BX[1].L)) ; lapwall(RL,f,9.86,10.4)
        if f in(1,2):
            K.put_run(W1,f,z-.02,0,L1,lambda L,a,c:K.band(L,.42,.10,'kc_band',a,c),'fin',P2); s3=rooms(W1,f,[(1.,L1)],cW); cwrun(W1,f,.09,48.45 if f==2 else L1,s3,1.42,[(.40,1.05,'f'),(1.05,1.70,'o'),(1.70,3.4,'v'),(3.4,3.98,'s')] if f==2 else ROWL[0:1]+[(.8,1.6,'f'),*ROWL[2:]],cW,yg=-.10,opens=.03)
            if f==2: win(W1,f,49.35,L1,1,s3,r=r); put(K.panels(.9,1,ZW,'kc_alu',y=.02),W1.mx(48.9,z),B,f,'panel',W1.u(48.9))
        if f in(0,1,2):
            if f: K.put_run(W2,f,z-.02,0,L2,lambda L,a,c:K.band(L,.42,.10,'kc_band',a,c),'fin',2.84)
            s4=rooms(W2,f,[(0,L2)]); cs=[1.49+2.84*k for k in range(11)]; H=[(c-.48,c+.48) for c in cs]+[(31.77,L2)]; e=[0]+[q for h in H for q in h]
            for a,b in H: c=(a+b)/2; q=round(b-a,2); put(K.panels(q,1,ZW if f else [0,1.4,3.36,3.98],'kc_alu',y=.02),W2.mx(c,z,0,(b-a)/q),B,f,'panel',W2.u(c))
            for a,b in zip(e[::2],e[1::2]): win(W2,f,a,b,1 if b-a<1.3 else 2,s4,r=r,deep=.06)
            if f==0:
                s3=rooms(W1,f,[(1.,L1)]); cwrun(W1,f,.09,L1,s3,1.42,[(.02,.8,'f'),(.8,1.6,'v'),(1.6,2.4,'v'),(2.4,3.2,'v'),(3.2,3.98,'s')],yg=-.10,opens=0); K.put_run(W2,0,0,0,L2,lambda L,a,c:cached(('c_base',round(L,2)),lambda k:k.ext([(-.1,-.1),(.06,-.1),(.06,.40),(.05,.42),(-.1,.42)],-L/2+.004,L/2-.004,'k_gran',a,c)),'panel',2.4)
        # ---- 도로 쪽 끝: 왼쪽 날개
        zs=[0,1.333,2.667,4.]
        if f==0: flat(RL,0,0,10.4,[0,1.2,2.4,3.6]); flat(RL,0,10.4,RL.L,[0,1.2,2.4,3.6],2); pilotis(RR,0,RR.L,2.6,3,i1=2.4); put(cached(('c_ecap',),lambda k:k.cb(-.10,.10,-.32,.03,0,3.53,'kc_alu',.005)),RR.mx(.06,0),B,0,'panel',RR.u(0)); e=K._side(RR,.17,-2.6,-.1); put(K.panels(2.5,2,[0,1.2,2.4,3.5],'kc_alu'),e.mx(1.25,0),B,0,'panel',RR.u(0)); put(K.column(.30,3.5,mat='kc_alu'),RR.mx(RR.L-2.5,0,-2.62),B,0,'col',RR.u(9))
        else:
            if not bxf: lapwall(RL,f,.135 if up else 0,10.4)
            flat(RL,f,11.86,RL.L,zs,1); flat(RR,f,0,1.06,zs,1)
            if full: lapwall(RR,f,2.64,5.6); RR.c1=True; s6=rooms(RR,f,[(5.6,RR.L)],depth=3.4); RR.c1=False; K.put_run(RR,f,z-.02,5.6,RR.L,lambda L,a,c:K.band(L,.42,.20,'kc_band2',a,c),'fin',2.87); cwrun(RR,f,5.6,RR.L,s6,.98,ROWB,yg=-.07)
            else: lapwall(RR,f,2.64,RR.L)
            for e,a,b in((RL,10.4,11.86),(RR,1.06,2.64)):                              # 세로 띠창
                c=(a+b)/2; w=b-a-.06; put(K.glazing(round(w,2),2,[(0,.42,'s'),(.42,1.5,'v'),(1.5,2.9,'v'),(2.9,4.,'s')],f%4,'k_glass',yg=-.55,vcap=(.045,.05,'k_mull'),hcap=(.04,.045,'k_mull'),blinds=0,opens=0),e.mx(c,z),B,f,'bay',e.u(c),lit=(0,.5)); put(K.room('corr',3.2,(f+1)%3),e.mx(c,z,-.5,w/3.2),B,f,'room',e.u(c),lit=(r.choice([0,.6,1.]),.5))
                for q in(0,1): d=K._side(e,b if q else a,-.65,.02,bool(q)); put(K.panels(.66,1,zs,'kc_alu'),d.mx(d.L/2,z,0,d.L/.66),B,f,'panel',e.u(c))
        # ---- 도로 쪽 가운데
        for e in(EU[5],EU[7]) if f>=9 else (RCa,RCb): flat(e,f,0,e.L,zs)
        w=RC.L
        if f in(1,2,3,5,6,8): s7=rooms(RC,f,[(0,w)],depth=3.4); cwrun(RC,f,0,w,s7,.97,[(.0,.55,'s'),(.55,1.35,'v'),(1.35,2.2,'v'),(2.2,3.05,'v'),(3.05,4.,'s')] if f not in(8,) else [(.4,1.2,'v'),(1.2,2.0,'v'),(2.0,2.9,'v'),(2.9,4.,'s')],yg=-.02,vcap=(.06,.06,'k_mull'),hcap=(.05,.05,'k_mull'),opens=0,blinds=.2)
        if f in(4,7):
            bk=RC.sub(0,w,-2.6); flat(bk,f,0,w,zs,mat='k_band'); put(K.floor_tiles(w,2.5),RC.mx(w/2,z+.35,-1.25),B,f,'slab',RC.u(w/2)); put(K.railing(w-.1),RC.mx(w/2,z+.35,-.1),B,f,'rail',RC.u(w/2)); K.put_soffit(RC,0,w,-2.6,0,z+3.6,f,lamps=1)
            for q in(0,1): e=K._side(RC,0 if q==0 else w,-2.6,0,q==1); put(K.panels(2.6,2,zs,'kc_alu'),e.mx(1.3,z),B,f,'panel',RC.u(w/2))
        if f==0: pilotis(RC,0,w,1.6,0,door=w/2,w=.6)
        if f>=9: flat(EU[6],f,0,EU[6].L,zs)
    # ---- 도로 쪽 가운데를 가로지르는 보
    for a,b in((3.1,4.2),(16.0,17.1),(19.2,20.3),(28.0,29.5),(31.2,32.5),(36.0,37.35)): bars(RC,int(a//4),a,0,RC.L,b-a,-.25,.95,'kc_alu',1.7)
    for e in(RL,RR): bars(e,0,3.60,0,e.L,.50,-.2,.10,'kc_alu',1.7)
    # ---- 데크 테라스(9층 바닥)
    n6=RC; d=5.3; put(deck(RC.L-.1,d+.5),RC.mx(RC.L/2,36.36,-d/2-.0),B,9,'slab',RC.u(3)); fur=K.furniture()
    for x,y in((2.0,-3.6),(4.7,-3.4)): put(umbrella(),RC.mx(x,36.39,y),B,9,'rail',RC.u(x)); put(fur[2],RC.mx(x,36.39,y),B,9,'rail',RC.u(x))
    put(fur[0],RC.mx(5.6,36.39,-1.2),B,9,'rail',RC.u(4)); put(fur[1],RC.mx(2.4,36.39,-1.1),B,9,'rail',RC.u(4)); put(K.railing(RC.L-.2,.5,2),RC.mx(RC.L/2,37.35,.2),B,9,'rail',RC.u(3))
    # ---- 큰 유리 상자의 테두리
    for i,e in enumerate(BX):
        for za,ff in((11.45,3),(27.98,6)): bars(e,ff,za,0,e.L,.53,-1.62 if i<2 else -1.2,.44)
    H=28.51-11.45; vb=lambda y0:cached(('c_vb',round(y0,2)),lambda k:[(k.cb(-.28,.28,y0,.45,H*i/8+.005,H*(i+1)/8-.005,'kc_frame',.006)) for i in range(8)])
    put(vb(-1.62),BX[0].mx(.02,11.45),B,3,'panel',BX[0].u(0)); put(vb(-1.2),BX[2].mx(BX[2].L-.02,11.45),B,3,'panel',BX[2].u(BX[2].L)); [K.put_soffit(BX[i],0,BX[i].L,-1.6,.30,11.448,3,'k_sof',0) for i in(0,1)]
    st=Edge(W1.p(45.75,.05),W1.p(L1,.05),B,W1.u(45),W1.u(L1),0,0,30); a=math.atan2(11.35-8.25,st.L); put(cached(('c_strut',round(st.L,2)),lambda k:(k.at(Matrix.Rotation(-a,4,'Y')),k.cb(-st.L/2/math.cos(a)-.1,st.L/2/math.cos(a)+.1,-.1,.42,-.3,.3,'kc_band',.01),k.at()),origin=''),st.mx(st.L/2,9.8),B,2,'fin',W1.u(48))      # 비스듬한 보
    # ---- 테라스와 액자 창, 작은 유리 상자
    K.terrace(W2,3.83,10.12,9,1,col=1,mat='kc_frame')
    for e,a,b,za,zb,fs in((G2,10.6,18.25,40.12,47.86,(10,11)),(G1,7.45,15.4,35.95,40.42,(9,))):
        K.frame(e,a,b,za,zb,fs[0],.55,.42,'kc_frame',back=-.42)
        for f in fs: s8=rooms(e,f,[(a+.3,b-.3)],y=-.3); hi=(4. if f!=fs[-1] else zb-.55-Z(f)); lo=0. if f!=fs[0] else za+.55-Z(f); rw=[(lo,1.05,'f'),(1.05,1.55,'o'),(1.55,2.9,'v'),(2.9,hi,'s')]; cwrun(e,f,a+.55,b-.55,s8,1.08,rw,yg=-.30,opens=.12)
    yk=1.9; a,b=13.6,18.35; kf=G2.sub(a,b,yk); kf.c0=kf.c1=False; sides=[K._side(G2,a,0,yk,True),K._side(G2,b,0,yk,False)]
    for f in(5,6):
        s9=rooms(kf,f,[(0,kf.L)],lit=(r.choice([.6,1.]),.6)); RK=[(0,.9,'s' if f==5 else 'v'),(.9,1.9,'v'),(1.9,3.0,'v'),(3.0,4.,'s' if f==6 else 'v')]; cwrun(kf,f,0,kf.L,s9,.95,RK,vcap=(.045,.04,'k_mull'),yg=-.03,opens=0,blinds=.1)
        for e in sides: cwrun(e,f,0,e.L,s9 and [(0,9,(.4,.6))],.95,RK,vcap=(.045,.04,'k_mull'),yg=-.03,opens=0,blinds=0)
    for za,h in((19.86,.16),(27.98,.18)): bars(kf,5 if za<21 else 6,za,0,kf.L,h,-yk,.05,'kc_band',1.6)
    K.put_soffit(G2,a,b,0,yk,19.85,5,'k_sof',0)
    # ---- 연두색 상자: 모서리를 감싸는 세 쌍 + 끝면의 작은 상자
    d2,d1=1.10,.75; S0=FX+7*SP-.45
    for za,zb,f,e1 in((43.0,47.72,10,8.1),(23.45,28.38,6,8.5),(11.72,16.66,3,8.1)):
        K.color_box(G2,S0,LG+d1,za,zb,d2,'kc_green',f,mod=1.274,rows=[(zb-za)/4]*4); K.color_box(PE,.30,e1,za,zb,d1,'kc_green',f,mod=1.3,rows=[(zb-za)/4]*4)
    K.color_box(PE,4.6,9.38,35.35,40.4,d1,'kc_green',8,mod=1.2,rows=[1.2625]*4); put(SG.letter('C'),G2.mx(LG-.95,44.35,d2),B,10,'box',G2.u(LG))          # 맨 위 붉은 C(다른 동과 같은 글자)
    roofs(F,FU,E,EU)
def roofs(F,FU,E,EU):
    PN,PS,W1,W2,RL,RCa,RC,RCb,RR,G1,G2,PE=E; z=48.; zt=48.12; b=B; f=12; L1,L2=W1.L,W2.L
    K.slab(FU,z-.23,B,f,.3,.35,'k_roof')
    for e in(PN,PS,RL,EU[5],EU[6],EU[7],RR,G1,G2,PE): K.parapet(e,z,f,1.55,'kc_alu',3.2 if e.L>4 else 2.,bandon=False)
    # 남서쪽 난간벽: 아래층 기둥이 그대로 올라가고 사이가 오목하다
    for e,cs,P in((W1,[3.46+2.843*k for k in range(17)],2.843),(W2,[1.18+2.833*k for k in range(11)],2.833)):
        a0,a1=(1.0,L1) if e is W1 else (0,32.04); H=sorted([(c,.80) for c in cs]+[(c-P/2,.42) for c in list(cs)+[cs[-1]+P] if a0+.35<c-P/2<a1-.35])
        K.put_run(e,f,z-.02,0,e.L,lambda L,a,c:K.band(L,.34,.10,'kc_band',a,c),'roof',2.84)
        for c,w in H: put(K.panels(w,1,[.33,1.50],'kc_alu',y=.17,gap=.012,th=.17),e.mx(c,z),b,f,'roof',e.u(c))
        q=[a0]+[v for c,w in H for v in(c-w/2,c+w/2)]+[a1]
        for a,c in zip(q[::2],q[1::2]):
            if c-a>.2: w=round(c-a,2); put(K.panels(w,1,[.33,1.40],'kc_alu',y=.02),e.mx((a+c)/2,z,0,(c-a)/w),b,f,'roof',e.u(a))
        put(lapcorner(1.0,[.33,1.50],.17,.17,.0,.0,1),W1.mx(0,z),b,f,'roof',0) if e is W1 else put(lapcorner(L2-32.04,[.33,1.50],.17,.17,.0,.0,-1),W2.mx(L2,z),b,f,'roof',e.u(L2))
        K.put_run(e,f,z,0,e.L,lambda L,a,c:cached(('c_cop',round(L,3),round(a,3),round(c,3)),lambda k:k.ext([(-.36,1.42),(.10,1.42),(.10,1.50),(.215,1.50),(.215,1.49),(.225,1.49),(.225,1.585),(.215,1.592),(-.35,1.565),(-.36,1.555)],-L/2+.004,L/2-.004,'k_alu2',a,c)),'roof',2.84)
        K.put_run(e,f,z,0,e.L,lambda L,a,c:cached(('c_pin',round(L,3),round(a,3),round(c,3)),lambda k:k.ext([(-.34,0),(-.16,0),(-.16,1.43),(-.34,1.43)],-L/2,L/2,'k_conc',a,c)),'roof',12.)
    for e in(W1,W2,G1,G2,PE,RL,RR):                                                    # 낮은 안전 난간과 피뢰침, 배수구
        n=max(1,round(e.L/6)); [put(K.railing(e.L/n-.05,.42,2),e.mx(e.L*(i+.5)/n,z+1.56,-.17),b,f,'rail',e.u(e.L*(i+.5)/n)) for i in range(n)]
        for i in range(max(1,int(e.L//11))): s=5.5+i*11.; put(K.mast(3.4),e.mx(min(s,e.L-1),z+1.5,-.3),b,f,'roof',e.u(s))
    T=lambda s,t,q,rot=0.:Matrix.Translation((*st(s,t),q))@Matrix.Rotation(ANG+rot,4,'Z'); a2=math.atan2(-8.2,31.7)
    # 가운데 옥탑: 남서쪽 벽은 세 덩어리로 나뉘고 사이가 비어 있다. 위에 흰 철골과 태양광
    def tower(p,q,h=3.7,mat='kc_alu'):
        for e in K.edges([st(*p[0]),st(*p[1]),st(*q[1]),st(*q[0])],B):
            n=max(1,round(e.L/1.35)); w=e.L/n
            for i in range(n): c=w*(i+.5); v=round(w,2); put(K.panels(v,1,[0,1.23,2.46,h],mat),e.mx(c,zt,0,w/v),b,f,'roof',.5)
            K.put_run(e,f,zt+h,0,e.L,lambda L,a,c:cached(('c_tc',round(L,2),round(a,2),round(c,2)),lambda k:k.ext([(-.5,0),(.05,0),(.05,.14),(-.5,.16)],-L/2,L/2,'k_alu2',a,c)),'roof',4.)
        k=Kit(); k.prism([st(*p[0]),st(*p[1]),st(*q[1]),st(*q[0])],zt+h-.02,zt+h+.02,M['k_roof']); me=k.mesh('c_ttop',origin='zc'); put(me,Matrix(),b,f,'roof',.5)
    ax=lambda s:5.4-(s-119)*.004 if s<152.9 else 5.26-(s-152.9)*.2587; bx=lambda s:ax(s)+8.4
    for s0,s1 in((119.5,133.),(138.5,144.),(149.5,152.9),(152.9,156.),(161.5,175.2)): tower([(s0,ax(s0)),(s1,ax(s1))],[(s0,bx(s0)),(s1,bx(s1))])
    for s0,s1 in((133.,138.5),(144.,149.5),(156.,161.5)):                                 # 빈 칸의 설비
        c=(s0+s1)/2; rr=0 if c<152 else a2; put(ahu(4.6,2.2,2.2),T(c,ax(c)+4.4,zt,rr),b,f,'roof',.5); put(duct([(-2.,0,.4),(-2.,0,2.6),(2.,0,2.6)],.7,.5),T(c,ax(c)+2.2,zt,rr),b,f,'roof',.5)
    pvs=[(T(118.2,4.7,zt),8,3,(4.33,3.25),2.,4.3,.5),(T(153.0,4.55,zt,a2),5,3,(4.5,3.25),2.,3.95,.5),(T(101.6,6.2,zt),3,4,(4.95,3.75),9.,2.15,.2),(T(175.4,-9.6,zt,a2),2,3,(4.35,3.1),8.,1.9,.8),(T(178.3,7.6,zt,a2),2,3,(4.25,2.9),8.,1.9,.8)]
    for mx,nx,ny,cell,tl,h,u in pvs:
        K.pv(mx,nx,ny,B,f,tl,h,cell,u); me=K.CA[('pvt',*cell,tl)]                          # 실물은 남색보다 검정에 가깝다
        for i,m in enumerate(me.materials):
            if m.name.startswith('k_pv') and not m.name.startswith('k_pvf'): me.materials[i]=M['kc_pv']
    for mx,nx,w,h,D,tl in((pvs[0][0],8,4.33,4.3,9.75,2.),(pvs[1][0],5,4.5,3.95,9.75,2.)):                 # 흰 테두리 보
        for y in(-.06,D*math.cos(math.radians(tl))): put(cached(('c_wb',nx,w),lambda k:[k.cb(w*i+.004,w*(i+1)-.004,-.09,.09,-.42,-.12,'kc_wsteel',.006) for i in range(nx)],origin=''),mx@Matrix.Translation((0,y,h+(.34 if y>1 else 0))),b,f,'pv',.5); [put(cached(('c_wp',round(h,2)),lambda k:k.cb(-.1,.1,-.1,.1,0,h-.40,'kc_wsteel',.006),origin=''),mx@Matrix.Translation((min(max(w*i,.1),nx*w-.1),y,0)),b,f,'pv',.5) for i in range(0,nx+1,2)]
    e=Edge(st(101.8,21.),st(116.4,20.6),B)                                             # 광장 쪽 태양광 밑의 가로 루버
    e=Edge(st(116.4,20.4),st(101.8,20.9),B); screen(e,zt,3.9,f,2.45,.24)
    # 북동쪽 설비 마당: 루버 가림막, 덕트, 냉각탑
    q=[G2.p(24.,-1.3),G2.p(0,-1.3),G1.p(22.,-1.3)]; ch=[Edge(G1.p(21.,-1.3),isect(G1.p(0,-1.3),G1.d,G2.p(0,-1.3),G2.d),B,.2,.3),Edge(isect(G1.p(0,-1.3),G1.d,G2.p(0,-1.3),G2.d),G2.p(24.,-1.3),B,.3,.4)]
    rt=[Edge(G1.p(21.,-7.6),G1.p(21.,-1.3),B,.2,.2),Edge(G2.p(24.,-1.3),G2.p(24.,-7.6),B,.4,.4)]
    for e in ch+rt: screen(e,zt,5.1)
    G=lambda e,s,y,rot=0.:e.mx(s,zt,y)@Matrix.Rotation(rot,4,'Z')
    for s in(3.2,7.2,11.2): put(K.cooling(3.2,3.,3.3),G(G2,s,-4.6),b,f,'roof',.3)
    put(ahu(6.2,2.4,2.4),G(G2,17.5,-5.6),b,f,'roof',.3); put(ahu(6.2,2.4,2.4),G(G1,28.,-5.6),b,f,'roof',.3)
    for i in range(5): put(duct([(0,-6.8+0*i,2.4+.0*i),(0,-2.6-.95*(i%2),2.4),(9.-i*1.1,-2.6-.95*(i%2),2.4)] if i<2 else [(0,-6.8,1.2),(0,-3.2,1.2)],.8,.55),G(G1,23.+i*2.3,0),b,f,'roof',.3)
    for i in range(4): put(duct([(0,-7.2,1.6),(0,-3.0-.9*(i%2),1.6),(4.6,-3.0-.9*(i%2),1.6),(4.6,-3.0-.9*(i%2),.2)],.75,.5),G(G2,21.-i*2.2,0),b,f,'roof',.3)
    # 남서쪽 옥상 정원: 데크, 초화, 테라코타 길, 천막과 의자
    fur=K.furniture(); g=lambda s,t,w,d_,mat_,rot=0.,h=0.:put(deck(w,d_,mat_) if mat_!='sed' else sedum(w,d_),T(s,t,zt+h,rot),b,f,'roof',.6)
    g(114.6,-1.4,12.,4.6,'k_deck'); g(136.6,2.6,32.,2.6,'k_deck'); g(163.6,.4,22.,2.6,'k_deck',a2)
    for s in(109.4,): g(s,-4.9,4.,1.6,'sed')
    for s0,s1 in((104.6,121.),(121.4,129.),(129.4,137.),(137.4,144.8),(145.2,151.4)): g((s0+s1)/2,-5.0+(s0>121)*1.75,s1-s0,2.2 if s0<121 else 5.6,'sed')
    for s0 in(153.8,161.8,169.8): c=s0+3.8; g(c,-3.7-(c-152.9)*.2587+.3,7.4,4.0,'sed',a2)
    g(147.2,.2,7.6,1.9,'kc_ter',0,.13); g(161.8,-1.9-.35,16.,1.9,'kc_ter',a2,.13)
    put(tent(),T(112.8,-1.2,zt+.03),b,f,'roof',.6)
    for i in range(7): put(fur[(1,2,0)[i%3]],T(108.6+i*3.1,(-2.4,.2)[i%2] if i<4 else 2.7,zt+.03,.3*i),b,f,'rail',.6)
    for s,t in((106.,12.),(170.,-3.),(173.6,16.5)): put(K.vent(),T(s,t,zt),b,f,'roof',.5)
