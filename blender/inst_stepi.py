"""과학기술정책연구원(STEPI) 6층: 미래를 내다보는 관측소. 시스템혁신(기술 별자리)·혁신성장(신기술 전시)·글로벌전략(미래전략 극장). 배치와 사물은 창작"""
from real import *
TAU=2*math.pi
AX=Vector((math.cos(math.radians(-30)),math.sin(math.radians(-30)),0))      # 시간의 문이 나아가는 방향
TCOL=['#4a3cff','#5b3dff','#6f40ff','#8544fb','#9c4bf0','#b655dc','#d064bd','#e67a94','#f39468','#fbb055','#ffc968','#ffe0a0']
# ---------- 재질 ----------
def tex(m,img,sock='Emission Color',e=None):
    N,p=nt(m); t=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeUVMap').outputs[0]); t.image=bpy.data.images.load(I.TX+img,check_existing=True); N.t.links.new(t.outputs[0],p.inputs[sock])
    if e: p.inputs['Emission Strength'].default_value=e
    return t
def brushed(name,col,r0,r1,scale=(3,3,160)):
    """결이 있는 금속: 거칠기를 길게 늘인 노이즈로 흔든다"""
    m=mat(name,col,r0,1); N,p=nt(m); v=N.n('ShaderNodeMapping',Vector=N.n('ShaderNodeTexCoord').outputs['Object'],Scale=scale).outputs[0]; f=N.noise(v,1,3)
    N.t.links.new(N.math('ADD',r0,N.math('MULTIPLY',f,r1-r0)),p.inputs['Roughness']); return m
def agedbrass(name,col,r0,var,sc):
    """손때와 닦인 자국이 있는 황동: 얼룩과 결로 거칠기와 색이 흔들린다"""
    m=mat(name,col,r0,1); N,p=nt(m); v=N.n('ShaderNodeTexCoord').outputs['Object']; a=N.noise(v,sc,6,.62); b=N.noise(N.n('ShaderNodeMapping',Vector=v,Scale=(sc*22,sc*22,sc*2)).outputs[0],1,3); q=N.math('ADD',N.math('MULTIPLY',a,.65),N.math('MULTIPLY',b,.35)); c=hexc(col)
    N.t.links.new(N.math('ADD',r0-var*.5,N.math('MULTIPLY',q,var)),p.inputs['Roughness']); N.t.links.new(N.mix(N.ramp(a,[(.32,0.),(.68,1.)]),tuple(x*.62 for x in c[:3])+(1,),tuple(min(1,x*1.12) for x in c[:3])+(1,)),p.inputs['Base Color']); p.inputs['Metallic'].default_value=.94; return m
def fieldmat():
    """돋보기 안의 바탕: 가운데 높이가 은은히 밝은 남색"""
    m=mat('stepi_field','#0a1030',.9); N,p=nt(m); v=N.n('ShaderNodeTexCoord').outputs['Object']; z=N.n('ShaderNodeSeparateXYZ',i0=v).outputs[2]; q=N.math('ADD',N.math('MULTIPLY',z,.36),N.math('ADD',.5,N.math('MULTIPLY',N.math('SUBTRACT',N.noise(v,1.3,3,.5),.5),.22)))
    c=N.ramp(q,[(.10,'#04061a'),(.38,'#232a66'),(.52,'#1a2054'),(.80,'#060922')]); N.t.links.new(c,p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=.42; return m
def stepi_mats():
    pbr('stepi_floor','terrazzo_tiles',2.4,tint='#454b68',rough=.46,bump=.08,sat=.5,val=1.1); pbr('stepi_wall','white_plaster_02',2.6,tint='#3f5090',rough=.8,bump=.4,val=1.3,sat=.1); pbr('stepi_wal','walnut_veneer',1.4,rough=.6,bump=.4,coat=.15)
    pbr('stepi_velvet','poly_wool_herringbone',.35,tint='#5f3fae',bump=1.4,val=1.35); pbr('stepi_drape','rough_linen',.8,tint='#544692',bump=1,val=.95); pbr('stepi_carpet','wool_boucle',.6,tint='#3a3f78',bump=1.6,val=1.1)
    for n in('stepi_velvet','stepi_drape'): p=M[n].node_tree.nodes['Principled BSDF']; p.inputs['Sheen Weight'].default_value=.6; p.inputs['Sheen Tint'].default_value=(.7,.6,1,1)
    mat('stepi_brass','#ecca90',.24,1); brushed('stepi_bronze','#6b4a2a',.28,.5,(4,160,4)); mat('stepi_gold','#ffc850',.2,1); mat('stepi_copper','#e08a5c',.28,1); mat('stepi_steel','#e2e5ea',.2,1); pbr('stepi_fin','walnut_veneer',1.2,rough=.7,bump=.5,val=.95); pbr('stepi_dkw','walnut_veneer',1.0,rough=.45,bump=.3,val=.5,coat=.3)
    for n,k in(('brass',.86),('gold',.8),('copper',.8),('steel',.82)): M['stepi_'+n].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=k
    mat('stepi_blk','#0a0c16',.12,coat=.6); mat('stepi_matt','#10131f',.55); mat('stepi_night','#0b1026',.9); m=mat('stepi_opal','#ffe6bd',.25,emit=2,coat=.5); N,p=nt(m); f=N.n('ShaderNodeLayerWeight',Blend=.35).outputs['Facing']; N.t.links.new(N.math('SUBTRACT',1.75,N.math('MULTIPLY',f,1.5)),p.inputs['Emission Strength']); mat('stepi_ivory','#e9e2d2',.5)
    for n,c,e in(('w','#ffc97e',5.5),('v','#8d5cff',4.6),('b','#5b86ff',4),('hot','#ffe0ae',6.5),('soft','#ffeccb',3.4),('star','#dfe4ff',14),('fil','#ffc27a',1.9),('dim','#5a3ad8',1.0),('plasma','#c86bff',7)): mat('stepi_l'+n,c,.5,emit=e)
    for i,c in enumerate(TCOL): mat(f'stepi_t{i}',c,.5,emit=6.2 if i<4 else 5.2)
    glass('stepi_glass','#f6f8ff',.012,.003,.004); [setattr(n.inputs[1],'default_value',.4) for n in M['stepi_glass'].node_tree.nodes if n.type=='MATH' and n.operation=='MULTIPLY' and abs(n.inputs[1].default_value-.85)<.01]; m=mat('stepi_port','#05060c',.12,coat=.6); tex(m,'stepi_port.jpg',e=2.2); m=mat('stepi_dawn','#000000',.4); tex(m,'stepi_dawn.jpg',e=2.5)
    m=mat('stepi_wafer','#ffffff',.14,1); k=tex(m,'stepi_port.jpg','Base Color'); m.node_tree.links.new(k.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Emission Color']); m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.3; m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.55
    m=mat('stepi_chart','#ffffff',.2); N,p=nt(m); t=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeUVMap').outputs[0]); t.image=bpy.data.images.load(I.TX+'stepi_chart.jpg',check_existing=True); t.image.colorspace_settings.name='Non-Color'
    k=t.outputs[0]; f=N.noise(N.n('ShaderNodeTexCoord').outputs['Object'],9,6); N.t.links.new(N.mix(k,N.ramp(f,[(.3,'#0c1230'),(.7,'#1b2350')]),hexc('#d9a352')),p.inputs['Base Color']); N.t.links.new(N.math('MULTIPLY',k,.35),p.inputs['Metallic']); N.t.links.new(N.math('ADD',.13,N.math('MULTIPLY',k,.25)),p.inputs['Roughness']); p.inputs['Emission Color'].default_value=hexc('#ffb95e'); N.t.links.new(N.math('MULTIPLY',k,.55),p.inputs['Emission Strength'])
    m=mat('stepi_foil','#e9ae45',.2,1); N,p=nt(m); b=N.n('ShaderNodeBump',Strength=.9,Distance=.01,Height=N.noise(N.n('ShaderNodeTexCoord').outputs['Object'],38,3)); N.t.links.new(b.outputs[0],p.inputs['Normal'])
    m=mat('stepi_cell','#0d1a5a',.1,.4,coat=1)
    for n,c,e in(('hot','#ffd9a0',1.35),('w','#ffc27a',1.35),('v','#7a4df0',1.0),('star','#dfe4ff',6.5)): mat('stepi_h'+n,c,.5,emit=e)                 # 은하 벽, 먼 별: 주인공을 가리지 않게 절반으로
    for i,c in enumerate(TCOL): mat(f'stepi_u{i}',c,.5,emit=1.0)                                                      # 물결 벽
    mat('stepi_udim','#5a3ad8',.5,emit=.10); mat('stepi_uw','#ffc97e',.5,emit=.9); mat('stepi_ring','#ffcf8e',.5,emit=2.3); mat('stepi_edge','#ffcf96',.5,emit=1.1)
    agedbrass('stepi_abrass','#e2b26a',.22,.20,7); agedbrass('stepi_dbrass','#8a6535',.36,.22,9); pbr('stepi_arch','walnut_veneer',1.1,rough=.55,bump=.45,val=1.0,coat=.25); mat('stepi_hopal','#ffdcae',.3,emit=.95,coat=.4); fieldmat(); agedbrass('stepi_rbrass','#f0bf72',.24,.16,5); mat('stepi_rwal','#3a2216',.30,coat=.6); mat('stepi_liq0','#d8740f',.10,emit=.75,coat=.4); mat('stepi_liq1','#5a34d6',.10,emit=.85,coat=.4); mat('stepi_rsteel','#d9dee8',.18,.95); mat('stepi_paper','#f6f2e8',.7); mat('stepi_inkl','#3b3a44',.7)
# ---------- 형태 ----------
def ann(b,c,r0,r1,z0,z1,m,a0=0,a1=TAU,n=96):
    """고리(또는 부채꼴) 판"""
    full=abs(a1-a0-TAU)<1e-6; k=n if full else n+1; vs=[(c[0]+r*math.cos(a),c[1]+r*math.sin(a),z) for a in(a0+(a1-a0)*i/n for i in range(k)) for r,z in((r0,z0),(r1,z0),(r1,z1),(r0,z1))]
    fs=[(i*4+q,((i+1)%k)*4+q,((i+1)%k)*4+(q+1)%4,i*4+(q+1)%4) for i in range(n) for q in range(4)]
    if not full: fs+=[(0,1,2,3),(n*4+3,n*4+2,n*4+1,n*4)]
    b.add(vs,fs,m)
def tube(b,p,r,m,n=6):
    """비틀림 없는 관"""
    p=[Vector(q) for q in p]; L=len(p); u=None; vs=[]
    for i,c in enumerate(p):
        d=(p[min(i+1,L-1)]-p[max(i-1,0)]).normalized()
        if u is None: u=d.orthogonal().normalized()
        u=(u-d*u.dot(d)); u=u.normalized() if u.length>1e-6 else d.orthogonal().normalized(); w=d.cross(u); vs+=[c+(u*math.cos(q*TAU/n)+w*math.sin(q*TAU/n))*r for q in range(n)]
    b.add(vs,[(i*n+q,i*n+(q+1)%n,(i+1)*n+(q+1)%n,(i+1)*n+q) for i in range(L-1) for q in range(n)],m)
def bez(a,b,c,d,n=14): return [Vector(a)*(1-t)**3+Vector(b)*3*t*(1-t)**2+Vector(c)*3*t*t*(1-t)+Vector(d)*t**3 for t in(i/n for i in range(n+1))]
def disc(R,L,r,m,uv=(0,0,1,1),n=96,glow=False,name='disc'):
    """L 행렬의 XY 평면 위 원판(+Z 를 바라봄). 그림을 uv 구역에서 입힌다"""
    q=[(math.cos(i*TAU/n),math.sin(i*TAU/n)) for i in range(n)]; me=bpy.data.meshes.new(name); me.from_pydata([(x*r,y*r,0) for x,y in q],[],[tuple(range(n))]); me.uv_layers.new(name='UVMap').data.foreach_set('uv',[v for x,y in q for v in(uv[0]+(x+1)/2*(uv[2]-uv[0]),uv[1]+(y+1)/2*(uv[3]-uv[1]))])
    me.materials.append(M[m]); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@L
    if glow: o['lg']='glow'
    return o
def fib(n,r,c=(0,0,0),seed=0,j=.06):
    q=R_(seed); o=[]
    for i in range(n): z=1-2*(i+.5)/n; a=i*2.399963; s=math.sqrt(1-z*z); k=r*(1+q.uniform(-j,j)); o.append(Vector((c[0]+k*s*math.cos(a),c[1]+k*s*math.sin(a),c[2]+k*z)))
    return o
def knn(P,k,mx=9.,Q=None):
    A=np.array(P,'f4'); D=np.linalg.norm(A[:,None]-A[None],axis=-1); np.fill_diagonal(D,99); return {tuple(sorted((i,int(j)))) for i in range(len(A)) for j in np.argsort(D[i])[:k] if D[i,j]<mx}
def rods(b,P,E,r,m): [b.cyl(P[i],r,(P[j]-P[i]).length,m,6,axis=P[j]-P[i],cap=False) for i,j in E]
def track(R,x0,x1,y,aims,z=3.2,e=55,ang=34,col=(1,.88,.72)):
    """레일 조명: 보이는 등기구와 실제 빛"""
    b=R.mb(); g=R.mb(); b.b(x0,x1,y-.018,y+.018,z,z+.03,M['r_blk']); [b.cyl((x,y,z+.03),.006,3.57-z,M['r_blk'],8) for x in np.linspace(x0+.2,x1-.2,max(2,int((x1-x0)/2)))]
    for x,t in aims: p=Vector((x,y,z-.1)); d=(Vector(t)-p).normalized(); b.rod((x,y,z),p,.008,M['r_blk'],8); b.cyl(p-d*.07,.038,.15,M['r_blk'],20,axis=d); g.cyl(p+d*.081,.03,.002,M['stepi_lsoft'],16,axis=d); R.spot(tuple(p+d*.1),t,e,ang,col)
    R.out(b,'trk',.002,True); R.out(g,'trkg',0,glow=True)
def fill(R,x0,x1,y0,y1,e,col=(.86,.88,1),z=3.15): R.light((x0+x1)/2,(y0+y1)/2,z,x1-x0,y1-y0,e,col)
def lectern(R,x,y,rot,img):
    L=Matrix.Translation((x,y,0))@Matrix.Rotation(rot,4,'Z'); b=MB(R.F@L); b.cyl((0,0,.02),.2,.018,M['stepi_brass'],48); b.cyl((0,0,.03),.032,.96,M['stepi_brass'],24); b.box((0,0,1.02),(.98,.6,.03),M['stepi_blk'],0,(math.radians(28),'X')); b.obj('lec',.006,True)
    T=Matrix.Translation((0,0,1.02))@Matrix.Rotation(math.radians(28),4,'X')@Matrix.Translation((0,0,.018))@Matrix(((-1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1)))@Matrix.Translation((0,-.035,0)); I.scr(R.F@L@T,(0,0,0),.92,.5175,img,0,0,e=1.6,frame_=False)
def shelf(R,x0,x1,seed=0,y=YW-.02,h=2.9):
    """연구보고서 서가: 황동 기둥, 단마다 간접조명"""
    b=R.mb(); g=R.mb(); r=R_(seed); d=.34; n=max(1,round((x1-x0)/.95)); w=(x1-x0)/n; b.b(x0,x1,y-.02,y,.02,h,M['stepi_matt']); zs=np.linspace(.12,h-.02,8); C=['stepi_matt','r_felt','stepi_ivory','stepi_ivory','stepi_velvet','stepi_wal','stepi_carpet','stepi_brass']
    for z in zs: b.b(x0,x1,y-d,y,z-.018,z+.004,M['stepi_wal'])
    for i in range(n+1): x=x0+i*w; b.b(x-.012,x+.012,y-d-.004,y-d+.02,.02,h,M['stepi_brass']); b.b(x-.008,x+.008,y-d+.02,y,.02,h,M['stepi_matt'])
    for z0,z1 in zip(zs,zs[1:]):
        g.b(x0+.02,x1-.02,y-.05,y-.03,z1-.026,z1-.019,M['stepi_lw'])
        for i in range(n):
            x=x0+i*w+.02; e=x0+(i+1)*w-.02; q=r.random()
            if q<.12: place(r.choice(['ceramic_vase_01','ceramic_vase_03']),R.F,(x+e)/2,y-.18,z0+.004,0,.8); continue
            if q<.2: b.sph(((x+e)/2,y-.18,z0+.13),.11,M['stepi_brass'],14); continue
            e-=r.choice([0,0,.15,.3]); c=r.choice(C)
            while x<e-.03:
                t=r.uniform(.016,.042); H=(z1-z0)*r.uniform(.66,.86); c=c if r.random()<.72 else r.choice(C); b.b(x,min(x+t,e),y-.06-r.uniform(.17,.21),y-.06,z0+.004,z0+H,M[c]); x+=t+.0015
    R.out(b,'shelf',.0015); R.out(g,'shelfg',0,glow=True)
def fins(b,g,x0,x1,y,z0=.1,z1=3.3,m='stepi_wal',lit=5):
    """벽 세로 루버 + 사이사이 빛줄"""
    b.b(x0,x1,y-.012,y,z0,z1,M['stepi_matt'])
    for i,x in enumerate(np.arange(x0+.05,x1,.1)): b.b(x-.02,x+.02,y-.075,y-.012,z0,z1,M[m]) if i%lit else (b.b(x-.026,x+.026,y-.05,y-.012,z0,z1,M['stepi_brass']),g.b(x-.006,x+.006,y-.052,y-.05,z0+.1,z1-.1,M['stepi_lw']))
# ---------- 동작 도구 ----------
ACT={0:12,1:10,2:12}; FRM=[None]                                             # 방마다 한 바퀴 길이(초), 층 좌표계
def here(i):
    """카메라가 방 i 안에 있을 때만 움직인다. 문 너머로 보이는 옆방은 정지 화면의 자세로 멈춰 있다"""
    c=bpy.context.scene.camera; return c is not None and FRM[0] is not None and i==sum((FRM[0].inverted()@c.location).x>x for x in(18,36))
def ck(i,t): return I.lt(t,ACT[i]) if here(i) else 0.
def mv(o,i,fn): I.anim(o,'fn',lambda t:fn(ck(i,t))); return o
def kf(x,*K):
    """(초, 값) 표를 부드럽게 잇는다"""
    if x<=K[0][0]: return K[0][1]
    for (a,p),(b,q) in zip(K,K[1:]):
        if x<=b: return p+(q-p)*I.smooth((x-a)/max(b-a,1e-6))
    return K[-1][1]
def steady(u,a=.3):
    """천천히 떠나 고르게 나아가다 천천히 멈춘다. 0→1"""
    u=min(max(u,0.),1.); g=lambda v:v**4*(v*v-3*v+2.5); f=lambda v:a*g(v/a) if v<a else a*.5+(v-a); return f(u)/(1-a) if u<=1-a else 1-f(1-u)/(1-a)
def tick(R,i,fn):
    """재질 값을 시각에 맞춰 넣는 보이지 않는 물체"""
    o=bpy.data.objects.new('stepi_clk',None); bpy.context.scene.collection.objects.link(o); mv(o,i,lambda x:fn(x) or Matrix())
SZ=lambda s:Matrix.Scale(max(s,1e-4),4)
def grown(name,col,rough,metal,emit,hot='#ffd9a0',he=0.,ramp=None,w=.2):
    """한 끝에서 자라나는 선: 꼭짓점의 차례 값 ord 가 head 보다 작고 tail 보다 큰 곳만 보인다. he: 자라는 끝이 남기는 온기. 돌려주는 값은 (head, tail, 투명도)"""
    m=mat(name,col,rough,metal,emit=emit); N,p=nt(m); at=lambda k:N.n('ShaderNodeAttribute',{'attribute_name':k}).outputs[2]; o=at('ord'); V=[N.n('ShaderNodeValue').outputs[0] for _ in range(3)]
    for v,q in zip(V,(99.,-99.,1.)): v.default_value=q
    cl=lambda f:N.n('ShaderNodeClamp',i0=f).outputs[0]; d=N.math('SUBTRACT',V[0],o); a=N.math('MULTIPLY',cl(N.math('DIVIDE',d,.03)),cl(N.math('DIVIDE',N.math('SUBTRACT',o,V[1]),.12))); N.t.links.new(N.math('MULTIPLY',a,V[2]),p.inputs['Alpha'])
    if he: p.inputs['Emission Color'].default_value=hexc(hot); N.t.links.new(N.math('ADD',emit,N.math('MULTIPLY',he,N.math('EXPONENT',N.math('DIVIDE',N.math('MAXIMUM',d,0),-w)))),p.inputs['Emission Strength'])
    if ramp: N.t.links.new(N.ramp(at('along'),ramp),p.inputs['Emission Color'])
    return V
def lines(R,name,L,r,m,n=6):
    """L=[(점들, 차례 값들)] → 가는 관 묶음. 점마다 ord(차례)와 along(0..1)을 심는다"""
    b=MB(); o=[];u=[]
    for P,Q in L: tube(b,P,r,M[m],n); o+=[q for q in Q for _ in range(n)]; u+=[i/(len(P)-1) for i in range(len(P)) for _ in range(n)]
    q=b.obj(name,0,True); q.matrix_world=R.F; q['lg']='glow'
    for k,v in(('ord',o),('along',u)): q.data.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',v)
    return q
def spread(P,E,src):
    """src 별에서 선을 따라 퍼지는 거리(다익스트라)"""
    import heapq; A={}; [(A.setdefault(i,[]).append((j,(P[i]-P[j]).length)),A.setdefault(j,[]).append((i,(P[i]-P[j]).length))) for i,j in E]; D={src:0.}; H=[(0.,src)]
    while H:
        d,i=heapq.heappop(H)
        if d>D[i]: continue
        for j,l in A.get(i,()):
            if d+l<D.get(j,1e9): D[j]=d+l; heapq.heappush(H,(d+l,j))
    return D
def edge(P,O,i,j):
    """먼저 닿은 별에서 다른 별로 자라는 선 하나"""
    if O[i]>O[j]: i,j=j,i
    return ([P[i],P[j]],[O[i],O[i]+(P[i]-P[j]).length])
# ---------- 1. 기술 별자리 (시스템혁신본부) ----------
def room1(R):
    F=R.F; r=R_(7); cx,cy,cz=9.5,6.0,1.93; b=R.mb(); g=R.mb(); s=R.mb()
    disc(R,Matrix.Translation((cx,cy,.0245)),4.35,'stepi_chart',glow=True,name='chart'); ann(b,(cx,cy),4.35,4.4,.02,.028,M['stepi_brass'],n=160); ann(g,(cx,cy),4.4,4.425,.02,.0245,M['stepi_edge'],n=160)
    core=fib(170,1.32,(cx,cy,cz),1,.035); S=[((5.6,8.5,2.55),.46),((13.2,8.6,2.42),.56),((10.6,2.3,2.5),.5)]      # 대학·출연연·기업을 뜻하는 세 무리
    P=list(core); E=knn(core,5); E=sorted(E); r.shuffle(E); k_=len(E)*2//5; cc=Vector((cx,cy,cz)); kind=['c']*len(P)
    rods(g,core,E[:k_],.0055,M['stepi_lfil']); rods(s,core,E[k_:],.0085,M['stepi_brass'])                                    # 연결망은 늘 다 이어져 있다
    for i,(c,q) in enumerate(S):
        n0=len(P); Q=fib(54,q,c,i+2,.05); e_=sorted(knn(Q,5)); r.shuffle(e_); rods(g,Q,e_[::3],.0045,M['stepi_lfil']); rods(s,Q,e_[1::3]+e_[2::3],.0065,M['stepi_brass']); P+=Q; kind+=['s']*len(Q); d=Vector(c)-Vector((cx,cy,cz)); u=d.normalized(); a=Vector((cx,cy,cz))+u*1.3; e=Vector(c)-u*q; W=[]
        for k in range(6):
            o=Vector((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.5,.5)))*.55; o2=Vector((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.6,.4)))*.5; W+=bez(a+o*.8,a.lerp(e,.35)+o+Vector((0,0,-.25)),a.lerp(e,.7)+o2,e+o2*.45,r.randrange(6,9))
        e_=sorted(knn(W,3,.9)); r.shuffle(e_); 
        if i==0: W=[]; e_=[]                                                          # 돋보기가 지나는 쪽에는 다리를 놓지 않는다
        rods(g,W,e_[::3],.004,M['stepi_lfil']); rods(s,W,e_[1::3]+e_[2::3],.006,M['stepi_brass'])
        P+=W; kind+=['w']*len(W)
    A_0=math.atan2(12.85-cy,3.0-cx); eye=Vector(LABS[0][1]); ey_=cc-eye; el_=ey_.length; ey_=ey_/el_
    def way(p):
        """돋보기가 지나는 길과, 보는 이와 돋보기 사이"""
        t=(p-eye).dot(ey_); return 1.45<math.hypot(p.x-cx,p.y-cy)<2.75 and abs((math.atan2(p.y-cy,p.x-cx)-A_0+math.pi)%TAU-math.pi)<math.radians(50) or 0<t<el_-1.3 and (p-eye-ey_*t).length<2.5*t/el_
    f=[]
    while len(f)<150:
        a=r.random()*TAU; q=math.sqrt(r.random()); p=Vector((cx+q*5.6*math.cos(a),cy+q*4.0*math.sin(a),r.uniform(1.5,3.22) if q>.45 else r.uniform(2.6,3.2)))
        if (p-Vector((cx,cy,cz))).length>1.55 and all((p-Vector(c)).length>k+.1 for c,k in S) and not(p.y>9.6 and p.z<2.3) and not way(p): f.append(p)
    rods(s,f,[(i,j) for i,j in sorted(knn(f,2,1.25)) if not any(way(f[i].lerp(f[j],t)) for t in(.2,.4,.6,.8))],.0055,M['stepi_brass']); P+=f; kind+=['f']*len(f)
    for p,k in zip(P,kind):
        q=r.random(); c=tuple(p)
        if k=='c': (g.sph(c,r.choice([.020,.024,.030]),M['stepi_hw'],8) if q<.40 else g.sph(c,.026,M['stepi_hv'],8) if q<.52 else s.sph(c,.026,M['stepi_brass'],8)); 
        elif q<.34: g.sph(c,r.choice([.018,.024,.032]),M['stepi_hw'],8)
        elif q<.48: g.sph(c,r.choice([.024,.036]),M['stepi_hv'],8)
        elif q<.54: g.sph(c,r.uniform(.05,.07),M['stepi_hopal'],14); s.lathe((c[0],c[1],c[2]+.05),[(.001,.045),(.03,.04),(.034,0),(.03,0)],M['stepi_brass'],20)
        else: s.sph(c,r.choice([.016,.022,.03]),M['stepi_brass'],8)
    for p,k in zip(P,kind):
        if k in'sf' and r.random()<.24 or(k=='c' and p.z>cz+1.22): s.cyl(tuple(p),.0018,3.56-p.z,M['stepi_steel'],5,cap=False)
    # 안쪽의 핵
    h=MB(); K=[Matrix.Rotation(1.2,3,'Z')@p for p in fib(60,.74,(0,0,0),9,.05)]; Kw=[cc+p for p in K]; rods(s,Kw,sorted(knn(K,5)),.005,M['stepi_copper']); [s.rod(Kw[i],cc,.004,M['stepi_brass'],6) for i in range(0,60,3)]; [h.sph(tuple(p),r.choice([.02,.026,.034]),M['stepi_hv' if i%3 else 'stepi_hw'],8) for i,p in enumerate(K)]; h.sph((0,0,0),.17,M['stepi_hopal'],24); o=h.obj('stepi_core_gl',0,True); o.matrix_world=F@Matrix.Translation((cx,cy,cz)); o['lg']='glow'
    tube_,_=telescope(R,(5.6,2.35),0,0); tube_.matrix_world=tube_.matrix_world@Matrix.Rotation(math.radians(-62),4,'Z')@Matrix.Rotation(-math.radians(24),4,'Y'); loupe(R,cc)
    for c,q in S: g.sph(c,q*.30,M['stepi_hopal'],18); s.cyl((c[0],c[1],c[2]+q*.3),.006,3.56-c[2]-q*.3,M['stepi_brass'],8)
    s.cyl((cx,cy,cz+.2),.01,3.56-cz-.2,M['stepi_brass'],10)
    # 천장: 별 + 황동 고리등
    b.b(.05,17.95,.12,YW,3.565,3.578,M['stepi_night'])
    for _ in range(1500): x,y=r.uniform(.2,17.8),r.uniform(.3,YW-.2); e=r.choice([.004,.005,.006,.008,.012]); g.add([(x+e*math.cos(a),y+e*math.sin(a),3.56) for a in(0,-1.05,-2.1,-3.14,-4.19,-5.24)],[(0,1,2,3,4,5)],M['stepi_hstar'])
    for q,w in((2.15,.05),(3.3,.035),(4.4,.05)): ann(b,(cx,cy),q,q+w,3.2,3.27,M['stepi_brass'],n=160); ann(g,(cx,cy),q+.008,q+w-.008,3.196,3.2,M['stepi_ring'],n=160); [b.cyl((cx+(q+w/2)*math.cos(a),cy+(q+w/2)*math.sin(a),3.27),.004,.3,M['r_blk'],6) for a in np.arange(.3,6.5,TAU/8)]
    # 타공 황동 벽: 구멍 크기로 그린 은하
    X_=17.9
    for i in range(9): y=.5+i*1.19; b.b(X_-.02,X_,y+.004,y+1.186,.16,3.42,M['stepi_bronze'])
    b.b(X_-.05,X_,.48,11.24,.1,.16,M['stepi_brass']); b.b(X_-.05,X_,.48,11.24,3.42,3.46,M['stepi_brass']); g.b(X_-.06,X_-.05,.5,11.2,.125,.14,M['stepi_lw'])
    for y in np.arange(.6,11.18,.082):
        for z in np.arange(.26,3.4,.082):
            u,v=y-5.7,(z-1.75)*2.1; q=math.hypot(u,v); t=math.atan2(v,u); arm=.5+.5*math.cos(2*t-4.2*math.log(q+.35)); w=math.exp(-q/3.0)*(.12+.95*arm**1.7)+1.0*math.exp(-(q/.75)**2)+.07*r.random()**6*4; e=min(.0335,.0045+.034*w)
            g.add([(X_-.0215,y+e*math.cos(a),z+e*math.sin(a)) for a in np.arange(0,-TAU+.1,-TAU/10)],[tuple(range(10))],M['stepi_hhot' if q<.9 else 'stepi_hw' if w>.2 or r.random()<.4 else 'stepi_hv'])
    lectern(R,9.4,.95,math.radians(180),'stepi_ui0'); lectern(R,14.9,10.2,math.radians(212),'stepi_ui2')
    q_=R.mb()
    for a0,a1 in((1.72,2.5),(5.2,5.75)): [ann(q_,(cx,cy),4.78,5.26,.36,.475,M['stepi_velvet'],a+.0035,a+(a1-a0)/6-.0035,14) for a in np.linspace(a0,a1,7)[:-1]]; ann(b,(cx,cy),4.86,5.18,.09,.36,M['stepi_blk'],a0+.01,a1-.01,60); [b.box((cx+5.185*math.cos(a),cy+5.185*math.sin(a),.225),(.02,.028,.25),M['stepi_wal'],a) for a in np.arange(a0+.012,a1-.008,.0085)]; ann(s,(cx,cy),4.79,5.25,.345,.362,M['stepi_brass'],a0-.002,a1+.002,60); ann(g,(cx,cy),5.125,5.14,.07,.09,M['stepi_lw'],a0+.02,a1-.02,60)
    # 왼쪽: 데이터 연구 책상과 보고서 서가
    shelf(R,1.0,11.4,3); fins(b,g,11.6,17.8,YW-.02)
    for i in range(3): desk(R,4.0+i*2.5,16.5,0,70+i); desk(R,4.0+i*2.5,17.4,math.pi,74+i)
    pend(R,g,s,[(4.0+i*2.5,16.95) for i in range(3)]); lounge(R,14.6,17.3,2,'sofa_02','modern_arm_chair_01','modern_coffee_table_01'); plant(R,17.0,18.6,s=1.25,rot=2)
    track(R,3,16,10.6,[(5.5,(cx-1,cy+.6,1.7)),(8,(cx,cy,2)),(11,(cx+.5,cy,1.8)),(13.6,(13.2,8.6,2.3)),(15.4,(17.8,8.5,1.5))],e=42); track(R,3,16,1.5,[(6.5,(5.8,2.4,1.5)),(9.5,(cx,cy,1.8)),(13,(cx+1,cy,1.9))],e=42)
    fill(R,1.5,16.5,2,10.4,1050,(.86,.87,1)); fill(R,1.5,16.5,15,19,720,(1,.92,.82)); R.glow(cx,cy,.35,5,5,26,(.62,.5,1),up=True)
    R.out(q_,'s1_cush',.028,True).modifiers['b'].segments=4; R.out(b,'s1',.003); [setattr(o_,'visible_transmission',False) for o_ in(R.out(s,'s1s',0,True),R.out(g,'s1g',0,True,glow=True),o)]
def pend(R,g,s,pts,z=2.25):
    for x,y in pts: s.lathe((x,y,z),[(.02,.16),(.05,.15),(.16,.03),(.165,0),(.155,.0),(.045,.13),(.001,.14)],M['stepi_brass'],40); s.cyl((x,y,z+.15),.004,3.56-z-.15,M['r_blk'],6); g.sph((x,y,z+.05),.045,M['stepi_lsoft'],12); R.light(x,y,z-.02,.25,.25,26,(1,.85,.66))
def unseen(o):
    """맨눈에는 보이지 않고 돋보기 유리를 지난 시선에만 보인다"""
    o.visible_camera=o.visible_diffuse=o.visible_glossy=o.visible_shadow=o.visible_volume_scatter=False; o.visible_transmission=True; return o
def flask(b,L,c,k=1.):
    """삼각 플라스크와 그 안의 액체"""
    q=MB(); n=48; q.lathe((0,0,0),[(.001,.004),(.105,.004),(.118,.012),(.12,.024),(.045,.2),(.036,.225),(.036,.285),(.045,.293),(.045,.3),(.033,.3),(.031,.225),(.04,.2),(.113,.026),(.108,.012),(.001,.012)],M['stepi_flask'],n); q.lathe((0,0,0),[(.001,.014),(.106,.014),(.111,.027),(.0745,.115),(.001,.115)],M[c],n); [q.rod((-.004,-.0905+.026*i,.055+.03*i),(-.004+.04,-.0905+.026*i-.0,.055+.03*i),.0018,M['stepi_ivory'],5) for i in range(2)]
    b.add([L@(Vector(v)*k) for v in q.v],[],M[c]); m0=len(b.v)-len(q.v); [b.f.append(tuple(i+m0 for i in f)) for f in q.f]; b.m+=[b.mi(q.mats[m]) for m in q.m]
def scope_(b,L,k=1.):
    """옆에서 본 황동 현미경: 말굽 받침, 굽은 팔, 재물대, 기운 경통"""
    L=L@Matrix.Scale(k,4); q=MB(L); br,bk,st=M['stepi_rbrass'],M['stepi_rwal'],M['stepi_rsteel']; P=lambda y,z,x=0:Vector((x,y,z)); t=math.radians(28); u=P(math.sin(t),math.cos(t)); o_=P(-.050,.300)       # u: 경통 방향(위, 오른쪽으로 기움)
    q.b(-.085,.085,-.15,.11,0,.030,bk); q.b(-.030,.030,.045,.115,.030,.085,bk); tube(q,[P(.085,.06),P(.125,.14),P(.135,.23),P(.110,.32),P(.062,.385)],.022,br,16)
    q.b(-.080,.080,-.135,.075,.170,.184,bk); q.b(-.012,.012,.060,.125,.150,.200,br); q.b(-.055,.055,-.100,-.045,.184,.187,M['stepi_ivory']); q.cyl(P(-.072,.118),.030,.045,br,28); q.cyl(P(-.072,.100),.040,.010,st,28); q.cyl(P(-.072,.030),.034,.030,st,28)
    q.rod(o_-u*.055,o_+u*.30,.030,br,32); q.rod(o_+u*.30,o_+u*.315,.036,st,32); q.rod(o_+u*.315,o_+u*.39,.022,br,28); q.rod(o_+u*.39,o_+u*.41,.028,bk,28); q.rod(o_+u*.10,P(.075,.375),.020,br,16); q.sph(o_-u*.060,.036,st,16)
    for e,m in((-.55,br),(.0,st),(.55,br)): d=P(math.sin(t+e),math.cos(t+e)); q.rod(o_-u*.055,o_-u*.055-d*.078,.013,m,20)
    [q.cyl(P(.128,.170,x),.030,.018,st,28,axis=Vector((x,0,0))) for x in(-.024,.024)]; [q.cyl(P(.115,.285,x),.020,.016,st,24,axis=Vector((x,0,0))) for x in(-.024,.024)]
    n0=len(b.v); b.v+=q.v and [tuple(b.fr@Vector(v)) for v in q.v]; b.f+=[tuple(i+n0 for i in f) for f in q.f]; b.m+=[b.mi(q.mats[m]) for m in q.m]
def sheets(b,L,k=1.):
    """펼쳐 겹친 논문 넉 장: 제목, 본문 두 단, 그래프"""
    for j,(a,x,z) in enumerate(((.24,.05,.0),(.12,.025,.006),(-.02,.0,.012),(-.16,-.03,.018))):
        T=L@Matrix.Scale(k,4)@Matrix.Translation((x,0,z))@Matrix.Rotation(a,4,'Z'); B=lambda u0,u1,v0,v1,h0,h1,m:b.add([T@Vector((u,v,h)) for h in(h0,h1) for u,v in((u0,v0),(u1,v0),(u1,v1),(u0,v1))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],M[m])
        B(-.105,.105,-.148,.148,0,.003,'stepi_paper'); B(-.085,.05,.118,.129,.003,.0036,'stepi_inkl'); B(-.085,.0,.102,.107,.003,.0036,'stepi_inkl')
        for i in range(13): [B(u,u+w,.082-i*.0165,.087-i*.0165,.003,.0036,'stepi_inkl') for u,w in((-.085,.078),(.007,.078 if i%5 else .05)) if not(u>0 and i>6)]
        [B(.012+i*.0145,.022+i*.0145,-.115,-.115+(.022,.035,.03,.052,.07)[i],.003,.0036,'stepi_t9' if i==4 else 'stepi_t2') for i in range(5)]
LO=lambda R:(9.5,6.0,2.175)
def loupe(R,cc):
    """동작(12초): 고리 레일에 매단 큰 돋보기가 구 앞을 지나간다. 유리 안에서는 연결망이 크게 보이고 별이던 마디가 논문, 플라스크, 현미경으로 드러난다"""
    F=R.F; q0=2.175; zl=cc.z; A0=math.atan2(12.85-cc.y,3.0-cc.x); br,gd=M['stepi_abrass'],M['stepi_dbrass']; a_=.60; Rc=3.3; Z_=Matrix.Scale(1.10,4)
    b=R.mb(); b.lathe((cc.x,cc.y,3.105),[(q0+.020*math.cos(t),.020*math.sin(t)) for t in np.linspace(0,TAU,17)],br,160); [b.cyl((cc.x+q0*math.cos(a),cc.y+q0*math.sin(a),3.12),.007,.085,gd,10) for a in np.arange(.2,TAU,TAU/12)]; R.out(b,'loupe_rail',0,True)
    # 로컬: 원점=렌즈 한가운데, +x=바깥(보는 이), y=옆, z=위
    m=mat('stepi_lens','#f7fbff',.0,trans=1.); p=m.node_tree.nodes['Principled BSDF']; p.inputs['IOR'].default_value=1.5; p.inputs['Specular IOR Level'].default_value=.5
    m=mat('stepi_flask','#eaf6ff',.02,coat=.6); m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.13; X=Matrix.Rotation(math.pi/2,4,'Y'); n=96
    sg=lambda r:math.sqrt(Rc*Rc-r*r)-math.sqrt(Rc*Rc-a_*a_); rs=np.linspace(a_,.0,15); prof=[(max(r,1e-4),sg(r)+.006) for r in rs]; q=MB(X); q.lathe((0,0,0),[(r,-z) for r,z in prof[::-1]]+prof,m if 0 else M['stepi_lens'],n); lens=q.obj('stepi_lens',0,True); lens.data.polygons.foreach_set('use_smooth',[True]*len(lens.data.polygons))
    q=MB(X); q.lathe((0,0,0),[(.588,-.030),(.600,-.044),(.628,-.044),(.642,-.034),(.646,-.022),(.646,.022),(.642,.034),(.628,.044),(.600,.044),(.588,.030),(.588,.024),(.598,.012),(.598,-.012),(.588,-.024),(.588,-.030)],br,144); q.lathe((0,0,0),[(.6465,-.006),(.6495,-.004),(.6495,.004),(.6465,.006)],gd,144)
    for i in range(12): a=(i+.5)*TAU/12; q.cyl((.614*math.cos(a),.614*math.sin(a),.0435),.0075,.004,gd,14); q.b(.614*math.cos(a)-.006,.614*math.cos(a)+.006,.614*math.sin(a)-.001,.614*math.sin(a)+.001,.0475,.0482,M['stepi_matt'])
    # 멍에: 양옆 회전축을 잡고 위로 모이는 반고리, 목, 바퀴 달린 수레
    k=MB(); Y=.782; tube(k,[(0,-Y*math.cos(t),Y*math.sin(t)) for t in np.linspace(0,math.pi,49)],.017,br,16)
    for e in(-1,1): k.cyl((0,e*.708,0),.014,.085,gd,20,axis=Vector((0,e,0))); k.cyl((0,e*.764,0),.036,.036,br,32,axis=Vector((0,e,0))); k.cyl((0,e*.800,0),.028,.018,gd,32,axis=Vector((0,e,0))); k.sph((0,e*.822,0),.012,br,12)
    H=3.105-zl; k.lathe((0,0,Y-.01),[(.001,-.02),(.034,-.02),(.040,-.008),(.040,.02),(.030,.034),(.019,.05),(.019,.09)],br,40); k.cyl((0,0,Y+.05),.0165,H-Y-.10,br,28); k.lathe((0,0,H-.085),[(.0165,-.05),(.026,-.045),(.026,0),(.0165,.005)],gd,32)
    k.b(-.045,.045,-.085,.085,H-.075,H-.050,br); [k.b(e*.040-.006,e*.040+.006,-.085,.085,H-.07,H+.040,br) for e in(-1,1)]; [k.cyl((e*.034,f*.05,H+.028),.022,.012,gd,24,axis=Vector((-e,0,0))) for e in(-1,1) for f in(-1,1)]
    parts=[lens,q.obj('stepi_lens_rim',.0012,True),k.obj('stepi_lens_yoke',.0015,True)]; [p_.data.transform(Z_) for p_ in parts[:2]]; base=F@Matrix.Translation(cc)
    ang=lambda x:math.radians(kf(x,(.7,1.5),(3.5,-25.),(4.1,-25.),(9.0,26.),(9.6,26.),(11.8,1.5)))      # +면 화면 오른쪽
    for o in parts: o.matrix_world=base; o.visible_glossy=False; mv(o,0,lambda x:Matrix.Rotation(A0+ang(x),4,'Z')@Matrix.Translation((q0,0,0)))
    lens.visible_shadow=False; lens.visible_diffuse=False
    # 유리 안에서만 보이는 것들: 구의 앞면을 따라 놓인다. 로컬 x=보는 이 쪽
    B=base@Matrix.Rotation(A0,4,'Z'); up=lambda y,z,x=.98:Matrix.Translation((x-.22*y*y,y,z)); face=Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1)))      # 로컬 +z → 보는 이, +y → 위
    K=[('s',-1.36,.05),('f',-.86,-.02),('s',-.36,.06),('m',.17,.0),('d',.66,.0),('f',1.08,-.03),('s',1.52,.05)]; b=MB(B); g=MB(B); r=R_(31); N_=[]
    while len(N_)<44:                                                                    # 크게 본 연결망
        p=Vector((r.uniform(.35,.75),r.uniform(-1.9,1.9),r.uniform(-.82,.82)))
        if all((p-q).length>.27 for q in N_): N_.append(p)
    for i,j in sorted(knn(N_,3,.9)): b.rod(N_[i],N_[j],.0085,M['stepi_brass'],10)
    for i,p in enumerate(N_): (g if i%3 else b).sph(tuple(p),.040 if i%3 else .034,M[('stepi_brass','stepi_hw','stepi_hv')[i%3]],14)
    for t,y,z in K:
        L=up(y,z)
        if t=='m': scope_(b,L@Matrix.Translation((0,0,-.40)),1.16)
        if t=='s': sheets(b,L@Matrix.Rotation(.16,4,'Y')@face,1.42)
        elif t=='f': flask(b,L@Matrix.Translation((0,0,-.25)),'stepi_liq0' if y<0 else 'stepi_liq1',1.55)
        elif t=='d':
            for i in range(17): u=i/16; a=u*7.6; w=.10; P0,P1=Vector((w*math.cos(a),w*math.sin(a),u*.60-.30)),Vector((-w*math.cos(a),-w*math.sin(a),u*.60-.30)); b.rod(L@P0,L@P1,.0075,M['stepi_copper'],8); b.sph(L@P0,.024,M['stepi_gold'],12); b.sph(L@P1,.024,M['stepi_steel'],12)
        near_=sorted(N_,key=lambda p:(p-L.translation).length)[:3]; [b.rod(L.translation-Vector((.06,0,0)),p,.0085,M['stepi_brass'],10) for p in near_]            # 물건도 연결망의 마디다
    fd=MB(); fd.add([(-.55,y,z) for y,z in((-3.4,-2.6),(3.4,-2.6),(3.4,2.6),(-3.4,2.6))],[(0,1,2,3)],M['stepi_field']); o=unseen(fd.obj('stepi_field',0)); o.matrix_world=B; o['lg']='glow'          # 어두운 시야
    unseen(b.obj('stepi_reveal',0,True)).visible_shadow=True; o=unseen(g.obj('stepi_revealg',0,True)); o['lg']='glow'
    wl=lambda y,z,x:tuple(cc+Matrix.Rotation(A0,3,'Z')@Vector((x,y,z))); R.spot(wl(1.1,1.12,2.9),wl(.2,-.05,1.0),190,62,(1,.93,.82)); R.spot(wl(-1.3,1.12,2.9),wl(-.5,0,1.0),150,62,(1,.91,.78)); R.spot(wl(.4,.95,4.6),wl(.0,.0,2.2),60,40,(1,.92,.80))
def telescope(R,p,yaw,el):
    """경통은 제 축(방위, 고도)으로만 돈다. (경통, 방위 축에 달린 손잡이)를 돌려준다"""
    F=R.F; L=Matrix.Translation((p[0],p[1],1.52)); b=MB(); X_=Vector((1,0,0)); B_,D_=M['stepi_brass'],M['stepi_blk']
    b.cyl((-.95,0,0),.105,1.85,B_,64,axis=X_); b.cyl((.88,0,0),.135,.42,B_,64,axis=X_,cap=False); b.cyl((1.29,0,0),.142,.03,M['stepi_gold'],64,axis=X_,cap=False); b.cyl((1.1,0,0),.128,.012,D_,48,axis=X_)
    for x,q in((-.97,.112),(-.5,.112),(.3,.112),(.86,.142)): b.cyl((x,0,0),q,.04,M['stepi_gold'],64,axis=X_)
    b.cyl((-1.02,0,0),.11,.06,D_,48,axis=X_); b.cyl((-1.26,0,0),.052,.26,B_,40,axis=X_); b.cyl((-1.42,0,0),.04,.18,M['stepi_steel'],32,axis=X_); b.cyl((-1.5,0,0),.03,.1,D_,32,axis=X_)
    for a in(-1,1): b.cyl((-1.16,a*.052,0),.026,.03*a if a>0 else .03,D_,24,axis=Vector((0,a,0)))
    b.cyl((-.95,0,.165),.024,.62,B_,32,axis=X_); b.cyl((-1.02,0,.165),.018,.1,D_,24,axis=X_); [b.cyl((x,0,.1),.01,.05,D_,12) for x in(-.85,-.5)]
    b.box((-.1,0,-.125),(.5,.09,.04),D_); tube_=b.obj('scope',.002,True); tube_.matrix_world=F@L; b=MB(); b.rod((-.16,.1,1.3),(.22,-.13,1.36),.022,M['stepi_steel'],16); b.cyl((-.26,.16,1.275),.075,.07,B_,40,axis=Vector((-.38,.23,-.06))); head=b.obj('scope_hd',.002,True); head.matrix_world=F@Matrix.Translation((p[0],p[1],0)); b=MB(F@Matrix.Translation((p[0],p[1],0)))
    b.lathe((0,0,1.02),[(.001,.4),(.05,.4),(.075,.34),(.06,.26),(.055,.12),(.1,.08),(.115,.0),(.1,-.05),(.001,-.05)],D_,40)
    for i in range(3): a=i*TAU/3+.4; c,s=math.cos(a),math.sin(a); b.rod((c*.08,s*.08,1.0),(c*.56,s*.56,.06),.027,M['stepi_wal'],14); b.rod((c*.56,s*.56,.08),(c*.6,s*.6,.022),.018,B_,14); b.rod((0,0,.5),(c*.33,s*.33,.5),.008,B_,8); b.cyl((c*.32,s*.32,.49),.034,.03,B_,20,axis=Vector((c,s,-1.9)))
    b.cyl((0,0,.48),.05,.04,B_,24); b.obj('scope_st',.002,True); return tube_,head
# ---------- 2. 신기술 전시 (혁신성장본부) ----------
def quantum(R,cx,cy):
    """희석냉동기: 금도금 단판, 동축선, 열교환 코일, 벨로스
    동작(10초): 칩의 빛이 꺼지고 단이 위로 접힌다 → 위에서부터 한 단씩 내려와 펼쳐진다 → 맨 아래 칩에 불이 들어온다"""
    r=R_(21); F_=R.F; X_=Matrix.Translation((cx,cy,3.16))@Matrix.Diagonal((1.42,1.42,1.2,1))@Matrix.Translation((-cx,-cy,-3.02)); g=R.mb(); G,S,C=M['stepi_gold'],M['stepi_steel'],M['stepi_copper']; Z=[(3.02,.86,S),(2.6,.8,G),(2.14,.74,G),(1.74,.66,G),(1.42,.59,G),(1.1,.53,G)]
    at=lambda i:MB(Matrix.Translation((-cx,-cy,-Z[i][0]))); PL=[at(i) for i in range(6)]; GS=[at(i) for i in range(5)]; GW=[at(i) for i in range(5)]; BW=at(5)      # 단판 / 단 사이 기둥 / 단 사이 배선 / 칩으로 내려가는 선
    for i,(z,q,m) in enumerate(Z):
        s=PL[i]; s.lathe((cx,cy,z),[(.001,-.012),(q-.005,-.012),(q,-.007),(q,.017),(q-.004,.022),(.001,.022)],m,128)
        for k in range(36): a=k*TAU/36; s.cyl((cx+(q-.035)*math.cos(a),cy+(q-.035)*math.sin(a),z+.02),.008,.012,S if k%3 else G,8)
        if i: 
            for k in range(6): a=k*TAU/6+.26; c=(cx+q*.62*math.cos(a),cy+q*.62*math.sin(a),z+.022); s.lathe(c,[(.001,.014),(.125,.014),(.13,.01),(.13,0)],G,40); [s.cyl((c[0]+.11*math.cos(j),c[1]+.11*math.sin(j),c[2]+.012),.006,.01,S,6) for j in np.arange(0,6.2,TAU/8)]
    for i,((z0,q0,_),(z1,q1,_)) in enumerate(zip(Z,Z[1:])):
        s,w=GS[i],GW[i]
        for k in range(6): a=k*TAU/6-.26; q=q1*.88; c=(cx+q*math.cos(a),cy+q*math.sin(a)); s.cyl((*c,z1+.02),.021,z0-z1-.02,S,24); s.cyl((*c,z1+.02),.03,.1,G,24); s.cyl((*c,z0-.05),.028,.05,G,24)
        for k in range(6):                                  # 동축선 다발
            a=k*TAU/6+.26; cx0,cy0=cx+q1*.62*math.cos(a),cy+q1*.62*math.sin(a); f=q0*.62/(q1*.62); dz=z0-z1
            for j in range(13):
                t=j*2.4; e=.028*math.sqrt(j); p1=Vector((cx0+e*math.cos(t),cy0+e*math.sin(t),z1+.03)); p0=Vector((cx+(p1.x-cx)*f,cy+(p1.y-cy)*f,z0)); m=r.choice([S,S,S,G]); h=r.uniform(.35,.62); l=r.uniform(.018,.034); th=r.random()*6; P=[p1,p1.lerp(p0,h*.5),p1.lerp(p0,h)]
                if j%3==0: c=p1.lerp(p0,h); P+=[c+Vector((math.cos(th)*l*(1-math.cos(u)),math.sin(th)*l*(1-math.cos(u)),l*math.sin(u)+.004*u)) for u in np.linspace(.5,TAU*1.0,14)]
                P+=[p1.lerp(p0,min(h+.16,.86)),p0]; tube(w,P,.0042,m,6); s.cyl(tuple(p1-Vector((0,0,.004))),.0085,.035,G,8)
    GS[0].lathe((cx,cy,2.62),[(.07+.012*(i%2),i*.0125) for i in range(33)],S,40); GS[1].cyl((cx,cy,2.16),.045,.46,S,32); PL[2].lathe((cx,cy,2.16),[(.001,.13),(.1,.13),(.11,.12),(.11,0)],S,40); GS[2].lathe((cx,cy,1.76),[(.055+.01*(i%2),i*.018) for i in range(21)],G,40)
    for s,z,h in((GS[3],1.44,.28),(GS[4],1.12,.28)): s.cyl((cx,cy,z),.085,h,S,40); [s.cyl((cx,cy,z+.03+i*.05),.092,.022,G,40) for i in range(5)]
    for k in range(3):                                      # 구리 기둥 + 코일
        s,w=GS[1],GW[1]; a=k*TAU/3+.9; c=Vector((cx+.27*math.cos(a),cy+.27*math.sin(a),2.17)); s.box((c.x,c.y,2.36),(.05,.05,.38),C,a); tube(w,[(c.x+.075*math.cos(u),c.y+.075*math.sin(u),2.2+u*.0045) for u in np.arange(0,TAU*11,.35)],.0055,S,6)
        s,w=GS[0],GW[0]; tube(w,bez((cx+.62*math.cos(a+.5),cy+.62*math.sin(a+.5),3.0),(cx+.85*math.cos(a+.5),cy+.85*math.sin(a+.5),2.72),(cx+.5*math.cos(a+.7),cy+.5*math.sin(a+.7),2.9),(cx+.4*math.cos(a+.7),cy+.4*math.sin(a+.7),2.63),20),.028,C,12); s.box((cx+.45*math.cos(a+1.4),cy+.45*math.sin(a+1.4),2.86),(.26,.1,.05),G,a+1.4+math.pi/2)
    for k in range(6):                                      # 아래로 드리운 신호선 다발
        s,w=PL[5],BW; a=k*TAU/6+.26; q=.33; c=Vector((cx+q*math.cos(a),cy+q*math.sin(a),1.1)); s.cyl((c.x,c.y,.93),.06,.17,G,28); s.cyl((c.x,c.y,.86),.045,.07,C,28)
        for j in range(26):
            t=j*2.4; e=.011*math.sqrt(j); p=c+Vector((e*math.cos(t),e*math.sin(t),-.23)); o=Vector((math.cos(a+r.uniform(-.9,.9)),math.sin(a+r.uniform(-.9,.9)),0))*r.uniform(.05,.3); d=r.uniform(.12,.3); tube(w,bez(p,p+Vector((o.x*.6,o.y*.6,-d)),(cx+.12*math.cos(a)+o.x*.4,cy+.12*math.sin(a)+o.y*.4,.86-d),(cx+.07*math.cos(t),cy+.07*math.sin(t),.84),16),.0036,S if j%4 else G,5)
    s.lathe((cx,cy,.72),[(.001,0),(.1,0),(.105,.006),(.105,.13),(.001,.13)],C,48); s.cyl((cx,cy,.84),.03,.27,G,24)
    chip=mat('stepi_chip','#ffd9a0',.4,emit=17); s.lathe((cx,cy,.72),[(.106,.035),(.112,.035),(.112,.105),(.106,.105)],chip,48); s.lathe((cx,cy,.714),[(.001,0),(.092,0),(.092,.007)],chip,48)
    # 받침, 낮은 난간, 천장 고리등
    b=R.mb(); b.lathe((cx,cy,.02),[(1.62,0),(1.62,.04),(1.7,.05),(1.7,.17),(1.69,.18),(.001,.18)],M['stepi_blk'],128); ann(b,(cx,cy),1.695,1.712,.13,.155,M['stepi_brass'],n=128); ann(g,(cx,cy),1.58,1.62,.025,.05,M['stepi_lv'],n=128); rg=R.mb(); ann(rg,(cx,cy),1.4,1.43,.2,.206,mat('stepi_lring','#ffc97e',.5,emit=5.5),n=128); R.out(rg,'q_ring',0,glow=True)
    ann(b,(cx,cy),1.93,1.955,.7,.72,M['stepi_brass'],n=128); [b.cyl((cx+1.942*math.cos(a),cy+1.942*math.sin(a),.02),.011,.69,M['stepi_brass'],14) for a in np.arange(0,TAU,TAU/14)]
    ann(b,(cx,cy),1.34,1.9,3.24,3.33,M['stepi_blk'],n=128); ann(b,(cx,cy),1.895,1.915,3.23,3.34,M['stepi_brass'],n=128); ann(g,(cx,cy),1.4,1.58,3.232,3.24,M['stepi_lsoft'],n=128); ann(g,(cx,cy),1.78,1.81,3.232,3.24,M['stepi_lw'],n=128); b.cyl((cx,cy,3.186),1.3,.38,M['stepi_blk'],64)
    v=math.radians(-45); d0,d1=v-math.radians(62),v+math.radians(56); ann(b,(cx,cy),2.62,2.68,.1,3.2,M['stepi_wall'],d0,d1,96); ann(b,(cx,cy),2.5,2.7,.02,.1,M['stepi_blk'],d0,d1,96); ann(b,(cx,cy),2.5,2.7,3.18,3.24,M['stepi_blk'],d0,d1,96); ann(g,(cx,cy),2.5,2.503,.045,.07,M['stepi_lv'],d0,d1,96)
    for i,a in enumerate(np.arange(d0+.02,d1,.034)):
        c_,s_=math.cos(a),math.sin(a); b.box((cx+2.58*c_,cy+2.58*s_,1.64),(.09,.02,3.06),M['stepi_brass' if i%8==0 else 'stepi_wall'],a)
        if i%4==2: g.box((cx+2.612*c_,cy+2.612*s_,1.64),(.006,.03,2.9),M['stepi_ldim'],a)
    for a in np.linspace(d0+.25,d1-.25,5): R.spot((cx+2.3*math.cos(a),cy+2.3*math.sin(a),.12),(cx+2.6*math.cos(a),cy+2.6*math.sin(a),2.4),34,70,(.6,.46,1))
    for a in np.radians([75,110,145,180,205]): R.spot((cx+2.9*math.cos(a),cy+2.9*math.sin(a),3.14),(cx,cy,1.75),80,40,(1,.9,.74)); 
    for i in range(4): a=i*TAU/4+.4; R.spot((cx+1.45*math.cos(a),cy+1.45*math.sin(a),.24),(cx,cy,2.0),34,66,(1,.84,.62))
    O=[]; FO=(.36,.42,.38,.40,.40); H=[Z[i][0]-Z[i+1][0] for i in range(5)]; UP=((2.0,3.4),(1.8,3.1),(1.6,2.8),(1.4,2.5),(1.2,2.2)); DN=((4.0,4.9),(4.75,5.65),(5.5,6.3),(6.15,6.9),(6.75,7.5))
    k_=lambda i,x:kf(x,(UP[i][0],1.),(UP[i][1],FO[i]),(DN[i][0],FO[i]),(DN[i][1],1.)); dz=lambda i,x:sum(H[j]*(1-k_(j,x)) for j in range(i))                       # 단 사이가 줄어든 비율, 그만큼 올라간 높이
    def put_(b,name,i,fn): o=b.obj(name,0,True); o.matrix_world=F_@X_@Matrix.Translation((cx,cy,Z[i][0])); mv(o,1,fn); O.append(o); return o
    for i in range(6): put_(PL[i],f'q_p{i}',i,lambda x,i=i:Matrix.Translation((0,0,dz(i,x))))['lg']='glow' if i==5 else 'int'
    for i in range(5): f=lambda x,i=i:Matrix.Translation((0,0,dz(i,x)))@Matrix.Diagonal((1,1,k_(i,x),1)); put_(GS[i],f'q_s{i}',i,f); put_(GW[i],f'q_w{i}',i,f)
    put_(BW,'q_bw',5,lambda x:Matrix.Translation((0,0,dz(5,x)))); pc,pr=[M[k].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'] for k in('stepi_chip','stepi_lring')]
    def glow_(x): v=kf(x,(.5,1.),(1.2,0.),(7.6,0.),(8.5,1.)); pc.default_value=17*v; pr.default_value=.4+5.1*v
    tick(R,1,glow_); K=bpy.data.collections.new('stepi_quantum'); [K.objects.link(o) for o in O]
    for a,q,z,sx,sy,e in((95,2.6,1.9,.55,2.6,30),(135,2.8,2.2,1.5,.5,24),(172,2.6,1.9,.55,2.6,36),(215,2.6,1.8,.35,2.4,22),(135,2.4,.5,1.8,.35,18)):
        a=math.radians(a); P0=Vector((cx+q*math.cos(a),cy+q*math.sin(a),z)); o=R.glow(0,0,0,sx,sy,e,(1,.93,.82)); o.matrix_world=F_@(Matrix.Translation(P0)@(Vector((cx,cy,1.7))-P0).to_track_quat('-Z','Y').to_matrix().to_4x4()); o.visible_glossy=True; o.light_linking.receiver_collection=K
    R.out(b,'q_base',.003,True); R.out(g,'q_g',0,glow=True)
def vitrine(R,x,y,w=.86,z0=.9,z1=2.1):
    b=R.mb(); g=R.mb(); h=w/2; b.b(x-h+.05,x+h-.05,y-h+.05,y+h-.05,.02,.1,M['stepi_matt']); b.b(x-h,x+h,y-h,y+h,.1,z0,M['stepi_blk']); b.b(x-h-.006,x+h+.006,y-h-.006,y+h+.006,z0-.03,z0-.005,M['stepi_brass']); b.b(x-h+.02,x+h-.02,y-h+.02,y+h-.02,z0,z0+.012,M['stepi_matt'])
    b.b(x-h,x+h,y-h,y+h,z1,z1+.05,M['stepi_blk']); b.b(x-h-.004,x+h+.004,y-h-.004,y+h+.004,z1-.004,z1+.008,M['stepi_brass']); [g.b(x-h+.05,x+h-.05,y+a*(h-.06)-.01,y+a*(h-.06)+.01,z1-.012,z1-.005,M['stepi_lsoft']) for a in(-1,1)]; g.b(x-h+.05,x+h-.05,y-h+.05,y+h-.05,.085,.1,M['stepi_lv'])
    [b.b(x+i*(h-.007)-.007,x+i*(h-.007)+.007,y+j*(h-.007)-.007,y+j*(h-.007)+.007,z0-.01,z1,M['stepi_brass']) for i in(-1,1) for j in(-1,1)]
    q=R.mb(); [q.b(x-h+.008,x+h-.008,y+a*(h-.008)-.004,y+a*(h-.008)+.004,z0,z1,M['stepi_glass']) for a in(-1,1)]; [q.b(x+a*(h-.008)-.004,x+a*(h-.008)+.004,y-h+.016,y+h-.016,z0,z1,M['stepi_glass']) for a in(-1,1)]
    R.out(b,'vit',.004); R.out(q,'vitg',0); R.out(g,'vitl',0,glow=True); R.glow(x,y,z1-.03,w*.7,w*.7,34,(1,.93,.84)); return z0+.012
def ex_dna(R,x,y,z):
    s=MB(); g=MB(); H=.92; q=.15
    for k,m in((0,'stepi_gold'),(1,'stepi_steel')): tube(s,[(q*math.cos(t*11+k*2.5),q*math.sin(t*11+k*2.5),.08+t*H) for t in np.linspace(0,1,120)],.013,M[m],10)
    for i in range(27):
        t=(i+.5)/27; a=Vector((q*math.cos(t*11),q*math.sin(t*11),.08+t*H)); b=Vector((q*math.cos(t*11+2.5),q*math.sin(t*11+2.5),.08+t*H)); c=(a+b)/2; (g if i%2 else s).rod(a,c,.0075,M['stepi_lv' if i%2 else 'stepi_copper'],8); (g if i%3==0 else s).rod(c,b,.0075,M['stepi_lw' if i%3==0 else 'stepi_ivory'],8); [s.sph(tuple(p),.021,M[m],8) for p,m in((a,'stepi_gold'),(b,'stepi_steel'))]
    s.cyl((0,0,0),.17,.03,M['stepi_brass'],48); s.cyl((0,0,.03),.008,1.0,M['stepi_steel'],10)
    for m,n in((s,'dna'),(g,'dnag')): o=m.obj('stepi_'+n,0,True); o.matrix_world=R.F@Matrix.Translation((x,y,z))@Matrix.Rotation(1.75,4,'Z'); o['lg']='glow' if n=='dnag' else 'int'
def ex_wafer(R,x,y,z,rot):
    L=Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z'); b=MB(R.F@L)
    for i,(o,q) in enumerate(((.13,.24),(0,.21),(-.13,.18))):      # +y 를 향해 겹쳐 선 웨이퍼 3장
        T=Matrix.Translation((o*.9,-o*1.3,.3+i*.0))@Matrix.Rotation(math.radians(-78),4,'X'); k=i*6%6; u0=(0,2/4,1/6,3/4) if i%2 else (0,0,1/6,1/4); disc(R,L@T,q,'stepi_wafer',(u0[0],u0[1]+(0 if i%2==0 else .25),u0[2],u0[3]+(0 if i%2==0 else .25)),name='wafer'); b.cyl(T@Vector((0,0,-.004)),q+.001,.003,M['stepi_steel'],96,axis=T.to_3x3()@Vector((0,0,1)))
        b.box((o*.9,-o*1.3-.0,.03),(.2,.07,.05),M['stepi_brass'])
    b.box((0,0,.006),(.62,.6,.012),M['stepi_wal']); b.obj('waf',.003,True)
def ex_sat(R,x,y,z,rot):
    b=MB(R.F@Matrix.Translation((x,y,z+.44))@Matrix.Rotation(rot,4,'Z')@Matrix.Rotation(.3,4,'Y')@Matrix.Rotation(-.5,4,'X')); b.box((0,0,0),(.17,.17,.24),M['stepi_foil']); b.box((0,0,.125),(.15,.15,.012),M['stepi_steel']); b.lathe((0,0,.15),[(.001,0),(.05,.012),(.085,.045),(.09,.05),(.085,.052),(.05,.02),(.001,.008)],M['stepi_steel'],40); b.rod((0,0,.15),(0,0,.23),.004,M['stepi_steel'],8); b.cyl((0,.086,.03),.03,.05,M['stepi_blk'],24,axis=Vector((0,1,0)))
    for a in(-1,1):
        b.rod((a*.08,0,0),(a*.13,0,0),.007,M['stepi_steel'],10)
        for i in range(2): X0=a*(.21+i*.155); b.box((X0,0,0),(.148,.008,.2),M['stepi_steel']); [b.box((X0+(j-1.5)*.035,k,(q-2)*.037),(.032,.004,.034),M['stepi_cell']) for j in range(4) for q in range(5) for k in(.006,-.006)]
    b.obj('sat',.0015,True); b=MB(R.F@Matrix.Translation((x,y,z))); b.cyl((0,0,0),.13,.02,M['stepi_brass'],48); b.rod((0,0,.02),(0,0,.36),.007,M['stepi_steel'],10); b.obj('sat_st',.001,True)
def ex_tokamak(R,x,y,z):
    b=MB(R.F@Matrix.Translation((x,y,z+.33))); g=MB(R.F@Matrix.Translation((x,y,z+.33))); q0=.21
    g.lathe((0,0,0),[(q0+.05*math.cos(a),.075*math.sin(a)) for a in np.linspace(0,TAU,25)],M['stepi_lplasma'],96); b.cyl((0,0,-.2),.045,.4,M['stepi_copper'],32); [b.cyl((0,0,-.19+i*.045),.052,.02,M['stepi_steel'],32) for i in range(9)]
    for i in range(16):
        a=i*TAU/16; c,s=math.cos(a),math.sin(a); P=[(q0+.02+(.115+.035*math.cos(t))*math.cos(t),.165*math.sin(t)) for t in np.linspace(0,TAU,33)]
        tube(b,[(p*c,p*s,h) for p,h in P],.0125,M['stepi_steel' if i%2 else 'stepi_brass'],8)
    for h,q in((.12,.36),(-.12,.36),(.2,.2),(-.2,.2)): b.lathe((0,0,h),[(q,-.012),(q+.02,-.012),(q+.02,.012),(q,.012),(q,-.012)],M['stepi_copper'],96)
    for i in range(8): a=i*TAU/8+.2; b.rod((.33*math.cos(a),.33*math.sin(a),-.12),(.33*math.cos(a),.33*math.sin(a),-.33),.009,M['stepi_steel'],10)
    b.cyl((0,0,-.33),.38,.02,M['stepi_brass'],96); b.obj('tok',0,True); o=g.obj('tokg',0,True); o['lg']='glow'
def ex_chip(R,x,y,z,rot):
    L=Matrix.Translation((x,y,z+.3))@Matrix.Rotation(rot,4,'Z')@Matrix.Rotation(math.radians(58),4,'X'); b=MB(R.F@L); r=R_(5); b.box((0,0,0),(.6,.46,.014),M['stepi_cell']); b.box((0,0,.01),(.34,.3,.008),M['stepi_matt']); b.box((0,0,.02),(.15,.15,.014),M['stepi_steel'])
    for a in(-1,1): [b.box((a*.12,(j-1.5)*.062,.02),(.055,.05,.013),M['stepi_blk']) for j in range(4)]
    for _ in range(190):
        u,v=r.uniform(-.28,.28),r.uniform(-.21,.21)
        if abs(u)<.18 and abs(v)<.16: continue
        b.box((u,v,.011),(.012,.007,.009),M[r.choice(['stepi_gold','stepi_ivory','stepi_blk','stepi_copper'])],r.choice([0,1.5708]))
    for i in range(44): b.box((-.27+i*.0125,-.222,.0075),(.008,.014,.002),M['stepi_gold'])
    b.obj('chip',.001); disc(R,L@Matrix.Translation((0,0,.0275)),.07,'stepi_wafer',(0,.75,1/6,1),name='die'); b=MB(R.F@Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z')); b.box((0,.05,.1),(.3,.03,.2),M['stepi_brass'],0,(-.35,'X')); b.box((0,0,.008),(.5,.4,.016),M['stepi_wal']); b.obj('chip_st',.003)
def ports(R,X_=35.9,y0=.5,y1=11.2):
    """원형창 벽: 신기술을 들여다보는 창들이 황동 선으로 이어진다"""
    b=R.mb(); s=R.mb(); g=R.mb(); r=R_(16); b.b(X_-.05,X_,y0,y1,.1,3.42,M['stepi_wall']); [b.b(X_-.053,X_-.049,y-.002,y+.002,.1,3.42,M['stepi_matt']) for y in np.arange(y0+1.19,y1,1.19)]; g.b(X_-.07,X_-.05,y0,y1,.1,.115,M['stepi_lv']); g.b(X_-.07,X_-.05,y0,y1,3.4,3.415,M['stepi_lw'])
    D=[(5.75,1.78,.82)]; t=0
    while len(D)<44 and t<9000:
        t+=1; q=r.choice([.5,.4,.33,.26,.2,.15]) if len(D)>9 else r.choice([.56,.46,.4]); y,z=r.uniform(y0+q+.12,y1-q-.12),r.uniform(.24+q,3.28-q)
        if all(math.hypot(y-a,z-c)>q+e+.085 for a,c,e in D): D.append((y,z,q))
    o=list(range(24)); r.shuffle(o); o=[10]+[k for k in o if k!=10]; W=Matrix(((0,0,-1,0),(-1,0,0,0),(0,1,0,0),(0,0,0,1)))      # 로컬 +z → -x, +x → -y
    for i,(y,z,q) in enumerate(D):
        j,k=divmod(o[i%24],6); e=1/256; disc(R,Matrix.Translation((X_-.075,y,z))@W,q*.94,'stepi_port',(k/6+e,1-(j+1)/4+e,(k+1)/6-e,1-j/4-e),glow=True,name='port'); T=[(q*.93,0),(q*.93,.035),(q*.955,.05),(q,.05),(q*1.03,.03),(q*1.03,-.03)]; n=64; vs=[(X_-.05-h,y+p*math.cos(a),z+p*math.sin(a)) for a in np.arange(n)*TAU/n for p,h in T]; m=len(T); s.add(vs,[(i_*m+c,i_*m+c+1,((i_+1)%n)*m+c+1,((i_+1)%n)*m+c) for i_ in range(n) for c in range(m-1)],M['stepi_brass'])
        s.cyl((X_-.03,y,z),q*1.0,.012,M['stepi_blk'],48,axis=Vector((-1,0,0)))
    P=[Vector((X_-.062,y,z)) for y,z,_ in D]
    for i,j in knn(P,2,1.9):
        d=(P[j]-P[i]).normalized(); a,c=P[i]+d*D[i][2]*1.03,P[j]-d*D[j][2]*1.03
        if (c-a).dot(d)>.03: s.rod(a,c,.007,M['stepi_brass'],8); g.sph(tuple((a+c)/2),.017,M['stepi_lw'],8)
    R.out(b,'pw',.002); R.out(s,'pws',0,True); R.out(g,'pwg',0,True,glow=True)
def room2(R):
    F=R.F; b=R.mb(); s=R.mb(); g=R.mb(); cx,cy=27.2,6.1; r=R_(4); quantum(R,cx,cy); ports(R)
    V=[(22.9,5.5),(26.0,2.55),(24.5,4.0),(32.3,8.9),(29.9,1.6),(33.3,5.9)]; Z=[vitrine(R,*v) for v in V]
    ex_dna(R,*V[0],Z[0]); ex_wafer(R,*V[1],Z[1],math.radians(28)); ex_tokamak(R,*V[2],Z[2]); ex_sat(R,*V[3],Z[3],math.radians(70)); arm(R,'stepi_arm',*V[4],Z[4],2.4,1.25); _,B_,_=I.ANIM.pop('stepi_arm'); bpy.data.objects['stepi_arm'].matrix_world=B_@Matrix.Rotation(math.pi+.55*math.sin(7.9),4,'Z'); ex_chip(R,*V[5],Z[5],math.radians(-118))
    b.b(18.05,35.95,.12,YW,3.565,3.578,M['stepi_night'])
    for i in range(32):                                     # 천장 햇살: 냉동기에서 뻗는 빛줄
        a=i*TAU/32; c,q=math.cos(a),math.sin(a); L=[3.4,2.5,4.2,2.7][i%4]; lim=min([L]+[(v)/abs(k) for v,k in((abs((10.9 if q>0 else .7)-cy)-1.9,q),(abs((35.6 if c>0 else 18.4)-cx)-1.9,c)) if abs(k)>1e-3]); m=(cx+c*(1.88+lim/2),cy+q*(1.88+lim/2),3.235); b.box(m,(lim,.034,.05),M['stepi_brass'],a); g.box((m[0],m[1],3.208),(lim-.03,.018,.005),M['stepi_lw' if i%4 else 'stepi_lv'],a)
    ann(b,(cx,cy),2.55,2.585,.02,.0245,M['stepi_brass'],n=160); ann(b,(cx,cy),4.0,4.02,.02,.0245,M['stepi_brass'],n=160); [b.box((cx+3.28*math.cos(a),cy+3.28*math.sin(a),.0215),(1.4,.012,.006),M['stepi_brass'],a) for a in np.arange(0,TAU,TAU/16)]
    lectern(R,31.3,10.75,math.radians(212),'stepi_ui1')
    # 왼쪽: 시제품 작업대와 소재 서가
    fins(b,g,18.3,26.8,YW-.02); shelf(R,27.0,35.8,8)
    b.b(20.6,26.2,16.5,17.7,.88,.93,M['stepi_wal']); [b.b(x,x+.05,16.6,17.6,.02,.88,M['stepi_brass']) for x in(20.9,23.375,25.85)]; b.b(20.9,25.9,17.08,17.12,.2,.24,M['stepi_brass'])
    for i in range(5): inst(R,'stepi_stool',stool,21.3+i*1.05,16.05,.02,i,bevel=.01)
    for i,(n,x,a,q) in enumerate((('industrial_microscope',21.2,2.8,1),('classic_laptop',22.4,3.0,.55),('clipboard',23.2,.4,1),('chemistry_set',24.2,0,1),('binder_notebook',25.2,.3,1),('potted_plant_02',25.8,0,.7))): place(n,F,x,17.0,.935,a,q)
    pend(R,g,s,[(21.6+i*1.8,17.05) for i in range(3)]); b.b(29.4,34.0,16.3,17.5,.7,.74,M['stepi_wal']); [b.cyl((x,16.9,.02),.05,.68,M['stepi_brass'],24) for x in(30.4,33.0)]; [b.cyl((x,16.9,.02),.36,.018,M['stepi_brass'],48) for x in(30.4,33.0)]
    for i in range(4): inst(R,'stepi_chair',cchair,30.0+i*1.13,15.95,.02,r.uniform(-.15,.15),bevel=0); inst(R,'stepi_chair',cchair,30.0+i*1.13,17.85,.02,math.pi+r.uniform(-.15,.15),bevel=0)
    pend(R,g,s,[(30.6+i*1.15,16.9) for i in range(3)]); place('classic_laptop',F,31.0,16.7,.745,math.pi,.5); place('office_notepads',F,32.3,17.1,.745,.4); plant(R,28.0,18.4,s=1.25,rot=4); plant(R,35.0,18.4,s=1.15,rot=1)
    track(R,20,34,10.6,[(22.5,(22.9,5.5,1.2)),(25,(cx,cy,1.6)),(29,(cx,cy,1.8)),(31.4,(32.3,8.9,1.2)),(33.0,(33.3,5.9,1.2))],e=42); track(R,20,34,1.0,[(23,(24.5,4.0,1.2)),(25,(26.0,2.55,1.2)),(31,(29.9,1.6,1.2))],e=34)
    fill(R,19.5,34.5,2,10.4,1000,(.87,.88,1)); fill(R,19.5,34.5,15,19,720,(1,.92,.82))
    R.out(b,'s2',.003); R.out(s,'s2s',0,True); R.out(g,'s2g',0,True,glow=True)
# ---------- 3. 미래전략 극장 (글로벌전략본부) ----------
CC=Vector((44.5,6.3,0))
GW=1.
def gate(R):
    """시간의 문: 호두나무와 황동으로 짠 아치 12겹. 안쪽 홈에 숨긴 빛이 남색에서 여명빛으로 물든다"""
    n=12; Pv=Vector((-AX.y,AX.x,0)); Zv=Vector((0,0,1)); b=R.mb(); g=R.mb(); s=R.mb(); G0=CC+AX*1.75
    def sec(mb,c,r0,r1,a0,a1,zc,m,K=72):
        th=[(1,-zc)]+[(math.cos(t),math.sin(t)) for t in np.linspace(0,math.pi,K+1)]+[(-1,-zc)]; vs=[]
        for i,(u,v) in enumerate(th):
            leg=i in(0,len(th)-1)
            for q,w in((r0,a0),(r1,a0),(r1,a1),(r0,a1)): vs.append(c+AX*w+Pv*(u*q)+Zv*(zc+(v if leg else v*q)))
        k=len(th); mb.add(vs,[(i*4+q,i*4+(q+1)%4,(i+1)*4+(q+1)%4,(i+1)*4+q) for i in range(k-1) for q in range(4)]+[(3,2,1,0),(k*4-4,k*4-3,k*4-2,k*4-1)],m)
    for i,c in enumerate(TCOL): mat(f'stepi_g{i}',c,.5,emit=1.25 if i<4 else 1.05)
    for i in range(n):
        t=i/(n-1); c=G0+AX*(i*.56); q=2.84-1.5*t**.85; zc=.14; w=.135-.03*t; h=.26-.08*t
        sec(b,c,q,q+h,-w,w,zc,M['stepi_arch']); sec(s,c,q+h,q+h+.014,-w-.006,w+.006,zc,M['stepi_abrass']); sec(s,c,q-.012,q+.012,-w-.010,-w+.016,zc,M['stepi_abrass']); sec(s,c,q-.012,q+.012,w-.016,w+.010,zc,M['stepi_abrass']); sec(s,c,q+h*.5-.004,q+h*.5+.004,-w-.004,-w+.004,zc,M['stepi_abrass'])      # 나무 몸통, 바깥 테, 안쪽 모서리 테, 앞면 상감
        sec(g,c,q-.004,q+.004,-w*.30,w*.30,zc,M[f'stepi_g{i}'])                                                       # 홈 안의 빛
        for a in(-1,1): p=c+Pv*a*(q+h/2); s.box((p.x,p.y,.045),(w*2+.05,h+.06,.05),M['stepi_abrass'],math.radians(-30))
    e=G0+AX*(n*.56-.32); q=1.36; pts=[(q,-.12)]+[(q*math.cos(a),.14+q*math.sin(a)) for a in np.linspace(0,math.pi,64)]+[(-q,-.12)]; me=bpy.data.meshes.new('dawn'); me.from_pydata([tuple(e-Pv*u+Zv*z) for u,z in pts],[],[tuple(range(len(pts)))]); me.uv_layers.new(name='UVMap').data.foreach_set('uv',[v for u,z in pts for v in(.5+u/2.8,.474+(z-.5)/2.8)]); me.materials.append(M['stepi_dawn']); o=bpy.data.objects.new('dawn',me); bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F; o['lg']='glow'
    sec(b,e+AX*.03,.001,q+.05,0,.04,.14,M['stepi_blk'])
    for i in range(0,n,2): c=G0+AX*(i*.56+.28); R.glow(c.x,c.y,2.6-1.25*i/n,.4,1.2,5,tuple(hexc(TCOL[i])[:3]),math.radians(-30))
    for u,z,t,e in((-3.3,2.9,1.9,95),(3.3,2.9,1.9,95),(-1.9,3.35,2.9,60),(1.9,3.35,2.9,60)): c=G0-AX*1.7+Pv*u; k=G0+Pv*u*.86; R.spot((c.x,c.y,min(z,3.4)),(k.x,k.y,t),e*GW,62,(1,.84,.62))      # 아치 앞면을 쓰는 조명
    R.out(b,'gate',.006,True); R.out(s,'gate_s',.0,True); R.out(g,'gate_g',0,True,glow=True)
def cchair(b):
    """세로 골(채널) 등받이 벨벳 의자"""
    V,B_=M['stepi_velvet'],M['stepi_brass']; b.lathe((0,0,.40),[(.001,0),(.24,0),(.262,.012),(.272,.04),(.268,.075),(.245,.1),(.2,.112),(.001,.116)],V,48); n=25
    for i in range(n):
        u=i/(n-1); a=math.radians(166+208*u); k=min(u,1-u)*2; v=min(1,max(0,(k-.05)/.5)); h=.62+.23*v*v*(3-2*v); q=.0335; b.lathe((.292*math.cos(a),.292*math.sin(a),.40),[(.001,.03),(q*.8,.03),(q,.045),(q,h-.40-.03),(q*.82,h-.40-.01),(q*.45,h-.40),(.001,h-.40+.002)],V,12)
    ann(b,(0,0),.318,.33,.44,.6,M['stepi_dkw'],math.radians(166),math.radians(374),44); b.cyl((0,0,.03),.024,.38,B_,24); b.lathe((0,0,.0),[(.001,.034),(.05,.03),(.12,.02),(.225,.012),(.235,.007),(.235,0)],B_,56); b.cyl((0,0,.37),.12,.03,M['stepi_blk'],32)
def stool(b): b.lathe((0,0,.6),[(.001,0),(.17,0),(.185,.015),(.187,.06),(.17,.085),(.001,.092)],M['stepi_velvet'],40); b.cyl((0,0,.02),.022,.58,M['stepi_brass'],20); b.lathe((0,0,0),[(.001,.022),(.19,.012),(.2,.006),(.2,0)],M['stepi_brass'],48); ann(b,(0,0),.135,.15,.24,.255,M['stepi_brass'],n=40); [b.rod((0,0,.247),(.14*math.cos(a),.14*math.sin(a),.247),.006,M['stepi_brass'],8) for a in(0,2.1,4.2)]
def council(R):
    """둥근 협력 회의장. 움직이는 것은 지구본(southglobe)뿐이다"""
    F=R.F; b=R.mb(); g=R.mb(); s=R.mb(); a0,a1=math.radians(78),math.radians(222); C=(CC.x,CC.y); r=R_(9)
    ann(b,C,2.72,4.3,.02,.17,M['stepi_carpet'],a0-.05,a1+.05,120); [ann(b,C,q,q+.04,.02,.16,M['stepi_blk'],a0-.05,a1+.05,120) or ann(b,C,q-.003,q+.043,.16,.177,M['stepi_brass'],a0-.05,a1+.05,120) for q in(2.70,4.28)]; ann(g,C,2.692,2.70,.05,.075,M['stepi_uw'],a0-.05,a1+.05,120); ann(g,C,4.32,4.328,.05,.075,M['stepi_edge'],a0-.05,a1+.05,120)
    for q,z,n in((1.75,.02,7),(3.02,.17,11)):
        ann(b,C,q,q+.56,z+.7,z+.735,M['stepi_wal'],a0,a1,120); ann(s,C,q-.006,q+.004,z+.692,z+.742,M['stepi_brass'],a0,a1,120); ann(b,C,q+.05,q+.08,z,z+.7,M['stepi_blk'],a0,a1,120); ann(g,C,q+.03,q+.045,z+.66,z+.675,M['stepi_lw'],a0,a1,120)
        for a in np.arange(a0+.01,a1,.034/q*1.75): s.box((C[0]+(q+.042)*math.cos(a),C[1]+(q+.042)*math.sin(a),z+.33),(.016,.012,.62),M['stepi_brass'],a)
        for i in range(n):
            a=a0+(a1-a0)*(i+.5)/n; c,e=math.cos(a),math.sin(a); p=lambda d,o=0:(C[0]+(q+d)*c-o*e,C[1]+(q+d)*e+o*c); inst(R,'stepi_chair',cchair,*p(.92),z,a+math.pi/2+r.uniform(-.22,.22),1.,bevel=0)
            x,y=p(.16,.18); s.cyl((x,y,z+.735),.028,.014,M['stepi_blk'],24); tube(s,bez((x,y,z+.74),(x,y,z+.93),(x+.02*c,y+.02*e,z+1.0),(x+.1*c,y+.1*e,z+1.03),10),.0042,M['stepi_blk'],8); s.cyl((x+.1*c,y+.1*e,z+1.03),.009,.05,M['stepi_blk'],12,axis=Vector((c,e,.25))); g.cyl((x+.092*c,y+.092*e,z+1.028),.0105,.008,M['stepi_lv'],12,axis=Vector((c,e,.25)))
            I.scr(F,(*p(.2,-.06),z+.845),.3,.18,f'stepi_ui{i%3}',a-math.pi/2,-.25,e=1.5,frame_=False); x,y=p(.2,-.06); b.box((x-.012*c,y-.012*e,z+.84),(.012,.31,.19),M['stepi_blk'],a,(.0,'Y')); b.box((x,y,z+.742),(.1,.2,.012),M['stepi_blk'],a)
            x,y=p(.38,.08); b.box((x,y,z+.741),(.23,.32,.012),M['stepi_wall'],a+.06*(i%3-1)); b.box((x+.004*c,y+.004*e,z+.7485),(.2,.28,.003),M['r_print'],a+.06*(i%3-1)); s.rod((*p(.38,-.13),z+.742),(*p(.5,-.12),z+.742),.0045,M['stepi_brass'],8)
    # 천장의 동심 빛호
    for q in(1.55,2.35,3.15,3.95): ann(b,C,q,q+.05,3.2,3.26,M['stepi_brass'],a0,a1,120); ann(g,C,q+.01,q+.04,3.195,3.2,M['stepi_ring'],a0,a1,120); [b.cyl((C[0]+(q+.025)*math.cos(a),C[1]+(q+.025)*math.sin(a),3.26),.004,.3,M['r_blk'],6) for a in np.linspace(a0+.1,a1-.1,5)]
    southglobe(R,b,s,g,a0,a1)
    R.out(b,'cou',.003); R.out(s,'cou_s',0,True); R.out(g,'cou_g',0,glow=True)
GC=Vector((44.62,6.80,1.80)); GR=.76      # 카메라에서 볼 때 아치 한가운데에 오는 자리
SOUTH=[('IND',79,22),('KEN',38,1),('EGY',30,27),('ZAF',25,-29),('NGA',8,10),('MAR',-7,32),('BRA',-53,-10),('ARG',-65,-35),('COL',-73,4),('MEX',-102,23),('IDN',114,-2),('VNM',107,15),('THA',101,15)]      # 켜지는 차례(지구본이 도는 차례). 나라 고르기는 연출
def globemaps(W=4096):
    """땅, 켜질 나라의 차례, 경위선을 그린다"""
    from PIL import Image,ImageDraw,ImageFilter
    H=W//2; J=json.load(open(ROOT+'/data/c50.json'))['features']; land_,idx,line=(Image.new('L',(W,H),0) for _ in range(3)); dl,di,dg=(ImageDraw.Draw(q) for q in(land_,idx,line)); xy=lambda r:[((x+180)/360*W,(90-y)/180*H) for x,y in r]; N={k:i for i,(k,_,_) in enumerate(SOUTH)}
    for f in J:
        g=f['geometry']; k=N.get(f['properties']['ADM0_A3'])
        for P in([g['coordinates']] if g['type']=='Polygon' else g['coordinates']):
            Q=xy(P[0]); dl.polygon(Q,fill=255)
            if k is not None: di.polygon(Q,fill=(k+1)*16); 
            [dl.polygon(xy(h),fill=0) for h in P[1:]]; dg.line(Q+Q[:1],fill=170,width=3)
    for a in range(0,360,15): dg.line([(a/360*W,H*.03),(a/360*W,H*.97)],fill=105,width=3)
    for a in range(15,180,15): dg.line([(0,a/180*H),(W,a/180*H)],fill=105,width=5 if a==90 else 3)
    on=idx.point(lambda v:255 if v else 0); idx=idx.filter(ImageFilter.MaxFilter(7)); r=np.stack([np.asarray(q.filter(ImageFilter.GaussianBlur(1.1)),'f4')/255 for q in(land_,line,on)]+[np.ones((H,W),'f4')],-1); e=np.asarray(idx,'f4')/255; e=np.stack([e,e,e,np.ones_like(e)],-1); o=[]
    for n,a in(('stepi_gmap',r),('stepi_gidx',e)): im=bpy.data.images.new(n,W,H,float_buffer=False,is_data=True); im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(a[::-1].astype('f4').ravel()); im.update(); o.append(im)
    return o
def southglobe(R,b,s,g,a0,a1):
    """동작(12초): 남쪽이 위로 온 지구본이 천천히 돌고, 앞으로 온 나라가 하나씩 켜질 때마다 탁자 앞 점검문의 등이 하나씩 켜진다"""
    F=R.F; br,db=M['stepi_abrass'],M['stepi_dbrass']; cam=Vector(LABS[2][1]); vd=(GC-cam); vd.z=0; vd.normalize(); rt=Vector((vd.y,-vd.x,0)); T_=ACT[2]
    ax=(Vector((0,0,1))*math.cos(math.radians(23.4))-rt*math.sin(math.radians(23.4))).normalized()                    # 남극 쪽 축
    z_=-ax; x_=(-vd-z_*(-vd).dot(z_)).normalized(); y_=z_.cross(x_); A=Matrix((x_,y_,z_)).transposed().to_4x4()      # 로컬 z=북극, x=보는 이
    mp,ix=globemaps(); m=mat('stepi_globe','#0b1230',.1,0,coat=.9); N,p=nt(m); uv=N.n('ShaderNodeUVMap').outputs[0]; t=N.n('ShaderNodeTexImage',Vector=uv); t.image=mp; c=N.n('ShaderNodeSeparateColor',i0=t.outputs[0]); t2=N.n('ShaderNodeTexImage',{'interpolation':'Closest'},Vector=uv); t2.image=ix; k=N.math('SUBTRACT',N.math('DIVIDE',N.math('MULTIPLY',t2.outputs[0],255.),16.),1.)
    land_,line,on=c.outputs[0],N.math('MULTIPLY',c.outputs[1],.62),c.outputs[2]; v=N.n('ShaderNodeTexCoord').outputs['Object']; n1=N.noise(v,9,6,.62); n2=N.noise(N.n('ShaderNodeMapping',Vector=v,Scale=(150,150,9)).outputs[0],1,3); met=N.n('ShaderNodeClamp',i0=N.math('ADD',land_,N.math('MULTIPLY',line,.75))).outputs[0]
    brass=N.mix(N.ramp(n1,[(.32,0.),(.68,1.)]),hexc('#a87a3e'),hexc('#efc684')); sea=N.mix(N.ramp(n1,[(.3,0.),(.7,1.)]),hexc('#050918'),hexc('#101c46')); N.t.links.new(N.mix(met,sea,brass),p.inputs['Base Color']); N.t.links.new(N.math('MULTIPLY',met,.80),p.inputs['Metallic']); N.t.links.new(N.math('ADD',N.math('MULTIPLY',met,N.math('ADD',.24,N.math('MULTIPLY',N.math('ADD',N.math('MULTIPLY',n1,.6),N.math('MULTIPLY',n2,.4)),.26))),N.math('ADD',.055,N.math('MULTIPLY',n1,.05))),p.inputs['Roughness'])
    bp=N.n('ShaderNodeBump',Strength=.9,Distance=.007,Height=N.math('ADD',land_,N.math('MULTIPLY',n1,N.math('MULTIPLY',land_,.35)))); N.t.links.new(bp.outputs[0],p.inputs['Normal'])
    H_,V_=N.n('ShaderNodeValue'),N.n('ShaderNodeValue'); H_.outputs[0].default_value=13.; V_.outputs[0].default_value=1.; lit=lambda N,k,H_,V_:N.math('MAXIMUM',V_.outputs[0],N.n('ShaderNodeClamp',i0=N.math('SUBTRACT',H_.outputs[0],k)).outputs[0])
    p.inputs['Emission Color'].default_value=hexc('#ffa94d'); N.t.links.new(N.math('MULTIPLY',N.math('MULTIPLY',on,lit(N,k,H_,V_)),N.math('ADD',1.5,N.math('MULTIPLY',n1,2.2))),p.inputs['Emission Strength'])
    nu,nv=192,96; vs=[]; uvs=[]; fs=[]
    for j in range(nv+1):
        la=math.pi*(j/nv-.5)
        for i in range(nu+1): lo=TAU*(i/nu-.5); vs.append((GR*math.cos(la)*math.cos(lo),GR*math.cos(la)*math.sin(lo),GR*math.sin(la))); uvs.append((i/nu,j/nv))
    fs=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]; me=bpy.data.meshes.new('stepi_globe'); me.from_pydata(vs,[],fs); me.uv_layers.new(name='UVMap').data.foreach_set('uv',[w for f in fs for i in f for w in uvs[i]]); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(fs)); o=bpy.data.objects.new('stepi_globe',me); bpy.context.scene.collection.objects.link(o); o['lg']='glow'; o.matrix_world=F@Matrix.Translation(GC)@A
    # 보는 이 앞에 오는 경도: 58°E 에서 서쪽으로 한 바퀴
    turn=lambda x:steady((x-.9)/10.3,.22); lon=lambda x:62.-360.*turn(x); mv(o,2,lambda x:Matrix.Rotation(-math.radians(lon(x)),4,'Z'))
    near=lambda l,x:abs((l-lon(x)+180)%360-180); ON=[]; x0=2.2
    for i,(_,l,_) in enumerate(SOUTH): X=[x for x in np.arange(x0,11.0,.02) if near(l,x)<36] or [x0]; ON.append(max(X[0],2.2+.10*i)); x0=ON[-1]+.42
    print('나라가 켜지는 때',[round(x,1) for x in ON],'중심에서',[round(near(l,x)) for (_,l,_),x in zip(SOUTH,ON)])
    val=lambda x:(sum(I.smooth((x-q)/.55) for q in ON),kf(x,(.7,1.),(1.9,0.)) if x<2 else 0.)
    # 받침: 눈금 새긴 자오환(반쪽), 축, 호두나무 기둥
    W=GR+.065; k_=MB(); J=Matrix((rt,vd,Vector((0,0,1)))).transposed().to_4x4(); base=F@Matrix.Translation(GC)@J; tl=math.radians(23.4)      # 이 좌표: x=화면 오른쪽, y=안쪽, z=위
    AR=lambda a,r,y=0:(r*math.sin(a),y,r*math.cos(a)); th=np.linspace(-tl,math.pi-tl,97); vs=[AR(a,r,y) for a in th for r,y in((W-.004,-.022),(W+.034,-.022),(W+.034,.022),(W-.004,.022))]; k_.add(vs,[(i*4+q,(i+1)*4+q,(i+1)*4+(q+1)%4,i*4+(q+1)%4) for i in range(96) for q in range(4)]+[(3,2,1,0),(96*4,96*4+1,96*4+2,96*4+3)],br)
    for i in range(1,36): a=th[0]+math.pi*i/36; l=.022 if i%3 else .032; k_.add([AR(a+da,r,-.0228) for r,da in((W+.002,-.0016),(W+.002+l,-.0016),(W+.002+l,.0016),(W+.002,.0016))],[(0,1,2,3)],M['stepi_matt'])
    for a in(-tl,math.pi-tl): k_.rod(AR(a,GR-.01),AR(a,W+.075),.012,db,20); k_.cyl(AR(a,W+.030),.030,.022,br,32,axis=Vector(AR(a,1.))); k_.sph(AR(a,W+.078),.02,br,14)
    o=k_.obj('stepi_meridian',.0015,True); o.matrix_world=base
    zb=GC.z-W; b.lathe((GC.x,GC.y,.02),[(.001,0),(.46,0),(.47,.01),(.47,.045),(.45,.06),(.33,.075),(.20,.10),(.12,.16),(.085,.26),(.075,.42),(.082,.56),(.105,.66),(.12,.70),(.12,.735),(.001,.735)],M['stepi_arch'],96); s.lathe((GC.x,GC.y,.02),[(.471,.008),(.478,.012),(.478,.030),(.471,.034)],br,96); s.lathe((GC.x,GC.y,.02),[(.124,.70),(.132,.704),(.132,.728),(.124,.732)],br,64); s.lathe((GC.x,GC.y,.755),[(.12,0),(.09,.012),(.045,.03),(.034,.06),(.034,zb-.755-.05),(.05,zb-.755-.035),(.05,zb-.755-.02),(.001,zb-.755-.02)],br,48)
    # 점검문 열셋: 황동 틀에 낀 유리와 그 위의 등
    m=mat('stepi_check','#ffb765',.35,coat=.4); N,p=nt(m); H2,V2=N.n('ShaderNodeValue'),N.n('ShaderNodeValue'); H2.outputs[0].default_value=13.; V2.outputs[0].default_value=1.; at=N.n('ShaderNodeAttribute',{'attribute_name':'idx'}).outputs[2]; N.t.links.new(N.math('ADD',.10,N.math('MULTIPLY',lit(N,at,H2,V2),6.5)),p.inputs['Emission Strength']); p.inputs['Emission Color'].default_value=hexc('#ffb45c'); p.inputs['Base Color'].default_value=hexc('#c98f4e')
    la=MB(F); id_=[]; gl=MB(F); C=(CC.x,CC.y); q0,z0=3.075,.905
    for i in range(13):
        a=a0+.09+(a1-a0-.18)*i/12; c,e=math.cos(a),math.sin(a); O=Matrix.Translation((C[0]+q0*c,C[1]+q0*e,z0))@Matrix.Rotation(a+math.pi/2,4,'Z'); fr=MB(O); w,h=.092,.40        # 로컬 x=옆, y=안팎
        fr.b(-w-.02,w+.02,-.034,.034,0,.016,br); [fr.b(d*w-.007,d*w+.007,-.010,.010,.016,h,br) for d in(-1,1)]; fr.b(-w-.007,w+.007,-.010,.010,h-.012,h+.004,br); fr.lathe((0,0,h+.004),[(.001,0),(.036,0),(.040,.006),(.040,.014),(.030,.018)],br,32); s.v+=[]; n0=len(s.v); s.v+=fr.v; s.f+=[tuple(j+n0 for j in f) for f in fr.f]; s.m+=[s.mi(fr.mats[k]) for k in fr.m]
        n0=len(la.v); P=MB(O); P.lathe((0,0,h+.016),[(.030,0),(.0295,.012),(.024,.022),(.013,.029),(.001,.031)],m,28); la.add(P.v,[],m); la.f+=[tuple(j+n0 for j in f) for f in P.f]; la.m+=[la.mi(m)]*len(P.f); id_+=[float(i)]*len(P.v); P=MB(O); P.b(-w,w,-.002,.002,.016,h-.012,M['stepi_glass']); gl.add(P.v,P.f,M['stepi_glass'])
    o=la.obj('stepi_checklamps',0,True); o['lg']='glow'; o.data.attributes.new('idx','FLOAT','POINT').data.foreach_set('value',id_); gl.obj('stepi_checkglass',0)
    def fn(x):
        h,v=val(x)
        for q in(H_,H2): q.outputs[0].default_value=h
        for q in(V_,V2): q.outputs[0].default_value=v
    tick(R,2,fn); 
    for f,h,z,w,q,e,c in((-2.5,-1.7,3.02,.9,.9,34,(1,.90,.74)),(-2.0,1.9,3.02,.5,1.2,22,(1,.86,.66)),(-3.2,.2,2.95,.6,.6,14,(.86,.88,1))): k=GC+vd*f+rt*h; k.z=z; l=R.glow(0,0,0,w,q,e,c); l.matrix_world=F@(Matrix.Translation(k)@(GC-k).to_track_quat('-Z','Y').to_matrix().to_4x4())      # 금속에는 넓은 빛이 있어야 결이 보인다
def land():
    G=[p[0] for f in json.load(open(ROOT+'/data/land110.json'))['features'] for p in([f['geometry']['coordinates']] if f['geometry']['type']=='Polygon' else f['geometry']['coordinates'])]
    B_=[(min(q[0] for q in g),max(q[0] for q in g),min(q[1] for q in g),max(q[1] for q in g)) for g in G]
    def f(x,y):
        for g,(a,b,c,d) in zip(G,B_):
            if a<=x<=b and c<=y<=d:
                k=False
                for (x0,y0),(x1,y1) in zip(g,g[1:]):
                    if (y0>y)!=(y1>y) and x<(x1-x0)*(y-y0)/(y1-y0)+x0: k=not k
                if k: return True
        return False
    return f
def waves(R,X_=53.87,y0=4.6,y1=19.5):
    """혁신의 장기 파동: 황동 핀 사이로 새는 빛의 높이가 여섯 번의 물결을 그린다"""
    b=R.mb(); g=R.mb(); b.b(X_-.02,X_,y0,y1,.1,3.42,M['stepi_matt']); K=[(18.6,.7,1.0),(16.6,1.0,1.15),(14.3,1.4,1.3),(11.9,1.8,1.4),(9.2,2.35,1.5),(6.2,2.95,1.6)]
    for y in np.arange(y0+.05,y1,.1):
        v=[a*math.exp(-((y-c)/w)**2) for c,a,w in K]; k=int(np.argmax(v)); h=max(v); d=.05+.13*min(1,h/2.4); b.b(X_-.02-d,X_-.02,y-.013,y+.013,.1,3.42,M['stepi_brass']); m=M['stepi_u'+str([1,4,6,8,9,11][k])]
        n_=4; [g.b(X_-.03,X_-.02,y+.03,y+.07,.14+(h-.3)*i/n_ if h>.3 else .14,.14+(h-.3)*(i+1)/n_-.012 if h>.3 else .15,M['stepi_udim']) for i in range(n_)]; g.b(X_-.03,X_-.02,y+.03,y+.07,max(.14,h-.16),.2+h,m)
        for q in v:
            if q<h-.2 and q>.12: g.b(X_-.028,X_-.02,y+.03,y+.07,.17+q,.2+q,M['stepi_uw'])
    b.b(X_-.22,X_,y0-.03,y1,.02,.1,M['stepi_blk']); b.b(X_-.22,X_,y0-.03,y1,3.42,3.47,M['stepi_blk']); R.out(b,'wav',.002); R.out(g,'wavg',0,glow=True)
def drape(R,x0,x1,y=.86,z1=3.3):
    n=int((x1-x0)/.02); vs=[]; r=R_(int(x0*10)); ph=0; P=[]
    for i in range(n+1): ph+=.02*r.uniform(30,42); x=x0+(x1-x0)*i/n; P.append((x+.018*math.cos(ph),y+.075*math.sin(ph)))
    for z,k in((.03,1.12),(.4,1.05),(1.6,1.),(z1-.1,.85),(z1,.6)): vs+=[(x,y+(q-y)*k,z) for x,q in P]
    m=n+1; b=R.mb(); b.add(vs,[(j*m+i+1,j*m+i,(j+1)*m+i,(j+1)*m+i+1) for j in range(4) for i in range(n)],M['stepi_drape']); R.out(b,'drape',0,True); R.glow((x0+x1)/2,y+.42,3.25,x1-x0,.1,(x1-x0)*7,(.8,.7,1))
def room3(R):
    F=R.F; b=R.mb(); s=R.mb(); g=R.mb(); r=R_(6); gate(R); council(R); waves(R); b.b(36.05,53.95,.12,YW,3.565,3.578,M['stepi_night'])
    for x0,x1 in((36.3,38.6),(41.6,44.4),(46.6,53.7)): drape(R,x0,x1)
    b.b(36.2,53.8,.79,.93,3.3,3.36,M['stepi_brass'])
    for _ in range(700): x,y=r.uniform(36.2,53.8),r.uniform(.3,YW-.2); e=r.choice([.004,.005,.007,.01]); g.add([(x+e*math.cos(a),y+e*math.sin(a),3.56) for a in(0,-1.05,-2.1,-3.14,-4.19,-5.24)],[(0,1,2,3,4,5)],M['stepi_hstar'])
    shelf(R,36.4,45.8,12); fins(b,g,46.0,53.6,YW-.02); lounge(R,41.2,17.1,4); lounge(R,49.2,17.1,5,'sofa_02','mid_century_lounge_chair','modern_coffee_table_02'); plant(R,45.4,18.5,s=1.3,rot=2); plant(R,53.0,18.3,s=1.2,rot=5); pend(R,g,s,[(40.6,17.0),(41.8,17.0)])
    track(R,37.5,43,10.9,[(38.6,(42.2,8.8,.9)),(40.4,(41.6,6.4,.9)),(42.2,(44.5,6.3,1.4))],e=40); track(R,37.5,44,1.4,[(39.5,(42.4,5,.9)),(42.6,(44.5,6.3,1.4))],e=36)
    [R.spot((CC.x+q*math.cos(a),CC.y+q*math.sin(a),3.1),(CC.x+3.9*math.cos(a),CC.y+3.9*math.sin(a),.8),17,50,(1,.92,.85)) for q,a in((5.0,1.75),(5.0,2.3),(5.0,2.85),(5.0,3.4))]; [R.spot((CC.x+2.2*math.cos(a),CC.y+2.2*math.sin(a),3.1),(CC.x+2.5*math.cos(a),CC.y+2.5*math.sin(a),.8),30,60,(1,.88,.74)) for a in(1.7,2.4,3.1,3.7)]; fill(R,37.5,45,2,10.4,620,(.88,.87,1)); fill(R,46,53,6,10.8,260,(.82,.8,1)); fill(R,37.5,52.5,15,19,720,(1,.92,.82))
    R.out(b,'s3',.003); R.out(s,'s3s',0,True); R.out(g,'s3g',0,True,glow=True)
# ---------- 동선 ----------
def lane(R):
    b=R.mb(); g=R.mb()
    for x0,x1 in zip([.15]+[p+.2 for p in R.PX],[p-.2 for p in R.PX]+[53.6]):
        for y in(11.5,14.5): b.b(x0,x1,y-.03,y+.03,.02,.0245,M['stepi_brass']); g.b(x0,x1,y-.008,y+.008,.0245,.0255,M['stepi_lw'])
        for y in(11.7,14.3): b.b(x0+.3,x1-.3,y-.03,y+.03,3.12,3.16,M['stepi_brass']); g.b(x0+.32,x1-.32,y-.01,y+.01,3.112,3.12,M['stepi_lsoft'])
        [b.b(x0+.3,x1-.3,y-.03,y+.03,2.925,2.965,M['stepi_brass']) or g.b(x0+.32,x1-.32,y-.018,y+.018,2.918,2.925,M['stepi_lw']) for y in(11.53,14.47)]
        for x in np.arange(x0+.4,x1-.3,.24): b.b(x-.011,x+.011,11.55,14.45,2.96,3.11,M['stepi_fin'])
        for x in np.arange(x0+2,x1-1,4.4): R.light(x,13,2.94,3.6,1.6,170,(1,.93,.86)); R.glow(x,13,2.2,3.6,2.2,9,(1,.88,.74),up=True); R.light(x,13,2.2,3.6,2.4,110,(1,.92,.84)).rotation_euler=(R.F@Matrix.Rotation(math.pi,4,'X')).to_euler()
        b.b(x0-.03,x1+.03,.415,.475,.02,.45,M['stepi_wall']); b.b(x0-.03,x1+.03,.44,.74,.02,.135,M['stepi_blk']); b.b(x0-.03,x1+.03,.735,.745,.12,.137,M['stepi_brass']); g.b(x0,x1,.741,.746,.03,.05,M['stepi_ldim']); b.b(x0-.03,x1+.03,.08,.49,.45,.472,M['stepi_brass'])      # 창턱 마감
    R.out(b,'lane',.002); R.out(g,'laneg',0,glow=True)
LABS=[('system',(3.0,12.85,1.6),(10.1,6.5,1.7),21),('growth',(21.3,12.4,1.6),(28.0,6.0,1.66),21),('global',(38.6,12.75,1.7),(46.6,6.0,1.5),23)]
def build(R):
    FRM[0]=R.F.copy(); stepi_mats(); shell(R,fl=('stepi_floor',)*3,ceil=('open',)*3,wall='stepi_wall',door='stepi_brass')
    for f in(room1,room2,room3,lane): f(R)
