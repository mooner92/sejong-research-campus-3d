"""단지 남서쪽의 2층 주차 건물(지도 way 608956734): 지상 1층 + 옥상 주차층
===============================================================================
build()      campus.build 가 땅·길·나무(sur_land, sur_road, sur_wood)를 놓은 뒤에 부른다. 이 자리의 배경 땅, 길섶, 나무를 치우고 건물을 놓는다
[좌표]       건물 좌표 (x,y,z): x 남서 변을 따라 서쪽→남쪽 모서리 0..96.5, y 남서→북동 0..57.6, z 월드 높이.  w(x,y) 로 월드, F 가 그 행렬
[읽은 것]    위성사진(계측만): 가운데 두 줄씩 다섯 묶음(열 줄, 칸 폭 2.5), 긴 변의 가장자리 칸, 짧은 변의 칸, 줄 끝 화단 열 곳, 노란 과속방지턱, 화살표, 흰 지붕 경사로 두 곳(5.2 x 21.6), 모서리 상자들, 북서쪽의 풀 심은 지붕 세 곳
             참고 사진(보기만 함): 짙은 회색 판석 벽, 옥상 바닥 위로 낮은 돌 난간벽 + 가는 스테인리스 난간, 잔디블록 칸과 검은 바퀴 멈춤대, 화단의 어린 나무, 나무 기둥 등, 북서쪽 1층 가게(하늘색 띠, 주황 차양), 남서쪽 자연석 비탈
[높이]       위성사진의 그림자로 잰 값: 북동 도로에서 난간벽 위까지 4.3~4.5 m(48 m 동의 그림자와 견줌) → 층 높이 3.5 m 안팎. 경사로 지붕은 바닥 위 3.3 m 에서 1.5 m 로 내려간다
             둘레 길(area.RZ 로 못박은 높이): 서쪽 모서리 +1.8(1층 바닥 ZF 1.5), 남쪽 모서리 +4.9(옥상 ZR 5.0), 남동쪽 길은 +4.8 에서 진입로 0 으로 내려간다. 남서·남동의 자연석 비탈은 땅 높이에서 계산하므로 길을 고치면 저절로 따라간다
===============================================================================
"""
from lib import *
import facade as K, land as L, functools
P0=np.array([-194.2,-41.3]); DX=np.array([.7764,-.6302]); DY=np.array([.6302,.7764]); OR=P0+DX*2.5-DY*3.1        # 지도의 서쪽 모서리에서 단지 진입로와 길섶 사이로 조금 옮겼다
W_,D_=96.5,57.6; ZF,ZR=1.5,5.0; SW_=2.5                # 1층 바닥, 옥상 바닥, 칸 폭
AN=math.atan2(DX[1],DX[0]); F=Matrix.Translation((OR[0],OR[1],0))@Matrix.Rotation(AN,4,'Z'); LOT=[]
def w(x,y): p=OR+DX*x+DY*y; return float(p[0]),float(p[1])
def loc(X,Y): dx,dy=X-OR[0],Y-OR[1]; return dx*DX[0]+dy*DX[1],dx*DY[0]+dy*DY[1]
def put(me,x=0.,y=0.,z=0.,rot=0.,k='panel',f=0,sc=1.,lg=None,mx=None):
    m=F@Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z')
    if mx is not None: m=m@mx
    if sc!=1: m=m@(Matrix.Scale(sc,4) if not isinstance(sc,tuple) else Matrix.Diagonal((*sc,1)))
    if lg is None and any(q and q.name.split('.')[0] in('l_lens','l_lampw','l_upl','k_lampc','k_lamp') for q in getattr(me,'materials',())): lg='city'
    # facade.put 과 같은 일을 하되 이름을 zz 로 시작한다. Blender 는 이름순 목록에 끼워 넣느라 물체가 6만 개면 하나에 12 ms 씩 걸리는데, 맨 뒤 이름이면 1 ms 가 안 된다
    K.ID[0]+=1; o=bpy.data.objects.new(f'zz_deck{f:02d}_{k}_{K.ID[0]}',me); q=K.OC.get(me.name); o.matrix_world=m@Matrix.Translation(q) if q is not None else m; o['b']='deck'; o['f']=int(f); o['k']=k; o['u']=.5; o.color=(0,.5,0,1)
    if lg: o['lg']=lg
    K.CO['deck'].objects.link(o); return o
def me(*key,fn,smooth=False): return K.cached(('dk',)+key,fn,smooth,'')
# ================================================================ 재질
def mats():
    K.mats(); L.plantmats(); L.hardmats(); from assets import pbr
    if 'dk_stone' in M:
        try: M['dk_stone'].name; return
        except ReferenceError:                                                  # 장면을 새로 연 뒤라 앞의 재질이 사라졌다
            for q in[q for q in M if q[:3]=='dk_']: del M[q]
    def tone(name,c0,c1,rough,grain,jit,streak=0.,sp=.4):
        m=mat(name,c0,rough,spec=sp); N,p=nt(m); h=K._hash(N); o=N.n('ShaderNodeTexCoord').outputs['Object']; q=N.n('ShaderNodeVectorMath',{'operation':'MULTIPLY'},i0=o); q.inputs[1].default_value=(2.2,2.2,.22)
        c=N.mix(N.ramp(N.noise(o,grain,4.,.75),[(.3,0.),(.7,1.)]),hexc(c0),hexc(c1)); k=N.math('ADD',1-jit,N.math('MULTIPLY',h[0],2*jit)); st_=N.ramp(N.noise(q.outputs[0],1.,5.,.6),[(.45,1.),(.75,1-streak)]); big=N.ramp(N.noise(o,.35,3.),[(.3,.93),(.7,1.06)])
        c=K._vm(N,'SCALE',c,sc=N.math('MULTIPLY',k,N.math('MULTIPLY',st_,big))); N.t.links.new(c,p.inputs['Base Color']); N.t.links.new(N.math('ADD',rough-.06,N.math('MULTIPLY',h[1],.12)),p.inputs['Roughness']); return m
    tone('dk_stone','#6f6c67','#8f8b84',.55,60.,.13,.24); tone('dk_cap','#827f79','#98948d',.6,60.,.05,.10); tone('dk_conc','#96938c','#aaa69d',.85,9.,.04,.30); tone('dk_beam','#a29f97','#b2aea5',.85,9.,.03,.14); tone('dk_floor','#777672','#8b8983',.55,3.,.02,.0,.5)
    K.metal('dk_can','#dfe1df',.38,.35,jit=.015,streak=.06,tilt=.004); K.metal('dk_louv','#3c3f42',.42,.5,jit=.05); mat('dk_mark','#e4e3dc',.6); mat('dk_yel','#d9b75c',.62); mat('dk_teal','#2f9aa0',.35); mat('dk_awn','#d9682a',.7); mat('dk_red','#b3261d',.4); mat('dk_blue','#1d4f9e',.4); mat('dk_stop','#17181a',.7)
    m=pbr('dk_rock','rock_boulder_dry',2.3,rough=1.,bump=2.,sat=.50,val=.96); N,p=nt(m); src=p.inputs['Base Color'].links[0].from_socket; h=N.n('ShaderNodeObjectInfo').outputs['Random']; g=N.n('ShaderNodeNewGeometry'); up=N.n('ShaderNodeSeparateXYZ',i0=g.outputs['Normal']).outputs[2]
    c=K._vm(N,'MULTIPLY',K._vm(N,'SCALE',src,sc=N.math('ADD',.72,N.math('MULTIPLY',h,.5))),N.mix(N.math('FRACT',N.math('MULTIPLY',h,7.3)),hexc('#e6dccb'),hexc('#cfd2d2'))); ms=N.math('MULTIPLY',N.ramp(N.noise(g.outputs['Position'],.9,5.,.65),[(.48,0.),(.66,.8)]),N.math('SUBTRACT',1,N.math('MULTIPLY',up,.45))); N.t.links.new(N.mix(ms,c,hexc('#3c4526')),p.inputs['Base Color'])
    # 바닥: 밝은 회색 블록(차로), 조금 짙은 블록(가장자리 칸), 잔디블록(가운데 칸). 멀어지면 줄눈을 평균 색으로 눌러 반짝이지 않는다
    def paver(name,c0,c1,jo,pw,ph,grass=None):
        m=mat(name,c0,.82,spec=.3); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; s=N.n('ShaderNodeSeparateXYZ',i0=o).outputs; d=N.n('ShaderNodeCameraData').outputs['View Distance']; near=N.n('ShaderNodeMapRange',Value=d,**{'From Min':40.,'From Max':170.,'To Min':1.,'To Max':0.}).outputs[0]
        row=N.math('FLOOR',N.math('DIVIDE',s[1],ph)); u=N.math('ADD',N.math('DIVIDE',s[0],pw),N.math('MULTIPLY',N.math('MODULO',row,2.),.5)); fr=lambda a,k:N.math('GREATER_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',a),.5)),.5-k)
        line=N.math('MAXIMUM',fr(u,jo/pw),fr(N.math('DIVIDE',s[1],ph),jo/ph)); r=N.n('ShaderNodeTexWhiteNoise',Vector=N.n('ShaderNodeCombineXYZ',i0=N.math('FLOOR',u),i1=row).outputs[0]).outputs[0]
        f=min(1.,2*jo/pw+2*jo/ph); lm=N.math('ADD',N.math('MULTIPLY',line,near),N.math('MULTIPLY',N.math('SUBTRACT',1,near),f)); base=N.mix(N.math('ADD',.5,N.math('MULTIPLY',N.math('SUBTRACT',r,.5),near)),hexc(c0),hexc(c1))
        wear=N.ramp(N.noise(o,.11,5.,.62),[(.3,.90),(.55,1.),(.75,1.05)]); fine=N.ramp(N.noise(o,1.4,5.,.65),[(.3,.93),(.7,1.05)]); drip=N.ramp(N.noise(o,.55,3.,.7),[(.62,1.),(.78,.86)])
        if grass:
            gn=N.noise(o,.45,5.,.65); gc=N.ramp(gn,[(.26,'#67663f'),(.44,'#586634'),(.70,'#43552a')]); gc=K._vm(N,'SCALE',gc,sc=N.ramp(N.noise(o,14.,3.,.7),[(.3,.7),(.7,1.25)])); c=N.mix(lm,gc,base)
        else: c=N.mix(lm,base,hexc('#6d6b66'))
        c=K._vm(N,'SCALE',c,sc=N.math('MULTIPLY',N.math('MULTIPLY',wear,fine),drip)); N.t.links.new(c,p.inputs['Base Color'])
        N.t.links.new(N.n('ShaderNodeBump',Strength=.4,Distance=.008,Height=N.math('MULTIPLY',N.math('SUBTRACT',1,line),near)).outputs[0],p.inputs['Normal'])
    paver('dk_pave','#757571','#83827d',.006,.6,.3); paver('dk_edge','#6a6b68','#777773',.006,.4,.2); paver('dk_grass','#847d71','#92897c',.085,.5,.5,True)
# ================================================================ 자리: 땅과 배경 치우기
@functools.lru_cache(None)
def ground():
    """건드리기 전의 땅 높이: 길섶을 포함한 도로 메시와 땅 가운데 높은 쪽"""
    try: import sur_land as S; return S.HH
    except Exception: import sur_data as D; return np.vectorize(D.h)
S_=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
LN=.44                                               # 남동쪽 길이 단지 진입로(z=0)와 만나는 끝(y 57)의 높이. 길을 다시 구우면 geo 에서 재어 맞춘다(r1 1.27, r3 .44)
def lane(y): return LN*S_((np.asarray(y,float)-26)/31.1)                      # 남동쪽 길: 진입로보다 LN 만큼 높게 끊겨 있어 y 26~57 에서 서서히 낮춘다
def warp(nm,x,y,z):
    """진입로와 만나는 길 두 곳의 높이를 고친 z. 남동쪽 길(x>97)과 북쪽 모서리의 보도(진입로 갓돌 11 cm 까지)"""
    a=(x>96.9)&(x<113)&(y>26)&(y<58); b=(x>-13.2)&(x<-5.2)&(y>52.5)&(y<58.6); z=z.copy()
    if nm=='RoadApron': z[a]=np.where(y[a]>57.,.006,-.7); return z                # 전에 턱을 메우던 조각은 길 밑으로 넣는다
    z[a]-=lane(y[a]); k=(x>100)&(x<107.6)&a&(y>54); z[k]=np.where(z[k]>-.2,np.maximum(z[k],.012),z[k]); t=S_((y[b]-52.5)/5.1); z[b]=np.minimum(z[b],z[b]*(1-t)+.11*t); return z
def rim():
    """비탈의 (안쪽 점, 바깥쪽 점) 줄. 바깥쪽은 길섶이 끝나는 선"""
    a=[((-5.75,4.6),(-6.35,4.4)),((-5.75,3.4),(-6.05,2.0)),((0.,1.2),(-2.2,-.15)),((0.,0.),(.6,-1.75)),((5.,0.),(5.,-2.95))]+[((x,0.),(x,-2.95+.0135*(x-5))) for x in np.linspace(5,92,30)[1:]]+[((96.5,0.),(95.2,-1.55)),((96.5,0.),(98.,.6)),((96.5,2.),(99.8,3.0)),((96.5,6.),(100.6,6.))]
    return a+[((96.5,y),(100.72 if y<43 else 100.5,y)) for y in [*np.linspace(6,42,13)[1:],44.6,47.2,49.8,52.4,54.8,57.1]]
def clear():
    """건물과 비탈 자리의 배경: 땅과 길섶은 밑으로 눌러 숨기고, 나무는 campus.clear_lot 이 치운다"""
    R=rim(); y1=R[-1][0][1]; pit=[p[1] for p in R]+[(W_+.3,y1),(W_+.3,D_+.12),(-5.72,D_+.12),(-5.72,41.2),(-6.3,41.),(-6.3,36.2)]; LOT[:]=[w(*p) for p in pit]; top={}
    for nm in('Roads','RoadApron','Land'):
        o=bpy.data.objects.get(nm)
        if not o: continue
        m=o.data; n=len(m.vertices); c=np.empty(n*3,'f4'); m.vertices.foreach_get('co',c); c=c.reshape(-1,3); x,y=loc(c[:,0].astype(float),c[:,1].astype(float))
        if nm!='Land': c[:,2]=warp(nm,x,y,c[:,2]); m.vertices.foreach_set('co',c.ravel()); m.update()
        if nm=='RoadApron': continue
        near=np.nonzero((x>-16)&(x<112)&(y>-12)&(y<66))[0]
        if nm=='Roads':
            top['P']=np.c_[x[near],y[near],c[near,2]]; from mathutils.bvhtree import BVHTree; k_=np.zeros(n,bool); k_[near]=1; nf=len(m.polygons); a=np.empty(nf,'i4'); t_=np.empty(nf,'i4'); m.polygons.foreach_get('loop_start',a); m.polygons.foreach_get('loop_total',t_); l=np.empty(len(m.loops),'i4'); m.loops.foreach_get('vertex_index',l)
            f_=[l[a[i]:a[i]+t_[i]] for i in np.nonzero(k_[l[a]])[0]]; mp=np.full(n,-1); mp[near]=np.arange(len(near)); f_=[mp[q].tolist() for q in f_ if k_[q].all()]; top['B']=BVHTree.FromPolygons([(float(x[i]),float(y[i]),0.) for i in near],f_); top['B3']=BVHTree.FromPolygons([(float(x[i]),float(y[i]),float(c[i,2])) for i in near],f_)      # 위에서 본 길섶·차도: 이 위에는 관목을 심지 않는다
        i=near[L.pip(x[near],y[near],pit)]; c[i,2]=np.minimum(c[i,2],-1.4)-(.3 if nm=='Land' else 0); m.vertices.foreach_set('co',c.ravel()); m.update(); print('  주차 건물 자리의',nm,'점',len(i),flush=True)
    o=bpy.data.objects.get('Road_hedge')                                          # 길가 생울타리(점마다 한 포기): 낮춘 길을 따라 내리고, 건물·비탈 자리의 것은 숨긴다
    if o: m=o.data; n=len(m.vertices); c=np.empty(n*3,'f4'); m.vertices.foreach_get('co',c); c=c.reshape(-1,3); x,y=loc(c[:,0].astype(float),c[:,1].astype(float)); c[:,2]=warp('Roads',x,y,c[:,2]); i=np.nonzero(L.pip(x,y,pit))[0]; c[i,2]=-60; m.vertices.foreach_set('co',c.ravel()); m.update()
    for o in bpy.data.objects:                                                   # 빈 땅의 풀 무더기(sur_land.weeds: 풀 하나가 네모 하나)
        if o.type!='MESH' or not o.name.startswith(('WeedG','WeedS')) or len(o.data.vertices)%4: continue
        m=o.data; n=len(m.vertices); c=np.empty(n*3,'f4'); m.vertices.foreach_get('co',c); c=c.reshape(-1,4,3); q=c.mean(1); x,y=loc(q[:,0].astype(float),q[:,1].astype(float)); i=L.pip(x,y,pit); c[i,:,2]=-60; i.any() and(m.vertices.foreach_set('co',c.ravel()),m.update())
    try: import campus; campus.clear_lot(LOT,'deck')
    except Exception as e: print('  나무 치우기 건너뜀',repr(e)[:100])
    H=ground(); Q=top.get('P'); B3=top.get('B3')
    def hz(x,y):
        h=B3.ray_cast(Vector((float(x),float(y),60.)),Vector((0,0,-1)))[0] if B3 else None      # 길 위는 그 면의 높이 그대로
        if h is not None: return float(h.z)
        z=float(H(*w(x,y)))-(float(lane(y)) if x>96.4 else 0.)
        if Q is not None and len(Q):
            d=np.hypot(Q[:,0]-x,Q[:,1]-y); i=np.argsort(d)[:4]
            if d[i[0]]<2.2: z=max(z,float(np.average(Q[i,2],weights=1/(d[i]+.05))))
        return z
    hz.road=lambda x,y,B=top.get('B'):(B.find_nearest(Vector((x,y,0.)))[3] if B else 99.) or 0.      # 길 면까지의 거리(0 이면 길 위)
    return hz
def bank(hz):
    """남서·남동 비탈: 흙과 풀 바탕, 큰 자연석, 사이사이 철쭉, 위쪽 난간"""
    R=rim(); rs=np.random.RandomState(4); P=[]; H0=ground()
    for a,b in R:
        zo=hz(*b)+.05; zi=min(ZR+.30,max(float(H0(*w(*a))),ZF))
        if a[1]>41: t=float(S_((a[1]-42)/15.1)); zi=zi*(1-t)+.02*t; zo=zo*(1-t)+(zo-.05)*t
        P.append((np.array([*a,zi]),np.array([*b,zo])))
    nx=7; V=[];Fc=[]
    for a,b in P:
        for j in range(nx+1): t=j/nx; q=a+(b-a)*t; q[2]=a[2]+(b[2]-a[2])*(t**.85); q[2]+=(.18*math.sin(q[0]*1.7+j)*math.sin(q[1]*2.1)) if 0<j<nx else 0; V.append(tuple(q))
    n=nx+1
    for i in range(len(P)-1): Fc+=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for j in range(nx)]
    m=bpy.data.meshes.new('dk_bank'); m.from_pydata(V,[],Fc); m.materials.append(M['l_soil']); m.polygons.foreach_set('use_smooth',[True]*len(Fc)); m.update(); put(m,k='land')
    up=sum(f.normal.z for f in m.polygons); up<0 and m.flip_normals()
    RK=[L.rock(i,4,((1.,.62,.74),(1.,.70,.58),(.86,.66,.82))[i%3],.24,'dk_rock',9) for i in range(10,19)]; nr=ns=0; SH=[L.plant('azalea',v,.55,.62) for v in range(3)]+[L.plant('hedge',v,1.2,.55,.55) for v in range(2)]
    for (a0,b0),(a1,b1) in zip(P,P[1:]):                                       # 큰 돌을 어긋나게 쌓고, 줄마다 사이와 위에 관목을 심는다. 위로 갈수록 풀이 많다
        Ls=max(np.linalg.norm((a1-a0)[:2]),np.linalg.norm((b1-b0)[:2])); out=(b0-a0+b1-a1)[:2]; g=math.atan2(out[1],out[0]); tx=np.array([-math.sin(g),math.cos(g)])
        if a0[1]>42.5 and (b0[2]+b1[2]-a0[2]-a1[2])/2<.8:                        # 진입로 가까이 낮아진 끝: 관목만
            for i in range(9): u,t=rs.uniform(.12,.82),rs.rand(); q=a0+(a1-a0)*t; q=q+(b0+(b1-b0)*t-q)*u; put(SH[rs.choice(5)],q[0],q[1],q[2]-.06,rs.rand()*6.28,'tree',sc=rs.uniform(.8,1.25)); ns+=1
        dz=(b0[2]-a0[2]+b1[2]-a1[2])/2; run=np.linalg.norm(out)/2; sl=math.hypot(dz,run); rows=int(round(sl/1.02)) if dz>.8 else 0
        def at(t,u): a,b=a0+(a1-a0)*t,b0+(b1-b0)*t; q=a+(b-a)*u; q[2]=a[2]+(b[2]-a[2])*u**.85; return q
        def sh(q,e,z,s): nonlocal ns; put(SH[rs.choice(5,p=(.27,.27,.26,.1,.1))],q[0]+tx[0]*e,q[1]+tx[1]*e,q[2]+z,rs.rand()*6.28,'tree',sc=s); ns+=1
        for j in range(rows):
            u=(j+.4)/rows; x=rs.uniform(-.6,.2)
            while x<Ls:
                s=rs.choice([.72,.95,1.2,1.5],p=[.25,.35,.27,.13])*rs.uniform(.92,1.08); wd=1.55*s; t=min(max((x+wd/2)/Ls,0),1); q=at(t,u); x+=wd*.93
                if rs.rand()<.16+.30*u: [sh(q,rs.uniform(-.5,.5)*wd*.8,-.22+rs.uniform(-.1,.25),rs.uniform(1.,1.5)) for _ in range(2)]; continue
                put(RK[rs.randint(9)],q[0],q[1],q[2]-.62*s,g+math.pi/2+rs.uniform(-.3,.3)+(math.pi if rs.rand()<.5 else 0),'land',sc=(s,s,s*rs.uniform(.85,1.05)),mx=Matrix.Rotation(rs.uniform(-.16,.16),4,'X')); nr+=1
                if rs.rand()<.62: sh(q,wd*.5,.02,rs.uniform(.65,1.15))
        for i in range(m_:=max(1,round(Ls/.8))):
            if dz>.6: q=at((i+.5)/m_,.93); sh(q,0,-.05,rs.uniform(1.05,1.45))
    # 비탈 바깥 끝과 길섶 사이: 배경 땅이 눌리며 생긴 골을 흙과 관목으로 메운다. 길섶보다 4 cm 낮아 길 밑으로 숨는다
    E=[]; V=[]
    for a,b in P: o=(b-a)[:2]; o=o/max(np.linalg.norm(o),1e-6); E.append((b,o)); V+=[(b[0]-.1*o[0],b[1]-.1*o[1],b[2]-.03)]+[(b[0]+o[0]*e,b[1]+o[1]*e,hz(b[0]+o[0]*e,b[1]+o[1]*e)-.04) for e in(.7,1.4,2.1,2.8)]
    m=bpy.data.meshes.new('dk_apron'); m.from_pydata(V,[],[(i*5+j,i*5+j+1,i*5+j+6,i*5+j+5) for i in range(len(P)-1) for j in range(4)]); m.materials.append(M['l_soil']); m.polygons.foreach_set('use_smooth',[True]*len(m.polygons)); m.update(); sum(f.normal.z for f in m.polygons)<0 and m.flip_normals(); put(m,k='land')
    for (b0,o0),(b1,o1) in zip(E,E[1:]):
        for t in np.arange(.2,1.,.4 if np.linalg.norm((b1-b0)[:2])<2.2 else .2):
            for e in(.35,1.,1.65):
                q=(b0+(b1-b0)*t)[:2]+(o0+(o1-o0)*t)*e
                if hz.road(*q)>.45 and rs.rand()<.8: put(SH[rs.randint(3)],q[0],q[1],hz(*q)-.08,rs.rand()*6.28,'tree',sc=rs.uniform(.9,1.3)); ns+=1
    for (a0,b0),(a1,b1) in zip(P,P[1:]):                                       # 위쪽 추락 방지 난간
        if min(b0[2]-a0[2],b1[2]-a1[2])>1.0 and np.linalg.norm((b1-b0)[:2])>.6: rail(b0[:2],b1[:2],b0[2]-.02,b1[2]-.02,1.1)
    print('  비탈 돌',nr,'관목',ns,flush=True)
def rail(a,b,z0,z1=None,h=1.1,n=4):
    a,b=np.array(a,float),np.array(b,float); z1=z0 if z1 is None else z1; Lg=float(np.linalg.norm(b-a)); g=math.atan2(b[1]-a[1],b[0]-a[0]); dz=round(z1-z0,2)
    def f(k):
        q=max(1,round(Lg/1.6)); z=lambda x:dz*x/Lg
        for i in range(q+1): x=.03+(Lg-.06)*i/q; k.cb(x-.02,x+.02,-.02,.02,z(x)-.05,z(x)+h,'k_sus',.003)
        for j in range(n): t=.18+(h-.18)*j/(n-1); r=.024 if j==n-1 else .013; k.rod((0,0,t),(Lg,0,dz+t),r,M['k_sus'],8)
    put(me('rail',round(Lg,2),dz,h,n,fn=f,smooth=True),a[0],a[1],z0,g,'rail')
# ================================================================ 벽: 판석을 한 장씩 붙인다
def wall(p0,p1,z0,z1,op=(),t=.25,pw=.6,ph=1.05,cap=True,f=0,z1b=None,mt='dk_stone'):
    """p0→p1 의 왼쪽이 바깥. op=[(x0,x1,z0,z1)] 뚫린 자리"""
    p0,p1=np.array(p0,float),np.array(p1,float); Lg=float(np.linalg.norm(p1-p0)); g=math.atan2(p1[1]-p0[1],p1[0]-p0[0]); k=K.Kit(); xs=sorted({0.,Lg,*[q for o in op for q in o[:2]]}); R=[]
    for a,b in zip(xs,xs[1:]):
        o=[q for q in op if q[0]<=a+1e-6 and q[1]>=b-1e-6]
        if not o: R.append((a,b,z0,z1)); continue
        z=z0
        for q in sorted(o,key=lambda q:q[2]): 
            if q[2]>z+.02: R.append((a,b,z,q[2]))
            z=q[3]
        if z1>z+.02: R.append((a,b,z,z1))
    for a,b,c,d in R:
        k.b(a,b,-t,0,c,d,'k_seal'); gx=[a]+[q for q in np.arange(math.floor(a/pw)*pw,b,pw) if a+.12<q<b-.12]+[b]; gz=[c]+[q for q in np.arange(z1-.0-ph*20,d,ph) if c+.15<q<d-.15]+[d]
        for x0,x1 in zip(gx,gx[1:]):
            for u0,u1 in zip(gz,gz[1:]): k.b(x0+.004,x1-.004,-.01,.035,u0+.004,u1-.004,mt); k.b(x0+.004,x1-.004,-t-.03,-t+.005,u0+.004,u1-.004,mt) if u1>ZR-.1 else None
        # 뚫린 자리의 옆면
    for a,b,c,d in op: k.b(a-.001,a+.03,-t,.036,c,d,mt); k.b(b-.03,b+.001,-t,.036,c,d,mt); k.b(a,b,-t,.05,c-.03,c+.03,'dk_cap'); k.b(a,b,-t,.036,d-.03,d+.001,mt)
    if cap:
        n=max(1,round(Lg/1.2)); [k.cb(Lg*i/n+.003,Lg*(i+1)/n-.003,-t-.06,.07,z1,z1+.06,'dk_cap',.006) for i in range(n)]
    put(k.mesh('dk_wall',origin=''),p0[0],p0[1],0,g,'panel',f)
def shell(hz):
    zb=-.6; zt=ZR+.42; so,to=ZF+.95,ZR-.72
    # 북동(단지 쪽): 기둥 사이가 뚫린 1층, 가운데 차 드나드는 문
    piers=[0,8.04,16.08,24.12,32.16,36.0,43.6,48.24,56.28,64.32,72.36,80.4,88.44,96.5]; op=[]
    for a,b in zip(piers,piers[1:]): op.append((a+.45,b-.45,so,to) if a!=36.0 else (a+.2,b-.2,-.05,3.75))
    wall((0,D_),(W_,D_),zb,zt,op)
    k=K.Kit()
    for a,b,c,d in op:                                                          # 뚫린 자리: 얇은 틀과 가로 봉
        if c<0: continue
        k.ring(a+.03,b-.03,c+.03,d,.05,D_-.20,D_-.14,'dk_louv'); [k.rod((a+.05,D_-.17,c+q),(b-.05,D_-.17,c+q),.016,M['k_sus'],6) for q in(.18,.36,.54)]; [k.cb(a+(b-a)*i/4-.025,a+(b-a)*i/4+.025,D_-.2,D_-.14,c+.03,d,'dk_louv',.003) for i in(1,2,3)]
    put(k.mesh('dk_open',origin=''),k='bay')
    # 남동·남서: 비탈에 묻힌 면은 위쪽 난간벽만 보인다. 땅이 낮은 북쪽 끝에는 가로로 긴 환기창
    wall((W_,D_),(W_,0),zb,zt,[(1.2,7.4,ZR-1.55,ZR-.85),(9.2,14.6,ZR-1.55,ZR-.85)]); wall((W_,0),(0,0),ZR-1.,zt); wall((0,0),(0,D_),ZR-1.0,ZR+.02,cap=False)
    k=K.Kit(); [k.b(W_-.16,W_-.12,D_-b,D_-a,ZR-1.55,ZR-.85,'k_dark') for a,b in((1.2,7.4),(9.2,14.6))]; put(k.mesh('dk_vent',origin=''),k='bay')
    n=round(W_/4.02)
    for i in range(n): rail((W_*i/n,.13),(W_*(i+1)/n,.13),zt+.05,h=.68,n=3); rail((W_*i/n,D_-.13),(W_*(i+1)/n,D_-.13),zt+.05,h=.68,n=3)
    n=14; [rail((W_-.13,D_*i/n),(W_-.13,D_*(i+1)/n),zt+.05,h=.68,n=3) for i in range(n)]
    gate()
def gate():
    """차 드나드는 문: 흰 처마, 높이 제한 막대, 표지, 안쪽으로 오르는 경사 바닥"""
    x0,x1=36.2,43.4; k=K.Kit(); k.cb(x0-.7,x1+.7,D_-.1,D_+1.35,3.95,4.12,'dk_can',.02); k.cb(x0-.6,x1+.6,D_+.0,D_+1.25,3.93,3.955,'k_sof',.004); [k.b(x-.5,x+.5,D_+.55,D_+.67,3.915,3.93,'k_lampc') for x in np.linspace(x0+.8,x1-.8,4)]
    for i in range(18): a=x0+.35+(x1-x0-.7)*i/18; b=x0+.35+(x1-x0-.7)*(i+1)/18; k.b(a,b,D_+.30,D_+.42,2.42,2.62,'dk_yel' if i%2 else 'k_dark')
    [k.rod((x,D_+.36,2.6),(x,D_+.36,3.95),.012,M['k_sus'],6) for x in(x0+.7,x1-.7)]
    k.b(x0+.05,x0+.12,D_-6,D_-.3,1.3,1.42,'dk_yel'); k.cb(x0-.1,x0+.12,D_+.12,D_+.34,-.1,.95,'dk_yel',.02); k.cb(x1-.12,x1+.1,D_+.12,D_+.34,-.1,.95,'dk_yel',.02); k.b((x0+x1)/2-.04,(x0+x1)/2+.04,D_-9.5,D_-.6,.0,.0+.02,'dk_yel')
    k.add([(x0,D_-10.2,ZF),(x1,D_-10.2,ZF),(x1,D_+.55,.03),(x0,D_+.55,.03)],[(0,1,2,3)],'dk_floor'); [k.b(x,x+.16,D_-10.2,D_-.26,-.3,ZF+.14,'dk_conc') for x in(x0-.16,x1)]      # 경사 바닥 옆의 턱: 1층 바닥 아래가 비어 보이지 않게 막는다
    for sx,c,z in((x0-1.05,'dk_blue',3.0),(x1+1.05,'dk_red',3.0)): k.cyl((sx,D_+.05,z),.36,.03,M['dk_mark'] if c=='dk_red' else M[c],28,axis=Vector((0,1,0)))
    put(k.mesh('dk_gate',origin=''),k='bay')
    for t,x,z,s,c in(('P',x0-1.05,3.0,.50,'dk_mark'),('2.3m',x1+1.05,3.0,.23,'dk_stop')):
        cu=bpy.data.curves.new('dk_t','FONT'); cu.body=t; cu.size=s; cu.align_x='CENTER'; cu.align_y='CENTER'; o=bpy.data.objects.new('dk_t',cu); m=bpy.data.meshes.new_from_object(o); bpy.data.objects.remove(o); m.materials.clear(); m.materials.append(M[c]); put(m,x,D_+.095,z,math.pi,'rail',mx=Matrix.Rotation(math.pi/2,4,'X'))
    r=K.Kit(); r.lathe((0,0,0),[(.29,0),(.37,0),(.37,.012),(.29,.012),(.29,0)],M['dk_red'],28); put(r.mesh('dk_ring',origin=''),x1+1.05,D_+.082,3.0,0,'rail',mx=Matrix.Rotation(-math.pi/2,4,'X'))
# ================================================================ 뼈대: 바닥, 기둥, 보, 경사로
RAMP=((.35,5.55,26.0,47.6,1),(W_-5.55,W_-.35,27.2,48.8,-1))                       # x0,x1,y0(아래쪽 끝),y1(옥상에서 들어가는 끝), 차로가 있는 쪽
def quads(k,x0,x1,y0,y1,z,mt,holes=RAMP):
    xs=sorted({x0,x1,*[q for h in holes for q in h[:2] if x0<q<x1]}); ys=sorted({y0,y1,*[q for h in holes for q in h[2:4] if y0<q<y1]})
    for a,b in zip(xs,xs[1:]):
        for c,d in zip(ys,ys[1:]):
            if any(h[0]<=a+1e-6 and h[1]>=b-1e-6 and h[2]<=c+1e-6 and h[3]>=d-1e-6 for h in holes): continue
            k.quad([(a,c,z),(b,c,z),(b,d,z),(a,d,z)],mt)
def frame():
    k=K.Kit(); quads(k,.05,W_-.05,.05,D_-.05,ZR-.02,'dk_pave')                          # 옥상 바닥(차로)
    for h in RAMP:                                                                       # 경사로: 바닥, 옆벽, 난간벽
        x0,x1,y0,y1,sd=h; k.add([(x0,y0,ZF),(x1,y0,ZF),(x1,y1,ZR),(x0,y1,ZR)],[(0,1,2,3)],'dk_floor'); k.add([(x0,y0,ZF-.3),(x1,y0,ZF-.3),(x1,y1,ZR-.3),(x0,y1,ZR-.3)],[(3,2,1,0)],'dk_conc')
        for i in range(20): y=y0+(y1-y0)*(i+.5)/20; z=ZF+(ZR-ZF)*(i+.5)/20; k.b(x0+.4,x1-.4,y-.05,y+.05,z-.02,z+.03,'dk_conc')
        for x in(x0,x1): k.add([(x,y0,ZF-.3),(x,y1,ZF-.3),(x,y1,ZR),(x,y0,ZR)],[(0,1,2,3)],'dk_conc')
    put(k.mesh('dk_deck',origin=''),k='slab',f=1)
    k=K.Kit(); q=[(x0,x1,y0,y1) for x0,x1,y0,y1,_ in RAMP]; xs=[0,*sorted({v for r in q for v in r[:2]}),W_]; hole=lambda a,b:any(r[0]<=a+1e-6 and r[1]>=b-1e-6 for r in q)
    for a,b in zip(xs,xs[1:]):                                                            # 옥상 바닥판(아래에서 보이는 면)
        if b-a<.01: continue
        r=next((r for r in q if r[0]<=a+1e-6 and r[1]>=b-1e-6),None)
        for c,d in(((.05,r[2]),(r[3],D_-.05)) if r else ((.05,D_-.05),)): k.b(max(a,.05),min(b,W_-.05),c,d,ZR-.24,ZR-.03,'dk_beam')
    cx=[.5]+[8.04*i for i in range(1,12)]+[W_-.5]; cy=[.55]+[8.23*i for i in range(1,7)]+[D_-.55]; inr=lambda x,y:any(r[0]-.4<x<r[1]+.4 and r[2]-.4<y<r[3]+.4 for r in q)
    for x in cx[1:-1]: k.b(x-.22,x+.22,.3,D_-.3,ZR-.82,ZR-.2,'dk_beam')
    for y in cy[1:-1]: k.b(6.2,W_-6.2,y-.2,y+.2,ZR-.72,ZR-.2,'dk_beam')
    k.b(.1,W_-.1,D_-.65,D_-.26,ZR-.75,ZR-.2,'dk_beam'); put(k.mesh('dk_slab',origin=''),k='slab',f=1)
    col=me('col',fn=lambda k:(k.cb(-.28,.28,-.28,.28,-.02,ZR-ZF-.6,'dk_conc',.02),k.b(-.285,.285,-.285,.285,.0,1.0,'dk_yel'),[k.b(-.288,.288,-.288,.288,.12+i*.25,.24+i*.25,'k_dark') for i in range(4)]))
    [put(col,x,y,ZF,0,'col') for x in cx for y in cy if not inr(x,y) and not(35.8<x<43.8 and y>46)]
    # 1층 바닥과 칸
    k=K.Kit(); g=(36.2,43.4,D_-10.2,D_-.05,0); quads(k,.05,W_-.05,.05,D_-.05,ZF,'dk_floor',(g,)); ln=lambda x0,x1,y0,y1,mt='dk_mark':k.quad([(x0,y0,ZF+.008),(x1,y0,ZF+.008),(x1,y1,ZF+.008),(x0,y1,ZF+.008)],mt)
    for x in np.arange(1.2,W_-1,2.5):
        if not 34.4<x<45: ln(x-.05,x+.05,D_-5.6,D_-.5)
        ln(x-.05,x+.05,D_-17.2,D_-12.2) if not 34.4<x<45 else None; ln(x-.05,x+.05,D_-22.4,D_-17.4)
    put(k.mesh('dk_f1',origin=''),k='slab')
    k=K.Kit(); k.b(.1,W_-.1,16.0,16.2,ZF,ZR-.2,'dk_beam'); put(k.mesh('dk_back',origin=''),k='panel')           # 안쪽 벽(기계실). 그 너머는 만들지 않는다
    tube=me('tube',fn=lambda k:(k.cb(-.65,.65,-.07,.07,.03,.09,'k_white',.006),k.b(-.62,.62,-.035,.035,.0,.03,'k_lampc'),k.rod((-.5,0,.09),(-.5,0,.5),.006,M['k_sus'],5),k.rod((.5,0,.09),(.5,0,.5),.006,M['k_sus'],5)))
    for y in(D_-3.,D_-8.8,D_-14.8,D_-20.,D_-26.,D_-34.):
        for x in np.arange(4.,W_-3,4.02):
            if not inr(x,y): put(tube,x,y,ZR-1.12,0,'light',lg='city')
    l=bpy.data.lights.get('dk_area') or bpy.data.lights.new('dk_area','AREA'); l.shape='RECTANGLE'; l.size=14.; l.size_y=1.2; l.energy=800; l.color=(.93,.97,1.)
    for y in(D_-5.,D_-15.,D_-27.):
        for x in np.arange(8.,W_,16.1): put(l,x,y,ZR-.95,0,'light',lg='city')
# ================================================================ 옥상
YS=(.35,5.2,5.8,10.9,12.6,45.15,46.85,51.85,52.4,57.25)                    # 가장자리 칸 | 띠 | 차로 | 화단 | 칸 | 화단 | 차로 | 띠 | 칸
ROWX=[(11.3+i*15.95,21.5+i*15.95) for i in range(5)]                        # 가운데 다섯 묶음(두 줄씩)
STALL=[]                                                                    # (x,y,방향,구역)
def deck():
    STALL.clear(); z=ZR; k=K.Kit(); q=lambda x0,x1,y0,y1,mt,dz=.0:k.quad([(x0,y0,z+dz),(x1,y0,z+dz),(x1,y1,z+dz),(x0,y1,z+dz)],mt); wh='dk_mark'
    q(5.8,91.,YS[0]-.05,YS[1],'dk_edge'); q(10.6,81.6,YS[8],YS[9]+.05,'dk_edge'); q(.3,5.6,5.6,25.8,'dk_edge'); q(91.,96.2,12.4,27.0,'dk_edge')
    for a in(YS[1],YS[7]): [k.cb(11.+75.3*i/63+.004,11.+75.3*(i+1)/63-.004,a+.02,a+.58,z-.03,z+.012,'dk_cap',.003) for i in range(63)]          # 가장자리 칸과 차로 사이의 배수 띠
    for x in(10.75,86.4): [k.cb(x-.16,x+.16,YS[3]+31.2*i/26*1.0+1.7,YS[3]+31.2*(i+1)/26+1.69,z-.03,z+.012,'dk_cap',.003) for i in range(26)]
    def ln(x0,x1,y0,y1): q(x0,x1,y0,y1,wh,.012)
    for x in np.arange(6.3,91.3,2.5):
        ln(x-.05,x+.05,YS[0],YS[1]); x+2.5<91.4 and STALL.append((x+1.25,2.75,-math.pi/2,'s'))
    for x in np.arange(11.1,81.7,2.5): ln(x-.05,x+.05,YS[8],YS[9]); x+2.5<81.8 and STALL.append((x+1.25,54.9,math.pi/2,'n'))
    for y in np.arange(5.8,25.9,2.5): ln(.45,5.5,y-.05,y+.05); y+2.5<25.9 and STALL.append((2.9,y+1.25,math.pi,'w'))
    for y in np.arange(12.4,27.5,2.4): ln(91.1,96.1,y-.05,y+.05); y+2.4<27.3 and STALL.append((93.7,y+1.2,0,'e'))
    stop=me('stop',fn=lambda k:[k.cb(x-.42,x+.42,-.075,.075,-.01,.11,'dk_stop',.02) for x in(-.55,.55)]); y0,y1=YS[4]+.02,YS[5]
    for x0,x1 in ROWX:
        xm=(x0+x1)/2; q(x0,x1,y0,y1,'dk_grass',.004); q(xm-.14,xm+.14,y0,y1,'dk_cap',.010)
        for i in range(14): y=y0+2.5*i; k.quad([(x0,y-.05,z+.012),(x1,y-.05,z+.012),(x1,y+.05,z+.012),(x0,y+.05,z+.012)],'dk_cap')
        for i in range(13):
            y=y0+2.5*(i+.5)
            for s in(-1,1): STALL.append((xm+s*2.62,y,math.pi if s<0 else 0,'c')); put(stop,xm+s*.92,y,z,math.pi/2,'land',1)
    # 화살표와 가운데 점선, 과속방지턱, 건널목
    def arrow(x,y,a):
        c,s=math.cos(a),math.sin(a); R=lambda p,q:(x+p*c-q*s,y+p*s+q*c,z+.013); k.add([R(-1.9,-.09),R(.5,-.09),R(.5,.09),R(-1.9,.09)],[(0,1,2,3)],wh); k.add([R(.5,-.36),R(1.7,0),R(.5,.36)],[(0,1,2)],wh)
    for i in range(4):
        xm=(ROWX[i][1]+ROWX[i+1][0])/2; arrow(xm-.2+(i%2)*.2,42.3,math.pi/2); arrow(xm+.4,14.6,-math.pi/2 if i%2 else math.pi/2); [ln(xm+s*1.45-.07,xm+s*1.45+.07,26.2+j*2.3,27.7+j*2.3) for s in(-1,1) for j in range(2)]
    arrow(4.6,51.4,math.pi); arrow(8.2,12.,math.pi/2); arrow(89.,40.,-math.pi/2)
    def hump(x0,x1,y0,y1,al):
        """노란색과 흰색 사선의 볼록한 턱. al: 턱이 놓인 방향(0=x)"""
        Lg,wd=(x1-x0,y1-y0) if al==0 else (y1-y0,x1-x0); n=max(4,round(Lg/.62)); pr=[(-.5+i/8,.075*math.cos((i/8-.5)*math.pi)) for i in range(9)]
        for i in range(n+2):
            for j in range(8):
                f=lambda u,v:min(max((u-1+(v+.5)*1.6)/n,0),1)*Lg; (v0,h0),(v1,h1)=pr[j],pr[j+1]; P=[(f(i,v0),v0*wd,h0),(f(i+1,v0),v0*wd,h0),(f(i+1,v1),v1*wd,h1),(f(i,v1),v1*wd,h1)]
                if P[1][0]-P[0][0]<1e-3 and P[2][0]-P[3][0]<1e-3: continue
                T=(lambda p:(x0+p[0],(y0+y1)/2+p[1],z+.008+p[2])) if al==0 else (lambda p:((x0+x1)/2-p[1],y0+p[0],z+.008+p[2])); k.add([T(p) for p in P],[(0,1,2,3)],'dk_yel' if i%2 else wh)
    ym=31.9                                                                      # 위성사진: 가운데 칸 줄을 아래에서 .59 지난 자리
    for i in range(4): hump(ROWX[i][1]+.1,ROWX[i+1][0]-.1,ym-1.05,ym+1.05,0)
    hump(5.7,10.6,ym-1.05,ym+1.05,0); hump(86.6,90.8,ym+.2,ym+2.3,0)
    for x in(31.6,63.5): hump(x-1.05,x+1.05,YS[2]+.1,YS[3]-.1,1); hump(x-1.05,x+1.05,YS[6]+.1,YS[7]-.1,1)
    for x in(10.75,86.4):
        for y0_,y1_ in((YS[2],YS[3]),(YS[6]-.2,YS[8]+1.)): n=int((y1_-y0_)/.85); [q(x-.42,x+.42,y0_+.15+i*.85,y0_+.62+i*.85,wh,.017) for i in range(n)]      # 배수 띠와 겹치는 곳이 있어 5 mm 높다
    put(k.mesh('dk_marks',origin=''),k='slab',f=1)
    # 화단: 돌 테두리, 흙, 관목, 어린 나무 두 그루, 등
    rs=np.random.RandomState(8); SH=[L.plant('azalea',v,.55,.62) for v in range(3)]; Lx=ROWX[0][1]-ROWX[0][0]
    bx=me('bed',fn=lambda k:([k.cb(a,b,c,d,-.02,.42,'dk_stone',.01) for a,b,c,d in((0,Lx,0,.16),(0,Lx,1.54,1.7),(0,.16,.16,1.54),(Lx-.16,Lx,.16,1.54))],[k.cb(-.02+(Lx+.04)*i/9+.003,-.02+(Lx+.04)*(i+1)/9-.003,y-.02,y+.2,.42,.47,'dk_cap',.005) for i in range(9) for y in(0,1.5)],k.b(.16,Lx-.16,.16,1.54,.3,.36,'l_soil')))
    for i,(x0,x1) in enumerate(ROWX):
        for j,y in enumerate((YS[3],YS[5])):
            put(bx,x0,y,z,0,'land',1)
            for a in np.arange(.55,Lx-.3,.62):
                for b in(.52,1.15): rs.rand()<.93 and put(SH[rs.randint(3)],x0+a+rs.uniform(-.1,.1),y+b+rs.uniform(-.06,.06),z+.32,rs.rand()*6.28,'tree',1,sc=rs.uniform(.72,.98))
            for a in(2.5,7.7): s_,t_=to_st(*w(x0+a,y+.85)); L.T('fringe' if (i+j)%2 else 'zelkova',s_,t_,z+.36,(.62 if (i+j)%2 else .5)*rs.uniform(.9,1.1),support=True)
            if (i+j)%2==0: post(x0+5.1,y+.85,z+.36,math.pi/2 if j==0 else -math.pi/2)
    for x,y,a in((5.9,3.2,math.pi/2),(33.,.75,math.pi/2),(62.,.75,math.pi/2),(91.2,8.,math.pi),(10.4,56.2,-math.pi/2),(47.,56.9,-math.pi/2),(82.6,56.2,-math.pi/2)): post(x,y,z,a)
    [canopy(h) for h in RAMP]; boxes()
def post(x,y,z,a):
    """나무 기둥 등과 바닥에 떨어지는 불빛(조명 그룹 city: 밤에만 살아난다)"""
    l=bpy.data.lights.get('dk_post') or bpy.data.lights.new('dk_post','SPOT'); l.energy=3500; l.spot_size=math.radians(150); l.spot_blend=.9; l.shadow_soft_size=.18; l.color=(1.,.90,.76)
    put(L.lamp(5.6),x,y,z,a,'light',1); put(l,x+.95*math.cos(a),y+.95*math.sin(a),z+4.93,0,'light',1,lg='city')
def canopy(h):
    """경사로 위의 금속 지붕: 들어가는 쪽이 높고 경사로를 따라 낮아진다. 옆은 열려 있고 가는 기둥이 받친다"""
    x0,x1,y0,y1,sd=h; z=lambda y:ZR+1.5+1.85*(y-y0)/(y1-y0); k=K.Kit(); xa,xb,ya,yb=x0-.28,x1+.28,y0-.3,y1+.9; n=46; tl=(z(yb)-z(ya))/(yb-ya); s=lambda y,o=0.:z(ya)+tl*(y-ya)+o
    k.add([(xa,ya,s(ya)),(xb,ya,s(ya)),(xb,yb,s(yb)),(xa,yb,s(yb)),(xa,ya,s(ya,-.2)),(xb,ya,s(ya,-.2)),(xb,yb,s(yb,-.2)),(xa,yb,s(yb,-.2))],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'dk_can')
    for i in range(n+1): y=ya+(yb-ya)*i/n; k.add([(xa+.04,y-.02,s(y,0.)),(xb-.04,y-.02,s(y,0.)),(xb-.04,y+.02,s(y,0.)),(xa+.04,y+.02,s(y,0.)),(xa+.04,y-.012,s(y,.045)),(xb-.04,y-.012,s(y,.045)),(xb-.04,y+.012,s(y,.045)),(xa+.04,y+.012,s(y,.045))],[(4,5,6,7),(0,1,5,4),(2,3,7,6),(1,2,6,5),(3,0,4,7)],'dk_can')
    for x in(xa,xb-.09): k.add([(x,ya,s(ya,-.24)),(x+.09,ya,s(ya,-.24)),(x+.09,yb,s(yb,-.24)),(x,yb,s(yb,-.24)),(x,ya,s(ya,.10)),(x+.09,ya,s(ya,.10)),(x+.09,yb,s(yb,.10)),(x,yb,s(yb,.10))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'k_alu2')
    for x in(x0+.02,x1-.02):
        for i in range(7): y=y0+.25+(y1-y0+.2)*i/6; k.cb(x-.06,x+.06,y-.06,y+.06,ZR,s(y,-.18),'k_alu2',.006); k.b(x0,x1,y-.05,y+.05,s(y,-.34),s(y,-.2),'k_alu2') if x<x1-1 else None
    [k.b((x0+x1)/2-.04,(x0+x1)/2+.04,y-.6,y+.6,s(y,-.27),s(y,-.22),'k_lampc') for y in np.linspace(y0+3,y1-1.5,6)]
    put(k.mesh('dk_can',origin=''),k='roof',f=1,lg='int')
    for (a,b) in(((x1+.12,y0-.12),(x1+.12,y1)),((x0-.12,y1),(x0-.12,y0-.12)),((x0-.12,y0-.12),(x1+.12,y0-.12))): wall(a,b,ZR-.4,ZR+.85,t=.2,f=1)
def boxes():
    """모서리의 계단실(돌 벽, 유리문)과 흰 지붕의 승강기·환기 상자"""
    def hut(x0,x1,y0,y1,h,door):
        z=ZR; P=[(x0,y0),(x0,y1),(x1,y1),(x1,y0)]; o=[[],[],[],[]]; L_=[y1-y0,x1-x0,y1-y0,x1-x0]
        if door is not None: c=L_[door]/2; o[door]=[(c-1.,c+1.,z+.02,z+2.3)]
        [wall(P[i],P[(i+1)%4],z-.05,z+h,o[i],t=.2,f=1,cap=False) for i in range(4)]; k=K.Kit(); k.cb(x0-.12,x1+.12,y0-.12,y1+.12,z+h,z+h+.12,'dk_cap',.01); k.cb(x0+.1,x1-.1,y0+.1,y1-.1,z+h+.11,z+h+.15,'dk_conc',.01)
        if door is not None:
            a,b=np.array(P[door],float),np.array(P[(door+1)%4],float); d=(b-a)/np.linalg.norm(b-a); nn=np.array([-d[1],d[0]]); m=(a+b)/2-nn*.12; k.at(Matrix.Translation((*m,0))@Matrix.Rotation(math.atan2(d[1],d[0]),4,'Z')); k.pane(-.97,.97,z+.06,z+2.27,0,'k_glassd'); k.back(-.97,.97,z+.06,z+2.27,-.03,'k_glassd'); k.ring(-1.,1.,z+.02,z+2.3,.05,-.04,.03,'k_frame'); k.cb(-.025,.025,-.04,.03,z+.05,z+2.27,'k_frame'); [k.cb(q-.012,q+.012,.05,.07,z+.8,z+1.6,'k_sus',.003) for q in(-.1,.1)]; k.at()
        put(k.mesh('dk_hut',origin=''),k='roof',f=1)
    hut(4.4,10.2,53.5,57.1,2.75,3); hut(83.,88.8,53.9,57.1,2.75,3)
    def can(x0,x1,y0,y1,h):
        def f(k):
            a,b=x1-x0,y1-y0; k.cb(.12,a-.12,.12,b-.12,0,h-.3,'dk_louv',.01); [k.cb(.08,a-.08,.08,b-.08,q,q+.03,'k_galv',.004) for q in np.arange(.5,h-.4,.11)]; [k.cb(x-.05,x+.05,y-.05,y+.05,0,h-.1,'k_alu2',.004) for x in(.1,a-.1) for y in(.1,b-.1)]; k.cb(-.25,a+.25,-.25,b+.25,h-.16,h,'dk_can',.02); k.cb(.0,a,.0,b,0,.35,'dk_stone',.01)
        put(me('can',round(x1-x0,2),round(y1-y0,2),h,fn=f),x0,y0,ZR,0,'roof',1)
    can(.8,4.9,1.0,3.5,2.35); can(91.9,96.0,1.2,3.7,2.35); can(.45,3.2,53.6,55.7,2.2); can(91.6,95.2,53.6,55.8,2.2)
# ================================================================ 북서쪽: 풀 심은 지붕의 가게 세 칸
def shops(hz):
    X0=-5.6; B=[(2.7,12.6),(17.6,36.4),(45.9,57.45)]; zt=ZR+.42; rs=np.random.RandomState(3); SH=[L.plant('azalea',v,.55,.62) for v in range(3)]; HG=[L.plant('hedge',v,1.2,.55,.55) for v in range(3)]
    for i,(a,b) in enumerate(B):
        g=min(hz(X0-.3,y) for y in(a,b)); hi=max(hz(X0-.3,y) for y in(a,b)); see=g<ZR-2.2; op=[]
        if see:                                                                         # 길보다 높이 선 칸: 가게 유리와 차양
            n=3; wd=(b-a-1.2)/n; op=[(.6+wd*j+.15,.6+wd*(j+1)-.15,ZF+.05-(1.1 if g<ZF-.8 else 0),ZF+2.55) for j in range(n)]; op=[(c,d,max(z0,max(hz(X0-.5,a+q) for q in(c,(c+d)/2,d))+.07),z1) for c,d,z0,z1 in op]; op=[q for q in op if q[3]-q[2]>1.5]      # 유리 밑은 길보다 위에서 시작한다
        wall((X0,a),(X0,b),-.6,zt,op); wall((X0,b),(0,b),-.6,zt); wall((0,a),(X0,a),-.6,zt)
        k=K.Kit(); k.b(X0+.2,0,a+.2,b-.2,ZR-.25,ZR+.02,'dk_conc'); k.quad([(X0+.25,a+.25,ZR+.22),(-.02,a+.25,ZR+.22),(-.02,b-.25,ZR+.22),(X0+.25,b-.25,ZR+.22)],'l_soil')
        for c,d,z0,z1 in op:
            y0,y1=a+c,a+d; m=max(2,round((y1-y0)/1.3)); k.at(Matrix.Translation((X0,0,0))@Matrix.Rotation(math.pi/2,4,'Z'))
            k.pane(y0+.03,y1-.03,z0+.6,z1-.03,-.14,'k_glass'); k.b(y0+.03,y1-.03,-.17,-.13,z0+.02,z0+.62,'dk_teal'); k.ring(y0,y1,z0,z1,.06,-.2,-.08,'k_frame'); [k.cb(y0+(y1-y0)*q/m-.025,y0+(y1-y0)*q/m+.025,-.18,-.09,z0+.05,z1-.05,'k_frame') for q in range(1,m)]
            k.add([(y0+.2,.03,z1+.12),(y1-.2,.03,z1+.12),(y1-.2,1.0,z1-.35),(y0+.2,1.0,z1-.35),(y0+.2,1.0,z1-.55),(y1-.2,1.0,z1-.55)],[(0,3,2,1),(1,2,3,0),(3,4,5,2),(2,5,4,3)],'dk_awn') if (y0-a)<(b-a)*.6 else None; k.cb(y0+.3,y1-.3,.04,.12,z1+.45,z1+.85,'k_white',.01); k.at()
            k.b(X0+2.8,X0+2.85,y0-.3,y1+.3,z0,z1+.2,'k_white'); k.b(X0+.5,X0+2.6,y0+.4,y1-.4,z1-.02,z1+.02,'k_lampc')
        put(k.mesh('dk_shop',origin=''),k='bay',lg='city' if see else None)
        rail((X0+.13,a),(X0+.13,b),zt+.05,h=.68,n=3); rail((X0,b-.13),(0,b-.13),zt+.05,h=.68,n=3); rail((X0,a+.13),(0,a+.13),zt+.05,h=.68,n=3)
        for x in np.arange(X0+.65,-.2,.66):                                                # 관목 지붕: 거의 덮고 군데군데 흙이 보인다
            for y in np.arange(a+.6,b-.4,.66):
                if rs.rand()<.90: put(SH[rs.randint(3)],x+rs.uniform(-.14,.14),y+rs.uniform(-.14,.14),ZR+.17,rs.rand()*6.28,'tree',1,sc=rs.uniform(.8,1.12))
    # 북쪽 모서리: 보도와 가게 벽 사이의 틈, 갓돌과 보도 끝 사이를 돌로 메운다
    k=K.Kit(); ys=np.linspace(46.,57.62,12); e=lambda y:hz(-6.25,min(y,57.4))
    for y0,y1 in zip(ys,ys[1:]): k.quad([(-6.25,y0+.003,e(y0)+.004),(X0+.03,y0+.003,e(y0)+.02),(X0+.03,y1-.003,e(y1)+.02),(-6.25,y1-.003,e(y1)+.004)],'dk_cap'); k.quad([(-7.6,y0,hz(-7.6,min(y0,57.4))-.03),(-6.25,y0,e(y0)+.003),(-6.25,y1,e(y1)+.003),(-7.6,y1,hz(-7.6,min(y1,57.4))-.03)],'dk_cap')
    k.quad([(-11.9,57.2,.07),(X0+.03,57.2,.07),(X0+.03,58.02,.115),(-11.9,58.10,.115)],'dk_cap'); put(k.mesh('dk_step',origin=''),k='land')
    # 남동쪽 길 어귀: 진입로와 잇는 아스팔트, 건널목
    k=K.Kit(); k.quad([(100.9,56.6,hz(103.8,56.6)+.004),(106.7,56.6,hz(103.8,56.6)+.004),(107.1,57.95,.008),(100.5,57.95,.008)],'l_asph'); k.quad([(100.0,56.7,.003),(107.7,56.7,.003),(107.7,57.6,.004),(100.0,57.6,.004)],'l_asph')
    for x in np.arange(101.35,106.3,.9):
        q=[54.1,54.8,55.5,56.2,56.6]; [k.quad([(x,a,hz(x+.2,a)+.02),(x+.45,a,hz(x+.2,a)+.02),(x+.45,b,hz(x+.2,b)+.02),(x,b,hz(x+.2,b)+.02)],'dk_mark') for a,b in zip(q,q[1:])]
    put(k.mesh('dk_mouth',origin=''),k='land')
    # 칸 사이: 길에서 옥상으로 드나드는 돌바닥과 계단. 길이 더 높은 남쪽은 돌 옹벽
    k=K.Kit()
    k.b(X0+.4,.1,12.6,17.6,ZR-.3,ZR-.02,'dk_conc'); k.quad([(X0+.4,12.6,ZR-.015),(.1,12.6,ZR-.015),(.1,17.6,ZR-.015),(X0+.4,17.6,ZR-.015)],'dk_edge'); k.b(X0+.1,.1,41.2,45.9,ZR-.3,ZR-.02,'dk_conc'); k.quad([(X0+.2,41.2,ZR-.015),(.1,41.2,ZR-.015),(.1,45.9,ZR-.015),(X0+.2,45.9,ZR-.015)],'dk_edge')
    ya,yb=36.6,41.; g=min(hz(-6.6,ya+.8),hz(-6.6,yb-.4)); n=max(1,round((ZR-g)/.16)); x0=-6.35; xt=x0+n*.31                    # 길에서 오르는 계단과 참
    for i in range(n): k.cb(x0+.31*i,min(xt,0)+.3 if i==n-1 else x0+.31*(i+1)+.03,ya+.2,yb-.2,g-.8,g+(ZR-g)*(i+1)/n-(.02 if i==n-1 else 0),'dk_cap',.008); i<n-1 and k.b(x0+.31*i+.01,x0+.31*i+.05,ya+.25,yb-.25,g+(ZR-g)*(i+1)/n,g+(ZR-g)*(i+1)/n+.004,'k_dark')
    xt<.1 and k.b(xt,.1,ya+.2,yb-.2,ZR-.3,ZR-.02,'dk_cap'); put(k.mesh('dk_gap',origin=''),k='slab',f=1)
    wall((X0,41.),(X0,45.9),-.6,zt); rail((X0+.13,41.),(X0+.13,45.9),zt+.05,h=.68,n=3); wall((0,41.),(X0-.6,41.),-.6,zt); wall((X0-.6,36.6),(0,36.6),-.6,zt)
    for y in(37.3,40.3): rail((x0+.2,y),(xt,y),g+.12,ZR,.92,3)
    ys=np.arange(2.6,36.5,1.8); xw=X0-.42
    for y0,y1 in zip(ys,ys[1:]):
        t=max(hz(xw-.35,y0),hz(xw-.35,y1))+.18
        if t>ZR+.2: wall((xw+.25,y1),(xw+.25,y0),ZR-.8,t); rail((xw,y0),(xw,y1),t+.05,h=.8,n=3)
    k=K.Kit(); k.b(xw+.0,X0+.02,2.6,36.4,ZR-.4,ZR+.30,'dk_cap'); put(k.mesh('dk_fill',origin=''),k='land')
# ================================================================ 차
def cars():
    import life; r=random.Random(21); kinds=['ksedan']*6+['ksuv']*6+['kev']*3+['kmini']*2; cols=['white']*7+['pearl']*3+['black']*4+['dark']*3+['gray']*3+['silver']*3+['navy']*1+['blue','red','mint']; n=0
    def one(x,y,z,a,k_=None):
        nonlocal n; b=a+(math.pi if r.random()<.35 else 0)+r.uniform(-.02,.02); c=life.Car(k_ or r.choice(kinds),r.randrange(3),r.choice(cols),F@Matrix.Translation((x+r.uniform(-.09,.09),y+r.uniform(-.09,.09),z))@Matrix.Rotation(b,4,'Z'),.5,dirt=r.uniform(0,.25),lg='parked'); n+=1
        for o in c.o: o['b']='deck'
    for x,y,a,q in STALL:
        if q=='c': p=.58 if y>30 else .30 if y>20 else .18                       # 건물에 가까운 북동쪽부터 찬다
        else: p={'n':.72,'s':.24,'w':.5,'e':.5}[q]
        if r.random()<p: one(x,y,ZR+.012,a)
    m=n
    for x in np.arange(1.2,W_-3.4,2.5):
        c=x+1.25
        if not 33.5<c<46 and r.random()<.72: one(c,D_-3.1,ZF+.01,math.pi/2)
        if not 33.5<c<46 and r.random()<.55: one(c,D_-14.7,ZF+.01,-math.pi/2)
        if r.random()<.45: one(c,D_-19.9,ZF+.01,math.pi/2)
    print('  차: 옥상',m,'/',len(STALL),'칸, 1층',n-m,flush=True)
def build():
    import time; t=time.time(); mats(); hz=clear(); c=bpy.data.collections.get('T_deck') or bpy.data.collections.new('T_deck'); K.CO['deck']=c; sc=bpy.context.scene.collection.children
    if c.name in sc: sc.unlink(c)
    for f in(lambda:bank(hz),lambda:shell(hz),frame,deck,lambda:shops(hz),cars): f()
    sc.link(c); O_=list(c.objects); print('주차 건물: 물체',len(O_),'면',sum({o.data.name:len(o.data.polygons) for o in O_ if o.type=='MESH'}.values()),round(time.time()-t,1),'초',flush=True)
