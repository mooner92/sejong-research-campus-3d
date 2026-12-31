"""D동(사회정책동): 구릿빛 상자가 달린 꺾인 동.  build(open_floors=())
===============================================================================
[자리] 외곽선 변 번호(E[i] = P[i]→P[i+1], s 는 밖에서 보아 왼쪽 끝부터)
  E1 북서 끝면(광장 쪽, 왼쪽 반은 민패널, 오른쪽 반은 유리+구릿빛 상자)  E2 남서 긴 면(왼쪽 유리+상자, 오른쪽 창 반복, 2개 층 테라스)
  E3 남쪽 긴 면(창 20칸, 튀어나온 띠창 틀, 테라스, 커튼월)  E4~E9 도로 쪽 두 탑(E4 낮은 탑, E8 높은 탑, 가로 홈과 세로 띠창)
  E10~E11 북쪽으로 2.3 m 튀어나온 윗상자(9~12층)  LW 그 아래 물러난 벽(1~8층)  E12 북쪽 꺾인 면  E13, E0 북서 끝의 띠홈 벽과 세로 띠창
[치수] 참고 사진 네 장(jl_03, jl_04, jl_11, sci_19)을 이 외곽선에 맞춰 카메라를 되짚은 뒤 화면에서 읽은 값이다.
  창 주기 남쪽 2.73, 북쪽 2.71~2.9 m, 창 1.65, 유리면 한 칸 .91, 층간 띠 높이 .38~.40
  남쪽은 층간 띠가 .30 튀어나오고 흰 세로판이 그 뒤에 선다. 북쪽은 반대로 띠가 유리면에 납작하고 흰 세로판이 .22 튀어나온다
[8층 아래 북쪽 벽] 실제로 2.28 m 물러나 있다. floor_poly(f) 가 층마다의 실제 외곽선을 돌려준다
===============================================================================
"""
from lib import *
import facade as K, exterior as X, signs as SG
FH=4.; b_='D'; NF=12; TOP=48.
E=[]; LW=None; PL=[]; PU=[]; S0=0.          # setup() 이 채움
R33=[.40,1.36,2.98,3.96]
def cross(a,u,b,v):
    """직선 a+u*t 와 b+v*t 의 교점"""
    d=u[0]*v[1]-u[1]*v[0]; w=(b[0]-a[0],b[1]-a[1]); t=(w[0]*v[1]-w[1]*v[0])/d; return (a[0]+u[0]*t,a[1]+u[1]*t)
def offx(e1,y1,e2,y2):
    """두 변을 y1, y2 만큼 밖으로 민 직선의 교점"""
    return cross(e1.p(0,y1),e1.d,e2.p(0,y2),e2.d)
def setup():
    global E,LW,PL,PU,S0
    PU=[tuple(p) for p in X.footprints()['D']]; E=K.edges(PU,b_); q=cross(E[10].p0,E[11].d,E[12].p0,E[12].d); LW=K.Edge(E[10].p0,q,b_,E[11].u0,E[11].u1,0,E[11].t1,11); LW.c1=False
    S0=float((np.array(q)-E[12].p0)@E[12].d); PL=PU[:11]+[q]+PU[13:]
def floor_poly(f):
    """그 층의 실제 외곽선. 8층(f=7)까지는 북쪽 벽이 2.28 m 안쪽"""
    if not PL: setup()
    return PU if f>=8 else PL
def mats():
    K.mats(); m=K.metal
    m('k_dpan','#b9bfc2',.36,.45,jit=.03,tilt=.010,streak=.045); m('k_dbar','#8d9194',.36,.5,streak=.10); m('k_dlin','#565b60',.36,.5,jit=.04,streak=0,tilt=.002,wave=0)
    m('k_dcop','#c4a78c',.36,.40,jit=.045,tilt=.012,streak=.07); m('k_dfrm','#aeaaa5',.38,.5,tilt=.01,streak=.08)
    K.coated('k_dspan',.235,(.74,.87,1.),None,body=(.060,.082,.098))
W=lambda q:round(q,3)
def flushme(*a,**kw):
    """평평한 유리: 스팬드럴을 조금 밝게(사진에서는 층 사이 띠가 거의 안 보인다). 다른 동과 메시를 나눠 쓰지 않게 복사해 바꾼다"""
    me=K.flush(*a,**kw); key=('dfl',me.name)
    if key not in K.CA or K.CA[key].name not in bpy.data.meshes:
        q=me.copy(); K.OC[q.name]=K.OC[me.name].copy(); K.CA[key]=q
        for i,m in enumerate(q.materials):
            if m is M['k_span']: q.materials[i]=M['k_dspan']
    return K.CA[key]
# ---------------------------------------------------------------- 작은 부품
def pil(w,y,z0,z1,Z=(1.36,2.98),th=None,mat='k_dpan',cols=1):
    """흰 세로판 한 장: 앞면은 높이 Z 에서 나뉘고 옆면이 유리까지 접혀 들어간다"""
    th=th or y+.10; q=[z0]+[z for z in Z if z0+.3<z<z1-.3]+[z1]
    def fn(k):
        k.b(-w/2+.014,w/2-.014,y-th+.01,y-.02,z0+.012,z1-.012,'k_seal')
        for a,c in zip(q,q[1:]):
            for i in range(cols): k.cas(-w/2+w*i/cols+.006*(i>0),-w/2+w*(i+1)/cols-.006*(i<cols-1),a+.006*(a>z0),c-.006*(c<z1),y,mat,th if cols==1 else .03,.005)
        if cols>1: k.cas(-w/2,w/2,z0,z1,y-.022,mat,th-.022,.004)
    return K.cached(('dpil',W(w),y,z0,z1,tuple(Z),W(th),mat,cols),fn)
def cutpil(w,y,z0,z1,a,c,top=True,mat='k_dpan'):
    """비스듬히 잘린 세로판. a,c: 왼쪽(-x), 오른쪽(+x) 끝의 자르는 높이. top=True 면 위가 잘린다"""
    def fn(k):
        P=[(-w/2,z0),(w/2,z0),(w/2,c),(-w/2,a)] if top else [(-w/2,a),(w/2,c),(w/2,z1),(-w/2,z1)]
        n=4; vs=[(x,y,z) for x,z in P]+[(x,-.08,z) for x,z in P]; k.add(vs,[(3,2,1,0)]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],mat); g=.008
        for z in(1.36,2.98):
            lo,hi=min(P[0][1],P[1][1]),max(P[2][1],P[3][1])
            if max(P[0][1],P[1][1])+.1<z<min(P[2][1],P[3][1])-.1: k.b(-w/2-.002,w/2+.002,y-.02,y+.0015,z-g/2,z+g/2,'k_seal')
    return K.cached(('dcut',W(w),y,W(z0),W(z1),W(a),W(c),top,mat),fn)
def block(Ed,f,s0,s1,y=.12,zs=(.30,1.52,2.74,3.97),mod=1.35,mat='k_dpan',band=True,z=None):
    """끝벽: 아래 띠는 벽선에, 패널 덩어리는 y 만큼 앞으로 나와 층마다 그림자 홈이 생긴다. 변의 끝이면 모퉁이까지 잇는다"""
    dl=.11; z=f*FH if z is None else z; a=s0-(y*Ed.t0-(dl if Ed.t0>1.3 and y>.02 else 0) if s0<.01 else 0); c=s1+(y*Ed.t1-(dl if Ed.t1>1.3 and y>.02 else 0) if s1>Ed.L-.01 else 0); n=max(1,round((c-a)/(2*mod))); w=(c-a)/n
    for i in range(n):
        q=round(w,1) or w; cc=a+w*(i+.5); K.put(blk(q,max(1,round(q/mod)),y,tuple(zs),mat),Ed.mx(cc,z,0,w/q),b_,f,'panel',Ed.u(cc))
    if band: K.put_run(Ed,f,z-.02,s0,s1,lambda L,t0,t1:K.flatband(L,.33,'k_dbar',t0,t1),'panel',2.7)
def sharp(e0,e1,f,y=.12,dl=.11,z0=.30,z1=3.97):
    """뾰족한 모퉁이의 마구리(두 면의 패널이 서로 뚫고 나오지 않게 비워 둔 자리를 메운다)"""
    q=np.array(offx(e0,y,e1,y),float); P=[e0.p(e0.L+y*e0.t1-dl+.006,y),q,e1.p(dl-y*e1.t0-.006,y)]; P.append(P[0]+P[2]-q); o=q
    K.put(K.cached(('dshp',e0.i,y),lambda k:[k.prism([tuple(p-o) for p in P],a+.004,c-.004,M['k_dpan']) for a,c in zip((z0,1.52,2.74),(1.52,2.74,z1))],origin=''),Matrix.Translation((o[0],o[1],f*FH)),b_,f,'panel',e1.u(0))
def angle(e0,e1,f,z0=0.,z1=4.,y=.004,dl=.055,mat='k_dpan'):
    """평평한 패널 두 면이 만나는 모서리의 얇은 꺾쇠"""
    q=np.array(offx(e0,y,e1,y),float); P=[q-e0.d*dl,q,q+e1.d*dl,q+e1.d*dl-e1.n*.02,q+(e1.d-e0.d)*dl*.25,q-e0.d*dl-e0.n*.02]
    K.put(K.cached(('dang',e0.i,z0,z1,y,dl),lambda k:k.prism([tuple(p-q) for p in P],z0,z1,M[mat]),origin=''),Matrix.Translation((q[0],q[1],f*FH)),b_,f,'panel',e1.u(0))
def blk(w,cols,y,zs,mat):
    def fn(k):
        g=.007; k.b(-w/2+.02,w/2-.02,-.12,y-.02,zs[0]+.01,zs[-1]-.01,'k_seal'); k.b(-w/2-.004,w/2+.004,-.16,-.13,zs[0]-.02,zs[-1]+.02,'k_dark')
        for j in range(len(zs)-1):
            for i in range(cols): k.cas(-w/2+w*i/cols+g*.6,-w/2+w*(i+1)/cols-g*.6,zs[j]+g*(j>0),zs[j+1]-g*(j<len(zs)-2),y,mat,y+.10 if y>.02 else .04,.005)
    return K.cached(('dblk',W(w),cols,y,zs,mat),fn)
def wall(Ed,s0,s1,z0,z1,f,mod=1.05,row=1.333,y=0.,mat='k_dpan',k='panel',seg=3.2):
    """평평한 금속 패널 벽(띠 없이 줄눈만)"""
    n=max(1,round((s1-s0)/seg)); w=(s1-s0)/n; nr=max(1,round((z1-z0)/row)); zs=[(z1-z0)*i/nr for i in range(nr+1)]
    for i in range(n): c=s0+w*(i+.5); q=round(w,1) if w>.6 else W(w); K.put(K.panels(q,max(1,round(q/mod)),zs,mat),Ed.mx(c,z0,y,w/q),b_,f,k,Ed.u(c))
# ---------------------------------------------------------------- 창과 유리면
def win(w,cols,var,st,g='k_glass',rows='win'):
    if st=='N': return K.glazing(w,cols,rows,var,g,yg=-.07,vcap=(.05,-.02,'k_mull'),hcap=(.045,.04,'k_mull'),blinds=.45)
    return K.glazing(w,cols,rows,var,g,yg=-.15,vcap=(.045,-.11,'k_dlin'),hcap=(.04,.03,'k_dlin'),blinds=.45,opens=.05)
def rv(*a): return random.Random('D'+'_'.join(str(q) for q in a))
def lit(R,s): return K._litat(R or [],s) or (0,.5)
def wins(Ed,f,C,w,st,R=None,g=None,cols=2,z=None):
    for c in C:
        r=rv(Ed.i,f,W(c)); gl=g(c) if g else 'k_glass'; K.put(win(w,cols,r.randrange(12),st,gl),Ed.mx(c,f*FH if z is None else z),b_,f,'bay',Ed.u(c),lit=lit(R,c))
def pils(Ed,f,C,w,st,z=None):
    y,z0,z1=(.20,.40,3.97) if st=='N' else (.05,.36,3.99)
    for c in C: K.put(pil(w,y,z0,z1,th=y+(.09 if st=='N' else .17)),Ed.mx(c,f*FH if z is None else z),b_,f,'panel',Ed.u(c))
def endpil(Ed,f,s0,s1,st,y=None,cols=1):
    """변 끝의 세로판(모퉁이까지 이어 붙인다)"""
    y0,z0,z1=(.20,.40,3.97) if st=='N' else (.05,.36,3.99); y=y0 if y is None else y; a=s0-(y*Ed.t0 if s0<.01 else 0); c=s1+(y*Ed.t1 if s1>Ed.L-.01 else 0)
    K.put(pil(c-a,y,z0,z1,th=y+(.09 if st=='N' else .17),cols=cols),Ed.mx((a+c)/2,f*FH),b_,f,'panel',Ed.u((a+c)/2))
CWV=[(.36,.86,'f'),(.86,1.36,'f'),(1.36,2.98,'v'),(2.98,4.0,'s')]
def cw(Ed,f,s0,s1,st='N',R=None,g=None,mod=.909,rows='cw',yy=0.,z=None,top=None,base=None,opens=.05,k='bay'):
    """유리면: 세 칸씩 한 물체. 여는 창 줄이 있는 곳과 없는 곳을 섞는다"""
    n=max(1,round((s1-s0)/mod)); w=(s1-s0)/n; j=0; r=rv('cw',Ed.i,f,W(s0))
    while j<n:
        nc=min(3,n-j); c=s0+w*(j+nc/2); q=round(w*nc,1); gl=g(c) if g else 'k_glass'; R_=CWV if rows=='cw' and r.random()<.3 else rows; ln='k_mull' if st=='N' else 'k_dlin'; yg=-.07 if st=='N' else -.15
        K.put(K.glazing(q,nc,R_,r.randrange(12),gl,yg=yg,vcap=(.05 if st=='N' else .04,yg+.05,ln),hcap=(.045,.035,ln),ends='one' if j else 'full',opens=opens,blinds=.42,top=top,base=base),Ed.mx(c,f*FH if z is None else z,yy,w*nc/q),b_,f,k,Ed.u(c),lit=lit(R,c)); j+=nc
def nband(Ed,f,s0,s1): K.put_run(Ed,f,f*FH-.03,s0,s1,lambda L,a,c:K.flatband(L,.42,'k_dbar',a,c),'fin',2.7,-.02)
def sband(Ed,f,s0,s1,z=None): K.put_run(Ed,f,(f*FH if z is None else z)-.02,s0,s1,lambda L,a,c:K.band(L,.38,.30,'k_dbar',a,c),'fin',2.727)
def bar(Ed,f,s0,s1,z0,h,d,mat='k_dfrm',back=-.14,seg=2.7,k='panel'):
    """튀어나온 네모 테의 가로대. 꺾인 곳은 연귀로 잇는다"""
    pr=[(back,0),(d-.006,0),(d,.006),(d,h-.006),(d-.006,h),(back,h)]
    K.put_run(Ed,f,z0,s0,s1,lambda L,a,c:K.cached(('dbar',W(L),h,d,back,mat,W(a),W(c)),lambda q:q.ext(pr,-L/2+.004*(not a),L/2-.004*(not c),mat,a,c)),k,seg)
def post(Ed,f,s,w,z0,z1,d,mat='k_dfrm',back=-.14,row=1.33,k='panel'):
    """튀어나온 테의 세로대(가로 줄눈으로 나뉜 네모 기둥)"""
    def fn(q):
        n=max(1,round((z1-z0)/row)); h=(z1-z0)/n; q.b(-w/2+.012,w/2-.012,back,d-.012,.01,z1-z0-.01,'k_seal')
        for i in range(n): q.cas(-w/2,w/2,h*i+.004*(i>0),h*(i+1)-.004*(i<n-1),d,mat,d-back,.005)
    K.put(K.cached(('dpost',W(w),W(z1-z0),d,back,mat),fn),Ed.mx(s,z0),b_,f,k,Ed.u(s))
def stair(w=1.9,D=1.45,v=0):
    """세로 띠창 뒤의 좁은 계단실(예각 모퉁이를 뚫지 않게 얕다)"""
    key=('dstair',w,D,v)
    if key not in K.CA or K.CA[key].name not in bpy.data.meshes:
        q=K.RoomKit(w,D,2.95,random.Random(v)); h=w/2; q.grid((-h,0,0),(0,D,0),(w,0,0),2,2,'tile'); q.grid((-h,0,3.45),(w,0,0),(0,D,0),2,2,'ceil'); q.grid((-h,D,0),(0,0,3.45),(w,0,0),4,2,'wall')
        for x in(-h,h): q.grid((x,0,0),(0,0,3.45),(0,D,0),4,2,'#d3cfc6')
        q.bx(-h,h,.1,D,1.62,1.80,'#bdb9b1')                                              # 중간 참
        for i in range(9): t=i/9; q.bx(-h+.1+t*(w-.4),-h+.1+(t+.12)*(w-.4),D-.6,D-.02,.17*i,.17*i+.17,'#a8a49c')
        for z0,z1 in((.85,2.45),(2.75,2.75)): q.add([(-h+.1,q.y0-D+.62,q.z0+z0),(h-.2,q.y0-D+.62,q.z0+z1),(h-.2,q.y0-D+.62,q.z0+z1+.05),(-h+.1,q.y0-D+.62,q.z0+z0+.05)],[(0,1,2,3),(3,2,1,0)],'k_room'); q.fc+=[hexc('#4a4d50')[:3]]*2; q.fe+=[None]*2
        q.lamp(-.45,.45,.45,.60,3.40,1.6); q.lamp(-.4,.4,D-.45,D-.3,1.58,.8); K.CA[key]=q.room(f'k_dstair_{v}')
    return K.CA[key]
def slot(Ed,s0,s1,fs,cols,g=None,yg=-.20,R=True,tilt=.0):
    """벽을 따라 위아래로 이어지는 세로 띠창. 옆면(reveal)과 뒤의 복도까지"""
    w=s1-s0; c=(s0+s1)/2; rows=[(0,.40,'s'),(.40,.90,'f'),(.90,1.38,'o'),(1.38,2.95,'v'),(2.95,4.0,'s')]
    for f in fs:
        r=rv('slot',Ed.i,f); L=(r.choice([.7,1.,1.1]),r.choice([.3,.5,.7])) if r.random()<.55 else (.02,.5); gl=g(c,f) if g else 'k_glassd'
        K.put(K.glazing(W(w-.02),cols,rows,r.randrange(12),gl,yg=yg,vcap=(.05,yg+.05,'k_mull'),hcap=(.045,.04,'k_mull'),blinds=0,opens=.22 if cols>1 else .45),Ed.mx(c,f*FH),b_,f,'bay',Ed.u(c),lit=L)
        K.put(K.cached(('dslr',W(w),yg),lambda k:[k.cb(x-.012,x+.012,yg-.12,-.002,0,4.,'k_dlin',.003) for x in(-w/2+.002,w/2-.002)]),Ed.mx(c,f*FH),b_,f,'panel',Ed.u(c))
        if gl!='k_clear' and R: K.put(stair(1.9,1.45,r.randrange(3)),Ed.mx(c,f*FH,yg+.10),b_,f,'room',Ed.u(c),lit=L)
# ---------------------------------------------------------------- 면적을 판으로 나누기 (처마 밑, 옥상)
def clipc(P,x0,x1,y0,y1):
    for ax,lim,s in((0,x0,1),(0,x1,-1),(1,y0,1),(1,y1,-1)):
        o=[]
        for i in range(len(P)):
            a,b=P[i],P[(i+1)%len(P)]; ia,ib=(a[ax]-lim)*s>=0,(b[ax]-lim)*s>=0
            if ia: o.append(a)
            if ia!=ib: t=(lim-a[ax])/(b[ax]-a[ax]); o.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
        P=o
        if len(P)<3: return []
    return P
def area(P): return sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P)))/2
def inpoly(P,x,y):
    c=False
    for i in range(len(P)):
        (a,b),(d,e)=P[i],P[(i+1)%len(P)]
        if (b>y)!=(e>y) and x<(d-a)*(y-b)/(e-b)+a: c=not c
    return c
def ceiling(P,z,f,d,hole=None,cx=1.35,cy=.9,mat='k_sof',lamp=3,grp=4,u=.5):
    """아무 모양의 처마 밑을 판으로 나눠 붙인다. d=판의 긴 쪽 방향, hole=비워 둘 안쪽 다각형"""
    d=np.array(d); n=np.array([-d[1],d[0]]); o=np.mean(P,0); L=[(float((np.array(p)-o)@d),float((np.array(p)-o)@n)) for p in P]; H=[(float((np.array(p)-o)@d),float((np.array(p)-o)@n)) for p in hole] if hole else None; L=L if area(L)>0 else L[::-1]
    x0,x1,y0,y1=min(p[0] for p in L),max(p[0] for p in L),min(p[1] for p in L),max(p[1] for p in L); G={}; g=.005
    for i in range(int((x1-x0)/cx)+1):
        for j in range(int((y1-y0)/cy)+1):
            a,b=x0+i*cx,y0+j*cy
            if H and all(inpoly(H,q,r) for q in(a,a+cx) for r in(b,b+cy)): continue
            Q=clipc(L,a+g,a+cx-g,b+g,b+cy-g)
            if len(Q)<3 or area(Q)<.02: continue
            G.setdefault((i//grp,j//grp),[]).append((Q,(i*2+j)%lamp==0 and i%2==0 and abs(area(Q)-(cx-2*g)*(cy-2*g))<.02,(a+cx/2,b+cy/2)))
    F=Matrix(((d[0],n[0],0,o[0]),(d[1],n[1],0,o[1]),(0,0,1,z),(0,0,0,1)))
    for key,L_ in G.items():
        k=K.Kit(); cen=np.mean([c for _,_,c in L_],0)
        for Q,lp,c in L_:
            m=len(Q); v=[(x-cen[0],y-cen[1],0) for x,y in Q]; k.add(v+[(x,y,.02) for x,y,_ in v],[tuple(range(m-1,-1,-1))]+[(i,(i+1)%m,(i+1)%m+m,i+m) for i in range(m)],mat)
            if lp and lamp:
                x,y=c[0]-cen[0],c[1]-cen[1]; r=.075; k.lathe((x,y,-.004),[(r,0),(r+.02,-.003),(r+.02,.004)],M['k_white'],14); k.add([(x+r*math.cos(-6.283*q/12),y+r*math.sin(-6.283*q/12),-.003) for q in range(12)],[tuple(range(12))],'k_lamp')
        a,c,e,h=min(p[0] for Q,_,_ in L_ for p in Q),max(p[0] for Q,_,_ in L_ for p in Q),min(p[1] for Q,_,_ in L_ for p in Q),max(p[1] for Q,_,_ in L_ for p in Q)
        me=k.mesh(f'k_dceil_{f}_{key[0]}_{key[1]}',origin=''); K.put(me,F@Matrix.Translation((cen[0],cen[1],0)),b_,f,'soffit',u,lg='city')
    k=K.Kit(); v=[(p[0]-o[0],p[1]-o[1]) for p in P]; k.prism(v,.021,.05,M['k_seal']); K.put(k.mesh(f'k_dceilb_{f}_{z:.1f}',origin=''),Matrix.Translation((o[0],o[1],z)),b_,f,'soffit',u)
def plate(P,z0,z1,mat,f,k='slab',name='pl',mt=None,u=.5):
    c=np.mean(P,0); q=K.Kit(); q.prism([(x-c[0],y-c[1]) for x,y in P],0,z1-z0,M[mat],M[mt or mat]); return K.put(q.mesh(f'k_d{name}_{f}',origin=''),Matrix.Translation((c[0],c[1],z0)),b_,f,k,u)
# ---------------------------------------------------------------- 구릿빛 상자(북서 모퉁이를 감싼다)
def copper(z0,z1,a,c,f,d=1.35,back=-.25,mod=1.2,row=1.0):
    """a: E1 에서 시작하는 s, c: E2 에서 끝나는 s. 모퉁이를 한 바퀴 감싸는 상자"""
    e1,e2=E[1],E[2]; q=offx(e1,d,e2,d); q=(float(q[0]),float(q[1])); g=.007; mt='k_dcop'; nr=max(1,round((z1-z0)/row)); h=(z1-z0)/nr
    pn=lambda w,h_:K.cached(('dcp',W(w),W(h_),mt),lambda k:k.cas(-w/2,w/2,-h_/2,h_/2,0,mt,.03,.005))
    S=[K.Edge(e1.p(a,back),e1.p(a,d),b_,e1.u(a),e1.u(a)),K.Edge(e1.p(a,d),q,b_,e1.u(a),e1.u1),K.Edge(q,e2.p(c,d),b_,e2.u0,e2.u(c)),K.Edge(e2.p(c,d),e2.p(c,back),b_,e2.u(c),e2.u(c))]
    for e in S:
        n=max(1,round(e.L/mod)); w=e.L/n
        for i in range(n):
            for j in range(nr): K.put(pn(w-g*2,h-2*g),e.mx(w*(i+.5),z0+h*(j+.5)),b_,f,'box',e.u(w*(i+.5)))
    P=[e1.p(a+.04,back),e1.p(a+.04,d-.04),offx(e1,d-.04,e2,d-.04),e2.p(c-.04,d-.04),e2.p(c-.04,back),offx(e1,back,e2,back)]; plate([tuple(map(float,p)) for p in P],z0+.045,z1-.045,'k_seal',f,'box',f'cpc{z0:.0f}')
    R=Matrix.Rotation(-math.pi/2,4,'X'); D=d-back                                                              # 밑판과 윗판
    for e,s0,s1 in((e1,a,e1.L+d-.02),(e2,.30,c)):
        n=max(1,round((s1-s0)/mod)); w=(s1-s0)/n
        for i in range(n):
            for z,r in((z0,R),(z1,R.inverted())): K.put(pn(w-2*g,D-.03-2*g),e.mx(s0+w*(i+.5),z,back+(D-.03)/2)@r,b_,f,'box',e.u(s0+w*(i+.5)))
    for j in range(2):                                                                                       # 밑면 물끊기 홈
        e=S[1+j]; K.put_run(e,f,z0-.012,.02,e.L-.02,lambda L,t0,t1:K.cached(('ddrip',W(L)),lambda k:k.b(-L/2,L/2,-.10,-.07,0,.03,'k_dlin')),'box',2.4)
    return S[2]
# ---------------------------------------------------------------- 변마다
def south(op):
    """E2(창 반복 부분)와 E3"""
    e2,e3,e4=E[2],E[3],E[4]; w=e3.L/20; a2=21.60; w2=(e2.L-a2)/6; ww=1.65; hp=(w-ww)/2
    TS2=(20.72,30.05); FR2=36.25; TS3=(12*w-.27,17*w+.05); cl=lambda f:(lambda s:'k_clear' if s<18 else 'k_glass') if f in op else None
    for f in range(1,NF):
        o=f in op; ter=f in(5,6); R2=R3=[]
        if not o:
            R2=K.rooms(e2,f,30.3,e2.L,depth=5.6) if ter else K.rooms(e2,f,21.2,e2.L,depth=5.6)
            R3=K.rooms(e3,f,4.1,TS3[0]-.1)+K.rooms(e3,f,TS3[1]+.1,e3.L) if ter else K.rooms(e3,f,4.1,e3.L); R3=[(0,4.1,R2[-1][2])]+R3
        # --- E2
        c2=[a2+w2*(i+.5) for i in range(6)]; p2=[a2+w2*i for i in range(1,6)]; pw2=w2-ww
        if ter:
            cw(e2,f,30.05,FR2-.6,'S',R2); cw(e2,f,FR2+.02,e2.L-.62,'S',R2,mod=.82); endpil(e2,f,e2.L-.62,e2.L,'S')
            if o: cw(e2,f,TS2[0]+.6,TS2[1]-.6,'S')
        elif f==9:                                                                      # 띠창 틀이 꺾인 곳을 감싼다
            wins(e2,f,c2[:2],ww,'S',R2); pils(e2,f,p2[:1],pw2,'S'); [K.put(pil(W(q),.05,.36,3.99,th=.22),e2.mx(m,f*FH),b_,f,'panel',e2.u(m)) for q,m in((pw2/2,a2+pw2/4),(.62,27.05))]; cw(e2,f,27.95,e2.L-.05,'S',R2)
        elif f==3: cw(e2,f,a2,e2.L-.02,'S',R2)
        else:
            wins(e2,f,c2,ww,'S',R2); pils(e2,f,p2,pw2,'S'); K.put(pil(pw2/2,.05,.36,3.99,th=.22),e2.mx(a2+pw2/4,f*FH),b_,f,'panel',e2.u(a2)); endpil(e2,f,e2.L-pw2/2,e2.L,'S')
        # --- E3
        c3=[w*(i+.5) for i in range(20)]; G=set(range(20)); CW=[]
        if f==10: G-=set(range(14,20)); CW=[(14*w+.35,e3.L-.55)]
        if f==9: G-={0,1,2}; CW=[(.05,3*w-.35)]
        if ter: G-=set(range(5,20)); CW=[(5*w+hp,TS3[0]+.05),(TS3[1]-.05,e3.L-.10)]
        if f==4: G-=set(range(5,10)); CW=[(5*w+hp,10*w-hp)]
        if f==3: G-=set(range(10)); CW=[(.02,10*w-hp)]
        wins(e3,f,[c3[i] for i in sorted(G)],ww,'S',R3)
        for i in range(1,20):
            if i in G or i-1 in G:
                if f==10 and i==14 or f==9 and i==3: s,q=(i*w-hp-.06,hp*2*.55) if f==10 else (i*w+.27,hp*1.1); K.put(pil(q,.05,.36,3.99,th=.22),e3.mx(s,f*FH),b_,f,'panel',e3.u(s)); continue
                pils(e3,f,[i*w],hp*2,'S')
        if 0 in G: endpil(e3,f,0,hp,'S')
        if 19 in G: endpil(e3,f,e3.L-hp,e3.L,'S')
        for a,c in CW: cw(e3,f,a,c,'S',R3)
        if ter: K.put(pil(.14,.05,.36,3.99,th=.22,mat='k_dbar'),e3.mx(e3.L-.05,f*FH),b_,f,'fin',e3.u(e3.L))
        if o and ter: cw(e3,f,TS3[0]+.6,TS3[1]-.6,'S')
        # --- 튀어나온 층간 띠(E3 에서 E4 로 돌아간다)
        B2,B3=[(a2,e2.L)],[(0,e3.L)]
        if f in(5,7): B2=[(FR2,e2.L)]; B3=[(0,TS3[0]),(TS3[1],e3.L)]
        if f==6: B2=[(30.05,FR2-.6),(FR2,e2.L)]; B3=[(0,TS3[0]),(TS3[1],e3.L)]
        if f in(9,10): B2=[(a2,27.3)]; B3=[(3*w,e3.L)]
        if f==10: B3=[(3*w,14*w-.2)]
        if f==11: B3=[(0,14*w-.2)]
        for a,c in B2: sband(e2,f,a,c)
        for a,c in B3: sband(e3,f,a,c)
    # 튀어나온 띠창 틀 두 개
    t,d=.42,.62; z=9*FH
    for zz in(z-.03,z+FH-.03): bar(e2,9,27.25,e2.L,zz,t,d); bar(e3,9,0,3*w+.10,zz,t,d)
    post(e2,9,27.55,.60,z+.39,z+FH-.03,d); post(e3,9,3*w-.14,.48,z+.39,z+FH-.03,d); z=10*FH; a=14*w-.42; c=e3.L-.12
    for zz in(z-.03,z+FH-.03): bar(e3,10,a,c,zz,t,d)
    post(e3,10,a+.32,.64,z+.39,z+FH-.03,d); post(e3,10,c-.30,.60,z+.39,z+FH-.03,d)
    # 테라스
    for e,(a,c),col in((e2,TS2,0),(e3,TS3,1)):
        if 6 in op: K.terrace(e,a,c,5,1,depth=3.6,col=col,t=.6,mat='k_dfrm'); K.frame(e,a,c,24.-.02,28.02,6,.6,.32,'k_dfrm')
        else: K.terrace(e,a,c,5,2,depth=3.6,col=col,t=.6,mat='k_dfrm')
        s0,s1=a+.6,c-.6; f=5 if 6 in op else 6; z=f*FH                                  # 위 테 바로 아래의 띠 유리와 낮춘 천장
        n=max(1,round((s1-s0)/2.7)); q=(s1-s0)/n
        for i in range(n): K.put(K.glazing(W(q),3,[(2.86,3.40,'v')],i,'k_glass',yg=-.34,vcap=(.04,-.30,'k_dlin'),hcap=(.04,.03,'k_dlin'),blinds=0,opens=0),e.mx(s0+q*(i+.5),z),b_,f,'bay',e.u(s0));
        K.put_soffit(e,s0,s1,-3.6,-.36,z+2.84,f,'k_dfrm',1)
    K.frame(e2,TS2[1]-.6,FR2,20.-.02,28.02,5,.6,.30,'k_dfrm')
    # 유리면과 창 반복면 사이의 세로 테
    for f in range(1,NF): post(e2,f,21.16,.88,f*FH+(.0),(f+1)*FH-.008 if f<11 else 47.98,.40 if f in(5,6) else .46,'k_dpan',back=-.2,row=2.)
def flushes(op):
    """E1 오른쪽과 E2 왼쪽: 세로 줄눈만 보이는 평평한 유리 + 엇갈린 흰 세로판 + 구릿빛 상자, E1 왼쪽 민패널"""
    e1,e2=E[1],E[2]; g0=9.15
    for f in range(1,NF):
        o=f in op; R1=R2=[]
        if not o: R1=K.rooms(e1,f,g0+.05,e1.L); R2=K.rooms(e2,f,0,20.6)
        for e,s0,s1,R in((e1,g0,e1.L,R1),(e2,0,20.72,R2)):
            n=round((s1-s0)/1.2); w=(s1-s0)/n; J=set(); r=rv('fl',e.i,f); j=1+f%2
            while j<n: J.add(j); j+=r.choice([2,2,3,2,3])
            j=0
            while j<n:
                nc=min(3,n-j); c=s0+w*(j+nc/2); q=round(w*nc,1)
                K.put(flushme(q,nc,tuple(i for i in range(nc) if j+nc-i in J),r.randrange(12),'k_clear' if o and(e is e1 or c<18) else 'k_glass',top=4. if f==11 else None,base=0. if f==1 else None,ends='one' if j else 'full'),e.mx(c,f*FH,0,w*nc/q),b_,f,'bay',e.u(c),lit=lit(R,c)); j+=nc
        for e,s,sg in((e1,e1.L-.045,0),(e2,.045,1)): K.put(K.cached(('dcp0',sg,f==11),lambda k:k.cb(-.045,.045,-.25,.02,0,4.,'k_dlin',.004)),e.mx(s,f*FH),b_,f,'fin',e.u(s))
        if o: cw(e1,f,.55,g0-.1,'N',g=lambda s:'k_clear',opens=0,mod=1.2); wall(e1,0,.55,f*FH,(f+1)*FH,f,.55); post(e1,f,g0-.05,.12,f*FH,(f+1)*FH-.01,.03,'k_dlin',back=-.2)
        else: wall(e1,0,g0,f*FH,(f+1)*FH,f,1.02)
    e=copper(42.5,47.6,9.7,14.2,10); K.put(SG.letter('D'),e.mx(2.35,43.95),b_,10,'box',e.u(2.35))                  # 맨 위 상자 긴 면 왼쪽 끝의 붉은 D
    copper(34.8,39.9,10.0,10.7,8); copper(15.2,20.2,9.4,13.8,3); copper(7.4,12.2,10.4,10.2,1)
def endwall(op):
    """E13(그림자 홈이 층마다 난 끝벽)과 어두운 세로 유리, E0(세로 띠창이 난 옆면)"""
    e,e0=E[13],E[0]; s1=7.55
    for f in range(1,NF):
        if f>=2: block(e,f,0,s1,.12,mod=.94)
        else: cw(e,f,0.05,s1,'N',K.rooms(e,f,.6,s1,kinds=('corr',),depth=3.4) if f not in op else [],mod=1.05)
    slot(e,s1+.08,e.L-.04,range(1,NF),2,(lambda c,f:'k_clear' if f in op else 'k_glassd'),yg=-.25)
    for f in range(1,NF): wall(e0,0,1.40,f*FH,(f+1)*FH,f,.7); wall(e0,2.45,e0.L,f*FH,(f+1)*FH,f,.65)
    for f in range(1,NF): angle(e0,E[1],f)
    slot(e0,1.40,2.45,range(1,NF),1,(lambda c,f:'k_clear' if f in op else 'k_glassd'),yg=-.16,R=False)
def north(op):
    """E12(꺾인 짧은 면), E9(탑의 북쪽 면), LW(물러난 아랫벽), E11(튀어나온 윗상자)"""
    e,e9,e11=E[12],E[9],E[11]; pw=1.0; ww=1.90; PC=[1.5+2.9*j for j in range(7)]; end=21.12
    diag=lambda s:20.15+(s+3.6)*(16.25-20.15)/(4.6+3.6)                                 # 5층의 비스듬한 띠(E12)
    for f in range(1,NF):
        o=f in op; lo=f<=7; a0=S0+.05 if lo else .0; R=[] if o else K.rooms(e,f,a0+(.3 if lo else .25),e.L-.35,depth=5.6); g=(lambda s:'k_clear' if s>e.L-18 else 'k_glass') if o else None
        nband(e,f,S0 if lo else .01,end)
        if f in(4,5,6) or f==1: cw(e,f,a0,end if f>1 else e.L-.04,'N',R,g,mod=.967)
        else:
            Cw=[p+1.45 for p in PC[:-1]]+[(PC[-1]+pw/2+end)/2]; Pc=list(PC)
            if lo: Cw=[PC[0]-1.45]+Cw; Pc=[PC[0]-2.9]+Pc
            if f==11:                                                                   # 맨 위층은 창마다 좁은 세로판이 하나 더 있어 박자가 두 배
                for c in Cw: q=ww if c<19 else end-PC[-1]-pw/2; wins(e,f,[c-q/4-.13,c+q/4+.13],W(q/2-.26),'N',R,g,1); pils(e,f,[c],.52,'N')
            else: wins(e,f,Cw[:-1],ww,'N',R,g); wins(e,f,Cw[-1:],W(end-PC[-1]-pw/2),'N',R,g)
            pils(e,f,Pc,pw,'N'); q=(S0+.04,Pc[0]-pw/2) if lo else (.02,PC[0]-pw/2)      # 꺾인 곳의 좁은 첫 창
            wins(e,f,[(q[0]+q[1])/2],W(q[1]-q[0]),'N',R,g,2 if q[1]-q[0]>1.4 else 1)
        if f>=2: block(e,f,end,e.L,.12,mod=1.25)
        if f==4:
            for p in(PC[0]-2.9,PC[0],PC[1]-.35):
                a,c=[diag(p+q)-16-.24 for q in(pw/2,-pw/2)]
                if min(a,c)>.8: K.put(cutpil(pw,.20,.40,0,a,c),e.mx(p,16.),b_,f,'panel',e.u(max(p,0)))
    slant(e,4,(S0+.1,diag(S0+.1)),(4.6,16.2))
    # --- 물러난 아랫벽 + 탑 북쪽 면(한 줄로 이어진다)
    n=18; w=LW.L/n; ww1=1.70; pw1=w-ww1; C9=[2.10,4.78,7.46]
    dl=lambda s:4.+(s-11.9)*4/8.6                                                        # 2층의 비스듬한 띠(LW)
    for f in range(1,NF):
        o=f in op; lo=f<=7; cwf=f in(5,6); R9=[] if o else K.rooms(e9,f,1.62,e9.L-.05,depth=3.4,kinds=('corr','store'),col=False)
        nband(e9,f,0,e9.L)
        if cwf: cw(e9,f,.16,e9.L,'N',R9)
        else:
            block(e9,f,0,C9[0]-ww1/2,.12,mod=1.3,band=False); nb=C9 if f<11 else []; wins(e9,f,nb,ww1,'N',R9)
            if f==11:
                for c in C9: wins(e9,f,[c-ww1/4-.12,c+ww1/4+.12],W(ww1/2-.24),'N',R9,None,1); pils(e9,f,[c],.48,'N')
            sharp(E[8],e9,f); pils(e9,f,[(C9[0]+C9[1])/2,(C9[1]+C9[2])/2],2.68-ww1,'N')
            q=e9.L-C9[2]-ww1/2; K.put(pil(q,.20,.40,3.97,th=.29),e9.mx(e9.L-q/2,f*FH),b_,f,'panel',e9.u(e9.L))
        if not lo: continue
        RL=[] if o else K.rooms(LW,f,.2,LW.L-.3,depth=5.6); nband(LW,f,0,LW.L)
        if cwf: cw(LW,f,0,LW.L-.05,'N',RL)
        elif f==1:
            j=4; wins(LW,f,[w*(i+.5) for i in range(j)],ww1,'N',RL); pils(LW,f,[w*i for i in range(1,j)],pw1,'N'); cw(LW,f,w*j-pw1/2,LW.L-.05,'N',RL,mod=.904); K.put(pil(pw1/2,.20,.40,3.97,th=.29),LW.mx(pw1/4,f*FH),b_,f,'panel',LW.u(0))
            for i in range(j,8):
                s=w*i; a,c=[dl(s+q)-4+.24 for q in(pw1/2,-pw1/2)]
                if s<11.: pils(LW,f,[s],pw1,'N')
                elif max(a,c)<3.4: K.put(cutpil(pw1,.20,0,3.97,max(a,.40),max(c,.40),False),LW.mx(s,4.),b_,f,'panel',LW.u(s))
        else:
            wins(LW,f,[w*(i+.5) for i in range(n)],ww1,'N',RL); pils(LW,f,[w*i for i in range(1,n)],pw1,'N'); K.put(pil(pw1/2,.20,.40,3.97,th=.29),LW.mx(pw1/4,f*FH),b_,f,'panel',LW.u(0)); K.put(pil(pw1/2,.12,.40,3.97,th=.2),LW.mx(LW.L-pw1/4-.1,f*FH),b_,f,'panel',LW.u(LW.L))
    slant(LW,1,(11.6,4.1),(20.5,8.0))
    # --- 윗상자: 옆면, 창 19칸, 밑으로 .9 내려온 끝, 처마 밑
    e10=E[10]; zb=31.1; C=[1.05+2.70*i for i in range(19)]; ww2=1.72; pw2=2.70-ww2
    for f in range(8,NF):
        R=K.rooms(e11,f,.3,e11.L-.4,depth=6.0); nband(e11,f,0,e11.L); K.edge_run(e10,f,'panel',0,e10.L,line='flat',mat='k_dpan',period=1.14); wins(e11,f,C,ww2,'N',R)
        pils(e11,f,[c+1.35 for c in C[:-1]],pw2,'N'); q=C[0]-ww2/2; K.put(pil(q+.14,.12,.40,3.97,th=.2),e11.mx(q/2-.07,f*FH),b_,f,'panel',e11.u(0)); q=C[-1]+ww2/2; K.put(pil(e11.L-q-.06,.12,.40,3.97,th=.2),e11.mx((e11.L+q)/2-.03,f*FH),b_,f,'panel',e11.u(e11.L))
    f=8; wall(e10,0,e10.L,zb,32.,f,1.14,.9)
    for c in C: K.put(K.glazing(ww2,2,[(0,.42,'s'),(.42,.86,'s')],0,'k_span',yg=-.07,vcap=(.05,-.02,'k_mull'),hcap=(.045,.04,'k_mull'),blinds=0,opens=0),e11.mx(c,zb),b_,f,'bay',e11.u(c))
    for c in C[:-1]: K.put(pil(pw2,.20,.0,.86,(),th=.29),e11.mx(c+1.35,zb),b_,f,'panel',e11.u(c))
    for s0,s1 in((-.14,C[0]-ww2/2),(C[-1]+ww2/2,e11.L-.06)): K.put(pil(s1-s0,.12,.0,.86,(),th=.2),e11.mx((s0+s1)/2,zb),b_,f,'panel',e11.u(s0))
    bar(e11,f,0,e11.L,zb-.05,.05,.02,'k_dlin',-.10); P=[tuple(e10.p0),tuple(e10.p1),PU[12],PL[11]]; ceiling([tuple(map(float,p)) for p in P],zb,f,e11.d,None,1.35,1.14,'k_sof',4,4,e11.u(26))
def slant(Ed,f,a,c,h=.42):
    """유리면 위를 비스듬히 지나는 회색 띠"""
    (s0,z0),(s1,z1)=a,c; n=3
    for i in range(n):
        p,q=i/n,(i+1)/n; A,B=(s0+(s1-s0)*p,z0+(z1-z0)*p),(s0+(s1-s0)*q,z0+(z1-z0)*q); L=B[0]-A[0]; dz=B[1]-A[1]
        def fn(k): v=[(x,y,z) for y in(.012,-.08) for x,z in((L/2,-dz/2-h/2),(-L/2,dz/2-h/2),(-L/2,dz/2+h/2),(L/2,-dz/2+h/2))]; k.add(v,[(0,1,2,3)]+[(j,j+4,(j+1)%4+4,(j+1)%4) for j in range(4)],'k_dbar')
        K.put(K.cached(('dsl',W(L),W(dz)),fn),Ed.mx((A[0]+B[0])/2,(A[1]+B[1])/2),b_,f,'fin',Ed.u(max((A[0]+B[0])/2,0)))
def towers(op):
    """도로 쪽 두 탑: E4 튀어나온 가로 턱, E5·E7 납작한 띠, E6 발코니, E8 그림자 홈, 두 탑 모두 5·6층 모퉁이 유리와 세로 띠창"""
    e4,e5,e6,e7,e8=E[4],E[5],E[6],E[7],E[8]; SA=(7.95,9.45); SB=(1.05,2.45); CA=4.15; CB=7.35
    for f in range(1,NF):
        o=f in op; g=f in(5,6); a=CA if g else 0
        # E4
        K.edge_run(e4,f,'panel',a,SA[0],mat='k_dpan',bandon=False,zs=[.34,1.52,2.74,3.98],period=1.3,y=0); K.edge_run(e4,f,'panel',SA[1],e4.L-.11,line='flat',mat='k_dpan',period=1.35); sband(e4,f,0,SA[0])
        if g: cw(e4,f,.14,CA-.06,'S',[(0,9,rl(f,'e4'))] if not o else [],mod=.80); post(e4,f,CA,.12,f*FH+.34,f*FH+3.98,.02,'k_dlin',back=-.2)
        # E5, E7
        K.edge_run(e5,f,'panel',.11,e5.L,line='flat',mat='k_dpan',period=1.36); block(e7,f,0,e7.L,.10,mod=1.2)
        angle(e4,e5,f,.304,3.996,dl=.115); angle(e4,e5,f,0.,.296,dl=.115,mat='k_dbar')      # 뾰족한 모퉁이: 두 면을 .11 씩 비우고 꺾쇠로 덮는다
        # E8
        block(e8,f,0,SB[0],.10,mod=1.05); block(e8,f,SB[1],CB if g else e8.L,.12,mod=1.45)
        if g: R=K.rooms(e8,f,5.0,9.1,depth=3.4,kinds=('corr','store'),col=False) if not o else []; R=R+[(9.0,12.,R[-1][2])] if R else R; cw(e8,f,CB+.10,e8.L-.15,'N',R,mod=.90); post(e8,f,CB+.05,.10,f*FH+.3,f*FH+3.98,.05,'k_mull',back=-.2); nband(e8,f,CB,e8.L); post(e8,f,e8.L-.075,.15,f*FH+.38,f*FH+3.97,.03,'k_dpan',back=-.2)
        # E6: 두 탑 사이. 4~6층 발코니, 아래는 유리, 위는 패널
        if f in(3,4,5):
            z=f*FH; L=e6.L-.5; m=e6.L/2; cw(e6,f,.2,e6.L-.2,'N',[(0,9,rl(f,'e6'))],mod=1.2,opens=0); K.put(K.room('corr',6.4,f%3),e6.mx(m,z),b_,f,'room',e6.u(m),lit=rl(f,'e6'))
            K.put(K.cached(('dbal',W(L)),lambda k:(k.cb(-L/2,L/2,0,1.45,-.30,.30,'k_dpan',.006),k.cb(-L/2,L/2,1.38,1.46,.30,1.0,'k_dpan',.006),k.b(-L/2+.02,L/2-.02,.02,1.36,.30,.33,'k_pave'))),e6.mx(m,z),b_,f,'slab',e6.u(m)); K.put(K.railing(L-.1,.55,3),e6.mx(m,z+1.0,1.40),b_,f,'rail',e6.u(m))
        elif f<3: cw(e6,f,.1,e6.L-.1,'N',[(0,9,rl(f,'e6'))],mod=1.2); nband(e6,f,0,e6.L); K.put(K.room('corr',6.4,f%3),e6.mx(e6.L/2,f*FH),b_,f,'room',e6.u(1),lit=rl(f,'e6'))
        else: K.edge_run(e6,f,'panel',line='flat',mat='k_dpan',period=1.3)
    slot(e4,*SA,range(1,NF),2); slot(e8,*SB,range(1,NF),2)
def rl(f,t): r=rv('rl',f,t); return (r.choice([.6,.9,1.1]),r.choice([.3,.5,.7])) if r.random()<.6 else (.02,.5)
# ---------------------------------------------------------------- 바닥층
def ground():
    e1,e2,e3,e12,e13=E[1],E[2],E[3],E[12],E[13]; T=tuple; f=0; zc=3.55
    pa=offx(e1,-3.73,e2,-3.4); pb=offx(e2,-3.4,e3,-3.4); pc=offx(E[3],-3.4,K.Edge((106.,0),(106.,30)),0); pd=offx(LW,0,K.Edge((106.,0),(106.,30)),0); G=[pa,pb,pc,pd,PL[11],PU[13],PU[0]]; G=[tuple(map(float,p)) for p in G]; GE=K.edges(G,b_)
    plate(G,0,.05,'k_conc',f,'slab','g0'); c=K.inset(G,5.8); q=K.Kit(); m=np.mean(c,0); q.prism([(x-m[0],y-m[1]) for x,y in c],.05,3.9,M['k_dark']); K.put(q.mesh('k_dcore0',origin=''),Matrix.Translation((m[0],m[1],0)),b_,f,'core',.5)
    ceiling(PL,zc,f,e3.d,G,1.35,.9,'k_sof',3,4)
    lob=[(.04,.52,'f'),(.52,2.45,'v'),(2.45,zc,'f')]; lb=dict(rows=lob,opens=0)
    def lobby(e,s0,s1,kinds=('lounge','corr','pantry'),st='N',mod=1.2,r0=0.): R=K.rooms(e,f,s0+.05+r0,s1-.05,kinds=kinds,prob=.9,depth=4.4); cw(e,f,s0,s1,st,R,None,mod,**lb)
    # G0 남서, G1 남쪽: 유리와 돌, 환기 루버
    lobby(GE[0],0,GE[0].L,r0=4.7); L=GE[1].L; x=0
    for ty,q in(('g',8.4),('p',3.2),('g',10.8),('v',3.2),('p',2.4),('g',10.8),('p',2.4),('g',L)):
        a,c=x,min(x+q,L); x=c
        if c-a<.5: break
        if ty=='g': lobby(GE[1],a,c)
        elif ty=='p': wall(GE[1],a,c,.02,zc,f,1.2,1.18,mat='k_stone')
        else: louver(GE[1],a,c,.1,zc)
    wall(GE[2],0,3.2,.02,zc,f,1.2,1.18,mat='k_stone'); lobby(GE[2],3.2,12.8); wall(GE[2],12.8,15.2,.02,zc,f,1.2,1.18,mat='k_stone'); louver(GE[2],15.2,20.,.1,zc); wall(GE[2],20.,GE[2].L,.02,zc,f,1.2,1.18,mat='k_stone')
    # 북쪽: 땅까지 내려온 유리(2층 유리면과 이어진다)
    gr=[(.05,1.33,'v'),(1.33,2.66,'v'),(2.66,3.98,'s')]; R=K.rooms(GE[3],f,.3,GE[3].L-.3,kinds=('lounge','lib','corr','meet'),prob=.7,depth=5.4); cw(GE[3],f,.05,GE[3].L-.05,'N',R,rows=gr,mod=.904,opens=0)
    R=K.rooms(e12,f,S0+.4,e12.L-.4,kinds=('lounge','lib','corr','meet'),prob=.7,depth=5.4); cw(e12,f,S0+.05,e12.L-.04,'N',R,rows=gr,mod=.967,opens=0)
    lobby(e13,.1,e13.L-.05,('corr','lounge'),mod=1.15)
    # 북서 입구: 자동문 한 벌과 유리벽
    e=GE[6]; m=e.L*.52; lobby(e,.1,m-1.8); lobby(e,m+1.8,e.L-.05); K.put(K.door(3.6,2.45,H=zc),e.mx(m,0),b_,f,'bay',e.u(m)); K.put(K.room('corr',3.2,1),e.mx(m,0,-.1,3.6/3.2),b_,f,'room',e.u(m),lit=(1.1,.4))
    # 기둥
    big=lambda e,s,y,w=1.1:K.put(K.column(w,zc,.45,'k_dpan',1.55),e.mx(s,0,y),b_,f,'col',e.u(s))
    for s in(1.3,9.4,17.5,25.6,33.7): big(e2,s,-.80,.9)
    for s in(.6,8.8,17.,25.2,33.4,41.6): big(e3,s,-.85,.9)
    for e,s,y in((e3,53.2,-1.0),(E[4],5.6,-.95),(E[4],8.9,-1.25),(E[6],6.6,-.9),(E[8],1.0,-1.0),(E[8],5.8,-.95),(E[8],9.35,-1.3),(E[9],7.8,-.95),(LW,6.6,-.85),(e1,4.5,-.85),(e1,11.2,-.85),(e1,17.2,-.95)): big(e,s,y,1.15 if e in(E[4],E[8],E[6]) else .95)
    # 처마 밑 선조명: 밤에 바닥과 기둥을 비춘다
    mat('k_dled','#ffe2bd',.5,emit=42); led=K.cached(('dled',),lambda k:(k.b(-.86,.86,-.07,.07,-.012,.02,'k_dlin'),k.quad([(-.82,-.05,-.014),(-.82,.05,-.014),(.82,.05,-.014),(.82,-.05,-.014)],'k_dled')),origin='')
    for e,S,y in((e2,np.arange(5.4,38,4.05),-1.75),(e3,np.arange(4.7,53,4.1),-1.85),(e1,(3.,8.,13.6),1.7),(e1,(2.,7.,13.6),-1.9),(E[4],(2.6,7.8),-1.9),(E[8],(3.4,8.),-1.9),(LW,(3.4,8.4),-1.8),(e13,(4.6,),2.4)):
        for s in S: K.put(led,e.mx(float(s),zc-.002,y),b_,f,'light',e.u(float(s)),lg='city')
    # 벽선의 두꺼운 테(처마 앞턱): 2층 바닥 아래 흰 띠
    def fascia(e,s0,s1,zb=2.98,y=.05,band=True):
        s0+=.26 if e.t0>1.3 and s0<.01 else 0; s1-=.26 if e.t1>1.3 and s1>e.L-.01 else 0; n=max(1,round((s1-s0)/2.7)); w=(s1-s0)/n
        for i in range(n): c=s0+w*(i+.5); K.put(pil(W(w-.012),y,0,W(3.97-zb),(),th=.42,cols=2),e.mx(c,zb),b_,f,'panel',e.u(c))
    fascia(e3,8.62,e3.L)
    for i in(4,5,6,7,8,9): fascia(E[i],0,E[i].L)
    for i in(4,8): angle(E[i],E[i+1],0,2.98,3.97,y=.05,dl=.33)
    fascia(LW,0,13.6)
    ribbon(GE)
def louver(e,s0,s1,z0,z1):
    n=max(1,round((s1-s0)/1.6)); w=(s1-s0)/n; h=z1-z0
    def fn(k):
        k.ring(-w/2,w/2,0,h,.05,-.12,.03,'k_dbar'); k.b(-w/2+.05,w/2-.05,-.13,-.12,.05,h-.05,'k_dark')
        for i in range(int((h-.12)/.09)): z=.07+i*.09; k.add([(-w/2+.05,-.10,z+.07),(w/2-.05,-.10,z+.07),(w/2-.05,.0,z),(-w/2+.05,.0,z)],[(0,3,2,1)],'k_fin')
    for i in range(n): K.put(K.cached(('dlou',W(w),W(h)),fn),e.mx(s0+w*(i+.5),z0),b_,0,'panel',e.u(s0))
def ribbon(GE):
    """광장 쪽 끝을 감싸고 도는 띠 캐노피. 남서쪽은 얇다가 비스듬히 두꺼워진다"""
    e1,e2,e3,e12=E[1],E[2],E[3],E[12]; f=0; zt=4.28; D=2.2; D1=3.3; w_=lambda p:tuple(map(float,p))
    r1=w_(e12.p(15.5,D)); r2=w_(offx(e12,D,e1,D1)); r3=w_(offx(e1,D1,e2,D)); r4=w_(offx(e2,D,e3,D)); r5=w_(e3.p(8.6,D)); IN=[w_(e3.p(8.6,.0)),PU[3],PU[2],PU[1],PU[0],PU[13],w_(e12.p(15.5,0))]
    Ro=[r1,r2,r3,r4,r5]+IN; ceiling(Ro,3.55,1,e1.d,None,1.35,.9,'k_sof',3,4,.02)
    plate(Ro,4.10,4.24,'k_dbar',1,'roof','rib')
    SE=[K.Edge(IN[-1],r1,b_,.75,.75),K.Edge(r1,r2,b_,E[12].u(15),E[12].u1),K.Edge(r2,r3,b_,0,.05),K.Edge(r3,r4,b_,E[2].u0,E[2].u1),K.Edge(r4,r5,b_,E[3].u0,E[3].u(8.6)),K.Edge(r5,IN[0],b_,E[3].u(8.6),E[3].u(8.6))]
    for a,c in zip(SE,SE[1:]): a.t1=c.t0=math.tan(math.atan2(a.d[0]*c.d[1]-a.d[1]*c.d[0],float(a.d@c.d))/2)      # 모서리 덮개를 연귀로 잇는다
    def lo(i,s): return 3.50 if i in(0,1,2) else 2.98 if i>=4 else 3.50-.52*min(max((s-14.2)/4.0,0),1)
    for i,e in enumerate(SE):
        n=max(1,round(e.L/1.35)); w=e.L/n
        for j in range(n):
            a,c=lo(i,w*j),lo(i,w*(j+1)); m=w*(j+.5)                                     # 밖에서 왼쪽 끝 높이 a, 오른쪽 끝 높이 c
            def fn(k):
                g=.005; x0,x1=-w/2+g,w/2-g; v=[(x1,0,a),(x0,0,c),(x0,0,zt),(x1,0,zt)]; ch=.006; v2=[(x1-ch,ch*0+.004,a+ch),(x0+ch,.004,c+ch),(x0+ch,.004,zt-ch),(x1-ch,.004,zt-ch)]; bk=[(x,-.30,z) for x,_,z in v]
                k.add([(x,y-3.0*0,z-3.0) for x,y,z in v2+v+bk],[(3,2,1,0)[::-1]]+[(q+4,(q+1)%4+4,(q+1)%4,q) for q in range(4)]+[(q+8,(q+1)%4+8,(q+1)%4+4,q+4) for q in range(4)],'k_dpan')
            K.put(K.cached(('drib',W(w),W(a),W(c)),fn),e.mx(m,3.0),b_,1,'roof',e.u(m))
        K.put_run(e,1,zt-.01,0,e.L,lambda L,t0,t1:K.cached(('dribc',W(L),W(t0),W(t1)),lambda k:k.ext([(-.26,0),(.018,0),(.018,.045),(-.26,.075)],-L/2+.003,L/2-.003,'k_alu2',t0,t1)),'roof',2.7)
    for e,s,y in((SE[1],2.5,-.7),(SE[2],1.4,-1.),(SE[2],7.6,-1.),(SE[2],13.8,-1.),(SE[2],SE[2].L-1.2,-1.)): K.put(K.round_col(.20,3.55,'k_alu2',3.6),e.mx(s,0,y),b_,0,'col',e.u(s))
# ---------------------------------------------------------------- 옥상
def louvers(Ed,z,H,f=12,seg=3.2,pitch=.28):
    """옥상 설비 가림막: 가로 각관을 촘촘히 댄 벽. 아래에서 올려다봐도 반쯤 가린다"""
    n=max(1,round(Ed.L/seg)); w=Ed.L/n
    def fn(k):
        for x in(-w/2+.035,w/2-.035): k.b(x-.035,x+.035,-.15,-.03,0,H,'k_steel')
        for x in(-w/6,w/6): k.b(x-.02,x+.02,-.09,-.03,.1,H-.05,'k_steel')
        for a in(.06,H*.5,H-.05): k.b(-w/2+.07,w/2-.07,-.14,-.04,a-.05,a+.05,'k_steel')
        for i in range(int((H-.12)/pitch)): a=.12+i*pitch; k.b(-w/2+.004,w/2-.004,-.03,.035,a,a+pitch*.42,'k_steel')
    for i in range(n): c=w*(i+.5); K.put(K.cached(('dlvr',W(w),H,pitch),fn),Ed.mx(c,z),b_,f,'roof',Ed.u(c))
def pbox(P,z0,z1,f=12,mat='k_dpan',top='k_dbar',doors=()):
    """옥상 구조물(패널로 싼 네모 상자)"""
    e=K.edges(P,b_); plate(K.inset(P,.10),z0,z1-.05,'k_seal',f,'roof',f'pb{int(P[0][0]*10)}'); plate(K.inset(P,-.06),z1-.02,z1+.10,top,f,'roof',f'pt{int(P[0][0]*10)}')
    for q in e: wall(q,0,q.L,z0,z1,f,1.2,1.25,k='roof')
    for i,s in doors:
        q=e[i]; K.put(K.cached(('dsdoor',),lambda k:(k.ring(-.55,.55,0,2.2,.06,-.02,.05,'k_dlin'),k.cb(-.49,.49,-.01,.03,.02,2.14,'k_dbar',.004),k.cb(.34,.42,.03,.08,1.0,1.03,'k_sus',.003),k.cb(-.75,.75,0,.9,2.38,2.46,'k_dbar',.005),k.lathe((0,.12,2.30),[(.09,0),(.09,.08),(.001,.08)],M['k_lampc'],12))),q.mx(s,z0),b_,f,'roof',.5)
def top(op):
    e2,e3,e4,e7,e8,e9,e11,e12,e13=[E[i] for i in(2,3,4,7,8,9,11,12,13)]; f=NF; z=TOP; zr=z+.12
    # 난간벽: 남쪽은 튀어나온 띠, 나머지는 납작한 띠
    def para(e,h=1.95,line=True,y=0.):
        if line: K.put_run(e,f,z-.02,0,e.L,lambda L,a,c:K.flatband(L,.36,'k_dbar',a,c),'roof',2.7)
        z0=z+(.34 if line else 0); wall_(e,z0,z+h,f,y); cap(e,z+h)
    def wall_(e,z0,z1,f,y):
        a,c=.11 if e.t0>1.3 else -(y*e.t0),e.L-.11 if e.t1>1.3 else e.L+y*e.t1; n=max(1,round((c-a)/2.7)); w=(c-a)/n; zs=[0,(z1-z0)*.52,z1-z0]
        for i in range(n): q=round(w,1); s=a+w*(i+.5); K.put(K.panels(q,max(1,round(q/.92)),zs,'k_dpan'),e.mx(s,z0,y,w/q),b_,f,'roof',e.u(s))
        K.put_run(e,f,z,0,e.L,lambda L,a,c:K.cached(('dpin',W(L),W(z1),W(a),W(c)),lambda k:k.ext([(-.34,0),(-.14,0),(-.14,z1-z-.01),(-.34,z1-z-.01)],-L/2,L/2,'k_dpan',a,c)),'roof',12.)
    def cap(e,zz): K.put_run(e,f,zz,0,e.L,lambda L,a,c:K.cached(('dcap',W(L),W(a),W(c)),lambda k:k.ext([(-.36,-.07),(-.35,-.07),(-.35,-.004),(.012,-.004),(.012,-.06),(.026,-.06),(.03,-.055),(.03,.028),(.022,.036),(-.352,.012),(-.36,.004)],-L/2+.004,L/2-.004,'k_alu2',a,c)),'roof',2.7)
    for e in(e2,e3): K.put_run(e,f,z-.02,0,e.L,lambda L,a,c:K.band(L,.34,.14,'k_dbar',a,c),'roof',2.727); wall_(e,z+.32,z+1.95,f,0.); cap(e,z+1.95)
    for i in(4,5,6,7,8,9,12): para(E[i])
    for i in(4,8): angle(E[i],E[i+1],f,.345,1.95,dl=.115)
    for i in(13,): para(E[i],1.95,True)
    for i in(0,1): para(E[i],1.95,False)
    para(E[10],1.20); para(e11,1.20)
    plate(K.inset(PU,.3),z-.23,zr,'k_roof',f,'slab','roof')
    # 초화 띠, 나무 데크, 배수구, 피뢰침
    def sed(e,s0,s1,y0,y1):
        L=s1-s0; D=y1-y0; K.put(K.cached(('dsed',W(L),W(D)),lambda k:(k.cb(-L/2,L/2,-D/2,D/2,0,.10,'k_galv',.006),k.b(-L/2+.03,L/2-.03,-D/2+.03,D/2-.03,.08,.16,'k_sedum')),origin=''),e.mx((s0+s1)/2,zr,(y0+y1)/2),b_,f,'roof',e.u((s0+s1)/2))
    sed(e2,16.6,36.4,-5.6,-.9); sed(e3,35.2,50.5,-3.6,-.9); sed(e12,2.,6.4,-4.4,-.9)
    def sedp(P,n):                                                                    # 탑 위의 비뚤어진 초화 바닥
        P=K.inset([tuple(map(float,q)) for q in P],1.15); plate(P,zr,zr+.10,'k_galv',f,'roof',n); plate(K.inset(P,.05),zr+.08,zr+.17,'k_sedum',f,'roof',n+'g')
    sedp([PU[7],PU[8],PU[9],PU[10],(113.,28.)],'sa'); sedp([(105.5,1.6),PU[4],PU[5],PU[6]],'sb')
    def deck(e,s0,s1,y0,y1): L=s1-s0; D=y1-y0; K.put(K.cached(('ddk',W(L),W(D)),lambda k:[k.cb(-L/2,L/2,-D/2+i*.145,-D/2+i*.145+.137,.05,.08,'k_deck',.004) for i in range(int(D/.145))]+[k.b(x-.03,x+.03,-D/2,D/2,0,.05,'k_steel') for x in np.arange(-L/2+.3,L/2,1.5)],origin=''),e.mx((s0+s1)/2,zr,(y0+y1)/2),b_,f,'roof',e.u((s0+s1)/2))
    deck(e3,34.4,48.,-11.8,-3.9); deck(e2,18.6,35.4,-8.8,-5.7); F=K.furniture(); r=rv('rf')
    for e,s,y in((e3,36.5,-7),(e3,39.6,-9.),(e3,43.,-6.2),(e3,46.,-9.4),(e2,21.5,-7.2),(e2,27.,-7.4),(e2,32.,-7.)): K.put(F[r.choice([0,1,2,2])],e.mx(s,zr+.08,y)@Matrix.Rotation(r.uniform(-.2,.2),4,'Z'),b_,f,'rail',e.u(s))
    for e,S in((e3,(4,14,24,38,50)),(e2,(5,16,28)),(e11,(6,18,30,42)),(e12,(8,16)),(e8,(5,))):
        for s in S: K.put(K.cached(('ddr',),lambda k:k.lathe((0,0,0),[(.16,0),(.16,.015),(.12,.02),(.10,.09),(.03,.11),(.001,.11)],M['k_flash'],16),True,''),e.mx(s,zr,-.62),b_,f,'roof',e.u(s))
    for e,s,h in((e3,24.,3.),(e3,46.,3.),(e3,54.,3.4),(e2,2.,3.),(e11,2.,3.2),(e11,17.,3.),(e11,31.,3.),(e12,20.5,3.),(e8,10.4,3.)): K.put(K.mast(h),e.mx(s,z+(1.2 if e is e11 else 1.95),-.25),b_,f,'roof',e.u(s))
    # 큰 태양광 차양: 남쪽 변과 나란히. 북쪽이 높다
    n=np.array(e3.n); o=e3.p(8.0,-13.2); mx=Matrix(((e3.d[0],-n[0],0,o[0]),(e3.d[1],-n[1],0,o[1]),(0,0,1,zr),(0,0,0,1))); K.pv(mx,10,4,b_,f,6.6,5.75,(4.0,3.55),.5)
    # 그 아래 설비: 냉각탑 두 줄, 가림 루버 상자, 기계실, 북쪽 루버
    H=6.9; q=[tuple(e3.p(s,y)) for s,y in((-.6,-1.75),(33.4,-1.75),(33.4,-9.4),(1.6,-9.4))]
    for i,e in enumerate(K.edges(q,b_)):
        if i==2: continue
        louvers(e,zr,H)
    ft=lambda L_:K.cached(('dcfr',W(L_)),lambda k:([k.cb(-L_/2,L_/2,y-.08,y+.08,1.70,1.90,'k_steel',.005) for y in(-1.5,1.5)],[k.cb(x-.07,x+.07,y-.07,y+.07,0,1.70,'k_steel',.004) for x in np.linspace(-L_/2+.2,L_/2-.2,5) for y in(-1.5,1.5)],[k.cb(x-.05,x+.05,-1.5,1.5,1.74,1.86,'k_steel',.004) for x in np.linspace(-L_/2+.2,L_/2-.2,7)]),origin='')
    for a in(2.4,19.):
        K.put(ft(12.6),e3.mx(a+6.3,zr,-5.6),b_,f,'roof',.5)
        for i in range(3): K.put(K.cooling(3.9,3.7,4.5),e3.mx(a+2.1+i*4.15,zr+1.90,-5.6),b_,f,'roof',.5)
    for a,c,q in((.2,8.2,0),(16.6,8.4,1),(16.6,8.2,0),(33.,8.4,1)):                      # 가림 루버를 받치는 굵은 대각재와 기둥
        g=e3.mx(a+(c/2 if q==0 else -c/2),zr,-2.02); K.put(K.cached(('dbrc',W(c),q),lambda k:(k.rod((-c/2 if q else c/2,0,.1),(c/2 if q else -c/2,0,6.7),.10,M['k_steel'],8),k.rod((-c/2,0,0),(-c/2,0,6.8),.09,M['k_steel'],8),k.rod((c/2,0,0),(c/2,0,6.8),.09,M['k_steel'],8)),True,''),g,b_,f,'roof',.5)
    def odu(k):                                                                        # 2팬 실외기
        k.cb(-.62,.62,-.38,.38,.10,1.68,'k_white',.012); [k.cb(x-.05,x+.05,-.36,.36,0,.10,'k_steel',.004) for x in(-.5,.5)]; k.b(-.56,.56,.381,.384,.5,1.6,'k_dark'); [k.b(-.56,.56,.384,.392,z,z+.012,'k_galv') for z in np.arange(.52,1.6,.05)]
        for x in(-.31,.31): k.lathe((x,0,1.68),[(.27,0),(.27,.05),(.25,.05),(.24,.01)],M['k_fin'],20); k.cyl((x,0,1.69),.235,.005,M['k_dark'],18); k.cyl((x,0,1.70),.06,.02,M['k_fin'],10); [k.rod((x,0,1.73),(x+.26*math.cos(a),.26*math.sin(a),1.73),.005,M['k_fin'],4) for a in np.arange(0,6.28,.52)]
    for i in range(9): K.put(K.cached(('dodu',),odu,True,''),e2.mx(20.2+i*1.5,zr+.12,-11.6),b_,f,'roof',e2.u(20+i))
    for i in range(9): K.put(K.cached(('dodu',),odu,True,''),e2.mx(20.2+i*1.5,zr+.12,-13.0),b_,f,'roof',e2.u(20+i))
    K.put(K.cached(('doduf',),lambda k:[k.cb(-6.9,6.9,y-.06,y+.06,0,.12,'k_galv',.004) for y in(-.95,-.45,.45,.95)],origin=''),e2.mx(26.2,zr,-12.3),b_,f,'roof',.3)
    for s,y,L_ in((9.,-22.,9.),(18.,-24.,7.)):                                            # 덕트
        K.put(K.cached(('dduct',L_),lambda k:([k.cb(-L_/2+i*1.2+.01,-L_/2+(i+1)*1.2-.01,-.45,.45,.45,1.15,'k_galv',.008) for i in range(int(L_/1.2))],[k.cb(-L_/2+i*1.2-.02,-L_/2+i*1.2+.02,-.49,.49,.41,1.19,'k_galv',.004) for i in range(int(L_/1.2)+1)],[k.cb(x-.03,x+.03,-.4,.4,0,.45,'k_steel',.003) for x in np.arange(-L_/2+.5,L_/2,1.8)]),origin=''),e3.mx(s,zr,y),b_,f,'roof',.5)
    for s in(15.8,30.): K.put(K.vent(),e3.mx(s,zr,-11.),b_,f,'roof',.5)
    for y in(-3.1,-8.9):                                                              # 배관
        K.put(K.cached(('dpipe',),lambda k:([k.rod((-13.,a,.55),(13.,a,.55),.11,M['k_galv'],12) for a in(-.18,.18)],[k.cb(x-.03,x+.03,-.35,.35,0,.44,'k_steel',.003) for x in np.arange(-12.5,13,2.5)]),True,''),e3.mx(16.5,zr,y),b_,f,'roof',.5)
    Q=[tuple(e3.p(s,y)) for s,y in((34.2,-12.),(46.9,-12.),(46.9,-25.),(34.2,-25.))]; pbox(Q,zr,53.3,doors=((0,6.8),(1,4.),(1,9.))); e=K.edges(Q,b_)[0]
    for s in(1.4,10.6): K.put(K.cached(('dlv',),lambda k:(k.ring(-.4,.4,0,.35,.04,-.02,.04,'k_dlin'),k.b(-.36,.36,-.01,.0,.04,.31,'k_dark'))),e.mx(s,51.6),b_,f,'roof',.5)
    e=e11; nn=K.Edge(e.p(17.,-2.0),e.p(48.,-2.0),b_,e.u(17),e.u(48)); louvers(nn,zr,6.6)
    a,c=e3.p(48.6,-12.),e3.p(48.6,-27.)                                                # 동쪽 끝의 밝은 철골 틀과 난간
    fr=K.Edge(a,c,b_,.5,.5); K.put(K.cached(('dfrm',W(fr.L)),lambda k:([k.rod((x,0,0),(x,0,6.0+(-x/fr.L+.5)*1.7*0),.075,M['k_white'],10) for x in np.linspace(-fr.L/2,fr.L/2,5)],k.rod((-fr.L/2,0,5.9),(fr.L/2,0,5.9),.06,M['k_white'],8),k.rod((-fr.L/2,0,3.),(fr.L/2,0,3.),.04,M['k_white'],8)),True,''),fr.mx(fr.L/2,zr),b_,f,'pv',.5); K.put(K.railing(fr.L,1.1,4),fr.mx(fr.L/2,zr,.9),b_,f,'rail',.5)
    # 북서쪽 태양광 두 벌과 사이의 벽
    p=np.array(e2.p(4.4,-1.35)); d=np.array(e2.d); nn=-np.array(e2.n); mx=lambda p,d,n:Matrix(((d[0],n[0],0,p[0]),(d[1],n[1],0,p[1]),(0,0,1,zr),(0,0,0,1))); K.pv(mx(p,d,nn),3,4,b_,f,11.8,2.05,(4.2,3.8),.1)
    d=-np.array(e12.d); nn=np.array(e12.n); p=np.array(e12.p(18.4,-9.9)); K.pv(mx(p,d,nn),3,2,b_,f,5.2,1.35,(4.3,4.3),.8)
    q=K.Edge((47.3,29.6),(56.4,23.6),b_,.1,.1); w=K.edges([tuple(q.p(0)),tuple(q.p(q.L)),tuple(q.p(q.L,-4.6)),tuple(q.p(0,-4.6))],b_); pbox([tuple(k.p0) for k in w],zr,51.9,doors=((0,2.2),)); K.put(K.vent(),e12.mx(5.,zr,-5.),b_,f,'roof',.5); K.put(K.vent(),e8.mx(5.,zr,-12.),b_,f,'roof',.5)
# ---------------------------------------------------------------- 층 바닥판과 속통
def body(op):
    e2,e3,e12=E[2],E[3],E[12]; low=[PU[2],PU[3],(111.,1.35),(111.,28.3),PL[11],PU[13]]; up=[PU[2],PU[3],(111.,1.35),(111.,30.6),PU[12],PU[13]]
    for f in range(1,NF):
        K.slab(PU if f>=8 else PL,f*FH,b_,f,.22)
        if f in op: continue
        c=K.inset(up if f>=8 else low,7.4); q=K.Kit(); m=np.mean(c,0); q.prism([(x-m[0],y-m[1]) for x,y in c],.36,FH-.02,M['k_dark']); K.put(q.mesh(f'k_dcore{f}',origin=''),Matrix.Translation((m[0],m[1],f*FH)),b_,f,'core',.5)
def build(open_floors=()):
    op=set(open_floors); mats(); setup(); body(op); south(op); flushes(op); endwall(op); north(op); towers(op); ground(); top(op)
