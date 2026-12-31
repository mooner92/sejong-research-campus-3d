"""산업연구원(KIET) 8층: AI 자율제조 로봇 셀 · 반도체와 이차전지 · 산업 공급망. 배치와 사물은 창작"""
from real import *
import bmesh
CEI=3.56; T4=Matrix.Translation; R4=Matrix.Rotation
# ------------------------------------------------------------------ 동작 공용: 한 방만 움직인다(다른 방에서 문 너머로 보일 때는 첫 장 자세로 멈춰 있다)
ACT={0:10,1:10,2:12}; OFFM=Matrix.Scale(1e-4,4); FR=[None]                          # 동작 한 바퀴(초)
def cam_in(i):
    """지금 카메라가 i 번 방에 있는지"""
    c=bpy.context.scene.camera
    if c is None or FR[0] is None: return True
    x=(FR[0].inverted()@c.location).x; return (0 if x<17 else 1 if x<33 else 2)==i
def move(o,i,fn): I.anim(o,'fn',lambda t:fn(I.lt(t,ACT[i]) if cam_in(i) else 0.)); return o
def run(o,i,fn):
    """벨트·톱니처럼 같은 모양이 계속 나아가는 것: fn(동작 안 시각, 지나간 바퀴 수)"""
    I.anim(o,'fn',lambda t:fn(*(lambda q:(q[1],int(q[0])))(divmod(t-I.T0,ACT[i]))) if cam_in(i) else fn(0.,0)); return o
def matte(o,lit=True):
    """바닥에 비치지 않게 한다(lit=False 면 둘레를 비추지도 않는다). 바닥에 흐릿하게 비친 상까지 움직이면 다시 그릴 넓이가 화면 전체가 된다"""
    o.visible_glossy=False; o.visible_diffuse=lit; return o
def rest(o,L=Matrix()):
    """바닥에 흐릿하게 비치는 모습은 첫 장 자세로 멈춘 복제품이 맡는다(카메라와 조명에는 보이지 않는다). L: 첫 장의 자세"""
    q=bpy.data.objects.new(o.name+'_rf',o.data); bpy.context.scene.collection.objects.link(q); q.matrix_world=o.matrix_world@L@Matrix.Scale(.985,4); q.visible_camera=q.visible_diffuse=q.visible_transmission=q.visible_volume_scatter=q.visible_shadow=False; q.visible_glossy=True
    if o.get('lg'): q['lg']=o['lg']
    return o
def ramp(x,a,b): return I.smooth((x-a)/(b-a))
def lerpk(x,K):
    """K=[(초, (값..)), ...] 를 부드럽게 잇는다. 마지막 자세는 처음과 같아야 한다"""
    if x<=K[0][0]: return K[0][1]
    for (a,p),(b,q) in zip(K,K[1:]):
        if x<=b: u=ramp(x,a,b); return tuple(i+(j-i)*u for i,j in zip(p,q))
    return K[-1][1]
def driver(R,i,fn):
    """재질 값을 시각에 맞춰 넣는 보이지 않는 작은 물체"""
    b=MB(); b.b(-.01,.01,-.01,.01,-1.3,-1.29,M['r_blk']); o=b.obj('kiet_drv'); o.matrix_world=R.F
    def f(t): fn(t); return Matrix.Identity(4)
    return move(o,i,f)
def fadem(name,src):
    """src 와 같은 재질에 '사라짐' 값(1=보임, 0=투명)을 더한 것 → (재질, 값 소켓)"""
    m=M[src].copy(); m.name=name; M[name]=m; T=m.node_tree; N=NT(T); o=[n for n in T.nodes if n.type=='OUTPUT_MATERIAL'][0]; s=o.inputs[0].links[0].from_socket; v=N.n('ShaderNodeValue'); v.outputs[0].default_value=1.
    x=N.n('ShaderNodeMixShader',i0=v.outputs[0],i1=N.n('ShaderNodeBsdfTransparent').outputs[0],i2=s); T.links.new(x.outputs[0],o.inputs[0]); return m,v.outputs[0]
# ------------------------------------------------------------------ 재질
def metal(name,col,rough=.3,var=.12,sc=9,coat=0,aniso=0,metal_=1.):
    """얼룩진 거칠기를 가진 금속(점토처럼 고르게 보이지 않게)"""
    if name in M: return M[name]
    m=mat(name,col,rough,metal_,coat=coat); N,p=nt(m); v=N.n('ShaderNodeTexCoord').outputs['Object']; a=N.noise(v,sc,5,.6); b=N.noise(N.n('ShaderNodeMapping',Vector=v,Scale=(sc*2,sc*30,sc*2)).outputs[0],1,3)
    q=N.math('ADD',N.math('MULTIPLY',a,.7),N.math('MULTIPLY',b,.3)); N.t.links.new(N.math('ADD',rough-var/2,N.math('MULTIPLY',q,var)),p.inputs['Roughness'])
    c=hexc(col); N.t.links.new(N.mix(a,tuple(x*.86 for x in c[:3])+(1,),tuple(min(1,x*1.1) for x in c[:3])+(1,)),p.inputs['Base Color'])
    if aniso: p.inputs['Anisotropic'].default_value=aniso
    return m
def mats():
    epoxy('kiet_floor','#5d646b',.15);  pbr('kiet_wall','brushed_concrete',2.6,rough=.8,bump=.5,sat=.1,val=1.15); epoxy('kiet_walk','#30353b',.07)
    st=mat('kiet_steel','#8794a3',.36,1,coat=1.); q=st.node_tree.nodes['Principled BSDF']; q.inputs['Coat Roughness'].default_value=.035; q.inputs['Coat IOR'].default_value=1.6; metal('kiet_hull','#16365f',.26,.08,5,coat=.5,metal_=.6); metal('kiet_dome','#cdd6de',.24,.06,4,metal_=.92); foil=mat('kiet_foil','#f0a47c',.2,1); foil.node_tree.nodes['Principled BSDF'].inputs['Anisotropic'].default_value=.5; metal('kiet_satin','#dde1e5',.36,.12,6,metal_=.72); metal('kiet_alu','#d6d9dc',.3,.14,14); metal('kiet_gun','#4a5057',.34,.2,8); metal('kiet_dark','#23272c',.36,.2,6,metal_=.85); metal('kiet_brass','#d9a441',.24,.16,10); metal('kiet_copper','#c98a62',.26,.16,10); metal('kiet_chrome','#e6e9ec',.08,.06,5)
    metal('kiet_orange','#f0760a',.36,.14,5,coat=.7,metal_=0); metal('kiet_white','#eceeef',.3,.1,5,coat=.5,metal_=0); mat('kiet_rub','#121416',.55); mat('kiet_hose','#1a1c1f',.42,coat=.2); mat('kiet_hv','#ff6a00',.4,coat=.4); mat('kiet_grey','#8b9299',.42); mat('kiet_panel','#1a1d21',.3,.3,coat=.3)
    for k,c,e in(('w','#a8cbff',7),('b','#1f7dff',7),('a','#ff8f1a',6),('wa','#ffe2b8',6),('dot','#fff1da',14),('v','#6a3cff',5)): mat('kiet_led_'+k,c,.5,emit=e)
    clearglass('kiet_glass','#f4f9fb',.02,.30); glass('kiet_agl','#ffcf86',.04,.004,.03); glass('kiet_tube','#dfeefc',.1,.01,.05)
    m=mat('kiet_foup','#ff9a2a',.12,trans=.0,coat=.6); m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.34
    # 쇳물: 뜨거운 얼룩
    m=mat('kiet_molten','#200800',.5); N,p=nt(m); v=N.n('ShaderNodeTexCoord').outputs['Object']; f=N.noise(v,7,6,.7); N.t.links.new(N.ramp(f,[(.3,'#c41a00'),(.48,'#ff5a00'),(.62,'#ffb52a'),(.8,'#fff0b0')]),p.inputs['Emission Color']); N.t.links.new(N.math('ADD',1.2,N.math('MULTIPLY',N.math('POWER',f,3),14)),p.inputs['Emission Strength'])
    # 흐름 관: 파랑(산업) → 호박(심장). 빛은 멈춰 있다
    m=mat('kiet_flow','#05080c',.3); N,p=nt(m); u=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); t=N.n('ShaderNodeValue'); t.name='TIME'; t.outputs[0].default_value=2.1
    f=N.math('FRACT',N.math('SUBTRACT',N.math('ADD',N.math('MULTIPLY',u.outputs[0],2.4),N.math('MULTIPLY',u.outputs[1],9.3)),t.outputs[0])); N.t.links.new(N.ramp(N.math('ADD',u.outputs[0],N.math('MULTIPLY',N.math('SUBTRACT',u.outputs[1],.5),.35)),[(.0,'#1a7bff'),(.38,'#3f9dff'),(.56,'#ffd9a0'),(.72,'#ff9d22'),(1,'#ff6a00')]),p.inputs['Emission Color']); N.t.links.new(N.math('ADD',.55,N.math('MULTIPLY',N.math('POWER',f,5),7)),p.inputs['Emission Strength'])
    # 클린룸 타공 바닥
    m=mat('kiet_perf','#d9dcde',.22,coat=.4); N,p=nt(m); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']); fr=lambda s,k:N.math('SUBTRACT',N.math('FRACT',N.math('MULTIPLY',s,k)),.5)
    d=N.math('SQRT',N.math('ADD',N.math('POWER',fr(q.outputs[0],20),2),N.math('POWER',fr(q.outputs[1],20),2))); h=N.math('LESS_THAN',d,.27); g=N.math('MAXIMUM',N.math('GREATER_THAN',N.math('ABSOLUTE',fr(q.outputs[0],1/.6)),.488),N.math('GREATER_THAN',N.math('ABSOLUTE',fr(q.outputs[1],1/.6)),.488)); N.t.links.new(N.mix(N.math('MAXIMUM',h,g),hexc('#d9dcde'),hexc('#15171a')),p.inputs['Base Color'])
    clearglass('kiet_glass2','#fbf6ee',.03,.42); clearglass('kiet_agl2','#ffe0a0',.03,.42); mat('kiet_ffu','#ff9a14',.5,emit=1.25); mat('kiet_ffu2','#ff8a10',.5,emit=1.0); turned('kiet_t_steel','#c4cad0',.26); turned('kiet_t_gun','#7a838c',.28); turned('kiet_t_brass','#dcb468',.24); turned('kiet_t_copper','#c69272',.26); metal('kiet_blade','#aab2b9',.34,.1,6); mat('kiet_ceil','#59616a',.6); metal('kiet_inox','#c9ced2',.22,.14,8); mat('kiet_hot','#c93a08',.5,emit=2.2); mat('kiet_cult','#ffa52a',.2,emit=1.3); mat('kiet_cultb','#2a86ff',.2,emit=1.5)
    m=mat('kiet_sep','#eaf2ff',.35,emit=.45); m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.55
    m=bpy.data.materials.new('kiet_beam'); M['kiet_beam']=m; m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); f=N.math('POWER',N.math('SUBTRACT',1,N.n('ShaderNodeLayerWeight',Blend=.5).outputs['Facing']),1.6); N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeAddShader',i0=N.n('ShaderNodeBsdfTransparent').outputs[0],i1=N.n('ShaderNodeEmission',Color=hexc('#4a5cff'),Strength=N.math('MULTIPLY',f,3.2)).outputs[0]).outputs[0])
    wafermat()
def epoxy(name,col,rough):
    """광택 에폭시 바닥: 거울 같은 반사 + 옅은 구름무늬 + 신축줄눈"""
    m=mat(name,col,rough,coat=.6); N,p=nt(m); v=N.n('ShaderNodeTexCoord').outputs['Object']; a=N.noise(v,.55,6,.62); c=hexc(col); q=N.n('ShaderNodeSeparateXYZ',i0=v); j=lambda s_,k:N.math('GREATER_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',N.math('DIVIDE',s_,k)),.5)),.4985)
    l=N.math('MAXIMUM',j(q.outputs[0],3.2),j(q.outputs[1],3.2)); N.t.links.new(N.mix(l,N.mix(a,tuple(x*.62 for x in c[:3])+(1,),tuple(x*1.25 for x in c[:3])+(1,)),hexc('#1c1f22')),p.inputs['Base Color']); N.t.links.new(N.math('ADD',rough-.03,N.math('MULTIPLY',N.noise(v,2.4,5,.7),.14)),p.inputs['Roughness']); p.inputs['Coat Roughness'].default_value=.08; return m
def turned(name,col,rough=.30):
    """선삭 금속: 축(Z)을 도는 결 → 부채꼴 하이라이트"""
    m=mat(name,col,rough,1); N,p=nt(m); t=N.n('ShaderNodeTangent',{'direction_type':'RADIAL','axis':'Z'}); N.t.links.new(t.outputs[0],p.inputs['Tangent']); p.inputs['Anisotropic'].default_value=.72; return m
def clearglass(name,tint,refl,k):
    """저반사 전시 유리"""
    m=bpy.data.materials.new(name); M[name]=m; m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); f=N.math('ADD',N.math('MULTIPLY',N.math('POWER',N.n('ShaderNodeLayerWeight',Blend=.2).outputs['Facing'],4),k),refl)
    N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeMixShader',i0=f,i1=N.n('ShaderNodeBsdfTransparent',Color=hexc(tint)).outputs[0],i2=N.n('ShaderNodeBsdfGlossy',Color=(.9,.95,1,1),Roughness=.0).outputs[0]).outputs[0]); return m
def wafermat():
    """웨이퍼: 거울면 + 칩마다 끊기는 회절 무지개. 보는 각도와 기울기에 따라 색이 흐른다"""
    m=mat('kiet_wafer','#8f97a3',.06,1); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; q=N.n('ShaderNodeSeparateXYZ',i0=o)
    t=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeMapping',Vector=o,Location=(.5,.5,0),Scale=(2.5,2.5,2.5)).outputs[0]); t.image=bpy.data.images.load(I.TX+'kiet_wafer.png',check_existing=True); t.image.colorspace_settings.name='Non-Color'; c=N.n('ShaderNodeSeparateColor',i0=t.outputs[0])
    ax=lambda v:N.n('ShaderNodeVectorTransform',{'vector_type':'VECTOR','convert_from':'OBJECT','convert_to':'WORLD'},Vector=v).outputs[0]
    H=N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=N.n('ShaderNodeNewGeometry').outputs['Incoming'],i1=(0,0,.35)).outputs[0]; dot=lambda a,b:N.n('ShaderNodeVectorMath',{'operation':'DOT_PRODUCT'},i0=a,i1=b).outputs['Value']
    a=N.math('ADD',dot(H,ax((1,0,0))),N.math('MULTIPLY',q.outputs[0],.75)); b=N.math('ADD',dot(H,ax((0,1,0))),N.math('MULTIPLY',q.outputs[1],.55))
    die=N.math('MULTIPLY',c.outputs[0],.10); SP=[(0,0.),(.24,0.),(.30,'#3a10ff'),(.38,'#0a6bff'),(.45,'#00d8e8'),(.51,'#1cff6a'),(.57,'#f2ff1c'),(.63,'#ff9a10'),(.69,'#ff1a30'),(.76,0.),(1,0.)]
    sp=lambda x,k,o_:N.ramp(N.math('FRACT',N.math('ADD',N.math('ADD',N.math('MULTIPLY',x,k),o_),die)),SP); fall=lambda x,k:N.math('EXPONENT',N.math('MULTIPLY',N.math('POWER',N.math('MULTIPLY',x,k),2),-1))
    c1=sp(a,1.75,.30); c2=sp(N.math('ADD',N.math('MULTIPLY',a,.75),N.math('MULTIPLY',b,.95)),1.35,.05); col=N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'ADD'},i0=.55,i6=c1,i7=c2).outputs[2]
    w=N.math('MULTIPLY',c.outputs[2],N.math('ADD',.22,N.math('MULTIPLY',c.outputs[1],1.1)))
    N.t.links.new(col,p.inputs['Emission Color']); N.t.links.new(N.math('MULTIPLY',w,1.5),p.inputs['Emission Strength']); N.t.links.new(N.mix(N.math('MULTIPLY',c.outputs[2],N.math('ADD',.25,N.math('MULTIPLY',c.outputs[1],.5))),hexc('#c4ccd6'),hexc('#77829a')),p.inputs['Base Color'])
# ------------------------------------------------------------------ 도형
def put(R,b,name,L=None,bevel=.004,smooth=True,glow=False):
    o=b.obj('kiet_'+name,bevel,smooth); o.matrix_world=R.F@(L or Matrix())
    if glow: o['lg']='glow'
    return o
def bake(o):
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=me; return o
def dup(o,L,name=None):
    q=bpy.data.objects.new(name or o.name,o.data); bpy.context.scene.collection.objects.link(q); q.matrix_world=L
    if 'lg' in o: q['lg']=o['lg']
    return q
def merge(obs,name):
    """여러 메시를 하나로(재질 유지, 각자 행렬 적용)"""
    bm=bmesh.new(); mats_=[]
    for o in obs:
        me=o.data.copy(); me.transform(o.matrix_world); mp=[]
        for m in me.materials: mats_.append(m) if m not in mats_ else 0; mp.append(mats_.index(m))
        k=np.empty(len(me.polygons),'i4'); me.polygons.foreach_get('material_index',k); me.polygons.foreach_set('material_index',np.array(mp)[k]); bm.from_mesh(me); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in mats_]; o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def plate(name,loops,th,m,bev=.005,z=0):
    """구멍 뚫린 판(XY 평면, 두께 Z). 첫 고리=바깥, 나머지=구멍"""
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=max(th/2-bev,1e-4); c.bevel_depth=bev; c.bevel_resolution=1; c.materials.append(m)
    for L in loops: s=c.splines.new('POLY'); s.points.add(len(L)-1); s.points.foreach_set('co',[q for x,y in L for q in(float(x),float(y),0.,1.)]); s.use_cyclic_u=True
    t=bpy.data.objects.new(name,c); bpy.context.scene.collection.objects.link(t); me=bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t); bpy.data.curves.remove(c)
    if not me.materials: me.materials.append(m)
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(32)); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.matrix_world=T4((0,0,z)); return o
def arc(cx,cy,r,a0,a1,n): return [(cx+r*math.cos(a0+(a1-a0)*i/n),cy+r*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
def ring(r,n=48,cx=0,cy=0): return [(cx+r*math.cos(2*math.pi*i/n),cy+r*math.sin(2*math.pi*i/n)) for i in range(n)]
def hull2(c0,r0,c1,r1,n=20):
    """두 원을 감싸는 외곽선"""
    dx,dy=c1[0]-c0[0],c1[1]-c0[1]; d=math.hypot(dx,dy); t=math.atan2(dy,dx); k=math.acos((r0-r1)/d); return arc(*c0,r0,t+k,t+2*math.pi-k,n)+arc(*c1,r1,t-k,t+k,n)
def rpoly(P,r,n=5):
    """모서리를 둥글린 다각형"""
    o=[]; k=len(P)
    for i in range(k):
        a,b,c=(np.array(P[j%k],'f8') for j in(i-1,i,i+1)); u,v=a-b,c-b; lu,lv=np.linalg.norm(u),np.linalg.norm(v); q=min(r,lu*.45,lv*.45); p0,p1=b+u/lu*q,b+v/lv*q
        for s in range(n+1): t=s/n; o.append(tuple((1-t)**2*p0+2*t*(1-t)*b+t*t*p1))
    return o
def spl(P,n=14):
    """Catmull-Rom 곡선"""
    P=[np.array(p,'f8') for p in P]; Q=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; o=[]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3]
        for s in range(n): t=s/n; o.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    return o+[tuple(P[-1])]
def pipe(b,P,r,m,n=10,corr=0.,step=None):
    """곡선을 따라가는 관. corr: 주름 호스"""
    P=[Vector(p) for p in P]
    if step:
        L=[0]
        for a,c in zip(P,P[1:]): L.append(L[-1]+(c-a).length)
        k=max(3,int(L[-1]/step)); xs=np.linspace(0,L[-1],k+1); P=[Vector(q) for q in np.stack([np.interp(xs,L,[p[i] for p in P]) for i in range(3)],1)]
    d=(P[1]-P[0]).normalized(); u=d.orthogonal().normalized(); vs=[]; K=len(P)
    for i,p in enumerate(P):
        d=(P[min(i+1,K-1)]-P[max(i-1,0)]).normalized(); u=(u-d*u.dot(d)).normalized(); w=d.cross(u); q=r*(1+corr*(1 if i%2 else -1))
        vs+=[p+(u*math.cos(2*math.pi*j/n)+w*math.sin(2*math.pi*j/n))*q for j in range(n)]
    b.add(vs,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(K-1) for j in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range((K-1)*n,K*n))],m)
def rbox(b,c,d,m,r=.03,ax='Z',n=4):
    """모서리를 둥글린 상자(ax 방향으로 돌출)"""
    x,y,z=d; o=MB()
    if ax=='Z': o.prism(rpoly([(-x/2,-y/2),(x/2,-y/2),(x/2,y/2),(-x/2,y/2)],r,n),-z/2,z/2,m); f=lambda v:v
    elif ax=='Y': o.prism(rpoly([(-x/2,-z/2),(x/2,-z/2),(x/2,z/2),(-x/2,z/2)],r,n),-y/2,y/2,m); f=lambda v:(v[0],-v[2],v[1])
    else: o.prism(rpoly([(-y/2,-z/2),(y/2,-z/2),(y/2,z/2),(-y/2,z/2)],r,n),-x/2,x/2,m); f=lambda v:(v[2],v[0],v[1])
    b.add([tuple(np.add(f(v),c)) for v in o.v],o.f,m)
def ringlight(R,cx,cy,z,r,w,h,m,name,seg=128,glow=True):
    b=R.mb(); b.lathe((cx,cy,z),[(r-w/2,0),(r+w/2,0),(r+w/2,h),(r-w/2,h),(r-w/2,0)],M[m],seg); return R.out(b,name,0,True,glow=glow)
def upl(R,x,y,z,w,h,e,col): return R.glow(x,y,z,w,h,e,col,up=True)
# ------------------------------------------------------------------ 산업용 로봇 (6축, 도달거리 약 2.7 m)
L1,L2,OF,HS,TL=1.15,1.2,.35,.675,.80; ROB={}
def robotparts():
    o=M['kiet_orange']; k=M['kiet_rub']; g=M['kiet_gun']; w=M['kiet_white']; al=M['kiet_alu']; Y=Vector((0,1,0)); X_=Vector((1,0,0)); toXZ=R4(math.pi/2,4,'X')     # XY판 → XZ판(두께 Y)
    def bolts(b,c,r,n,ax,s=.011,h=.012):
        for i in range(n):
            a=2*math.pi*i/n; p=Vector(c)+(Vector((r*math.cos(a),0,r*math.sin(a))) if ax=='Y' else Vector((r*math.cos(a),r*math.sin(a),0)) if ax=='Z' else Vector((0,r*math.cos(a),r*math.sin(a)))); b.cyl(p,s,h,al,6,axis=dict(X=X_,Y=Y,Z=Vector((0,0,1)))[ax])
    def motor(b,c,ax,r=.085,l=.26):
        ax=Vector(ax).normalized(); c=Vector(c); b.cyl(c,r*1.08,.03,al,28,axis=ax); b.cyl(c+ax*.03,r,l,k,28,axis=ax)
        for i in range(7): b.cyl(c+ax*(.05+i*l/8),r*1.06,.012,k,28,axis=ax)
        b.cyl(c+ax*(l+.03),r*.86,.05,k,28,r*.7,axis=ax); q=ax.orthogonal().normalized(); b.box(c+ax*(l*.6)+q*(r*1.1),(.07,.07,.07),k)
    def fin(b,extra,name,bevel=.005): x=bake(b.obj('t',bevel,True)); return merge([x,*extra],name)
    def pl(loops,th,m,y=0,bev=.008): q=plate('t',loops,th,m,bev); q.matrix_world=T4((0,y,0))@toXZ; return q
    # 받침 + 고정부
    b=MB(); b.lathe((0,0,-.35),[(.001,0),(.46,0),(.46,.04),(.40,.06),(.38,.31),(.40,.33),(.40,.35),(.001,.35)],w,48); bolts(b,(0,0,-.31),.43,16,'Z'); b.lathe((0,0,0),[(.37,0),(.37,.045),(.31,.06),(.285,.2),(.30,.22),(.30,.27),(.001,.27)],g,48); bolts(b,(0,0,.045),.34,14,'Z')
    rbox(b,(-.36,0,.12),(.2,.26,.2),g,.02); [pipe(b,spl([(-.44,y,.12),(-.6,y,.1),(-.68,y*1.3,-.15),(-.62,y*1.5,-.34)],8),.022,M['kiet_hose'],8,.1,.014) for y in(-.07,0,.07)]; ROB['base']=fin(b,[],'kiet_rb_base')
    # 선회부
    b=MB(); b.lathe((0,0,.27),[(.33,0),(.34,.02),(.34,.08),(.30,.11),(.001,.11)],o,56); bolts(b,(0,0,.375),.27,18,'Z'); rbox(b,(.12,0,.52),(.5,.24,.3),o,.08,'Y'); motor(b,(OF,-.2,HS),(0,-1,0),.1,.24); motor(b,(-.12,-.05,.42),(0,0,1),.085,.26); b.cyl((OF,.19,HS),.15,.05,g,36,axis=Y); bolts(b,(OF,.235,HS),.115,10,'Y')
    b.cyl((-.2,.16,.52),.062,.52,g,24,axis=Vector((.45,0,1))); b.cyl((.0,.16,.965),.028,.22,M['kiet_chrome'],16,axis=Vector((.45,0,1)))
    E=[pl([hull2((-.02,.42),.24,(OF,HS),.2,24),ring(.055,20,-.03,.45)],.06,o,y) for y in(-.155,.155)]; ROB['col']=fin(b,E,'kiet_rb_col')
    # 상완: 리브가 드러난 주물
    out=hull2((0,0),.19,(0,L1),.15,28); T=lambda z:.19+(.15-.19)*z/L1; pk=[]
    for i,(z0,z1) in enumerate(((.2,.44),(.48,.70),(.74,.94))): a,c=T(z0)-.05,T(z1)-.05; pk.append(rpoly([(-a,z0),(a,z0),(c,z1)] if i%2==0 else [(-a,z0),(c,z1),(-c,z1)],.03)); pk.append(rpoly([(-a,z0+.05),(c-.04,z1),(-c,z1)] if i%2==0 else [(a,z0),(a-.0,z1-.04),(-a+.06,z0)],.02))
    b=MB(); b.cyl((0,-.13,0),.165,.26,o,44,axis=Y); b.cyl((0,-.14,0),.12,.28,g,36,axis=Y); b.cyl((0,-.13,L1),.13,.26,o,40,axis=Y); b.cyl((0,-.145,L1),.095,.29,g,32,axis=Y); [bolts(b,(0,y,0),.142,12,'Y',.010) for y in(.125,-.137)]
    pipe(b,spl([(-.16,.17,-.1),(-.24,.17,.15),(-.2,.17,.5),(-.17,.17,.85),(-.2,.17,1.1)],14),.034,M['kiet_hose'],10,.13,.012); [rbox(b,(-.15,.17,z),(.12,.09,.05),g,.01) for z in(.25,.75)]
    E=[pl([out]+pk[::2],.17,o),pl([hull2((0,0),.17,(0,L1),.13,20)],.05,o)]; ROB['arm']=fin(b,E,'kiet_rb_arm')
    # 전완: 뒤쪽 모터 3개, 원추형 팔, 손목
    b=MB(); b.cyl((0,-.15,0),.17,.3,o,44,axis=Y); b.cyl((0,.15,0),.12,.025,g,32,axis=Y); bolts(b,(0,.17,0),.10,8,'Y'); motor(b,(0,-.15,0),(0,-1,0),.085,.2); rbox(b,(-.12,0,.06),(.42,.28,.3),o,.09,'Y')
    for y,z in((-.085,.0),(.085,.0),(0,.13)): motor(b,(-.32,y,z+.02),(-1,0,0),.066,.24)
    b.cyl((.1,0,.05),.145,.1,o,40,axis=X_); b.cyl((.2,0,.05),.135,.62,o,40,.092,axis=X_); b.cyl((.2,0,.05),.152,.03,g,40,axis=X_); b.cyl((.82,0,.05),.108,.035,g,40,axis=X_); bolts(b,(.23,0,.05),.142,12,'X',.009); rbox(b,(.95,0,.03),(.2,.17,.17),o,.05,'Y')
    for y in(-.085,.085): b.cyl((L2,y-.02,-.0),.078,.04,o,30,axis=Y); rbox(b,(1.09,y,.012),(.24,.04,.13),o,.03,'Y')
    pipe(b,spl([(-.2,.17,-.02),(-.42,.2,.12),(-.5,.14,.36),(-.25,.06,.5),(.15,.02,.42),(.55,0,.28),(.9,0,.24),(1.16,0,.2),(1.3,0,.1)],14),.036,M['kiet_hose'],12,.14,.012)
    for j,(c,q) in enumerate((('kiet_hv',.03),('kiet_led_b',-.03),('kiet_grey',.0))): pipe(b,spl([(-.1,.12+q*.4,.2),(.1,.1,.24+q*.3),(.5,.06+q*.5,.2),(.85,.04+q,.17),(1.1,.05+q,.13)],10),.007,M[c],6)
    for x,z in((.2,.36),(.62,.21),(.98,.19)): rbox(b,(x,0,z),(.045,.1,.1),g,.012,'X'); b.b(x-.012,x+.012,-.012,.012,.1,z,g)
    ROB['fore']=fin(b,[],'kiet_rb_fore')
    # 손목 + 점용접 건(C형)
    b=MB(); b.cyl((0,-.065,0),.074,.13,g,30,axis=Y); b.cyl((0,0,0),.07,.15,o,30,.062,axis=X_); b.cyl((.15,0,0),.085,.03,al,30,axis=X_); bolts(b,(.18,0,0),.062,8,'X',.007); rbox(b,(.27,0,0),(.16,.17,.2),M['kiet_grey'],.02); rbox(b,(.27,0,.0),(.165,.12,.12),k,.02); b.cyl((.2,.1,.03),.028,.2,al,16,axis=X_)
    cu=M['kiet_copper']; C=[(.33,.10),(.47,.10),(.70,.17),(.80,.15),(.80,.10),(.72,.095),(.52,.035),(.44,.03),(.44,-.05),(.52,-.09),(.72,-.17),(.80,-.175),(.80,-.225),(.70,-.24),(.46,-.13),(.33,-.10)]
    for z,h,d in((.105,.05,-1),(-.175,.05,1)): b.cyl((.775,0,z),.02,.035*d if d>0 else -.035,cu,16); b.cyl((.775,0,z+.035*d),.013,.045*d,cu,14,.007)
    for y in(-.05,.05): pipe(b,spl([(.2,y,.1),(.3,y*1.5,.17),(.45,y,.15),(.62,y*.4,.17),(.74,0,.16)],8),.009,M['kiet_led_b' if y<0 else 'kiet_hv'],6)
    ROB['gun']=fin(b,[pl([rpoly(C,.02,3)],.055,al,0,.006)],'kiet_rb_gun')
    # 비전 스캐너 헤드
    b=MB(); b.cyl((0,-.065,0),.074,.13,g,30,axis=Y); b.cyl((0,0,0),.07,.15,o,30,.062,axis=X_); b.cyl((.15,0,0),.085,.03,al,30,axis=X_); rbox(b,(.25,0,0),(.12,.1,.1),g,.02); rbox(b,(.36,0,0),(.12,.62,.12),M['kiet_white'],.03,'X'); b.b(.418,.424,-.26,.26,-.012,.012,M['kiet_led_b']); [b.cyl((.41,y,0),.036,.03,k,20,axis=X_) for y in(-.21,0,.21)]; [b.cyl((.44,y,0),.026,.004,M['kiet_led_b'],20,axis=X_) for y in(-.21,.21)]
    ROB['scan']=fin(b,[],'kiet_rb_scan')
    for q in ROB.values(): q.location=(0,0,-9000); q.hide_render=True
def ik(tip,pitch,tl=TL):
    x,y,z=tip; a1=math.atan2(y,x); r=math.hypot(x,y)-tl*math.cos(pitch)-OF; h=z+tl*math.sin(pitch)-HS; d=min(max(math.hypot(r,h),.35),(L1+L2)*.995); f=math.atan2(h,r); g=math.acos(max(-1,min(1,(L1*L1+d*d-L2*L2)/(2*L1*d)))); el=f+g; ex,ez=L1*math.cos(el),L1*math.sin(el); b=math.atan2(ez-h,r-ex); return a1,math.pi/2-el,b
def robot(R,B,target,pitch=.3,tool='gun'):
    """서 있는 로봇. B: 받침 행렬(층 로컬), target: 공구 끝이 닿는 점"""
    p=B.inverted()@Vector(target); a1,a2,b=ik(p,pitch); F=R.F@B; T=F@R4(a1,4,'Z'); dup(ROB['base'],F); dup(ROB['col'],T,'kiet_rbs'); T=T@T4((OF,0,HS))@R4(a2,4,'Y'); dup(ROB['arm'],T,'kiet_rbs'); T=T@T4((0,0,L1))@R4(b-a2,4,'Y'); dup(ROB['fore'],T,'kiet_rbs'); dup(ROB[tool],T@T4((L2,0,0))@R4(pitch-b,4,'Y'),'kiet_rbs')
def rob6(R,B,C,beta,pose,tool,i):
    """pose(x) → (손목 중심(차체 좌표), 숙임, 방향각). 숙임 90도면 공구가 아래를 보고, 방향각은 공구 z 축이 향하는 쪽이다. beta: 받침의 차체 기준 방향각"""
    inv=B.inverted()@C
    def fk(x,j):
        W,p,psi=pose(x); a1,a2,b=ik(inv@Vector(W),p,0.); T=R4(a1,4,'Z')
        if j==0: return T
        T=T@T4((OF,0,HS))@R4(a2,4,'Y')
        if j==1: return T
        T=T@T4((0,0,L1))@R4(b-a2,4,'Y')
        return T if j==2 else T@T4((L2,0,0))@R4(p-b,4,'Y')@R4(a1-(psi-beta),4,'X')
    F=R.F@B; dup(ROB['base'],F)
    for j,k in enumerate(('col','arm','fore',tool)): q=dup(ROB[k],F,'kiet_rb'); move(q,i,lambda x,j=j:fk(x,j))
    return lambda x:fk(x,3)
def repaint(o,a,b):
    for k,m in enumerate(o.data.materials):
        if m.name==a: o.data.materials[k]=M[b]
def faded(o,tag):
    """재질을 '사라짐' 값이 있는 것으로 바꾼 복제품 → (물체, 값 소켓들)"""
    q=bpy.data.objects.new('kiet_'+tag,o.data.copy()); bpy.context.scene.collection.objects.link(q); V=[]
    for k,m in enumerate(q.data.materials): n,v=fadem(f'{m.name}_{tag}',m.name); q.data.materials[k]=n; V.append(v)
    return q,V
def handtool(kind,part,L,cups):
    """차체 부품을 드는 진공 집게. 공구 좌표: 원점=손목, x=공구 앞, z=부품 쪽(문) / 앞(보닛). L: 부품 행렬(공구 좌표). cups: 흡착컵 자리"""
    from mathutils.bvhtree import BVHTree
    o,k,g,al=M['kiet_orange'],M['kiet_rub'],M['kiet_gun'],M['kiet_alu']; X_,Y,Z=Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)); b=MB(); me=part.data; T=BVHTree.FromPolygons([L@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons])
    b.cyl((0,-.065,0),.074,.13,g,30,axis=Y); b.cyl((0,0,0),.07,.15,o,30,.062,axis=X_); b.cyl((.15,0,0),.085,.03,al,30,axis=X_)
    ys=sorted({c[0] for c in cups}); us=sorted({c[1] for c in cups}); y0,y1,u0,u1=ys[0],ys[-1],us[0],us[-1]
    if kind=='door':                                 # 세로 기둥 + 가로대, 컵은 +z
        rbox(b,(.21,0,0),(.06,.16,.16),g,.02,'X'); rbox(b,((.2+u1)/2,0,0),(u1-.12,.075,.075),al,.012,'X')
        for u in us: rbox(b,(u,0,.05),(.05,y1-y0+.12,.05),al,.01,'Y')
        P=[((u,y,.05),Z) for y,u in cups]
    else:                                            # 눕힌 H 틀, 컵은 +x
        rbox(b,(.21,0,0),(.06,.16,.16),g,.02,'X')
        for u in us: rbox(b,(.26,0,u),(.05,y1-y0+.12,.05),al,.01,'Y')
        rbox(b,(.26,0,(u0+u1)/2),(.055,.09,u1-u0+.05),al,.012,'Z'); P=[((.26,y,u),X_) for y,u in cups]
    for p,d in P:
        p=Vector(p); h=T.ray_cast(p+d*.03,d,1.2); l=(h[0]-p).length if h[0] else .2; b.cyl(p-d*.045,.014,l-.0,al,14,axis=d); b.cyl(p+d*(l-.052),.022,.02,g,16,axis=d); b.cyl(p+d*(l-.034),.026,.032,k,20,.05,axis=d)
    pipe(b,spl([(.02,.05,.06),(.12,.1,.1),(.2,.08,.09),(.26,.05,.04)],8),.012,M['kiet_hose'],8); return bake(b.obj('kiet_rb_'+kind,.003,True))
# ------------------------------------------------------------------ 전기차 차체(백색 차체 상태)와 배터리 바닥판. 앞=+x, 왼쪽=+y, 바닥 z=0
def _cv(K):
    x,y=np.array(K,'f8').T; g=np.linspace(-2.6,2.6,521); v=np.interp(g,x,y); k=np.exp(-.5*(np.arange(-24,25)/8.5)**2); k/=k.sum(); v=np.convolve(np.pad(v,24,'edge'),k,'valid'); return lambda q:float(np.interp(q,g,v))
ZT=_cv([(-2.6,.86),(-2.25,.98),(-2.0,1.1),(-1.25,1.35),(-.65,1.46),(0,1.475),(.28,1.43),(.75,1.21),(1.15,1.02),(1.5,.96),(1.95,.84),(2.3,.66),(2.6,.55)]); ZB_=_cv([(-2.6,.84),(-1.5,.95),(0,.90),(1.2,.87),(1.9,.76),(2.6,.5)]); WS=_cv([(-2.6,.62),(-2.2,.80),(-1.5,.955),(-.6,.93),(.6,.93),(1.4,.955),(1.95,.86),(2.3,.70),(2.6,.5)]); WR=_cv([(-2.6,.5),(-2.1,.58),(-1.3,.60),(0,.625),(.4,.64),(1.1,.74),(1.5,.80),(1.95,.72),(2.6,.42)]); Z0=_cv([(-2.6,.56),(-2.0,.40),(-1.6,.26),(1.6,.26),(2.0,.34),(2.6,.44)])
def section(x):
    zt,zb,ws,wr,z0=ZT(x),ZB_(x),WS(x),WR(x),Z0(x); hood=min(1,max(0,(zt-zb-.12)/.25)); zr=zt-.055-.045*hood; zb=min(zb,zr-.03); P=[(ws-.055,z0),(ws-.012,z0+.10),(ws+.004,(z0+zb)/2+.02),(ws,zb-.03),(ws*.35+wr*.65+.10*(1-hood)*.6,zb*.42+zr*.58),(wr,zr),(wr*.62,zt-.018),(0,zt)]
    S=spl([(a,c,0) for a,c in P],8); return [(a,c) for a,c,_ in S]
def split(o,ok,name):
    """이어지지 않은 덩어리 가운데 조건에 맞는 것을 새 물체로 뗀다"""
    bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); seen=set(); S=[]
    for v in bm.verts:
        if v in seen: continue
        st_=[v]; seen.add(v); isl=[]
        while st_:
            a=st_.pop(); isl.append(a)
            for e in a.link_edges:
                c=e.other_vert(a)
                if c not in seen: seen.add(c); st_.append(c)
        if ok([tuple(q.co) for q in isl]): S+=isl
    assert S,name; b2=bm.copy(); K={v.index for v in S}; b2.verts.ensure_lookup_table(); bmesh.ops.delete(b2,geom=[v for v in b2.verts if v.index not in K],context='VERTS'); bmesh.ops.delete(bm,geom=S,context='VERTS')
    me=o.data.copy(); b2.to_mesh(me); b2.free(); bm.to_mesh(o.data); bm.free(); q=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(q); return q
def carbody():
    xs=np.linspace(-2.26,2.06,96); S=[section(x) for x in xs]; k=len(S[0]); b=MB(); st_=M['kiet_steel']; n=2*k-1; xs=list(xs)
    nose=lambda B,u,ky,kz:[(y*(1-ky*(1-math.cos(u*math.pi/2))),B[0][1]+.06*(1-math.cos(u*math.pi/2))+(z-B[0][1])*(1-kz*(1-math.cos(u*math.pi/2)))) for y,z in B]; Fr,Re=S[-1],S[0]
    for u in np.linspace(0,1,9)[1:]: xs.append(2.06+.27*math.sin(u*math.pi/2)); S.append(nose(Fr,u,.20,.22))
    for u in np.linspace(0,1,9)[1:]: xs.insert(0,-2.26-.17*math.sin(u*math.pi/2)); S.insert(0,nose(Re,u,.14,.16))
    vs=[(x,y,z) for x,s in zip(xs,S) for y,z in s]; full=[]
    for x,s in zip(xs,S): full+=[(x,y,z) for y,z in s]+[(x,-y,z) for y,z in s[-2::-1]]
    b.add(full,[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(len(xs)-1) for j in range(n-1)]+[tuple(range(n)),tuple(range((len(xs)-1)*n+n-1,(len(xs)-1)*n-1,-1))],st_); o=b.obj('kiet_car',0,True); raw=o.data.copy(); solid=lambda o:(lambda q:(setattr(q,'thickness',.045),setattr(q,'offset',-1),setattr(q,'use_even_offset',False)))(o.modifiers.new('s','SOLIDIFY')); solid(o)
    side=[[(1.0,.90),(1.0,.43),(.92,.345),(.06,.345),(.03,.80),(-.03,1.31),(.27,1.285),(.72,1.08)],[(-.10,.345),(-.82,.345),(-.985,.64),(-1.05,.88),(-1.10,1.17),(-.62,1.30),(-.135,1.31),(-.115,.8)],[(-1.22,.99),(-1.70,.99),(-1.5,1.07),(-1.22,1.155)]]
    top=[[(.34,.545),(1.06,.665),(1.06,-.665),(.34,-.545)],[(.17,.52),(-.36,.515),(-.36,-.515),(.17,-.52)],[(-.47,.515),(-.98,.505),(-.98,-.505),(-.47,-.515)],[(-1.14,.49),(-1.98,.47),(-1.98,-.47),(-1.14,-.49)]]
    def cut(P,ax,z0,z1,r=.07,o=o,op='DIFFERENCE'):
        c=MB(); Q=rpoly(P,r,6) if r else P; c.prism(Q,z0,z1,st_)
        if ax=='Y': c.v=[(x,-z,y) for x,y,z in c.v]
        t=c.obj('cut'); t.hide_render=True; m=o.modifiers.new('c','BOOLEAN'); m.operation=op; m.object=t; m.solver='EXACT'; return t
    D=bpy.data.objects.new('kiet_door0',raw); bpy.context.scene.collection.objects.link(D); solid(D); dc=np.mean(side[1],0); shr=lambda k:[tuple(dc+(np.array(p)-dc)*k) for p in side[1]]      # 왼쪽 뒷문: 열린 자리와 꼭 맞는 모양
    C=[cut(shr(.982),'Y',-1.3,0,.065,D,'INTERSECT'),cut([(-.165,.925),(-1.005,.925),(-1.045,1.13),(-.62,1.248),(-.185,1.257)],'Y',-1.3,1.3,.04,D)]; bake(D); [bpy.data.objects.remove(t) for t in C]; D.data.polygons.foreach_set('use_smooth',[True]*len(D.data.polygons)); D.data.set_sharp_from_angle(angle=math.radians(30))
    b=MB(); q=[p for p in shr(.90) if p[1]<.86]; q=[(max(p[0] for p in q),.875)]+q+[(-1.0,.875)]; t=MB(); t.prism(rpoly(q,.05,4),-.898,-.872,M['kiet_gun']); b.add([(x,-z,y) for x,y,z in t.v],t.f,M['kiet_gun']); rbox(b,(-.88,WS(-.88)+.012,.845),(.17,.022,.03),M['kiet_chrome'],.012,'X'); D=merge([D,bake(b.obj('t',.003,True))],'kiet_door0')
    C=[cut(P,'Y',-1.3,1.3) for P in side]+[cut(ring(.415,48,x,.34),'Y',-1.3,1.3,0) for x in(1.42,-1.42)]+[cut(P,'Z',.62,2) for P in top]
    H0=[(1.20,.76),(1.98,.64),(2.02,.4),(2.02,-.4),(1.98,-.64),(1.20,-.76)]; t=plate('cut',[rpoly(H0,.08,5),rpoly([(1.61+(x-1.61)*.978,y*.984) for x,y in H0],.078,5)],.5,st_,.0005,.98); t.hide_render=True; m=o.modifiers.new('c','BOOLEAN'); m.operation='DIFFERENCE'; m.object=t; m.solver='EXACT'; C.append(t)      # 보닛 틈
    for x in(-2.12,-1.62,-1.18,1.16,1.72): C.append(cut(ring(.018,12,x,.60 if abs(x)>1.5 else .80),'Y',-1.3,1.3,0))       # 도장·배선 구멍
    bake(o); [bpy.data.objects.remove(t) for t in C]; me=o.data; me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(30))
    H=split(o,lambda v:1.19<min(p[0] for p in v) and max(p[0] for p in v)<2.03 and min(p[2] for p in v)>.6 and max(abs(p[1]) for p in v)<.77 and len(v)>200,'kiet_hood0')       # 틈으로 이미 떨어져 있는 보닛을 따로 뗀다
    # 내부 골격
    b=MB(); g=M['kiet_steel']; a=M['kiet_alu']
    b.b(-1.05,1.08,-.80,.80,.27,.285,g); b.b(-2.15,-1.05,-.60,.60,.40,.415,g); b.b(-1.07,-1.03,-.8,.8,.27,.42,g)
    for y in np.arange(-.66,.67,.11): b.b(-.95,.98,y-.018,y+.018,.28,.30,g)
    for x in(.62,.02,-.55,-.98): rbox(b,(x,0,.33),(.11,1.62,.1),g,.02,'Y')
    rbox(b,(.05,0,.35),(2.0,.2,.14),g,.05,'X')
    for s in(-1,1):
        rbox(b,(0,s*.80,.33),(2.06,.13,.15),g,.03,'X'); rbox(b,(1.62,s*.46,.52),(1.12,.12,.14),g,.02,'X'); b.lathe((1.42,s*.60,.44),[(.17,0),(.165,.26),(.13,.36),(.12,.40),(.06,.40),(.055,.37)],g,32); [b.cyl((1.42+.09*math.cos(q),s*.6+.09*math.sin(q),.84),.012,.015,a,8) for q in(0,2.09,4.19)]; rbox(b,(-1.6,s*.5,.46),(1.2,.11,.12),g,.02,'X'); b.lathe((-1.42,s*.62,.42),[(.17,0),(.16,.3),(.12,.38),(.05,.38)],g,28); b.rod((1.42,s*.6,.82),(1.08,s*.35,.93),.018,a,10)
        pipe(b,spl([(.0,s*.86,.40),(-.045,s*.86,.8),(-.09,s*.76,1.1),(-.10,s*.64,1.35)],8),.035,g,8)
    b.b(1.07,1.095,-.74,.74,.30,.95,g); [rbox(b,(1.10,y,.62),(.02,.3,.4),g,.05,'X') for y in(-.42,0,.42)]; b.cyl((.93,-.8,.86),.032,1.6,a,18,axis=Vector((0,1,0))); [b.b(.9,1.08,y-.02,y+.02,.7,.9,g) for y in(-.3,.3)]
    rbox(b,(2.05,0,.60),(.06,1.2,.06),g,.015,'Y'); rbox(b,(2.336,0,.50),(.02,.86,.085),M['kiet_dark'],.03,'X'); [b.b(2.345,2.350,-.40,.40,z,z+.006,a) for z in(.475,.495,.515)]
    b.b(-2.24,-2.2,-.66,.66,.42,.80,g); rbox(b,(-2.436,0,.62),(.02,.62,.13),M['kiet_dark'],.03,'X'); rbox(b,(-1.12,0,.92),(.1,1.5,.06),g,.02,'Y'); rbox(b,(-2.08,0,.88),(.1,1.25,.06),g,.02,'Y')
    return merge([o,bake(b.obj('t',.004,True))],'kiet_carbody'),D,H
def wheel():
    b=MB(); b.lathe((0,0,0),[(.235,-.115),(.30,-.12),(.335,-.108),(.352,-.08),(.355,0),(.352,.08),(.335,.108),(.30,.12),(.235,.115)],M['kiet_rub'],72); b.lathe((0,0,0),[(.24,-.115),(.245,.11),(.232,.118),(.222,.10),(.215,-.10),(.24,-.115)],M['kiet_alu'],64); b.cyl((0,0,-.07),.165,.02,M['kiet_chrome'],48); b.cyl((0,0,-.09),.07,.17,M['kiet_gun'],24); rbox(b,(.13,0,-.05),(.09,.15,.08),M['kiet_orange'],.02)
    for i in range(36): a=i*math.pi/18; b.box((.3545*math.cos(a),.3545*math.sin(a),0),(.006,.012,.16),M['kiet_hose'],a)
    H=[]
    for i in range(10): a=i*math.pi/5; H.append(rpoly([(.085*math.cos(a+.12),.085*math.sin(a+.12)),(.205*math.cos(a+.06),.205*math.sin(a+.06)),(.205*math.cos(a+.52),.205*math.sin(a+.52)),(.085*math.cos(a+.46),.085*math.sin(a+.46))],.012,3))
    p=plate('t',[ring(.222,64)]+H,.03,M['kiet_alu'],.005,.085); return merge([bake(b.obj('t',.003,True)),p],'kiet_wheel')
CAR={}
def toycar():
    """1번 방에서 조립하는 차의 작은 완성품(원점=바닥 가운데, 앞=+x)"""
    if 'toy' not in CAR:
        if not CAR: c,d,h=carbody(); w=wheel(); CAR.update(car=c.data,door=d.data,hood=h.data,wheel=w.data); [bpy.data.objects.remove(o) for o in(c,d,h,w)]
        O=[]
        def ad(k,L): o=bpy.data.objects.new('t',CAR[k].copy()); bpy.context.scene.collection.objects.link(o); o.matrix_world=L; repaint(o,'kiet_steel','kiet_white'); repaint(o,'kiet_satin','kiet_white'); O.append(o)
        for k in('car','door','hood'): ad(k,Matrix())
        for x in(1.42,-1.42): [ad('wheel',T4((x,s_*.80,.355))@R4(-s_*math.pi/2,4,'X')) for s_ in(-1,1)]
        b=MB(); b.b(-1.95,1.05,-.62,.62,.45,1.0,M['kiet_dark']); b.b(-1.3,.55,-.50,.50,1.0,1.33,M['kiet_dark']); b.b(-2.3,2.2,-.74,.74,.30,.34,M['kiet_dark']); O.append(b.obj('t')); bpy.context.view_layer.update(); o=merge(O,'kiet_toycar'); CAR['toy']=o.data; bpy.data.objects.remove(o)
    return CAR['toy']
def chassis():
    """배터리 바닥판: 모듈 12개, 앞뒤 구동 모터, 고전압 배선"""
    b=MB(); a=M['kiet_alu']; g=M['kiet_gun']; h=MB()
    for s in(-1,1):
        rbox(b,(0,s*.74,.30),(2.36,.10,.14),a,.02,'X'); rbox(b,(1.55,s*.36,.34),(.9,.08,.10),a,.02,'X'); rbox(b,(-1.55,s*.36,.34),(.9,.08,.10),a,.02,'X')
        for x in(1.42,-1.42):
            b.rod((x,s*.18,.34),(x,s*.72,.34),.022,M['kiet_chrome'],14); [b.rod((x+q,s*.36,.27),(x,s*.70,.24),.02,g,10) for q in(-.2,.2)]; [b.rod((x+q,s*.36,.42),(x,s*.68,.46),.016,g,10) for q in(-.14,.14)]
            b.cyl((x+.03,s*.60,.42),.05,.30,M['kiet_dark'],18); [b.lathe((x+.03,s*.60,.45+i*.036),[(.062,0),(.076,.009),(.062,.018)],M['kiet_orange'],20) for i in range(7)]
    b.b(-1.18,1.18,-.70,.70,.225,.245,g); [rbox(b,(x,0,.30),(.05,1.42,.13),a,.01,'Y') for x in(-1.2,0,1.2)]
    for i in range(6):
        for j in(-1,1):
            x=-.98+i*.392; y=j*.35; rbox(b,(x,y,.30),(.352,.62,.10),M['kiet_dark'],.012); [b.b(x-.165,x+.165,y-.285+q*.0475,y-.285+q*.0475+.036,.35,.357,a) for q in range(12)]; h.b(x-.168,x+.168,y-.302,y-.296,.351,.356,M['kiet_led_b']); h.b(x-.168,x+.168,y+.296,y+.302,.351,.356,M['kiet_led_b'])
        if i: h.b(-1.176+i*.392-.006,-1.176+i*.392+.006,-.68,.68,.335,.352,M['kiet_led_b'])
    for x in(1.42,-1.42):
        for y0,r,l,m in((-.26,.15,.34,'kiet_alu'),(-.28,.16,.03,'kiet_gun'),(.08,.165,.03,'kiet_gun'),(.11,.12,.14,'kiet_alu')): b.cyl((x,y0,.36),r,l,M[m],40,axis=Vector((0,1,0)))
        [b.lathe((x,0,0),[(.0,0),(.0,.001)],a,3) for _ in range(0)]; [b.cyl((x,-.22+q*.035,.36),.162,.012,a,40,axis=Vector((0,1,0))) for q in range(8)]; rbox(b,(x-.02,-.05,.55),(.26,.36,.09),M['kiet_white'],.03)
        d=1 if x>0 else -1; [pipe(b,spl([(d*1.16,q,.34),(d*1.24,q,.40),(d*1.3,q*1.2,.52),(d*1.32,q,.56)],8),.014,M['kiet_hv'],8) for q in(-.1,-.04,.02)]
    pipe(b,spl([(-1.1,.0,.375),(-.4,.02,.375),(.4,-.02,.375),(1.1,0,.375)],10),.016,M['kiet_hv'],8); rbox(b,(0,0,.385),(.24,.18,.06),M['kiet_orange'],.02)
    return merge([bake(b.obj('t',.003,True))],'kiet_chassis'),bake(h.obj('kiet_chassis_led',0,False))
# ------------------------------------------------------------------ 1. AI 자율제조 로봇 셀
CX,CY,PZ,HD=8.0,6.55,.32,math.radians(104)      # 원형 무대 중심, 윗면 높이, 차체 방향
def cell_parts(R):
    """로봇 4대 + 차체 + 바닥판(디지털 트윈 그림도 이 메시로 만든다)"""
    robotparts(); C=T4((CX,CY,PZ))@R4(HD,4,'Z'); lift=.62; car,door,hood=carbody(); CAR.update(car=car.data,door=door.data,hood=hood.data); car.matrix_world=R.F@C@T4((0,0,lift)); q=MB(); rbox(q,(2.334,0,.655),(.014,1.02,.016),M['kiet_led_w'],.007,'X'); [rbox(q,(2.334,s*.44,.62),(.014,.15,.045),M['kiet_led_w'],.015,'X') for s in(-1,1)]; rbox(q,(-2.434,0,.86),(.014,1.0,.016),M['kiet_led_a'],.007,'X'); put(R,q,'carled',C@T4((0,0,lift)),0,True,True); ch,led=chassis(); ch.matrix_world=R.F@C; led.matrix_world=R.F@C; led['lg']='glow'; w=wheel(); CAR['wheel']=w.data
    for x in(1.42,-1.42):
        for s in(-1,1): dup(w,R.F@C@T4((x,s*.80,.355))@R4(-s*math.pi/2,4,'X'))
    w.location=(0,0,-9000); w.hide_render=True
    b=MB()                                                   # 차체를 띄우는 기둥과 받침
    for x in(.86,-.86):
        for s in(-1,1): b.cyl((x,s*.60,.0),.075,.05,M['kiet_gun'],28); b.cyl((x,s*.60,.05),.032,.27+lift-.05,M['kiet_chrome'],24); b.cyl((x,s*.60,.24+lift),.06,.03,M['kiet_gun'],24)
    put(R,b,'posts',C); P=lambda x,y,z:C@Vector((x,y,z+lift))
    BM=lambda a,r:C@T4((r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),.35))@R4(math.radians(a)+math.pi,4,'Z')
    assembly(R,C,lift,door,hood,BM); [robot(R,BM(a,r),p,pt,tool) for a,r,p,pt,tool in((-112,3.1,P(-.15,-.62,1.44),.75,'scan'),(176,3.45,P(-1.95,.35,1.13),.62,'gun'))]
# ---- 동작(10초): 오른쪽 로봇이 문을 들고 와 끼우고 물러나면, 왼쪽 로봇이 보닛을 덮는다
Q90=math.pi/2
KDOOR=[(0,(-.05,2.45,1.95,Q90,-2.1)),(.4,(-.05,2.45,1.95,Q90,-2.1)),(2.2,(-.58,1.62,2.15,Q90,-Q90)),(3.1,(-.58,1.27,2.15,Q90,-Q90)),(3.7,(-.58,1.27,2.15,Q90,-Q90)),(4.5,(-.58,1.62,2.15,Q90,-Q90)),(6.4,(-.05,2.45,1.95,Q90,-2.1)),(10,(-.05,2.45,1.95,Q90,-2.1))]
KHOOD=[(0,(2.95,-.75,2.0,.95,.35)),(3.5,(2.95,-.75,2.0,.95,.35)),(5.4,(1.75,0,2.35,Q90,0)),(6.3,(1.60,0,2.05,Q90,0)),(6.8,(1.60,0,2.05,Q90,0)),(7.5,(1.65,0,2.3,Q90,0)),(9.2,(2.95,-.75,2.0,.95,.35)),(10,(2.95,-.75,2.0,.95,.35))]
SWAP=(8.9,9.7)
def assembly(R,C,lift,door,hood,BM):
    V=[]; [repaint(o,'kiet_steel','kiet_satin') for o in(door,hood)]              # 끼울 부품은 밝은 은색이라 차체와 구별된다
    for name,part,a,r,K,t1,cups in(('door',door,127,3.05,KDOOR,3.4,[(y,u) for y in(-.26,.26) for u in(.74,.98)]),('hood',hood,-38,3.12,KHOOD,6.55,[(y,u) for y in(-.40,.40) for u in(-.22,.22)])):
        B=BM(a,r); pose=lambda x,K=K:(lambda q:(q[:3],q[3],q[4]))(lerpk(x,K)); ROB[name]=bpy.data.objects.new('t',door.data)
        inv=B.inverted()@C; W,p,psi=pose(t1); a1,a2,b=ik(inv@Vector(W),p,0.); beta=math.radians(a)+math.pi; tip=B@R4(a1,4,'Z')@T4((OF,0,HS))@R4(a2,4,'Y')@T4((0,0,L1))@R4(b-a2,4,'Y')@T4((L2,0,0))@R4(p-b,4,'Y')@R4(a1-(psi-beta),4,'X')
        G=tip.inverted()@C@T4((0,0,lift)); bpy.data.objects.remove(ROB[name]); ROB[name]=handtool(name,part,G,cups); ROB[name].location=(0,0,-9000); ROB[name].hide_render=True
        hand=rob6(R,B,C,beta,pose,name,0); g,v0=faded(part,name+'g'); c,v1=faded(part,name+'c'); g.matrix_world=R.F@B; c.matrix_world=R.F@C@T4((0,0,lift)); part.location=(0,0,-9000); part.hide_render=True
        a0=lambda x,t1=t1:1. if x<t1 else ramp(x,*SWAP); a1_=lambda x,t1=t1:0. if x<t1 else 1-ramp(x,*SWAP); V+=[(v0,a0),(v1,a1_)]
        move(g,0,lambda x,h=hand,G=G,a=a0:h(x)@G if a(x)>.002 else h(x)@G@OFFM); move(c,0,lambda x,a=a1_:Matrix.Identity(4) if a(x)>.002 else OFFM)
    def tick(x):
        for S,f in V:
            for q in S: q.default_value=f(x)
    driver(R,0,tick)
def room1(R):
    F=R.F; b=R.mb(); s=R.mb(); g=R.mb(); r=R_(4); RR=4.2
    # 무대
    s.lathe((CX,CY,0),[(RR+.05,.02),(RR+.05,.10)],M['kiet_dark'],160); s.lathe((CX,CY,0),[(.01,PZ),(RR-.34,PZ)],M['kiet_plate'],160); s.lathe((CX,CY,0),[(RR-.34,PZ+.001),(RR-.30,PZ+.001)],M['kiet_led_b'],160); s.lathe((CX,CY,0),[(RR-.30,PZ),(RR+.24,PZ),(RR+.25,PZ-.01),(RR+.25,.13),(RR+.22,.115),(RR+.06,.115)],M['kiet_steelb'],160); g.lathe((CX,CY,0),[(RR+.07,.06),(RR+.17,.06),(RR+.17,.10),(RR+.07,.10),(RR+.07,.06)],M['kiet_led_w'],160)
    for i in range(24): a=i*math.pi/12; b.box((CX+2.3*math.cos(a),CY+2.3*math.sin(a),PZ+.001),(3.4,.006,.002),M['kiet_dark'],a)
    for q in(1.6,3.0): s.lathe((CX,CY,PZ),[(q-.004,.002),(q+.004,.002)],M['kiet_dark'],128)
    # 곡면 유리 원통 + 위쪽 고리
    n=20
    for i in range(n):
        a0,a1=2*math.pi*(i+.006)/n,2*math.pi*(i+.994)/n; P=[(CX+RR*math.cos(a0+(a1-a0)*j/8),CY+RR*math.sin(a0+(a1-a0)*j/8)) for j in range(9)]; v=[(x,y,z) for z in(PZ,2.98) for x,y in P]; g.add(v,[(j,j+1,j+10,j+9) for j in range(8)],M['kiet_glass'])
    s.lathe((CX,CY,2.98),[(RR-.05,0),(RR+.05,0),(RR+.05,.16),(RR-.05,.16),(RR-.05,0)],M['kiet_steelb'],160); g.lathe((CX,CY,2.972),[(RR-.03,0),(RR+.03,0),(RR+.03,.006),(RR-.03,.006),(RR-.03,0)],M['kiet_led_w'],160)
    # 천장: 동심원 조명 + 방사형 타공 루버
    for q,w,m in((3.5,.07,'kiet_led_w'),(2.3,.05,'kiet_led_b'),(1.15,.05,'kiet_led_w')): g.lathe((CX,CY,3.30),[(q-w/2,0),(q+w/2,0),(q+w/2,.05),(q-w/2,.05),(q-w/2,0)],M[m],144); s.lathe((CX,CY,3.31),[(q-w/2-.03,0),(q-w/2-.03,.09),(q+w/2+.03,.09),(q+w/2+.03,0)],M['kiet_dark'],144)
    for i in range(72): a=i*math.pi/36; q0,q1=1.35,RR-.1; b.box((CX+(q0+q1)/2*math.cos(a),CY+(q0+q1)/2*math.sin(a),3.45),(q1-q0,.02,.14),M['kiet_gun'],a)
    for i in range(3): a=i*2.094+.3; R.glow(CX+2.0*math.cos(a),CY+2.0*math.sin(a),3.26,1.6,1.6,95,(.84,.92,1))
    R.glow(CX,CY,3.28,3.4,3.4,60,(.55,.75,1)); upl(R,CX,CY,PZ+.05,2.6,1.2,26,(.2,.5,1))
    # 차체를 훑는 스포트
    for a,e,c in((2.4,110,(1,.95,.88)),(.9,90,(.75,.88,1)),(-1.2,90,(.6,.8,1)),(4.1,80,(1,.85,.65))): R.spot((CX+4.1*math.cos(a),CY+4.1*math.sin(a),3.25),(CX,CY,1.3),48,e,c)
    # 끝벽: 디지털 트윈 대형 화면
    ledwall(F,16.87,1.0,10.95,.42,3.06,'kiet_twin',2.2); b.b(16.86,16.905,.94,11.01,.36,3.12,M['kiet_dark']); b.b(16.80,16.91,.7,11.2,.02,.30,M['kiet_dark']); g.b(16.795,16.80,.7,11.2,.285,.30,M['kiet_led_b'])
    # 창가 전시대: 산업 부품 실물
    for i,x in enumerate(np.arange(1.6,16.2,2.05)):
        rbox(b,(x,1.0,.46),(.62,.62,.88),M['kiet_dark'],.03); b.b(x-.29,x+.29,.71,1.29,.90,.915,M['kiet_alu']); part(R,i,x,1.0,.915); R.spot((x,1.9,3.4),(x,1.0,1.1),26,16,(1,.95,.86))
    # 왼쪽: AI 서버 벽 + 관제 책상 + 자율이동로봇
    racks(R,b,g,2.0,14.8); [desk(R,6.4+i*2.3,16.9,0,20+i) for i in range(4)]; amr(R,3.6,16.4,.35)
    kiosk(R,3.2,8.0,math.radians(152),'kiet_ui0'); kiosk(R,14.2,9.7,math.radians(205),'kiet_ui1')
    R.out(b,'kiet_r1',.004); R.out(s,'kiet_r1s',0,True); R.out(g,'kiet_r1g',0,True,glow=True)
    cell_parts(R)
ONLY=None; BR=96; RD=4.75
def part(R,i,x,y,z):
    """부품 전시: 고정자, 기어, 베어링, 터빈, 감속기, 그리퍼 등"""
    b=MB(); L=T4((x,y,z)); i%=6; a=M['kiet_alu']; c=M['kiet_copper']; g=M['kiet_gun']; s=M['kiet_chrome']; br=M['kiet_brass']; Lx=L@T4((0,0,.24))@R4(.5,4,'Z')@R4(math.pi/2,4,'X')
    if i==0:                                         # 모터 고정자 + 헤어핀 코일
        for q in range(16): b.lathe((0,0,-.13+q*.0165),[(.13,0),(.21,0),(.21,.012),(.13,.012),(.13,0)],g,48)
        for q in range(48): an=q*math.pi/24; [pipe(b,[(.145*math.cos(an),.145*math.sin(an),sg*.13),(.147*math.cos(an),.147*math.sin(an),sg*.18),(.165*math.cos(an+.12),.165*math.sin(an+.12),sg*.205),(.185*math.cos(an+.2),.185*math.sin(an+.2),sg*.17),(.185*math.cos(an+.2),.185*math.sin(an+.2),sg*.13)],.0065,c,5) for sg in(-1,1)]
        put(R,b,'pt',Lx,0)
    elif i==1:                                       # 헬리컬 기어 축
        G=[plate('t',[gear(34,.0115),ring(.05,24)]+[ring(.03,18,.115*math.cos(q),.115*math.sin(q)) for q in np.arange(0,6.2,1.047)],.07,s,.003)]; o=merge(G,'kiet_pt'); o.matrix_world=R.F@Lx; b.cyl((0,0,-.2),.045,.4,g,28); b.cyl((0,0,.06),.075,.08,br,32); put(R,b,'pt',Lx,.003)
    elif i==2:                                       # 베어링
        b.lathe((0,0,-.05),[(.16,0),(.21,0),(.215,.01),(.215,.09),(.21,.1),(.16,.1),(.155,.05),(.16,0)],s,64); b.lathe((0,0,-.05),[(.07,0),(.11,0),(.115,.05),(.11,.1),(.07,.1),(.07,0)],s,48); [b.sph((.135*math.cos(q*.628),.135*math.sin(q*.628),0),.036,s,14) for q in range(10)]; b.lathe((0,0,-.006),[(.125,0),(.145,0),(.145,.012),(.125,.012),(.125,0)],br,48); put(R,b,'pt',Lx,0)
    elif i==3:                                       # 터빈 휠
        b.lathe((0,0,-.06),[(.001,.18),(.03,.17),(.06,.11),(.085,.05),(.1,0),(.001,0)],a,40)
        for q in range(26): an=q*2*math.pi/26; f=lambda rr,z,d:(rr*math.cos(an+d),rr*math.sin(an+d),z); b.add([f(.07,.06,0),f(.215,.05,.05),f(.215,-.05,.22),f(.09,-.05,.12),f(.07,.056,.02),f(.215,.046,.07),f(.215,-.054,.24),f(.09,-.054,.14)],[(0,1,2,3),(7,6,5,4),(1,5,6,2),(0,4,5,1),(2,6,7,3)],a)
        put(R,b,'pt',Lx,0)
    elif i==4:                                       # 4680 원통 전지 다발
        for u in range(-2,3):
            for v in range(-2,3):
                if abs(u+v)<3: px,py=(u+v*.5)*.098,v*.085; b.lathe((px,py,0),[(.001,0),(.045,0),(.046,.004),(.046,.27),(.043,.28),(.02,.281),(.02,.29),(.001,.29)],M['kiet_chrome'],24); b.cyl((px,py,.05),.0466,.17,M['kiet_blue'],24)
        put(R,b,'pt',L,0)
    else:                                            # 3지 그리퍼
        b.cyl((0,0,0),.12,.03,g,32); b.cyl((0,0,.03),.06,.13,a,28); b.cyl((0,0,.16),.09,.05,M['kiet_orange'],32)
        for q in range(3): an=q*2.094; f=lambda rr,z:(rr*math.cos(an),rr*math.sin(an),z); [b.rod(f(*u),f(*v),.016,m,12) for u,v,m in(((.07,.2),(.15,.29),g),((.15,.29),(.12,.42),a),((.12,.42),(.05,.49),g))]; [b.sph(f(*u),.024,s,8) for u in((.15,.29),(.12,.42))]
        put(R,b,'pt',L,.002)
def gear(N,m,k=.95,ph=0):
    """사다리꼴 이 톱니 외곽선. m: 모듈(피치지름/잇수)"""
    rp=m*N/2; h=math.pi/(2*N)*k; o=[]
    for i in range(N): a=2*math.pi*i/N+ph; o+=[((rp+d*m)*math.cos(a+q*h),(rp+d*m)*math.sin(a+q*h)) for d,q in((-1.12,-1.42),(-.1,-1.02),(.72,-.62),(.92,-.46),(.92,.46),(.72,.62),(-.1,1.02),(-1.12,1.42))]
    return o
def racks(R,b,g,x0,x1):
    r=R_(9)
    for x in np.arange(x0,x1,.82):
        b.b(x,x+.80,YW-1.0,YW-.05,.02,2.35,M['kiet_dark']); b.b(x+.04,x+.76,YW-1.01,YW-1.0,.12,2.28,M['kiet_rub'])
        for i in range(24):
            z=.18+i*.086; b.b(x+.07,x+.73,YW-1.03,YW-1.01,z,z+.068,M['kiet_gun' if r.random()<.7 else 'kiet_panel']); n=r.randrange(2,9)
            for q in range(n): g.b(x+.10+q*.022,x+.112+q*.022,YW-1.034,YW-1.03,z+.028,z+.040,M['kiet_led_b' if r.random()<.8 else 'kiet_led_a'])
        g.b(x+.0,x+.012,YW-1.04,YW-1.01,.1,2.3,M['kiet_led_b'])
    b.b(x0-.05,x1+.1,YW-1.05,YW-.05,2.35,2.42,M['kiet_steelb']); R.glow((x0+x1)/2,YW-1.5,2.9,x1-x0,.3,60,(.4,.65,1))
def kiosk(R,x,y,rot,img):
    """기울어진 강철 터치 테이블"""
    L=T4((x,y,0))@R4(rot,4,'Z'); b=MB(); rbox(b,(0,0,.04),(.7,.46,.04),M['kiet_dark'],.04); b.box((0,.02,.5),(.34,.10,.94),M['kiet_steelb'],0,(math.radians(-8),'X')); b.box((0,0,1.0),(1.24,.72,.05),M['kiet_dark'],0,(math.radians(26),'X')); put(R,b,'kiosk',L,.008)
    T=T4((0,0,1.0))@R4(math.radians(26),4,'X')@T4((0,0,.028))@Matrix(((-1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1)))@T4((0,-.035,0)); I.scr(R.F@L@T,(0,0,0),1.14,.641,img,0,0,e=1.5,frame_=False)
def amr(R,x,y,rot):
    """자율이동로봇(AMR): 배터리 팩 운반"""
    L=T4((x,y,.02))@R4(rot,4,'Z'); b=MB(); g=MB(); rbox(b,(0,0,.24),(1.9,1.05,.26),M['kiet_blue'],.12); rbox(b,(0,0,.09),(1.82,.98,.08),M['kiet_rub'],.1); rbox(b,(0,0,.40),(1.5,.8,.06),M['kiet_alu'],.04); rbox(b,(0,0,.51),(1.3,.7,.14),M['kiet_dark'],.04); [b.b(-.6+i*.1,-.52+i*.1,-.3,.3,.58,.60,M['kiet_alu']) for i in range(12)]; [b.lathe((sx*.82,sy*.40,.37),[(.07,0),(.07,.06),(.05,.08),(.001,.08)],M['kiet_rub'],24) for sx,sy in((-1,-1),(1,1))]
    g.prism(rpoly([(-.96,-.535),(.96,-.535),(.96,.535),(-.96,.535)],.13,6),.125,.15,M['kiet_led_b']); put(R,b,'amr',L,.006); put(R,g,'amrg',L,0,True,True)
# ------------------------------------------------------------------ 2. 반도체와 이차전지
def foupmesh():
    b=MB(); f=M['kiet_foup']; w=M['kiet_white']; rbox(b,(0,0,.17),(.40,.36,.32),f,.03); [b.cyl((0,0,.05+i*.0205),.148,.002,M['kiet_chrome'],32) for i in range(12)]; rbox(b,(0,0,.342),(.17,.17,.025),w,.02); rbox(b,(0,0,.325),(.08,.08,.03),w,.01); rbox(b,(0,-.185,.17),(.36,.015,.29),w,.02,'Y'); [b.b(x-.012,x+.012,-.12,.12,.10,.24,w) for x in(-.212,.212)]
    o=b.obj('kiet_foup',.002,True); bake(o); o.location=(0,0,-9000); o.hide_render=True; return o
def room2(R):
    F=R.F; b=R.mb(); g=R.mb(); s=R.mb(); r=R_(11); X0,X1,Y0,Y1,RC=23.6,32.86,.5,7.3,2.5; ZF,ZC=.12,2.92
    # --- 유리 클린룸 외곽선(둥근 모서리)
    A=[(X1,Y1)]+arc(X0+RC,Y1-RC,RC,math.pi/2,math.pi,16)+[(X0,Y0)]; Pf=[(X1,Y0)]+A
    b.prism(Pf,.02,ZF,M['kiet_steelb'],M['kiet_perf']); D=[0]
    for p,q in zip(A,A[1:]): D.append(D[-1]+math.dist(p,q))
    at=lambda d:tuple(np.interp(d,D,[p[k] for p in A]) for k in(0,1)); n=int(D[-1]/1.16); step=D[-1]/n
    for i in range(n):                                       # 유리 + 얇은 흰 기둥
        ds=np.linspace(i*step+.012,(i+1)*step-.012,7); P=[at(d) for d in ds]; g.add([(x,y,z) for z in(ZF,ZC) for x,y in P],[(j,j+1,j+8,j+7) for j in range(6)],M['kiet_agl2']); x,y=at(i*step); b.cyl((x,y,ZF),.017,ZC-ZF,M['kiet_white'],12)
    W=lambda off:[(x+nx*off,y+ny*off) for (x,y),(nx,ny) in zip(A,nor(A))]
    def band(o,off0,off1,z0,z1,m):
        P,Q=W(off0),W(off1); k=len(P); o.add([(x,y,z) for z in(z0,z1) for L in(P,Q) for x,y in L],[(j,j+1,k+j+1,k+j) for j in range(k-1)]+[(2*k+j,3*k+j,3*k+j+1,2*k+j+1) for j in range(k-1)]+[(j,2*k+j,2*k+j+1,j+1) for j in range(k-1)]+[(k+j,k+j+1,3*k+j+1,3*k+j) for j in range(k-1)],M[m])
    band(s,-.06,.10,ZC,3.36,'kiet_white'); band(g,.10,.108,ZC+.05,ZC+.075,'kiet_led_a'); band(g,.02,.09,ZC-.006,ZC-.001,'kiet_led_a'); band(s,-.05,.06,.02,ZF+.02,'kiet_white'); band(g,.06,.07,.035,.06,'kiet_led_a')
    # --- 호박색 발광 천장(FFU 격자)
    for x in np.arange(X0+.05,X1-.3,1.22):
        for y in np.arange(Y0+.05,Y1-.3,.62):
            c=(x+.6,y+.3)
            if c[0]<X0+RC and c[1]>Y1-RC and math.hypot(c[0]-X0-RC,c[1]-Y1+RC)>RC-.3: continue
            g.b(x+.03,x+1.19,y+.03,y+.59,2.955,2.96,M['kiet_ffu'])
    b.prism([(x,y) for x,y in Pf],2.965,3.0,M['kiet_white']); [b.b(x-.015,x+.015,Y0,Y1-(RC if x<X0+.5 else 0),2.93,2.965,M['kiet_white']) for x in np.arange(X0+.05,X1,1.22)]
    for x in(25.6,28.4,31.2): R.glow(x,3.2,2.9,2.4,4.4,46,(1,.62,.12)).data.spread=math.radians(76)
    # --- 노광기: 흰 외장 + 광학계를 드러낸 절개창
    w=M['kiet_white']; k=M['kiet_dark']; sx0,sx1,sy0,sy1=26.0,31.6,.8,3.2; wx0,wx1,wz0,wz1=27.9,30.7,.82,2.18
    for a in((sx0,wx0,sy0,sy1,ZF+.06,2.5),(wx1,sx1,sy0,sy1,ZF+.06,2.5),(wx0,wx1,sy0,sy1,ZF+.06,wz0),(wx0,wx1,sy0,sy1,wz1,2.5),(wx0,wx1,sy0,sy0+.5,wz0,wz1)): b.b(*a,w)
    b.b(sx0+.02,sx1-.02,sy0,sy1-.02,ZF,ZF+.06,k); b.b(wx0,wx1,sy0+.5,sy0+.52,wz0,wz1,k); b.b(wx0,wx1,sy0+.5,sy1,wz0,wz0+.02,k); b.b(wx0,wx1,sy0+.5,sy1,wz1-.02,wz1,k); g.b(wx0-.03,wx1+.03,sy1+.002,sy1+.006,wz0-.03,wz0,M['kiet_led_b']); g.b(wx0-.03,wx1+.03,sy1+.002,sy1+.006,wz1,wz1+.03,M['kiet_led_b'])
    for x in np.arange(sx0+.38,sx1,.38):
        if x<wx0-.05 or x>wx1+.05: b.b(x-.003,x+.003,sy1,sy1+.002,ZF+.06,2.5,k)
    b.b(sx0,wx0,sy1,sy1+.002,1.32,1.33,k); b.b(wx1,sx1,sy1,sy1+.002,1.32,1.33,k); b.b(sx0-.002,sx0,sy0,sy1,1.32,1.33,k)
    Q=[(28.1,2.05),(28.55,1.0),(29.0,1.95),(29.25,1.12),(29.75,2.0),(30.05,1.05),(30.4,1.7),(30.2,.88)]          # 거울 사이를 튀는 빛
    for i,(x,z) in enumerate(Q):
        a=Vector((Q[max(i-1,0)][0]-x,0,Q[max(i-1,0)][1]-z)); c=Vector((Q[min(i+1,7)][0]-x,0,Q[min(i+1,7)][1]-z)); d=(a.normalized()+c.normalized()); d=d.normalized() if d.length>.05 else Vector((0,0,1)); s.cyl(Vector((x,2.35,z))-d*.05,.17,.045,M['kiet_chrome'],40,axis=d); s.cyl(Vector((x,2.35,z))-d*.10,.12,.05,M['kiet_gun'],28,axis=d)
        if i<7: x1,z1=Q[i+1]; g.cyl((x,2.35,z),.055,(Vector((x1,0,z1))-Vector((x,0,z))).length,M['kiet_beam'],20,.035,axis=Vector((x1-x,0,z1-z)),cap=False)
    for i in range(26): x=r.uniform(wx0+.1,wx1-.1); z=r.choice([r.uniform(.86,1.0),r.uniform(1.95,2.12)]); s.rod((x,1.5,z),(x+r.uniform(-.4,.4),1.6,z+r.uniform(-.2,.2)),r.uniform(.012,.035),M[r.choice(['kiet_alu','kiet_gun','kiet_copper','kiet_hv'])],10)
    R.glow(29.3,2.7,2.12,2.4,.5,34,(.35,.55,1)); I.scr(F@T4((27.2,sy1+.0,1.72)),(0,0,0),.62,.35,'kiet_ui1',0,0,e=1.4); I.scr(F@T4((31.2,sy1,1.72)),(0,0,0),.42,.24,'kiet_ui0',0,0,e=1.4)
    for x,mm in((26.15,'kiet_led_b'),(31.45,'kiet_led_a')): s.cyl((x,sy1-.15,2.5),.012,.12,M['kiet_alu'],10); g.cyl((x,sy1-.15,2.62),.03,.08,M[mm],20)
    # --- 웨이퍼 이송 로봇 + FOUP 로드포트
    FP=foupmesh(); fp=lambda x,y,z,a=0:dup(FP,F@T4((x,y,z))@R4(a,4,'Z'),'kiet_foupi')
    for i in range(4): x=24.15; y=1.0+i*.56; b.b(x-.28,x+.28,y-.25,y+.25,ZF,.92,w); b.b(x-.24,x+.24,y-.23,y+.23,.92,.935,k); fp(x,y,.935,math.pi/2)
    b.b(24.45,24.6,.75,3.0,ZF,2.3,w); wbot(R,26.9,5.15,ZF); wbot(R,25.6,4.0,ZF,2.2)
    b.b(27.9,29.3,5.0,5.7,ZF,.92,M['kiet_inox']); b.b(27.85,29.35,4.95,5.75,.92,.94,M['kiet_alu']); [fp(28.15+i*.46,5.35,.94,.05*i) for i in range(3)]; cluster(R,30.75,5.0,ZF)
    for i,(x,q) in enumerate(((26.6,.14),(27.3,.09),(31.0,.16),(30.3,.07),(29.6,.07))): s.cyl((x,1.7,2.5),q,.5,M['kiet_inox'],28); s.lathe((x,1.7,2.55),[(q,0),(q+.03,0),(q+.03,.03),(q,.03)],M['kiet_alu'],28)
    for x in(26.25,27.6,30.95): b.b(x-.10,x-.085,sy1+.03,sy1+.045,1.0,1.28,M['kiet_gun']); [b.b(x-.12,x+.24,sy1,sy1+.006,.32+i*.035,.34+i*.035,M['kiet_gun']) for i in range(8)]
    b.b(sx0,sx1,sy1,sy1+.004,2.40,2.43,M['kiet_led_v'] if 0 else M['kiet_grey'])
    # --- 무지갯빛 웨이퍼 벽(물결로 기울어 자리마다 색이 다르다)
    b.b(32.88,32.905,.45,11.2,.12,3.4,M['kiet_panel']); w0=wafermesh(); B=Matrix(((0,0,-1,0),(-1,0,0,0),(0,1,0,0),(0,0,0,1)))
    for i in range(23):
        for j in range(6):
            y=.95+i*.455; z=.52+j*.455; s.cyl((32.72,y,z),.02,.17,M['kiet_gun'],12,axis=Vector((1,0,0))); dup(w0,F@T4((32.71,y,z))@B@R4(.30*math.sin(y*1.05+z*1.5-2.5)+.05*math.sin(y*23+z*31),4,'Y')@R4(-.10+.24*math.cos(y*.8-z*1.7+1.85)+.05*math.sin(y*37+z*11),4,'X'),'kiet_wf')
    for y0,y1 in((.5,11.15),): g.b(32.80,32.87,y0,y1,.06,.09,M['kiet_led_b']); g.b(32.80,32.87,y0,y1,3.30,3.33,M['kiet_led_w'])
    for y in(8.2,10.2): R.spot((30.9,y,3.35),(32.7,y,1.6),70,60,(.92,.96,1))
    # --- 분해된 각형 전지 탑
    battery(R,21.45,7.0); packtable(R,28.2,9.35)
    # --- 천장 반송(OHT) 레일 + 점조명 천장
    for y in(8.35,10.35): [b.b(17.2,32.8,y+u,y+u+.04,3.16,3.24,M['kiet_steelb']) for u in(-.09,.05)]; [b.b(x-.02,x+.02,y-.1,y+.1,3.24,3.5,k) for x in np.arange(17.8,32.6,1.5)]
    oht(R,FP,b,g)
    b.b(18.0,32.4,8.75,9.95,3.36,3.40,k)
    for x in np.arange(18.3,32.3,.36):
        for y in np.arange(8.9,9.9,.3): g.cyl((x,y,3.352),.016,.008,M['kiet_led_dot'],10)
    for x in(19.8,23.6,27.4,31.0): R.spot((x,9.35,3.34),(x,9.35,0),92,34,(1,.93,.84))
    # --- 왼쪽: FOUP 저장고(스토커) + 분석 책상
    b.b(18.2,31.6,YW-.08,YW-.02,.1,2.75,k); g.b(18.3,31.5,YW-.085,YW-.08,.2,2.65,M['kiet_ffu2'])
    for x in np.arange(18.2,31.7,1.115): b.b(x-.02,x+.02,YW-.62,YW-.08,.06,2.75,w)
    for j in range(5): z=.22+j*.5; b.b(18.2,31.6,YW-.62,YW-.10,z-.02,z,M['kiet_alu']); [fp(x+dx,YW-.36,z,math.pi if r.random()<.6 else 0) for x in np.arange(18.76,31.2,1.115) for dx in(-.26,.26) if r.random()<.86]
    b.b(18.1,31.7,YW-.66,YW-.02,2.75,2.95,w); [desk(R,20.2+i*2.5,16.6,0,50+i) for i in range(4)]
    R.out(b,'kiet_r2',.003); R.out(s,'kiet_r2s',.002,True); R.out(g,'kiet_r2g',0,glow=True)
# ---- 동작(10초): 천장 운반차가 웨이퍼 상자를 싣고 와 받침대에 내려놓는다 → 전지 모형의 층이 열렸다가 아래부터 한 층씩 쌓여 뚜껑이 닫힌다 → 상자를 다시 싣고 돌아간다
OX,PORT,PH=20.6,22.95,.93                                     # 차의 처음 자리, 받침대 자리와 윗면 높이
ohtx=lambda x:lerpk(x,[(0,(OX,)),(.2,(OX,)),(2.3,(PORT,)),(7.85,(PORT,)),(9.95,(OX,))])[0]
hoist=lambda x:lerpk(x,[(0,(0.,)),(2.3,(0.,)),(3.65,(2.55-PH,)),(6.6,(2.55-PH,)),(7.9,(0.,))])[0]
def oht(R,FP,b,g):
    """천장 반송차: 몸체는 레일을 따라가고, 집게는 띠 네 줄에 매달려 오르내린다"""
    F=R.F; I_=M['kiet_inox']; V=MB(); rbox(V,(0,0,3.13),(.62,.30,.10),I_,.04); rbox(V,(0,0,2.99),(.5,.44,.16),I_,.05); [V.b(x-.015,x+.015,-.17,.17,2.62,2.95,M['kiet_grey']) for x in(-.25,.25)]; v0=bake(V.obj('kiet_oht',.003,True)); G=MB(); G.b(-.2,.2,.222,.226,2.97,2.99,M['kiet_led_b']); G.b(-.2,.2,-.226,-.222,2.97,2.99,M['kiet_led_b']); g0=G.obj('kiet_ohtg'); g0['lg']='glow'
    q=MB(); rbox(q,(0,0,2.915),(.30,.26,.03),M['kiet_gun'],.02); [q.b(x-.012,x+.012,-.05,.05,2.868,2.90,M['kiet_gun']) for x in(-.095,.095)]; h0=q.obj('kiet_ohth',.002,True); q=MB(); [q.b(x-.011,x+.011,y-.0025,y+.0025,-1,0,M['kiet_rub']) for x in(-.11,.11) for y in(-.09,.09)]; w0=q.obj('kiet_ohtw')
    for y,x in((10.35,24.2),(10.35,31.0),(8.35,27.4)): [dup(o,F@T4((x,y,2.55 if o is FP else 0)),'kiet_ohts') for o in(v0,g0,h0,FP)]              # 나머지 세 대는 서 있다
    for o in(v0,g0): move(matte(dup(o,F,'kiet_ohtv')),1,lambda x:T4((ohtx(x),8.35,0)))
    for o,z in((h0,0),(FP,2.55)): move(matte(dup(o,F,'kiet_ohtv')),1,lambda x,z=z:T4((ohtx(x),8.35,z-hoist(x))))
    move(matte(dup(w0,F,'kiet_ohtw')),1,lambda x:T4((ohtx(x),8.35,2.93))@(Matrix.Diagonal((1,1,hoist(x),1)) if hoist(x)>1e-3 else OFFM))
    for o in(v0,g0,h0,w0): o.location=(0,0,-9000); o.hide_render=True
    c=MB(); rbox(c,(0,0,.46),(.54,.54,.80),M['kiet_steelb'],.05); rbox(c,(0,0,.05),(.46,.46,.06),M['kiet_dark'],.04); rbox(c,(0,0,.885),(.58,.58,.05),M['kiet_dark'],.05); rbox(c,(0,0,.915),(.44,.40,.02),M['kiet_alu'],.03); rbox(c,(.09,-.30,.76),(.98,.05,1.44),M['kiet_panel'],.05,'Y'); put(R,c,'port',T4((PORT,8.35,0)),.004); c=MB(); c.prism(rpoly([(-.24,-.24),(.24,-.24),(.24,.24),(-.24,.24)],.04),.082,.095,M['kiet_led_a']); c.b(-.33,.51,-.274,-.270,1.40,1.408,M['kiet_led_b']); put(R,c,'portg',T4((PORT,8.35,0)),0,True,True)
def layer_open(x,k,n):
    """전지 층 k 가 열린 정도 0..1: 함께 올라갔다가 아래층부터 차례로 내려앉는다"""
    a=4.7+k*.265; return ramp(x,3.55,4.6)*(1-ramp(x,a,a+(.62 if k<n-1 else .8)))
def nor(P):
    """꺾은선의 바깥(카메라 쪽) 법선"""
    o=[]
    for i in range(len(P)): a,b=P[max(i-1,0)],P[min(i+1,len(P)-1)]; dx,dy=b[0]-a[0],b[1]-a[1]; l=math.hypot(dx,dy); o.append((dy/l,-dx/l) if (dy*0-dx*1)>=0 else (dy/l,-dx/l))
    return o
def wafermesh():
    b=MB(); b.cyl((0,0,0),.2,.003,M['kiet_wafer'],96); b.lathe((0,0,-.002),[(.2,0),(.206,.001),(.206,.006),(.2,.007)],M['kiet_chrome'],96); o=b.obj('kiet_wafer0',0,True); o['lg']='glow'; o.location=(0,0,-9000); o.hide_render=True; return o
def wbot(R,x,y,z,ph=0.):
    """웨이퍼 이송 로봇: 원통 + 접이식 팔 + 포크 위 웨이퍼"""
    b=MB(); b.lathe((0,0,0),[(.001,.0),(.24,0),(.24,.03),(.19,.05),(.19,.70),(.17,.73),(.001,.73)],M['kiet_white'],48); b.lathe((0,0,.3),[(.192,0),(.194,.01),(.192,.02)],M['kiet_gun'],48); put(R,b,'wb',T4((x,y,z)),0)
    c=MB(); al=M['kiet_alu']; c.prism(hull2((0,0),.085,(.36,0),.065),.74,.79,al); c.cyl((.36,0,.79),.05,.02,M['kiet_gun'],28); c.prism(hull2((.36,0),.065,(.62,.22),.05),.81,.85,al); c.cyl((.62,.22,.85),.035,.02,M['kiet_gun'],24); L=T4((.62,.22,.875))@R4(.25,4,'Z'); d=MB(L); d.b(-.05,.12,-.05,.05,0,.012,al); [d.b(.1,.44,s_*.06-.02,s_*.06+.02,0,.01,al) for s_ in(-1,1)]; c.v+=[]; put(R,c,'wb2',T4((x,y,z)),.002)
    o=put(R,d,'wb3',T4((x,y,z)),0); q=dup(bpy.data.objects['kiet_wafer0'] if 'kiet_wafer0' in bpy.data.objects else wafermesh(),R.F@T4((x,y,z))@L@T4((.33,0,.013))); q.hide_render=False
    for e in(bpy.data.objects[-1:] if 0 else [x_ for x_ in(o,q)]): pass
def cluster(R,x,y,z):
    """증착·식각 클러스터 장비: 육각 이송실 + 공정 챔버, 플라스마 관찰창"""
    b=MB(); g=MB(); I_=M['kiet_inox']; G=M['kiet_gun']; L=T4((x,y,z)); hx=[(.52*math.cos(a),.52*math.sin(a)) for a in np.arange(0,6.2,math.pi/3)]; b.prism(rpoly(hx,.04,3),.62,.95,I_); b.prism(rpoly([(u*.9,v*.9) for u,v in hx],.04,3),.0,.62,M['kiet_dark']); b.lathe((0,0,.95),[(.36,0),(.36,.03),(.32,.04),(.001,.04)],M['kiet_alu'],48); [b.cyl((.33*math.cos(a),.33*math.sin(a),.98),.016,.02,G,6) for a in np.arange(0,6.2,.524)]
    for i in range(5):
        a=i*math.pi/3+math.pi/6+math.pi/3; cx,cy=.92*math.cos(a),.92*math.sin(a); b.cyl((cx,cy,.0),.10,.55,G,24); b.lathe((cx,cy,.55),[(.001,0),(.28,0),(.28,.05),(.25,.06),(.25,.34),(.29,.35),(.29,.40),(.24,.41),(.20,.52),(.08,.58),(.001,.58)],I_,48); b.box((.66*math.cos(a),.66*math.sin(a),.76),(.22,.26,.16),M['kiet_alu'],a); [b.cyl((cx+.27*math.cos(q),cy+.27*math.sin(q),.95),.012,.02,G,6) for q in np.arange(0,6.2,.785)]
        w=a; g.cyl((cx+.245*math.cos(w),cy+.245*math.sin(w),.74),.055,.03,M['kiet_led_v'],24,axis=Vector((math.cos(w),math.sin(w),0))); b.cyl((cx+.24*math.cos(w),cy+.24*math.sin(w),.74),.075,.028,M['kiet_alu'],24,axis=Vector((math.cos(w),math.sin(w),0)))
        for k in range(3): pipe(b,spl([(cx+.05*k-.05,cy,1.12),(cx+.05*k-.05,cy,1.3+.05*k),(cx*.6,cy*.6,1.42+.05*k),(0,0,1.5+.04*k),(0,0,2.8)],8),.011,M[('kiet_chrome','kiet_copper','kiet_hv')[k]],8)
    put(R,b,'clu',L,.003); put(R,g,'clug',L,0,True,True)
def battery(R,x,y):
    """원통형 이차전지: 유리로 만든 대형 셀 안에 구리 음극과 알루미늄 양극이 번갈아 쌓이고 그 사이가 빛난다. 옆에는 완성 셀 두 개"""
    L=T4((x,y,0))@R4(math.radians(BR),4,'Z'); b=MB(); g=MB(); st_=M['kiet_chrome']; cu,al=turned('kiet_t_cu2','#e08a5a',.24),M['kiet_t_steel']; an=mat('kiet_ano','#2468ea',.24,1,coat=.4)
    b.lathe((0,0,0),[(1.08,.02),(1.08,.22),(1.06,.24),(.001,.24)],M['kiet_plate'],128); b.lathe((0,0,0),[(1.081,.09),(1.095,.095),(1.095,.20),(1.081,.205)],M['kiet_steelb'],128); g.lathe((0,0,0),[(1.085,.035),(1.12,.035),(1.12,.05),(1.085,.05),(1.085,.035)],M['kiet_led_b'],128); g.lathe((0,0,.241),[(1.0,0),(1.015,0)],M['kiet_led_b'],128)
    def lid(b,px,py,q,z=0):
        cap=[(q*.985,-.02),(q*1.03,-.02),(q*1.045,-.005),(q*1.045,.05),(q*1.02,.07),(q*.90,.075),(q*.86,.055),(q*.52,.055),(q*.48,.075),(q*.46,.135),(q*.42,.155),(.001,.155)]; b.lathe((px,py,z),cap,st_,96); [b.cyl((px+q*.69*math.cos(a),py+q*.69*math.sin(a),z+.055),q*.05,.012,M['kiet_gun'],6) for a in np.arange(0,6.2,.785)]
    def cell(px,py,q,z0,h,glass):
        if not glass: lid(b,px,py,q,z0+h)
        b.lathe((px,py,z0),[(q*.9,0),(q*1.03,0),(q*1.045,.015),(q*1.045,.07),(q*1.03,.085),(q*.985,.085)],st_,96)
        if not glass: b.lathe((px,py,0),[(q,z0+.08),(q,z0+h)],al,96); b.lathe((px,py,0),[(q,z0+.22),(q+.003,z0+.223),(q+.003,z0+h-.18),(q,z0+h-.177)],an,96); [b.lathe((px,py,z),[(q+.001,0),(q+.004,.003),(q+.004,.027),(q+.001,.03)],st_,96) for z in(z0+.20,z0+h-.16)]; g.lathe((px,py,z0+h*.52),[(q+.002,0),(q+.005,0),(q+.005,.012),(q+.002,.012)],M['kiet_led_a'],96); return
        c=MB(); c.lathe((px,py,0),[(q,z0+.08),(q,z0+h)],M['kiet_glass'],96); put(R,c,'batglass',L,0); K=int((h-.16)/.074); w=.86*q; k0=12; n=K-k0+1
        for k in range(K):
            z=z0+.11+k*.074; B_,G_=(b,g) if k<k0 else (MB(),MB()); u=(px,py,z) if k<k0 else (0,0,0); B_.lathe(u,[(.05,0),(w-.012,0),(w,.012),(w,.048),(w-.012,.060),(.05,.060)],cu if k%2 else al,96); G_.lathe((u[0],u[1],u[2]+.0605),[(w*.955,0),(w*.955,.013)],M['kiet_led_a' if k<2 or k>K-3 else 'kiet_led_b'],80)
            if k>=k0: [move(matte(rest(put(R,m_,'layer',L@T4((px,py,z)),0,True,gl)),not gl),1,lambda x,k=k:T4((0,0,.082*(k-k0+1)*layer_open(x,k-k0,n)))) for m_,gl in((B_,False),(G_,True))]
        b.cyl((px,py,z0),.05,h,M['kiet_chrome'],24); b.cyl((px,py,z0+h),.022,3.27-z0-h,M['kiet_chrome'],20)            # 층이 미끄러져 오르내리는 가운데 축
        c=MB(); lid(c,0,0,q); move(matte(rest(put(R,c,'batcap',L@T4((px,py,z0+h)),0))),1,lambda x:T4((0,0,.82*layer_open(x,n-1,n))))
    cell(-.16,.0,.56,.24,1.78,True); cell(.46,.60,.27,.24,1.02,False); cell(.52,-.58,.27,.24,.70,False)
    q=MB(); q.lathe((-.16,0,0),[(.572,0),(.596,0),(.596,.022),(.572,.022),(.572,0)],M['kiet_led_w'],96); put(R,q,'batring',L@T4((0,0,1.5)),0,True,True)
    put(R,b,'bat',L,0); put(R,g,'batg',L,0,True,True); w=lambda a,q,z:(x+q*math.cos(math.radians(BR+a)),y+q*math.sin(math.radians(BR+a)),z)
    for a,q,e,c in((34,2.6,120,(1,.95,.88)),(-38,2.6,110,(.70,.84,1)),(150,2.2,60,(1,.80,.58))): R.spot(w(a,q,3.35),(x,y,1.1),54,e,c)
def packtable(R,x,y):
    """원통 전지 셀투팩: 유리 덮개 아래 전지 350개"""
    b=MB(); g=MB(); L=T4((x,y,0)); rbox(b,(0,0,.42),(2.9,1.3,.64),M['kiet_steelb'],.10); rbox(b,(0,0,.06),(2.7,1.1,.08),M['kiet_dark'],.10); rbox(b,(0,0,.77),(2.96,1.36,.06),M['kiet_dark'],.12); g.prism(rpoly([(-1.44,-.64),(1.44,-.64),(1.44,.64),(-1.44,.64)],.10),.085,.10,M['kiet_led_a'])
    c=MB(); c.lathe((0,0,0),[(.001,0),(.042,0),(.043,.003),(.043,.115),(.040,.12),(.020,.121),(.019,.128),(.001,.128)],M['kiet_chrome'],20); c.lathe((0,0,.018),[(.0435,0),(.0435,.085)],M['kiet_blue'],20); c0=c.obj('kiet_cell',0,True); n=0
    for i in range(29):
        for j in range(13):
            px,py=-1.30+i*.0925+(j%2)*.046,-.49+j*.081
            if px<1.33: q=dup(c0,R.F@L@T4((px,py,.80)),'kiet_celli')
    c0.location=(0,0,-9000); c0.hide_render=True
    for j in range(0,13,2): g.b(-1.34,1.36,-.49+j*.081+.038,-.49+j*.081+.043,.802,.81,M['kiet_led_a'])
    for j in range(1,13,2): pipe(b,[(-1.3+i*.0925,-.49+j*.081+(.0 if i%2 else -.04),.934) for i in range(29)],.004,M['kiet_copper'],5)
    for sx,sy in((-1,-1),(-1,1),(1,-1),(1,1)): b.b(sx*1.42-.01,sx*1.42+.01,sy*.62-.01,sy*.62+.01,.80,1.02,M['kiet_chrome'])
    put(R,b,'pk',L,.004); put(R,g,'pkg',L,0,True,True); h=MB(); h.b(-1.44,1.44,-.64,.64,1.02,1.028,M['kiet_glass2']); put(R,h,'pkh',L,0); R.spot((x-1,y+1.3,3.3),(x,y,.8),60,30,(1,.9,.75)); R.spot((x+1,y+1.0,3.3),(x+.3,y,.8),60,30,(1,.9,.75))
# ------------------------------------------------------------------ 3. 산업 공급망
XW,GY=47.3,14.72                                  # 톱니 벽 앞면 x, 왼쪽 끝 y
def wash(R,p,t,w,h,e,col):
    """임의 방향 면광원(전시 조명)"""
    o=R.glow(0,0,0,w,h,e,col); o.matrix_world=R.F@(T4(p)@(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()); return o
# ------------------------------------------------------------------ 3. 경제안보·통상연구실: 막힌 해협을 돌아 새 항구에 닿는 배
DW,DD,TA=5.3,3.05,math.radians(16.5)                                                       # 바다판의 폭과 깊이, 보는 이 쪽으로 기울인 각
_vd=Vector((8.1,-5.9,0)).normalized(); _rt=Vector((_vd.y,-_vd.x,0)); TC=Vector((34.9,12.9,0))+_vd*6.12+_rt*1.52; TC.z=.60+DD/2*math.sin(TA)
def seaframe():
    """로컬 x=화면 오른쪽, y=안쪽(북), z=판에 수직. 카메라에서 정면으로 보이게 놓는다"""
    y=_vd*math.cos(TA)+Vector((0,0,1))*math.sin(TA); z=_rt.cross(y); return T4(TC)@Matrix((_rt,y,z)).transposed().to_4x4()
def rrect(w,d,r,n=12): return rpoly([(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)],r,n)
def raster(P,x0,y0,e,nx,ny,k=2):
    """다각형들을 격자에 칠한다(0..1)"""
    from PIL import Image,ImageDraw
    m=Image.new('L',(nx*k,ny*k),0); d=ImageDraw.Draw(m); [d.polygon([((x-x0)/e*k,(y-y0)/e*k) for x,y in q],fill=255) for q in P if len(q)>2]; return np.asarray(m.resize((nx,ny),Image.BOX),'f4')/255
def soft(a,r):
    from PIL import Image,ImageFilter
    return np.asarray(Image.fromarray((np.clip(a,0,1)*65535).astype('uint16').astype('float32'),'F').resize(a.shape[::-1]).convert('F'),'f4')/65535 if r<=0 else _blur(a,r)
def _blur(a,r):
    k=int(r*2.5)+1; w=np.exp(-.5*(np.arange(-k,k+1)/r)**2); w/=w.sum(); f=lambda v:np.apply_along_axis(lambda q:np.convolve(np.pad(q,k,mode='edge'),w,'valid'),0,v); return f(f(a).T).T
def contour(Z,lv,x0,y0,e):
    """높이 격자에서 등고선 고리를 따 낸다(마칭 스퀘어)"""
    Z=np.pad(Z,1,constant_values=-1.); ny,nx=Z.shape; S={}; f=lambda a,b:(lv-a)/(b-a); B=Z>lv; c=B[:-1,:-1]*1+B[:-1,1:]*2+B[1:,1:]*4+B[1:,:-1]*8
    for j,i in zip(*np.where((c>0)&(c<15))):
        q=c[j,i]; a,b,d,h=Z[j,i],Z[j,i+1],Z[j+1,i+1],Z[j+1,i]; E={0:('h',j,i),1:('v',j,i+1),2:('h',j+1,i),3:('v',j,i)}
        for u,v in {1:[(3,0)],2:[(0,1)],3:[(3,1)],4:[(1,2)],5:[(3,0),(1,2)],6:[(0,2)],7:[(3,2)],8:[(2,3)],9:[(2,0)],10:[(0,1),(2,3)],11:[(2,1)],12:[(1,3)],13:[(1,0)],14:[(0,3)]}[int(q)]: S[E[u]]=E[v]
    def pt(k):
        t,j,i=k; return (x0+(i-1+(f(Z[j,i],Z[j,i+1]) if t=='h' else 0))*e,y0+(j-1+(f(Z[j,i],Z[j+1,i]) if t=='v' else 0))*e)
    L=[]
    while S:
        k0,k=S.popitem(); q=[pt(k0)]
        while k!=k0 and k in S: q.append(pt(k)); k=S.pop(k)
        if len(q)>7: L.append(q)
    return L
def relax(P,n=2):
    P=np.array(P)
    for _ in range(n): P=P*.5+(np.roll(P,1,0)+np.roll(P,-1,0))*.25
    return [tuple(p) for p in P]
def _in(p,L):
    c=False
    for (x0,y0),(x1,y1) in zip(L,L[1:]+L[:1]):
        if (y0>p[1])!=(y1>p[1]) and p[0]<(x1-x0)*(p[1]-y0)/(y1-y0)+x0: c=not c
    return c
def slab(b,loops,z0,z1,m,side=None):
    """구멍이 있을 수 있는 얇은 판. 장면 전체를 다시 계산하지 않도록 직접 만든다"""
    from mathutils.geometry import tessellate_polygon
    L=[l if (ar(l)>0)==(k==0) or len(loops)==1 and ar(l)>0 else l[::-1] for k,l in enumerate(loops)]; V=[p for l in L for p in l]; n=len(V); c=[(p[0]*(1-0),p[1],z) for z in(z0,z1) for p in V]; f=[]; o=0
    for l in L: k=len(l); f+=[(o+i,o+(i+1)%k,o+(i+1)%k+n,o+i+n) for i in range(k)]; o+=k
    if side: b.add(c,f,side); f=[]
    for t in tessellate_polygon([[Vector((*p,0)) for p in l] for l in L]):
        a,d,e=(V[i] for i in t); s=(d[0]-a[0])*(e[1]-a[1])-(e[0]-a[0])*(d[1]-a[1]); t=tuple(t) if s>0 else tuple(t)[::-1]; f.append(tuple(i+n for i in t))
    b.add(c,f,m)
ar=lambda L:sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(L,L[1:]+L[:1]))/2
# 나라 코드, 중심 경위도, 1도의 크기(m), 판 위의 자리, 남북으로 조금 늘임(비스듬히 보이므로). 실제 해안선이고, 배치와 크기는 연출
LANDS=[(('KOR','PRK'),(127.6,38.2),.132,(1.98,.62),1.12,.150),(('VNM',),(106.2,16.2),.057,(-.52,.92),1.12,.115),(('MYS',),(109.6,4.0),.057,(-.52,-.50),1.30,.080),(('PHL',),(122.0,12.2),.066,(.98,-.92),1.08,.090),(('IND',),(81.5,20.5),.046,(-1.90,.52),1.12,.115)]
def outlines():
    J={f['properties']['ADM0_A3']:f['geometry'] for f in json.load(open(ROOT+'/data/c50.json'))['features'] if f['properties']['ADM0_A3'] in {c for l in LANDS for c in l[0]}}; O=[]
    for cs,(lo,la),k,(u,v),st,_ in LANDS:
        Q=[]
        for c in cs:
            g=J[c]
            for P in([g['coordinates']] if g['type']=='Polygon' else g['coordinates']):
                q=[(u+(x-lo)*k*math.cos(math.radians(la)),v+(y-la)*k*st) for x,y in P[0][:-1]]
                if abs(ar(q))>4e-4 and max(abs(p[0]) for p in q)<DW/2-.12 and max(abs(p[1]) for p in q)<DD/2-.10: Q.append(q)
        O.append(Q)
    return O
GP,GA=Vector((.30,.30,0)),math.radians(29)                                                    # 수문의 자리와 물길 방향
QUAY=[('KOR',(1.66,.36),0.),('VNM',(-.08,.80),0.),('PHL',(1.52,-.70),0.),('IND',(-1.63,-.30),0.),('MYS',(-.46,-1.325),0.)]      # 칩 모양 부두(가운데). 마지막이 새 항구
PATH=[(-.46,-1.045),(-.853,-1.054),(-1.202,-1.035),(-1.247,-.554),(-1.217,-.302),(-.852,.15),(-.234,.255),(.30,.30),(.642,.366),(1.026,.516),(1.163,.647),(1.252,1.001),(.851,1.127),(.691,.893),(.631,.70),(.755,.054),(.689,-.295),(.432,-.70),(.164,-.997),(-.052,-1.064)]      # 배가 도는 길: 새 항구 → 열린 수문 → 한국 → 닫히는 수문 앞에서 돌아 → 새 항구
SHL=.86                                                                                       # 배 길이(m)
def seaway():
    """닫힌 스플라인을 길이로 다시 나눈다 → at(거리) = (자리, 방위)"""
    P=[np.array(p) for p in PATH]; n=len(P); o=[]
    for i in range(n):
        a,b,c,d=P[i-1],P[i],P[(i+1)%n],P[(i+2)%n]
        for s in range(40): t=s/40; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    o=np.array(o); o=np.stack([_circ(o[:,k],9) for k in(0,1)],1); d=np.linalg.norm(np.roll(o,-1,0)-o,axis=1); D=np.concatenate([[0],np.cumsum(d)]); L=D[-1]; X=np.append(o[:,0],o[0,0]); Y=np.append(o[:,1],o[0,1]); f=lambda s:(float(np.interp(s%L,D,X)),float(np.interp(s%L,D,Y)))
    near=lambda p:float(D[int(np.argmin(np.hypot(X-p[0],Y-p[1])))]); s0=near(PATH[0]); d0=f(s0); sm=lambda u:(lambda w:w*w*(3-2*w))(min(1.,max(0.,u)))
    def at(s):
        """떠날 때는 고물이, 들어올 때는 이물이 부두와 나란한 선을 지켜 부두를 긁지 않는다"""
        u=(s-s0)%L; go=u<L/2; u=u if go else u-L; k=1-sm((abs(u)-.75)/.75); e=.17+.33*k; q=.17-.15*k; P_=lambda v:(d0[0]-v,d0[1]) if (v<0)==go and k>0 else f(s0+v); a,b=(P_(u-e),f(s0+u+q)) if go else (f(s0+u-q),P_(u+e)); return f(s),math.atan2(b[1]-a[1],b[0]-a[0])
    return at,L,near
def _circ(v,r):
    k=r*3; w=np.exp(-.5*(np.arange(-k,k+1)/r)**2); w/=w.sum(); return np.convolve(np.concatenate([v[-k:],v,v[:k]]),w,'valid')
def seamat():
    """짙은 유리 바다: 해안 가까이 옅어지고, 얕은 잔물결과 수심선이 새겨져 있다"""
    m=mat('kiet_sea','#04121f',.05,0,coat=1.); N,p=nt(m); at=lambda k:N.n('ShaderNodeAttribute',{'attribute_name':k}).outputs[2]; v=N.n('ShaderNodeTexCoord').outputs['Object']; sh=at('shore'); w1=N.noise(N.n('ShaderNodeMapping',Vector=v,Rotation=(0,0,.5),Scale=(9,20,9)).outputs[0],1.,5,.55); w2=N.noise(v,42,3,.6)
    c=N.ramp(sh,[(0.,'#020912'),(.25,'#04182a'),(.62,'#0a3f58'),(1.,'#1f6c80')]); f=N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',N.math('MULTIPLY',sh,7.)),.5)); ln=N.math('MULTIPLY',N.math('LESS_THAN',f,.030),N.math('MULTIPLY',N.math('GREATER_THAN',sh,.10),.15)); xy=N.n('ShaderNodeSeparateXYZ',i0=v).outputs; gr=lambda q:N.math('LESS_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',N.math('ADD',N.math('DIVIDE',q,.42),.5)),.5)),.0030)
    c=N.mix(N.math('MULTIPLY',N.math('MAXIMUM',gr(xy[0]),gr(xy[1])),.42),c,hexc('#5f8794')); N.t.links.new(N.mix(ln,c,hexc('#8fb9c6')),p.inputs['Base Color'])
    b=N.n('ShaderNodeBump',Strength=.34,Distance=.012,Height=N.math('ADD',w1,N.math('MULTIPLY',w2,.10))); N.t.links.new(b.outputs[0],p.inputs['Normal']); N.t.links.new(b.outputs[0],p.inputs['Coat Normal']); N.t.links.new(N.math('ADD',.035,N.math('MULTIPLY',w2,.07)),p.inputs['Roughness']); return m
def seaboard(R,S):
    """바다판, 땅, 받침"""
    F=R.F; O=outlines(); e=.0125; x0,y0=-DW/2,-DD/2; nx,ny=int(DW/e)+1,int(DD/e)+1; A=[raster(Q,x0,y0,e,nx,ny,3) for Q in O]; al=np.maximum.reduce(A); sh=np.zeros_like(al)
    for r,w in((3,.34),(9,.36),(22,.30)): sh+=w*np.minimum(1,_blur(al,r)*2.1)
    k=2; gx=np.arange(0,nx,k); gy=np.arange(0,ny,k); rim=rrect(DW-.10,DD-.10,.30); m=seamat(); inn=raster([rim],x0,y0,e,nx,ny,1)>.5
    V=[(x0+i*e,y0+j*e,0.) for j in gy for i in gx]; a=len(gx); fs=[(j*a+i,j*a+i+1,(j+1)*a+i+1,(j+1)*a+i) for j in range(len(gy)-1) for i in range(a-1) if inn[gy[j],gx[i]] and inn[gy[j+1],gx[i+1]]]; me=bpy.data.meshes.new('kiet_sea'); me.from_pydata(V,[],fs); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(fs)); me.attributes.new('shore','FLOAT','POINT').data.foreach_set('value',sh[np.ix_(gy,gx)].ravel().astype('f4')); o=bpy.data.objects.new('kiet_sea',me); bpy.context.scene.collection.objects.link(o); o.matrix_world=F@S
    # 땅: 얇은 나무판을 한 켜씩 쌓은 지형
    rs=np.random.RandomState(4); th=.0135; n_=0; lb=MB()
    for (cs,_,_,_,_,hm),a_,Q in zip(LANDS,A,O):
        no=sum(_blur(rs.rand(ny,nx),s)*s*w for s,w in((5,.8),(11,1.),(24,1.1)))
        no=(no-no.mean())/no.std(); d=_blur(a_,3)*.3+_blur(a_,8)*.45+_blur(a_,17)*.55; d=np.clip((d-.42)/(d.max()-.42),0,1); H=np.where(a_>.5,.02+hm*d**.95*np.clip(.86+.36*no,.18,1.6),-.05)
        if 'KOR' in cs: gx_=(np.arange(nx)*e+x0-1.98)/.42; H=np.where(a_>.5,H*(.62+.55*np.clip(gx_+.35,0,1.2)),-.05)                    # 동쪽이 높은 산줄기
        base=[relax(q,1) for q in Q]
        for q in base: slab(lb,[q],0,.026,M['kiet_ply2'],M['kiet_plyedge'])
        for l in range(1,12):
            z=.026+th*(l-1); L=[relax(q,3) for q in contour(H,z+.004,x0,y0,e)]; L=[q for q in L if abs(ar(q))>9e-4]
            if not L: break
            out=[q for q in L if ar(q)>0]; hole=[q for q in L if ar(q)<0]
            if not out: out,hole=hole,[]
            for u_ in out:
                H_=[h for h in hole if _in(h[0],u_)]; slab(lb,[u_]+H_,z,z+th,M['kiet_ply' if l%2 else 'kiet_ply2'],M['kiet_plyedge']); n_+=1
    o=lb.obj('kiet_land',.0012,False); o.matrix_world=F@S; print('땅',n_,'판',len(o.data.polygons),'면',flush=True)
    # 테와 받침: 접어 올린 강판 상자. 아래는 안으로 들어가고 빛이 바닥을 스친다
    b=MB(); g=MB(); n=len(rim); r1=rrect(DW,DD,.35); r2=rrect(DW-.10,DD-.10,.30); q=len(r1); lp=[(r2,.0),(r2,.030),(r1,.030),(r1,-.10),(rrect(DW-.06,DD-.06,.33),-.115),(rrect(DW-.7,DD-.6,.3),-.115)]
    vs=[(x,y,z) for L,z in lp for x,y in L]; b.add(vs,[(c*q+i,(c+1)*q+i,(c+1)*q+(i+1)%q,c*q+(i+1)%q) for c in range(len(lp)-1) for i in range(q)],M['kiet_steelb']); g.add([(x,y,-.052-dz) for dz in(0,.006) for x,y in [(x*1.0008,y*1.0008) for x,y in r1]],[(i,q+i,q+(i+1)%q,(i+1)%q) for i in range(q)],M['kiet_led_edge'])
    put(R,b,'seabox',S,.003); put(R,g,'seaboxg',S,0,True,True)
    b=MB(); g=MB(); L0=rrect(DW-.72,DD-.62,.26,10); W=[S@Vector((x,y,-.115)) for x,y in L0]; q=len(W); b.add([tuple(w) for w in W]+[(w.x,w.y,.10) for w in W],[(i,q+i,q+(i+1)%q,(i+1)%q) for i in range(q)],M['kiet_dark'])
    P_=[(W[i].lerp(W[(i+1)%q],t)) for i in range(q) for t in np.arange(0,1,max(.02,.045/max((W[(i+1)%q]-W[i]).length,1e-6)))]; c0=sum(((w.x,w.y) for w in W),()); cx=sum(w.x for w in W)/q; cy=sum(w.y for w in W)/q
    acc=0.; last=None
    for i in range(len(P_)):
        w=P_[i]; w2=P_[(i+1)%len(P_)]; acc+=(w2-w).length
        if last is None or acc>.05: last=1; acc=0.; a=math.atan2(w2.y-w.y,w2.x-w.x); b.box((w.x,w.y,(w.z+.10)/2),(.018,.07,w.z-.12),M['kiet_blade'],a)
    b.add([(w.x*.985+cx*.015,w.y*.985+cy*.015,z) for z in(.02,.10) for w in W],[(i,(i+1)%q,q+(i+1)%q,q+i) for i in range(q)],M['kiet_rub']); g.add([(w.x*(1+k_)-cx*k_,w.y*(1+k_)-cy*k_,.098) for k_ in(.0,.012) for w in W],[(i,q+i,q+(i+1)%q,(i+1)%q) for i in range(q)],M['kiet_led_a']); put(R,b,'seabase',None,.002); put(R,g,'seabaseg',None,0,True,True)
def chippier(b,g,x,y,rot,m,lm,big=1.,wide=1.):
    """칩 모양 부두: 검은 몸체, 다리, 가운데 다이와 배선"""
    T=T4((x,y,0))@R4(rot,4,'Z')@Matrix.Diagonal((big*wide,big,big,1)); w,d,h=.20,.135,.050; q=MB(T); rbox(q,(0,0,h/2),(w*2,d*2,h),M['kiet_panel'],.012); rbox(q,(0,0,h+.004),(w*2-.03,d*2-.03,.008),M['kiet_dark'],.010)
    for i in range(13): [q.box((-w+.028+i*.0287,s*(d+.010),.018),(.013,.034,.012),M['kiet_brass']) for s in(-1,1)]
    for i in range(8): [q.box((s*(w+.010),-d+.030+i*.030,.018),(.034,.013,.012),M['kiet_brass']) for s in(-1,1)]
    rbox(q,(0,0,h+.012),(.150,.115,.010),M['kiet_satin'],.004); b.add(q.v,[],m); n0=len(b.v)-len(q.v); b.f+=[tuple(i+n0 for i in f) for f in q.f]; b.m+=[b.mi(q.mats[k]) for k in q.m]
    p=MB(T); z=h+.0085
    for i in range(6):
        t=(i-2.5)*.017
        for s in(-1,1): p.b(s*.078,s*(.105+.012*(i%3)),t-.0016,t+.0016,z,z+.0012,lm); p.b(s*(.105+.012*(i%3))-.0016,s*(.105+.012*(i%3))+.0016,min(t,t*3.2),max(t,t*3.2),z,z+.0012,lm); p.b(s*(.105+.012*(i%3)),s*.178,t*3.2-.0016,t*3.2+.0016,z,z+.0012,lm)
    for i in range(3):
        for j in range(2): p.b(-.066+i*.0455,-.066+i*.0455+.041,-.049+j*.0505,-.049+j*.0505+.0455,h+.0172,h+.0182,lm)
    for a,c,u,v in((-w+.006,w-.006,-d+.006,-d+.0095),(-w+.006,w-.006,d-.0095,d-.006),(-w+.006,-w+.0095,-d+.006,d-.006),(w-.0095,w-.006,-d+.006,d-.006)): p.b(a,c,u,v,h+.0005,h+.0022,lm)
    g.add(p.v,p.f,lm)
def sts(b,x,y,rot,s=1.,boom=1):
    """안벽 크레인: 다리 넷, 물 쪽(+y)으로 뻗은 붐"""
    T=T4((x,y,.05))@R4(rot,4,'Z')@Matrix.Scale(s,4); q=MB(T); o,k=M['kiet_orange'],M['kiet_gun']; H=.40
    for a in(-1,1):
        for v in(-.075,.045): q.b(a*.062-.007,a*.062+.007,v-.007,v+.007,.012,H,o); q.b(a*.062-.022,a*.062+.022,v-.010,v+.010,0,.014,k)
        q.b(a*.062-.005,a*.062+.005,-.075,.045,.135,.147,o); q.rod((a*.062,-.075,.147),(a*.062,.045,.30),.0045,o,8); q.b(a*.030-.006,a*.030+.006,-.21,.34,H,H+.018,o); q.rod((a*.030,-.012,H+.14),(a*.030,.30,H+.018),.0028,k,6); q.rod((a*.030,-.012,H+.14),(a*.030,-.20,H+.018),.0028,k,6); q.rod((a*.062,.045,H),(a*.030,-.012,H+.14),.006,o,8); q.rod((a*.062,-.075,H),(a*.030,-.012,H+.14),.005,o,8)
    for v in(-.075,.045): q.b(-.069,.069,v-.007,v+.007,H-.012,H+.002,o); q.b(-.062,.062,v-.004,v+.004,.135,.147,o)
    [q.b(-.034,.034,v-.003,v+.003,H+.004,H+.013,o) for v in np.arange(-.20,.34,.045)]; q.b(-.036,.036,-.19,-.10,H+.018,H+.062,M['kiet_white']); q.b(-.026,.026,.16,.20,H-.014,H+.002,k); [q.rod((dx,.18,H-.012),(dx,.18,H-.115),.0011,k,5) for dx in(-.018,.018)]; q.b(-.032,.032,.168,.192,H-.128,H-.115,M['kiet_brass'])
    n0=len(b.v); b.add(q.v,[],o); b.f+=[tuple(i+n0 for i in f) for f in q.f]; b.m+=[b.mi(q.mats[k_]) for k_ in q.m]
def boxship():
    """컨테이너선. 뱃머리 +x, 물에 잠기는 선이 z=0"""
    b=MB(); L=SHL/2; B_=.078; D=.082; xs=np.linspace(-L,L,64); zs=[-.02,-.006,.0,.012,.03,.05,.068,D]; n=len(zs)
    def hw(x,z): u=x/L; w=(z+.02)/(D+.02); bow=max(0,(u-(.50+.16*w))/(.50-.16*w)); st_=max(0,(-u-.86)/.14); return max(B_*(1-bow**(1.9+.9*w))*(1-.35*st_**2*(1-w)),.0012)
    sx=lambda x,z:x+.045*max(0,z/D)**1.6*max(0,(x/L-.55)/.45); sz=lambda x,z:z+(.030*max(0,(x/L-.72)/.28)**1.6 if z>.05 else 0)
    for s_ in(1,-1):
        V=[(sx(x,z),s_*hw(x,z),sz(x,z)) for x in xs for z in zs]
        for m_,sel in((M['kiet_shipred'],lambda j:zs[j]<.0),(M['kiet_white'],lambda j:-.001<zs[j]<.011),(M['kiet_shipblue'],lambda j:zs[j]>=.011)):
            f=[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(len(xs)-1) for j in range(n-1) if sel(j)]; b.add(V,f if s_<0 else [q[::-1] for q in f],m_)
    dk=[(sx(x,D),hw(x,D),sz(x,D)) for x in xs]; k=len(dk); b.add([(x,y,z-.007) for x,y,z in dk]+[(x,-y,z-.007) for x,y,z in dk],[(i,i+k,i+1+k,i+1) for i in range(k-1)],M['kiet_shipdeck']); tr=[(sx(-L,z),hw(-L,z),z) for z in zs]; b.add([p for p in tr]+[(x,-y,z) for x,y,z in tr],[(i,i+1,i+1+n,i+n) for i in range(n-1)],M['kiet_shipblue'])
    r=R_(9); C=['kiet_cn0','kiet_cn0','kiet_cn1','kiet_cn1','kiet_cn2','kiet_cn3','kiet_cn4','kiet_cn5']; cl,cw,ch=.0605,.0240,.0262; X=[-L*.985+.012]+[-.262+i*.0655 for i in range(9)]
    for i,x in enumerate(X):
        rows=6 if x<.20 else 4 if x<.27 else 4; tiers=[3,5,5,6,6,6,5,5,4,3][i]
        if i==0: x=-.418; tiers=3
        for a in range(rows):
            for t in range(max(1,tiers-(r.random()<.22 and a in(0,rows-1))-(r.random()<.12))):
                y=(a-(rows-1)/2)*(cw+.0012); z=D+.004+t*(ch+.0006); m_=M[r.choice(C)]; b.b(x,x+cl,y-cw/2,y+cw/2,z,z+ch,m_); [b.b(x+.004+q*.0068,x+.0066+q*.0068,s_*0+y+s_*(cw/2),y+s_*(cw/2+.0007),z+.002,z+ch-.002,m_) for q in range(8) for s_ in((-1,) if a==0 else (1,) if a==rows-1 else ())]
        b.b(x+cl+.0012,x+cl+.0034,-B_*.92,B_*.92,D,D+.004+min(3,tiers)*ch,M['kiet_gun'])
    x=-.338; b.b(x,x+.052,-.066,.066,D,D+.196,M['kiet_white']); b.b(x-.002,x+.056,-.082,.082,D+.196,D+.222,M['kiet_white']); b.b(x+.0565,x+.0575,-.078,.078,D+.203,D+.216,M['kiet_shipglass']); [b.b(x+.052,x+.0528,-.058+k*.0168,-.058+k*.0168+.010,D+.03+j*.024,D+.04+j*.024,M['kiet_shipglass']) for k in range(7) for j in range(1,7)]; [b.b(x+.006+k*.012,x+.013+k*.012,s_*.0662-.0004,s_*.0662+.0004,D+.03+j*.024,D+.04+j*.024,M['kiet_shipglass']) for k in range(4) for j in range(7) for s_ in(-1,1)]
    b.b(x+.010,x+.040,-.030,.030,D+.222,D+.234,M['kiet_white']); b.rod((x+.026,0,D+.234),(x+.026,0,D+.285),.0022,M['kiet_white'],8); b.b(x+.022,x+.030,-.022,.022,D+.262,D+.265,M['kiet_white']); b.b(-.352+.0,-.350+.0,-.02,.02,D,D+.01,M['kiet_white'])
    q=MB(); rbox(q,(-.366,0,D+.115),(.030,.050,.23),M['kiet_orange'],.008); q.b(-.381,-.351,-.0255,.0255,D+.205,D+.222,M['kiet_shipblue']); q.b(-.378,-.354,-.020,.020,D+.229,D+.234,M['kiet_rub']); n0=len(b.v); b.add(q.v,[],M['kiet_orange']); b.f+=[tuple(i+n0 for i in f) for f in q.f]; b.m+=[b.mi(q.mats[k_]) for k_ in q.m]
    b.rod((.418,0,D+.02),(.418,0,D+.10),.002,M['kiet_white'],8); return b.obj('kiet_ship',.0009,False)
def wakemesh():
    """배를 따라오는 잔물결: 뱃머리에서 벌어지는 물마루. 가장자리는 수면 아래로 잠긴다"""
    nx,ny=130,70; X=np.linspace(-.74,.52,nx); Y=np.linspace(-.25,.25,ny); V=[]
    for x in X:
        for y in Y:
            s=.50-x; a=abs(y); w=.0; bow=.070+.24*max(s,0); r_=(a-bow)/(.012+.022*max(s,0)); w+=math.exp(-r_*r_)*.0085*math.exp(-s*1.7); r2=(a-bow*.62-.01)/(.014+.02*max(s,0)); w+=math.exp(-r2*r2)*.0045*math.exp(-s*1.9); t=-.47-x
            if t>0: w+=.0042*math.exp(-(a/.07)**2)*math.exp(-t*2.2)*(1+.6*math.sin(t*38))
            V.append((x,y,w-.0016-.004*max(0,(abs(x+.11)-.49)/.12+max(0,abs(y)-.18)/.06)))
    me=bpy.data.meshes.new('kiet_wake'); me.from_pydata(V,[],[(i*ny+j,(i+1)*ny+j,(i+1)*ny+j+1,i*ny+j+1) for i in range(nx-1) for j in range(ny-1)]); me.materials.append(M['kiet_sea']); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); return me
def floodgate(R,S):
    """수직 수문: 강철 탑 둘 사이로 주황 문짝이 내려온다. 문짝을 돌려준다"""
    L=S@T4(GP)@R4(GA,4,'Z'); b=MB(); g=MB(); W,H=.27,.76; st,o,k=M['kiet_satin'],M['kiet_orange'],M['kiet_gun']            # 로컬 x=물길, y=문짝 방향
    for s in(-1,1):
        rbox(b,(0,s*(W+.055),.03),(.30,.15,.10),M['kiet_conc'],.03); rbox(b,(0,s*(W+.055),H/2+.05),(.105,.075,H-.06),st,.012); rbox(b,(0,s*(W+.055),H+.05),(.135,.105,.07),k,.012); b.b(-.022,.022,s*(W+.018)-.003,s*(W+.018)+.003,.05,H,k); [b.b(-.0535,.0535,s*(W+.055)-.0385,s*(W+.055)+.0385,z-.0012,z+.0012,k) for z in np.arange(.14,H,.085)]; g.b(-.030,.030,s*(W+.093)-.0005+(.0005 if s>0 else -.0005),s*(W+.093)+.0005,H+.045,H+.053,M['kiet_led_wa'])
        for i in range(9): b.cyl((-.0545,s*(W+.055)-.022,.14+i*.05),.0025,.004,k,8,axis=Vector((-1,0,0)))
    rbox(b,(0,0,H+.055),(.060,W*2+.06,.045),st,.008); [b.b(-.032,.032,y-.002,y+.002,H+.034,H+.076,k) for y in np.arange(-W+.03,W,.06)]
    for s in(-1,1): b.cyl((-.02,s*(W-.05),H+.095),.026,.04,k,24,axis=Vector((1,0,0))); b.b(-.03,.03,s*(W-.05)-.012,s*(W-.05)+.012,H+.076,H+.092,k)
    put(R,b,'gt',L,.0025); put(R,g,'gtg',L,0,False,True); d=MB(); h=.26; d.b(-.010,.010,-W+.004,W-.004,0,h,o)
    for i in range(5): d.b(.010,.024,-W+.004,W-.004,.012+i*.056,.020+i*.056,o); d.b(-.024,-.010,-W+.004,W-.004,.012+i*.056,.020+i*.056,o)
    for y in np.linspace(-W+.012,W-.012,8): d.b(.010,.022,y-.004,y+.004,0,h,o); d.b(-.022,-.010,y-.004,y+.004,0,h,o)
    d.b(-.013,.013,-W+.004,W-.004,-.012,.002,M['kiet_rub']); [d.b(-.0245,-.0235,-W+.03+i*.09,-W+.072+i*.09,.118,.128,M['kiet_white']) for i in range(6)]; lf=put(R,d,'leaf',L,.0015); cb=MB(); [cb.rod((-.02,s*(W-.05),0),(-.02,s*(W-.05),1.),.0028,k,8) for s in(-1,1)]; return lf,put(R,cb,'cable',L,0),H
MARKS=lambda k,L:[(0.,0.),(.35,0.),(5.9,k),(6.0,k+.03),(11.4,L),(12.,L)]                             # 부두를 떠나 한국(k)에 들르고 새 항구로 돌아온다
TAU=2*math.pi
def rose(b,x,y,q):
    """해도의 나침반: 황동과 강철을 상감한 여덟 갈래 별과 눈금 고리"""
    A,B_=M['kiet_route'],M['kiet_ply']; z=.0012; f=lambda a,r:(x+r*math.sin(a),y+r*math.cos(a),z)
    for i in range(8):
        a=i*TAU/8; l,w=(q*.80,q*.17) if i%2==0 else (q*.52,q*.14); h=TAU/16
        b.add([f(a,l),f(a-h,w),(x,y,z)],[(0,1,2)],A); b.add([f(a,l),(x,y,z),f(a+h,w)],[(0,1,2)],B_)
    for r0,r1 in((q*.86,q*.875),(q*.985,q)): n=96; b.add([f(TAU*i/n,r) for r in(r0,r1) for i in range(n)],[(i,(i+1)%n+0,(i+1)%n+n,i+n)[::-1] for i in range(n)],A)
    for i in range(72): a=i*TAU/72; d=.004 if i%6==0 else .0018; b.add([f(a-d/q,q*(.90 if i%6 else .875)),f(a+d/q,q*(.90 if i%6 else .875)),f(a+d/q,q*.985),f(a-d/q,q*.985)],[(3,2,1,0)],A)
def pilot(at,LN,s0,marks):
    """배의 시간표: 휘는 곳에서는 늦추고, 부두에서는 천천히 떠나고 멈춘다 → run(초) = 지나온 거리"""
    n=480; S_=np.linspace(0,LN,n+1); H=np.unwrap([at(s0+q)[1] for q in S_]); k=np.abs(np.gradient(H,S_)); w=np.exp(-.5*(np.arange(-14,15)/6.)**2); w/=w.sum(); k=np.convolve(np.pad(k,14,mode='wrap'),w,'valid'); E_=np.concatenate([[0],np.cumsum(1+.5*(k[1:]+k[:-1])/2)])*LN/n; TS=[(t,float(np.interp(q,S_,E_))) for t,q in marks]
    def run(x):
        for (a,p),(c,q) in zip(TS,TS[1:]):
            if x<=c: u=(x-a)/(c-a); e=.22; I_=lambda y:e*(lambda w:w**4*(w*w-3*w+2.5))(y/e) if y<e else y-e/2; f=I_(u) if u<.5 else (1-e)-I_(1-u); return float(np.interp(p+(q-p)*f/(1-e),E_,S_))
        return LN
    return run
def halo(R):
    """판 위에 매단 검은 강철 고리등: 아래 홈에만 따뜻한 빛"""
    L=T4((TC.x,TC.y,2.72))@Matrix((_rt,_vd,Vector((0,0,1)))).transposed().to_4x4(); w,d=4.1,1.75; o_,i_=rrect(w,d,.42),rrect(w-.09,d-.09,.375); P=[(o_,.0),(o_,.055),(i_,.055),(i_,.036),(i_,.008),(i_,.0)]
    n=len(P[0][0]); b=MB(); g=MB(); V=[(x,y,z) for q,z in P for x,y in q]; F_=lambda K:[(a*n+i,a*n+(i+1)%n,c*n+(i+1)%n,c*n+i) for a,c in K for i in range(n)]; b.add(V,F_([(0,1),(1,2),(2,3),(4,5),(5,0)]),M['kiet_gun']); g.add(V,F_([(3,4)]),M['kiet_halo'])
    for x in(-1.55,0,1.55):
        for y in(-1,1): b.cyl((x,y*(d/2-.022),.05),.0022,.80,M['kiet_gun'],6); b.cyl((x,y*(d/2-.022),.052),.008,.03,M['kiet_satin'],12)
    put(R,b,'halo',L,.002,False); put(R,g,'halog',L,0,False,True)
def seatrade(R):
    """동작(12초): 새 항구에 머물던 배가 열린 수문을 지나 한국으로 간다 → 다시 떠난 배 앞에서 수문이 천천히 닫힌다 → 배가 뱃머리를 돌려 다른 항구에 닿고, 그 항구의 칩 부두에만 불이 켜진다"""
    F=R.F; S=seaframe(); mat('kiet_route','#eab868',.45,emit=.30); mat('kiet_halo','#ffd6a0',.5,emit=1.7); seaboard(R,S); halo(R); b=MB(); g=MB(); ld=mat('kiet_chipoff','#56636f',.35,emit=.015); lm=mat('kiet_chipon','#ffb14a',.4,emit=4.2); gm=MB()
    for k,(x,y),a in QUAY: chippier(b,gm if k=='MYS' else g,x,y,a,M['kiet_panel'],lm if k=='MYS' else ld,1. if k in('MYS','KOR') else .72,1.5 if k=='MYS' else 1.)
    rbox(b,(-.46,-.845,.015),(.70,.155,.07),M['kiet_conc'],.02); [b.b(-.79+i*.058,-.79+i*.058+.004,-.9235,-.9205,.012,.046,M['kiet_rub']) for i in range(12)]; gm.b(-.79,-.13,-.9215,-.9185,.0502,.0522,lm); sts(b,-.64,-.832,math.pi,1.10); sts(b,-.36,-.832,math.pi,1.10); sts(b,1.68,.44,math.pi/2,1.05); r=R_(5)
    for (x,y,w,n) in((-.25,-.875,2,3),(1.70,.24,2,3)):                                              # 부두에 쌓인 상자
        for i in range(w):
            for j in range(n): [b.b(x+i*.066,x+i*.066+.0605,y+j*.026,y+j*.026+.024,.055+t*.0268,.055+t*.0268+.0262,M[r.choice(['kiet_cn0','kiet_cn1','kiet_cn2','kiet_cn4','kiet_cn5'])]) for t in range(r.randrange(1,4))]
    P=[(-.06,.70),(-.02,.62),(.045,.575)]                                                         # 방파제: 수문 뒤 탑에서 베트남 쪽 부두까지
    for (x,y),(u,v) in zip(P,P[1:]): a=math.atan2(v-y,u-x); rbox(b,((x+u)/2,(y+v)/2,.02),(math.hypot(u-x,v-y)+.05,.075,.075),M['kiet_conc'],.02) if abs(a)<.01 else b.box(((x+u)/2,(y+v)/2,.02),(math.hypot(u-x,v-y)+.05,.075,.075),M['kiet_conc'],a)
    at_,L_,nr_=seaway(); q_=int(L_/.075); kk=nr_((.98,1.08)); ii=MB()                                                                # 물판에 박은 황동 점선: 배가 도는 길
    for i in range(q_):
        (u,v),a=at_(i*L_/q_)
        if min(math.hypot(u-x,v-y) for x,y in(PATH[0],))>.50 and (abs((u-GP[0])*math.cos(GA)+(v-GP[1])*math.sin(GA))>.12 or abs((v-GP[1])*math.cos(GA)-(u-GP[0])*math.sin(GA))>.42): T=T4((u,v,.0012))@R4(a,4,'Z'); ii.add([T@Vector((x,y,0)) for x,y in((-.022,-.0042),(.022,-.0042),(.022,.0042),(-.022,.0042))],[(0,1,2,3)],M['kiet_route'])
    rose(ii,2.16,-1.02,.27); put(R,ii,'route',S,0)
    put(R,b,'port',S,.0015); put(R,g,'portg',S,0,False,True); put(R,gm,'portgm',S,0,False,True); lf,cb,H=floodgate(R,S); at,LN,near=seaway(); s0=near(PATH[0]); sg=near(tuple(GP)[:2]); sk=near((1.245,.97)); d=lambda a:(a-s0)%LN; print('뱃길',round(LN,2),'m, 수문',round(d(sg),2),'한국',round(d(sk),2))
    run_=pilot(at,LN,s0,MARKS(d(sk),LN))
    def ship_(x): (u,v),a=at(s0+run_(x)); return T4((u,v,.0))@R4(a,4,'Z')
    sp=boxship(); sp.data.transform(Matrix.Scale(1.15,4)); sp.matrix_world=F@S; move(sp,2,ship_); w=bpy.data.objects.new('kiet_wake',wakemesh()); bpy.context.scene.collection.objects.link(w); w.matrix_world=F@S; w.visible_shadow=False; move(w,2,lambda x:ship_(x)@Matrix.Diagonal((1,1,max(.001,min(1.,(run_(min(12,x+.05))-run_(max(0,x-.05)))/.1/.72)),1))@T4((0,0,-.0012)))
    # 수문: 닫힘(정지 화면) → 배가 떠나며 열린다 → 한국을 떠난 배 앞에서 닫힌다
    up=lambda x:lerpk(x,[(.4,(0.,)),(1.9,(1.,)),(5.4,(1.,)),(7.2,(0.,)),(12.,(0.,))])[0]; zl=lambda x:-.012+.455*up(x)
    move(lf,2,lambda x:T4((0,0,zl(x)))); move(cb,2,lambda x:T4((0,0,zl(x)+.26))@Matrix.Diagonal((1,1,max(.01,H+.095-zl(x)-.26),1)))
    q=[n for n in lm.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0].inputs['Emission Strength']; on=lambda x:lerpk(x,[(.6,(1.,)),(1.9,(0.,)),(10.4,(0.,)),(11.5,(1.,)),(12.,(1.,))])[0]; p_=S@Vector((-.46,-1.10,.62)); al=R.glow(p_.x,p_.y,p_.z,1.0,.35,1.,(1,.62,.26)); al.matrix_world=F@S@T4((-.46,-1.12,.60)); driver(R,2,lambda x:(setattr(q,'default_value',.10+4.6*on(x)),setattr(al.data,'energy',.02+3.2*on(x))))
    for k,(u,v),t,e,a,c in ((0,(-1.3,-1.2),(-.7,-.6),85,46,(1,.93,.84)),(1,(.6,-1.5),(.3,.1),95,46,(1,.95,.88)),(2,(2.0,-.8),(1.6,.5),85,46,(1,.94,.86)),(3,(-1.9,.2),(-1.9,.5),46,44,(1,.93,.84)),(4,(-.2,1.7),(.2,.5),60,50,(.72,.84,1))): w_=S@Vector((u,v,0)); h=S@Vector((*t,.05)); R.spot((w_.x,w_.y,3.38),tuple(h),e,a,c).data.shadow_soft_size=.09
def cargowall(R):
    """끝벽: 세 단으로 쌓인 컨테이너의 골판 옆면. 멈춰 있고 어둡다"""
    b=R.mb(); g=R.mb(); r=R_(14); W=14.3; y1=GY+.05; L=2.36; H=1.08; b.b(XW-.02,XW+.06,y1-W-.1,y1,.02,3.5,M['kiet_dark']); prev=None
    for t in range(3):
        for i in range(6):
            a=y1-i*(L+.03)-.015; c=a-L; z=.13+t*(H+.022); C=['kiet_w0','kiet_w0','kiet_w1','kiet_w0','kiet_w2','kiet_w1']; k=r.choice(C); k='kiet_w3' if (t,i) in((1,1),(0,4)) else k; m=M[k]; x=XW-.02; X_=x-.10
            b.b(X_,x,c,a,z,z+.075,m); b.b(X_,x,c,a,z+H-.065,z+H,m); [b.b(X_,x,q,q+.075,z,z+H,m) for q in(c,a-.075)]; [b.b(X_-.006,X_+.09,q,q+.10,w,w+.075,M['kiet_gun']) for q in(c-.002,a-.098) for w in(z-.002,z+H-.073)]
            p=.118; n=int((L-.15)/p); p=(L-.15)/n; P=[]
            for j in range(n): y=c+.075+j*p; P+=[(X_+.018,y),(X_+.018,y+p*.36),(X_+.052,y+p*.5),(X_+.052,y+p*.86)]
            P+=[(X_+.018,a-.075)]; q=len(P); b.add([(u,v,w) for w in(z+.07,z+H-.06) for u,v in P],[(j,q+j,q+j+1,j+1) for j in range(q-1)],m)
    b.b(XW-.62,XW,y1-W-.1,y1,.02,.10,M['kiet_dark']); b.b(XW-.62,XW+.06,y1-W-.18,y1-W-.10,.02,3.5,M['kiet_steelb']); b.b(XW-.62,XW+.06,y1,y1+.08,.02,3.5,M['kiet_steelb']); b.b(XW-.62,XW+.06,y1-W-.18,y1+.08,3.44,3.52,M['kiet_steelb']); g.b(XW-.60,XW-.585,y1-W,y1,3.425,3.44,M['kiet_led_edge']); R.out(b,'kiet_cw',.004); R.out(g,'kiet_cwg',0,glow=True)
    for y in np.arange(y1-W+1.2,y1,2.38): R.spot((XW-.72,y,3.40),(XW-.10,y,.9),30,86,(1,.86,.68)).data.shadow_soft_size=.10
    for y in(12.,8.4,4.8,1.6): wash(R,(XW-3.4,y,3.36),(XW,y,1.5),2.2,.3,88,(.84,.90,1))
def room3(R):
    b=R.mb(); g=R.mb(); m=mat('kiet_led_edge','#ffb45e',.5,emit=1.5); metal('kiet_shipblue','#14365e',.30,.14,14,coat=.4,metal_=.1); metal('kiet_shipred','#7c2d1c',.42,.1,14,metal_=.1); mat('kiet_shipdeck','#6d3a2a',.6); mat('kiet_shipglass','#0a1016',.08,coat=1); pbr('kiet_conc','brushed_concrete',.5,rough=.8,bump=.5,sat=.1,val=1.0)
    for i,(c,v) in enumerate((('#1c4b86',.40),('#d2620f',.42),('#8f9aa3',.42),('#e6e3da',.45),('#2f3b46',.42),('#8a3a22',.44))): metal(f'kiet_cn{i}',c,v,.16,30,metal_=.15)
    for i,(c,v) in enumerate((('#2b3138',.46),('#1c3049',.46),('#4a525a',.44),('#9a4512',.46))): metal(f'kiet_w{i}',c,v,.22,3.2,coat=.15,metal_=.25)
    pbr('kiet_ply','oak_veneer_01',.55,rough=.62,bump=.35,val=1.15,sat=.62,tint='#f1e2c8'); pbr('kiet_ply2','oak_veneer_01',.5,rough=.62,bump=.35,val=.92,sat=.68,tint='#e3cba6',rot=1.2); mat('kiet_plyedge','#5a3a22',.8)
    cargowall(R); seatrade(R)
    # --- 왼쪽: 실물 강판 코일 + 소재 벽 + 라운지
    coil(R,36.0,17.3,.62); coil(R,38.1,17.6,.52); wall_materials(R,b,g); lounge(R,44.2,17.0,3,'sofa_02','modern_arm_chair_01','modern_coffee_table_01'); plant(R,47.6,18.4,s=1.25,rot=2)
    for x,y in((44.5,6.0),(43,8.6),(37.5,4.0)): R.glow(x,y,3.12,2.4,1.6,26,(1,.88,.72))
    R.out(b,'kiet_r3',.004); R.out(g,'kiet_r3g',0,glow=True)
def coil(R,x,y,q):
    """실물 크기 강판 코일"""
    L=T4((x,y,q+.12))@R4(.12,4,'Z')@R4(math.pi/2,4,'X'); b=MB(); b.lathe((0,0,-.5),[(q,0),(q,1.0)],M['kiet_steelb'],96); b.lathe((0,0,-.5),[(.26,0),(.26,1.0)],M['kiet_gun'],64); P=[]
    for i,rr in enumerate(np.arange(.26,q,.011)): d=.006*math.sin(i*1.9)+.004*math.sin(i*.7); P+=[(rr,-.5+d),(rr+.0095,-.5+d),(rr+.0098,-.488)]
    b.lathe((0,0,0),P,M['kiet_t_steel'],80); b.lathe((0,0,0),[(a,-c) for a,c in P],M['kiet_t_steel'],80); [b.lathe((0,0,z),[(q+.001,0),(q+.004,0),(q+.004,.032),(q+.001,.032)],M['kiet_blue'],80) for z in(-.28,.0,.26)]; put(R,b,'coil',L,0); c=MB(); [rbox(c,(x+s_*q*.62,y,.09),(.18,1.2,.16),M['kiet_dark'],.03) for s_ in(-1,1)]; put(R,c,'cradle',None,.006); R.spot((x-1.2,y-1.6,3.4),(x,y,.7),46,46,(1,.85,.65))
def wall_materials(R,b,g):
    """소재 벽: 강판·알루미늄·구리·탄소 표본 패널"""
    r=R_(8); b.b(34.2,47.8,YW-.09,YW-.02,.3,3.0,M['kiet_panel'])
    for i in range(22):
        for j in range(4): x=34.35+i*.61; z=.42+j*.63; m_=r.choice(['kiet_steelb','kiet_alu','kiet_gun','kiet_inox','kiet_t_brass','kiet_dark','kiet_satin','kiet_t_copper','kiet_gun','kiet_steelb','kiet_foil']); d=r.uniform(.02,.12); b.b(x,x+.55,YW-.10-d,YW-.09,z,z+.57,M[m_])
    g.b(34.2,47.8,YW-.12,YW-.10,3.0,3.02,M['kiet_led_wa']); [R.spot((x,YW-1.7,3.45),(x,YW,1.5),70,26,(1,.9,.76)) for x in(36,39,42,45)]
# ------------------------------------------------------------------ 공통 마감
def dress(R):
    b=R.mb(); g=R.mb(); xs=[-1.5]+R.PX+[R.END]
    for i,(c,mt) in enumerate(((0,'kiet_led_w'),(1,'kiet_led_wa'),(2,'kiet_led_wa'))):
        x0,x1=xs[i]+.2,xs[i+1]-.2
        if i==2: x1=XW-1.1
        b.b(x0,x1,11.55,14.45,.02,.0235,M['kiet_walk'])
        for y in(11.5,14.5): b.b(x0,x1,y-.035,y+.035,.02,.0265,M['kiet_steelb']); g.b(x0,x1,y-.011,y+.011,.0265,.0285,M[mt])
        for x in np.arange(x0+.5,x1-.3,1.35):        # 동선 위 빛 갈비뼈
            for u,v,w,h in((x-.05,x+.05,11.45,14.55),): b.b(u,v,w,h,3.02,3.16,M['kiet_dark'])
            g.b(x-.018,x+.018,11.5,14.5,3.012,3.02,M[mt])
        for x in np.arange(x0+2,x1-1,3.4): R.glow(x,13,3.0,2.6,.3,26,(.86,.93,1) if i==0 else (1,.86,.68))
    # 천장: 강철 날개 루버(무대·클린룸 자리는 비움)
    for x0,x1,y0,y1 in((.12,16.9,14.66,19.55),(17.1,32.9,14.66,19.55),(33.1,49.3,14.66,19.55),(33.1,XW-.8,.25,11.35),(17.1,23.5,.25,8.1)): b.b(x0,x1,y0,y1,3.275,3.285,M['kiet_ceil'])
    q=[(CX+RD*math.cos(a),CY+RD*math.sin(a)) for a in np.linspace(math.pi*.5,math.pi*1.5,40)]; yt,yb=CY+RD,CY-RD; b.prism([(.12,min(yt,11.35)),*[(u,min(max(v,.25),11.35)) for u,v in q],(.12,.25)],3.275,3.285,M['kiet_ceil']); q=[(CX+RD*math.cos(a),CY+RD*math.sin(a)) for a in np.linspace(-math.pi*.5,math.pi*.5,40)]; b.prism([(16.9,.25),*[(u,min(max(v,.25),11.35)) for u,v in q],(16.9,11.35)],3.275,3.285,M['kiet_ceil'])
    for x,y,w,h in((3,17,5,3),(11,17,7,3),(21,17,6,3),(29,17,6,3),(37,17,6,3),(45,17,6,3),(37,5,6,7),(43,5,6,7),(20,4,5,6),(1.6,6,2.4,8),(15,6,3,8)): o=R.light(x,y,2.4,w,h,w*h*5.5,(.95,.97,1)); o.matrix_world=o.matrix_world@R4(math.pi,4,'X')      # 낮: 천장 간접광
    for x in np.arange(.4,49.2,.30):
        for y0,y1 in((.3,11.35),(14.7,19.4)):
            if y1<12:
                if 16.7<x<17.3 or 32.7<x<33.3 or x>XW-.9: continue
                if x<17: d=RD**2-(x-CX)**2; seg=[(y0,y1)] if d<=0 else [(y0,CY-math.sqrt(d)),(CY+math.sqrt(d),y1)]
                elif x<33: seg=[(y0,8.0)] if x<23.4 else []
                else: seg=[(y0,y1)]
            else: seg=[(y0,y1)]
            for u,v in seg:
                if v-u>.25: b.b(x-.011,x+.011,u,v,3.15,3.27,M['kiet_blade'])
    for x in R.PX: [g.b(x-.012,x+.012,y-.006,y+.006,.03,2.66,M['kiet_led_w']) for y in(DOOR[0]+.058,DOOR[1]-.058)]; g.b(x-.012,x+.012,DOOR[0]+.05,DOOR[1]-.05,2.66,2.672,M['kiet_led_w'])
    for x0,x1 in zip(xs[1:],xs[2:]) if 0 else ((.4,16.6),(17.4,32.6),(33.4,49)):      # 낮의 일반 조명
        for x in np.arange(x0+2,x1,4): R.light(x,8.5,3.1,2.4,.5,420,(.95,.97,1)); R.light(x,2.6,3.1,2.4,.4,280,(.95,.97,1)); R.light(x,17,3.1,2.4,.4,170,(.95,.97,1)); R.light(x,13,2.98,2.4,.4,110,(.95,.97,1))
    R.out(b,'kiet_dr',.003); R.out(g,'kiet_drg',0,glow=True)
LABS=[('ax',(2.2,12.95,1.62),(9.2,7.1,1.5),21),('strategic',(18.9,12.9,1.6),(27.6,6.4,1.45),19),('chain',(34.9,12.9,1.68),(43.0,7.0,1.5),19)]
def build(R):
    FR[0]=R.F; mats(); metal('kiet_steelb','#9aa1a8',.32,.14,6); metal('kiet_plate','#5b636b',.26,.16,2.2); metal('kiet_blue','#0f4fd0',.3,.1,5,coat=.6,metal_=0)
    shell(R,fl=('kiet_floor','kiet_floor','kiet_floor'),ceil=('open','open','open'),wall='kiet_wall',door='kiet_steelb')
    [f(R) for f in((room1,room2,room3,dress) if not ONLY else ONLY)]
