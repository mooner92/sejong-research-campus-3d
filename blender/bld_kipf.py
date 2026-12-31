"""조세재정연구원(KIPF) 청사와 부지.  build() / STOP
===============================================================================
[좌표] 부지 좌표 (u,v): 원점은 법제연구원 서쪽 모서리, u=남서→북동(국책연구원로와 나란함), v=남동→북서(시청대로 쪽). w2(u,v)→월드. bld_klri.py 도 같은 좌표와 도구를 가져다 쓴다
  본동  u -14..66, v 58..84 (P13 에서 15도 꺾임)   별동 u 28..69, v 17..42   저층 금속 상자 뱃머리 (69.5,90.5)   앞마당 v 84..105   안마당 v 24..60
  Z1 마당과 1층 바닥(3.35)   ZL 본동 층 바닥, ZA 별동 층 바닥(Z1 에서 잰 높이)   M_ 본동 외곽, m[0]남서 끝 m[1]남동 m[2] m[3]꺾인 남동 m[4]북동 끝 m[5]북서(북쪽) m[6]북서(남쪽)
[층] 본동 북서면: 1층 돌과 유리 / 2층 금속 상자 / 3·4층 짙은 돌 / 5층 유리 띠 / 6~8층 밝은 돌. 남서쪽 1/3 은 밝은 돌이 땅까지 내려온다
  별동: 지붕이 두 단이다. 맨 위층은 북동쪽(길 쪽)에만 있고 남서쪽은 한 단 낮은 갈색 옥상 정원이다. 준공 사진과 위성사진에 맞춘 것이라 평평하게 되돌리지 않는다. 낮은 단의 벽과 지붕 높이는 HL, ZR
[땅] 지도의 땅은 시청대로가 -4, 국책연구원3로가 3→11 m 로 기울어 있다. G(u,v) 가 부지의 마당과 길가 보도를 부드럽게 잇는 땅 높이다(grade() 가 한 번 풀어 CACHE 에 남긴다)
  지형(sur_land)보다 늘 .10 이상 높다. LOT 은 이 땅이 덮는 범위(월드 좌표). 배경의 나무와 풀은 이 안을 비워야 한다
  길가 보도 높이는 zNE, zSE, zNW 표에 적혀 있다(sur_road 의 geo 를 잰 값). 도로 높이가 바뀌면 표를 다시 재고 GV 를 올린다. 재질을 바꾸면 MV 를 올린다
[3층 연결부] link(): 저층 지붕 위에서 별동과 본동을 잇는 유리방과 밝은 금속 지붕.  [모퉁이 길] PTH: 교차로에서 앞마당으로 오르는 판석 길
[land.py 빌려 쓰기] with site('KIPF',z,su,sv): L.pave(..) 처럼 쓰면 (s,t) 자리에 (u,v) 가 들어가고, su·sv 만큼 기운 바닥에 놓인다(세로선은 곧게 선다)
===============================================================================
"""
from lib import *
import facade as K, land as L, os
CACHE='/srv/render/nb_cache/'; GV='g14'; MV='m3'; b_='KIPF'; W=lambda q:round(float(q),3)
O2=np.array([-267.87,-326.69]); UU=np.array([43.94,57.13]); UU=UU/np.linalg.norm(UU); VV=np.array([-UU[1],UU[0]]); A2=math.atan2(UU[1],UU[0])
def w2(u,v): p=O2+UU*u+VV*v; return float(p[0]),float(p[1])
def uv2(x,y): d=np.array([x,y])-O2; return float(d@UU),float(d@VV)
Z1=3.35; Z2=9.30                                     # 조세연 마당, 법제연 1층 바닥
STOP=((*w2(85.5,124.5),5.6),(*w2(42.,77.),15.4),21.)
FP=[(-13.65,82.96),(-11.28,64.19),(35.68,63.97),(40.64,42.06),(34.25,42.27),(28.56,19.43),(51.43,18.6),(68.61,17.22),(61.2,38.58),(47.78,41.08),(43.14,62.75),(60.71,58.09),(65.93,76.03),(32.66,84.36)]
M_=[FP[i] for i in(0,1,2,10,11,12,13)]; A_=[FP[i] for i in(3,4,5,7,8,9)]
ZL=[0,4.9,9.3,13.5,17.7,21.8,26.1,30.4,34.7]; ZA=[0,4.7,9.3,13.3,17.5,21.7]; PB=4.55; PT=9.75          # 저층 상자 아랫면과 윗면
N1=(69.5,90.5); CH=[(17.,63.55),(35.3,63.45),(40.15,42.5),(33.75,42.72),(28.,18.98),(69.25,16.73),(62.0,38.8),(61.9,43.2),(62.2,48.4),(62.9,54.4),(63.9,61.),(65.2,68.6),(66.7,76.6),(68.1,83.8),N1]
LOTUV=[(-20.8,-43.9),(66.,-43.9),(84.3,-42.6),(84.3,121.7),(40.,121.2),(0.,119.5),(-43.6,115.2),(-39.,84.),(-32.8,40.),(-27.,0.)]; LOT=[w2(*p) for p in LOTUV]
VIEW=[w2(*p) for p in((-36.,-72.),(17.,-64.),(17.,-52.),(-36.,-52.))]                    # 법제연 대표 구도 바로 앞
# ================================================================ 재질
def mats():
    K.mats(); L.plantmats(); L.hardmats()
    if 'k_sl' in M:
        try: ok=M['k_sl'].get('v')==MV
        except ReferenceError: ok=False
        if ok: return
        [M.pop(q) for q in('k_sl','k_sg','k_zinc','k_teal','k_sealL','k_rust','k_sofd','k_kl','k_signw','k_cres','k_court','k_courto','k_brown','k_steelr','k_kblue','k_kgold','k_sanst','k_lawnk') if q in M]
    L.granite('k_sl','#d6d5d2','#e0dfdc',70.,.62,.32,.06,.34); M['k_sl']['v']=MV; L.granite('k_sg','#8a8885','#979592',75.,.60,.32,.10,.6); L.granite('k_kl','#a8aaaa','#b5b7b6',62.,.64,.32,.05,.75)
    K.metal('k_zinc','#5f5c59',.54,.30,jit=.05,tilt=.010,streak=.10,spec=.35); K.metal('k_steelr','#8f9294',.36,.6,jit=.05,tilt=.01,streak=.12); K.metal('k_cres','#b3b7b9',.46,.35,jit=.05,tilt=.008,streak=.10); K.metal('k_rust','#7b4334',.55,.1,jit=.09,tilt=.004,streak=.05); K.metal('k_sofd','#8e8c88',.42,.4,jit=.02,streak=0)
    K.coated('k_teal',.09,(.86,.95,1.),None,body=(.31,.42,.43)); mat('k_sealL','#8d8982',.85)
    T=M['k_teal'].node_tree; N=NT(T); q=[n for n in T.nodes if n.type=='MIX_SHADER'][0]; o=q.inputs[1].links[0].from_socket; l,c=K._lit(N); em=N.n('ShaderNodeEmission',Color=K._vm(N,'MULTIPLY',c,(.78,1.,.96)),Strength=N.math('MULTIPLY',l,.30)); T.links.new(N.n('ShaderNodeAddShader',i0=o,i1=em.outputs[0]).outputs[0],q.inputs[1]); M['k_teal'].cycles.emission_sampling='NONE'      # 방에 불이 켜지면 옥색 유리도 은은하게 비친다
    mat('k_court','#a8503a',.8); mat('k_courto','#565a72',.8); mat('k_kblue','#2438a0',.35,emit=1.1); mat('k_signw','#f4f6f8',.4,emit=2.6); K.metal('k_kgold','#b08a4e',.34,.7,streak=0)
    m=M['l_lawn'].copy(); m.name='k_lawnk'; M['k_lawnk']=m; N,p=nt(m); q=p.inputs['Base Color'].links[0].from_socket; m.node_tree.links.new(N.n('ShaderNodeHueSaturation',Saturation=.74,Value=.96,Color=q).outputs[0],p.inputs['Base Color'])      # 둘레 땅과 이어지게 채도를 낮춘 잔디
    from assets import pbr
    pbr('k_brown','forest_ground_06',2.2,rough=1.1,bump=2.,sat=.30,val=1.25,tint='#cdbb9e')
# ================================================================ land.py 를 이 부지 좌표로 빌려 쓰는 장치
class site:
    """with site(b,z,su,sv,u0,v0): 안에서는 land.py 의 (s,t) 가 (u,v) 이고 바닥은 z+su*(u-u0)+sv*(v-v0)"""
    def __init__(s,b=b_,z=0.,su=0.,sv=0.,u0=0.,v0=0.): s.a=(b,z,su,sv,u0,v0)
    def __enter__(s):
        b,z,su,sv,u0,v0=s.a; s.old=(L.FST,L.P,L._FP,L.clear_of); S=Matrix.Identity(4); S[2][0]=su; S[2][1]=sv; S[2][3]=z-su*u0-sv*v0; L.FST=Matrix.Translation((O2[0],O2[1],0))@Matrix.Rotation(A2,4,'Z')@S; L._FP={}; L.clear_of=lambda *a,**k:True
        def P(me,s,t,z=0.,rot=0.,k='land',u=None,sc=1.,lg=None,mx=None):
            m=L.FST@Matrix.Translation((s,t,z))@Matrix.Rotation(rot,4,'Z')
            if mx is not None: m=m@mx
            if lg is None and any(q and q.name.split('.')[0] in('l_lens','l_lampw','l_upl') for q in me.materials): lg='city'
            if sc!=1: m=m@(Matrix.Scale(sc,4) if not isinstance(sc,tuple) else Matrix.Diagonal((*sc,1)))
            if su or sv:                                                                 # 물체 행렬은 층밀림을 담지 못한다. 기운 바닥은 메시에 직접 적용한다
                q=me.copy(); oc=K.OC.get(me.name); oc is not None and q.transform(Matrix.Translation(oc)); q.transform(m.to_3x3().to_4x4()); q.update(); me,m=q,Matrix.Translation(m.translation)
            return K.put(me,m,b,0,k,.5 if u is None else u,lg=lg)
        s.pv=L.pave; L.pave=lambda *a,**k:s.pv(*a,**{**dict(patch=16.),**k}); L.P=P; return s
    def __exit__(s,*a): L.FST,L.P,L._FP,L.clear_of=s.old; L.pave=s.pv
def pcol(**k):
    for a,c in k.items(): L.PCOL[a]=np.array(hexc(c)[:3])
# ================================================================ 땅
zNE=lambda v:float(np.interp(v,(-44,-38,-32,-26,-20,-14,-8,-2,4,10,16,22,28,34,40,46,52,58,64,70,76,82,88,94,100,106,112,118,121.8),(12.10,11.90,11.64,11.28,11.06,10.69,10.41,10.09,9.71,9.51,9.22,8.85,8.54,8.18,7.93,7.72,7.44,7.21,7.01,6.81,6.64,6.47,6.22,5.67,4.87,4.20,3.54,2.87,2.05)))      # 국책연구원3로 보도(sur_road 의 geo_r5 에서 잰 값, 12-30 18:05)
zSE=lambda u:float(np.interp(u,(-35,-20,-10,-5,2,10,25,40,50,60,65,70,75,80,84.5),(9.99,9.53,9.26,9.11,9.07,9.10,9.23,9.59,10.01,10.56,10.95,11.28,11.68,12.01,12.15)))
zNW=lambda u:float(np.interp(u,(-45,-30,-20,-10,0,10,20,30,40,50,60,65,70,75,79.6,81.1,84.3),(-5.43,-5.31,-5.12,-4.92,-4.63,-4.33,-3.94,-3.44,-2.86,-2.07,-1.24,-.86,-.30,.18,.95,1.2,2.05)))
RU=64.; RS=lambda v:(zNE(v)-.03-Z1)/(84.3-RU)      # 차량 진입로가 오르기 시작하는 자리와 기울기
G0,GN=(-48,-48),(136,174); _G=None
def stairline(kind):
    """계단 두 곳의 (u, 폭, v 위, v 아래, z 위, z 아래, 단 수). front 시청대로→문 앞, mid 조세연 안마당→법제연"""
    if kind=='front': z0=zNW(34.2)+.02; z1=Z1+.03; n=int(round((z1-z0)/.158)); return 34.2,5.6,104.2,104.2+.32*(n-2)+3.8,z1,z0,n
    z0=3.75; z1=Z2; n=int(round((z1-z0)/.16)); return 20.4,3.2,3.4,3.4+.33*(n-1)+1.8,z1,z0,n
def zoneset():
    """높이를 못박은 자리: [(다각형 또는 조건, 높이 함수)]"""
    c=lambda z:(lambda u,v:np.full_like(u,z)); lin=lambda f:np.vectorize(f)
    Zs=[([(-31,84),(-34,104.9),(RU,104.9),(RU,92.6),(70.6,91.4),(71.4,84)],c(Z1)),([(RU,92.7),(RU,104.7),(67.,104.7),(74.4,99.7),(84.6,99.3),(84.6,92.7)],lambda u,v:Z1-.02+np.clip((u-RU)/(84.3-RU),0,1)*(np.vectorize(zNE)(v)-.03-Z1)),([(-19,60.5),(-19,90),(26,90),(26,60.5)],c(Z1)),([(14,60.6),(32.6,60.6),(37.4,45),(31,45),(25,16.6),(70.6,14.4),(64.6,39.6),(65,60),(70.4,90),(20,90)],c(Z1)),
        ([(-20.5,25.2),(-1.,25.2),(-1.,43.4),(-20.5,43.4)],c(4.85)),([(-20.,-41.2),(-25.8,2.6),(77.4,2.6),(77.4,-37.),(66,-41.2)],c(Z2-.06)),
        ([(-8.,-43.4),(-8.,-40.),(24.6,-40.),(24.6,-43.4)],lambda u,v:np.minimum(Z2-.09+.05*np.minimum(v+40.6,0),lin(zSE)(u)-.05))]
    Zs.append(([(77.8,-8.6),(84.,-8.6),(84.,-1.4),(77.8,-1.4)],lambda u,v:Z2-.22+np.clip((u-77.4)/4.,0,1)*(zNE(-5.)-Z2)))
    for kd in('front','mid'):
        u0,wd,va,vb,z1,z0,n=stairline(kd); Zs.append(([(u0-wd/2-.6,va),(u0+wd/2+.6,va),(u0+wd/2+.6,vb-.5),(u0-wd/2-.6,vb-.5)],lambda u,v,q=(va,vb,z1,z0):q[2]+(q[3]-q[2])*np.clip((v-q[0])/(q[1]-q[0]),0,1)-.80))
    return Zs
def grade():
    """부지 땅: 못박은 자리 사이를 얇은 막처럼 잇고(라플라스), 지형보다 낮아지지 않게 한다. 결과는 CACHE"""
    global _G
    f=CACHE+f'grade_{GV}.npy'
    if os.path.exists(f): _G=np.load(f); return _G
    us=np.arange(GN[0])+G0[0]; vs=np.arange(GN[1])+G0[1]; UA,VA=np.meshgrid(us.astype(float),vs.astype(float)); import sur_land as SL; fh=CACHE+f'terr_{SL.VER}.npy'                              # 땅을 다시 구우면 새로 잰다
    if not os.path.exists(fh): os.makedirs(CACHE,exist_ok=True); np.save(fh,np.array([[SL.H(*w2(a,c)) for a in us] for c in vs]))
    H=np.load(fh)+.12
    F=np.zeros(H.shape,bool); Z=H.copy(); vf=np.vectorize
    def fix(m,z): F[m]=True; Z[m]=np.broadcast_to(z,H.shape)[m]
    for p,fn in zoneset(): fix(L.pip(UA,VA,p)|(L.pdist(UA,VA,p)<.3),np.maximum(fn(UA,VA),H))
    a=np.clip((74-UA)/8,0,1); fix((VA==106)&(UA>-37)&(UA<74),Z1-1.45*a)                       # 앞마당 끝 산석 옹벽의 아래
    nw=vf(zNW)(UA); fix((VA==117)&(UA<70)&(UA>-42)&~((UA>30)&(UA<38.5)),nw+1.35); fix((VA>=118)&(VA<=122)&(UA<=70),nw-.04)          # 시청대로 보도 옆 산석 옹벽의 위와 아래
    fix((VA>=121)&(UA>70)&(UA<84),nw-.04); fix(UA>=84,vf(zNE)(VA)-.04); fix((VA<=-44)&(UA<84),vf(zSE)(UA)-.04)
    out=UA<-20.8-.143*(VA+43.9)-.5; fix(out,H-.02); fix(L.pip(UA,VA,CHP())&(L.pdist(UA,VA,CHP())>2.5),Z1); fix(L.pip(UA,VA,[(0,0),(72,0),(72,-39.7),(0,-39.7)]),Z2-.06)
    for i in range(6000):
        q=np.pad(Z,1,'edge'); q=(q[:-2,1:-1]+q[2:,1:-1]+q[1:-1,:-2]+q[1:-1,2:])/4; n=Z+1.0*(q-Z); n=np.maximum(n,H); n[F]=Z[F]
        if i%200==199 and np.abs(n-Z).max()<2e-4: break
        Z=n
    Z=np.where(F,Z,np.maximum(Z,H)); os.makedirs(CACHE,exist_ok=True); np.save(f,Z); print('땅 고르기',i,'지형보다 낮은 칸',int(((Z<H-.13)&~out).sum())); _G=Z; return Z
def CHP(): return CH[:-1]+[N1,(20.,87.6),(20.,84.)]+[(-13.6,83.),(-11.3,64.2)]
def G(u,v):
    """부지 땅 높이(월드 z). 숫자나 배열"""
    if _G is None: grade()
    fx=np.clip(np.asarray(u,float)-G0[0],0,GN[0]-1.001); fy=np.clip(np.asarray(v,float)-G0[1],0,GN[1]-1.001); i,j=fx.astype(int),fy.astype(int); p,q=fx-i,fy-j; Z=_G; r=Z[j,i]*(1-p)*(1-q)+Z[j,i+1]*p*(1-q)+Z[j+1,i]*(1-p)*q+Z[j+1,i+1]*p*q; return float(r) if np.ndim(u)==0 else r
def lawnmesh(poly,b=b_,mt='k_lawnk',dz=0.,skip=(),name='gnd'):
    """부지 땅 메시(1 m 칸, poly 로 오린다). skip 안쪽은 비운다"""
    if _G is None: grade()
    A=np.array(poly); a0,a1=np.floor(A.min(0)).astype(int),np.ceil(A.max(0)).astype(int); B=16; CI,CJ=np.meshgrid(np.arange(a0[0],a1[0]),np.arange(a0[1],a1[1]),indexing='ij'); cu,cv=CI+.5,CJ+.5; INS=L.pip(cu,cv,poly); NEAR=L.pdist(cu,cv,poly)<.75; BL=np.zeros(cu.shape,bool)
    for q in skip: BL|=L.pip(cu,cv,q)&(L.pdist(cu,cv,q)>.8)
    for I in range(a0[0],a1[0],B):
        for J in range(a0[1],a1[1],B):
            vs=[];fs=[]
            for i in range(I,min(I+B,a1[0])):
                for j in range(J,min(J+B,a1[1])):
                    g=(i-a0[0],j-a0[1])
                    if BL[g] or not(INS[g] or NEAR[g]): continue
                    r=L.crect(poly,i,i+1,j,j+1) if NEAR[g] else [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
                    if len(r)<3 or abs(L.area2(r))<1e-3: continue
                    n=len(vs); vs+=r; fs.append(tuple(range(n,n+len(r))))
            if not fs: continue
            v=np.array(vs,float); z=G(v[:,0],v[:,1])+dz; c=(I+B/2,J+B/2); o=np.array(w2(*c)); xy=O2+v[:,:1]*UU+v[:,1:2]*VV-o; zz=float(z.mean()); Q,iv=np.unique(np.round(np.c_[xy,z-zz],3),axis=0,return_inverse=True); iv=iv.ravel(); me=bpy.data.meshes.new('kp_'+name); me.from_pydata(Q.tolist(),[],[q for q in(tuple(dict.fromkeys(iv[list(f)].tolist())) for f in fs) if len(q)>2]); me.materials.append(M[mt]); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.update(); K.put(me,Matrix.Translation((o[0],o[1],zz)),b,0,'land',.5)
def turf(poly,b=b_,skip=(),S=3.,dz=.0,smax=.75,seed=0):
    """풀잎 판을 땅의 기울기에 맞춰 깐다(카메라 가까운 곳만)"""
    A=np.array(poly); a0,a1=A.min(0),A.max(0); r=random.Random(seed); n=0
    G9=[(i,j) for i in(-.5,0,.5) for j in(-.5,0,.5)]; C=[(a0[0]+S*(i+.5),a0[1]+S*(j+.5)) for i in range(int((a1[0]-a0[0])/S)+1) for j in range(int((a1[1]-a0[1])/S)+1)]
    while C and S>=smax-.01:
        nx=[]
        for c in C:
            q=np.array([(c[0]+i*S,c[1]+j*S) for i,j in G9]); ins=L.pip(q[:,0],q[:,1],poly); bl=np.zeros(9,bool)
            for p in skip: bl|=L.pip(q[:,0],q[:,1],p)
            if ins.all() and not bl.any():
                e=S*.4; h=G(*c); gx,gy=(G(c[0]+e,c[1])-G(c[0]-e,c[1]))/2/e,(G(c[0],c[1]+e)-G(c[0],c[1]-e))/2/e
                if abs(gx)+abs(gy)>.9: continue
                T=Matrix.Translation((*w2(*c),h+dz))@Matrix.Rotation(A2,4,'Z'); Sh=Vector((0,0,1)).rotation_difference(Vector((-gx,-gy,1)).normalized()).to_matrix().to_4x4(); K.put(L.plant('turf',r.randrange(3),S),T@Sh@Matrix.Rotation(r.randrange(4)*math.pi/2,4,'Z')@Matrix.Scale(1.02,4),b,0,'tree',.5); n+=1
            elif ins.any() and not bl.all(): nx+=[(c[0]+i*S,c[1]+j*S) for i in(-.25,.25) for j in(-.25,.25)]
        C=nx; S/=2
    return n
def tr(kind,u,v,sc=1.,b=b_,z=None,var=None,leaf=None,prop=None,rot=None):
    r=random.Random(f'{u:.1f}{v:.1f}{kind}'); vr=(2 if leaf else r.randrange(2)) if kind=='maple' else r.randrange(1 if kind in('bloom','bansong') else 3); z=G(u,v) if z is None else z; mx=Matrix.Translation((*w2(u,v),z-.03))
    K.put(L.tree(kind,vr if var is None else var,leaf),mx@Matrix.Rotation(r.random()*6.28 if rot is None else rot,4,'Z')@Matrix.Scale(sc*r.uniform(.92,1.08),4),b,0,'tree',.5)
    if prop if prop is not None else kind in('zelkova','fringe'): K.put(L.prop(),mx@Matrix.Rotation(r.random()*6.28,4,'Z')@Matrix.Scale(sc,4),b,0,'tree',.5)
def shrubs(poly,kind='azalea',d=.8,b=b_,red=0.,sc=(.85,1.2),seed=0,m=.3,drift=None,skip=None):
    """떨기나무 심기. drift=문턱값이면 무리 지어 심는다(값이 클수록 드문드문)"""
    rs=np.random.RandomState(seed+5)
    for p in L.poisson(L.ccw(poly),d,seed,m):
        if skip is not None and L.pip(np.array([p[0]]),np.array([p[1]]),skip)[0]: continue
        if drift is not None and noise.noise(Vector((p[0]*.16,p[1]*.22,seed*1.7)))<drift: continue
        kd='azaler' if kind=='azalea' and rs.rand()<red else kind; a=dict(azalea=(.55,.62),azaler=(.55,.56),reed=(.5,1.5),lirio=(.4,))[kd]; K.put(L.plant(kd,rs.randint(3),*a),Matrix.Translation((*w2(p[0],p[1]),G(float(p[0]),float(p[1]))-.03))@Matrix.Rotation(rs.rand()*6.28,4,'Z')@Matrix.Scale(rs.uniform(*sc),4),b,0,'tree',.5)
def hedge(path,Wd=.8,H=.8,b=b_,seed=0,dz=0.):
    """땅을 따라가는 생울타리"""
    r=random.Random(seed)
    for a,c in zip(path,path[1:]):
        a,c=np.array(a,float),np.array(c,float); n=max(1,round(np.linalg.norm(c-a)/1.2)); w=np.linalg.norm(c-a)/n; g=math.atan2(c[1]-a[1],c[0]-a[0])
        for i in range(n):
            q=a+(c-a)*(i+.5)/n; p0,p1=a+(c-a)*i/n,a+(c-a)*(i+1)/n; sl=(G(*p1)-G(*p0))/w; Sh=Matrix.Rotation(-math.atan(sl),4,'Y'); K.put(L.plant('hedge',r.randrange(3),1.2,.55,.55),Matrix.Translation((*w2(*q),G(*q)-.05+dz))@Matrix.Rotation(A2+g,4,'Z')@Sh@Matrix.Diagonal((w/1.2*1.03*r.choice((-1,1)),Wd/.55*r.choice((-1,1)),H/.55*r.uniform(.96,1.04),1)),b,0,'tree',.5)
def rubchunk(var=0,Lw=3.,H=1.5):
    """산석 쌓기 한 토막(폭 3 m, 높이 1.5 m): 크기가 다른 돌을 어긋나게 쌓아 한 메시로 묶는다. +x 진행 방향, -y 바깥"""
    key=('kprub',var)
    if key not in K.CA or K.CA[key].name not in bpy.data.meshes:
        r=random.Random(var*7+1); V=[];Fc=[];n=0; y=-.12
        while y<H-.12:
            h=r.uniform(.34,.52); h=min(h,H-y+.05); x=-Lw/2-r.uniform(0,.3)
            while x<Lw/2-.12:
                w=min(r.uniform(.42,1.05),Lw/2+.1-x); m=L.rock(r.randrange(6),2,(1.,.62,.60),.22,'k_sanst',4); v=np.empty(len(m.vertices)*3,'f4'); m.vertices.foreach_get('co',v); v=v.reshape(-1,3); lo,hi=v.min(0),v.max(0); v=(v-(lo+hi)/2)/(hi-lo); v[:,0]*=r.choice((-1,1)); q=np.abs(v)*2; v[:,0::2]=np.sign(v[:,0::2])*q[:,0::2]**.60/2; v[:,1]=np.maximum(v[:,1],-.26+.22*v[:,0]*r.uniform(-1,1)+.2*v[:,2]*r.uniform(-1,1)); v=v*np.array([w*1.0,.72,h*1.02]); a=r.uniform(-.10,.10); v=np.c_[v[:,0]*math.cos(a)-v[:,2]*math.sin(a),v[:,1],v[:,0]*math.sin(a)+v[:,2]*math.cos(a)]+np.array([x+w/2,y*.16+r.uniform(-.05,.05),y+h/2]); V.append(v); Fc+=[tuple(q+n for q in f.vertices) for f in m.polygons]; n+=len(v); x+=w
            y+=h
        me=bpy.data.meshes.new('kp_rub'); me.from_pydata(np.concatenate(V).tolist(),[],Fc); me.materials.append(M['k_sanst']); me.polygons.foreach_set('use_smooth',[False]*len(Fc)); me.update(); K.CA[key]=me
    return K.CA[key]
def rubble(path,z0,z1,b=b_,seed=0):
    """산석 쌓은 옹벽. path (u,v) 꺾은선, 바깥은 진행 방향의 오른쪽. z0,z1 은 (u,v) 의 함수(아래, 위)"""
    r=random.Random(seed)
    for a,c in zip(path,path[1:]):
        a,c=np.array(a,float),np.array(c,float); Ls=float(np.linalg.norm(c-a)); d=(c-a)/Ls; n=max(1,round(Ls/3.)); w=Ls/n
        for i in range(n):
            p,q,e=a+d*w*(i+.5),a+d*w*i,a+d*w*(i+1); zz=z0(*p); Sh=Matrix.Rotation(-math.atan((z1(*e)-z1(*q))/w),4,'Y'); h=z1(*p)-zz
            if h>.15: K.put(rubchunk(r.randrange(5)),Matrix.Translation((*w2(*p),zz))@Matrix.Rotation(A2+math.atan2(d[1],d[0]),4,'Z')@Sh@Matrix.Diagonal((w/3.*1.03,1,h/1.5*1.02,1)),b,0,'land',.5)
# ================================================================ 외벽 부품
def plate(P,z0,z1,mt,b=b_,f=0,k='slab',top=None,world=False,name='pl'):
    P=P if world else [w2(*p) for p in P]; c=np.mean(P,0); q=K.Kit(); q.prism([(x-c[0],y-c[1]) for x,y in P],0,z1-z0,M[mt],M[top or mt]); return K.put(q.mesh('kp_'+name,origin=''),Matrix.Translation((c[0],c[1],z0)),b,f,k,.5)
def chain(pts,b=b_,closed=False):
    """꺾은선 → Edge 목록(모서리 연귀 기울기 포함). pts 는 (u,v), 바깥은 진행 방향의 오른쪽"""
    if closed: return K.edges([w2(*p) for p in pts],b)
    P=[np.array(w2(*p)) for p in pts]; D=[(q-p)/np.linalg.norm(q-p) for p,q in zip(P,P[1:])]; t=[0.]
    for a,c in zip(D,D[1:]): t.append(max(-1.5,min(1.5,math.tan(math.atan2(a[0]*c[1]-a[1]*c[0],float(a@c))/2))))
    t.append(0.); S=np.r_[0,np.cumsum([np.linalg.norm(q-p) for p,q in zip(P,P[1:])])]; S=S/S[-1]; return [K.Edge(P[i],P[i+1],b,S[i],S[i+1],t[i],t[i+1],i) for i in range(len(P)-1)]
def E_(u0,v0,u1,v1,b=b_): return K.Edge(w2(u0,v0),w2(u1,v1),b,0.,1.)
def glz(w,cols,rows,var=0,glass='k_glass',span='k_teal',**kw):
    """facade.glazing 에서 스팬드럴 재질만 바꾼 것(다른 동과 메시를 나눠 쓰지 않게 복사)"""
    me=K.glazing(W(w),cols,rows,var,glass,**kw); key=('kpg',span,me.name)
    if key not in K.CA or K.CA[key].name not in bpy.data.meshes:
        q=me.copy(); K.OC[q.name]=K.OC[me.name].copy(); K.CA[key]=q
        for i,m in enumerate(q.materials):
            if m is M['k_span']: q.materials[i]=M[span]
    return K.CA[key]
def stone(E,f,z,h,s0,s1,ops=(),sill=.72,head=3.85,mt='k_sl',yr=.17,mids=None,split=1.35,k='panel',y=0.,gap=.004,tail=0.):
    """돌 붙임 벽 한 층(구멍 뚫린 한 장의 메시). ops=[(a,b)] 창 구간. 줄눈은 창 가장자리에 맞는다. 창 옆면과 창대까지"""
    m=(s0+s1)/2; q=K.Kit(); xs=sorted({W(s0),W(s1)}|{W(v) for o in ops for v in o}); X=[xs[0]]
    for a,c in zip(xs,xs[1:]):
        n=max(1,math.ceil((c-a)/split-.15)) if not any(abs(a-o[0])<.002 for o in ops) else 1; X+=[a+(c-a)*(i+1)/n for i in range(n)]
    mids=[(sill+head)/2] if mids is None and ops else (mids or []); Z=[0.]+([sill] if ops and sill>.02 else [])+list(mids)+([head] if ops and head<h-.02 else [])+[h]
    if not ops: n=max(1,round(h/1.05)); Z=[h*i/n for i in range(n+1)] if not mids else [0.]+list(mids)+[h]
    for a,c in zip(X,X[1:]):
        hole=any(o[0]-.003<=a and c<=o[1]+.003 for o in ops)
        for d,e in zip(Z,Z[1:]):
            if hole and d>=sill-.003 and e<=head+.003: continue
            x0,x1=m-c,m-a; q.cas(x0+gap,x1-gap,d+gap,e-gap,0.,mt,.03,.003); q.pane(x0-.001,x1+.001,d,e,-.02,'k_sealL')
    for a,c in ops:
        x0,x1=m-c,m-a; md=(sill+head)/2
        for x in(x0,x1):
            for d,e in((sill,md-gap),(md+gap,head)): q.quad([(x,-.002,d),(x,-yr,d),(x,-yr,e),(x,-.002,e)],mt)
        q.quad([(x0,-.002,head),(x1,-.002,head),(x1,-yr,head),(x0,-yr,head)],mt); q.cb(x0-.0,x1+.0,-yr,.028,sill-.028,sill+.004,'k_steelr',.004)
    return K.put(q.mesh(f'kp_st{E.i}_{f}',origin=''),E.mx(m,z,y),E.b,f,k,E.u(m))
def barcode(E,f,s0,s1,n,ws=(.54,.94,1.34),wt=(3,4,3),jit=.5,seed=0):
    """층마다 순서가 다른 세로창 자리"""
    r=random.Random(f'kp{E.i}{f}{s0:.0f}{seed}'); p=(s1-s0)/n; o=[]; last=None
    for i in range(n):
        w=r.choices(ws,wt)[0]; w=r.choice([q for q in ws if q!=w]) if w==last and r.random()<.6 and len(ws)>1 else w; last=w; c=s0+p*(i+.5)+r.uniform(-jit,jit)*max(p-w-.42,0); o.append((W(c-w/2),W(c+w/2)))
    return o
SLOT=lambda sill,head:[(sill,sill+.80,'o'),(sill+.80,sill+1.62,'v'),(sill+1.62,head,'s')]
def wins(E,f,z,ops,sill,head,R=None,rows=None,yg=-.15,glass='k_glass',opens=.10,blinds=.38,seed=0,y=0.):
    rows=rows or SLOT(sill,head); r=random.Random(f'w{E.i}{f}{seed}')
    for a,c in ops: s=(a+c)/2; K.put(glz(c-a-.006,1 if c-a<1.5 else 2,rows,r.randrange(6),glass,yg=yg,vcap=None,hcap=(.04,.008,'k_steelr'),opens=opens,blinds=blinds),E.mx(s,z,y),E.b,f,'bay',E.u(s),lit=K._litat(R or [],s) or (0,.5))
def adj(E,s0,s1,y): return (s0-y*E.t0 if s0<.01 else s0),(s1+y*E.t1 if s1>E.L-.01 else s1)
def cw(E,f,z,s0,s1,rows,mod=1.2,y=0.,R=None,glass='k_glass',vcap=(.05,.10,'k_fin'),hcap=(.045,.03,'k_fin'),opens=.05,blinds=.4,yg=-.08,span='k_teal',k='bay',grp=3):
    """유리면 한 층 구간. 끝이 모퉁이면 y 만큼 늘이거나 줄여 맞춘다"""
    a0,a1=adj(E,s0,s1,y); n=max(1,round((a1-a0)/mod)); w=(a1-a0)/n; r=random.Random(f'c{E.i}{f}{s0:.1f}{z:.1f}'); j=0
    while j<n:
        nc=min(grp,n-j); c=a0+w*(j+nc/2); q=round(w*nc,1) or w*nc; K.put(glz(q,nc,rows,r.randrange(6),glass,span,yg=yg,vcap=vcap,hcap=hcap,ends='one' if j else 'full',opens=opens,blinds=blinds),E.mx(c,z,y,w*nc/q),E.b,f,k,E.u(min(max(c,0),E.L)),lit=K._litat(R or [],c) or (0,.5)); j+=nc
def bar(E,f,z,s0,s1,h,d,back=-.12,mt='k_alu2',seg=4.2,k='panel',slope=0.):
    """가로 띠(연귀 맞춤). d 앞으로 나온 거리, back 안쪽 끝"""
    pr=[(back,0),(d-.006,0),(d,.006),(d,h-.006),(d-.006,h),(back,h+slope)]; K.put_run(E,f,z,s0,s1,lambda Lg,a,c:K.cached(('kpbar',W(Lg),W(h),W(d),W(back),mt,W(a),W(c),slope),lambda q:q.ext(pr,-Lg/2+.004*(not a),Lg/2-.004*(not c),mt,a,c)),k,seg)
def seam(E,f,z,s0,s1,h,mt='k_zinc',pitch=.46,seg=3.68,y=0.,k='panel'):
    """돌출잇기 금속판: 세로 이음(높이 35 mm)과 판마다 다른 결"""
    n=max(1,round((s1-s0)/seg)); w=(s1-s0)/n
    def fn(q,Lg=0.,hh=0.):
        m=max(1,round(Lg/pitch)); p=Lg/m; q.b(-Lg/2,Lg/2,-.10,-.03,0,hh,'k_dark')
        for i in range(m): q.cas(-Lg/2+p*i,-Lg/2+p*(i+1),0,hh,0,mt,.02,.002); x=-Lg/2+p*(i+.5) if m==1 else -Lg/2+p*i; q.cb(x-.011,x+.011,-.005,.034,.0,hh,mt,.003)
    for i in range(n): c=s0+w*(i+.5); q=round(w,1) if w>.4 else W(w); K.put(K.cached(('kpseam',q,W(h),mt,pitch),lambda kk:fn(kk,q,h)),E.mx(c,z,y,w/q),E.b,f,k,E.u(c))
def rail(E,f,z,s0,s1,y=0.,h=1.1,glass=False,seg=5.4,rails=4):
    n=max(1,round((s1-s0)/seg)); w=(s1-s0)/n
    for i in range(n): c=s0+w*(i+.5); K.put(K.railing(round(w,2),h,rails,glass),E.mx(c,z,y,w/round(w,2)),E.b,f,'rail',E.u(c))
def text(s,size,mt,mx,b=b_,f=1,ext=.03,lg=None,font='/usr/share/fonts/truetype/nanum/NanumSquareB.ttf',align='LEFT',track=1.):
    """입체 글자"""
    fs=[q for q in(font,'/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf','/usr/share/fonts/truetype/nanum/NanumBarunGothicBold.ttf') if os.path.exists(q)][0]; cu=bpy.data.curves.new('kp_txt','FONT'); cu.body=s; cu.font=bpy.data.fonts.load(fs,check_existing=True); cu.size=size; cu.extrude=ext; cu.bevel_depth=.004; cu.align_x=align; cu.space_character=track; cu.resolution_u=4
    o=bpy.data.objects.new('kp_t',cu); bpy.context.scene.collection.objects.link(o); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.materials.clear(); me.materials.append(M[mt]); bpy.data.objects.remove(o); return K.put(me,mx@Matrix.Rotation(math.pi/2,4,'X')@Matrix.Identity(4),b,f,'panel',.5,lg=lg)
def signmx(E,s,z,y=.05): return E.mx(s,z,y)@Matrix.Rotation(math.pi,4,'Z')                          # 글자가 밖에서 바로 읽히게
def core(P,z0,z1,b=b_,f=0,m=6.3,world=False):
    P=P if world else [w2(*p) for p in P]; plate(K.inset(P,m),z0,z1,'k_dark',b,f,'core',world=True,name='core')
def cope(E,z,h,f,s0,s1,cap='k_steelr',y=0.,yi=.12):
    """난간벽의 금속 두겁과 안쪽 벽. yi 안쪽 벽의 앞면이 돌 면에서 들어간 깊이"""
    K.put_run(E,f,z,s0,s1,lambda Lg,a,c:K.cached(('kpcop',W(Lg),W(h),cap,W(a),W(c)),lambda k:k.ext([(-.36,h-.08),(-.35,h-.08),(-.35,h-.002),(.012,h-.002),(.012,h-.05),(.024,h-.05),(.028,h-.046),(.028,h+.026),(.02,h+.032),(-.352,h+.012),(-.36,h+.004)],-Lg/2+.003,Lg/2-.003,cap,a,c)),'roof',6.,y); K.put_run(E,f,z,s0,s1,lambda Lg,a,c:K.cached(('kpin',W(Lg),W(h),W(a),W(c),yi),lambda k:k.ext([(-.33,-.3),(-yi,-.3),(-yi,h-.02),(-.33,h-.02)],-Lg/2,Lg/2,'k_conc',a,c)),'roof',12.,y)
def parapet(E,z,h,f,mt='k_sl',cap='k_steelr',y=0.,split=1.35):
    """돌 난간벽: 바깥 돌판, 금속 두겁, 안쪽 벽"""
    stone(E,f,z,h,0,E.L,mt=mt,k='roof',y=y,split=split); cope(E,z,h,f,0,E.L,cap,y)
def drainpipe(): return K.cached(('ddr',),lambda k:k.lathe((0,0,0),[(.16,0),(.16,.015),(.12,.02),(.10,.09),(.03,.11),(.001,.11)],M['k_flash'],16),True,'')
def pdoor(): return K.cached(('kpdoor',),lambda k:(k.ring(-.55,.55,0,2.2,.06,-.02,.07,'k_steelr'),k.cb(-.49,.49,.0,.05,.02,2.14,'k_steel',.004),k.cb(.34,.42,.05,.10,1.0,1.03,'k_sus',.003),k.cb(-.75,.75,0,.9,2.38,2.46,'k_steelr',.005)))
def odu(): 
    def fn(k):
        k.cb(-.62,.62,-.38,.38,.10,1.68,'k_white',.012); [k.cb(x-.05,x+.05,-.36,.36,0,.10,'k_steel',.004) for x in(-.5,.5)]; k.b(-.56,.56,.381,.384,.5,1.6,'k_dark'); [k.b(-.56,.56,.384,.392,z,z+.012,'k_galv') for z in np.arange(.52,1.6,.05)]
        for x in(-.31,.31): k.lathe((x,0,1.68),[(.27,0),(.27,.05),(.25,.05),(.24,.01)],M['k_fin'],20); k.cyl((x,0,1.69),.235,.005,M['k_dark'],18)
    return K.cached(('kpodu',),fn,True,'')
def louver(E,f,z,s0,s1,H,mt='k_steel',pitch=.16,seg=3.,y=0.):
    n=max(1,round((s1-s0)/seg)); w=(s1-s0)/n; q=round(w,1)
    def fn(k):
        [k.b(x-.035,x+.035,-.15,-.03,0,H,mt) for x in(-q/2+.035,q/2-.035)]; [k.b(-q/2+.07,q/2-.07,-.14,-.04,a-.04,a+.04,mt) for a in(.06,H-.05)]
        for i in range(int((H-.12)/pitch)): a=.12+i*pitch; k.add([(-q/2,-.03,a+.08),(q/2,-.03,a+.08),(q/2,.04,a),(-q/2,.04,a)],[(0,3,2,1),(0,1,2,3)],mt)
    for i in range(n): K.put(K.cached(('kplv',q,H,mt,pitch),fn),E.mx(s0+w*(i+.5),z,y,w/q),E.b,f,'roof',.5)
# ================================================================ 본동
def rm(E,f,z,s0,s1,**k):
    """유리 뒤 방. 끝 모퉁이가 예각이면 방이 옆 벽을 뚫지 않게 줄인다. 모퉁이가 직각에 가까우면 옆면이 열린 방이라 옆 유리에서도 안이 들여다보인다"""
    k={**dict(depth=5.4,prob=.88),**k}; ex=2*math.atan(E.t1)-math.pi/2; cut=E.L-s1 if s1>E.L-1.5 else 0.
    if s1>E.L-1.5 and ex>.01: cut=max(cut,k['depth']*math.tan(ex)+.15)
    if cut and E.c1 and cut<1.6 and E.L>8: e=K.Edge(E.p(0),E.p(E.L-cut),E.b,E.u0,E.u1,E.t0,E.t1,E.i); return K.rooms(e,f,s0,e.L,z=z,col=False,**k)
    return K.rooms(E,f,s0,E.L-cut if cut else s1,z=z,col=False,**k)
GB=[(.12,.50,'s'),(.50,1.35,'o'),(1.35,2.40,'v'),(2.40,3.96,'s')]                       # 5층 유리 띠
def tower():
    m=chain(M_,closed=True); P=[w2(*p) for p in M_]; h=lambda f:ZL[f+1]-ZL[f]; z=lambda f:Z1+ZL[f]; Lm=[e.L for e in m]
    s3=[m[6].L-15.6,m[6].L]; gp=(s3[0]-3.5,s3[0])                                       # 밝은 돌이 땅까지 내려오는 구간, 그 옆 세로 유리 틈
    for f in range(8):
        hh=h(f); hd=4.0; si=.46
        if f: K.slab(P,z(f)-.30,b_,f,.35 if f not in(2,3,4) else 1.05,.33)
        core(M_,z(f)+.1,z(f)+hh-.3,b_,f,6.5)
        # 남서 끝(m0): 창 9칸, 남동면(m1): 25칸
        R=rm(m[0],f,z(f),0,m[0].L); o=barcode(m[0],f,.55,m[0].L-.55,9); stone(m[0],f,z(f),hh,0,m[0].L,o,si,hd); wins(m[0],f,z(f),o,si,hd,R)
        b1=28.3 if f<5 else m[1].L; R=rm(m[1],f,z(f),6.0,b1); o=barcode(m[1],f,.55,b1-(.35 if f<5 else .2),15 if f<5 else 25); stone(m[1],f,z(f),hh,0,b1,o,si,hd); wins(m[1],f,z(f),o,si,hd,R)
        if 2<=f<5:                                                                       # 마당 쪽 큰 청록색 유리벽
            R=rm(m[1],f,z(f),b1,m[1].L,y=-.1); cw(m[1],f,z(f),b1+.05,m[1].L,[(0,.55,'s'),(.55,1.35,'o'),(1.35,2.15,'v'),(2.15,2.95,'v'),(2.95,hh,'s')],1.17,-.12,R,vcap=(.05,.07,'k_mull'),hcap=(.05,.06,'k_mull'),blinds=.3)
            for e in(m[2],m[3]):
                R=rm(e,f,z(f),0,e.L,y=-.2); cw(e,f,z(f)+.36,0,e.L,[(.0,.55,'f'),(.55,1.15,'o'),(1.15,2.35,'v'),(2.35,hh-.36,'s')],1.13,-.22,R,vcap=(.05,.16,'k_fin'),hcap=(.045,.03,'k_fin'),blinds=.4); bar(e,f,z(f)-.14,0,e.L,.52,.10,-.4,'k_alu2')
        if f>=5:
            for e,n in((m[2],4),(m[3],9),(m[4],9),(m[5],17)):
                R=rm(e,f,z(f),0,e.L); o=barcode(e,f,.45,e.L-.45,n); stone(e,f,z(f),hh,0,e.L,o,si,hd); wins(e,f,z(f),o,si,hd,R)
        # 북서 남쪽(m6)
        e=m[6]
        if f>=5: R=rm(e,f,z(f),0,e.L); o=barcode(e,f,.45,e.L-.5,24); stone(e,f,z(f),hh,0,e.L,o,si,hd); wins(e,f,z(f),o,si,hd,R)
        else:
            R=rm(e,f,z(f),s3[0],e.L); o=barcode(e,f,s3[0]+.25,e.L-.5,8); stone(e,f,z(f),hh,s3[0],e.L,o,si,hd); wins(e,f,z(f),o,si,hd,R)
            if f==4: R=rm(e,f,z(f),0,s3[0],y=-.26); cw(e,f,z(f),0,s3[0]-.05,GB+[(3.96,hh,'s')],1.16,-.26,R,vcap=(.055,.20,'k_fin'),hcap=(.045,.03,'k_fin'))
            else:
                a=12.6 if f<2 else 0.; R=rm(e,f,z(f),a,s3[0],y=-.12); cw(e,f,z(f),gp[0],gp[1]-.03,[(0,.5,'s'),(.5,1.5,'v'),(1.5,2.9,'v'),(2.9,hh,'s')],.88,-.30,R,glass='k_glassd',vcap=(.05,.05,'k_fin'))
                o=barcode(e,f,a+.3,gp[0]-.3,round((gp[0]-a-.6)/1.95),(.55,.8),(3,3),.35); stone(e,f,z(f),hh,a,gp[0],o,.70,hd,'k_sg'); wins(e,f,z(f),o,.70,hd,R)
                for s in(gp[0],gp[1]): K.put(K.cached(('kpjb',W(hh),s==gp[0]),lambda k:k.cb(-.02,.02,-.36,.0,0,hh,'k_steelr',.004)),e.mx(s+(.02 if s==gp[0] else -.02),z(f)),b_,f,'panel',e.u(s))
        # 북동 모서리 유리 상자(m4, m5 앞머리)
        gx=7.4
        if f==4: R=rm(m[5],f,z(f),0,m[5].L,y=-.26); cw(m[5],f,z(f),0,m[5].L,GB+[(3.96,hh,'s')],1.16,-.26,R,vcap=(.055,.20,'k_fin'),hcap=(.045,.03,'k_fin')); R=rm(m[4],f,z(f),0,m[4].L,y=-.26); cw(m[4],f,z(f),0,m[4].L,GB+[(3.96,hh,'s')],1.16,-.26,R,vcap=(.055,.20,'k_fin'),hcap=(.045,.03,'k_fin'))
        if f in(2,3):
            rw=[(.30,1.05,'f'),(1.05,1.75,'o'),(1.75,2.9,'v'),(2.9,hh-.28,'s')]; yy=-.95 if f==2 else -.80; q=[rm(m[4],f,z(f),0,m[4].L-.9,y=yy),rm(m[5],f,z(f),0,gx,y=yy)]; cw(m[4],f,z(f),0,m[4].L,rw,1.16,yy,q[0]); cw(m[5],f,z(f),0,gx,rw,1.16,yy,q[1]); e=m[5]
            R=rm(e,f,z(f),gx+.2,e.L); o=barcode(e,f,gx+.3,e.L-.3,13,(.55,.8),(3,3),.35); stone(e,f,z(f),hh,gx,e.L,o,.70,hd,'k_sg'); wins(e,f,z(f),o,.70,hd,R); w=K._side(e,gx,yy-.1,0.,True); stone(w,f,z(f),hh,0,w.L,mt='k_sg')
    for f,d in((3,.30),(4,.16)):                                                         # 유리 상자의 흰 바닥 띠
        bar(m[4],f,z(f)-.26,0,m[4].L,.50,d,-1.1,'k_alu2'); bar(m[5],f,z(f)-.26,0,7.4,.50,d if f==3 else .10,-1.1,'k_alu2')
    lip=lambda e,a,c,zz,mt,y0:bar(e,4,zz,a,c,.05,-.004,y0,mt)
    for e,a,c in((m[4],0,m[4].L),(m[5],0,m[5].L),(m[6],0,s3[0])): lip(e,a,c,z(5)-.052,'k_sl',-.34); lip(e,a,c,z(4)+.10,'k_steelr',-.34) if e is not m[4] else None
    bar(m[5],4,z(4)-.02,7.4,m[5].L,.13,.02,-.3,'k_steelr'); bar(m[6],4,z(4)-.02,0,s3[0],.13,.02,-.3,'k_steelr'); bar(m[1],5,z(5)-.05,28.3,m[1].L,.05,-.004,-.3,'k_sl'); [bar(e,5,z(5)-.05,0,e.L,.05,-.004,-.4,'k_sl') for e in(m[2],m[3])]
    K.put(K.cached(('kpj1',),lambda k:k.cb(-.03,.03,-.30,.004,0,12.5,'k_sl',.004)),m[1].mx(28.33,z(2)),b_,2,'panel',.5)
    for e in m: parapet(e,z(8),1.5,8); rail(e,8,z(8)+1.52,.2,e.L-.2,-.17,.55,rails=3)
    roof(m,P); return m
def bx(b,f,E,s,y,z,w,d,h,mt,ch=.006,k='roof',rot=0.):
    K.put(K.cached(('kpbx',W(w),W(d),W(h),mt),lambda q:q.cb(-w/2,w/2,-d/2,d/2,0,h,mt,ch),origin=''),E.mx(s,z,y)@Matrix.Rotation(rot,4,'Z'),b,f,k,.5)
def planter(E,f,z,s0,s1,y0,y1,b=b_,mt='k_brown',h=.22,seed=0,n=0):
    """옥상 화단: 낮은 테 + 흙 + 풀 무더기"""
    w,d=s1-s0,y1-y0; m=(s0+s1)/2; K.put(K.cached(('kppl',W(w),W(d),mt,h),lambda k:(k.ring(-w/2,w/2,-d/2,d/2,.08,0,h,'k_conc') if 0 else [k.cb(-w/2,w/2,s*d/2-.05,s*d/2+.05,0,h,'k_conc',.006) for s in(-1,1)]+[k.cb(s*w/2-.05,s*w/2+.05,-d/2+.05,d/2-.05,0,h,'k_conc',.006) for s in(-1,1)]+[k.b(-w/2+.05,w/2-.05,-d/2+.05,d/2-.05,0,h-.05,mt)]),origin=''),E.mx(m,z,(y0+y1)/2),b,f,'roof',E.u(m)); r=random.Random(seed+s0)
    for i in range(n): kd=r.choice(('azalea','azalea','azaler','lirio')); a=dict(azalea=(.55,.62),azaler=(.55,.56),lirio=(.4,))[kd]; K.put(L.plant(kd,r.randrange(3),*a),E.mx(r.uniform(s0+.4,s1-.4),z+h-.08,r.uniform(y0+.35,y1-.35))@Matrix.Rotation(r.random()*6,4,'Z')@Matrix.Scale(r.uniform(.6,1.),4),b,f,'tree',.5)
def deck(E,f,z,s0,s1,y0,y1,b=b_,mt='k_deck'):
    w,d=s1-s0,y1-y0; K.put(K.cached(('kpdk',W(w),W(d),mt),lambda k:[k.cb(-w/2,w/2,-d/2+i*.145,-d/2+i*.145+.138,.05,.08,mt,.003) for i in range(int(d/.145))],origin=''),E.mx((s0+s1)/2,z,(y0+y1)/2),b,f,'roof',.5)
def roof(m,P):
    f=8; z=Z1+ZL[8]; plate(K.inset(P,.3),z-.33,z+.02,'k_roof',b_,f,'slab',world=True,name='roof'); e6,e5,e1,e4,e3,e0=m[6],m[5],m[1],m[4],m[3],m[0]; zr=z+.02
    # 북서쪽 화단과 데크 길, 북동 끝의 둥근 데크
    for a,c,i in((1.,13.,1),(14.5,29.,2),(30.5,43.,3)): planter(e6,f,zr,a,c,-3.6,-.8,seed=i,n=9)
    for a,c,i in((3.6,16.,4),(17.5,33.,5)): planter(e5,f,zr,a,c,-3.4,-.8,seed=i,n=9)
    deck(e6,f,zr,0.6,44.,-5.6,-3.8); deck(e5,f,zr,8.,33.5,-5.4,-3.6); c=np.array(w2(52.5,70.5))
    k=K.Kit(); k.lathe((0,0,0),[(5.3,0),(5.3,.24),(5.05,.26),(5.05,.12),(0,.12)],M['k_conc'],56); k.cyl((0,0,.1),4.9,.06,M['k_deck'],48); K.put(k.mesh('kp_rdeck',True,''),Matrix.Translation((*c,zr)),b_,f,'roof',.5); [K.put(K.furniture()[i%3],Matrix.Translation((c[0]+3.2*math.cos(a),c[1]+3.2*math.sin(a),zr+.16))@Matrix.Rotation(a+1.57,4,'Z'),b_,f,'rail',.5) for i,a in enumerate(np.arange(0,6.2,1.05))]; pg=chain([(50.9,68.9),(54.1,68.9),(54.1,72.1),(50.9,72.1)],closed=True)
    k=K.Kit(); [k.cb(x-.06,x+.06,y-.06,y+.06,0,2.6,'k_deck',.005) for x in(-1.5,1.5) for y in(-1.5,1.5)]; [k.cb(-1.9,1.9,y-.05,y+.05,2.6,2.75,'k_deck',.005) for y in(-1.5,1.5)]; [k.cb(x-.03,x+.03,-1.9,1.9,2.75,2.87,'k_deck',.004) for x in np.arange(-1.8,1.81,.3)]; K.put(k.mesh('kp_perg',origin=''),Matrix.Translation((*c,zr+.16))@Matrix.Rotation(A2,4,'Z'),b_,f,'roof',.5)
    # 남동쪽 설비 마당: 가림 루버, 냉각탑, 공조기, 실외기, 덕트
    q=chain([(-8.,65.6),(27.5,65.4),(27.5,73.6),(-8.,73.9)],closed=True)
    for e in q: louver(e,f,zr,0,e.L,3.0,'k_steelr')
    for i,u in enumerate((-4.8,-.6,3.6)): K.put(K.cooling(3.4,3.2,3.4),Matrix.Translation((*w2(u,69.6),zr+.25))@Matrix.Rotation(A2,4,'Z'),b_,f,'roof',.5)
    for u in(8.2,11.6): K.put(K.cached(('kpahu',),lambda k:(k.cb(-1.3,1.3,-2.6,2.6,.3,2.3,'k_white',.02),[k.b(-1.31,1.31,y-.006,y+.006,.32,2.28,'k_seal') for y in(-1.3,0,1.3)],[k.cb(1.3,1.36,y-.4,y+.4,.7,1.9,'k_galv',.01) for y in(-1.9,1.9)],[k.cb(-1.2,1.2,y-.1,y+.1,0,.3,'k_steel',.004) for y in(-2.2,0,2.2)],k.cb(-.5,.5,-.6,.6,2.3,2.9,'k_galv',.01)),origin=''),Matrix.Translation((*w2(u,69.6),zr))@Matrix.Rotation(A2,4,'Z'),b_,f,'roof',.5)
    for i in range(7):
        for v in(67.4,71.6): K.put(odu(),Matrix.Translation((*w2(15.5+i*1.6,v),zr+.1))@Matrix.Rotation(A2+(math.pi if v>70 else 0),4,'Z'),b_,f,'roof',.5)
    K.put(K.cached(('kpduct',),lambda k:([k.cb(-9+i*1.2+.01,-9+(i+1)*1.2-.01,-.4,.4,.5,1.1,'k_galv',.008) for i in range(15)],[k.cb(-9+i*2.4-.03,-9+i*2.4+.03,-.36,.36,0,.5,'k_steel',.003) for i in range(8)]),origin=''),Matrix.Translation((*w2(3.,74.9),zr))@Matrix.Rotation(A2,4,'Z'),b_,f,'roof',.5)
    # 계단실·승강기 옥탑
    bh=[(29.5,66.),(40.5,66.),(40.5,74.6),(29.5,74.6)]; eb=chain(bh,closed=True); plate(bh,zr,zr+4.15,'k_sealL',b_,f,'roof',name='pent')
    for i,e in enumerate(eb): stone(e,f,zr,4.3,0,e.L,mt='k_sl',k='roof',y=.03); bar(e,f,zr+4.3,0,e.L,.10,.10,-.3,'k_steelr',k='roof')
    plate([(29.6,66.1),(40.4,66.1),(40.4,74.5),(29.6,74.5)],zr+4.1,zr+4.3,'k_roof',b_,f,'roof',name='pentr'); K.put(pdoor(),eb[2].mx(5.,zr,.03),b_,f,'roof',.5)
    for u,v in((-11.,80.),(20.,81.5),(45.,78.5),(62.,74.),(58.,61.),(20.,66.3)): K.put(K.mast(3.4),Matrix.Translation((*w2(u,v),z+1.2)),b_,f,'roof',.5)
    for e,S in((e6,(6,22,38)),(e5,(8,26)),(e1,(10,30,42))): [K.put(drainpipe(),e.mx(s,zr,-.55),b_,f,'roof',.5) for s in S]
    for u,v in((43.,67.),(46.5,75.),(-10.,77.5)): K.put(K.vent(),Matrix.Translation((*w2(u,v),zr))@Matrix.Rotation(A2,4,'Z'),b_,f,'roof',.5)
# ================================================================ 저층부: 뱃머리 금속 상자, 별동으로 이어지는 띠
F2R=[(0,.55,'s'),(.55,1.75,'v'),(1.75,2.35,'o'),(2.35,3.30,'s')]
def podium():
    zb,zt=Z1+PB,Z1+PT; h=PT-PB; nw=E_(*N1,20.,87.6); en=E_(20.,87.6,20.,84.1); c=chain(CH); n=len(c); c[-1].t1=nw.t0=0.
    # 북서 앞면
    a,d=16.2,46.4; seam(nw,1,zb,0,a,h); seam(nw,1,zb,d,nw.L,h); seam(nw,1,zb,a,d,1.30); seam(nw,1,zb+3.85,a,d,h-3.85); seam(en,1,zb,0,en.L,h)
    R=rm(nw,1,zb+.86,a,d,y=-.36,kinds=('meet','lounge','open'),prob=.75); cw(nw,1,zb,a+.02,d-.02,[(1.30,2.45,'v'),(2.45,3.10,'o'),(3.10,3.85,'v')],1.5,-.36,R,'k_glass',vcap=(.045,.03,'k_frame'),hcap=(.06,.05,'k_frame'),blinds=.25)
    for zz,q in((1.27,.03),(3.82,.03)): bar(nw,1,zb+zz,a,d,q,-.002,-.42,'k_zinc')
    for s in(a,d): K.put(K.cached(('kprj',),lambda k:k.cb(-.015,.015,-.42,.0,1.3,3.85,'k_zinc',.003)),nw.mx(s,zb),b_,1,'panel',.5)
    K.put(K.cached(('kpprow',),lambda k:k.cb(-.05,.05,-.05,.05,0,h,'k_zinc',.012),origin=''),Matrix.Translation((*w2(N1[0]-.03,N1[1]-.05),zb))@Matrix.Rotation(A2+.6,4,'Z'),b_,1,'panel',.5)
    # 띠: 별동과 연결부를 돌아 뱃머리까지. 위 금속 띠, 물러난 유리, 아래 금속 띠
    for i,e in enumerate(c):
        full=i==n-1
        if full: seam(e,1,zb,e.L-2.4,e.L,h); K.put(K.cached(('kprj2',),lambda k:k.cb(-.015,.015,-.42,.0,.5,3.8,'k_zinc',.003)),e.mx(e.L-2.4,zb),b_,1,'panel',.5)
        eL=e.L-2.4 if full else e.L
        if 1:
            seam(e,1,Z1+8.35,0,eL,PT-8.35); seam(e,1,zb,0,eL,.50); R=rm(e,1,Z1+4.7,0,eL,y=-.42,depth=4.4,prob=.8) if e.L>3 else []; cw(e,1,Z1+5.05,0,eL,F2R,1.35,-.42,R,vcap=(.045,.03,'k_fin'),hcap=(.075,.13,'k_steelr'),blinds=.3); bar(e,1,Z1+8.32,0,eL,.03,-.004,-.5,'k_zinc'); bar(e,1,Z1+5.03,0,eL,.03,-.002,-.5,'k_zinc')
    for e in c+[nw,en]: bar(e,2,zt,0,e.L,.07,.045,-.34,'k_flash',k='roof'); bar(e,2,zt-1.0,0,e.L,1.0,-.10,-.32,'k_zinc',k='roof')
    # 밑판, 지붕판
    U=K.inset([w2(*p) for p in CH[6:]+[(20.,87.6),(20.,83.6),(32.7,83.7),(65.,75.4),(60.,58.8),(42.8,63.),(47.4,40.8),(60.6,38.2)]],.12); plate(U,zb+.0,zb+.06,'k_sofd',b_,1,'soffit',world=True,name='sof'); plate(U,Z1+9.0,Z1+9.28,'k_roof',b_,2,'slab',world=True,name='prf'); ab=CH[:7]+[(47.8,41.0),(43.0,63.2),(35.7,64.4),(17.,64.4)]; plate(K.inset([w2(*p) for p in ab],.12),zb,zb+.06,'k_sofd',b_,1,'soffit',world=True,name='sof2'); plate([FP[2],FP[3],FP[9],FP[10]],Z1+9.0,Z1+9.28,'k_roof',b_,2,'slab',name='crf')
    # 1층: 상자 밑
    H=PB; r0=[(.10,2.6,'v'),(2.6,3.3,'o'),(3.3,H,'s')]; w1=E_(68.6,89.9,46.6,88.65); R=rm(w1,0,Z1,2.2,w1.L,y=-.1,depth=4.4,kinds=('lounge','meet','corr')); o=barcode(w1,0,1.6,w1.L-.4,12,(.62,),(1,),.0); stone(w1,0,Z1,H,0,w1.L,o,.25,4.05,'k_sg',yr=.24); wins(w1,0,Z1,o,.25,4.05,R,[(.25,2.35,'v'),(2.35,3.1,'o'),(3.1,4.05,'v')],-.22)
    w=E_(46.6,88.65,46.6,84.62); stone(w,0,Z1,H,0,w.L,mt='k_rust',split=1.1); lb=E_(46.6,84.62,24.4,84.4); ds=12.4; R=rm(lb,0,Z1,.2,lb.L,kinds=('lounge','corr'),prob=1.,depth=4.4)
    lr=[(.04,2.55,'v'),(2.55,3.3,'f'),(3.3,H,'v')]; cw(lb,0,Z1,.02,ds-1.8,lr,1.3,0,R,'k_glass',vcap=(.06,.07,'k_frame'),hcap=(.05,.05,'k_frame'),opens=0,blinds=0); cw(lb,0,Z1,ds+1.8,lb.L,lr,1.3,0,R,'k_glass',vcap=(.06,.07,'k_frame'),hcap=(.05,.05,'k_frame'),opens=0,blinds=0); K.put(K.door(3.6,2.45,H=H),lb.mx(ds,Z1),b_,0,'bay',.5)
    K.put_soffit(lb,.1,lb.L-.1,.05,3.1,zb-.015,1,'k_sofd',2); w=E_(24.4,84.4,24.4,87.1); stone(w,0,Z1,H,0,w.L,mt='k_sg'); w=E_(24.4,87.1,20.3,86.9); stone(w,0,Z1,H,0,w.L,[(1.,1.62),(2.5,3.12)],.25,4.05,'k_sg'); wins(w,0,Z1,[(1.,1.62),(2.5,3.12)],.25,4.05,[(0,9,(1.,.5))],[(.25,2.35,'v'),(2.35,3.1,'o'),(3.1,4.05,'v')],-.22); w=E_(20.3,86.9,20.3,84.); stone(w,0,Z1,H,0,w.L,mt='k_sg')
    K.canopy(K.Edge(lb.p0,lb.p1,b_,.5,.5),ds,9.6,7.4,Z1+3.35,0,'k_zinc',2,.34)
    # 1층: 북동과 마당 쪽
    for i,e in enumerate(c):
        if i>=n-3: R=rm(e,0,Z1,0,e.L-(5.2 if i==n-1 else 0),y=-.4,depth=4.4,kinds=('meet','open','corr')); k=max(2,round(e.L/1.75)); o=barcode(e,0,.4,e.L-.4,k,(.62,),(1,),0.); stone(e,0,Z1,H,0,e.L,o,.25,4.05,'k_sg',yr=.24,y=-.30); wins(e,0,Z1,o,.25,4.05,R,[(.25,2.35,'v'),(2.35,3.1,'o'),(3.1,4.05,'v')],-.22,y=-.30); continue
        if i in(3,4): R=rm(e,0,Z1,0,e.L,y=-.3,depth=4.4); k=max(2,round(e.L/2.1)); o=barcode(e,0,.4,e.L-.4,k,(.62,.9),(1,1),.25); stone(e,0,Z1,H,0,e.L,o,.5,4.0,'k_sg',y=-.30); wins(e,0,Z1,o,.5,4.0,R,[(.5,1.3,'o'),(1.3,2.9,'v'),(2.9,4.0,'s')],y=-.30); continue
        R=rm(e,0,Z1,0,e.L,y=-.75,depth=4.4,kinds=('lounge','lib','corr','meet'),prob=.75) if e.L>3 else []; cw(e,0,Z1,0,e.L,r0,1.3,-.75,R,vcap=(.05,.06,'k_fin'),hcap=(.05,.05,'k_fin'),opens=0,blinds=.1)
        for s in np.arange(1.2,e.L-.3,5.2): K.put(K.column(.72,H,0,'k_sg',1.5),e.mx(float(s),Z1,-.52),b_,0,'col',e.u(float(s)))
    for e,s0,s1 in((c[-2],0,c[-2].L),(c[-1],0,c[-1].L)): pass
    text('KIPF',1.15,'k_kblue',signmx(nw,2.2,zb+2.7,.06),ext=.05,lg='city',font='/usr/share/fonts/truetype/nanum/NanumMyeongjoExtraBold.ttf'); text('한국조세재정연구원',.92,'k_signw',signmx(nw,5.35,zb+2.76,.06),ext=.05,lg='city')
    ptop(c,nw)
def ptop(c,nw):
    """저층 지붕 정원과 연결부의 금속 지붕"""
    z=Z1+9.28
    for e,a,d,y0,y1,i in((nw,3.4,14.,-3.0,-.6,1),(nw,15.,30.,-2.6,-.6,2),(c[-1],0.2,5.4,-3.,-.7,3),(c[9],.3,6.2,-2.8,-.7,4)): planter(e,2,z,a,d,y0,y1,seed=i,n=8,h=.35)
    for e in c[7:]+[nw]: rail(e,2,Z1+PT+.07,.1,e.L-.1,-.17,.45,rails=3)
    Q=[FP[2],FP[3],FP[9],FP[10]]; e=K.Edge(w2(*FP[2]),w2(*FP[3]),b_); n=int(e.L/.46); K.put(K.cached(('kpcr',),lambda k:[(k.cas(-e.L/2+i*.46,-e.L/2+i*.46+.46,-3.6,3.6,0,'k_steelr',.02,.002),k.cb(-e.L/2+i*.46-.01,-e.L/2+i*.46+.01,0,.045,-3.6,3.6,'k_steelr',.003)) for i in range(n)],origin=''),e.mx(e.L/2,z+.34,-3.95)@Matrix.Rotation(-math.pi/2+.05,4,'X'),b_,2,'roof',.5)
def link():
    """저층 지붕 위 3층: 별동에서 본동 북쪽 모서리까지 휘어 나가는 유리 연결부와 밝은 금속 지붕(끝은 흰 기둥이 받친다)"""
    z0=Z1+9.28; zr=Z1+ZL[3]-.26; g=[(59.2,38.95),(58.9,43.4),(59.0,48.4),(59.5,53.4),(60.4,58.2)]; e=chain(g)
    for q in e: R=rm(q,2,z0,0,q.L,depth=4.4,prob=.9) if q.L>3 else []; cw(q,2,z0,0,q.L,[(.05,.95,'s'),(.95,2.65,'v'),(2.65,zr-z0,'s')],1.2,0,R,vcap=(.05,.10,'k_fin'),hcap=(.045,.03,'k_fin'),blinds=.2)
    out=[(61.0,38.62),(60.5,43.4),(60.6,48.2),(61.4,53.6),(63.0,60.4),(65.0,68.0),(67.1,76.2),(67.4,77.8)]; P=out+[(62.4,79.4),(60.7,75.),(59.6,58.6),(44.4,62.2),(48.4,41.2)]; plate(P,zr+.06,zr+.44,'k_roof',b_,2,'slab',name='lnk'); plate(P,zr,zr+.06,'k_alu2',b_,2,'soffit',name='lnks')
    for q in chain(out+[(62.4,79.4)]): bar(q,2,zr-.02,0,q.L,.54,.06,-.5,'k_alu2')
    for q in chain(out): rail(q,3,zr+.5,.05,q.L-.05,-.25,.9,rails=3)
    K.put(K.round_col(.17,zr-z0,'k_white',4.),Matrix.Translation((*w2(66.6,76.9),z0)),b_,2,'col',.5); w=E_(44.4,62.2,48.4,41.2); cw(w,2,z0,.3,w.L-.2,[(.05,.95,'s'),(.95,2.65,'v'),(2.65,zr-z0,'s')],1.2,-.3,rm(w,2,z0,.3,w.L-.2,y=-.3,depth=4.4),vcap=(.05,.10,'k_fin'),hcap=(.045,.03,'k_fin')); bar(w,2,zr-.02,0,w.L,.54,.06,-.5,'k_alu2')
# ================================================================ 별동
HU=.45; HL=1.85; ZR=.62                                # 별동 북동쪽(높은 단) 난간 높이, 남서쪽(낮은 단) 벽 윗면과 지붕(5층 바닥에서)
def annex():
    """별동은 지붕이 두 단이다. 5층은 북동쪽에만 있고(남서쪽으로 파인 ㄱ자), 남서쪽은 한 단 낮은 옥상 정원이다. 아래로 이어지는 창 자리는 낮은 벽에서도 같다"""
    a=chain(A_,closed=True); P=[w2(*p) for p in A_]; z=lambda f:Z1+ZA[f]
    ops=lambda i,e,f:barcode(e,f,.6,e.L-.35,11 if i==3 else max(2,round(e.L/2.05)),(.80,.96),(1,1),.35)
    cut=lambda i,s:min(((p[1]+q[0])/2 for o in[ops(i,a[i],4)] for p,q in zip(o,o[1:])),key=lambda q:abs(q-s)); s2,s4=cut(2,26.8),cut(4,7.1)      # 단이 지는 자리: 위성사진에서 잰 곳에 가장 가까운 창 사이
    pt=lambda i,s:tuple(np.array(A_[i])+(np.array(A_[(i+1)%6])-np.array(A_[i]))*s/a[i].L); q2,q4=pt(2,s2),pt(4,s4)
    U=[q2,A_[3],A_[4],q4,(q4[0]+.5,32.4),(57.6,32.4),(57.6,24.7),(q2[0]-.4,24.7)]; PU=[w2(*p) for p in U]; ue=K.edges(PU,b_); up={2:(s2,a[2].L),3:(0,a[3].L),4:(0,s4)}; lw={0:(0,a[0].L),1:(0,a[1].L),2:(0,s2),4:(s4,a[4].L),5:(0,a[5].L)}
    for f in range(5):
        hh=ZA[f+1]-ZA[f]
        if f: K.slab(P,z(f)-.30,b_,f,.4,.33)
        if f<4: core(A_,z(f)+.1,z(f)+hh-.3,b_,f,6.2)
        if f<2: continue
        for i,e in enumerate(a):
            if e.L<3 or(i==5 and f<3): R=[]
            elif f==4: R=rm(e,f,z(f),*up[i],depth=5.) if i in up else []
            else: R=rm(e,f,z(f),0,e.L,depth=5.4,y=-.2 if f==2 else 0.)
            if f==2:                                                                    # 유리 띠
                cw(e,f,z(f),0,e.L,[(.12,.65,'s'),(.65,1.35,'o'),(1.35,2.6,'v'),(2.6,hh-.05,'s')],1.12,-.22,R,vcap=(.055,.16,'k_mull'),hcap=(.04,.03,'k_mull')); bar(e,f,z(f)-.02,0,e.L,.14,.02,-.3,'k_steelr'); bar(e,f,z(3)-.055,0,e.L,.05,-.004,-.32,'k_sl')
            else:
                o=ops(i,e,f); lo,hi=(.14,hh-.04) if f==3 else (.14,hh-.24); d0=.10 if f==4 else 0; rr=random.Random(f'kan{i}{f}'); t=[rr.random() for _ in o]; c0,c1=(0,e.L) if f==3 else up.get(i,(0,0))      # 4층 창은 위층 창과 거의 이어진다(머리가 벽 높이에서 2 cm 넘게 내려와야 stone 이 뚫는다)
                In=lambda q,a0,a1:a0<=(q[0]+q[1])/2<=a1
                if c1>c0:
                    stone(e,f,z(f)+d0,hh-d0,c0,c1,[q for q in o if In(q,c0,c1)],lo-d0,hi-d0,mids=[1.5,2.7],split=1.4)
                    for lo_,hi_,rw in((-1,.30,[(lo,1.25,'s'),(1.25,2.6,'s'),(2.6,hi,'s')]),(.30,.66,[(lo,.75,'s'),(.75,1.45,'o'),(1.45,2.9,'v'),(2.9,hi,'s')]),(.66,2.,[(lo,.95,'v'),(.95,1.7,'o'),(1.7,3.05,'v'),(3.05,hi,'v' if f==4 else 's')])): wins(e,f,z(f),[q for q,c in zip(o,t) if lo_<=c<hi_ and In(q,c0,c1)],lo,hi,R,rw)
                if f==4 and i in lw: c0,c1=lw[i]; v=[q for q in o if In(q,c0,c1)]; hl=HL-.42; stone(e,f,z(f)+d0,HL-d0,c0,c1,v,lo-d0,hl-d0,mids=[],split=1.4); wins(e,f,z(f),v,lo,hl,[],[(lo,hl,'s')],opens=0.); cope(e,z(f),HL,f,c0,c1,yi=.24)      # 낮은 단: 아래층 창이 옥색 유리로 조금 더 올라가다 멈춘다
                if f==4: bar(e,f,z(f),0,e.L,.10,-.05,-.16,'k_flash')
    # 단이 지는 면: 밝은 돌벽, 안쪽은 어두운 막
    zl=z(4)+ZR
    for e in ue[3:]: stone(e,4,zl-.1,z(5)-zl+.1,0,e.L,mt='k_sl'); bx(b_,4,e,e.L/2,-.16,z(4)+.05,e.L-.2,.08,ZA[5]-ZA[4]-.4,'k_dark',k='core')
    K.put(pdoor(),ue[5].mx(3.2,zl,.03),b_,4,'roof',.5)
    for e in ue: parapet(e,z(5),HU,5)
    f=5; zr=z(5)+.02; plate(K.inset(PU,.3),zr-.35,zr,'k_roof',b_,f,'slab',world=True,name='aroof'); I=K.inset(P,.3); J=K.inset(PU,.3); g=lambda e,s:tuple(e.p(s,-.3)); plate([I[0],I[1],I[2],g(a[2],s2+.3),J[7],J[6],J[5],J[4],g(a[4],s4-.3),I[5]],zl-.35,zl,'k_roof',b_,4,'slab',world=True,name='aroofl')
    # 낮은 단: 갈색 옥상 정원과 나무 단
    plate([(32.4,26.2),(45.6,20.2),(49.9,20.),(49.9,38.9),(41.,40.8),(35.4,41.)],zl,zl+.12,'k_conc',b_,4,'roof','k_brown',name='abed0'); B=[(38.8,32.4),(49.4,21.2),(49.4,35.8),(43.5,36.8)]; plate(B,zl+.10,zl+.26,'k_conc',b_,4,'roof','k_brown',name='abed'); r=random.Random(5)
    for i in range(46):
        p=(r.uniform(38,50),r.uniform(21,37))
        if L.pip(*p,B) and L.pdist(*p,B)>.6: kd=r.choice(('azalea','azaler','reed')); K.put(L.plant(kd,r.randrange(3),*dict(azalea=(.55,.62),azaler=(.55,.56),reed=(.5,1.5))[kd]),Matrix.Translation((*w2(*p),zl+.2))@Matrix.Scale(r.uniform(.5,.9),4),b_,4,'tree',.5)
    D=E_(50.,37.,50.,22.)
    for i,(dy,hh) in enumerate(((-1.0,.45),(-2.75,.9))): K.put(K.cached(('kpwd',i),lambda k:([k.cb(-5.5+i*.8,5.5-i*.8,-.85+j*.145,-.85+j*.145+.138,hh-.03,hh,'k_deck',.003) for j in range(12)],[k.cb(-5.5+i*.8,5.5-i*.8,s*.85-.03,s*.85+.03,.0,hh-.03,'k_deck',.004) for s in(-1,1)]),origin=''),D.mx(7.6,zl,dy),b_,4,'roof',.5)
    deck(D,4,zl,4.9,12.,-7.3,-4.1); K.put(K.vent(),Matrix.Translation((*w2(33.,22.6),zl))@Matrix.Rotation(A2,4,'Z'),b_,4,'roof',.5)
    # 높은 단: 가림 루버 안의 실외기, 배기구(바깥 면에서 물러난 안쪽)
    for e in chain([(58.15,24.6),(60.1,24.6),(60.1,32.6),(58.15,32.6)],closed=True): louver(e,f,zr,0,e.L,1.85,'k_steelr')
    for i in range(5): K.put(odu(),Matrix.Translation((*w2(59.1,25.4+i*1.6),zr+.05))@Matrix.Rotation(A2+math.pi/2,4,'Z'),b_,f,'roof',.5)
    for u,v in((58.4,21.6),(57.4,35.2)): K.put(K.vent(),Matrix.Translation((*w2(u,v),zr))@Matrix.Rotation(A2,4,'Z'),b_,f,'roof',.5)
    [K.put(K.mast(3.),Matrix.Translation((*w2(*p),q)),b_,h,'roof',.5) for p,q,h in(((30.2,20.6),zl+1.1,4),((66.6,18.8),zr+.3,5),((60.,37.4),zr+.3,5))]
# ================================================================ 바깥 공간
def line(u0,v0,u1,v1,w=.12,z=.012,mt='l_line'):
    a,c=np.array([u0,v0],float),np.array([u1,v1],float); d=float(np.linalg.norm(c-a)); q=(a+c)/2; L.P(K.cached(('kpln',W(d),w,mt),lambda k:k.quad([(-d/2,-w/2,0),(d/2,-w/2,0),(d/2,w/2,0),(-d/2,w/2,0)],mt),False,''),q[0],q[1],z,math.atan2(c[1]-a[1],c[0]-a[0]))
def car(u,v,ang,z,r,b=b_,kinds=('ksedan','ksedan','ksuv','ksuv','kev','kmini'),cols=('white',)*6+('pearl','pearl')+('black',)*4+('dark',)*3+('gray',)*3+('silver',)*2+('navy',)):
    """세워 둔 차(life.py 의 차 모형). ang 은 (u,v) 좌표의 방향"""
    import life; x,y=w2(u+r.uniform(-.1,.1),v+r.uniform(-.15,.15)); q=life.Car(r.choice(kinds),r.randrange(3),r.choice(cols),Matrix.Translation((x,y,z))@Matrix.Rotation(A2+ang+r.uniform(-.02,.02),4,'Z'),.5,dirt=r.uniform(0,.22),lg='parked')
    for o in q.o:
        o['b']=b; c=bpy.data.collections.get('T_'+b)
        for k in list(o.users_collection): k.objects.unlink(o)
        c.objects.link(o)
def folk(L_,b=b_):
    """서 있는 사람 몇(life.py 의 가상 인물). L_=[(인물, 자세, 단계, u, v, z, 보는 방향 도(u 축 기준))]"""
    import life
    for k,c,i,u,v,z,a in L_: o=K.put(life.person(k,c,i),Matrix.Translation((*w2(u,v),z))@Matrix.Rotation(A2+math.radians(a),4,'Z'),b,0,'person',.5); life.dress(o,**life.LOOK.get(k,{}))
def stalls(u0,v0,n,dv,b=b_,z=0.,up=1,fill=.85,w=2.5,d=5.,seed=0,skip=(),grass=True):
    """주차 칸 한 줄. (u0,v0) 시작 모서리, u 방향으로 n 칸, up=1 이면 +v 쪽으로 깊이 d. 바닥은 잔디 블록"""
    r=random.Random(seed); v1=v0+up*d; q=K.Kit(); vm=(v0+v1)/2; um=u0+w*n/2
    for i in range(n+1):
        if i not in skip or i-1 not in skip: x=u0+i*w-um; q.quad([(x-.06,-d/2,.012),(x+.06,-d/2,.012),(x+.06,d/2,.012),(x-.06,d/2,.012)],'l_line')
    for i in range(n):
        if i in skip: continue
        c=u0+w*(i+.5); x=c-um; y=up*(d/2-.7); q.cb(x-.85,x+.85,y-.07,y+.07,.01,.11,'l_rubber',.02); [q.b(x+a-.09,x+a+.09,y-.072,y+.072,.03,.111,'l_yel') for a in(-.6,-.2,.2,.6)]
        if r.random()<fill: car(c,vm-up*.1,(math.pi/2 if up>0 else -math.pi/2)+(math.pi if r.random()<.35 else 0),z,r,b)
    L.P(q.mesh('kp_stall',origin=''),um,vm)
def lampcol(h=4.2):
    """흰 머리 기둥등"""
    return K.cached(('kplc',h),lambda k:(k.cb(-.07,.07,-.07,.07,0,h-1.15,'l_dgr',.006),k.cb(-.085,.085,-.085,.085,h-1.15,h-1.1,'l_dgr',.004),k.cb(-.075,.075,-.075,.075,h-1.1,h,'l_lens',.006),k.cb(-.09,.09,-.09,.09,h,h+.04,'l_dgr',.004),k.cb(-.16,.16,-.16,.16,-.03,.03,'l_gd',.006)),origin='')
def bollard():
    """길가의 낮은 등(.95 m)"""
    return K.cached(('kpbol',),lambda k:(k.cb(-.07,.07,-.07,.07,0,.66,'l_dgr',.006),k.cb(-.062,.062,-.062,.062,.66,.88,'l_lens',.005),k.cb(-.08,.08,-.08,.08,.88,.93,'l_dgr',.005),k.cb(-.14,.14,-.14,.14,-.03,.03,'l_gd',.006)),origin='')
def cheek(u,va,vb,z1,z0,lamps=0,m=16,b=b_):
    """계단 옆의 낮은 화강석 벽(위에 기둥등)"""
    q=K.Kit(); y=[va+(vb-va)*i/m for i in range(m+1)]; zz=[z1+(z0-z1)*(v-va)/(vb-va) for v in y]
    for i in range(m): a,c=y[i]-va+.004,y[i+1]-va-.004; q.add([(x,yy,h) for x in(-.17,.17) for yy,h in((a,zz[i]-1.7),(c,zz[i+1]-1.7),(c,zz[i+1]+.46),(a,zz[i]+.46))],[(0,1,2,3),(7,6,5,4),(3,2,6,7),(0,3,7,4),(1,5,6,2)],'l_gl')
    K.put(q.mesh('kp_strw',origin=''),Matrix.Translation((*w2(u,va),0))@Matrix.Rotation(A2,4,'Z'),b,0,'land',.5)
    for i in range(1,m,3) if lamps else (): K.put(lampcol(lamps),Matrix.Translation((*w2(u,y[i]),zz[i]+.44))@Matrix.Rotation(A2,4,'Z'),b,0,'light',.5,lg='city')
def front():
    """북서 앞마당: 진입 보도, 주차장, 산석 옹벽과 비탈, 시청대로에서 오르는 계단길"""
    z=Z1+.03
    with site(b_,z):
        L.flat([(-30.5,91.2),(-32.6,103.9),(RU,103.9),(RU,94.45),(48.,94.),(45.8,92.),(24.,90.8),(20.,90.)],'l_asph',.0,12.); L.curb([(-30.5,91.1),(20.,89.9),(24.,90.7),(45.8,91.9),(48.,93.9),(RU,94.35)],.15,.13,'l_gl',False)
        pcol(ka='#a5a19a',kb='#8b8883',kc='#6d6b69',kd='#c2beb5',ra='#8f5141',rb='#a3634e',rc='#7a4438')
        gran=lambda S,T,I,J,r:np.where(r.rand(len(S))<.10,'kc',np.where(r.rand(len(S))<.35,'kb','ka'))
        L.pave([(-17.,84.),(-17.,91.4),(20.,90.05),(24.,90.75),(45.8,91.95),(48.,93.95),(66.4,94.40),(70.6,92.2),(71.8,84.6),(69.2,83.6),(62.,60.),(60.,30.),(60.,16.2),(24.8,16.8),(30.,43.),(38.,44.4),(33.4,61.),(-14.,61.8)],gran,.3,.6,.5)
        stalls(-28.,98.9,14,1,z=z,seed=1,skip=(5,)); stalls(14.5,98.9,20,1,z=z,seed=2,skip=(6,13)); stalls(-15.5,96.0,13,1,z=z,up=-1,d=4.9,seed=3,skip=(4,9),fill=.8)
        for u in(-14.25,-.0,31.,48.6): L.bed(L.rnd(L.rect(u-1.0,u+1.0,99.2,103.6),.5,4),'azalea',.75,.08,seed=int(u)+40,red=.2)
        for u in(-4.2,8.3): L.bed(L.rnd(L.rect(u-1.0,u+1.0,91.4,95.8),.5,4),'azalea',.75,.08,seed=int(u)+90)
        L.guide_(34.2,91.6,34.2,86.,.01)
        L.sweep([(-33.2,104.15),(RU,104.15)],L.CURB(.18,.16),'l_gl',0.)
        for u in(28.8,31.4,37.4,40.): L.P(L.cube(),u,91.2,.01)
        # 문 앞 기둥등 두 줄, 깃대
        for v in(89.9,91.6): [L.P(lampcol(),u,v,.0) for u in(29.6,38.8)]
        for i in range(3): L.P(K.cached(('kpflag',i),lambda k:(k.lathe((0,0,0),[(.16,0),(.16,.05),(.06,.09),(.055,4.),(.03,9.2),(.045,9.24),(.0,9.32)],M['k_sus'],14),),True,''),50.6+i*1.5,92.6,.0)
        for u,v,a in((-22.,97.4,-math.pi/2),(12.4,97.4,-math.pi/2),(44.,97.4,-math.pi/2)): L.P(L.lamp(7.,1),u,104.4,.05,a)
    lawnmesh([(RU-.05,103.9),(66.,103.9),(73.,99.),(84.3,98.6),(84.3,93.2),(72.,93.2),(68.,94.42),(RU-.05,94.45)],mt='l_asph',dz=.05,name='ramp')      # 국책연구원3로로 오르는 차량 진입로. 보도의 기울기에 맞춰 비틀린다
    with site(b_,z,RS(93.1),0.,RU,0.): L.curb([(RU,94.35),(68.,94.32),(72.,93.1),(84.2,93.1)],.15,.13,'l_gl',False)
    with site(b_,z,RS(99.),0.,RU,0.): L.sweep([(RU,104.15),(66.2,104.15),(73.6,99.3),(84.2,99.0)],L.CURB(.18,.16),'l_gl',0.)
    # 비탈: 산석 옹벽 둘, 떨기나무, 소나무와 느티나무
    lo=lambda u,v:G(u,106.3); rubble([(64.5,105.1),(37.2,105.1)],lambda u,v:G(u,106.4),lambda u,v:Z1+.12,seed=1); rubble([(31.2,105.1),(-35.,105.1)],lambda u,v:G(u,106.4),lambda u,v:Z1+.12,seed=2)
    rubble([(70.,117.9),(37.2,117.9)],lambda u,v:zNW(u),lambda u,v:zNW(u)+1.45,seed=3); rubble([(31.2,117.9),(-41.,117.9)],lambda u,v:zNW(u),lambda u,v:zNW(u)+1.45,seed=4)
    hedge([(63.6,104.7),(37.4,104.7)],.8,.75,seed=1); hedge([(31.,104.6),(-33.6,104.6)],.8,.75,seed=2)
    r=random.Random(9)
    for i,u in enumerate(np.arange(-38,68,5.6)):
        if 28<u<41: continue
        tr(('zelkova','pine','fringe','maple','pine','zelkova')[i%6],float(u)+r.uniform(-1,1),110.+r.uniform(-1.8,3.6),r.uniform(.7,.95),prop=i%3==0,leaf='l_leafr' if i%6==3 else None)
    for a,c in((-38,30.4),(38,68)): shrubs([(a,107.),(a,109.),(c,109.),(c,107.)],'azalea',1.25,red=.25,seed=int(a)+50,sc=(1.2,1.7),drift=-.02); shrubs([(a,112.5),(a,116.8),(c,116.8),(c,112.5)],'azalea',1.3,red=.12,seed=int(a)+51,sc=(1.2,1.8),drift=.02)
    # 북쪽 모퉁이: 보도를 따라 도는 산울타리와 떨기나무 무리
    hedge([(83.3,100.2),(83.3,119.4)],.9,.8,seed=21); hedge([(77.6,120.7),(71.,120.7)],.9,.8,seed=22); walkway(PTH,1.6,.6,4,[hexc(q)[:3] for q in('#b3afa8','#a9a59e','#a19d96','#b9b5ae','#8b8883')],seed=3); hedge([(77.28, 119.59), (76.35, 116.93), (75.11, 114.39), (73.6, 111.94), (71.87, 109.62), (69.97, 107.47)],.7,.6,seed=23); hedge([(81.07, 115.0), (79.92, 112.56), (78.55, 110.19), (77.06, 108.01), (75.41, 105.88), (73.62, 103.91)],.7,.6,seed=24)
    for u,v in((81.18,117.3),(76.82,116.29),(79.05,112.38),(74.58,112.18),(76.19,107.99),(71.74,108.38),(72.73,103.99)): K.put(bollard(),Matrix.Translation((*w2(u,v),G(u,v)))@Matrix.Rotation(A2,4,'Z'),b_,0,'light',.5,lg='city')
    shrubs([(54.,107.6),(67.,107.6),(74.4,102.4),(81.6,101.),(82.,117.),(79.,119.4),(71.,119.),(54.,116.4)],'azalea',1.2,red=.3,seed=23,sc=(1.1,1.7),drift=.04,skip=[(83.4,122.),(77.,122.),(75.,114.8),(71.2,109.2),(67.,105.4),(70.,101.),(76.6,104.6),(81.,112.),(82.,118.)]); [tr(k,u,v,q,leaf=l) for k,u,v,q,l in(('pine',78.2,104.2,.86,None),('bansong',69.4,109.2,1.05,None),('bansong',81.2,108.6,.8,None),('maple',70.6,115.2,.95,'l_leafr'))]
    # 시청대로에서 문 앞까지 오르는 돌계단
    u0,wd,va,vb,z1,z0,n=stairline('front'); k=n//3
    with site(b_,z0): L.stairs(u0,vb,-math.pi/2,wd,n,(z1-z0)/n,.32,{k:1.9,2*k:1.9},0.,'l_gl'); L.pave([(31.2,vb-.1),(31.2,121.6),(37.2,121.6),(37.2,vb-.1)],lambda S,T,I,J,r:np.where(r.rand(len(S))<.1,'kc','ka'),.3,.6)
    for s in(u0-wd/2-.15,u0+wd/2+.15): cheek(s,va-.2,vb+.2,z1,z0,lamps=3.6)
    r=random.Random(3)
    for u,v,k,s in((-26,87.5,'pine',1.),(-21,90,'pine',.85),(22.4,88.9,'bansong',.9),(26.8,88.6,'pine',.0),(57.,97.0,'pine',.0),(-14.2,101.5,'zelkova',.72),(.0,101.5,'zelkova',.7),(31.,101.5,'zelkova',.7),(48.6,101.5,'zelkova',.72),(-4.2,93.6,'fringe',.8),(8.3,93.6,'fringe',.8)):
        if s: tr(k,u,v,s,z=Z1+.08)
def walkway(path,wd,dl,nx,cols,dz=.05,seed=0,name='walk'):
    """땅을 따라가는 판석 길. path (u,v) 꺾은선(모서리는 둥글린다), wd 반폭, dl 판 길이, nx 가로 장 수"""
    Q=[np.array(q,float) for q in path]
    for _ in range(3): Q=[Q[0]]+[c for a,b in zip(Q,Q[1:]) for c in(a*.75+b*.25,a*.25+b*.75)]+[Q[-1]]
    dist=np.r_[0,np.cumsum([math.dist(a,b) for a,b in zip(Q,Q[1:])])]; m=max(1,round(dist[-1]/dl)); S=np.linspace(0,dist[-1],m+1); C=np.c_[np.interp(S,dist,[q[0] for q in Q]),np.interp(S,dist,[q[1] for q in Q])]; T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N_=np.c_[-T[:,1],T[:,0]]; r=np.random.RandomState(seed); V=[];sz=[];tc=[];uv=[];hs=[]; w=2*wd/nx
    H=lambda q:G(float(q[0]),float(q[1]))+dz
    for i in range(m):
        of=.5*(i%2); X_=[-wd]+[-wd+w*(j+of) for j in range(0 if of else 1,nx)]+[wd]
        for x0,x1 in zip(X_,X_[1:]):
            P=[C[i]+N_[i]*x0,C[i]+N_[i]*x1,C[i+1]+N_[i+1]*x1,C[i+1]+N_[i+1]*x0]; h=[H(q) for q in P]; V+=[(*w2(*q),z) for q,z in zip(P,h)]; sz.append(4); tc.append(cols[r.randint(len(cols))]); a,b=(x1-x0)/2,dl/2; uv+=[(-a,-b),(a,-b),(a,b),(-a,b)]; hs+=[(a,b)]*4
    V=np.array(V); o=V.mean(0); me=L.facemesh('kp_'+name,V-o,sz,['l_pave'],0,uv,hs,np.array(tc)); me.flip_normals(); K.put(me,Matrix.Translation(o),b_,0,'land',.5)
PTH=[(80.6,121.7),(78.4,114.6),(73.8,107.6),(68.6,102.6)]                                  # 교차로 모퉁이에서 앞마당으로 오르는 판석 길
def crescent():
    """서쪽 모서리의 초승달 모양 금속 지붕(지하 주차장 경사로 덮개)"""
    c=(-19.5,95.5); z=Z1; A=np.radians(np.linspace(128,262,34)); ri=lambda q:9.8; ro=lambda q:9.8+7.6*math.sin(math.pi*min(max(q,0),1))**.8+1.6; k=K.Kit(); n=len(A)
    pt=lambda i,r_,h:(r_*math.cos(A[i]),r_*math.sin(A[i]),h)
    for i in range(n-1):
        q0,q1=i/(n-1),(i+1)/(n-1); a,b,cc,d=pt(i,ri(q0),3.3),pt(i,ro(q0),4.1),pt(i+1,ro(q1),4.1),pt(i+1,ri(q1),3.3); k.add([a,b,cc,d],[(0,1,2,3)],'k_cres'); k.add([(p[0],p[1],p[2]-.16) for p in(a,b,cc,d)],[(3,2,1,0)],'k_sofd'); k.add([b,(b[0],b[1],b[2]-.42),(cc[0],cc[1],cc[2]-.42),cc],[(0,1,2,3)],'k_steelr'); k.add([a,(a[0],a[1],a[2]-.30),(d[0],d[1],d[2]-.30),d],[(3,2,1,0)],'k_steelr'); k.rod((a[0],a[1],a[2]+.02),(b[0],b[1],b[2]+.02),.032,M['k_cres'],5)
        if i%5==2:
            for r_,h in((ri(q0)+.7,3.2),(ro(q0)-.8,3.75)): x,y,_=pt(i,r_,0); k.cyl((x,y,-2.5),.10,h+2.5,M['k_zinc'],12)
    K.put(k.mesh('kp_cres',False,''),Matrix.Translation((*w2(*c),z))@Matrix.Rotation(A2,4,'Z'),b_,0,'roof',.5)
    q=K.Kit(); B=[pt(i,ri(0)+.9,0)[:2] for i in range(4,n-4)]
    for a,b in zip(B,B[1:]): q.add([(*a,0),(*b,0),(*b,1.05),(*a,1.05)],[(0,1,2,3),(3,2,1,0)],'k_sg')
    K.put(q.mesh('kp_cresw',False,''),Matrix.Translation((*w2(*c),z))@Matrix.Rotation(A2,4,'Z'),b_,0,'land',.5)
def garden():
    """북동 정원: 비탈 잔디, 붉은 벽돌 길, 나무 정자, 문패 기둥, 나무"""
    path=[(76.,92.),(75.5,84.),(73.6,74.),(72.,64.),(70.8,54.),(70.6,44.),(73.,34.),(75.6,26.),(76.6,19.)]; P=[]; 
    for a,c in zip(path,path[1:]): P+=[tuple(np.array(a)+(np.array(c)-np.array(a))*t) for t in np.linspace(0,1,6)[:-1]]
    P.append(path[-1]); V=[];sz=[];tc=[];uv=[];hs=[]; r=np.random.RandomState(4); wd=1.05; cols=[hexc(q)[:3] for q in('#8f5141','#a3634e','#7a4438','#96604f')]; D=[np.subtract(b,a)/max(np.hypot(*np.subtract(b,a)),1e-6) for a,b in zip(P,P[1:])]; D.append(D[-1]); s=0
    dist=np.r_[0,np.cumsum([math.dist(a,b) for a,b in zip(P,P[1:])])]; T=lambda s:(np.array([np.interp(s,dist,[p[0] for p in P]),np.interp(s,dist,[p[1] for p in P])]),D[min(int(np.searchsorted(dist,s)),len(D)-1)])
    m=int(dist[-1]/.12); nx=10
    zc=lambda p:G(float(p[0]),float(p[1]))+.05
    for i in range(m):
        (p,d),(q,e)=T(i*.12),T((i+1)*.12); n0,n1=np.array([-d[1],d[0]]),np.array([-e[1],e[0]]); za,zb=zc(p),zc(q); of=.5*(i%2)
        for j in range(nx):
            x0,x1=-wd+2*wd*(j+of*.0)/nx,-wd+2*wd*(j+1)/nx; pts=[(*(p+n0*x0),za),(*(p+n0*x1),za),(*(q+n1*x1),zb),(*(q+n1*x0),zb)]; V+=[(*w2(a,b),h) for a,b,h in pts]; sz.append(4); tc.append(cols[r.randint(4)]); uv+=[(-.105,-.06),(.105,-.06),(.105,.06),(-.105,.06)]; hs+=[(.105,.06)]*4
    V=np.array(V); o=V.mean(0); me=L.facemesh('kp_brick',V-o,sz,['l_pave'],0,uv,hs,np.array(tc)); me.flip_normals(); K.put(me,Matrix.Translation(o),b_,0,'land',.5)
    # 정자
    c=(77.2,56.); z=G(*c)+.05; k=K.Kit(); k.cb(-2.6,2.6,-2.6,2.6,-.6,.06,'l_gl',.01); [k.cb(x-.09,x+.09,y-.09,y+.09,.06,2.5,'l_wood2',.008) for x in(-2.,2.) for y in(-2.,2.)]; [k.cb(-2.5,2.5,y-.07,y+.07,2.5,2.72,'l_wood2',.006) for y in(-2.,2.)]; [k.cb(x-.07,x+.07,-2.5,2.5,2.5,2.72,'l_wood2',.006) for x in(-2.,2.)]; k.add([(-3,-3,2.7),(3,-3,2.7),(3,3,2.7),(-3,3,2.7),(0,0,3.9)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(3,2,1,0)],'l_giwa'); [k.cb(-1.9,1.9,y-.22,y+.22,.42,.47,'l_wood',.005) for y in(-1.6,1.6)]
    K.put(k.mesh('kp_jeong',origin=''),Matrix.Translation((*w2(*c),z))@Matrix.Rotation(A2,4,'Z'),b_,0,'land',.5)
    k=K.Kit(); k.cb(-.55,.55,-.16,.16,0,3.6,'k_steel',.01); k.cb(-.62,.62,-.24,.24,-.1,.12,'l_gd',.01); K.put(k.mesh('kp_pyl',origin=''),Matrix.Translation((*w2(80.6,88.6),G(80.6,88.6)))@Matrix.Rotation(A2+math.pi/2,4,'Z'),b_,0,'land',.5)
    r=random.Random(21); T_=[]
    for v in np.arange(18,91,4.6):
        for u in(72.5,79.):
            x,y=float(u)+r.uniform(-1.4,1.4),float(v)+r.uniform(-1.5,1.5)
            if math.dist((x,y),c)<4.6 or min(math.dist((x,y),p) for p in P)<1.5: continue
            T_.append((x,y)); (lambda kd:tr(kd,x,y,r.uniform(.62,.92),prop=r.random()<.35,leaf='l_leafr' if kd=='maple' and r.random()<.5 else None))(r.choice(('zelkova','fringe','maple','zelkova','pine','fringe')))
    hedge([(82.6,90.5),(82.6,60.),(82.6,20.)],.9,.8,seed=5); shrubs([(77.6,62),(77.6,91),(81.4,91),(81.4,62)],'azalea',1.3,red=.35,seed=3,sc=(1.1,1.5),drift=.0); shrubs([(66.6,44),(66.8,58),(68.8,58),(68.6,44)],'azalea',1.6,red=.2,seed=4,sc=(1.,1.4)); shrubs([(78,20),(77.8,50),(81.2,50),(81.2,20)],'azalea',1.4,red=.2,seed=6,sc=(1.1,1.5),drift=.0)
    [tr('bansong',u,v,.9) for u,v in((74.6,90.4),(79.6,79.),(68.6,63.5))]; [K.put(L.lamp(4.6,0),Matrix.Translation((*w2(u,v),G(u,v)))@Matrix.Rotation(A2+2.,4,'Z'),b_,0,'light',.5,lg='city') for u,v in((74.4,79.),(69.2,50.),(74.6,37.))]; [K.put(L.flatbench(),Matrix.Translation((*w2(u,v),G(u,v)+.03))@Matrix.Rotation(A2+a,4,'Z'),b_,0,'land',.5) for u,v,a in((74.6,70.,1.4),(68.6,47.,1.5))]
def yard():
    """남동 안마당: 잔디, 흰 막 구조 그늘막, 다목적 구장, 나무. 법제연 쪽 비탈은 산울타리와 숲"""
    with site(b_,4.88):
        L.flat([(-20.,25.6),(-1.4,25.6),(-1.4,43.),(-20.,43.)],'k_courto',.02,12.); L.flat([(-16.6,27.8),(-4.8,27.8),(-4.8,40.8),(-16.6,40.8)],'k_court',.03,12.); q=[(-16.4,28.),(-5.,28.),(-5.,40.6),(-16.4,40.6)]
        for a,c in zip(q,q[1:]+q[:1]): line(*a,*c,.06,.036)
        line(-16.4,34.3,-5.,34.3,.06,.036); L.curb([(-20.2,25.4),(-1.2,25.4),(-1.2,43.2),(-20.2,43.2)],.18,.12)
        for u in(-17.2,-4.2): L.P(K.cached(('kphoop',),lambda k:(k.lathe((0,0,0),[(.09,0),(.08,3.1)],M['k_steel'],12),k.rod((0,0,3.0),(0,.9,3.25),.05,M['k_steel'],8),k.cb(-.9,.9,.9,.94,2.9,3.95,'k_white',.01),[k.rod((.23*math.cos(a),1.2+.23*math.sin(a),3.05),(.23*math.cos(a+.4),1.2+.23*math.sin(a+.4),3.05),.012,M['l_red'],5) for a in np.arange(0,6.2,.4)]),True,''),u,34.3,.02,math.pi/2 if u>-10 else -math.pi/2)
        for u in(-20.1,-1.3): L.rail((u,25.6),(u,43.),h=1.2)
    with site(b_,Z1+.03):
        L.pave([(24.8,43.4),(24.8,49.),(-22.,52.2),(-22.,50.4),(2.,48.6),(22.8,46.8),(22.8,17.),(25.,16.9)],lambda S,T,I,J,r:np.where(r.rand(len(S))<.12,'kc',np.where(r.rand(len(S))<.3,'kb','kd')),.3,.6)
    # 막 구조 그늘막
    c=(6.6,55.2); n=10; k=K.Kit(); f=lambda x,y:2.7+1.5*(1-abs(x))*(1-abs(y))*.9+.9*(abs(x*y))**1.2-.25*(1-abs(x*y)); V=[(3*x*(1-.10*(1-y*y)),3*y*(1-.10*(1-x*x)),f(x,y)) for y in np.linspace(-1,1,n+1) for x in np.linspace(-1,1,n+1)]; k.add(V,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],'l_mem'); [k.rod((3.5*x,3.5*y,0),(3*x,3*y,3.6),.06,M['k_white'],10) for x in(-1,1) for y in(-1,1)]; K.put(k.mesh('kp_mem',True,''),Matrix.Translation((*w2(*c),G(*c)))@Matrix.Rotation(A2,4,'Z'),b_,0,'land',.5)
    [K.put(L.tableset(False),Matrix.Translation((*w2(c[0]+x,c[1]),G(*c)+.02)),b_,0,'land',.5) for x in(-1.2,1.3)]
    hedge([(-18.2,82.6),(-16.2,64.6)],.9,.6,seed=31); shrubs([(-33.4,60.),(-35.6,82.),(-29.4,82.),(-28.,60.)],'azalea',1.2,red=.2,seed=32,sc=(1.,1.6),drift=.02); shrubs([(-29.6,34.),(-32.4,58.),(-28.,58.),(-25.4,34.)],'azalea',1.3,red=.2,seed=33,sc=(1.,1.5),drift=.03)
    for u,v,k,q in((-20.6,71.,'bansong',1.05),(-21.4,77.,'bansong',.85),(-31.4,66.,'zelkova',.9),(-32.6,78.,'fringe',.95),(-29.8,48.,'maple',1.05),(-21.8,60.4,'pine',.86),(-30.6,38.,'pine',.95)): tr(k,u,v,q)
    r=random.Random(31)
    for u,v,k,s in((-14.,57.,'zelkova',.9),(-19.,48.,'fringe',.9),(14.,55.5,'maple',1.),(19.6,50.4,'pine',.8),(2.,45.4,'fringe',.8),(12.,41.,'zelkova',.95),(17.6,33.,'maple',1.05),(5.,31.,'zelkova',.9),(11.,24.6,'pine',.95),(18.8,23.6,'zelkova',.85),(3.,22.6,'fringe',.9),(-25.,30.,'zelkova',.95),(-26.,40.,'pine',.9),(-27.6,56.,'zelkova',1.),(-24.6,64.,'fringe',.9),(-26.4,74.,'zelkova',.95),(-22.,80.,'maple',1.)): tr(k,u,v,s,leaf='l_leafr' if (u,v)==(17.6,33.) else None)
def slope():
    """법제연과의 사이 비탈: 산울타리, 숲, 두 마당을 잇는 계단"""
    r=random.Random(41); hedge([(24.,5.6),(76.,5.6)],1.,1.1,seed=7); hedge([(-24.,5.6),(16.,5.6)],1.,1.1,seed=8)
    for u in np.arange(-22,78,4.3):
        if 16<u<25: continue
        for v in(9.2,12.6): 
            if r.random()<.86: tr(r.choice(('zelkova','fringe','zelkova','pine','maple')),float(u)+r.uniform(-1.3,1.3),v+r.uniform(-1.,1.)+(2.5 if u<20 and v>10 else 0),r.uniform(.68,.98),prop=False)
    for a,c in((-22,15.6),(25.4,76)): shrubs([(a,7.),(a,11.),(c,11.),(c,7.)],'azalea',1.45,red=.15,seed=int(a)+90,sc=(1.3,1.8),drift=.0); shrubs([(a,11.5),(a,14.),(c,14.),(c,11.5)],'azalea',1.5,seed=int(a)+91,sc=(1.2,1.7),drift=.05)
    # 계단: 조세연 마당(u 20, v 18)에서 법제연 북서 길(v 3)로
    u0,wd,va,vb,z1,z0,n=stairline('mid')
    with site(b_,z0): L.stairs(u0,vb,-math.pi/2,wd,n,(z1-z0)/n,.33,{n//2:1.8+.33},0.,'l_gl')
    for s in(u0-wd/2-.15,u0+wd/2+.15):
        cheek(s,va-.2,vb+.2,z1,z0)
        with site(b_,z0): L.rail((s,vb),(s,va),None,.42,z1-z0+.42,.9)
    with site(b_,z0-.02): L.pave([(18.4,vb-.1),(18.4,vb+3.),(22.9,vb+3.),(22.9,vb-.1)],lambda S,T,I,J,r:np.where(r.rand(len(S))<.12,'kc','kd'),.3,.6)
def ground_():
    foot=[(16.,62.),(34.,62.),(38.4,43.),(32.,43.),(27.,18.2),(70.,16.),(64.,39.),(64.,60.),(70.,91.),(20.,89.),(-14.5,84.),(-12.5,63.)]; kl=[(0,0),(72,0),(72,-39.7),(0,-39.7)]; N=[p for p in LOTUV if 1]; lawnmesh(N,skip=[foot,[(-1.,-40.7),(73,-40.7),(73,1),(-1,1)]])
    turf([(-22.,44.6),(-20.,58.),(24.,56.),(24.,50.),(0,50.),(-20,52.4)],skip=[[(3,51.6),(10.2,51.6),(10.2,58.8),(3,58.8)]],seed=2,smax=1.5); turf([(66.6,40.),(66.8,60.),(70.,75.),(74.,92.),(81.8,92.),(81.8,20.),(78.,20.)],skip=[[(68.8,40),(69.,55),(71.8,75),(74,92),(77.4,92),(75.4,74),(72.6,54),(72.4,44),(75,34),(78.4,20),(74.6,20),(71,34)],[(73.8,52.6),(80.4,52.6),(80.4,59.4),(73.8,59.4)]],seed=3,smax=1.5)
class hold:
    """물체를 다 놓은 뒤에 컬렉션을 장면에 건다(물체가 많을 때 훨씬 빠르다)"""
    def __init__(s,b): s.b=b
    def __enter__(s):
        s.c=bpy.data.collections.get('T_'+s.b) or bpy.data.collections.new('T_'+s.b); K.CO[s.b]=s.c; q=bpy.context.scene.collection.children
        if s.c.name in q: q.unlink(s.c)
    def __exit__(s,*a): bpy.context.scene.collection.children.link(s.c)
def build(open_floors=()):
    with hold(b_): build_()
def clearlot():
    """배경의 숲(sur_wood 의 점 인스턴스)이 이 부지 안에 심은 나무와 풀, 법제연 대표 구도를 바로 앞에서 가리는 건너편 가로수 몇 그루를 뺀다. 배경이 없으면 아무 일도 하지 않는다"""
    for o in [o for o in bpy.data.objects if o.name.startswith('Wood_') and o.type=='MESH' and 'tm' in o.data.attributes]:
        me=o.data; n=len(me.vertices); co=np.empty(n*3,'f4'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); near=(np.abs(co[:,0]+270)<160)&(np.abs(co[:,1]+260)<160); ok=np.ones(n,bool); i=np.nonzero(near)[0]
        if len(i): ok[i]=~(L.pip(co[i,0],co[i,1],LOT)|L.pip(co[i,0],co[i,1],VIEW))
        if ok.all(): continue
        A=me.attributes; tm=np.empty(n*16,'f4'); A['tm'].data.foreach_get('value',tm); ix=np.empty(n,'i4'); A['idx'].data.foreach_get('value',ix); ti=np.empty(n,'f4'); A['tint'].data.foreach_get('value',ti); k=int(ok.sum()); q=bpy.data.meshes.new(me.name); q.vertices.add(k); q.vertices.foreach_set('co',co[ok].ravel()); B=q.attributes; B.new('tm','FLOAT4X4','POINT').data.foreach_set('value',tm.reshape(-1,16)[ok].ravel()); B.new('idx','INT','POINT').data.foreach_set('value',ix[ok]); B.new('tint','FLOAT','POINT').data.foreach_set('value',ti[ok]); q.update(); o.data=q; print('   부지 안 배경 나무 뺌',o.name,n-k)
def build_():
    mats(); clearlot()
    if 'k_sanst' not in M: L.granite('k_sanst','#a79c8c','#8f877b',14.,.8,.25,.35,.8)
    grade(); folk([('m1','talk',6,32.6,90.2,Z1+.03,15),('f1','hear',9,33.8,90.6,Z1+.03,200),('f3','phone',12,38.,89.,Z1+.03,100),('m6','look',4,-7.,53.,G(-7.,53.)+.02,-60)]); tower(); podium(); link(); annex(); ground_(); front(); crescent(); garden(); yard(); slope()
