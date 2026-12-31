"""A동(연구지원동). 앞이 들린 은색 상부 매스 + 석재 띠 매스와 탑 + 푸른 유리 상자 + 붉은 상자 + 저층 강당 + 유리 로비홀 + 원형 구멍 캐노피
===============================================================================
[치수의 근거] 사진 넉 장(jl_12, jl_13, kei_00, sci_18)의 대응점 110개로 카메라와 건물 치수를 함께 역산했다. 가로는 OSM 외곽선, 세로는 B동 층고(4.0 m)에 맞췄다.
  좌표는 lib.st (s=뒤쪽으로, t=광장 쪽으로). 상부 매스는 폭 21.1 m (t -6.3..14.8). 예전 모형의 t -12..14 는 사진·외곽선과 맞지 않아 바로잡았다
[층] 사람이 부르는 층수 n. 1층 0, 2층 5.0, 3층 16, 4층 20, 5층 24, 6층 28, 7층 32, 8층 36, 9층 40, 지붕 44 (바닥 구조 높이). 마감은 +.35
  floor_z(n)  마감 바닥의 월드 높이.  frame(n)  층 로컬 → 월드 행렬
     x=0 앞면 유리(s=-1.72), +x 는 +s. y=0 오른쪽 벽의 바깥면(t=-6.3), +y 는 +t, 왼쪽 벽 바깥면은 y=WID(21.1). z=0 마감 바닥
     쓸 수 있는 안쪽: x .2~54, y .1~20.05, z 0~3.6 (앞쪽 x 0~2 는 왼쪽 유리가 y=20.4 로 물러나 있다)
     8층은 양쪽이 모두 밖이다. 6층 오른쪽은 x 7.8 부터 유리 상자와 맞닿은 칸막이벽이고, 실제 6층은 x 26 뒤로 아랫면이 비스듬히 올라가 바닥이 없다.
     그래서 6층을 여는 동안에만 바닥을 x 54.6 까지 잇고 그 아래와 광장 쪽을 처마와 유리로 막는다(붉은 상자 옆 빈 곳의 6층 높이가 메워진다)
  windows(n,'R'|'L')  그 층의 옆 창 목록 [(x0,x1,z0,z1)] (층 로컬. R=오른쪽 y=0, L=왼쪽)
  lobby_frame()  로비홀 로컬: x=0 출입구 유리(s=41, 캐노피 쪽), +x 는 +s, y=0 건물 쪽 벽(t=12.95), y=17 광장 쪽 유리(t=30), z=0 바닥(월드 .03). 크기는 LOBBY(길이 28, 폭 17, 천장 16.7)
[build(open_floors)] 층수(6, 8 등)를 받으면 그 층의 앞 54 m 를 비운다(맑은 유리와 외벽, 바닥판만). 1 을 넣으면 로비홀을 비운다(바닥, 맑은 유리벽, 천창 지붕만 남고 기둥·안쪽 벽·등은 뺀다)
"""
from lib import *
import facade as K, signs as SG
b='A'
S0,S1=-2.3,71.5; T0,T1=-6.3,14.8; WID=T1-T0; GS,GT=-1.72,14.1            # 상부 매스 외곽, 앞 유리면(s), 왼쪽으로 돌아간 유리면(t)
LOBBY=dict(L=28.,W=17.,H=16.7,s0=41.05,t0=12.95,t1=30.)
RZ=[(-2.3,49.4),(5,49.3),(10,49.35),(16,49.65),(22,50.05),(30,50.6),(38,51.1),(46.6,51.5),(52,51.05),(60,50.3),(71.5,49.0)]      # 지붕선
UZ=[(-2.3,27.2),(23.9,27.2),(39.9,34.8),(71.5,34.8)]                       # 아랫면
roofz=lambda s:float(np.interp(s,*zip(*RZ))); under=lambda s:float(np.interp(s,*zip(*UZ)))
def base_z(n): return {1:0.,2:5.}.get(n,4.*(n+1))
def floor_z(n): return base_z(n)+(.35 if n>2 else 0.)
def _fr(s,t,z): x,y=st(s,t); return Matrix.Translation((x,y,z))@Matrix.Rotation(ANG,4,'Z')
def frame(n): return _fr(GS,T0,floor_z(n))
def lobby_frame(): return _fr(LOBBY['s0'],LOBBY['t0'],.03)
# 옆 창의 시작 위치(s)와 높이. 사진에서 읽은 값
SW=.78
LM=[7.03+1.5739*i for i in range(24)]+[52.52,54.02,55.62,57.92,59.42,61.02,62.62,64.82,66.42,67.92]
LBIG=(46.4,50.2); RBIG=(47.0,50.1)
LL2=[7.82,9.42,11.12,12.72,15.92,17.52,19.12,20.62,23.82]; LL1=[25.32,26.92,28.52,31.62]                                                             # 아래 줄: 두 층 높이, 한 층 높이
RM=[2.7,4.35,6.8,8.4,10.0,11.6,13.2,14.8,16.4,18.0,19.65,21.3,22.9,24.5,26.05,27.7,29.3,35.7,63.5,67.35,69.0]
LU=[7.0,11.8,13.4,24.4,26.0,27.55,29.15,41.7,43.2,46.3,47.8,49.4,57.85,59.45,64.85,66.35,67.85]; RU=[2.7,4.35,6.8,19.6,27.6,29.2,35.6,63.5,67.35,69.0]    # 난간벽의 뚫린 홈
def windows(n,side):
    o=[]
    z0,z1={6:(.5,3.65),7:(.4,3.7),8:(.05,3.65),9:(.4,3.75)}.get(n,(0,0))
    if side=='L': o=[(s,s+SW) for s in {6:LL2,7:LL2+LL1,8:LM,9:LM}.get(n,[])]+([LBIG] if n in(8,9) else [])
    else: o=[(s,s+SW) for s in RM]+[RBIG] if n in(8,9) else []
    return [(a-GS,c-GS,z0,z1) for a,c in sorted(o)]
# ---------------------------------------------------------------- 재질
def mats():
    K.mats()
    if 'a_alu' in M:
        try: M['a_alu'].name; return
        except ReferenceError:
            for q in[q for q in M if q[:2]=='a_']: del M[q]
    K.metal('a_alu','#bcbfc0',.38,.6,jit=.022,tilt=.0055,wave=.0045,streak=.05); K.metal('a_white','#cfd0ce',.38,.42,jit=.016,tilt=.0055,streak=.045)       # 상부 매스, 저층부의 밝은 패널
    K.metal('a_red','#a47f79',.42,.4,jit=.03,tilt=.010,streak=.10); K.metal('a_col','#c3c1bb',.30,.6,jit=.02,tilt=.004,wave=.002,streak=.06)               # 붉은 상자, 둥근 기둥
    K.metal('a_sof','#b9bab8',.30,.6,jit=.03,tilt=.012,wave=.010,streak=0); K.metal('a_trim','#d2d2cf',.32,.6,jit=.01,streak=0)                             # 처마 골판, 모서리 마감
    m=mat('a_stone','#c6beb3',.6); N,p=nt(m); h=K._hash(N); o=N.n('ShaderNodeTexCoord').outputs['Object']; sp=N.ramp(N.noise(o,55.,3.,.7),[(.3,.80),(.5,1.),(.72,1.10)])
    v=N.n('ShaderNodeVectorMath',{'operation':'MULTIPLY'},i0=K._vm(N,'ADD',o,K._vm(N,'SCALE',N.n('ShaderNodeCombineXYZ',i0=h[0],i1=h[1],i2=h[2]).outputs[0],sc=50.))); v.inputs[1].default_value=(3.2,3.2,.5); gr=N.ramp(N.noise(v.outputs[0],1.6,4.),[(.3,.94),(.7,1.045)])      # 세로로 흐르는 옅은 결
    N.t.links.new(K._vm(N,'MULTIPLY',K._vm(N,'MULTIPLY',N.mix(h[0],hexc('#cac3b9'),hexc('#c0b8ad')),sp),gr),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=.12,Distance=.002,Height=N.noise(o,95.,3.)).outputs[0],p.inputs['Normal'])
    from assets import pbr; pbr('a_sedum','leafy_grass',2.6,rough=1.,bump=2.,sat=.8,val=.72)
    m=mat('a_floor','#b3aca3',.10,spec=.5); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; N.t.links.new(N.ramp(N.noise(o,75.,2.,.8),[(.32,'#8d857c'),(.5,'#bdb6ad'),(.7,'#d6d0c8')]),p.inputs['Base Color'])
    mat('a_ceil','#e9e7e3',.7); mat('a_brown','#54443b',.6); mat('a_grav','#4b4946',.95); mat('a_in','#c9c6c0',.85); mat('a_lamp','#fff0dc',.5,emit=210); mat('a_down','#ffeeda',.5,emit=60); mat('a_up','#ffe9d0',.5,emit=650); K.furniture()
# ---------------------------------------------------------------- 도형: 패널로 나눈 벽
def ins(P,d):
    """볼록 다각형(반시계)을 안쪽으로 d 만큼 줄인다"""
    P=[p for i,p in enumerate(P) if abs(p[0]-P[i-1][0])+abs(p[1]-P[i-1][1])>.03]; n=len(P)
    if n<3: return None
    if sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n))/2<.012: return None
    L=[]
    for i in range(n): a,c=P[i],P[(i+1)%n]; dx,dz=c[0]-a[0],c[1]-a[1]; l=math.hypot(dx,dz); nx,nz=-dz/l,dx/l; L.append((a[0]+nx*d,a[1]+nz*d,dx/l,dz/l))
    o=[]
    for i in range(n):
        x0,z0,u,v=L[i-1]; x1,z1,p,q=L[i]; D=u*q-v*p
        if abs(D)<1e-5: o.append((x1,z1)); continue
        t=((x1-x0)*q-(z1-z0)*p)/D; o.append((x0+u*t,z0+v*t))
    return o if all((o[(i+1)%n][0]-o[i][0])*L[i][2]+(o[(i+1)%n][1]-o[i][1])*L[i][3]>0 for i in range(n)) else None
def good(P,gap=.013,ch=.004): Q,R=ins(P,gap/2),ins(P,gap/2+ch); return bool(Q and R and len(Q)==len(R))
def clip(P,A,B):
    """직선 A→B 의 왼쪽만 남긴다"""
    f=lambda p:(B[0]-A[0])*(p[1]-A[1])-(B[1]-A[1])*(p[0]-A[0]); o=[]
    for i in range(len(P)):
        p,q=P[i-1],P[i]; a,c=f(p),f(q)
        if (a>=0)!=(c>=0): t=a/(a-c); o.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
        if c>=0: o.append(q)
    return o
def cass(k,P,fn,m,gap=.013,th=.035,ch=.004,back=True):
    """다각형 금속판 한 장. P 는 (a,z) 반시계, fn(a,z,y) → 로컬 좌표"""
    Q=ins(P,gap/2); R=ins(P,gap/2+ch)
    if not Q or not R or len(Q)!=len(R): return
    n=len(Q); vs=[fn(*p,0.) for p in R]+[fn(*p,-ch) for p in Q]+[fn(*p,-th) for p in Q]
    k.add(vs,[tuple(range(n))]+[(i+n*j,i+n*(j+1),(i+1)%n+n*(j+1),(i+1)%n+n*j) for j in(0,1) for i in range(n)],m)
    if back: k.add([fn(*p,-.02) for p in P],[tuple(range(len(P)))],'k_seal'); k.add([fn(*p,-.13) for p in P],[tuple(range(len(P)))],'a_in')
EI=[0]
def F(side,p,q0,q1,u0=0.,u1=1.):
    """매스의 한 면 → Edge. 'f' 앞(-s)을 보는 면 s=p, t=q0→q1(큰 값에서 작은 값) · 'b' 뒤(+s) · 'l' 광장(+t)쪽 t=p, s=q0→q1(큰 값에서) · 'r' 주차장(-t)쪽. E.A(좌표)=변 위의 거리"""
    P={'f':((p,q0),(p,q1)),'b':((p,q0),(p,q1)),'l':((q0,p),(q1,p)),'r':((q0,p),(q1,p))}[side]; EI[0]+=1; E=K.Edge(st(*P[0]),st(*P[1]),b,u0,u1,0,0,EI[0]); sg=-1 if side in 'fl' else 1; E.A=lambda c:(c-q0)*sg; E.C=lambda a:q0+a*sg; return E
def ed(p,q,u0=0.,u1=1.): EI[0]+=1; E=K.Edge(st(*p),st(*q),b,u0,u1,0,0,EI[0]); return E
def fl(z): return int(z//4)
def wall(E,a0,a1,rows,mat='a_alu',holes=(),top=None,bot=None,mod=.81,g0=None,y=0.,grp=2,k='panel',poly=None,gap=.013,fz=None,back=True):
    """패널로 나눈 벽. rows 가로 줄눈 높이, holes [(a0,a1,z0,z1)], top/bot 꺾은선 [(a,z)], mod 세로 줄눈 간격, g0 줄눈의 기준점, grp 한 물체에 묶는 칸 수
    poly=(z 목록, 왼쪽 a 목록, 오른쪽 a 목록): 비스듬한 모서리를 가진 큰 구멍. 한 물체 = grp 칸 x 한 층"""
    g0=a0 if g0 is None else g0; G={}; kk=[q[0] for f in(top,bot) if f for q in f]; ip=lambda f,a:float(np.interp(a,*zip(*f)))
    for z0,z1 in zip(rows,rows[1:]):
        H=[h for h in holes if h[2]<z1-.02 and h[3]>z0+.02]; zm=(z0+z1)/2
        fx=sorted(set([a0,a1]+[q for q in kk if a0<q<a1]+[max(a0,min(a1,q)) for h in H for q in h[:2]])); X=[]
        for p,q in zip(fx,fx[1:]):
            if q-p<.02: continue
            i0=math.ceil((p-g0)/mod-.28); X.append(p); i=i0
            while g0+i*mod<q-.28*mod:
                if g0+i*mod>p+.28*mod: X.append(g0+i*mod)
                i+=1
        X.append(fx[-1])
        for p,q in zip(X,X[1:]):
            h=next((h for h in H if h[0]<=(p+q)/2<=h[1]),None); Z=[(z0,z1)] if not h else [(z0,h[2]),(h[3],z1)]
            for c,d in Z:
                if d-c<.05: continue
                P=[(p,c),(q,c),(q,d),(p,d)]
                if top: P=clip(P,(q,ip(top,q)),(p,ip(top,p)))
                if bot and len(P)>2: P=clip(P,(p,ip(bot,p)),(q,ip(bot,q)))
                if len(P)<3: continue
                PP=[P]; pz=poly and [z for z in poly[0] if c-.01<=z<=d+.01]+[z for z in(c,d) if poly[0][0]<z<poly[0][-1]]
                if pz:
                    lf=lambda z:float(np.interp(z,poly[0],poly[1])); rt=lambda z:float(np.interp(z,poly[0],poly[2])); pz=sorted(set(round(z,4) for z in pz+[c,d]))
                    if q>min(map(lf,pz))+.01 and p<max(map(rt,pz))-.01:
                        PP=[]
                        for e,g in zip(pz,pz[1:]):
                            C=[(p,e),(q,e),(q,g),(p,g)]
                            if not poly[0][0]-.001<(e+g)/2<poly[0][-1]+.001: PP.append(C); continue
                            PP+=[x for x in(clip(C,(lf(e),e),(lf(g),g)),clip(C,(rt(g),g),(rt(e),e))) if len(x)>2]
                for P in PP:
                    if len(P)>2 and good(P,gap): G.setdefault((int(math.floor(((p+q)/2-g0)/mod/grp+1e-6)),fl(zm) if fz is None else fz),[]).append(P)
    for (i,f),L in G.items():
        ac=g0+(i+.5)*mod*grp; zb=min(p[1] for P in L for p in P); key=('w',mat,gap,back,tuple(tuple((round(a-ac,3),round(z-zb,3)) for a,z in P) for P in L))
        me=K.cached(('w',hash(key)),lambda k:[cass(k,P,lambda a,z,yy:(-a,yy,z),mat,gap,back=back) for P in key[4]]); K.put(me,E.mx(ac,zb,y),b,f,k,E.u(min(max(ac,0),E.L)))
def sweep(E,pts,prof,mat,f=0,k='roof',y=0.,seg=3.2,z=0.):
    """꺾은선 pts [(a,z)] 을 따라 단면 prof [(y,z)] 을 민다(지붕선 덮개처럼 기울어진 띠)"""
    for (a0,z0),(a1,z1) in zip(pts,pts[1:]):
        n=max(1,round((a1-a0)/seg))
        for i in range(n):
            c,d=a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n; w=d-c; dz=(z1-z0)*w/(a1-a0); m=len(prof)
            def fn(q): q.add([(w/2-.004,yy,zz) for yy,zz in prof]+[(-w/2+.004,yy,zz+dz) for yy,zz in prof],[(j,j+m,(j+1)%m+m,(j+1)%m) for j in range(m)]+[tuple(range(m)),tuple(range(2*m-1,m-1,-1))],mat)
            K.put(K.cached(('swp',hash((tuple(prof),mat,round(w,3),round(dz,3)))),fn),E.mx((c+d)/2,z+z0+(z1-z0)*(c-a0)/(a1-a0),y),b,f,k,E.u(min(max((c+d)/2,0),E.L)))
def box(s0,s1,t0,t1,z0,z1,rows=None,mat='a_alu',mod=.81,sides='flrb',cap=True,under_=True,grp=2):
    """패널로 싼 상자 하나(앞, 옆, 뒤, 밑, 위)"""
    rows=rows or [z0,z1]
    for q in sides: E={'f':lambda:F('f',s0,t1,t0),'b':lambda:F('b',s1,t0,t1),'l':lambda:F('l',t1,s1,s0),'r':lambda:F('r',t0,s0,s1)}[q](); wall(E,0,E.L,rows,mat,mod=mod,grp=grp)
    if cap: flat(s0,s1,t0,t1,z1,mat,1,mod*2)
    if under_: flat(s0,s1,t0,t1,z0,mat,-1,mod*2)
def flat(s0,s1,t0,t1,z,mat='a_alu',up=1,mod=1.6,mt=None,k='panel',f=None,grp=2):
    """수평 판(up=1 위를 봄, -1 아래를 봄). s 방향으로 mod, t 방향으로 mt 간격 줄눈"""
    mt=mt or mod; nx,ny=max(1,round((s1-s0)/mod)),max(1,round((t1-t0)/mt)); dx,dy=(s1-s0)/nx,(t1-t0)/ny; gx,gy=min(grp,nx),min(grp,ny)
    for i in range(0,nx,gx):
        for j in range(0,ny,gy):
            p,q=min(gx,nx-i),min(gy,ny-j); key=('flat',round(dx,3),round(dy,3),p,q,mat,up)
            me=K.cached(key,lambda k_:[cass(k_,([(u*dx,v*dy),((u+1)*dx,v*dy),((u+1)*dx,(v+1)*dy),(u*dx,(v+1)*dy)] if up>0 else [(u*dx,v*dy),(u*dx,(v+1)*dy),((u+1)*dx,(v+1)*dy),((u+1)*dx,v*dy)][::-1]),(lambda a,c,yy:(a,c,yy)) if up>0 else (lambda a,c,yy:(a,q*dy-c,-yy)),mat) for u in range(p) for v in range(q)],origin='')
            K.put(me,_fr(s0+i*dx,t0+j*dy,z),b,fl(z) if f is None else f,k,(s0+i*dx-S0)/90)
def soff(s0,s1,t0,t1,z,mat='a_sof',ls=3.2,lt=.42,lamps=True,f=None):
    """처마 밑면: s 방향으로 긴 좁은 금속 골판 + 매입등. 한 물체 = 3.2 x 약 2.5 m"""
    nx=max(1,round((s1-s0)/ls)); ny=max(1,round((t1-t0)/(lt*6))); w,d=(s1-s0)/nx,(t1-t0)/ny
    for i in range(nx):
        for j in range(ny):
            lm=lamps and (i+2*j)%3==0; me=K.cached(('asof',round(w,2),round(d,2),mat,lm),lambda k:_sof(k,w,d,mat,lm),origin=''); K.put(me,_fr(s0+(i+.5)*w,t0+(j+.5)*d,z),b,fl(z) if f is None else f,'soffit',(s0+i*w-S0)/90,lg='city' if lm else None)
def _sof(k,w,d,mat,lamp):
    n=max(1,round(d/.42)); q=d/n; k.b(-w/2,w/2,-d/2,d/2,.03,.05,'k_seal')
    for j in range(n):                                                        # 골판 한 줄: 양옆이 접힌 얕은 판
        a,c=-d/2+j*q+.004,-d/2+(j+1)*q-.004; x0,x1=-w/2+.003,w/2-.003; k.add([(x0,a+.01,0),(x1,a+.01,0),(x1,c-.01,0),(x0,c-.01,0),(x0,a,.02),(x1,a,.02),(x1,c,.02),(x0,c,.02)],[(0,3,2,1),(0,1,5,4),(2,3,7,6),(1,2,6,5),(3,0,4,7)],mat)
    if lamp: r=.085; k.lathe((0,q/2 if n%2==0 else 0,-.006),[(r,0),(r+.025,-.004),(r+.025,.006)],M['k_white'],18); k.add([(r*math.cos(-6.283*g/16),(q/2 if n%2==0 else 0)+r*math.sin(-6.283*g/16),-.005) for g in range(16)],[tuple(range(16))],'a_down')
def bay(E,a0,a1,z0,rows,cols=1,var=0,glass='k_glass',L=None,y=0.,k='bay',f=None,**kw):
    w=a1-a0; q=round(w,2); c=(a0+a1)/2; K.put(K.glazing(q,cols,rows,var,glass,**kw),E.mx(c,z0,y,w/q),b,fl(z0+.5) if f is None else f,k,E.u(min(max(c,0),E.L)),lit=L or (0,.5))
HR=[(i*2/3,(i+1)*2/3,'s' if i in(0,5) else 'v') for i in range(6)]; HW=[(0,2/3,'s'),(2/3,4/3,'v'),(4/3,8/3,'v'),(8/3,10/3,'v'),(10/3,4.,'s')]       # 가로 덮개만 촘촘한 유리(한 층 6줄), 여닫이 창이 끼인 칸
HK=dict(yg=-.02,vcap=None,hcap=(.045,.08,'k_mull'),butt=True,opens=0,blinds=.22,ends='one')
def cutr(rows,lo,hi): return [(max(a,lo),min(c,hi),t) for a,c,t in rows if min(c,hi)-max(a,lo)>.06]
def hband(E,a0,a1,z,segs=None,lo=0.,hi=4.,mod=2.35,y=0.,win=.14,rows=HR,rowsw=HW,glass='k_glass',seed=0,f=None):
    """가로 덮개 유리 한 층(z=층 바닥, lo..hi 로 잘라 쓴다)"""
    n=max(1,round((a1-a0)/mod)); w=(a1-a0)/n; r=random.Random(f'{E.i}{z}{seed}')
    for i in range(n):
        c=a0+w*(i+.5); W=rowsw and r.random()<win; bay(E,a0+w*i,a0+w*(i+1),z,cutr(rowsw if W else rows,lo,hi),2 if W else 1,r.randrange(6),glass,K._litat(segs or [],c),y,f=f,**{**HK,'butt':not W,'ends':'in' if W else 'one'})
def post(E,a,z0,z1,w=.1,d=.12,mat='k_mull',y=0.,k='fin'): h=z1-z0; K.put(K.cached(('apost',w,d,round(h,2),mat),lambda q:q.cb(-w/2,w/2,-.12,d,0,h,mat,.004)),E.mx(a,z0,y),b,fl(z0),k,E.u(min(max(a,0),E.L)))
def jamb(w,h,d=.3,mat='a_trim',lip=.0,t=.02):
    """창 구멍의 옆면·위아래 면(밝은 금속). z=0..h, 벽 앞면 y=0 에서 안으로 d"""
    def fn(k):
        for sg in(-1,1): k.cb(*sorted((sg*(w/2+t),sg*(w/2-.004))),-d,lip-.002,-t,h+t,mat,.003)
        k.cb(-w/2,w/2,-d,lip+.012,-t,.012,mat,.003); k.cb(-w/2,w/2,-d,lip-.002,h-.012,h+t,mat,.003)
    return K.cached(('ajamb',round(w,2),round(h,2),d,mat,lip),fn)
def win(E,a,w,z0,z1,parts,cols=1,d=.24,y=0.,trim='a_trim',**kw):
    """벽의 세로 창. parts=[(층 바닥 z, 가로줄 목록, 유리, 불빛, 변형)]"""
    K.put(jamb(w,z1-z0,d+.06,trim),E.mx(a+w/2,z0,y),b,fl(z0+.5),'panel',E.u(a))
    for z,rows,g,L,v in parts: K.put(K.glazing(round(w-.04,2),cols,cutr(rows,z0-z,z1-z),v,g,yg=-d,vcap=None if cols==1 else (.05,.03,'k_mull'),hcap=(.04,.02,'k_mull'),blinds=.35,opens=.10),E.mx(a+w/2,z,y),b,fl(z+.5),'bay',E.u(a),lit=L or (0,.5))
WR=[(0,1.1,'s'),(1.1,1.65,'o'),(1.65,3.15,'v'),(3.15,4.1,'s')]; WB=[(0,1.1,'v'),(1.1,1.65,'v'),(1.65,3.15,'v'),(3.15,4.1,'s')]
def dark(s0,s1,t0,t1,z0,z1,mat='k_conc',f=None): K.put(K.cached(('blk',round(s1-s0,2),round(t1-t0,2),round(z1-z0,2),mat),lambda k:k.b(-(s1-s0)/2,(s1-s0)/2,-(t1-t0)/2,(t1-t0)/2,0,z1-z0,mat),origin=''),_fr((s0+s1)/2,(t0+t1)/2,z0),b,fl(z0+.1) if f is None else f,'core',.5)
def slab(s0,s1,t0,t1,z,h=.35,mat='k_conc',top=None,seg=12.8,f=None):
    n=max(1,round((s1-s0)/seg)); w=(s1-s0)/n
    for i in range(n): K.put(K.cached(('asl',round(w,2),round(t1-t0,2),h,mat,top),lambda k:k.prism([(-w/2,-(t1-t0)/2),(w/2,-(t1-t0)/2),(w/2,(t1-t0)/2),(-w/2,(t1-t0)/2)],0,h,M[mat],M[top or mat]),origin=''),_fr(s0+w*(i+.5),(t0+t1)/2,z),b,fl(z+.1) if f is None else f,'slab',(s0+w*i-S0)/90)
COP=[(-.40,-.06),(-.39,-.06),(-.39,.0),(.012,.0),(.012,-.07),(.02,-.07),(.026,-.064),(.026,.028),(.018,.036),(-.392,.014),(-.40,.006)]       # 난간벽 덮개 단면
def rail(E,a0,a1,z,y=0.,h=1.1,rails=5,seg=3.6):
    n=max(1,round((a1-a0)/seg)); w=(a1-a0)/n; [K.put(K.railing(round(w,2),h,rails),E.mx(a0+w*(i+.5),z,y),b,fl(z),'rail',E.u(min(max(a0+w*i,0),E.L))) for i in range(n)]
def rcol(s,t,z0,z1,r=.69,top=None,mat='a_col',row=1.8,base=False,f=None):
    """둥근 금속 기둥. top=(s,t) 를 주면 그쪽으로 기운다"""
    p=Vector((*st(s,t),z0)); q=Vector((*st(*(top or (s,t))),z1)); d=q-p; h=d.length; R=d.to_track_quat('Z','Y').to_matrix().to_4x4() if top else Matrix.Rotation(ANG,4,'Z')
    K.put(K.round_col(r,round(h,2),mat,row,None,base),Matrix.Translation(p)@R,b,fl(z0+.1) if f is None else f,'col',(s-S0)/90)
def uplight(s,t,z,r=.12):
    """바닥에서 처마와 기둥을 비추는 등(밤과 노을)"""
    K.put(K.cached(('aup',r),lambda k:(k.lathe((0,0,0),[(r+.05,-.02),(r+.05,.03),(r,.035),(r,.0)],M['k_sus'],20),k.add([(r*math.cos(6.283*i/16),r*math.sin(6.283*i/16),.012) for i in range(16)],[tuple(range(16))],'a_up')),origin=''),_fr(s,t,z),b,fl(z+.1),'light',(s-S0)/90,lg='city')
# ---------------------------------------------------------------- 상부 매스
FR=[27.2,28.25,30.1,32.,32.35,34.17,36.,36.35,38.17,40.,40.35,42.17,44.,44.35,46.2,48.2,51.6]
def tower(op):
    EF=F('f',S0,T1,T0,0,.13); EL=F('l',T1,S1,S0,.56,1.); ER=F('r',T0,S0,S1,.13,.56); EB=F('b',S1,T0,T1,.5,.62); G=lambda n:'k_clear' if n in op else 'k_glass'
    rn=sorted(set([S0,S1]+[p[0] for p in RZ]+[p[0] for p in UZ])); lim=GS+54
    # 방: 앞면 세 칸, 양옆. 열린 층은 비운다
    Ein=F('f',GS,13.8,T0,0,.13); Ein.c1=True; SG={}
    for n in(6,7,8,9):
        f=n+1; z=4.*f
        if n in op:                                                                # 54 m 뒤쪽만 채운다
            SG[n]=dict(f=None,l=K.rooms(EL,f,EL.A(S1-.4),EL.A(54.6)) if n>7 else [],r=K.rooms(ER,f,ER.A(54.6),ER.A(S1-.4)) if n>7 else [],b=K.rooms(EB,f,6.6,WID-6.8) if n>7 else []); continue
        a=K.rooms(Ein,f,0,Ein.L,kinds={6:('open','lounge'),7:('meet','open'),8:('exec','lounge','open'),9:('open','lib','talk')}[n],prob=.9,seed=n); se={6:25.,7:33.}.get(n,S1-.4)
        l=K.rooms(EL,f,EL.A(se),EL.A(5.6),prob=None); r=K.rooms(ER,f,ER.A(5.6),ER.A(S1-.4)) if n>7 else []; bk=K.rooms(EB,f,6.6,WID-6.8) if n>7 else []; SG[n]=dict(f=a,l=l,r=r,b=bk)
    lt=lambda n,q,c:K._litat(SG[n].get(q) or [],c)
    # 앞면 격자 유리: 세 칸씩 한 물체, 다섯 단
    EG=F('f',GS,GT,-5.3,0,.13); EH=F('l',GT,.28,GS,.98,1.); w=EG.L/5
    LV=[(28.,[(.4,1.7,'v'),(1.7,2.3,'o'),(2.3,4.35,'v')],6),(32.,[(.35,2.35,'v'),(2.35,4.35,'v')],7),(36.,[(.35,2.35,'v'),(2.35,4.35,'v')],8),(40.,[(.35,2.45,'v'),(2.45,3.05,'v'),(3.05,4.6,'s')],9),(44.,[(.6,2.35,'s'),(2.35,4.42,'s')],10)]
    for z,R,n in LV:
        kw=dict(yg=-.02,vcap=(.055,.10,'k_mull'),hcap=(.05,.03,'k_mull'),blinds=0 if n!=7 else .15,opens=.22 if n==6 else 0)
        for i in range(5): bay(EG,w*i,w*(i+1),z,R,3,i,G(n),(lt(n,'f',w*(i+.5)) if n<10 else None),ends='one' if i else 'full',**kw)
        bay(EH,0,EH.L,z,R if n<10 else cutr(R,0,4.4),2,3,G(n),(lt(n,'f',.5) if n<10 else None),ends='full',**kw)
    K.put(K.cached(('gpost',),lambda k:k.cb(-.05,.05,-.05,.05,0,20.0,'k_mull',.006)),_fr(GS,GT,28.4),b,7,'fin',0)
    # 앞 테두리: 두꺼운 틀. 왼쪽 다리는 z 43.4 까지만 내려오고 그 아래는 유리 모서리가 드러난다
    a0,a1=EF.A(GT),EF.A(-5.3); zt,zh,zs=48.45,43.4,28.4
    wall(EF,0,WID,[27.2,zs],holes=(),mod=.66); wall(EF,0,WID,[zs,30.4,32.35,34.35,36.35,38.35,40.35,42.4,zh,44.35,46.4,zt],holes=[(0,a0,zs,zh),(a0,a1,zs,zt)],mod=1.3,g0=a1); wall(EF,0,WID,[zt,roofz(S0)],mod=1.293,g0=a0)
    d=GS-S0+.12; wall(F('l',-5.3,GS+.1,S0),0,GS-S0+.1,[zs,30.4,32.35,34.35,36.35,38.35,40.35,42.4,44.35,46.4,zt],mod=2.,grp=1); wall(F('r',GT,S0,GS+.1),0,GS-S0+.1,[zh,44.35,46.4,zt],mod=2.,grp=1)     # 틀의 안쪽 면
    flat(S0,GS+.1,-5.3,GT,zt,'a_alu',-1,2.,1.293); flat(S0,GS+.1,-5.3,T1,zs,'a_trim',1,2.,1.3); flat(S0,.3,GT,T1,zh,'a_alu',-1,1.3); flat(GS,.3,GT,T1,zs,'a_trim',1,2.)
    box(.28,.62,GT,15.3,zs,zh-.1,[zs,30.4,32.35,34.35,36.35,38.35,40.35,42.4,zh-.1],'a_alu',2.,grp=1)            # 왼쪽 유리를 막아 서는 날개벽
    # 옆면(왼쪽, 오른쪽): 패널 + 창 + 난간벽의 뚫린 홈
    up=lambda S,E:[(*sorted((E.A(s),E.A(s+SW))),45.35,roofz(s+.4)-.75) for s in S]
    for E,mid,big,U,sd in((EL,LM,LBIG,LU,'l'),(ER,RM,RBIG,RU,'r')):
        H=[(*sorted((E.A(s),E.A(s+SW))),36.4,44.1) for s in mid]+[(*sorted((E.A(big[0]),E.A(big[1]))),36.4,44.1)]+up(U,E); H1=[]
        if sd=='l': H1=[(*sorted((E.A(s),E.A(s+SW))),28.5,36.05) for s in LL2]+[(*sorted((E.A(s),E.A(s+SW))),32.4,36.05) for s in LL1]; H+=H1+[(E.A(.6),E.L,zs,zh)]
        pt=[(E.A(s),roofz(s)-.75) for s in rn]; pb=[(E.A(s),under(s)) for s in rn]; pr=[(E.A(s),roofz(s)) for s in rn]; pt.sort(); pb.sort(); pr.sort(); g=E.A(LM[0]) if sd=='l' else E.A(RM[0])
        a0,a1=0,E.L
        if sd=='r': wall(E,0,E.A(6.1),FR,holes=H,top=pt,bot=pb,g0=g); wall(E,E.A(6.1),E.L,[36.34]+FR[8:],holes=H,top=pt,g0=g)      # 유리 상자에 가린 곳은 뺀다
        else: wall(E,0,E.L,FR,holes=H,top=pt,bot=pb,g0=g)
        wall(E,0,E.L,[48.,52.],top=pr,bot=pt,g0=g,fz=12); sweep(E,pr,COP,'a_trim',12)
        r=random.Random(sd)
        for s in list(mid)+[big[0]]:
            W=SW if s!=big[0] else big[1]-big[0]; a=min(E.A(s),E.A(s+W)); cl=lambda n:G(n) if s+W<lim else 'k_glass'; bg=W>2; win(E,a,W,36.4,44.1,[(36.,WB if bg else WR,cl(8),lt(8,sd,a+W/2),r.randrange(12)),(40.,WB if bg else WR,cl(9),lt(9,sd,a+W/2),r.randrange(12))],6 if bg else 1)
        if sd=='l':
            for s in LL2+LL1: a=E.A(s+SW); z0=28.5 if s in LL2 else 32.4; win(E,a,SW,z0,36.05,([(28.,WR[:3]+[(3.15,4.,'s')],G(6),lt(6,'l',a+.4),r.randrange(12))] if z0<30 else [])+[(32.,WR,G(7),lt(7,'l',a+.4),r.randrange(12))])
        for s in U:                                                              # 뚫린 홈: 벽 두께만큼 깊고 하늘이 보인다
            a=min(E.A(s),E.A(s+SW)); z1=roofz(s+.4)-.75; K.put(jamb(SW,round(z1-45.35,2),.9),E.mx(a+SW/2,45.35),b,11,'panel',E.u(a)); K.put(K.cached(('ubar',),lambda k:k.cb(-SW/2,SW/2,-.6,-.45,0,.10,'k_steel',.004)),E.mx(a+SW/2,46.9),b,11,'fin',E.u(a))
        # 난간벽 안쪽 면
        s_='r' if sd=='l' else 'l'; Ei=F(s_,T1-.9,S0+.9,S1-.9) if sd=='l' else F(s_,T0+.9,S1-.9,S0+.9); pi=sorted((Ei.A(s),roofz(s)-.05) for s in rn if S0+.9<s<S1-.9); pi=[(0,roofz(Ei.C(0))-.05)]+pi+[(Ei.L,roofz(Ei.C(Ei.L))-.05)]
        wall(Ei,0,Ei.L,[44.3,46.2,48.2,51.6],holes=[(*sorted((Ei.A(s),Ei.A(s+SW))),45.35,roofz(s+.4)-.75) for s in U],top=pi,mod=1.62,g0=Ei.A(RM[0] if sd=='r' else LM[0]),k='roof'); Ec=E
        dz=[(E.A(s),roofz(s)-.02) for s in rn]; dz.sort(); sweep(E,dz,[(-.92,-.03),(-.38,-.03),(-.38,.0),(-.92,.0)],'a_trim',12,seg=6.4)
    # 뒷면: 틀 안에 세로 창이 줄지음
    H=[]; X=[2.0+1.62*i for i in range(12)]
    for i,x in enumerate(X): H+=[(x,x+SW,36.4,44.1),(x,x+SW,45.35,47.9)] if i%4!=3 else [(x,x+SW,36.4,44.1)]
    wall(EB,0,WID,FR[5:],holes=H,top=[(0,roofz(S1)),(WID,roofz(S1))],bot=[(0,34.8),(WID,34.8)],g0=2.0); sweep(EB,[(0,roofz(S1)),(WID,roofz(S1))],COP,'a_trim',12); r=random.Random(5)
    for i,x in enumerate(X):
        win(EB,x,SW,36.4,44.1,[(36.,WR,'k_glass',lt(8,'b',x),r.randrange(12)),(40.,WR,'k_glass',lt(9,'b',x),r.randrange(12))])
        if i%4!=3: K.put(jamb(SW,2.55,.9),EB.mx(x+SW/2,45.35),b,11,'panel',EB.u(x))
    Ei=F('f',S1-.9,T1-.9,T0+.9); wall(Ei,0,Ei.L,[44.3,46.2,48.85],holes=[(*sorted((Ei.A(T0+x),Ei.A(T0+x+SW))),45.35,47.9) for i,x in enumerate(X) if i%4!=3],mod=1.62,k='roof'); sweep(EF,[(0,roofz(S0)),(WID,roofz(S0))],COP,'a_trim',12)
    Ei=F('b',S0+.9,T0+.9,T1-.9); wall(Ei,0,Ei.L,[44.3,46.2,roofz(S0)-.05],mod=1.3,k='roof'); flat(S0+.35,S0+.9,T0+.3,T1-.3,roofz(S0)-.03,'a_trim',1,.6,2.6,k='roof')
    # 아랫면: 평평한 처마, 비스듬한 부분, 빈 곳 위의 천장
    soff(S0+.03,14.6,T0+.03,T1-.03,27.2); soff(14.6,23.9,12.6,T1-.03,27.2,lamps=False); slope=math.atan2(7.6,16.); L=math.hypot(7.6,16.)
    me=K.cached(('slope',),lambda k:_sof(k,L/4,2.2,'a_sof',False),origin=''); [K.put(me,_fr(23.9+16*(i+.5)/4,13.68,27.2+7.6*(i+.5)/4)@Matrix.Rotation(-slope,4,'Y'),b,7,'soffit',.3) for i in range(4)]
    soff(39.9,51.2,7.2,T1-.03,34.8); soff(51.2,S1-.03,14.2,T1-.03,34.8,lamps=False)
    # 바닥판, 속통, 지붕
    slab(GS+.12,52.9 if 6 in op else 24.5,T0+.3,13.75,28.); slab(GS+.12,33.,T0+.3,13.75,32.)
    for n in(8,9): slab(GS+.12,S1-.3,T0+.3,13.75,base_z(n)); slab(.7,S1-.3,13.75,T1-.3,base_z(n))
    slab(.7,24.5,13.75,T1-.3,28.); slab(.7,33.,13.75,T1-.3,32.)
    slab(GS+.12,S1-.3,T0+.3,13.75,43.97,.36,'k_roof'); slab(.7,S1-.3,13.75,T1-.3,43.97,.36,'k_roof')
    for n in(6,7,8,9): z=base_z(n); e={6:24.,7:32.5}.get(n,S1-7.); s0=6. if n not in op else 54.; (dark(s0,e,.6,7.9,z+.36,z+3.98) if e>s0+1 else 0)
    if 6 in op:                                                                   # 6층을 여는 동안: 바닥 아래와 광장 쪽을 막는다
        E=F('l',14.02,52.95,24.); hband(E,0,E.L,28.,None,f=7); flat(24.,52.95,7.3,14.02,27.96,'a_sof',-1,3.2,.45); E=F('b',52.95,7.4,14.02); wall(E,0,E.L,[27.96,30.,32.35],mod=1.6); flat(38.9,52.95,7.4,14.02,32.36,'k_roof',1,3.2)
    # 옥상: 태양광, 난간벽 위의 보, 냉각탑, 피뢰침
    K.pv(_fr(.6,-3.6,44.33),14,3,b,12,3.2,6.45,(4.25,3.5),.4)
    zb=51.35; B=lambda L,h=.26,w=.18:K.cached(('hb',round(L,2),h,w),lambda k:(k.cb(-L/2,L/2,-w/2,w/2,-.022,0,'k_galv',.003),k.cb(-L/2,L/2,-w/2,w/2,-h,-h+.022,'k_galv',.003),k.b(-L/2,L/2,-.008,.008,-h+.02,-.02,'k_galv')),origin='')
    Y=Matrix.Rotation(math.pi/2,4,'Z')
    for s in(1.0,6.6,12.2,17.8,23.4): K.put(K.cached(('pst',round(zb-roofz(s),1)),lambda k:k.cb(-.09,.09,-.09,.09,-.3,zb-roofz(s)-.02,'k_galv',.004),origin=''),_fr(s,14.35,roofz(s)),b,12,'pv',.8); K.put(B(7.5),_fr(s,10.6,zb)@Y,b,12,'pv',.8)
    [K.put(B(5.6),_fr(s,14.35,zb),b,12,'pv',.8) for s in(3.8,9.4,15.,20.6)]; [K.put(B(1.8),_fr(-.3,t,zb-.35+.0*t),b,12,'pv',.3) for t in(-3.4,-.2,3.3,6.6)]
    for s,t in((44,9.6),(48.5,9.6),(53,9.6),(57.5,9.6)): K.put(K.cooling(),_fr(s,t,44.33),b,12,'roof',.6)
    for s,t in((30,10.5),(34,11),(63,9.5)): K.put(K.vent(),_fr(s,t,44.33),b,12,'roof',.6)
    for s,t in((-1.6,-5.9),(18,-5.9),(38,-5.9),(56,-5.9),(68,-5.9),(8,14.4),(28,14.4),(46.6,14.4),(60,14.4),(70,14.4)): K.put(K.mast(3.4),_fr(s,t,roofz(s)),b,12,'roof',.5)
# ---------------------------------------------------------------- 석재 띠와 탑
SR=lambda z0,z1:[z0]+[z for n in range(3,8) for z in(4.*n,4.*n+.32,4.*n+1.6,4.*n+2.8) if z0+.25<z<z1-.25]+[z1]
STR=[(0,.62,'v'),(.62,1.24,'v'),(1.24,1.86,'v'),(1.86,2.5,'v')]
def stone():
    s0,t0,t1,z0,zb,zt=2.1,-16.4,14.9,14.2,21.6,29.8; tm=-11.7; m='a_stone'; EF=F('f',s0,t1,t0,0,.3); EL=F('l',t1,30.8,s0,.7,1.); ER=F('r',t0,s0,71.4,.3,.7); wz=16.6; wh=2.5
    # 앞면의 가로로 긴 창과 옆면 창(모서리를 돌아간다)
    WF=[(t1-14.9,1.0),(t1-13.3,6.5),(t1-6.3,4.0),(t1-1.8,5.3),(t1+4.6,4.0),(t1+9.1,2.6)]; WL=[(27.7,3.),(23.8,3.2),(19.6,4.6),(14.1,3.1),(9.2,4.8),(3.5,1.4)]
    lf=K.rooms(EF,4,.8,t1-tm,kinds=('open','meet','lounge'),prob=.9,z=15.6); lr=K.rooms(EL,4,0,EL.L-7.,prob=.8,z=15.6)
    wall(EF,0,EF.L,SR(z0,zb),m,holes=[(a,a+w,wz,wz+wh) for a,w in WF],mod=.72); wall(EF,EF.A(tm),EF.L,SR(zb,zt),m,mod=.72,g0=0)
    wall(EL,0,EL.L,SR(z0,zb),m,holes=[(EL.A(s),EL.A(s)+w,wz,wz+wh) for s,w in WL],mod=.72,g0=EL.L)
    for E,W,seg in((EF,WF,lf),(EL,[(EL.A(s),w) for s,w in WL],lr)):
        for a,w in W:
            n=max(1,round(w/1.3)); cor=(E is EF and a<.1) or (E is EL and a+w>E.L-.05); K.put(K.glazing(round(w-.04,2),n,STR,n,'k_glass',yg=-.3,vcap=(.045,.03,'k_mull'),hcap=(.045,.05,'k_mull'),blinds=.3,opens=0),E.mx(a+w/2,wz),b,4,'bay',E.u(a),lit=K._litat(seg,a+w/2) or (1.,.6)); (0 if cor else K.put(jamb(w,wh,.36,m),E.mx(a+w/2,wz),b,4,'panel',E.u(a)))
    K.put(K.cached(('gpost2',),lambda k:k.cb(-.06,.06,-.06,.06,0,wh,'k_frame',.004)),_fr(s0+.3,t1-.3,wz),b,4,'fin',0); flat(s0,s0+1.4,t1-1.,t1,wz,'a_trim',1,1.4,1.)
    # 오른쪽 옆면: 긴 홈창 두 줄, ㄴ자로 올라간 아랫단
    A=ER.A; HU=[7.9,9.5,11.2,12.8,16.1,17.7,19.3,20.9,24.2,25.8]; HLo=[7.1,8.8,10.4,12.05,13.7,15.35,17.0]; w=.74; se=29.2
    holes=[(A(s),A(s)+w,20.38,28.2) for s in HU]+[(A(s),A(s)+w,16.35,19.95) for s in HLo]
    wall(ER,0,A(se),SR(z0,zt),m,holes=holes+[(A(19.6),A(se)+1,z0-1,19.2)],mod=.72,g0=A(HU[0])); wall(ER,A(se),A(38.),[28.4,zt],m,top=[(A(se),zt),(A(31.2),zt),(A(38.),28.45)],mod=.72,g0=A(HU[0]))
    r=random.Random(9); sg={4:K.rooms(ER,4,A(8.5),A(19.),prob=.6),**{f:K.rooms(ER,f,A(3.),A(14.),prob=.6,depth=4.2,kinds=('cell','meet','exec'))+K.rooms(ER,f,A(14.3),A(28.6),prob=.6) for f in(5,6)}}; rr=lambda f:[(0,.4,'s'),(.4,1.0,'v'),(1.0,1.55,'o'),(1.55,3.1,'v'),(3.1,4.2,'s')]
    for s in HU: win(ER,A(s),w,20.38,28.2,[(20.,cutr(rr(5),0,4.),'k_glass',K._litat(sg[5],A(s)+.4),r.randrange(12)),(24.,rr(6),'k_glass',K._litat(sg[6],A(s)+.4),r.randrange(12))],trim=m)
    for s in HLo: win(ER,A(s),w,16.35,19.95,[(16.,[(.3,1.1,'o'),(1.1,3.1,'v'),(3.1,4.,'v')],'k_glass',K._litat(sg[4],A(s)+.4),r.randrange(12))],trim=m)
    # 탑의 안쪽 면(테라스 쪽), 뒤쪽 면, 띠의 뒤 끝
    E=F('l',tm,14.1,s0); wall(E,0,E.L,SR(zb,zt),m,holes=[(2.5,7.5,22.2,26.4)],mod=.72); bay(E,2.5,7.5,22.2,[(0,1.05,'v'),(1.05,2.1,'v'),(2.1,3.15,'v'),(3.15,4.2,'v')],3,2,'k_glass',(1.,.6),y=-.1,vcap=(.05,.04,'k_mull'),hcap=(.05,.04,'k_mull'),opens=0,blinds=0)
    E=F('b',30.8,13.0,t1); wall(E,0,E.L,SR(z0,zb),m,mod=.95)
    # 덮개, 테라스 바닥, 처마
    top=[(0,zt),(A(31.2),zt),(A(38.),28.45)]; sweep(ER,top,COP,'a_trim',7); sweep(EF,[(EF.A(tm),zt),(EF.L,zt)],COP,'a_trim',7); sweep(EF,[(0,zb),(EF.A(tm),zb)],COP,'a_trim',5); sweep(EL,[(0,zb),(EL.L,zb)],COP,'a_trim',5); sweep(F('l',tm,14.1,s0),[(0,zt),(12.,zt)],COP,'a_trim',7)
    flat(s0+.3,31.,-16.,tm-.3,zt-.25,'k_roof',1,6.,4.); slab(s0+.3,14.1,tm,t1-.3,20.0,.35,'k_conc'); flat(s0+.35,14.1,tm,t1-.35,20.42,'k_pave',1,.6,.6,k='slab',grp=6)
    E=F('b',s0+.35,tm,t1-.3); wall(E,0,E.L,[20.42,21.55],m,mod=1.44); E=F('r',t1-.35,s0+.35,14.1); wall(E,0,E.L,[20.42,21.55],m,mod=1.44)
    soff(s0+.03,22.7,-11.,t1-.03,z0); soff(s0+.03,19.6,t0+.03,-11.,z0); soff(22.7,30.8,13.3,t1-.03,z0,lamps=False)
    E=F('b',19.6,t0,-11.); wall(E,0,E.L,SR(z0,19.2),'a_trim',mod=1.35); sweep(ER,[(A(19.6),19.17),(A(71.4),19.17)],[(-.05,-.1),(.05,-.1),(.05,.05),(-.05,.05)],'a_trim',4); post(ER,A(19.62),z0-.06,19.2,.12,.05,'a_trim',k='panel')
    soff(19.6,71.2,t0+.05,-11.,19.2,ls=3.2)
    dark(9.,22.,-9.,8.,14.4,19.9); dark(3.,6.,-10.,14.,14.4,15.6,'k_conc')
    # 기둥: 아래 네 줄(곧은 것 + 앞으로 기운 것), 위 세 줄, 뒷줄
    for t in(12.74,4.54,-4.06,-14.52): rcol(6.75,t,-.1,z0+.1); rcol(6.2,t,-.12,z0+.1,top=(4.45,t)); rcol(14.7,t,-.1,z0+.1); uplight(3.7,t,.04,.2); uplight(10.8,t,.04,.2)
    for t in(12.74,4.54,-4.06): uplight(5.2,t-1.6,20.43); uplight(9.6,t,20.43)
    [uplight(s,-9.,20.43) for s in(4.6,9.6)]; [uplight(s,-14.,16.63) for s in(24.,33.,42.,51.,60.)]
    for t in(12.74,4.54,-4.06): rcol(6.7,t,20.42,27.3,.67,row=1.7); rcol(3.95,t,20.42,27.3,.67,top=(2.95,t),row=1.7)
# ---------------------------------------------------------------- 오른쪽 유리 상자와 그 아래
def glassbox():
    s0,s1,t0,z0,z1=6.1,71.2,-16.1,27.2,37.25; EF=F('f',s0,T0,t0,.1,.15); ER=F('r',t0,s0,s1,.15,.6); EB=F('b',s1,t0,T0,.6,.65); A=ER.A
    for f in(7,8):
        z=4.*f; lo=0. ; kd=('open','open','cell','meet','lib','lounge','exec'); L=K.rooms(ER,f,0,ER.L-.3,kinds=kd); hband(ER,0,ER.L,z,L)
        q=L[0][2]; hband(EF,0,EF.L,z,[(0,EF.L,q)],mod=2.45); lb=[(0,9.8,L[-1][2])]; hband(EB,0,EB.L,z,lb,mod=2.45)
    hband(EF,0,EF.L,24.,[(0,9.8,(.6,.6))],lo=3.2,mod=2.45,f=6); hband(ER,0,A(13.),24.,lo=3.2,f=6); hband(ER,0,ER.L,36.,lo=0,hi=1.2,rows=[(0,.6,'s'),(.6,1.2,'s')],rowsw=None,f=9); hband(EF,0,EF.L,36.,lo=0,hi=1.2,rows=[(0,.6,'s'),(.6,1.2,'s')],rowsw=None,mod=2.45,f=9); hband(EB,0,EB.L,36.,lo=0,hi=1.2,rows=[(0,.6,'s'),(.6,1.2,'s')],rowsw=None,mod=2.45,f=9)
    hband(ER,A(63.8),A(s1),24.,[(0,70,(.8,.6))],lo=0.,f=6); hband(EB,0,EB.L,24.,[(0,9.8,(.7,.6))],mod=2.45,f=6)
    for x,z in((s0,t0),(s1,t0)): K.put(K.cached(('gp3',),lambda k:k.cb(-.04,.04,-.04,.04,0,10.2,'k_mull',.004)),_fr(x,z,z0-.0),b,8,'fin',.3)
    post(EF,.06,z0,z1,.12,.1)
    for E in(EF,ER,EB): sweep(E,[(0,z1),(E.L,z1)],[(-.5,-.02),(.10,-.02),(.10,.10),(.09,.32),(.07,.34),(-.5,.34)],'a_trim',9); rail(E,.2,E.L-.2,z1+.3,-.35,1.05,4)
    for E in(F('b',s0+.42,t0+.42,T0),F('l',t0+.42,s1-.42,s0+.42),F('f',s1-.42,T0,t0+.42)): wall(E,0,E.L,[36.36,37.24],'a_white',mod=1.6,k='roof')
    soff(s0,14.2,t0+.03,T0,z0); slab(s0+.2,s1-.2,t0+.2,T0,36.,.36,'k_roof'); slab(s0+.2,s1-.2,t0+.2,T0,32.); slab(s0+.2,s1-.2,t0+.2,T0,28.)
    # 옥상 마당: 초화, 데크, 긴 의자
    K.put(K.cached(('gsd',),lambda k:(k.cb(-22,22,-1.4,1.4,0,.14,'k_galv',.006),k.b(-21.95,21.95,-1.35,1.35,.1,.2,'a_sedum')),origin=''),_fr(33,-13.4,36.36),b,9,'roof',.4); fu=K.furniture()
    flat(10,64,-11.6,-9.4,36.42,'k_deck',1,2.4,.16,k='roof',f=9,grp=14); [K.put(fu[i%3],_fr(14+i*6.1,-8.4,36.4),b,9,'rail',.4) for i in range(9)]
    dark(13.,65.,-9.6,-6.6,28.36,35.98)
    # 상자와 상부 매스 사이의 칸막이(6층 안에서 보이는 벽)
    for z in(28.,32.): K.put(K.cached(('ptn',),lambda k:k.b(0,60.,-.1,.0,.35,4.,'a_ceil'),origin=''),_fr(s0+.1,T0-.03,z),b,fl(z),'core',.4)
def framebox():
    """유리 상자 아래: 금속 테두리로 묶은 유리. 가운데가 안으로 사선으로 접혀 들어가고 가로 살이 가로지르는 빈 마당이 된다"""
    t=-16.3; m='a_white'; ER=F('r',t,29.2,71.4,.35,.6); A=ER.A; z0,z1=20.3,27.1
    wall(ER,0,A(63.8),[z1,28.4],m,mod=2.35); wall(ER,0,A(63.8),[19.2,z0],m,mod=2.35); wall(ER,0,.7,[z0,22.,23.7,25.4,z1],m,mod=.7,grp=1); wall(ER,A(61.4),A(63.8),[z0,22.,23.7,25.4,z1],m,mod=1.2); sweep(ER,[(0,28.4),(A(63.8),28.4)],COP,'a_trim',7)
    wall(ER,A(63.8),A(71.4),[19.2,20.3,22.,23.95],m,holes=[(A(65.6),A(68.6),21.,21.7)],mod=2.35); bay(ER,A(65.6),A(68.6),21.,[(0,.7,'v')],2,0,'k_glass',(1,.5),y=-.2,vcap=None,hcap=None,opens=0,blinds=0); sweep(ER,[(A(63.8),23.95),(A(71.4),23.95)],COP,'a_trim',5)
    R=[(i*.68,(i+1)*.68,'v' if i not in(0,5) else 's') for i in range(10)]; z=z0; hh=z1-z0; y=-.25; lit=(.9,.6)
    seg=[((29.9,-16.05),(38.4,-16.05),4),((38.4,-16.05),(41.2,-13.0),2),((41.2,-13.0),(50.2,-13.0),4),((50.2,-13.0),(53.4,-15.3),2),((53.4,-15.3),(61.5,-16.0),4)]
    for i,(p,q,n) in enumerate(seg):                                             # 접힌 유리면
        E=ed(p,q,.4,.5); L=K.rooms(E,5,0,E.L,z=19.95,kinds=('open','lounge','cell'),prob=.8,col=False) if i in(0,4) else [(0,99,(.5,.6))]; w=E.L/n
        for j in range(n): g=j==1 and i in(0,4); bay(E,w*j,w*(j+1),z,[(a,min(c,hh),k) for a,c,k in R if a<hh-.05],1,j,'k_glass' if i!=2 else 'k_glassd',K._litat(L,w*(j+.5)),**HK,f=5)
    [K.put(K.cached(('lvr',),lambda k:k.cb(-4.7,4.7,-.03,.09,-.03,.03,'k_mull',.004)),ER.mx(A(45.7),z0+.68*i),b,5,'fin',.45) for i in range(1,10)]; [post(ER,A(s),z0,z1,.08,.06,'k_mull') for s in(41.,50.4)]
    flat(38.4,53.4,-16.2,-13.,z0+.02,'k_pave',1,.9,k='slab'); soff(38.4,53.4,-16.2,-13.,z1,lamps=True); dark(30.5,61,-9.4,-8.8,20.,28.)
    E=F('b',71.4,-16.3,-6.); wall(E,0,E.L,[19.2,20.3,22.,23.95],m,mod=2.35)
    E=F('b',71.4,-11.7,-6.); wall(E,0,E.L,[16.6,17.9,19.2],m,mod=2.35)
    K.put(jamb(31.4,6.78,.5,m),ER.mx(A(45.65),20.31),b,5,'panel',.45)
    # 저층 지붕과 처마 사이의 그늘진 틈: 뒤로 물러난 유리와 기둥
    E=F('r',-11.6,19.8,71.); L=K.rooms(E,4,0,E.L,kinds=('corr','lounge','open'),z=16.4,prob=.5); n=20; w=E.L/n
    for i in range(n): bay(E,w*i,w*(i+1),16.6,[(0,1.3,'v'),(1.3,2.6,'v')],2,i%4,'k_glass',K._litat(L,w*(i+.5)),vcap=(.05,.05,'k_mull'),hcap=(.05,.04,'k_mull'),opens=0,blinds=0,ends='one')
    for s in(23.4,31.,38.6,46.2,53.8,61.4,69.): K.put(K.column(.7,2.6,base=0,mat='a_white',row=1.3),_fr(s,-15.2,16.62),b,4,'col',.4)
# ---------------------------------------------------------------- 광장 쪽: 푸른 유리, 붉은 상자, 빈 곳
def loggia(EL,te,t):
    """푸른 유리 위쪽 끝에 파인 테라스"""
    A=EL.A; a0,a1=A(te[0]),A(te[1]-.3); m=(a0+a1)/2; W=a1-a0
    bk=F('l',t-4.,te[0],te[1]-.3); [bay(bk,W*i/3,W*(i+1)/3,28.,[(.36,1.4,'v'),(1.4,2.95,'v')],2,i,'k_glass',(1.,.6),vcap=(.05,.05,'k_mull'),hcap=(.05,.05,'k_mull'),opens=0,blinds=0) for i in range(3)]
    K.put(K.room('lounge',8.,0),bk.mx(W/2,28.,0,W/8.),b,7,'room',.8,lit=(1.,.5)); K.put(K.floor_tiles(round(W,1),3.9),EL.mx(m,28.36,-1.97),b,7,'slab',.8); K.put_soffit(EL,a0,a1,-4.,-.03,30.97,7,'a_white'); rail(EL,a0+.1,a1-.1,28.36,-.2)
    for a,q in((a0,'f'),(a1,'b')): E=F(q,te[0] if q=='f' else te[1]-.3,*((t,t-4.) if q=='f' else (t-4.,t))); wall(E,0,4.,[28.,29.5,30.97],'a_white',mod=1.3)
def plaza_side(op=()):
    o6=6 in op; t=13.4; EF=F('f',14.1,t,-11.7,.05,.1); EL=F('l',t,38.9,14.1,.75,.95); r=random.Random(4)
    # 푸른 유리(상부 매스 아랫면까지 올라간다). 위쪽 끝에 파인 테라스
    LV=[(16.,2.9,4.),(20.,0,4.),(24.,0,4.),(28.,0,4.),(32.,0,2.9)]; n=11; w=EL.L/n; A=EL.A; te=(38.45,31.2)
    segs={f:K.rooms(EL,f,0,EL.L-.4,prob=.55) for f in(5,)}; segs[6]=K.rooms(EL,6,0,EL.L-6.8,prob=.6)
    for z,lo,hi in LV:
        for i in range(n):
            a0,a1=w*i,w*(i+1); s=EL.C((a0+a1)/2); top=under(EL.C(a0))+.15
            if z+lo>top or(o6 and z==28.): continue
            te_=te[1]-1<s<te[0]+1 and z==28.
            h=min(hi,top-z); W=r.random()<.12 and z in(20.,24.); R=cutr(HW if W else HR,lo,h)
            if te_: R=[(2.95,3.33,'s'),(3.33,4.,'s')]
            if R: bay(EL,a0,a1,z,R,2 if W else 1,r.randrange(6),'k_glass',K._litat(segs.get(fl(z)) or [],(a0+a1)/2) or (.4,.6),f=fl(z),**{**HK,'butt':not W,'ends':'in' if W else 'one'})
    if not o6: loggia(EL,te,t)
    post(EL,A(38.68),18.9,31.,.5,.03,'a_white',k='panel')
    for f in(5,6): z=4.*f; L=K.rooms(EF,f,0,EF.L,prob=.75,kinds=('open','lounge','meet','corr')); hband(EF,0,EF.L,z,L,hi=4. if f==5 else 3.3,mod=2.51)
    K.put(K.cached(('gp4',),lambda k:k.cb(-.04,.04,-.04,.04,0,8.4,'k_mull',.004)),_fr(14.1,t,18.9),b,5,'fin',.9)
    soff(14.1,38.9,9.4,t,18.9,lamps=False); E=F('b',38.9,7.4,t); [hband(E,0,E.L,z,[(0,9,(.5,.6))],lo=lo,mod=2.,f=fl(z)) for z,lo in((16.,2.9),(20.,0),(24.,0),(28.,0),(32.,0))]
    for s in(16.,24.,32.,38.3): K.put(K.column(.8,2.4,base=0,mat='a_white',row=1.2),_fr(s,t-.8,16.6),b,4,'col',.8)
    E=F('l',11.,38.9,22.6); n=8; w=E.L/n; [bay(E,w*i,w*(i+1),16.6,[(0,1.2,'v'),(1.2,2.35,'v')],2,i%3,'k_glass',(.8,.6),vcap=(.05,.05,'k_mull'),hcap=(.05,.04,'k_mull'),opens=0,blinds=0) for i in range(n)]
    # 빈 곳의 안쪽 유리벽(여러 층을 통째로 유리로)
    E=F('l',7.4,51.2,38.9); n=6; w=E.L/n
    for f in(4,5,6,7,8):
        if o6 and f==7: continue
        z=4.*f; L=K.rooms(E,f,0,E.L,kinds=('corr','lounge'),prob=.75); [bay(E,w*i,w*(i+1),z,cutr([(0,1.3,'v'),(1.3,2.6,'v'),(2.6,4.,'s')],.6 if f==4 else 0,2.8 if f==8 else 4.),1,i%4,'k_glassd',K._litat(L,w*(i+.5)),vcap=(.06,.16,'k_mull'),hcap=(.05,.04,'k_mull'),opens=0,blinds=0,ends='one') for i in range(n)]
    # 붉은 상자
    s0,s1,t0,t1,z0,z1=50.9,71.5,7.4,15.1,22.9,32.6; m='a_red'; w=.62; E=F('l',t1,s1,s0,.4,.6); S=[54.3+1.556*i for i in range(10)]; rw=[z0,24.05,25.95,27.8,29.7,31.6,z1]; H=[(E.A(s+w),E.A(s),24.1,31.55) for s in S]
    wall(E,0,E.L,rw,m,holes=H,mod=.78,g0=E.A(S[0])); L={f:K.rooms(E,f,0,E.L-(2.4 if o6 and f==7 else .3),kinds=('cell','meet','open','exec'),prob=.7) for f in(6,7)}; q=random.Random(8)
    for s in S: a=E.A(s+w); win(E,a,w,24.1,31.55,[(24.,[(.1,1.1,'v'),(1.1,1.65,'o'),(1.65,3.2,'v'),(3.2,4.,'s')],'k_glass',K._litat(L[6],a+.3),q.randrange(12)),(28.,[(0,1.1,'s'),(1.1,1.65,'o'),(1.65,3.2,'v'),(3.2,3.6,'v')],'k_glass',K._litat(L[7],a+.3),q.randrange(12))],trim='a_red')
    E=F('f',s0,t1,t0); T=[13.2,11.5,9.7]; wall(E,0,E.L,rw,m,holes=[(E.A(x),E.A(x)+w+.1,24.1,31.55) for x in T]+([(E.A(14.),E.L,27.96,32.36)] if o6 else []),mod=.78)
    for i,x in enumerate(T if not o6 else ()): win(E,E.A(x),w+.1,24.1,31.55,[(24.,[(.1,1.1,'v'),(1.1,1.65,'v'),(1.65,3.2,'v'),(3.2,4.,'s')],'k_glass',(.9,.6) if i<2 else (.3,.5),i),(28.,[(0,1.1,'s'),(1.1,1.65,'v'),(1.65,3.2,'v'),(3.2,3.6,'v')],'k_glass',(.8,.6),i+3)],trim='a_red')
    E=F('b',s1,t0,t1); wall(E,0,E.L,rw,m,holes=[(2.2,2.92,24.1,31.55),(4.4,5.12,24.1,31.55)],mod=.78); [win(E,a,.72,24.1,31.55,[(24.,[(.1,3.2,'v'),(3.2,4.,'s')],'k_glass',(.8,.6),1),(28.,[(0,1.1,'s'),(1.1,3.6,'v')],'k_glass',(.6,.6),2)],trim='a_red') for a in(2.2,4.4)]
    flat(s0,s1,t0,t1,z0,m,-1,1.56); flat(s0,s1,t0,t1,z1,m,1,3.1); dark(s0+7,s1-7,t0-.3,t0+.6,z0,z1)
    # 붉은 상자 위의 좁은 유리띠, 아래의 물러난 유리
    dark(s0+1.2,s1-.3,6.6,12.6,32.62,34.75)
    E=F('l',14.55,s1-.2,s0); hband(E,0,E.L,32.,lo=.6,hi=2.85,rows=[(.6,1.33,'v'),(1.33,2.1,'v'),(2.1,2.85,'s')],rowsw=None,seed=1); E=F('f',s0+.05,14.55,7.4); hband(E,0,E.L,32.,lo=.6,hi=2.85,rows=[(.6,1.33,'v'),(1.33,2.1,'v'),(2.1,2.85,'s')],rowsw=None,seed=1)
    E=F('l',11.8,s1,s0); L=K.rooms(E,5,0,E.L,kinds=('open','lounge','corr'),prob=.8,z=17.8); n=14; w=E.L/n; [bay(E,w*i,w*(i+1),17.9,[(0,1.3,'v'),(1.3,3.2,'v'),(3.2,5.,'s')],1,i%4,'k_glass',K._litat(L,w*(i+.5)),vcap=(.05,.06,'k_mull'),hcap=(.05,.05,'k_mull'),opens=0,blinds=0,ends='one') for i in range(n)]
    E=F('b',s1-.02,7.4,11.85); wall(E,0,E.L,[17.7,19.4,21.1,22.9],'a_alu',mod=1.5); E=F('f',s0,11.8,7.4); hband(E,0,E.L,20.,[(0,9,(.8,.6))],lo=0,hi=2.9,mod=2.2,rowsw=None); hband(E,0,E.L,16.,[(0,9,(.8,.6))],lo=1.6,mod=2.2,rowsw=None)
    # 뒷면 몸통
    E=F('b',S1-.1,-6.2,7.4); wall(E,0,E.L,[17.7,20.,20.35,22.2,24.,24.35,26.2,28.,28.35,30.2,32.,32.35,34.8],'a_alu',holes=[(x,x+SW,z+.4,z+3.6) for z in(20.,24.,28.) for x in(1.6,3.2,4.8,8.,9.6,11.2)],mod=.81); q=random.Random(3)
    for z in(20.,24.,28.):
        L=K.rooms(E,fl(z),.3,E.L-.3,prob=.6)
        for x in(1.6,3.2,4.8,8.,9.6,11.2): win(E,x,SW,z+.4,z+3.6,[(z,WR,'k_glass',K._litat(L,x+.4),q.randrange(12))])
    [dark(21.5,64.,-5.5,1.,p_,q_) for p_,q_ in(((20.,27.9),(32.4,34.7)) if o6 else ((20.,34.7),))]; dark(21.5,38.,1.,6.4,20.,27.8)
# ---------------------------------------------------------------- 저층부: 강당 매스와 2층 기단
AR=lambda z0,z1,p=.65:[z0+(z1-z0)*i/max(1,round((z1-z0)/p)) for i in range(max(1,round((z1-z0)/p))+1)]
def low():
    s0,s1,t0,t1,zt=22.6,87.3,-41.3,13.3,17.7; m='a_white'; rz=16.6
    EF=F('f',s0,t1,t0,0,.3); ER=F('r',t0,s0,s1,.3,.65); EB=F('b',s1,t0,-16.4,.65,.8); A=EF.A
    # 앞면: 유리(가로 덮개)와 흰 띠. 위 테두리는 기둥 뒤에서 사선으로 내려간다
    wall(EF,A(-6.),EF.L,AR(13.85,zt),m,bot=[(A(-6.),13.85),(A(-18.6),13.85),(A(-21.6),14.5),(EF.L,14.5)],mod=2.3,g0=EF.L); wall(EF,A(-38.6),EF.L,AR(4.9,14.5),m,mod=2.7); wall(EF,0,EF.L,[3.2,4.05,4.9],m,mod=2.3,g0=EF.L); wall(EF,0,A(-38.6),[9.95,10.65],m,mod=2.3,y=.12)
    flat(s0-.12,s0+.4,-38.6,t1,10.65,'a_trim',1,1.,4.6); flat(s0-.12,s0+.4,-38.6,t1,9.95,'a_trim',-1,1.,4.6); flat(s0-.02,s0+.5,-38.6,t1,4.9,'a_trim',1,1.,4.6)
    y=-.4; kd=('open','lounge','corr','talk','meet'); L1=K.rooms(EF,1,2.6,A(-38.6),kinds=kd,z=4.7,prob=.8,y=y); L2=K.rooms(EF,2,2.6,A(-38.6),kinds=kd,z=10.3,prob=.8,y=y); n=22; w=(A(-38.6)-0)/n; r=random.Random(6)
    for i in range(n):
        c=w*(i+.5); W=r.random()<.3; a=[(j*.63,(j+1)*.63,'v') for j in range(8)]; u=[(0,.6,'s'),(.6,1.2,'v'),(1.2,2.4,'v'),(2.4,3.,'v'),(3.,3.85,'s')] if W else [(j*.6,(j+1)*.6 if j<5 else 3.85,'v') for j in range(6)]
        bay(EF,w*i,w*(i+1),4.92,a,1,r.randrange(6),'k_glass',K._litat(L1,c),y=y,f=1,**{**HK,'blinds':.1}); bay(EF,w*i,w*(i+1),10.65,u,2 if W else 1,r.randrange(6),'k_glass',K._litat(L2,c),y=y,f=2,**{**HK,'butt':not W,'ends':'in' if W else 'one'})
    E=F('l',-38.6,s0+.4,s0); wall(E,0,.4,AR(4.9,14.5,1.3),'a_trim',mod=.4,grp=1); E=ed((s0,-18.6),(s0,-38.6)); soff(s0,s0+.4,-38.6,-21.,14.5,lamps=False)
    # 1층: 뒤로 물러난 유리와 굵은 기둥
    E=F('f',26.2,t1-1.,-39.9,0,.3); L=K.rooms(E,0,.2,E.L,kinds=('open','lounge','corr','pantry'),prob=.8,z=-.36); n=20; w=E.L/n; r=random.Random(2)
    for i in range(n):
        if i in(4,5,12,13): continue
        bay(E,w*i,w*(i+1),0,[(.05,.6,'v'),(.6,1.2,'v'),(1.2,1.8,'v'),(1.8,2.4,'v'),(2.4,3.2,'s')],1,r.randrange(6),'k_glass',K._litat(L,w*(i+.5)),**{**HK,'blinds':0},f=0)
    for i in(5,13): K.put(K.door(round(w*2,2),2.4,H=3.2),E.mx(w*i,0),b,0,'bay',E.u(w*i))
    soff(s0+.05,26.2,-39.9,t1,3.2); [rcol(23.9,t,0,3.25,.62,row=1.1,base=True) for t in(10.,2.,-6.,-16.2,-25.,-34.)]
    # 오른쪽 면: 비스듬히 잘린 큰 유리(모서리가 둥글다)
    B=ER.A; wall(ER,0,ER.L,AR(.45,5.1,.66)[:-1]+AR(5.1,13.9,.677)[:-1]+AR(13.9,zt,.64),m,poly=PO(B),mod=4.6,g0=ER.L,grp=1); aud(ER,B)
    K.put_run(ER,0,0,0,ER.L,lambda L,a,c:K.cached(('plinth',round(L,3)),lambda k:k.cb(-L/2+.004,L/2-.004,-.2,.05,0,.44,'k_gran',.008)),'panel',3.2)
    # 뒷면과 안쪽 면
    wall(EB,0,EB.L,AR(.45,zt),m,holes=[(3.1,21.6,4.92,13.9)],mod=2.3); K.put(jamb(18.5,8.98,.42),EB.mx(12.35,4.92),b,2,'panel',.7); K.put_run(EB,0,0,0,EB.L,lambda L,a,c:K.cached(('plinth',round(L,3)),lambda k:k.cb(-L/2+.004,L/2-.004,-.2,.05,0,.44,'k_gran',.008)),'panel',3.2)
    L=K.rooms(EB,1,3.1,21.6,kinds=('corr','lounge'),z=4.6,y=-.4,prob=.7)+[]; K.rooms(EB,2,3.1,21.6,kinds=('corr','open'),z=9.1,y=-.4,prob=.6); [bay(EB,3.1+w_*i,3.1+w_*(i+1),4.92,[(j*.5,(j+1)*.5,'v') for j in range(18)],1,i%5,'k_glass',K._litat(L,3.1+w_*(i+.5)),y=-.4,f=2,**HK) for w_ in(18.5/7,) for i in range(7)]
    E=F('l',-16.4,s1,71.4); wall(E,0,E.L,AR(.45,zt),m,holes=[(4.,11.,.45,3.7)],mod=2.3); K.put(K.door(3.6,2.45,H=3.3),E.mx(7.5,.0,-.3),b,0,'bay',.8); [K.put(K.glazing(1.7,1,[(.05,2.45,'v'),(2.45,3.3,'s')],1,yg=-.1,vcap=(.05,.05,'k_mull'),hcap=(.05,.05,'k_mull'),blinds=0,opens=0),E.mx(a,0,-.3),b,0,'bay',.8,lit=(1,.6)) for a in(4.85,10.15)]
    # 광장 쪽 면(로비 앞까지): 유리 한 칸 뒤로 가로로 긴 금속 패널
    E=F('l',t1,41.,s0,.8,1.); wall(E,0,E.A(24.9),AR(4.9,zt),m,mod=2.3); wall(E,0,E.L,[3.2,4.05,4.9],m,mod=2.3); post(E,E.A(24.9),4.9,14.2,.16,.05,'a_trim')
    for z,R in((4.92,[(j*.63,(j+1)*.63,'v') for j in range(8)]),(10.65,[(j*.6,(j+1)*.6 if j<5 else 3.85,'v') for j in range(6)])): bay(E,E.A(24.9),E.L-.4,z,R,1,2,'k_glass',(.8,.6),y=-.1,**HK)
    wall(E,E.A(24.9),E.L,[9.95,10.65],m,mod=2.3); E2=F('l',t1,41.,30.) ; L=K.rooms(E2,0,0,E2.L,z=-.36,prob=.5,y=-1.05); E3=F('l',-39.9,26.2,s0); wall(E3,0,E3.L,[0,.45,1.8,3.2],'a_white',mod=1.8); E3=F('f',s0,-39.9,t0); wall(E3,0,E3.L,[0,.45,1.8,3.2],'a_white',mod=1.4,grp=1)
    n=5; w=E2.L/n; [bay(F('l',t1-1.,41.,26.2),w*i*1.36,w*(i+1)*1.36,0,[(.05,.6,'v'),(.6,1.2,'v'),(1.2,1.8,'v'),(1.8,2.4,'v'),(2.4,3.2,'s')],1,i,'k_glass',(.8,.6),**HK) for i in range(n)]
    for E,a,c in((EF,A(-10.),EF.L),(ER,0,ER.L),(EB,0,EB.L),(F('l',-16.4,s1,71.4),0,15.9),(F('l',t1,41.,30.9),0,10.1)): sweep(E,[(a,zt),(c,zt)],COP,'a_trim',4)
    for E in(F('b',s0+.35,t0+.35,-11.),F('l',t0+.35,s1-.35,s0+.35),F('f',s1-.35,-16.7,t0+.35),F('r',-16.75,71.4,s1-.35)): wall(E,0,E.L,[rz,zt-.04],m,mod=2.3,k='roof')
    garden(s0,s1,t0,rz); dark(29.5,82,-33.,-16.,.0,16.2,'k_conc',0); dark(29.5,40.,-16.,6.,0.,16.2,'k_conc',0); slab(s0+.3,71.2,-16.4,t1-.3,rz-.35,.36,'k_roof',f=4)
def PO(B): z=[5.1,5.25,5.6,6.2,12.9,13.35,13.72,13.86,13.9]; bl=lambda q:float(np.interp(q,[5.1,13.9],[33.3,38.5])); L=[bl(5.1)+.95,bl(5.25)+.42,bl(5.6)+.08,bl(6.2),bl(12.9),bl(13.35)+.1,bl(13.72)+.42,bl(13.86)+.8,bl(13.9)+1.1]; br=lambda q:float(np.interp(q,[5.1,12.9],[60.9,80.3])); R=[br(5.1),br(5.25),br(5.6),br(6.2),87.3,87.3,87.3,87.3,87.3]; return z,[B(q) for q in L],[B(q) for q in R]
def aud(ER,B):
    """강당 옆 큰 유리: 가로살 .5 m 간격, 뒤로 물러난 유리, 테두리 마감, 안쪽 로비"""
    z,L,R=PO(B); y=-.42; lf=lambda q:float(np.interp(q,z,L)); rt=lambda q:float(np.interp(q,z,R)); n=round((13.9-5.1)/.5); D=(13.9-5.1)/n; mod=2.7
    E=ER.sub(0,None,y)
    for i in range(int(L[0]//mod)-1,int(ER.L//mod)+1):                             # 세로 2.7 m 폭의 유리 줄. 비스듬한 끝은 벽이 앞에서 가린다
        a0,a1=i*mod,min((i+1)*mod,ER.L); m=(a0+a1)/2
        if a1-a0<.3: continue
        rows=[(5.1+D*j,5.1+D*(j+1),'v') for j in range(n) if a1>lf(5.1+D*(j+.5))-1.2 and a0<rt(5.1+D*(j+1))+.2]
        if rows: z0=rows[0][0]; bay(ER,a0,a1,z0,[(p-z0,q-z0,k) for p,q,k in rows],1,i%5,'k_glass',(.55,.45),y=y,f=2,**{**HK,'hcap':(.05,.16,'k_mull'),'blinds':0})
    # 구멍 둘레의 옆면(밝은 금속 띠)
    P=[(l,q) for l,q in zip(L,z)]; Q=[(r,q) for r,q in zip(R,z)]; loop=P[::-1]+[(L[0]+2,z[0])][:0]+Q
    def ring(k):
        N=len(loop)
        for i in range(N):
            a,c=loop[i],loop[(i+1)%N]
            if abs(a[0]-ER.L)<.01 and abs(c[0]-ER.L)<.01: continue
            k.add([(-(a[0]-30),.012,a[1]),(-(c[0]-30),.012,c[1]),(-(c[0]-30),y-.05,c[1]),(-(a[0]-30),y-.05,a[1])],[(0,1,2,3),(3,2,1,0)],'a_trim')
    K.put(K.cached(('audring',),ring),ER.mx(30.,0),b,2,'panel',.5)
    # 안쪽: 갈색 벽, 두 층 바닥, 등, 사람
    I=ER.sub(B(33.),ER.L-.3,-.5); f0=K.rooms(I,1,0,I.L,z=4.7,kinds=('corr','lounge','corr','talk'),prob=.75,col=True); K.rooms(I,2,4.,I.L,z=9.2,kinds=('corr','lounge'),prob=.6)
    post(F('b',87.3,-41.3,-16.4),.35,12.85,13.95,.7,.0,'a_white',k='panel')
def tree(var):
    """옥상 화단의 낮은 나무: 여러 갈래 줄기와 잎"""
    r=random.Random(var); tips=[]
    def fn(k):
        for i in range(5):
            a=i*1.257+r.random()*.6; p=Vector((.12*math.cos(a),.12*math.sin(a),0)); d=Vector((math.cos(a)*.34,math.sin(a)*.34,1)).normalized(); rad=.045
            for j in range(4):
                q=p+d*(.62+.1*r.random()); k.rod(p,q,rad,M['a_brown'],6); p=q; rad*=.72; d=(d+Vector((r.uniform(-.35,.35),r.uniform(-.35,.35),.12))).normalized()
                if j: tips.append((p,.42+.1*j)); e=(d+Vector((r.uniform(-.9,.9),r.uniform(-.9,.9),.1))).normalized(); k.rod(p,p+e*.55,rad*.7,M['a_brown'],5); tips.append((p+e*.55,.5))
        for c,R in tips:
            for _ in range(46): v=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,.7))); v=c+v*R*.5; u=Vector((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.5,.5))).normalized()*.085; w=u.orthogonal().normalized()*.04; k.quad([v-u,v-w,v+u,v+w],'k_leaf')
    return K.cached(('atree',var),fn,origin='')
def shrub(var):
    """화단의 낮은 떨기나무"""
    def fn(k):
        r=random.Random(40+var)
        for _ in range(620): a,q=r.random()*6.283,r.random()**.5; h=(1-q*q)**.5; R=.52*r.uniform(.72,1.05); c=Vector((R*q*math.cos(a),R*q*math.sin(a),.06+.62*h*r.uniform(.7,1.05))); u=Vector((math.cos(a)*q,math.sin(a)*q,h*.9+.1)); u=(u+Vector((r.uniform(-.8,.8),r.uniform(-.8,.8),r.uniform(-.5,.5)))).normalized()*.05; w=u.orthogonal().normalized()*.024; k.quad([c-u,c-w,c+u,c+w],'k_leaf')
    return K.cached(('ashrub',var),fn,origin='')
def garden(s0,s1,t0,z):
    """강당 지붕의 옥상정원: 초화, 데크 길, 디딤판, 긴 의자, 낮은 나무"""
    slab(s0+.4,s1-.4,t0+.4,-16.8,z-.35,.36,'k_roof',f=4); fu=K.furniture()
    for a,c,p,q in((s0+1.2,s1-1.2,t0+1.2,t0+6.4),(s0+1.2,s0+9.,-34.4,-20.),(s1-12.,s1-1.2,-34.4,-18.)): K.put(K.cached(('grd',round(c-a,1),round(q-p,1)),lambda k:(k.cb(-(c-a)/2,(c-a)/2,-(q-p)/2,(q-p)/2,0,.16,'k_galv',.006),k.b(-(c-a)/2+.05,(c-a)/2-.05,-(q-p)/2+.05,(q-p)/2-.05,.1,.22,'a_sedum')),origin=''),_fr((a+c)/2,(p+q)/2,z+.01),b,4,'roof',.4)
    for i in range(5): flat(33.5+i*8.2,38.7+i*8.2,-34.2,-24.,z+.07,'k_deck',1,2.6,.17,k='roof',f=4,grp=14); K.put(fu[1],_fr(36+i*8.2,-26,z+.08),b,4,'rail',.4); K.put(fu[i%2*2],_fr(35+i*8.2,-30.5,z+.08),b,4,'rail',.4)
    flat(32,75,-22.5,-18.,z+.07,'k_deck',1,2.6,.17,k='roof',f=4,grp=14); r=random.Random(12)
    for i in range(76):
        s,t=(s0+2.2+i*1.15+r.uniform(-.3,.3),t0+1.9+r.uniform(-.25,.25)) if i<54 else (s1-11+r.uniform(0,9.),r.uniform(-33.6,-19)) if i%2 else (s0+1.8+r.uniform(0,6.4),r.uniform(-33.6,-21)); K.put(shrub(i%3),_fr(s,t,z+.17)@Matrix.Rotation(r.random()*6,4,'Z')@Matrix.Scale(r.uniform(.7,1.25),4),b,4,'tree',.5)
    for s,t in((34,-37.6),(35.8,-38.6),(37,-36.6),(49,-38),(51,-37),(52.6,-38.9),(63,-37.4),(64.6,-38.6),(79,-37.5),(80.6,-36.6),(78,-26),(80,-24.5),(26,-26),(27.4,-24.4)): K.put(tree(r.randrange(3)),_fr(s,t,z+.2)@Matrix.Rotation(r.random()*6,4,'Z')@Matrix.Scale(r.uniform(.85,1.25),4),b,4,'tree',.5)
# ---------------------------------------------------------------- 로비홀
LR=[(0.05,2.45,'v'),(2.45,3.6,'v')]
def lobby(op):
    s0,se,s1,t0,t1=41.,80.5,83.6,13.3,30.; sl=s0+28.2; ti=12.93; o1=1 in op; g='k_clear' if o1 else 'k_glass'; m='a_white'; zg=17.3; zt=18.7; EF=F('f',s0,t1,t0,.0,.1); EL=F('l',t1,s1,s0,.75,1.); EB=F('b',s1,t0,t1,.7,.75); LT=(1.0,.35)
    H=dict(vcap=(.06,.10,'k_mull'),hcap=(.055,.05,'k_mull'),opens=0,blinds=0,ends='one')
    # 출입구 면: 아래는 문, 흰 띠 보, 위로 두 단의 높은 유리
    lv=[(5.6,[(0,1.1,'v'),(1.1,2.9,'v'),(2.9,4.9,'v')]),(11.4,[(0,.6,'v'),(.6,2.75,'v'),(2.75,3.9,'v'),(3.9,5.9,'v')])]; n=4; w=EF.L/n
    for z,R in lv: [bay(EF,w*i,w*(i+1),z,R,3,i,g,LT,f=fl(z),**{**H,'ends':'one' if i else 'full'}) for i in range(n)]
    wall(EF,0,EF.L,[4.5,5.6],m,mod=1.39,y=.05); wall(EF,0,EF.L,[10.5,11.4],m,mod=1.39,y=.02); wall(EF,0,EF.L,[zg,zt],m,mod=1.39)
    for i in range(n):
        if i in(1,2): K.put(K.door(round(w,2),2.45,H=3.5),EF.mx(w*(i+.5),0),b,0,'bay',.05)
        else: bay(EF,w*i,w*(i+1),0,LR,3,i,g,LT,**H)
    flat(s0,s0+.02+.3,t0,t1,3.6,'a_trim',-1,1.,2.8); wall(EF,0,EF.L,[3.6,4.5],m,mod=1.39)
    # 광장 쪽 긴 면. 흰 틀이 뒤쪽 끝을 감싸고 아래에서 사선으로 내려와 캐노피로 이어진다
    n=9; w=(se-s0)/n; a0=EL.A(se)
    for i in range(n):
        c=EL.C(a0+w*(i+.5))
        for z,R in lv: bay(EL,a0+w*i,a0+w*(i+1),z,R,3,i%5,g if c<sl else 'k_glass',LT,f=fl(z),**{**H,'ends':'one' if i else 'full'})
        for z,R in((.0,[(.05,1.2,'v'),(1.2,2.7,'v'),(2.7,4.04,'v')]),(4.04,[(0,1.56,'v')]),(10.5,[(0,.9,'v')])): bay(EL,a0+w*i,a0+w*(i+1),z,R,3,i%5,g if c<sl else 'k_glass',LT,**{**H,'ends':'one' if i else 'full'})
    fr=.55; wall(EL,0,EL.L,[zg,18.,zt],m,mod=2.2,y=fr); wall(EL,0,a0,AR(.0,zg,1.5),m,mod=1.55,y=fr); flat(s0-.0,s1,t1,t1+fr,zt,'a_trim',1,2.2); flat(s0,se,t1,t1+fr,zg,m,-1,2.2); E=F('f',s0,t1+fr,t1); wall(E,0,fr,[zg,18.,zt],m,mod=.6,grp=1); E=F('f',se,t1+fr,t1); wall(E,0,fr,AR(.0,zg,1.5),m,mod=.6,grp=1)
    bm=[(EL.A(s1),9.85),(EL.A(64.2),9.85),(EL.A(43.),3.72)]; pr=[(-.02,0),(fr,0),(fr,.95),(-.02,.95)]                  # 사선 보
    sweep(EL,bm,pr,m,2,'panel',seg=2.2); sweep(EL,[(a,z+.95) for a,z in bm],[(-.02,0),(fr+.02,0),(fr+.02,.03),(-.02,.03)],'a_trim',2,'panel',seg=4.4)
    E=F('b',s1,t0,t1+fr); wall(E,0,E.L,AR(.0,zt,1.5),m,mod=2.2,holes=[(3.,12.,6.,15.)]); K.put(jamb(9.,9.,.25),E.mx(7.5,6.),b,2,'panel',.7); hh=[(j*1.5,(j+1)*1.5,'v') for j in range(6)]; [bay(E,3+3*i,6+3*i,6.,hh,2,i,'k_glass',(.7,.6),y=-.2,vcap=(.05,.05,'k_mull'),hcap=(.05,.05,'k_mull'),opens=0,blinds=0) for i in range(3)]
    E=F('r',t0,71.5,s1); wall(E,0,E.L,AR(.0,zt,1.5),m,holes=[(a,a+.8,6.,15.) for a in(5.5,7.1,8.7)],mod=2.2); [win(E,a,.8,6.,15.,[(z,WB,'k_glass',(.7,.6) if i!=1 else (.02,.5),i) for z in(4.,8.,12.)]) for i,a in enumerate((5.5,7.1,8.7))]
    for E in(F('b',s0+.3,t0,t1+.2),F('r',t1+.2,s0+.3,s1-.3),F('f',s1-.3,t1+.2,t0),F('l',t0+.3,s1-.3,s0+.3)): wall(E,0,E.L,[17.8,zt-.03],m,mod=2.2,k='roof')
    for E in(EF,EL,F('b',s1,t0,t1+fr),F('r',t0,s0,s1)): sweep(E,[(0,zt),(E.L,zt)],[(p+(fr if E is EL else 0),q) for p,q in COP],'a_trim',4)
    # 계단 위 출입구(흰 문틀)
    E=EL; a=E.A(74.4); K.frame(E,a,a+6.6,4.02,7.75,1,.55,.9,'a_white',back=-.05); K.put(K.door(5.4,2.45,H=3.15),E.mx(a+3.3,4.06,.12),b,1,'bay',.8)
    # 구조: 바닥, 지붕(천창 다섯 줄과 깊은 흰 보), 둥근 기둥, 등
    flat(s0+.1,sl,ti,t1-.1,.03,'a_floor',1,.9,.9,k='slab',f=0,grp=6); xs=[s0+.4+(sl-s0-.4)/7*i for i in range(8)]; zc=16.75
    for i in range(7):
        a,c=xs[i],xs[i+1]; K.put(K.cached(('lrf',),lambda k:(k.b(0,1.5,-.25,t1-t0-.4,zc,18.2,'a_ceil'),k.b(3.6,4.1,-.25,t1-t0-.4,zc,18.2,'a_ceil'),k.b(1.5,3.6,-.25,4.2,zc,18.2,'a_ceil'),k.b(1.5,3.6,15.2,t1-t0-.4,zc,18.2,'a_ceil'),k.cb(1.38,1.5,3.6,15.8,14.9,18.0,'a_ceil',.01),[k.cb(1.45,3.65,y-.05,y+.05,18.2,18.5,'k_galv',.006) for y in np.linspace(4.2,15.2,7)]+[k.cb(x-.06,x+.06,4.15,15.25,18.2,18.52,'k_galv',.006) for x in(1.45,3.65)]),origin=''),_fr(a,t0+.2,0),b,4,'roof',.8)
        me=K.cached(('lgl',),lambda k:[k.quad([(1.5,4.25+1.83*j,18.46),(3.6,4.25+1.83*j,18.46),(3.6,6.05+1.83*j,18.46),(1.5,6.05+1.83*j,18.46)],'k_clear') for j in range(6)],origin=''); K.put(me,_fr(a,t0+.2,0),b,4,'bay',.8)
        lm=K.cached(('llm',),lambda k:[(k.lathe((x,y,zc-.006),[(.14,0),(.17,-.004),(.17,.006)],M['k_white'],18),k.add([(x+.14*math.cos(-6.283*q/16),y+.14*math.sin(-6.283*q/16),zc-.004) for q in range(16)],[tuple(range(16))],'a_lamp')) for x,y in((.75,1.8),(.75,6.),(.75,10.4),(.75,14.6),(2.5,2.4),(3.85,8.2),(3.85,15.6))],origin=''); o1 or K.put(lm,_fr(a,t0+.2,0),b,4,'light',.8,lg='city')
    dark(s0+.12,s0+.42,t0,t1-.2,zc,18.2,'a_ceil',4); slab(sl,s1-.3,t0,t1-.3,17.8,.4,'k_roof',f=4); sweep(F('f',s0+.4,t1-.3,t0),[(0,18.25),(16.4,18.25)],[(-.1,0),(.0,0),(.0,.4),(-.1,.4)],'a_trim',4)
    if not o1:
        for s in(47.6,55.6,63.6): rcol(s,t1-1.3,0,16.8,.5,row=2.4)
        [rcol(s0+1.3,t,0,16.8,.5,row=2.4) for t in(28.7,21.6)]; E=F('f',sl,t1-.1,ti); wall(E,0,E.L,AR(0,16.7,1.4),'a_stone',mod=1.2)
        E=F('l',ti,sl,s0); wall(E,0,E.L,AR(0,16.7,1.4),'a_stone',mod=1.2)
    dark(sl+.2,s1-7.5,t0+.4,t1-7.5,0,17.7,'k_conc',0)
    for z,n in((-.36,0),(4.65,1),(11.,2)): K.rooms(EL,n,.5,EL.A(sl+.2),z=z,kinds=('lounge','corr','open'),prob=.85)
    E=F('b',71.45,-16.4,t0); wall(E,0,E.L,AR(.0,zt-1.,1.5),m,mod=2.2,holes=[(6.,20.,.05,3.4),(4.,24.,6.,9.),(4.,24.,11.,14.)]); [bay(E,a,a+2.5,z,[(0,1.4,'v'),(1.4,3.,'v')],2,i%4,'k_glass',(.8,.6),y=-.15,vcap=(.05,.04,'k_mull'),hcap=(.05,.04,'k_mull'),opens=0,blinds=.2) for z in(6.,11.) for i,a in enumerate(np.arange(4.,24.,2.5))]; [K.put(jamb(20.,3.,.2),E.mx(14.,z),b,fl(z),'panel',.6) for z in(6.,11.)]; [bay(E,a,a+2.8,0,[(.05,2.4,'v'),(2.4,3.4,'s')],2,1,'k_glass',(.9,.6),y=-.15,vcap=(.05,.04,'k_mull'),hcap=(.05,.04,'k_mull'),opens=0,blinds=0) for a in np.arange(6.,20.,2.8)]
    for z in(5.7,10.7): K.rooms(E,fl(z),4.,24.,z=z,prob=.6)
# ---------------------------------------------------------------- 원형 구멍 캐노피
def canopy():
    s0,s1,t0,t1,z0,z1=19.2,41.,13.3,30.55,3.72,4.65; cx,cy=28.6,22.; Ro,Ri,zl=6.3,4.9,5.35; N=20; m='a_white'; an=[2*math.pi*(i+.5)/N for i in range(N+1)]; ring=lambda R:[(cx+R*math.cos(a),cy+R*math.sin(a)) for a in an[:-1]]
    def cells(R,dx,dy,raw_=0):
        """직사각형 칸에서 다각형 구멍을 뺀 볼록 조각들"""
        P=ring(R); nx,ny=round((s1-s0)/dx),round((t1-t0)/dy); w,h=(s1-s0)/nx,(t1-t0)/ny; o=[]
        for i in range(nx):
            for j in range(ny):
                C=[(s0+i*w,t0+j*h),(s0+(i+1)*w,t0+j*h),(s0+(i+1)*w,t0+(j+1)*h),(s0+i*w,t0+(j+1)*h)]; L=[]; c=((C[0][0]+C[2][0])/2-cx,(C[0][1]+C[2][1])/2-cy); far=min(math.hypot(p[0]-cx,p[1]-cy) for p in C)
                if far>R: L=[C]
                elif max(math.hypot(p[0]-cx,p[1]-cy) for p in C)>R*.985:
                    rest=C                                            # 가장 가까운 변 두세 개로 잘라 조각을 줄인다
                    for q in range(N):
                        A,B=P[q],P[(q+1)%N]; out=clip(rest,B,A)
                        if len(out)>2: L.append(out)
                        rest=clip(rest,A,B)
                        if len(rest)<3: break
                L=[P_ for P_ in L if raw_ or good(P_)]; o.append((i,j,(s0+(i+.5)*w,t0+(j+.5)*h),L))
        return o
    r=random.Random(1)
    for i,j,c,L in cells(Ro,1.56,1.44):
        if not L: continue
        lm=i%3==1 and j%3==1 and len(L)==1; key=('cn',lm,tuple(tuple((round(p[0]-c[0],3),round(p[1]-c[1],3)) for p in P) for P in L))
        def fn(k):
            for P in key[2]: cass(k,[(p[0],-p[1]) for p in P][::-1],lambda a,q,y:(a,-q,-y),m,.012)
            if lm: k.lathe((0,0,-.006),[(.09,0),(.115,-.004),(.115,.006)],M['k_white'],18); k.add([(.09*math.cos(-6.283*g/16),.09*math.sin(-6.283*g/16),-.005) for g in range(16)],[tuple(range(16))],'a_down')
        K.put(K.cached(('cn',hash(key)),fn,origin=''),_fr(*c,z0),b,1,'soffit',(c[0]-19)/22,lg='city' if lm else None)
    def topf(k):                                                              # 윗면
        for i,j,c,L in cells(Ro-.3,4.4,4.3,1):
            for P in L: k.add([(p[0]-cx,p[1]-cy,0) for p in P],[tuple(range(len(P)))],'k_galv')
        for i,j,c,L in cells(Ro,1.56,1.44,1):
            for P in L: k.add([(p[0]-cx,p[1]-cy,z0-z1+.025) for p in P][::-1],[tuple(range(len(P)))],'k_flash')
    K.put(K.cached(('ctop',),topf,origin=''),_fr(cx,cy,z1),b,1,'roof',.5)
    pf=[(Ro,z0),(5.78,z0+.42),(5.3,z0+.95),(Ri,zl)]                              # 구멍: 위로 갈수록 좁아지며 휜 깔때기
    def sec(k):
        q=math.pi/N; e=lambda R,z,s:Vector((R*math.cos(s*q),R*math.sin(s*q),z-z0))
        for (R0,h0),(R1,h1) in zip(pf,pf[1:]):
            P=[e(R0,h0,1),e(R0,h0,-1),e(R1,h1,-1),e(R1,h1,1)]; n=(P[1]-P[0]).cross(P[2]-P[1]).normalized();
            if n.z>0: P=P[::-1]; n=-n
            x=(P[1]-P[0]).normalized(); y=n.cross(x); D=[((p-P[0])@x,(p-P[0])@y) for p in P]; o=P[0]; cass(k,D,lambda a,c,d:tuple(o+x*a+y*c+n*d),m,.012)
        k.rod(e(Ro,z0-.004,-1),e(Ro,z0-.004,1),.028,M['a_trim'],8); k.rod(e(Ri,zl,-1),e(Ri,zl,1),.03,M['a_trim'],8)
        a,c=e(Ri+.02,zl+.01,1),e(Ri+.02,zl+.01,-1); d,f=e(Ro-.05,z1-.02,-1),e(Ro-.05,z1-.02,1); k.add([a,c,d,f],[(0,1,2,3),(3,2,1,0)],'k_galv')
    me=K.cached(('csec',),sec,origin=''); [K.put(me,_fr(cx,cy,z0)@Matrix.Rotation(2*math.pi*i/N,4,'Z'),b,1,'soffit',i/N) for i in range(N)]
    for E in(F('f',s0,t1,t0),F('l',t1,s1-.6,s0),F('r',t0,s0,22.6)): wall(E,0,E.L,[z0,z1],m,mod=1.56,fz=1); sweep(E,[(0,z1),(E.L,z1)],COP,'a_trim',1)
    # 브이자 기둥 세 벌과 굵은 기둥 하나
    def V(s,t,p,q):
        K.put(K.cached(('vbase',),lambda k:(k.cb(-.95,.95,-.55,.55,-.05,.34,'k_gran',.012),k.b(-1.5,1.5,-1.1,1.1,-.02,.035,'a_grav')),origin=''),_fr(s,t,0)@(Matrix.Rotation(math.pi/2,4,'Z') if p[0]==q[0] else Matrix()),b,0,'col',.1)
        for e in(p,q): d=((e[0]-s)*.12,(e[1]-t)*.12); rcol(s+d[0]*.6,t+d[1]*.6,.18,z0+.12,.36,top=e,row=1.15)
    V(20.3,26.5,(20.3,28.8),(20.3,24.2)); V(20.3,20.6,(20.3,22.9),(20.3,18.3)); V(36.2,29.6,(33.9,29.6),(38.5,29.6)); rcol(20.6,15.4,0,z0+.05,.62,row=1.2,base=True); [uplight(s,t,.04,.055) for s,t in((22.6,26.5),(22.6,20.6),(33.4,27.4),(35.,16.6),(24.6,15.6))]
# ---------------------------------------------------------------- 광장 쪽 벽의 글자와 간판
def boards():
    """붉은 A 두 개(앞·뒤 끝 위)와 두 연구회 간판. 자리는 ref2/ext_00, ext_02 의 패널 줄눈에서 읽었다. 맨 마지막에 부른다(F 의 번호가 바뀌면 창과 방의 난수가 달라진다)"""
    E=F('l',T1,S1,S0,.56,1.); p=lambda me,s,z,y=0.:K.put(me,E.mx(E.A(s),z,y),b,fl(z+.5),'panel',E.u(E.A(s)))
    p(SG.letter('A'),-.68,45.2); p(SG.letter('A'),70.2,45.); SG.nrc(p); SG.nst(p)
# ---------------------------------------------------------------- 조립
def build(open_floors=()):
    mats(); op=set(open_floors); tower(op); stone(); glassbox(); framebox(); plaza_side(op); low(); lobby(op); canopy(); boards()
