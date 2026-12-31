"""외벽 공용 부품 키트 (B, C, D, A동 공용)
===============================================================================
[단지 외벽 문법] 사진을 층고 4.0 m 로 환산해 읽은 값. 아래 기본값이 모두 이 치수다
  창 면(louver) 한 주기 3.2 m = 창 1.65(두 쪽) + 패널 1.55. 창 가로선 높이 .40/.86(열리는 창)/1.36/2.98/3.96
                층마다 앞으로 .30 나온 짙은 회색 가로 띠(높이 .42), 창 좌우와 가운데에 깊이 .24 의 세로 핀
  유리 상자(cw)  1.2 m 모듈, 밝은 은색 세로·가로 덮개, 여러 층을 .5 폭 금속 테두리로 묶어 .9 앞으로 나옴
  촘촘한 핀(fins) 1.07 m 마다 깊이 .30 의 세로 핀, 뒤는 전면 유리 (B동 3~5층)
  평평한 유리(flush) 색 상자가 붙는 끝면. 세로는 실리콘 줄눈만, 가로 덮개만 보이고 폭 .27 흰 세로판이 층마다 엇갈림
  끝벽(panel)    은회색 금속 패널 3단 + 층마다 가로 턱(ledge) 또는 납작한 회색 띠(flat) 또는 홈(groove)
[쓰는 법]
  import facade as K; K.mats()                       # 재질. build() 맨 앞에서 한 번
  EE=K.edges(X.footprints()['B'],'B')                 # 외곽선의 변 목록(Edge). 반시계 방향, s=변의 시작에서 잰 거리(밖에서 보면 오른쪽으로 늘어남)
  K.edge_run(EE[2],f,'louver')                        # 한 변, 한 층을 규칙대로. s0,s1 로 구간을 자른다(아래 예시)
  K.edge_run(E,f,'cw',s0=8,s1=20,y=.9,rooms=True)      # y=앞으로 나온 거리
  K.edge_run(E,f,'louver',clear=(0,18))               # 내부 장면이 들어가는 구간: 맑은 유리, 방 없음 (True 면 변 전체)
  K.terrace(E,s0,s1,f0,nf) K.color_box(E,s0,s1,z0,z1,d,'k_blue',f) K.frame(E,s0,s1,z0,z1,f) K.parapet(E,z,f) ...
  세로 좌표 z 는 월드 높이, f 는 0부터 센 층(바닥 f*4.0)
[부품 규칙] put(메시, 행렬, b,f,k,u) 하나로 놓는다. 메시는 cached(키, 함수) 로 한 번만 만든다. 원점은 붙는 면 중심으로 자동으로 옮겨진다
  로컬 축: +x 벽 방향(밖에서 보면 왼쪽), +y 바깥, +z 위. 만들 때는 z=0 을 그 층 바닥 높이로 두고 그린다
  E.mx(s,z,y) 가 변 위의 한 점의 행렬. E.u(s) 가 둘레를 도는 순서(0..1). E.sub(s0,s1,y) 는 앞뒤로 옮긴 평행한 변
[방과 불빛] edge_run 이 방(약 6.4 m 마다 하나, 12종 x 3변형)과 불 켜짐을 알아서 정한다. 같은 방 앞의 창은 같은 불빛 값을 받아 블라인드가 함께 빛난다
  lit=(밝기 0~1.4, 색온도 0 따뜻함~1 차가움). 직접 정하려면 edge_run(...,lit=(1,.6)), 층 전체를 끄려면 lit=(0,.5)
  모퉁이: 앞 변의 마지막 방이 모퉁이를 차지하고 다음 변의 방은 6.2 m 뒤에서 시작한다. 방이 없는 끝벽 옆이면 E.c0=False
[직접 만들 때] k=K.Kit(); k.b(x0,x1,y0,y1,z0,z1,재질); k.cb(...,ch=.004) 모서리 깎은 상자; k.ext([(y,z)..],x0,x1,재질) 단면 돌출;
  k.cas(x0,x1,z0,z1,y,재질) 접힌 금속판 한 장; k.pane(x0,x1,z0,z1,y,'k_glass') 유리 한 장; lib.MB 의 cyl, rod, lathe, prism 도 그대로 된다
  me=K.cached(('내부품',w),lambda k:...); K.put(me,E.mx(s,z),b,f,'panel',E.u(s))
[함수 목록]  (→M 은 메시를 돌려줌, 나머지는 바로 놓음)
  glazing(w,cols,rows,...)→M  창·커튼월의 바탕.  window(w,var)→M  curtain(w,n,var)→M  finwall(w,n,var)→M  flush(w,n,strips,var)→M
  hlines(w,n,var)→M  가로 덮개만 촘촘한 유리.  slot(w,h)→(M,M)  석재벽의 깊은 세로 띠창(유리, 옆면 두 메시를 같은 행렬에 놓는다)
  panels(w,cols,zs,mat)→M  금속 패널 판.  band(L,h,d,mat,t0,t1)→M  가로 띠(끝 모따기).  fin(h,d,t)→M  세로 핀 하나.  corner(E,f)  모서리 기둥
  ledge(E,f,kind) 끝벽 가로 턱.  soffit(w,d,mat,lamps)→M  처마 밑판.  put_soffit(E,s0,s1,y0,y1,z,f)
  terrace, color_box, frame, column(w,h)→M  round_col(r,h)→M  railing(L)→M  door(w)→M  canopy(E,s,w,d,z)
  slab(P,z,b,f)  core(P,b,f)  parapet(E,z,f)  roof(P,z,b,f)  cooling()→M  screen(E,z,H)  pv(mx,nx,ny,b,f)  mast()→M  vent()→M  walkway(E,...)
  room(kind,w,var)→M  방 모형.  ROOMS 에 종류 이름
  rooms(E,f,s0,s1,...) 구간 뒤에 방과 기둥을 채우고 불빛 목록을 돌려줌.  pcol()→M 방 칸막이 자리 기둥.  put_run(E,f,z,s0,s1,fn,k) 긴 띠를 나눠 놓기(끝은 연귀)
  flatband(L)→M 납작한 띠.  furniture()→[M] 화분대·긴 의자·탁자.  floor_tiles(w,d)→M 바닥 타일.  inset(P,m) 외곽선 줄이기.  _side(E,s,y0,y1,right) 변에 직각인 옆면 Edge
[예시: 12층 동의 뼈대]
  def build(open_floors=()):
      K.mats(); P=X.footprints()['B']; EE=K.edges(P,'B')
      for f in range(12):
          K.slab(P,f*4.,'B',f); K.core(P,'B',f)
          for i,E in enumerate(EE):
              if E.L<5: K.edge_run(E,f,'panel'); continue
              K.edge_run(E,f,'fins' if 2<=f<=4 else 'louver',clear=(0,18) if f in open_floors else None)
      for E in EE: K.parapet(E,48.,12)
      K.roof(P,48.,'B',12)
[예시: 테라스, 유리 상자, 색 상자가 있는 면] 겹치는 자리는 edge_run 을 구간으로 나눠 비워 둔다. 구간 길이를 3.2 m 의 배수로 잡으면 층마다 창이 맞는다
      E=EE[11]; per=3.2
      for f in range(12):
          cuts=[(0,per*20)] if f not in(5,6) else [(0,per*8),(per*11,per*20)]        # 5,6 층은 8~11 칸이 테라스
          for a,b in cuts: K.edge_run(E,f,'louver',a,b)
          K.edge_run(E,f,'flush',per*20+.5,E.L,top=4. if f==11 else None,base=0. if f==0 else None)   # 끝쪽 평평한 유리
          K.put(K.panels(.5,1,[0,1.36,2.98,4.],'k_alu2',y=.1),E.mx(per*20+.25,f*4.),'B',f,'panel',E.u(per*20))   # 사이의 세로 테
      K.terrace(E,per*8,per*11,5,2); K.color_box(E,E.L-8,E.L+.7,40.3,47.,1.4,'k_blue',10)
      for f in(2,3): K.edge_run(E,f,'cw',a+.5,b-.5,y=.9)                              # 앞으로 .9 나온 유리 상자(그 자리의 louver 는 뺀다)
      K.frame(E,a,b,2*4.-.45,4*4.+.05,2,.5,1.05,'k_alu2',back=0.); K.put_soffit(E,a,b,0.,1.05,2*4.-.45,2,'k_alu2',0)
      석재벽의 세로 띠창(A동): 벽은 edge_run(E,f,'stone',..) 을 창 사이로 나눠 깔고, for me,k in zip(K.slot(.55,7.),('bay','panel')): K.put(me,E.mx(s,z),'A',f,k,E.u(s),lit=(1,.5))
[알아 둘 것]
  재질 이름: k_alu 은회색 패널, k_alu2 밝은 테두리, k_warm 테라스 테두리, k_band 층간 띠, k_fin 핀, k_mull 밝은 덮개, k_frame 짙은 창틀, k_glass 반사 유리, k_glassd 더 짙은 유리, k_clear 맑은 유리,
    k_span 스팬드럴, k_blue k_green k_copper 색 상자, k_stone 석재, k_gran 화강석, k_conc 콘크리트, k_pave 바닥 블록, k_steel 도장 철골, k_galv 아연도금, k_sus 스테인리스, k_sof 처마 패널, k_deck 데크,
    k_sedum 옥상 초화, k_roof 방수 바닥, k_pv 태양광, k_lamp k_lampc 등(놓을 때 lg='city'), k_seal 줄눈, k_dark 빈 속. 새 색은 metal('k_이름','#색',거칠기,금속성) 로 만든다
  판과 유리의 색·기울기 차이는 물체마다 다른 난수(Object Info Random)와 판마다 다른 난수(Random Per Island)로 재질이 알아서 만든다. 물체를 따로 물들일 필요가 없다
  모디파이어를 붙이지 않는다(메시 공유가 깨진다). 모서리는 cb, cas 가 이미 깎는다. 색 상자를 모서리 밖으로 .7 쯤 내밀면 사진처럼 옆에서도 보인다
  방의 빛은 미리 계산해 BAKE 폴더에 저장한다(모든 기본 조합이 이미 있어 바로 읽힌다). 방은 광원으로 뽑히지 않아 밤에도 잡음이 없다. 밖을 실제로 비추는 것은 처마등(k_lamp)뿐이다
  열린 층의 끝면은 clear=True, 양쪽 긴 변은 끝면에서 18 m 를 clear=(0,18) 또는 (E.L-18,E.L) 로. 그 층은 core 를 놓지 않는다. 창틀은 벽선에서 안쪽으로 .27 까지만 들어간다
  규모: B동 외곽선에 12층을 규칙대로 깔면 물체 약 3,600개, 서로 다른 메시 약 250개, 면 약 11만, 만드는 데 5초
견본: bldtest.py facade "카메라..." (이 파일의 build() 가 폭 30 m, 5개 층 견본 벽을 만든다)
===============================================================================
"""
from lib import *
from mathutils.bvhtree import BVHTree
import os
FH=4.0; BAKE='/srv/render/ext2/roombake'
# ---------------------------------------------------------------- 메시 빌더
class Kit(MB):
    def __init__(s): super().__init__(); s.fr=None; s.uvd={}
    def mi(s,m): return super().mi(M[m] if isinstance(m,str) else m)
    def add(s,vs,fs,m):
        n=len(s.v); s.v+=[tuple(s.fr@Vector(v)) for v in vs] if s.fr else [tuple(v) for v in vs]; s.f+=[tuple(i+n for i in f) for f in fs]; s.m+=[s.mi(m)]*len(fs)
    def at(s,mx=None): s.fr=mx; return s
    def quad(s,p,m,uv=None):
        if uv: s.uvd[len(s.f)]=uv
        s.add(p,[(0,1,2,3)],m)
    def pane(s,x0,x1,z0,z1,y,m): s.quad([(x1,y,z0),(x0,y,z0),(x0,y,z1),(x1,y,z1)],m,[(1,0),(0,0),(0,1),(1,1)])
    def back(s,x0,x1,z0,z1,y,m): s.quad([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m,[(0,0),(1,0),(1,1),(0,1)])
    def cb(s,x0,x1,y0,y1,z0,z1,m,ch=.004):
        """모서리를 깎은 상자"""
        A=((x0,x1),(y0,y1),(z0,z1)); I={}; vs=[]
        for c in range(8):
            q=[(c>>i)&1 for i in range(3)]
            for a in range(3):
                p=[A[i][q[i]] if i==a else A[i][q[i]]+(ch if q[i]==0 else -ch) for i in range(3)]; I[c,a]=len(vs); vs.append(p)
        fs=[]; C=Vector(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))
        def fa(ix):
            a,b,c=[Vector(vs[i]) for i in ix[:3]]; n=(b-a).cross(c-b); fs.append(tuple(ix) if n.dot(sum((Vector(vs[i]) for i in ix),Vector())/len(ix)-C)>0 else tuple(ix[::-1]))
        for a in range(3):
            b,c=(a+1)%3,(a+2)%3
            for v in(0,1): fa([I[(v<<a)|(i<<b)|(j<<c),a] for i,j in((0,0),(1,0),(1,1),(0,1))])
            for i in(0,1):
                for j in(0,1): e=(i<<b)|(j<<c); fa([I[e,b],I[e|(1<<a),b],I[e|(1<<a),c],I[e,c]])
        for c in range(8): fa([I[c,0],I[c,1],I[c,2]])
        s.add(vs,fs,m)
    def cas(s,x0,x1,z0,z1,y,m,th=.035,ch=.004):
        """접힌 금속판 한 장: 앞면, 깎인 가장자리, 뒤로 접힌 옆면"""
        R=lambda e,yy:[(x1-e,yy,z0+e),(x0+e,yy,z0+e),(x0+e,yy,z1-e),(x1-e,yy,z1-e)]
        s.add(R(ch,y)+R(0,y-ch)+R(0,y-th),[(0,1,2,3)]+[(i+4*k+4,(i+1)%4+4*k+4,(i+1)%4+4*k,i+4*k) for k in(0,1) for i in range(4)],m)
    def ext(s,pr,x0,x1,m,t0=0.,t1=0.,cap=True):
        """(y,z) 단면(반시계)을 x 로 돌출. t0,t1: 끝을 비스듬히 자르는 기울기(모서리 연귀)"""
        n=len(pr); vs=[(x0-y*t0,y,z) for y,z in pr]+[(x1+y*t1,y,z) for y,z in pr]
        s.add(vs,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+([tuple(range(n-1,-1,-1)),tuple(range(n,2*n))] if cap else []),m)
    def ring(s,x0,x1,z0,z1,w,y0,y1,m,ch=.003):
        """사각 틀(안쪽으로 폭 w)"""
        s.cb(x0,x0+w,y0,y1,z0,z1,m,ch); s.cb(x1-w,x1,y0,y1,z0,z1,m,ch); s.cb(x0+w,x1-w,y0,y1-.001,z0,z0+w,m,ch); s.cb(x0+w,x1-w,y0,y1-.001,z1-w,z1,m,ch)
    def mesh(s,name,smooth=False,origin='z'):
        me=bpy.data.meshes.new(name); V=np.array(s.v,'f4').reshape(-1,3); lo,hi=V.min(0),V.max(0); oc=np.zeros(3)
        if 'z' in origin: oc[2]=(lo[2]+hi[2])/2
        if 'c' in origin: oc[:2]=(lo[:2]+hi[:2])/2
        me.from_pydata((V-oc).tolist(),[],s.f)
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index',s.m)
        if s.uvd:
            L=np.zeros((len(me.loops),2),'f4')
            for i,u in s.uvd.items(): a=me.polygons[i].loop_start; L[a:a+len(u)]=u
            me.uv_layers.new(name='UVMap').data.foreach_set('uv',L.ravel())
        if smooth: me.polygons.foreach_set('use_smooth',[True]*len(s.f)); me.set_sharp_from_angle(angle=math.radians(38))
        me.update(); OC[me.name]=Vector(oc); return me
OC={}; CA={}; CO={}; ID=[0]
def cached(key,fn,smooth=False,origin='z'):
    """같은 치수·변형의 메시는 한 번만 만든다. key 는 (이름, 치수..) 튜플"""
    if key not in CA or CA[key].name not in bpy.data.meshes: k=Kit(); fn(k); CA[key]=k.mesh('k_'+'_'.join(str(q) for q in key)[:50],smooth,origin)
    return CA[key]
def put(me,mx,b='B',f=0,k='bay',u=0.,lit=None,lg=None):
    """메시를 놓고 조립 정보를 적는다. lit=(밝기,색온도): 방·블라인드의 불빛"""
    c=CO.get(b)
    if c is None or c.name not in bpy.data.collections:
        c=bpy.data.collections.get('T_'+b) or bpy.data.collections.new('T_'+b); CO[b]=c
        if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
    ID[0]+=1; o=bpy.data.objects.new(f'{b}{f:02d}_{k}_{ID[0]}',me); q=OC.get(me.name); o.matrix_world=mx@Matrix.Translation(q) if q is not None else mx
    o['b']=b; o['f']=int(f); o['k']=k; o['u']=float(min(max(u,0),1)); o.color=(lit[0],lit[1],0,1) if lit else (0,.5,0,1)
    if lg or lit: o['lg']=lg or 'city'
    c.objects.link(o); return o
class Edge:
    """외곽선의 한 변. s=시작점부터 거리, 바깥=진행 방향의 오른쪽(반시계 외곽선)"""
    def __init__(s,p0,p1,b='B',u0=0.,u1=1.,t0=0.,t1=0.,i=0):
        s.p0=np.array(p0[:2],float); s.p1=np.array(p1[:2],float); v=s.p1-s.p0; s.L=float(np.linalg.norm(v)); s.d=v/s.L; s.n=np.array([s.d[1],-s.d[0]]); s.b=b; s.u0,s.u1,s.t0,s.t1,s.i=u0,u1,t0,t1,i
        s.c0=t0>.3; s.c1=t1>.3                               # 볼록한 모퉁이(앞 변의 방이 차지함 / 내 마지막 방이 차지함)
        s.R=Matrix(((-s.d[0],s.n[0],0,0),(-s.d[1],s.n[1],0,0),(0,0,1,0),(0,0,0,1)))
    def p(s,a,y=0.): return s.p0+s.d*a+s.n*y
    def mx(s,a,z=0.,y=0.,sx=1.): q=s.p(a,y); m=Matrix.Translation((q[0],q[1],z))@s.R; return m@Matrix.Diagonal((sx,1,1,1)) if abs(sx-1)>1e-6 else m
    def u(s,a): return s.u0+(s.u1-s.u0)*a/s.L
    def sub(s,a=0.,b=None,y=0.): b=s.L if b is None else b; e=Edge(s.p(a,y),s.p(b,y),s.b,s.u(a),s.u(b),s.t0 if a<.01 else 0,s.t1 if b>s.L-.01 else 0,s.i); return e
def edges(P,b='B'):
    P=[np.array(p[:2],float) for p in P]; n=len(P)
    if sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n))<0: P=P[::-1]
    D=[P[(i+1)%n]-P[i] for i in range(n)]; L=[float(np.linalg.norm(d)) for d in D]; S=np.concatenate([[0],np.cumsum(L)])/sum(L)
    def tn(i): a,c=D[(i-1)%n]/L[(i-1)%n],D[i]/L[i]; t=math.atan2(a[0]*c[1]-a[1]*c[0],float(a@c)); return max(-1.5,min(1.5,math.tan(t/2)))
    return [Edge(P[i],P[(i+1)%n],b,S[i],S[i+1],tn(i),tn((i+1)%n),i) for i in range(n)]
# ---------------------------------------------------------------- 재질
def _hash(N): return N.n('ShaderNodeSeparateColor',i0=N.n('ShaderNodeTexWhiteNoise',Vector=N.n('ShaderNodeCombineXYZ',i0=N.math('MULTIPLY',N.n('ShaderNodeObjectInfo').outputs['Random'],91.7),i1=N.math('MULTIPLY',N.n('ShaderNodeNewGeometry').outputs['Random Per Island'],57.3)).outputs[0]).outputs[1]).outputs
def _vm(N,op,a,b=None,sc=None):
    x=N.n('ShaderNodeVectorMath',{'operation':op},i0=a)
    if b is not None: (N.t.links.new(b,x.inputs[1]) if isinstance(b,bpy.types.NodeSocket) else setattr(x.inputs[1],'default_value',b))
    if sc is not None: (N.t.links.new(sc,x.inputs['Scale']) if isinstance(sc,bpy.types.NodeSocket) else setattr(x.inputs['Scale'],'default_value',sc))
    return x.outputs[0]
def _nor(N,h,tilt,wave,scale=1.1,bow=0.):
    """판마다 조금 기운 법선 + 판의 잔잔한 휨(반사가 조각나고 일렁이게)"""
    g=N.n('ShaderNodeNewGeometry'); n=g.outputs['Normal']; c=N.n('ShaderNodeCombineXYZ',i0=N.math('SUBTRACT',h[0],.5),i1=N.math('SUBTRACT',h[1],.5),i2=N.math('SUBTRACT',h[2],.5)).outputs[0]; v=_vm(N,'ADD',n,_vm(N,'SCALE',c,sc=2*tilt))
    if wave: w=N.n('ShaderNodeTexNoise',Vector=_vm(N,'ADD',g.outputs['Position'],_vm(N,'SCALE',c,sc=60.)),Scale=scale,Detail=1.).outputs[1]; v=_vm(N,'ADD',v,_vm(N,'SCALE',_vm(N,'SUBTRACT',w,(.5,.5,.5)),sc=2*wave))
    if bow:
        t=_vm(N,'CROSS_PRODUCT',n,(0,0,1)); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); k=N.math('MULTIPLY',N.math('SUBTRACT',h[2],.25),2*bow)
        v=_vm(N,'ADD',v,_vm(N,'SCALE',t,sc=N.math('MULTIPLY',N.math('SUBTRACT',q.outputs[0],.5),k))); v=_vm(N,'ADD',v,_vm(N,'SCALE',N.n('ShaderNodeCombineXYZ',i2=1.).outputs[0],sc=N.math('MULTIPLY',N.math('SUBTRACT',q.outputs[1],.5),k)))
    return _vm(N,'NORMALIZE',v)
def metal(name,col,rough=.34,met=.5,jit=.03,tilt=.006,wave=.004,streak=.05,spec=.5):
    """도장 금속판: 판마다 색 ±jit, 반사 방향 ±tilt, 세로로 흐른 물때 streak"""
    if name in M: return M[name]
    m=mat(name,col,rough,met,spec=spec); N,p=nt(m); h=_hash(N); o=N.n('ShaderNodeVectorTransform',{'vector_type':'VECTOR','convert_from':'OBJECT','convert_to':'WORLD'},Vector=N.n('ShaderNodeTexCoord').outputs['Object']).outputs[0]
    v=N.n('ShaderNodeVectorMath',{'operation':'MULTIPLY'},i0=o); v.inputs[1].default_value=(9.,9.,.35); c=N.n('ShaderNodeCombineXYZ',i0=N.math('MULTIPLY',h[0],90.),i1=N.math('MULTIPLY',h[1],90.),i2=N.math('MULTIPLY',h[2],40.)).outputs[0]
    s=N.math('MULTIPLY',N.math('MAXIMUM',N.math('SUBTRACT',N.noise(_vm(N,'ADD',v.outputs[0],c),1.,3.,.6),.47),0),4.5)
    k=N.math('MULTIPLY',N.math('ADD',1-jit,N.math('MULTIPLY',h[0],2*jit)),N.math('SUBTRACT',1,N.math('MULTIPLY',s,streak))); H=hexc(col); w=N.math('MULTIPLY',N.math('SUBTRACT',h[1],.5),.022)
    rgb=N.n('ShaderNodeCombineColor',i0=N.math('MULTIPLY',N.math('MULTIPLY',k,N.math('ADD',1,w)),H[0]),i1=N.math('MULTIPLY',k,H[1]),i2=N.math('MULTIPLY',N.math('MULTIPLY',k,N.math('SUBTRACT',1,w)),H[2])).outputs[0]; N.t.links.new(rgb,p.inputs['Base Color'])
    N.t.links.new(N.math('ADD',N.math('ADD',rough-.03,N.math('ADD',N.math('MULTIPLY',h[2],.06),N.math('MULTIPLY',s,.03))),N.math('MULTIPLY',N.n('ShaderNodeLightPath').outputs['Is Glossy Ray'],.15)),p.inputs['Roughness']); N.t.links.new(_nor(N,h,tilt,wave),p.inputs['Normal']); return m
def coated(name,r0,refl,trans,rough=.004,tilt=.0045,wave=.0045,bow=.012,body=None):
    """반사 코팅 유리. r0=정면 반사율, refl=비친 색, trans=비쳐 보이는 색, body=불투명 뒤판 색(스팬드럴)"""
    if name in M: return M[name]
    m=bpy.data.materials.new(name); M[name]=m; m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); h=_hash(N); nr=_nor(N,h,tilt,wave,.9,bow)
    fc=N.n('ShaderNodeLayerWeight',Blend=.5).outputs['Facing']; F=N.math('ADD',r0,N.math('MULTIPLY',N.math('POWER',fc,5.),1-r0-.05)); j=N.math('ADD',.94,N.math('MULTIPLY',h[1],.12))
    g=N.n('ShaderNodeBsdfGlossy',Color=(*refl,1),Roughness=N.math('ADD',rough,N.math('MULTIPLY',N.math('SUBTRACT',1,N.n('ShaderNodeLightPath').outputs['Is Camera Ray']),.12)),Normal=nr)      # 두 번째 반사는 흐리게(반짝이 잡음 방지)
    if body: b=N.n('ShaderNodeBsdfDiffuse',Color=(*body,1))
    else: b=N.n('ShaderNodeBsdfTransparent',Color=(*trans,1))
    s=N.n('ShaderNodeMixShader',i0=N.math('MINIMUM',N.math('MULTIPLY',F,j),1),i1=b.outputs[0],i2=g.outputs[0]); N.n('ShaderNodeOutputMaterial',Surface=s.outputs[0]); m.diffuse_color=(.2,.3,.4,1); return m
KE=.95       # 방 불빛 세기
def _lit(N):
    """물체 색에 적힌 불빛 값 → (밝기, 색)"""
    q=N.n('ShaderNodeSeparateColor',i0=N.n('ShaderNodeObjectInfo').outputs['Color']); return q.outputs[0],N.mix(q.outputs[1],(1.12,.86,.62,1),(.80,1.,1.38,1))
def mats():
    if 'k_alu' in M:
        try: M['k_alu'].name; return
        except ReferenceError:
            for q in[q for q in M if q[:2]=='k_']: del M[q]
    metal('k_alu','#b4b6b6',.40,.6,jit=.035,tilt=.012); metal('k_alu2','#c4c2bd',.36,.6,tilt=.01)                     # 은회색 패널, 조금 밝은 모서리·테두리용
    metal('k_warm','#a99f94',.38,.5,tilt=.01); metal('k_band','#6f7274',.36,.6,streak=.12)           # 테라스 테두리(따뜻한 회색), 가로 띠(짙은 회색)
    metal('k_mull','#c0bfbb',.3,.7,jit=.02,streak=0,tilt=.002,wave=0); metal('k_frame','#33383d',.34,.5,jit=.05,streak=0,tilt=.002,wave=0); metal('k_fin','#8b8c8c',.32,.6,jit=.03,streak=.05,tilt=.003)
    metal('k_blue','#9dbcc4',.33,.4,jit=.03,tilt=.012,streak=.16); metal('k_green','#97a582',.33,.4,jit=.03,tilt=.012,streak=.13); metal('k_copper','#b8957b',.35,.7,jit=.035,tilt=.012,streak=.09)
    metal('k_steel','#4a4643',.42,.4,jit=.05,streak=.05); metal('k_galv','#a3a7aa',.42,.75,jit=.06,streak=.1); metal('k_white','#e6e5e0',.36,.1,streak=.06); metal('k_sus','#c9ccce',.2,1.,jit=.02,streak=0,wave=.002)
    metal('k_sof','#aeb0b0',.30,.55,jit=.03,tilt=.008,wave=.007,streak=0)
    mat('k_seal','#3f372f',.8); mat('k_gask','#0d0e0f',.6); mat('k_dark','#0b0c0d',.8); mat('k_flash','#5d6164',.4,.5)
    coated('k_glass',.24,(.74,.87,1.),(.44,.53,.55)); coated('k_glassd',.22,(.72,.86,1.),(.30,.37,.40)); coated('k_span',.23,(.74,.87,1.),None,body=(.020,.028,.036)); coated('k_clear',.07,(.95,.98,1.),(.88,.92,.92),wave=.001); coated('k_rail',.06,(.9,.97,1.),(.82,.9,.88))
    m=mat('k_lamp','#fff1dd',.5,emit=9); m=mat('k_lampc','#f3f6ff',.5,emit=9)
    # 방: 면마다 적어 둔 색(rc)과 미리 계산한 빛(re)
    m=mat('k_room','#ffffff',.65); N,p=nt(m); a=N.n('ShaderNodeAttribute',{'attribute_name':'rc'}).outputs[0]; e=N.n('ShaderNodeAttribute',{'attribute_name':'re'}).outputs['Fac']; l,c=_lit(N)
    N.t.links.new(a,p.inputs['Base Color']); x=N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=1,i6=a,i7=c).outputs[2]; N.t.links.new(x,p.inputs['Emission Color']); N.t.links.new(N.math('MULTIPLY',N.math('MULTIPLY',e,l),KE),p.inputs['Emission Strength'])
    m2=mat('k_blind','#d9d5cb',.9); N,p=nt(m2); h=_hash(N); v=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]).outputs[1]; l,c=_lit(N); N.t.links.new(N.mix(h[0],hexc('#e2dfd6'),hexc('#b9bcb8')),p.inputs['Base Color'])
    N.t.links.new(c,p.inputs['Emission Color']); N.t.links.new(N.math('MULTIPLY',N.math('MULTIPLY',l,N.math('ADD',.14,N.math('MULTIPLY',v,.24))),KE),p.inputs['Emission Strength'])
    for q in(m,m2): q.cycles.emission_sampling='NONE'                                       # 빛은 이미 구워져 있으니 광원으로 뽑지 않는다(잡음과 시간 절약)
    # 돌, 콘크리트, 옥상
    m=mat('k_stone','#cbbfb0',.62); N,p=nt(m); h=_hash(N); o=N.n('ShaderNodeTexCoord').outputs['Object']; sp=N.ramp(N.noise(o,70.,3.,.7),[(.3,.74),(.5,1.),(.72,1.12)]); cl=N.ramp(N.noise(_vm(N,'ADD',o,_vm(N,'SCALE',N.n('ShaderNodeCombineXYZ',i0=h[0],i1=h[1],i2=h[2]).outputs[0],sc=50.)),1.7,4.),[(.3,.93),(.7,1.05)])
    c=N.mix(h[0],hexc('#cdc1b2'),hexc('#bfb1a0')); N.t.links.new(_vm(N,'MULTIPLY',_vm(N,'MULTIPLY',c,sp),cl),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=.15,Distance=.002,Height=N.noise(o,110.,3.)).outputs[0],p.inputs['Normal'])
    m=mat('k_gran','#7b7672',.45); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; N.t.links.new(N.ramp(N.noise(o,120.,2.,.8),[(.32,'#3f3b39'),(.5,'#8a8480'),(.7,'#b9b2ab')]),p.inputs['Base Color'])
    from assets import pbr
    pbr('k_conc','concrete_wall_008',2.6,rough=1.05,bump=.7,sat=.35,val=1.15); pbr('k_pave','rectangular_paving',2.4,rough=1.,bump=.8,sat=.3,val=1.05); pbr('k_roof','brushed_concrete',4.,rough=1.1,bump=.4,sat=.2,val=.85)
    m=mat('k_deck','#6b4a35',.6); N,p=nt(m); h=_hash(N); o=N.n('ShaderNodeTexCoord').outputs['Object']; v=N.n('ShaderNodeVectorMath',{'operation':'MULTIPLY'},i0=o); v.inputs[1].default_value=(1.5,28.,28.); N.t.links.new(_vm(N,'MULTIPLY',N.mix(h[0],hexc('#6d584a'),hexc('#4f4037')),N.ramp(N.noise(v.outputs[0],1.,4.),[(.3,.75),(.7,1.15)])),p.inputs['Base Color'])
    pbr('k_sedum','sparse_grass',2.2,rough=1.,bump=2.,sat=.5,val=1.5)
    # 태양광 모듈: uv 1칸 = 셀 하나
    mat('k_pvf','#c4c8ca',.45,.6); m=mat('k_pv','#0a1222',.22,.0,spec=.22); N,p=nt(m); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); ln=lambda a,k,w:N.math('GREATER_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',N.math('MULTIPLY',a,k)),.5)),.5-w)
    g=N.math('MAXIMUM',ln(q.outputs[0],1.,.02),ln(q.outputs[1],1.,.02)); bb=ln(q.outputs[0],3.,.018); N.t.links.new(N.mix(g,N.mix(bb,N.mix(_hash(N)[0],hexc('#0a1324'),hexc('#101a30')),hexc('#3a4656')),hexc('#59626b')),p.inputs['Base Color'])
# ---------------------------------------------------------------- 유리면 (창·커튼월 공통)
ROWS={'win':[(.40,.86,'f'),(.86,1.36,'o'),(1.36,2.98,'v'),(2.98,3.98,'s')],          # 가로 띠 사이의 창
      'cw':[(.36,.86,'f'),(.86,1.36,'o'),(1.36,2.98,'v'),(2.98,4.0,'s')],
      'flush':[(.38,1.06,'f'),(1.06,1.58,'o'),(1.58,3.20,'v'),(3.20,4.38,'s')],         # 스팬드럴이 위층 바닥을 지나 이어진다
      'hlines':[(.0,.8,'s'),(.8,1.6,'v'),(1.6,2.4,'v'),(2.4,3.2,'v'),(3.2,4.0,'s')],     # 가로 덮개만 촘촘한 유리 (A동 옆 유리 상자)
      'lobby':[(.04,.50,'f'),(.50,2.45,'v'),(2.45,3.05,'f'),(3.05,3.98,'s')]}
def glazing(w,cols=2,rows='win',var=0,glass='k_glass',yg=-.10,vcap=(.05,.24,'k_fin'),hcap=(.045,.05,'k_mull'),ends='in',strips=(),blinds=.5,opens=.07,body='k_frame',butt=False,top=None,base=None):
    """유리면 한 칸 → 메시. w 폭, cols 세로 분할, rows 가로 분할(ROWS 이름 또는 목록), var 변형 번호(블라인드 높이, 열린 창)
    vcap/hcap=(두께, 앞으로 나온 깊이, 재질) 덮개. None 이면 없음. butt=True 면 세로는 실리콘 줄눈만. strips: 흰 세로판을 붙일 세로선 번호
    ends: 'in'=양끝 틀이 폭 안쪽(독립된 창), 'one'=이어지는 유리면(오른쪽 끝선만 가짐), 'full'=이어지는 면의 첫 칸(양쪽)
    top: 위를 자를 높이, base: 아래를 채울 시작 높이. glass='k_clear' 로 맑은 유리"""
    R=ROWS[rows] if isinstance(rows,str) else rows
    if top: R=[(a,min(b,top),t) for a,b,t in R if a<top-.05]
    if base is not None and base<R[0][0]-.05: R=[(base,R[0][0],'s')]+list(R)
    key=('glz',round(w,3),cols,tuple(R),var,glass,yg,vcap,hcap,ends,tuple(strips),blinds,opens,butt)
    def fn(k):
        r=random.Random(str(key[1:3])+str(var)+str(rows)); X=[-w/2+w*i/cols for i in range(cols+1)]; z0,z1=R[0][0],R[-1][1]; e=.03; nt_=.012
        # 세로 틀과 덮개
        for i,x in enumerate(X):
            if ends=='one' and i==cols: continue
            hx=(x-.03,x+.03) if ends!='in' or 0<i<cols else (x,x+.028) if i==0 else (x-.028,x)
            k.b(*hx,yg-.14,yg-.012,z0,z1,body)
            if butt: k.b(x-.008,x+.008,yg-.02,yg-.002,z0,z1,'k_gask')
            elif not vcap: k.cb(max(hx[0],x-.028),min(hx[1],x+.028),yg-.012,yg+.022,z0,z1,'k_mull',.003)
            if vcap: a=x-vcap[0]/2 if ends!='in' or 0<i<cols else -w/2+.001 if i==0 else w/2-vcap[0]-.001; k.cb(a,a+vcap[0],yg-.012,vcap[1],z0,z1,vcap[2],.003)
        # 가로 틀과 덮개
        Z=[R[0][0]]+[q[1] for q in R]
        for j,z in enumerate(Z):
            lo,hi=(z,z+.05) if j==0 else (z-.05,z) if j==len(Z)-1 else (z-.026,z+.026)
            k.b(-w/2,w/2,yg-.13,yg-.013,lo,hi,body)
            if hcap and not(j==len(Z)-1 and rows=='flush' and not top):
                for i in range(cols):
                    a=X[i]+(vcap[0]/2+.001 if vcap else .0); b=X[i+1]-(vcap[0]/2+.001 if vcap else .0); c=(lo+hi)/2; k.cb(a,b,yg-.012,yg+hcap[1],c-hcap[0]/2,c+hcap[0]/2,hcap[2],.004)
        # 블라인드 높이(칸마다)
        top_v=max([q[1] for q in R if q[2]=='v'] or [0]); bot=min([q[0] for q in R if q[2]!='s'] or [0]); H=[]; h=None
        for i in range(cols):
            if h is None or r.random()<(.18 if cols<3 else .4): h=0 if r.random()>blinds else r.choice([.12,.2,.3,.3,.45,.45,.6,.75,1.])
            H.append(h+(r.choice([0,0,.03,-.04]) if h else 0))
        op=set()
        if r.random()<opens*cols: a=r.randrange(cols); op={a} if r.random()<.6 else {a,min(a+1,cols-1)}
        for i in range(cols):
            a,b=X[i]+(.0 if butt else e),X[i+1]-(.0 if butt else e)
            if butt: a+=.009; b-=.009
            for z,q,t in R:
                c,d=z+(.03 if z==R[0][0] else .027),q-(.03 if q==R[-1][1] else .027); g='k_span' if t=='s' else glass
                if t=='o' and i in op:                                              # 밖으로 밀어 연 창
                    k.at(Matrix.Translation((0,yg+.02,d))@Matrix.Rotation(-math.radians(r.choice([14,20,24])),4,'X')@Matrix.Translation((0,0,-d)))
                    k.ring(a+.004,b-.004,c+.004,d-.004,.05,-.035,.014,'k_frame'); k.pane(a+.05,b-.05,c+.05,d-.05,0.,glass); k.back(a+.05,b-.05,c+.05,d-.05,-.02,'k_dark') if glass!='k_clear' else None; k.at()
                    for x in(a+.07,b-.09): k.b(x,x+.02,yg-.05,yg+.10,c+.12,c+.135,'k_sus')
                    k.pane(a,b,c,d,yg-.13,'k_dark'); continue
                k.pane(a,b,c,d,yg,g)
                if not butt:                                                        # 개스킷(유리 둘레 검은 고무)
                    for x0,x1,q0,q1 in((a,a+nt_,c,d),(b-nt_,b,c,d),(a,b,c,c+nt_),(a,b,d-nt_,d)): k.pane(x0,x1,q0,q1,yg+.003,'k_gask')
                if t=='o': k.ring(a+.012,b-.012,c+.012,d-.012,.034,yg-.04,yg+.012,'k_frame'); k.cb((a+b)/2-.05,(a+b)/2+.05,yg-.075,yg-.042,c+.05,c+.075,'k_sus',.003)
                if t=='s': k.b(a,b,yg-.13,yg-.12,c,d,'k_dark')
            if H[i]>0 and glass!='k_clear':                                         # 롤 블라인드
                zb=top_v-(top_v-bot)*H[i]; k.pane(a+.02,b-.02,zb,top_v,yg-.17,'k_blind'); k.cb(a+.02,b-.02,yg-.185,yg-.16,zb-.025,zb,'k_mull',.004)
        for i in strips:                                                            # 엇갈린 흰 세로판
            z0s,z1s=[q for q in R if q[2]!='s'][0][0],[q for q in R if q[2]!='s'][-1][1]; x=X[i]; k.cb(x-.135,x+.135,yg+.004,yg+.075,z0s+.02,z1s-.02,'k_alu2',.005)
    return cached(key,fn)
def window(w=1.65,var=0,glass='k_glass',fins=.24,**a): """창 한 칸(두 쪽, 고정창+열리는 창, 세로 핀). fins=0 이면 얇은 틀"""; return glazing(w,2,'win',var,glass,vcap=(.05,fins,'k_fin') if fins else None,**a)
def curtain(w=3.6,n=3,var=0,glass='k_glass',**a): """밝은 덮개 커튼월 n칸"""; return glazing(w,n,'cw',var,glass,**{**dict(vcap=(.05,.05,'k_mull'),hcap=(.045,.035,'k_mull'),opens=.05),**a})
def finwall(w=3.2,n=3,var=0,glass='k_glass',**a): """촘촘한 세로 핀 유리면"""; return glazing(w,n,'cw',var,glass,**{**dict(vcap=(.055,.30,'k_fin'),opens=.04),**a})
def hlines(w=3.0,n=2,var=0,glass='k_glass',**a): """가로 덮개만 촘촘한 유리면(A동)"""; return glazing(w,n,'hlines',var,glass,**{**dict(yg=-.02,vcap=None,hcap=(.07,.09,'k_mull'),butt=True,opens=0,blinds=.25),**a})
def slot(w=.55,h=8.,seg=1.5,var=0,glass='k_glass',yg=-.28):
    """벽에 깊게 파인 세로 띠창(A동 석재벽). z=0..h, 유리를 yg 만큼 뒤로 물리고 옆면·위아래 면을 붙인다"""
    n=max(1,round(h/seg)); g=glazing(w-.04,1,[(h*i/n,h*(i+1)/n,'v') for i in range(n)],var,glass,yg=yg,vcap=None,blinds=0,opens=0)
    def fn(k):
        for x0,x1 in((-w/2-.03,-w/2+.015),(w/2-.015,w/2+.03)): k.cb(x0,x1,yg-.1,-.004,-.03,h+.03,'k_alu2',.004)
        k.cb(-w/2,w/2,yg-.1,.02,-.04,.012,'k_alu2',.004); k.cb(-w/2,w/2,yg-.1,-.004,h-.012,h+.03,'k_alu2',.004)
    return g,cached(('slot',w,h,yg),fn)
def flush(w=3.6,n=3,strips=(),var=0,glass='k_glass',**a): """세로 줄눈만 보이는 평평한 유리면"""; return glazing(w,n,'flush',var,glass,**{**dict(yg=-.02,vcap=None,hcap=(.05,.055,'k_mull'),butt=True,strips=strips,opens=.05),**a})
# ---------------------------------------------------------------- 패널, 띠, 핀
ZP=[.42,1.36,2.98,3.98]           # 창 가로선에 맞춘 패널 줄눈 높이
def panels(w,cols=2,zs=ZP,mat='k_alu',gap=.018,y=0.,th=.035,bond=0.):
    """금속 패널 판: cols 칸 x (len(zs)-1) 단. 줄눈 18 mm 가 실제로 파여 있고 안쪽에 실란트가 보인다. bond=.5 면 엇갈린 줄눈(석재)"""
    def fn(k):
        g=gap/2; k.pane(-w/2,w/2,zs[0],zs[-1],y-.018,'k_seal'); k.b(-w/2+.04,w/2-.04,y-.16,y-.03,zs[0],zs[-1],'k_dark')
        for j in range(len(zs)-1):
            X=[-w/2+w*i/cols for i in range(cols+1)]
            if bond and j%2: X=[-w/2]+[x+w/cols*bond for x in X[:-1]]+[w/2]
            for a,b in zip(X,X[1:]): k.cas(a+g,b-g,zs[j]+g,zs[j+1]-g,y,mat,th)
    return cached(('pan',round(w,3),cols,tuple(round(z,3) for z in zs),mat,gap,y,bond),fn)
def band(L,h=.42,d=.30,mat='k_band',t0=0.,t1=0.,joint=.01):
    """층간 가로 띠: 위는 물흘림 경사, 가운데 홈, 밑면 물끊기. t0,t1 은 끝 연귀 기울기(+x 끝이 t1)"""
    m=h*.46; pr=[(-.12,0),(d-.075,0),(d-.075,.014),(d-.05,.014),(d-.05,0),(d-.005,0),(d,.005),(d,m-.01),(d-.012,m-.004),(d-.012,m+.006),(d-.0,m+.012),(d,h-.035),(d-.006,h-.028),(-.12,h)]
    return cached(('band',round(L,3),h,d,mat,round(t0,3),round(t1,3)),lambda k:k.ext(pr,-L/2+joint/2*(not t0),L/2-joint/2*(not t1),mat,t0,t1))
def flatband(L,h=.26,mat='k_band',t0=0.,t1=0.): return cached(('fband',round(L,3),h,mat,round(t0,3),round(t1,3)),lambda k:k.ext([(-.1,0),(.004,0),(.008,.004),(.008,h-.004),(.004,h),(-.1,h)],-L/2+.005,L/2-.005,mat,t0,t1))
def fin(h=3.6,d=.24,t=.05,mat='k_fin'): return cached(('fin',h,d,t,mat),lambda k:k.cb(-t/2,t/2,-.02,d,0,h,mat,.003))
def put_run(E,f,z,s0,s1,fn,k,seg=3.2,y=0.):
    """긴 띠를 seg 길이로 나눠 놓는다. fn(L,t0,t1)→메시. 변의 끝이면 연귀로 자른다"""
    n=max(1,round((s1-s0)/seg)); w=(s1-s0)/n; out=[]
    for i in range(n):
        t1=E.t0 if i==0 and s0<.01 else 0; t0=E.t1 if i==n-1 and s1>E.L-.01 else 0; c=s0+w*(i+.5); q=round(w,1) if not(t0 or t1) else w
        out.append(put(fn(q,t0,t1),E.mx(c,z,y,w/q),E.b,f,k,E.u(c)))
    return out
def ledge(E,f,kind='ledge',z=None,s0=0.,s1=None):
    """끝벽의 층간 가로선. ledge=앞으로 나온 턱, flat=납작한 회색 띠, groove=파인 홈"""
    s1=E.L if s1 is None else s1; z=f*FH if z is None else z
    if kind=='ledge': return put_run(E,f,z,s0,s1,lambda L,a,b:band(L,.17,.17,'k_band',a,b),'panel',4.8)
    if kind=='flat': return put_run(E,f,z,s0,s1,lambda L,a,b:flatband(L,.30,'k_band',a,b),'panel',1.6)
    return put_run(E,f,z,s0,s1,lambda L,a,b:cached(('grv',round(L,3),round(a,3),round(b,3)),lambda k:k.ext([(-.12,0),(-.06,0),(-.06,.12),(-.12,.12)],-L/2,L/2,'k_flash',a,b)),'panel',4.8)
def corner(E,f,w=.5,z0=None,zs=ZP,mat='k_alu',end=1):
    """변의 끝(end=1) 또는 시작(end=0)에 붙는 모서리 패널"""
    s=E.L-w/2 if end else w/2; return put(panels(w,1,zs,mat),E.mx(s,f*FH if z0 is None else z0),E.b,f,'panel',E.u(s))
# ---------------------------------------------------------------- 방 모형
RC=dict(wall='#dcd8d0',ceil='#e9e7e2',carpet='#5d6166',carpet2='#77706a',wood='#8d7a66',wood2='#64544a',desk='#d8cdbb',deskw='#e8e6e1',blk='#1d1f22',gry='#8b8f93',mon='#101317',scr='#9fc3ee',plant='#3f5f2c',pot='#d9d6cf',blue='#4b5f76',red='#84564b',grn='#667a64',org='#b08a62',tile='#b9b5ad')
class RoomKit(Kit):
    """좌표: x 좌우, d 유리에서 안쪽으로 들어간 거리, z 바닥 위 높이"""
    def __init__(s,w,D,H=2.72,r=None): super().__init__(); s.w,s.D,s.H,s.r=w,D,H,r; s.fc=[]; s.fe=[]; s.big=[]; s.lp=[]; s.y0=-.31; s.z0=.38
    def q(s,p,c,e=None):
        s.f.append(tuple(range(len(s.v),len(s.v)+len(p)))); s.v+=[(x,s.y0-d,s.z0+z) for x,d,z in p]; s.fc.append(hexc(c)[:3] if isinstance(c,str) else c); s.fe.append(e); s.m.append(s.mi('k_room'))
    def bx(s,x0,x1,d0,d1,z0,z1,c,e=None,skip=''):
        P=lambda i,j,k:((x0,x1)[i],(d0,d1)[j],(z0,z1)[k])
        for n,ix in(('f',((1,0,0),(0,0,0),(0,0,1),(1,0,1))),('k',((0,1,0),(1,1,0),(1,1,1),(0,1,1))),('l',((0,0,0),(0,1,0),(0,1,1),(0,0,1))),('r',((1,1,0),(1,0,0),(1,0,1),(1,1,1))),('t',((1,0,1),(0,0,1),(0,1,1),(1,1,1))),('b',((0,0,0),(1,0,0),(1,1,0),(0,1,0)))):
            if n not in skip: s.q([P(*i) for i in ix],RC.get(c,c) if isinstance(c,str) else c,e)
    def grid(s,o,a,b,na,nb,c):
        """빛의 번짐이 보이게 잘게 나눈 큰 면"""
        o,a,b=map(Vector,(o,a,b)); c=RC.get(c,c)
        for i in range(na):
            for j in range(nb): s.big.append(len(s.f)); s.q([o+a*(p/na)+b*(q/nb) for p,q in((i,j),(i+1,j),(i+1,j+1),(i,j+1))],c)
    def shell(s,fl='carpet',wl='wall',bk='wall',ce='ceil',openL=False):
        w,D,H=s.w,s.D,s.H; h=w/2-.05; n=max(3,round(w/.8)); m=max(3,round(D/.8))
        s.grid((-h-.05,0,0),(0,D,0),(2*h+.1,0,0),m,n,fl); s.grid((-h-.05,0,H),(2*h+.1,0,0),(0,D,0),n,m,ce); s.grid((-h-.05,D,0),(0,0,H),(2*h+.1,0,0),4,n,bk)
        if not openL: s.grid((-h,0,0),(0,0,H),(0,D,0),4,m,wl)
        s.grid((h,0,0),(0,D,0),(0,0,H),m,4,wl)
        s.bx(-w/2,w/2,-.02,.14,H,H+.4,'#c9c6c0',skip='k')                      # 창가 천장 턱
        for x in np.arange(-h+.6,h,.6): s.bx(x-.012,x+.012,.1,D,H-.012,H,'#c4c2bd',skip='tk')
        for d in np.arange(.6,D,1.2): s.bx(-h,h,d-.012,d+.012,H-.012,H,'#c4c2bd',skip='tlr')
    def lamp(s,x0,x1,d0,d1,z=None,k=1.):
        z=s.H-.014 if z is None else z; s.bx(x0-.03,x1+.03,d0-.03,d1+.03,z-.004,z+.004,'#f2f2f0'); s.q([(x0,d0,z-.006),(x1,d0,z-.006),(x1,d1,z-.006),(x0,d1,z-.006)],'#ffffff',26.*k); A=(x1-x0)*(d1-d0)
        lx=x1-x0>d1-d0
        for t in(.2,.8): s.lp.append(((x0+(x1-x0)*(t if lx else .5),d0+(d1-d0)*(.5 if lx else t),z-.03),A/2*k))
    def lamps(s,nx,nd,l=1.2,t=.16,along='x',k=1.):
        for i in range(nx):
            for j in range(nd):
                x=-s.w/2+s.w*(i+.5)/nx; d=s.D*(j+.5)/nd; a,b=(l/2,t/2) if along=='x' else (t/2,l/2); s.lamp(x-a,x+a,d-b,d+b,k=k)
    def pend(s,x,d,z,r=.18,c='#e8dcc6'): s.bx(x-.006,x+.006,d-.006,d+.006,z,s.H,'blk'); s.bx(x-r,x+r,d-r,d+r,z-.02,z+.14,c,3.); s.lp.append(((x,d,z-.05),.12))
    def chair(s,x,d,a=0,c='blk'): s.bx(x-.23,x+.23,d-.22,d+.22,.42,.49,c); e=.2 if a==0 else -.24; s.bx(x-.21,x+.21,d+e,d+e+.05,.55,1.0,c); s.bx(x-.03,x+.03,d-.03,d+.03,.08,.42,'gry'); s.bx(x-.25,x+.25,d-.025,d+.025,.04,.08,'blk'); s.bx(x-.025,x+.025,d-.25,d+.25,.04,.08,'blk')
    def mon(s,x,d,a=0,on=True): e=.012 if a==0 else -.012; s.bx(x-.28,x+.28,d-.015,d+.015,.86,1.2,'mon'); s.bx(x-.26,x+.26,min(d,d+e*1.5),max(d,d+e*1.5),.88,1.18,'scr' if on else 'mon',.55 if on else None); s.bx(x-.03,x+.03,d-.02,d+.02,.75,.88,'blk'); s.bx(x-.12,x+.12,d-.08,d+.08,.745,.755,'blk')
    def desk(s,x,d,w=1.5,p=.75,c='deskw',a=0,mon=1):
        s.bx(x-w/2,x+w/2,d-p/2,d+p/2,.71,.74,c); s.bx(x-w/2,x-w/2+.04,d-p/2,d+p/2,0,.71,'gry'); s.bx(x+w/2-.04,x+w/2,d-p/2,d+p/2,0,.71,'gry'); g=1 if a==0 else -1; s.bx(x-w/2+.06,x-w/2+.46,d-.25,d+.25,.05,.6,'deskw')
        for i in range(mon): s.mon(x+(i-(mon-1)/2)*.6,d-g*.2,0 if a==0 else 1,s.r.random()<.7)
        for _ in range(3): u=s.r.uniform(-.6,.6); q=s.r.uniform(-.1,.25); s.bx(x+u*w/2-.1,x+u*w/2+.1,d+q-.12,d+q+.12,.74,.74+s.r.choice([.01,.03,.09]),s.r.choice(['#f3f1ea','#e4ddcc','blue','red','#c9ccd0']))
        s.chair(x+s.r.uniform(-.15,.15),d+g*(p/2+.28),0 if a==0 else 1)
    def shelf(s,x0,x1,d0,d1,h,n=5,c='desk',front=0):
        s.bx(x0,x1,d1-.02,d1,0,h,c); s.bx(x0,x0+.03,d0,d1,0,h,c); s.bx(x1-.03,x1,d0,d1,0,h,c)
        for i in range(n+1): z=(h-.03)*i/n; s.bx(x0,x1,d0,d1,z,z+.03,c)
        for i in range(n):
            z=(h-.03)*i/n+.03; x=x0+.05; hh=(h-.03)/n-.05
            while x<x1-.12:
                q=s.r.uniform(.06,.24)
                if s.r.random()<.82: s.bx(x,min(x+q-.004,x1-.04),d0+.03+s.r.random()*.05,d1-.03,z,z+hh*s.r.uniform(.72,.97),s.r.choice(['#e9e4d8','#d6d0c2','blue','red','grn','#3b3f45','org','#8f9aa3','#f1efe9','#6d4a3a']),skip='bk')
                x+=q
    def plant(s,x,d,h=1.3,z=0):
        s.bx(x-.17,x+.17,d-.17,d+.17,z,z+.36*min(1,h),'pot')
        s.bx(x-.012,x+.012,d-.012,d+.012,z+.3*min(1,h),z+h*.8,'wood2')
        for i in range(64):
            a=s.r.random()*6.28; t=s.r.random(); b=(.10+.34*math.sin(math.pi*min(1,t*.8+.15)))*min(1.15,h)*s.r.uniform(.5,1.); c=Vector((x+b*math.cos(a),d+b*math.sin(a),z+h*(.38+.6*t))); u=Vector((math.cos(a),math.sin(a),s.r.uniform(-.9,.25))).normalized()*s.r.uniform(.07,.14); v=u.cross(Vector((0,0,1))).normalized()*s.r.uniform(.03,.055)
            s.q([c-u,c-v,c+u,c+v],s.r.choice(['#3f5f2c','#54763a','#2f4a24','#66803f']))
    def man(s,x,d,sit=False,c=None,rot=0):
        """사람 윤곽(창 안에 서 있거나 앉은 사람)"""
        r=s.r; c=c or r.choice(['#2e3a4d','#e7e5e0','#6f7f91','#23262b','#8d5a4a','#c9c2b4','#51654f']); p=r.choice(['#23262b','#3a3f48','#5a5148']); b=0. if not sit else -.38
        if not sit:
            for e in(-.1,.1): s.bx(x+e-.07,x+e+.07,d-.08,d+.08,.0,.84,p)
        else: s.bx(x-.19,x+.19,d-.45,d+.05,.47,.62,p); s.bx(x-.17,x+.17,d-.47,d-.35,.05,.5,p)
        def rg(zr):
            n=8; R=[[(x+a*math.cos(6.283*i/n+.39),d+q*math.sin(6.283*i/n+.39),z+b) for i in range(n)] for z,a,q,_ in zr]
            for (A,B),(_,_,_,cc) in zip(zip(R,R[1:]),zr):
                for i in range(n): s.q([A[i],A[(i+1)%n],B[(i+1)%n],B[i]],cc)
        rg([(.82,.17,.11,c),(1.0,.165,.11,c),(1.25,.2,.125,c),(1.42,.205,.115,c),(1.5,.08,.07,'#caa088'),(1.56,.06,.065,'#caa088'),(1.62,.085,.1,'#caa088'),(1.70,.09,.105,'#1f1a17'),(1.77,.07,.08,'#1f1a17'),(1.8,.001,.001,c)])
        for e in(-1,1): s.bx(x+e*.24-.045,x+e*.24+.045,d-.06-(.2 if sit else 0),d+.05,.88+b if not sit else .72,1.42+b,c)
    def bake(s):
        """천장 조명이 면마다 주는 빛을 미리 계산(그림자, 구석 그늘 포함)"""
        V=[Vector(v) for v in s.v]; B=BVHTree.FromPolygons(V,s.f); L=[(Vector((x,s.y0-d,s.z0+z)),a) for (x,d,z),a in s.lp]; big=set(s.big); C={}; hs=[Vector(v).normalized() for v in((.7,.2,.7),(-.6,.4,.7),(.1,-.75,.65),(.05,.1,1))]
        def E(p,n,full=True):
            t=n.orthogonal().normalized(); bt=n.cross(t); e=0; o=p+n*.012
            for l,a in L:
                v=l-o; r2=v.length_squared; r=math.sqrt(r2); v/=r; c=n.dot(v)
                if c<=.01 or v.z<=.02: continue
                if B.ray_cast(o,v,r-.05)[0] is None: e+=a*c*v.z/max(r2,.15)
            ao=0
            for q in hs:
                if B.ray_cast(o,t*q.x+bt*q.y+n*q.z,1.3)[0] is None: ao+=.25
            return e,ao
        q0=[sum(a*(l.z-s.z0-.95)**2/((l-Vector((x,s.y0-d,s.z0+.95))).length_squared**2) for l,a in L) for x in(-s.w*.3,0,s.w*.3) for d in(1.2,s.D*.5,s.D*.8)]; k=1/max(np.mean(q0),1e-6); re=[]; rc=[]
        for i,f in enumerate(s.f):
            if s.fe[i] is not None: re+=[s.fe[i]]*len(f); rc+=[s.fc[i]]*len(f); continue
            P=[V[j] for j in f]; n=(P[1]-P[0]).cross(P[2]-P[1]); n=n.normalized() if n.length>1e-9 else Vector((0,0,1)); c=sum(P,Vector())/len(P)
            if n.dot(Vector((0,s.y0+.3,1.6))-c)<0 and i in big: n=-n
            if i in big:
                o=[]
                for p in P:
                    g=(tuple(round(q,2) for q in p),tuple(round(q) for q in n))
                    if g not in C: C[g]=E(p+(c-p)*.04,n)
                    o.append(C[g])
            else: o=[E(c,n)]*len(P)
            for e,ao in o: re.append(min(e*k*.78,2.2)+.30*ao+.05); rc.append(s.fc[i])
        return np.array(re,'f4'),np.array(rc,'f4')
    def room(s,name):
        import hashlib; h=hashlib.md5(repr((np.round(s.v,3).tolist(),[tuple(np.round(c,3)) for c in s.fc],s.fe,s.lp,'v2')).encode()).hexdigest(); p=f'{BAKE}/{h}.npz'      # 빛 계산은 디스크에 남겨 다시 쓴다
        if os.path.exists(p): q=np.load(p); re,rc=q['re'],q['rc']
        else: re,rc=s.bake(); os.makedirs(BAKE,exist_ok=True); t=f'{p}.{os.getpid()}.npz'; np.savez(t,re=re,rc=rc); os.replace(t,p)
        me=s.mesh(name); a=me.attributes.new('re','FLOAT','CORNER'); a.data.foreach_set('value',re); c=me.attributes.new('rc','FLOAT_COLOR','CORNER'); c.data.foreach_set('color',np.concatenate([rc,np.ones((len(rc),1),'f4')],1).ravel()); return me
def _open(s):       # 넓은 사무실
    s.shell('carpet','wall','wall'); s.lamps(max(2,round(s.w/2.4)),3,1.2,.16,'d'); n=max(1,int((s.w-.6)//1.6)); x0=-(n-1)*.8
    for d,a in((1.5,1),(2.95,0),(4.7,1)):
        for i in range(n): s.desk(x0+i*1.6,d,1.55,.72,'deskw',a,s.r.choice([1,1,2])); s.bx(x0+i*1.6-.77,x0+i*1.6+.77,d+(.36 if a else -.39),d+(.39 if a else -.36),.6,1.18,s.r.choice(['#7d8f9b','#8fa08a','#9a9ea2'])); (s.man(x0+i*1.6,d+(-.62 if a else .62),True) if s.r.random()<.3 else 0)
    s.shelf(-s.w/2+.1,s.w/2-.1,s.D-.42,s.D-.02,1.3,3,'deskw')
    if s.r.random()<.7: s.plant(s.w/2-.4,.5)
    for i in range(5): s.bx(-s.w/2+.3+i*.5,-s.w/2+.7+i*.5,.12,.42,0,s.r.choice([.35,.35,.7]),s.r.choice(['#b89b73','#d8d5cf','#9aa1a6']))      # 창가에 쌓인 상자
def _cell(s):       # 1~2인 연구실
    s.shell('carpet2','wall','wall'); s.lamps(2,2,1.2,.3,'d'); w=s.w; s.bx(-.05,.05,0,s.D,0,s.H,'wall')
    for c in(-w/4,w/4): s.desk(c+s.r.uniform(-.3,.3),1.6,1.6,.8,'desk',s.r.randint(0,1),2); s.shelf(c-w/4+.12,c+w/4-.12,s.D-.4,s.D-.05,2.1,6,s.r.choice(['desk','wood'])); s.shelf(c+w/4-.5,c+w/4-.12,2.6,3.9,1.9,5,'deskw'); (s.plant(c-w/4+.45,.5,s.r.uniform(.9,1.6)) if s.r.random()<.7 else 0); (s.man(c+.2,2.3,True) if s.r.random()<.5 else 0)
def _meet(s):       # 회의실
    s.shell('carpet',s.r.choice(['wall','#a7b4bb']),s.r.choice(['wood','#5f7f97'])); s.lamps(2,2,1.5,.12,'x'); L=min(s.w-2.2,4.6); s.bx(-L/2,L/2,2.4,3.7,.71,.75,'wood'); s.bx(-L/2+.4,L/2-.4,2.8,3.3,0,.71,'blk')
    for i in range(int(L/.75)): x=-L/2+.4+i*.75; s.chair(x,2.05,1,'#2b3542'); s.chair(x,4.05,0,'#2b3542'); (s.man(x,2.0 if s.r.random()<.5 else 4.05,True) if s.r.random()<.35 else 0)
    s.bx(-1.1,1.1,s.D-.1,s.D-.05,1.0,2.2,'blk'); s.bx(-1.05,1.05,s.D-.11,s.D-.1,1.05,2.15,'#cfe0f4',1.0); s.plant(-s.w/2+.5,s.D-.6,1.5); s.bx(s.w/2-1.6,s.w/2-.15,s.D-.5,s.D-.05,0,.85,'wood')
def _lib(s):        # 책장이 줄지은 자료실
    s.shell('carpet2','wall','wall'); s.lamps(max(2,round(s.w/1.6)),2,1.5,.1,'d'); n=int((s.w-.4)//1.5)
    for i in range(n): x=-(n-1)*.75+i*1.5; s.shelf(x-.6,x+.6,1.6,2.0,2.15,6,'deskw'); s.shelf(x-.6,x+.6,3.6,4.0,2.15,6,'deskw')
    s.shelf(-s.w/2+.1,s.w/2-.1,s.D-.4,s.D-.05,2.2,6,'wood'); s.bx(-1.6,1.6,.5,1.1,.68,.72,'wood'); s.man(s.r.uniform(-1.5,1.5),2.8)
def _lounge(s):     # 휴게실
    s.shell('wood','wall','wood2','#dedad2'); n=max(2,int(s.w//2))
    for i in range(n): s.pend(-s.w/2+s.w*(i+.5)/n,2.0,1.9,.2); s.lamp(-s.w/2+s.w*(i+.5)/n-.06,-s.w/2+s.w*(i+.5)/n+.06,4.1,4.22,k=3.)
    for x in(-s.w/4,s.w/4): s.bx(x-1,x+1,2.7,3.5,.2,.42,s.r.choice(['blue','org','#6f7b6a'])); s.bx(x-1,x+1,3.4,3.62,.2,.85,'#4d5a66'); s.bx(x-.5,x+.5,1.5,2.1,.36,.4,'wood'); s.bx(x-.04,x+.04,1.76,1.84,0,.36,'blk'); (s.man(x-.4,2.9,True) if s.r.random()<.6 else 0)
    s.plant(-s.w/2+.5,.7,1.7); s.plant(s.w/2-.5,.6,1.4); s.plant(0,s.D-.5,1.8)
def _corr(s):       # 복도
    s.shell('tile','wall','#cfcbc3'); n=max(2,round(s.w/1.6))
    for i in range(n): x=-s.w/2+s.w*(i+.5)/n; s.lamp(x-.08,x+.08,1.0,1.16,k=2.5); s.lamp(x-.08,x+.08,2.2,2.36,k=2.5)
    for i in range(int(s.w//2.1)): x=-s.w/2+1+i*2.1; s.bx(x-.5,x+.5,s.D-.08,s.D-.03,0,2.1,'wood'); s.bx(x+.36,x+.42,s.D-.13,s.D-.08,1.,1.1,'gry')
    s.bx(-1.8,-.6,s.D-.06,s.D-.03,1.1,2.0,'#c9d3da'); (s.man(s.r.uniform(-2,2),1.6) if s.r.random()<.7 else 0)
def _lab(s):        # 실험·장비실
    s.shell('#9fa6a6','wall','wall'); s.lamps(2,3,1.5,.16,'x')
    for d in(1.7,3.9):
        s.bx(-s.w/2+.5,s.w/2-.5,d-.4,d+.4,.86,.9,'#2a2d30'); s.bx(-s.w/2+.55,s.w/2-.55,d-.36,d+.36,0,.86,'#cfd6d8'); x=-s.w/2+.9
        while x<s.w/2-.9: h=s.r.uniform(.15,.6); q=s.r.uniform(.2,.5); s.bx(x,x+q,d-.2,d+.2,.9,.9+h,s.r.choice(['#e8e8e4','gry','#d6dde0','blk','blue'])); x+=q+s.r.uniform(.1,.6)
    s.shelf(-s.w/2+.1,s.w/2-.1,s.D-.45,s.D-.05,2.2,5,'gry'); s.man(.6,2.8,False,'#eeeeea')
def _store(s):      # 문서고
    s.shell('tile','wall','wall'); s.lamps(2,2,1.2,.16,'d',.6)
    for i in range(int((s.w-.3)//1.15)): x=-s.w/2+.7+i*1.15; s.shelf(x-.45,x+.45,1.0,s.D-.4,2.2,5,'gry')
def _exec(s):       # 임원실
    s.shell('carpet2','#d8cfc0','wood2'); s.lamps(2,2,.6,.6,'x',.6); s.desk(-.6,3.6,2.0,.9,'wood2',0,1); s.shelf(-2.6 if s.w>6 else -1.4,1.4,s.D-.42,s.D-.05,2.1,5,'wood2'); s.bx(1.6,s.w/2-.3,s.D-.06,s.D-.03,1.0,1.9,'org'); x=s.w/2-1.2
    s.bx(x-.4,x+.4,1.0,2.8,.2,.42,'#59493d'); s.bx(x+.3,x+.5,1.0,2.8,.2,.85,'#59493d'); s.bx(x-1.3,x-.7,1.4,2.4,.36,.4,'wood'); s.plant(-s.w/2+.5,.6,1.7); s.plant(s.w/2-.5,s.D-.6,1.5)
def _pantry(s):     # 탕비실
    s.shell('tile','wall','#6f8f86','#e9e7e2'); s.lamps(2,1,1.2,.16,'x'); s.bx(-s.w/2+.3,s.w/2-1.2,s.D-.65,s.D-.05,0,.88,'deskw'); s.bx(-s.w/2+.3,s.w/2-1.2,s.D-.4,s.D-.05,1.5,2.2,'wood'); s.bx(s.w/2-1.05,s.w/2-.2,s.D-.75,s.D-.05,0,1.95,'#dfe3e5')
    for x in(-s.w/4,s.w/4): s.bx(x-.55,x+.55,1.5,2.2,1.0,1.04,'wood'); s.bx(x-.04,x+.04,1.8,1.9,0,1.,'blk'); s.pend(x,1.85,1.95,.16); s.man(x+.3,2.5,False)
def _talk(s):       # 발표실(화면만 밝음)
    s.shell('carpet','#8d939a','#4d5660'); s.lamps(2,1,1.2,.1,'x',.25); s.bx(-1.9,1.9,s.D-.08,s.D-.04,.8,2.5,'#dfe9f6',1.7); s.bx(-1.7,.3,s.D-.09,s.D-.08,2.1,2.3,'blue',.6)
    for d in(1.6,2.6,3.6):
        for i in range(int((s.w-1)//.8)): x=-s.w/2+.9+i*.8; s.chair(x,d,1,'#33475c'); (s.man(x,d-.05,True) if s.r.random()<.4 else 0)
def _vacant(s):     # 비어 있는 방
    s.shell('#8a8a86','wall','wall'); s.lamps(2,2,1.2,.16,'d',.7); s.bx(-1.2,.2,2.4,3.1,0,.75,'#b89b73'); s.bx(.8,1.4,s.D-.7,s.D-.1,0,1.1,'#c9c6c0'); s.bx(1.5,1.9,.3,.7,0,.5,'#b89b73')
ROOMS=dict(open=(_open,6.6,.34),cell=(_cell,5.6,.18),meet=(_meet,5.4,.11),lib=(_lib,6.4,.06),lounge=(_lounge,5.6,.05),corr=(_corr,3.4,.05),lab=(_lab,6.0,.05),store=(_store,5.4,.03),exec=(_exec,5.4,.04),pantry=(_pantry,5.0,.03),talk=(_talk,6.4,.03),vacant=(_vacant,5.6,.03))
def room(kind='open',w=6.4,var=0,depth=None,openL=False):
    """유리 뒤 방 하나 → 메시. kind 는 ROOMS 의 이름, var 0..2. openL: 변의 끝 모퉁이 방(옆면이 열림)"""
    key=('room',kind,round(w,1),var,depth,openL)
    if key not in CA or CA[key].name not in bpy.data.meshes:
        fn,D,_=ROOMS[kind]; s=RoomKit(w,min(D,depth) if depth else D,2.72,random.Random(str(key[:4]))); sh=s.shell; s.shell=lambda *a:sh(*a,openL=openL); fn(s); CA[key]=s.room(f'k_room_{kind}_{w}_{var}')
    return CA[key]
def pcol():
    """유리 뒤 구조 기둥(방 칸막이 자리). 방과 같은 불빛 값을 받는다"""
    if ('pcol',) not in CA or CA['pcol',].name not in bpy.data.meshes: q=RoomKit(1,1,r=random.Random(1)); q.bx(-.3,.3,.5,1.1,-.03,3.62,'#cfcac0',.42); CA['pcol',]=q.room('k_pcol')
    return CA['pcol',]
def lights(b,f,i,prob=None):
    """층마다 다른 불 켜짐 성격. (난수, 켜질 확률)"""
    r=random.Random(f'{b}{f}'); p=r.choice([.35,.5,.6,.72,.85]) if prob is None else prob; return random.Random(f'{b}{f}{i}'),p
def _lit1(r,p): return (r.choice([.5,.75,.9,1.,1.,1.1,1.3])*r.uniform(.85,1.1),r.choice([.25,.45,.6,.6,.7,.7,.8,1.])) if r.random()<p else (r.choice([0,0,.012,.03]),.6)
def rooms(E,f,s0=0.,s1=None,y=0.,lit=None,prob=None,depth=None,kinds=None,seed=0,z=None,col=True):
    """[s0,s1] 뒤에 방을 채우고 [(s0,s1,불빛)] 을 돌려준다. 모퉁이에서는 옆 벽을 뚫지 않게 조금 짧다"""
    s1=E.L if s1 is None else s1; r,p=lights(E.b,f,f'{E.i}{s0:.1f}{seed}',prob); full=s1; a=s0+(0 if s0>.01 else 6.2 if E.c0 else .24); out=[(s0,a,(0,.5))] if a>s0+1 else []; s1-=.24 if s1>E.L-.01 else 0; n=max(1,round((s1-a)/6.4)); w=(s1-a)/n; KS=list(kinds or ROOMS); W=[ROOMS[k][2] for k in KS]
    if s1-a<1.5: return [(s0,full,(0,.5))]
    nom=min((3.2,4.8,6.4,8.),key=lambda q:abs(q-w)); prev=None
    for i in range(n):
        k=r.choices(KS,W)[0] if not(prev=='open' and r.random()<.55) else 'open'; q=lit or (_lit1(r,p) if not(k==prev=='open' and r.random()<.7) else l0); l0=q; prev=k; c=a+w*(i+.5); ol=E.c1 and i==n-1 and full>E.L-.01
        put(room(k,nom,r.randrange(3),depth,ol),E.mx(c,f*FH if z is None else z,y,w/nom),E.b,f,'room',E.u(c),lit=q); put(pcol(),E.mx(a+w*i,f*FH if z is None else z,y),E.b,f,'col',E.u(a+w*i),lit=q) if col and a+w*i>.6 else None; out.append((c-w/2-(.3 if i==0 else 0),c+w/2+(.3 if i==n-1 else 0),q))
    return out
def _litat(R,s): return next((q for a,b,q in R if a-.01<=s<=b+.01),None)
# ---------------------------------------------------------------- 한 변, 한 층
STY={'louver':3.2,'grid':3.2,'cw':1.2,'fins':1.067,'flush':1.2,'panel':1.5,'stone':1.2,'lobby':1.8,'hlines':1.5}
def edge_run(E,f,style='louver',s0=0.,s1=None,y=0.,z=None,rooms_=True,clear=None,lit=None,prob=None,ww=1.65,bandon=True,line='ledge',mat=None,depth=None,nv=16,seed=0,top=None,base=None,period=None,fins=.24,inset=0.,kinds=None,zs=None):
    """변 E 의 [s0,s1] 구간, f 층을 규칙대로 깐다.
    style: louver(세로 핀 창+패널) grid(핀 없는 창+패널) cw(밝은 덮개 유리) fins(촘촘한 핀) flush(평평한 유리+흰 세로판) panel(금속 끝벽) stone(석재 벽) lobby(1층 유리) hlines(가로 덮개만 촘촘한 유리)
    y 앞으로 나온 거리, ww 창 폭, clear=(a,b) 또는 True 맑은 유리 구간(방 없음), line 끝벽 가로선 종류, bandon 가로 띠, depth 방 깊이 제한, nv 변형 수
    period 한 칸 폭(기본 STY. 유리면은 유리 한 장 폭이며 세 장씩 한 물체가 된다), top/base 위아래 자르기(flush 의 마지막 층은 top=4.0, 첫 층은 base=0). zs 는 panel·stone 의 가로 줄눈 높이 목록(층 바닥 기준). z 로 바닥 높이를 직접 줄 수 있다"""
    s1=E.L if s1 is None else s1; z=f*FH if z is None else z; b=E.b; r=random.Random(f'{b}{f}{E.i}{style}{s0:.1f}{seed}'); P=period or STY[style]; n=max(1,round((s1-s0)/P)); w=(s1-s0)/n; mt=mat or('k_stone' if style=='stone' else 'k_alu')
    cl=lambda c:clear is True or(clear is not None and clear is not False and clear[0]<=c<=clear[1])
    if style in('panel','stone'):
        q=round(w,1) or w; c0=q if q>.3 else w
        given=zs; zs=ZP if style=='panel' and line=='zp' else ([.0+(.17 if line=='ledge' else .30 if line=='flat' else .12),1.36,2.68,4.0] if style=='panel' else [0,.8,1.6,2.4,3.2,4.0])
        if style=='panel' and line!='zp' and bandon: ledge(E,f,line,z,s0,s1)
        elif style=='panel' and line!='zp': zs=[0]+zs[1:]
        zs=list(given) if given else zs
        if top: zs=[q_ for q_ in zs if q_<top-.05]+[top]
        for i in range(n): c=s0+w*(i+.5); put(panels(c0,1,zs,mt,bond=.5 if style=='stone' else 0),E.mx(c,z,y,w/c0),b,f,'panel',E.u(c))
        return
    segs=[]
    if rooms_ and clear is not True:                                                    # 맑은 유리 구간을 빼고 방을 채움
        kinds=kinds or(('lounge','corr','pantry') if style=='lobby' else None); cuts=[(s0,s1)] if not clear else [(s0,min(clear[0],s1)),(max(clear[1],s0),s1)]
        for a,c in cuts:
            if c-a>1.5: segs+=rooms(E,f,a,c,y-inset,lit,prob,depth,kinds,seed,z)
    if bandon and style in('louver','grid','fins','cw','lobby'):
        h,d=(.42,.30) if style in('louver','grid','fins') else (.36,.16); put_run(E,f,z-(.02 if style!='lobby' else 0),s0,s1,lambda L,a,c:band(L,h if style!='lobby' else .06,d if style!='lobby' else .05,'k_band',a,c),'fin',3.2,y)
    if style in('cw','fins','flush','lobby','hlines'):
        zt=top or(4.38 if style=='flush' else 3.98); zb=base if base is not None else dict(flush=.38,lobby=.04,hlines=0).get(style,.38)
        for a,t,sg in((s0,E.t0,1),(s1,E.t1,-1)):                                         # 모퉁이 마감 기둥(연귀)
            if abs(t)>.05 and(a<.01 if sg>0 else a>E.L-.01): put(cached(('cpost',round(t,3),sg,zb,zt),lambda k:k.ext([(-.27,zb),(.026,zb),(.03,zb+.004),(.03,zt-.004),(.026,zt),(-.27,zt)],-.07,.07,'k_alu2',0 if sg>0 else t,t if sg>0 else 0)),E.mx(a+sg*.07,z,y),b,f,'fin',E.u(a))
        J=set(); j=1+(f%2)+r.randrange(2)                                                 # flush 의 흰 세로판 위치(층마다 엇갈림)
        while style=='flush' and j<n: J.add(j); j+=r.choice([3,3,3,4])
        j=0
        while j<n:
            nc=min(3,n-j); c=s0+w*(j+nc/2); L=_litat(segs,c) or (0,.5); q=round(w*nc,1); v=r.randrange(nv); g='k_clear' if cl(c) else 'k_glass'; kw=dict(top=top,base=base,ends='one' if j else 'full')
            if style=='cw': me=curtain(q,nc,v,g,**kw)
            elif style=='fins': me=finwall(q,nc,v,g,**kw)
            elif style=='hlines': me=hlines(q,nc,v,g,**kw)
            elif style=='flush': me=flush(q,nc,tuple(i for i in range(nc) if j+nc-i in J),v,g,**kw)
            else: me=glazing(q,nc,'lobby',v,g,vcap=(.06,.06,'k_mull'),hcap=(.05,.045,'k_mull'),blinds=0,opens=0,**kw)
            put(me,E.mx(c,z,y,w*nc/q),b,f,'bay',E.u(c),lit=L); j+=nc
        return
    for i in range(n):
        c=s0+w*(i+.5); v=r.randrange(nv); g='k_clear' if cl(c) else 'k_glass'; L=_litat(segs,c) or (0,.5); q=round(w,1); sx=w/q
        if style in('louver','grid'):
            pw=(q-ww)/2; put(window(ww,v,g,fins if style=='louver' else 0),E.mx(c,z,y,sx),b,f,'bay',E.u(c),lit=L)
            for e in(-1,1) if i==0 or i==n-1 else ():                                     # 양끝 반쪽 패널
                if (i==0 and e<0) or(i==n-1 and e>0): put(panels(pw,1,ZP,mt),E.mx(c+e*(ww+pw)/2*sx,z,y,sx),b,f,'panel',E.u(c))
            if i<n-1: put(panels(q-ww,2,ZP,mt),E.mx(c+w/2,z,y,sx),b,f,'panel',E.u(c+w/2))
# ---------------------------------------------------------------- 큰 부품
def _side(E,s,y0,y1,right=False):
    """변에 직각인 옆면. right=False 면 +s 쪽을 보는 면(왼쪽 벽), True 면 -s 쪽을 보는 면"""
    a,c=(E.p(s,y1),E.p(s,y0)) if not right else (E.p(s,y0),E.p(s,y1)); e=Edge(a,c,E.b,E.u(s),E.u(s)); return e
def frame(E,s0,s1,z0,z1,f,t=.5,d=.35,mat='k_warm',back=-.12,seg=1.6,u=None):
    """앞으로 나온 금속 테두리(여러 창·층을 묶는 틀). t 테 두께, d 돌출, back 안쪽으로 들어가는 깊이. s0..z1 은 바깥 치수"""
    b=E.b; D=d-back
    def bar(L,vert):                                                                # 앞면, 안쪽 면, 바깥 면 세 판을 줄눈으로 나눈 막대
        def fn(k):
            n=max(1,round(L/seg)); g=.007; k.b(-L/2+.02,L/2-.02,back,d-.03,-t/2+.02,t/2-.02,'k_seal')
            for i in range(n):
                a,c=-L/2+L*i/n+g*(i>0),-L/2+L*(i+1)/n-g*(i<n-1); k.at(); k.cas(a,c,-t/2,t/2,d,mat,.02)
                for sg in(1,-1): k.at(Matrix.Translation((0,back+D/2,sg*t/2))@Matrix.Rotation(sg*math.pi/2,4,'X')); k.cas(a,c,-D/2+(.0 if sg<0 else .012),D/2-(.012 if sg<0 else 0),0,mat,.018)
            for sg in(1,-1): k.at(Matrix.Translation((sg*L/2,back+D/2,0))@Matrix.Rotation(-sg*math.pi/2,4,'Z')); k.cas(-D/2+(.012 if sg>0 else 0),D/2-(0 if sg>0 else .012),-t/2+.004,t/2-.004,0,mat,.018)
            k.at()
        return cached(('bar',round(L,2),t,d,back,mat,vert),fn,origin='')
    w=s1-s0; h=z1-z0-2*t; R=Matrix.Rotation(math.pi/2,4,'Y'); c=(s0+s1)/2
    for z in(z0+t/2,z1-t/2): put(bar(w,0),E.mx(c,z),b,f,'panel',E.u(c) if u is None else u)
    for s in(s0+t/2,s1-t/2): put(bar(h,1),E.mx(s,(z0+z1)/2)@R,b,f,'panel',E.u(s) if u is None else u)
def railing(L,h=1.1,rails=5,glass=False):
    """스테인리스 난간: 기둥 1.2 m 간격, 가로대, 손잡이"""
    def fn(k):
        n=max(1,round(L/1.2))
        for i in range(n+1): x=-L/2+.03+(L-.06)*i/n; k.cb(x-.02,x+.02,-.006,.006+.01,0,h-.03,'k_sus',.002); k.cb(x-.05,x+.05,-.05,.05,0,.012,'k_sus',.003)
        k.rod((-L/2,0,h),(L/2,0,h),.024,M['k_sus'],10)
        if glass: k.pane(-L/2+.04,L/2-.04,.08,h-.08,.012,'k_rail')
        else:
            for j in range(rails): k.rod((-L/2,0,.12+(h-.25)*j/(rails-1)),(L/2,0,.12+(h-.25)*j/(rails-1)),.009,M['k_sus'],6)
    return cached(('rail',round(L,2),h,rails,glass),fn,True,'')
def soffit(w,d,mat='k_sof',nx=None,ny=None,lamps=1):
    """처마 밑판(아래를 봄): 패널 분할 + 매입등. 원점은 가운데, z=0 이 밑면"""
    nx=nx or max(1,round(w/1.6)); ny=ny or max(1,round(d/.8))
    def fn(k):
        F=Matrix.Rotation(-math.pi/2,4,'X'); k.at(F); k.pane(-w/2,w/2,-d/2,d/2,-.02,'k_seal')
        for i in range(nx):
            for j in range(ny): k.cas(-w/2+w*i/nx+.005,-w/2+w*(i+1)/nx-.005,-d/2+d*j/ny+.005,-d/2+d*(j+1)/ny-.005,0,mat,.02,.003)
        k.at(); r=.075
        for i in range(nx):
            for j in range(ny):
                if lamps and (i+j*2)%(3 if lamps==1 else 2)==0: x,y=-w/2+w*(i+.5)/nx,-d/2+d*(j+.5)/ny; k.lathe((x,y,-.004),[(r,0),(r+.022,-.003),(r+.022,.004)],M['k_white'],16); k.add([(x+r*math.cos(-6.283*q/14),y+r*math.sin(-6.283*q/14),-.003) for q in range(14)],[tuple(range(14))],'k_lamp')
    return cached(('sof',round(w,2),round(d,2),mat,nx,ny,lamps),fn,origin='')
def put_soffit(E,s0,s1,y0,y1,z,f,mat='k_sof',lamps=1,seg=6.4):
    n=max(1,round((s1-s0)/seg)); w=(s1-s0)/n
    for i in range(n): c=s0+w*(i+.5); put(soffit(w,abs(y1-y0),mat,lamps=lamps),E.mx(c,z,(y0+y1)/2),E.b,f,'soffit',E.u(c),lg='city')
def floor_tiles(w,d,mat='k_pave',t=.6):
    def fn(k):
        k.b(-w/2,w/2,-d/2,d/2,-.05,-.006,'k_seal'); nx,ny=max(1,round(w/t)),max(1,round(d/t))
        for i in range(nx):
            for j in range(ny): k.cb(-w/2+w*i/nx+.003,-w/2+w*(i+1)/nx-.003,-d/2+d*j/ny+.003,-d/2+d*(j+1)/ny-.003,-.04,0,mat,.003)
    return cached(('tile',round(w,2),round(d,2),mat,t),fn,origin='')
def terrace(E,s0,s1,f0,nf=2,depth=3.4,col=1,t=.5,mat='k_warm',furn=True,lit=None):
    """여러 층을 파낸 테라스: 테두리, 층마다 보·바닥 타일·난간·천장등, 뒤의 유리벽과 방, 앞 기둥 col 개. s0,s1 은 바깥 치수"""
    b=E.b; z0=f0*FH; z1=z0+nf*FH; frame(E,s0,s1,z0-.02,z1+.02,f0,t,.32,mat); a,c=s0+t,s1-t; w=c-a; m=(a+c)/2; bk=E.sub(a,c,-depth); bk.c0=bk.c1=False
    for i in range(nf):
        f=f0+i; z=f*FH; zf=z+(t if i==0 else .35); zc=z+FH-(t if i==nf-1 else .15)
        put(floor_tiles(w,depth-.1),E.mx(m,zf,-depth/2-.0),b,f,'slab',E.u(m)); put_soffit(E,a,c,-depth,-.02,zc,f,lamps=1)
        if i:
            put(cached(('beam',round(w,2),mat),lambda k:[k.cb(-w/2,w/2,-.42,-.06,-.14,.36,mat,.006)]),E.mx(m,z,0),b,f,'slab',E.u(m))
        nr=col+1
        for q in range(nr): g=w/nr; put(railing(g-(.62 if col else .04)),E.mx(a+g*(q+.5),zf,-.2),b,f,'rail',E.u(m))
        for q in(0,1): e=_side(E,a if q==0 else c,-depth,-.1,q==1); put(panels(depth-.1,3,[zf-z-.02,1.7,2.9,zc-z+.02],mat),e.mx(e.L/2,z),b,f,'panel',E.u(m))
        rs=[(.36,.86,'f'),(.86,2.55,'v'),(2.55,3.2,'f'),(3.2,zc-z+.02,'s')]; n=max(1,round(w/3.2)); L=lit or _lit1(*lights(b,f,f'ter{s0:.0f}',.7))
        for q in range(n): g=w/n; put(glazing(round(g,2),3,rs,q,vcap=(.05,.05,'k_mull'),blinds=.2,opens=0),bk.mx(g*(q+.5),z,0,g/round(g,2)),b,f,'bay',E.u(m),lit=L)
        kn='lounge' if i%2==0 else 'pantry'; nom=min((3.2,4.8,6.4,8.),key=lambda q:abs(q-w)); put(room(kn,nom,i%3,3.4),bk.mx(w/2,z,0,w/nom),b,f,'room',E.u(m),lit=L)
        if furn:
            F=furniture(); r=random.Random(f'{b}{f}{s0}')
            for q in range(max(1,int(w//2.6))): put(F[r.randrange(len(F))],E.mx(a+1.2+q*2.6+r.uniform(-.2,.2),zf,-1.5+r.uniform(-.4,.2)),b,f,'rail',E.u(m))
    for q in range(col): x=a+w*(q+1)/(col+1); put(column(.62,nf*FH-2*t,base=0,mat=mat),E.mx(x,z0+t,-.36),b,f0,'col',E.u(x))
def furniture():
    """테라스·옥상 가구: 화분대, 긴 의자, 원탁과 의자"""
    def pl(k):
        k.cb(-.8,.8,-.25,.25,0,.5,'k_conc',.012); r=random.Random(3)
        for i in range(160): a,q=r.random()*6.28,r.random(); c=Vector((r.uniform(-.72,.72),r.uniform(-.2,.2),.5+q*.55)); u=Vector((math.cos(a),math.sin(a),r.uniform(.2,1.2))).normalized()*.11; v=u.orthogonal().normalized()*.035; k.quad([c-u,c-v,c+u,c+v],'k_leaf')
    def be(k):
        for i in range(5): k.cb(-.8,.8,-.22+i*.09,-.14+i*.09,.40,.44,'k_deck',.004)
        for x in(-.6,.6): k.cb(x-.03,x+.03,-.2,.2,0,.40,'k_steel',.004)
    def ta(k):
        k.cyl((0,0,.71),.42,.025,M['k_white'],24); k.cyl((0,0,0),.03,.71,M['k_steel'],10); k.cyl((0,0,0),.24,.015,M['k_steel'],20)
        for a in(0.3,2.4,4.5): x,y=.72*math.cos(a),.72*math.sin(a); k.cb(x-.2,x+.2,y-.2,y+.2,.42,.45,'k_steel',.006); [k.rod((x+i*.17,y+j*.17,0),(x+i*.16,y+j*.16,.42),.011,M['k_steel'],6) for i in(-1,1) for j in(-1,1)]; k.cb(x-.2,x+.2,y+.17*(1 if y>0 else -1)-.012,y+.17*(1 if y>0 else -1)+.012,.5,.82,'k_steel',.005)
    if 'k_leaf' not in M: m=mat('k_leaf','#4d6b2f',.6); N,p=nt(m); N.t.links.new(N.mix(N.n('ShaderNodeNewGeometry').outputs['Random Per Island'],hexc('#3b5a24'),hexc('#7d9544')),p.inputs['Base Color'])
    return [cached(('f_pl',),pl,origin=''),cached(('f_be',),be,origin=''),cached(('f_ta',),ta,True,'')]
def color_box(E,s0,s1,z0,z1,d=1.4,mat='k_blue',f=0,mod=1.2,back=-.3,side=True,rows=None):
    """색 상자: 큰 금속 패널로 싼 앞으로 나온 상자(앞, 양옆, 밑, 위). 판 하나가 물체 하나라 날아와 붙는다. d 돌출, mod 패널 폭"""
    b=E.b; w=s1-s0; h=z1-z0; nx=max(1,round(w/mod)); H=rows or [h/max(1,round(h/1.25))]*max(1,round(h/1.25)); g=.007; D=d-back; pn=lambda a,c:cached(('cbx',round(a,2),round(c,2),mat),lambda k:k.cas(-a/2,a/2,-c/2,c/2,0,mat,.03,.005))
    put(cached(('cbc',round(w,2),round(h,2),round(D,2)),lambda k:k.b(-w/2+.05,w/2-.05,back,d-.05,.05,h-.05,'k_seal')),E.mx((s0+s1)/2,z0),b,f,'box',E.u(s0)); z=z0
    for hh in H:
        for i in range(nx): s=s0+w*(i+.5)/nx; put(pn(w/nx-2*g,hh-2*g),E.mx(s,z+hh/2,d),b,f,'box',E.u(s))
        if side:
            for q in(0,1): e=_side(E,s0 if q==1 else s1,back,d-.036,q==1); put(pn(e.L-2*g,hh-2*g),e.mx(e.L/2,z+hh/2),b,f,'box',E.u(s0 if q else s1))
        z+=hh
    R=Matrix.Rotation(-math.pi/2,4,'X')
    for i in range(nx): s=s0+w*(i+.5)/nx; put(pn(w/nx-2*g,D-.036-2*g),E.mx(s,z0,back+(D-.036)/2)@R,b,f,'box',E.u(s)); put(pn(w/nx-2*g,D-.036-2*g),E.mx(s,z1,back+(D-.036)/2)@R.inverted(),b,f,'box',E.u(s))
def column(w=.9,h=4.,base=.42,mat='k_alu',row=1.4):
    """네모 기둥: 화강석 밑동 + 금속 패널 마감(가로 줄눈). 원점은 바닥"""
    def fn(k):
        z=0
        if base: k.cb(-w/2-.012,w/2+.012,-w/2-.012,w/2+.012,0,base,'k_gran',.006); z=base+.01
        k.b(-w/2+.02,w/2-.02,-w/2+.02,w/2-.02,z,h,'k_seal'); n=max(1,round((h-z)/row))
        for j in range(n):
            for q in range(4): k.at(Matrix.Rotation(q*math.pi/2,4,'Z')); k.cas(-w/2+.004,w/2-.004,z+(h-z)*j/n+.006,z+(h-z)*(j+1)/n-.006,w/2,mat,.018,.004)
        k.at()
    return cached(('col',w,round(h,2),base,mat),fn,origin='')
def round_col(r=.42,h=6.,mat='k_alu2',row=2.4,r2=None,base=True):
    """둥근 금속 기둥(가로 이음, 밑동 고리). 기울이려면 put 의 행렬에 회전을 곱한다"""
    def fn(k):
        n=max(1,round(h/row))
        for j in range(n): a,c=h*j/n,h*(j+1)/n; rr=lambda z:r+((r2 or r)-r)*z/h; k.lathe((0,0,0),[(rr(a)-.012,a),(rr(a),a+.012),(rr(c),c-.012),(rr(c)-.012,c)],M[mat],40)
        if base: k.lathe((0,0,0),[(r+.06,0),(r+.06,.05),(r+.02,.07),(r-.02,.07)],M['k_sus'],40)
    return cached(('rcol',r,round(h,2),mat,r2,base),fn,True,'')
def door(w=3.6,h=2.45,leaf=2,var=0,H=3.98):
    """자동문 한 벌: 두 짝 유리문, 세로 손잡이, 옆 고정창, 위 채광창, 문턱 매트. 원점은 바닥"""
    def fn(k):
        lw=1.0; y=-.1; hw=w/2; z=.02
        for x in(-hw+.035,-lw-.03,lw+.03,hw-.035): k.cb(x-.035,x+.035,y-.12,y+.05,0,H,'k_mull',.004)
        for zz in(h,3.05,H-.03): k.cb(-hw,hw,y-.115,y+.045,zz-.03,zz+.03,'k_mull',.004)
        k.cb(-lw-.06,lw+.06,y-.02,y+.16,h-.02,h+.13,'k_frame',.006); k.cb(-.12,.12,y+.16,y+.19,h+.03,h+.08,'k_dark',.004)                # 구동부와 감지기
        for sg in(-1,1):
            a,c=sorted((sg*.006,sg*lw)); k.ring(a,c,z,h-.03,.045,y-.03,y+.01,'k_sus'); k.pane(a+.045,c-.045,z+.045,h-.075,y-.01,'k_clear'); x=sg*.11
            k.rod((x,y+.07,.75),(x,y+.07,1.75),.016,M['k_sus'],10); [k.rod((x,y+.01,q),(x,y+.07,q),.009,M['k_sus'],8) for q in(.85,1.65)]; k.pane(a+.05,c-.05,1.18,1.22,y-.006,'k_white')
            a,c=sorted((sg*(lw+.065),sg*(hw-.07))); (k.pane(a,c,.05,h-.03,y,'k_clear') if c-a>.05 else 0)
        k.pane(-hw+.07,hw-.07,h+.03,3.02,y,'k_glass'); k.pane(-hw+.07,hw-.07,3.08,H-.06,y,'k_span'); k.cb(-lw,lw,y-1.2,y+1.1,-.01,.012,'k_flash',.004); k.b(-lw+.05,lw-.05,y-1.15,y+1.05,.012,.016,'k_dark')
    return cached(('door',w,h,leaf,H),fn,True,'')
def canopy(E,s,w=6.,d=3.,z=3.3,f=0,mat='k_alu',cols=2,t=.38):
    """출입구 캐노피: 금속 패널 테, 밑판과 매입등, 둥근 기둥"""
    def fn(k):
        k.b(-w/2+.03,w/2-.03,0,d-.03,.03,t-.03,'k_seal'); n=round(w/1.5); k.at()
        for i in range(n): k.cas(-w/2+w*i/n+.006*(i>0),-w/2+w*(i+1)/n-.006*(i<n-1),0,t,d,mat,.03)
        for sg in(1,-1):
            k.at(Matrix.Translation((sg*w/2,d/2,0))@Matrix.Rotation(-sg*math.pi/2,4,'Z')); [k.cas(-d/2+d*i/2+.006,-d/2+d*(i+1)/2-.006,0,t,0,mat,.03) for i in(0,1)]
        k.at(); k.ext([(0,t-.02),(d-.04,t-.05),(d-.04,t+.002),(d+.004,t+.002),(d+.004,t+.02),(d-.05,t+.02),(d-.05,t-.02),(0,t+.01)],-w/2,w/2,'k_flash')
    put(cached(('cano',w,d,mat,t),fn),E.mx(s,z),E.b,f,'soffit',E.u(s)); put(soffit(w-.04,d-.04,lamps=2),E.mx(s,z+.001,d/2),E.b,f,'soffit',E.u(s),lg='city')
    for i in range(cols): x=s-w/2+.45+(w-.9)*i/max(1,cols-1); put(round_col(.13,z,'k_alu2',3.),E.mx(x,0,d-.4),E.b,f,'col',E.u(x))
def inset(P,m):
    """외곽선을 안쪽으로 m 만큼 줄인다"""
    EE=edges(P); n=len(EE); o=[]
    for i in range(n):
        a,c=EE[i-1],EE[i]; p=c.p0; q=(a.n+c.n); q=q/max(1+float(a.n@c.n),.25); o.append(tuple(p-q*m))
    return o
def slab(P,z,b='B',f=0,m=.2,t=.35,mat='k_conc',top=None):
    """층 바닥판(외벽 안쪽 m 까지). 원점은 평면 가운데"""
    k=Kit(); Q=inset(P,m); k.prism(Q,0,t,M[mat],M[top or mat]); c=np.mean(P,0); me=k.mesh(f'k_slab_{b}{f}',origin='');
    for v in me.vertices: v.co.x-=c[0]; v.co.y-=c[1]
    return put(me,Matrix.Translation((c[0],c[1],z)),b,f,'slab',.5)
def core(P,b='B',f=0,m=7.2,mat='k_dark',z=None):
    """방 뒤를 막는 어두운 속통"""
    Q=inset(P,m); A=sum(Q[i][0]*Q[(i+1)%len(Q)][1]-Q[(i+1)%len(Q)][0]*Q[i][1] for i in range(len(Q)))/2
    if A<8: return None
    k=Kit(); k.prism(Q,.36,FH-.02,M[mat]); c=np.mean(P,0); me=k.mesh(f'k_core_{b}{f}',origin='')
    for v in me.vertices: v.co.x-=c[0]; v.co.y-=c[1]
    return put(me,Matrix.Translation((c[0],c[1],f*FH if z is None else z)),b,f,'core',.5)
# ---------------------------------------------------------------- 옥상
def parapet(E,z,f,h=1.75,mat='k_alu',seg=3.2,y=0.,bandon=True):
    """옥상 난간벽: 아래 가로 띠, 패널 두 단, 위 덮개, 안쪽 면"""
    if bandon: put_run(E,f,z-.02,0,E.L,lambda L,a,c:band(L,.30,.16,'k_band',a,c),'roof',seg,y)
    zz=.30 if bandon else 0; n=max(1,round(E.L/seg)); w=E.L/n
    for i in range(n): c=w*(i+.5); q=round(w,1); put(panels(q,max(1,round(q/1.05)),[zz,zz+(h-zz)*.55,h],mat),E.mx(c,z,y,w/q),E.b,f,'roof',E.u(c))
    put_run(E,f,z,0,E.L,lambda L,a,c:cached(('cop',round(L,3),h,mat,round(a,3),round(c,3)),lambda k:k.ext([(-.36,h-.08),(-.35,h-.08),(-.35,h-.004),(.012,h-.004),(.012,h-.07),(.02,h-.07),(.024,h-.066),(.024,h+.028),(.018,h+.034),(-.352,h+.012),(-.36,h+.004)],-L/2+.004,L/2-.004,'k_alu2',a,c)),'roof',seg,y)
    put_run(E,f,z,0,E.L,lambda L,a,c:cached(('pin',round(L,3),h,round(a,3),round(c,3)),lambda k:k.ext([(-.34,0),(-.16,0),(-.16,h-.01),(-.34,h-.01)],-L/2,L/2,'k_conc',a,c)),'roof',12.,y)
def mast(h=3.2): return cached(('mast',h),lambda k:(k.cyl((0,0,0),.05,.3,M['k_galv'],10),k.cyl((0,0,.3),.022,h*.6,M['k_galv'],8,.014),k.cyl((0,0,.3+h*.6),.009,h*.4,M['k_sus'],6,.002)),True,'')
def vent():
    def fn(k): k.cb(-.5,.5,-.5,.5,0,.7,'k_galv',.01); k.cb(-.62,.62,-.62,.62,.86,.93,'k_galv',.01); [k.cb(-.52,.52,.5-.0,.53,.08+i*.1,.12+i*.1,'k_steel',.003) for i in range(6)]; [k.b(x-.02,x+.02,y-.02,y+.02,.7,.87,'k_galv') for x in(-.4,.4) for y in(-.4,.4)]
    return cached(('vent',),fn,origin='')
def cooling(w=3.,d=2.6,h=2.7):
    """냉각탑: 루버 옆면, 위 송풍구와 팬, 다리, 사다리"""
    def fn(k):
        for x in(-w/2+.1,w/2-.1):
            for y in(-d/2+.1,d/2-.1): k.cb(x-.06,x+.06,y-.06,y+.06,0,.4,'k_steel',.004)
        k.b(-w/2+.08,w/2-.08,-d/2+.08,d/2-.08,.4,h,'k_dark'); k.cb(-w/2,w/2,-d/2,d/2,h-.5,h,'k_galv',.012); k.cb(-w/2,w/2,-d/2,d/2,.38,.55,'k_galv',.012)
        for q in range(4):
            L=(w if q%2==0 else d); e=(d if q%2==0 else w)/2; k.at(Matrix.Rotation(q*math.pi/2,4,'Z')); n=int((h-1.1)/.11); [k.cb(x-.03,x+.03,e-.05,e,.5,h-.45,'k_galv',.004) for x in(-L/2+.03,0,L/2-.03)]
            for j in range(n): z=.6+j*.11; k.add([(-L/2+.05,e-.06,z+.075),(L/2-.05,e-.06,z+.075),(L/2-.05,e-.005,z),(-L/2+.05,e-.005,z)],[(0,3,2,1),(0,1,2,3)],'k_galv')
        k.at(); r=min(w,d)*.36; k.lathe((0,0,h),[(r+.1,0),(r,.12),(r,.42),(r+.03,.45),(r+.03,.47),(r-.02,.47),(r-.03,.1)],M['k_galv'],32); k.cyl((0,0,h+.1),r-.03,.01,M['k_dark'],24); k.cyl((0,0,h+.15),.14,.16,M['k_steel'],12)
        for i in range(6): k.at(Matrix.Translation((0,0,h+.24))@Matrix.Rotation(i*math.pi/3,4,'Z')@Matrix.Rotation(.35,4,'X')); k.b(.1,r-.06,-.12,.12,-.006,.006,'k_steel')
        k.at()
        for i in range(8): a=i*math.pi/4; k.rod((0,0,h+.46),((r+.01)*math.cos(a),(r+.01)*math.sin(a),h+.46),.007,M['k_steel'],5)
        for x in(-.2,.2): k.rod((w/2+.12,x,.1),(w/2+.12,x,h+.7),.016,M['k_steel'],6)
        for i in range(9): k.rod((w/2+.12,-.2,.35+i*.3),(w/2+.12,.2,.35+i*.3),.01,M['k_steel'],6)
    return cached(('cool',w,d,h),fn,True,'')
def screen(E,z,H=3.6,f=12,seg=3.2,brace=True,mat='k_steel',pitch=.15):
    """설비 가림 루버: 가로 날개, 기둥, 대각 버팀대"""
    n=max(1,round(E.L/seg)); w=E.L/n
    def fn(k,q=round(w,1)):
        k.b(-q/2,-q/2+.08,-.14,-.02,0,H,mat); k.b(q/2-.08,q/2,-.14,-.02,0,H,mat); k.b(-.04,.04,-.12,-.04,0,H,mat); [k.b(-q/2,q/2,-.14,-.02,a-.05,a+.05,mat) for a in(.1,H-.05)]
        for i in range(int((H-.1)/pitch)): a=.1+i*pitch; k.add([(-q/2,-.02,a+.07),(q/2,-.02,a+.07),(q/2,.05,a),(-q/2,.05,a),(-q/2,-.025,a+.055),(q/2,-.025,a+.055),(q/2,.045,a-.012),(-q/2,.045,a-.012)],[(0,3,2,1),(4,5,6,7),(3,7,6,2),(0,1,5,4)],mat)
        if brace: k.rod((0,-.2,H-.2),(0,-2.2,.05),.06,M[mat],8); k.rod((-q/2+.04,-.1,.2),(q/2-.04,-.1,H-.3),.035,M[mat],6)
    for i in range(n): put(cached(('scr',round(w,1),H,brace,mat,pitch),fn),E.mx(w*(i+.5),z,0,w/round(w,1)),E.b,f,'roof',E.u(w*(i+.5)))
def pv(mx,nx=4,ny=3,b='B',f=12,tilt=8.,h=3.,cell=(4.2,3.4),u=.5):
    """태양광 철골 차양: 기둥·보·도리 위에 모듈. 로컬 x 로 nx 칸, y 로 ny 칸. mx 는 첫 칸 모서리의 옥상 바닥 위치, 북쪽(+y)이 높다. 칸 하나가 물체 하나"""
    W,D=cell; t=math.radians(tilt); sl=Matrix.Rotation(t,4,'X')
    def tb(k):
        k.at(sl); mw,md=W/4,D/2
        for i in range(4):
            for j in range(2):
                a,c,p,q=i*mw+.01,(i+1)*mw-.01,j*md+.01,(j+1)*md-.01; k.cb(a,c,p,q,.10,.138,'k_pvf',.002); k.quad([(a+.022,p+.022,.1385),(c-.022,p+.022,.1385),(c-.022,q-.022,.1385),(a+.022,q-.022,.1385)],'k_pv',[(0,0),(6,0),(6,10),(0,10)]); k.quad([(a+.02,q-.02,.0995),(c-.02,q-.02,.0995),(c-.02,p+.02,.0995),(a+.02,p+.02,.0995)],'k_white')
        for y in(.35,md-.35,md+.35,D-.35): k.cb(0,W,y-.03,y+.03,.02,.10,'k_galv',.003)
        for x in(0,W/2): k.cb(x-.06,x+.06,0,D,-.16,.02,'k_steel',.004)
        k.at()
    me=cached(('pvt',W,D,tilt),tb,origin='')
    for i in range(nx):
        for j in range(ny): put(me,mx@Matrix.Translation((i*W,j*D*math.cos(t),h+j*D*math.sin(t))),b,f,'pv',u)
    for i in range(nx+1):
        for j in range(ny+1):
            if j%2 and j<ny: continue
            hh=h+j*D*math.sin(t)-.14; put(cached(('pvp',round(hh,2)),lambda k:(k.cb(-.07,.07,-.07,.07,.02,hh,'k_steel',.005),k.cb(-.18,.18,-.18,.18,0,.025,'k_galv',.004),k.cb(-.3,.3,-.3,.3,-.12,.0,'k_conc',.01)),origin=''),mx@Matrix.Translation((min(max(i*W,.06),nx*W-.06),j*D*math.cos(t),0)),b,f,'pv',u)
def walkway(E,s0,s1,y,z,f=12,w=1.2):
    """옥상 점검로: 데크 널 + 난간"""
    L=s1-s0; put(cached(('walk',round(L,1),w),lambda k:[k.cb(-L/2,L/2,-w/2+i*.14,-w/2+i*.14+.132,.06,.09,'k_deck',.004) for i in range(int(w/.14))]+[k.cb(x-.03,x+.03,-w/2,w/2,0,.06,'k_steel',.003) for x in np.arange(-L/2+.3,L/2,1.2)],origin=''),E.mx((s0+s1)/2,z,y),E.b,f,'roof',E.u(s0)); put(railing(L,1.1,3),E.mx((s0+s1)/2,z+.09,y-w/2),E.b,f,'rail',E.u(s0))
def roof(P,z,b='B',f=12,sedum=True,m=.3,t=.12):
    """옥상 바닥: 방수층, 자갈·초화 띠, 배수구"""
    slab(P,z-.35+t,b,f,m,.35,'k_roof'); EE=edges(P,b); r=random.Random(7)
    for E in EE:
        if E.L<9: continue
        if sedum: L=E.L-5; put(cached(('sed',round(L,1)),lambda k:(k.cb(-L/2,L/2,-3.2,-1.2,0,.12,'k_galv',.006),k.b(-L/2+.03,L/2-.03,-3.17,-1.23,.1,.17,'k_sedum')),origin=''),E.mx(E.L/2,z+t),b,f,'roof',E.u(E.L/2))
        for i in range(int(E.L//10)): s=5+i*10; put(cached(('drain',),lambda k:(k.lathe((0,0,0),[(.16,0),(.16,.015),(.12,.02),(.10,.09),(.03,.11),(.001,.11)],M['k_flash'],16)),True,''),E.mx(s,z+t,-.7),b,f,'roof',E.u(s)); put(mast(3.),E.mx(s+1.,z+1.7,-.25),b,f,'roof',E.u(s))
# ---------------------------------------------------------------- 견본
def build(open_floors=()):
    """폭 30 m, 5개 층 견본: 세 가지 외벽, 유리 상자, 테라스, 색 상자, 끝벽, 필로티, 옥상"""
    mats(); P=[(0,0),(30,0),(30,16),(0,16)]; b='B'; EE=edges(P,b); S,Ea,No,We=EE; We.c1=False; S.c0=S.c1=False; top=20.; q=[(6.4,0),(30,0),(30,16),(6.4,16)]
    for f in range(5): slab(P if f else q,f*FH,b,f); core(P if f else [(8,0),(30,0),(30,16),(8,16)],b,f,mat='k_dark' if f else 'k_alu2')
    # 1층: 필로티와 처마, 유리 로비, 문과 캐노피
    put_soffit(S,0,6.4,-15.8,-.1,3.62,0); [put(column(.9,3.62),S.mx(x,0,y),b,0,'col',0) for x in(.7,5.2) for y in(-.8,-8,-15.2)]
    lo=_side(S,6.4,-16,0,True); edge_run(lo,0,'lobby',0,9.6,bandon=False,depth=4.); edge_run(lo,0,'lobby',9.6,16,bandon=False,rooms_=False); edge_run(S,0,'lobby',6.4,13.6); edge_run(S,0,'lobby',17.2,20.8); put(door(3.6),S.mx(15.4,0),b,0,'bay',.5); put(room('corr',3.2,1),S.mx(15.4,0,0,3.6/3.2),b,0,'room',.5,lit=(1.1,.4)); canopy(S,15.4,6.4,3.2,3.3)
    edge_run(S,0,'panel',0,6.4,z=0.,bandon=False,line='flat') if 0 else [put_run(E_,0,3.62,a_,c_,lambda L,a,c:flatband(L,.36,'k_alu',a,c),'panel',1.6) for E_,a_,c_ in((S,0,6.4),(We,0,16),(No,23.6,30))]
    # 가운데 면
    edge_run(S,1,'fins',12.8,20.8); edge_run(S,4,'louver',0,20.8); edge_run(S,3,'louver',0,12.8)
    edge_run(S,2,'grid',9.6,12.8); edge_run(S,1,'grid',9.6,12.8)
    x0,x1=0.,9.6                                                                      # 두 층을 묶은 유리 상자
    for f in(1,2): edge_run(S,f,'cw',x0+.5,x1-.5,y=.9)
    frame(S,x0,x1,4.-.45,12.+.05,1,.5,1.05,'k_alu2',back=0.); put_soffit(S,x0,x1,0.,1.05,3.55,1,'k_alu2',0)
    terrace(S,12.8,20.8,2,2)
    # 오른쪽: 평평한 유리 + 색 상자
    put(panels(.5,1,[0,1.36,2.98,4.0],'k_alu2',y=.1),S.mx(21.05,0),b,0,'panel',.5); [put(panels(.5,1,[0,1.36,2.98,4.0],'k_alu2',y=.1),S.mx(21.05,f*4.),b,f,'panel',.5) for f in range(1,5)]
    for f in range(5): edge_run(S,f,'flush',21.3,30,top=4. if f==4 else None,base=0. if f==0 else None)
    color_box(S,24.6,30.7,15.2,19.7,1.4,'k_blue',3); color_box(S,26.6,30.7,8.3,12.,1.4,'k_green',2); color_box(S,23.6,30.7,3.4,6.,1.4,'k_copper',0)
    # 끝벽: 가로 턱, 세로 띠창
    for E in(We,Ea,No):
        for f in range(5):
            if E is We and f==0: continue
            a=E.L*.62
            edge_run(E,f,'panel',0,a,line='ledge'); edge_run(E,f,'panel',a+1.65,E.L,line='ledge' if f%2 else 'flat'); edge_run(E,f,'cw',a,a+1.65,period=.825,kinds=('corr',),lit=(1.,.5) if f%2 else (.02,.5),y=-.06)
    for E in EE: parapet(E,top,5)
    roof(P,top,b,5); sc=edges([(5,5),(17,5),(17,12),(5,12)],b); [screen(E,top+.12,3.4,5) for E in sc]; [put(cooling(),Matrix.Translation((x,8.5,top+.12)),b,5,'roof',.5) for x in(7.5,11,14.5)]; pv(Matrix.Translation((18.6,3.5,top+.12)),2,3,b,5); walkway(S,2,16,-4.2,top+.12,5); put(vent(),Matrix.Translation((3,9,top+.12)),b,5,'roof',.5)
    if not os.environ.get('SOLO'): neighbour()
def neighbour():
    """시험용: 유리에 비칠 맞은편 건물과 나무(카메라 뒤쪽)"""
    b='N'; P=[(50,-95),(-22,-95),(-22,-112),(50,-112)]; EE=edges(P,b); E=max(EE,key=lambda e:e.n[1])
    for f in range(9): edge_run(E,f,'louver' if f>2 else 'fins',rooms_=False,nv=2)
    k=MB(); k.b(-22,50,-112,-95.3,0,38,M['k_dark']); k.b(-22.2,50.2,-112,-94.9,36,38.4,M['k_alu']); k.obj('N_body'); put(cached(('gnd',),lambda q:q.quad([(-150,-150,.012),(150,-150,.012),(150,150,.012),(-150,150,.012)],'k_pave'),origin=''),Matrix(),b,0,'land',0); r=random.Random(2); k=MB(); g=mat('k_tree','#3f5a2a',.9)
    for i in range(15): x=-30+i*6+r.uniform(-1.5,1.5); y=-70+r.uniform(-4,4); k.cyl((x,y,0),.12,3,M['k_steel'],6); [k.sph((x+r.uniform(-1.4,1.4),y+r.uniform(-1.4,1.4),4+r.uniform(-1,2.4)),r.uniform(.8,1.5),g,5) for _ in range(6)]
    k.obj('N_trees')
