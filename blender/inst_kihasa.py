"""한국보건사회연구원(KIHASA) 3층: 생애를 감싸는 곡선. 사회보장(생애주기 리본) · 사회서비스(스마트 돌봄 주거) · 인구정책(인구 구조 조각).
배치와 사물은 창작. 인구 조각의 반지름만 실제 자료(장래인구추계 중위가정, data/tex/kihasa_popdata.png)"""
from real import *
import re
TAU=2*math.pi; SUNE=(330,175,190); rad=math.radians
ss=lambda t:(lambda q:q*q*(3-2*q))(min(max(t,0),1))
C1=(9.2,6.2); C2=(27.3,5.9); C3=(44.6,6.1); ZC=3.08          # 방별 중심, 평천장 높이
STOPS=['#f0506a','#ff6f66','#ff8e70','#ffab84','#ffc694','#efdca0','#b9d49c','#7fbfa0','#9fc3d2','#f3a3ae']      # 탄생 → 노년
def grad(u):
    u=min(max(u,0),1)*(len(STOPS)-1); i=min(int(u),len(STOPS)-2); f=u-i; a,b=[[int(c[q:q+2],16) for q in(1,3,5)] for c in(STOPS[i],STOPS[i+1])]; return '#%02x%02x%02x'%tuple(int(p+(q-p)*f) for p,q in zip(a,b))
# ---------- 동작 공용: 카메라가 있는 방만 움직인다(문 너머로 보이는 다른 방은 첫 장 자세로 멈춰 있다) ----------
ACT={0:12,1:10,2:12}; OFFM=Matrix.Scale(1e-4,4); FR=[None]; T4=Matrix.Translation; R4=Matrix.Rotation          # 동작 한 바퀴(초)
def cam_in(i):
    c=bpy.context.scene.camera
    if c is None or FR[0] is None: return True
    x=(FR[0].inverted()@c.location).x; return (0 if x<18 else 1 if x<36 else 2)==i
def move(o,i,fn): I.anim(o,'fn',lambda t:fn(I.lt(t,ACT[i]) if cam_in(i) else 0.)); return o
def ramp(x,a,b): return I.smooth((x-a)/(b-a))
def lerpk(x,K):
    """K=[(초, (값..)), ...] 를 부드럽게 잇는다. 마지막 자세는 처음과 같아야 한다"""
    if x<=K[0][0]: return K[0][1]
    for (a,p),(b,q) in zip(K,K[1:]):
        if x<=b: u=ramp(x,a,b); return tuple(i+(j-i)*u for i,j in zip(p,q))
    return K[-1][1]
def seen(N,g=.3):
    """카메라가 바로 볼 때 1, 바닥에 비친 상은 g, 벽·천장을 비추는 빛은 0: 켜지고 꺼져도 방 전체의 밝기는 그대로다"""
    l=N.n('ShaderNodeLightPath'); return N.math('MINIMUM',N.math('ADD',l.outputs['Is Camera Ray'],N.math('MULTIPLY',l.outputs['Is Glossy Ray'],g)),1)
def boost(m,base):
    """발광 세기 = base + 값 노드 × seen → 값 소켓"""
    N,p=nt(m); v=N.n('ShaderNodeValue'); v.outputs[0].default_value=0.; N.t.links.new(N.math('ADD',base,N.math('MULTIPLY',v.outputs[0],seen(N))),p.inputs['Emission Strength']); return v.outputs[0]
def nofloor(m,far=1.3):
    """가까운 면끼리는 서로 비치되, 멀리 바닥에는 비치지 않게 한다(바닥의 흐린 상까지 움직이면 다시 그릴 넓이가 커진다)"""
    T=m.node_tree; N=NT(T); o=[n for n in T.nodes if n.type=='OUTPUT_MATERIAL'][0]; s=o.inputs[0].links[0].from_socket; l=N.n('ShaderNodeLightPath'); f=N.math('MULTIPLY',l.outputs['Is Glossy Ray'],N.math('GREATER_THAN',l.outputs['Ray Length'],far)); x=N.n('ShaderNodeMixShader',i0=f,i1=s,i2=N.n('ShaderNodeBsdfTransparent').outputs[0]); T.links.new(x.outputs[0],o.inputs[0])
def driver(R,i,fn):
    """재질 값을 시각에 맞춰 넣는 보이지 않는 작은 물체"""
    b=MB(); b.b(-.01,.01,-.01,.01,-1.3,-1.29,M['r_blk']); o=b.obj('kh_drv'); o.matrix_world=R.F
    def f(t): fn(t); return Matrix.Identity(4)
    return move(o,i,f)
# ---------- 재질 ----------
def acryl(name,col,e=.5,clear=.4,rough=.12,edge=None):
    """빛을 머금은 반투명 아크릴: 투과 + 광택 + 약한 발광"""
    m=mat(name,col,rough,coat=.6); N,p=nt(m); p.inputs['Emission Color'].default_value=hexc(edge or col); p.inputs['Emission Strength'].default_value=e
    o=[n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL'][0]; c=[.5+.5*q for q in hexc(col)[:3]]+[1]
    x=N.n('ShaderNodeMixShader',i0=clear,i1=p.outputs[0],i2=N.n('ShaderNodeBsdfTransparent',Color=tuple(c)).outputs[0]); N.t.links.new(x.outputs[0],o.inputs[0]); return m
def plaster(name,col,rough=.82,bump=.12):
    """손으로 문지른 고운 회벽: 옅은 얼룩 + 미세 요철"""
    m=mat(name,col,rough); N,p=nt(m); v=N.n('ShaderNodeTexCoord').outputs['Object']; c=hexc(col); f=N.noise(v,1.1,6,.6); k=N.mix(N.math('MULTIPLY',f,1),tuple(q*.86 for q in c[:3])+(1,),tuple(min(q*1.1,.9) for q in c[:3])+(1,)); N.t.links.new(k,p.inputs['Base Color'])
    b=N.n('ShaderNodeBump',Strength=bump,Distance=.004,Height=N.noise(v,26,5,.65)); N.t.links.new(b.outputs[0],p.inputs['Normal']); return m
def fabric(name,col):
    """부클레 직물: 고리 실의 잔 굴곡 + 보풀 광택"""
    m=mat(name,col,.95); N,p=nt(m); v=N.n('ShaderNodeTexCoord').outputs['Object']; c=hexc(col); w=N.n('ShaderNodeTexVoronoi',Vector=v,Scale=95).outputs[0]; f=N.noise(v,60,3,.6); k=N.mix(w,tuple(min(q*1.12,.92) for q in c[:3])+(1,),tuple(q*.62 for q in c[:3])+(1,)); N.t.links.new(k,p.inputs['Base Color'])
    b=N.n('ShaderNodeBump',Strength=.75,Distance=.006,Height=N.math('SUBTRACT',f,N.math('MULTIPLY',w,1.4))); N.t.links.new(b.outputs[0],p.inputs['Normal']); p.inputs['Sheen Weight'].default_value=.35; p.inputs['Sheen Roughness'].default_value=.4; return m
def zgrad(name,stops,z0,z1,e,clear=0,rough=.15):
    """높이에 따라 색이 변하는 발광 아크릴(층 로컬 z)"""
    m=mat(name,'#ffffff',rough,coat=.6); N,p=nt(m); z=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']).outputs[2]
    c=N.ramp(N.math('DIVIDE',N.math('SUBTRACT',z,z0),z1-z0),[(i/(len(stops)-1),q) for i,q in enumerate(stops)]); N.t.links.new(c,p.inputs['Base Color']); N.t.links.new(c,p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=e
    if clear:
        o=[n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL'][0]; tr=N.n('ShaderNodeBsdfTransparent',Color=(.96,.9,.88,1)); x=N.n('ShaderNodeMixShader',i0=clear,i1=p.outputs[0],i2=tr.outputs[0]); N.t.links.new(x.outputs[0],o.inputs[0])
    return m
def kmats():
    for k,c in(('kh_plas','#efe7da'),('kh_ceil','#f4f1ea'),('kh_pink','#edccbf'),('kh_sage','#a9bd9b'),('kh_rose','#c9847a')): plaster(k,c)
    plaster('kh_floor','#ddd3c6',.3,.03); pbr('kh_terr','terrazzo_tiles',2.2,tint='#f8f3ee',rough=.45,bump=.04,val=2.7,sat=.22); pbr('kh_deck','laminate_floor_02',2.2,rough=.7,val=1.9,sat=.62)
    pbr('kh_in1','terrazzo_tiles',1.4,tint='#eec0b0',rough=.45,bump=.03,val=2.9,sat=.05,rot=.6); pbr('kh_in2','terrazzo_tiles',1.4,tint='#b4c5a8',rough=.45,bump=.03,val=3.0,sat=.12,rot=1.1)
    pbr('kh_oak','white_oak_veneer',1.6,rough=.7,bump=.5,val=2.1,sat=.85); pbr('kh_oakx','white_oak_veneer',1.6,rough=.7,bump=.5,val=2.1,sat=.85,rot=1.5708); pbr('kh_marb','marble_01',1.8,rough=.3,bump=.05,val=1.8,sat=.35)
    pbr('kh_linen','rough_linen',.5,tint='#fff3e4',bump=1.4,val=1.7,sat=0); pbr('kh_duvet','rough_linen',.55,tint='#f0b09c',bump=1.6,val=1.8,sat=0); fabric('kh_boucle','#ece3d4'); fabric('kh_boucs','#9fb491'); fabric('kh_boucp','#e3a08d'); fabric('kh_rug','#e6cfc0')
    mat('kh_brass','#dcb88a',.24,1); mat('kh_chr','#d9dadb',.12,1); mat('kh_wht','#f4f1ec',.22,coat=.7); mat('kh_sagel','#8fa988',.25,coat=.6); mat('kh_visor','#0c0a10',.06,coat=1); mat('kh_rub','#3a3432',.7); mat('kh_pool','#241318',.03,coat=1); mat('kh_pearl','#fff3ea',.12,coat=1)
    mat('kh_led','#ffdcb4',.5,emit=2.6); mat('kh_ledp','#ff9c84',.5,emit=1.9); mat('kh_leds','#a9e3a4',.5,emit=1.7); mat('kh_eye','#bff5ea',.4,emit=4); mat('kh_core','#ffdcb0',.5,emit=3.0)
    mat('kh_night','#141a35',.35); mat('kh_star','#fff0dc',.5,emit=5)
    for g,cs,e in(('day',('#cfe2f5','#f7f6f4','#fff0e0'),.95),('dawn',('#f7c9b8','#ffe3d0','#cfd8ee'),.9),('dusk',('#8f7fb8','#f19a86','#ffc79c'),.55)):       # 천창 막: 시간대별로 더해지는 빛
        m=bpy.data.materials.new('kh_sky_'+g); M['kh_sky_'+g]=m; m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); v=N.n('ShaderNodeTexCoord').outputs['Object']; c=N.ramp(N.noise(v,.22,3,.5),[(.32,cs[0]),(.5,cs[1]),(.68,cs[2])]); N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeAddShader',i0=N.n('ShaderNodeEmission',Color=c,Strength=e).outputs[0],i1=N.n('ShaderNodeBsdfTransparent').outputs[0]).outputs[0])
    ribmat('kh_rib'); ribmat('kh_rib1',True)
    # 하루 주기 조명 원반
    m=mat('kh_moon','#ffffff',.5); N,p=nt(m); u=N.n('ShaderNodeUVMap').outputs[0]; q=N.n('ShaderNodeSeparateXYZ',i0=u); c=N.ramp(q.outputs[0],[(0,'#ffe9bf'),(.45,'#ffc07e'),(.8,'#ff8265'),(1,'#ea5f6c')]); N.t.links.new(c,p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=.5
def ribmat(name,run=False):
    """생애 리본: 길이 방향 색 변화 + 가장자리 도광. run=True 면 빛 한 덩어리가 지나간다(값 노드 POS=자리, AMP=세기)"""
    m=mat(name,'#ffffff',.3,coat=.5); N,p=nt(m); u=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); c=N.ramp(u.outputs[0],[(i/(len(STOPS)-1),q) for i,q in enumerate(STOPS)]); e=N.math('ABSOLUTE',N.math('SUBTRACT',N.math('MULTIPLY',u.outputs[1],2),1))
    N.t.links.new(c,p.inputs['Emission Color']); w=N.math('MULTIPLY',N.math('SUBTRACT',.255,u.outputs[0]),14); w=N.math('MINIMUM',N.math('MAXIMUM',w,0),1)      # 바닥 구간은 가장자리만 빛나는 젖빛 유리
    N.t.links.new(N.mix(w,c,hexc('#f0e2d6')),p.inputs['Base Color']); q=N.math('ADD',.44,N.math('MULTIPLY',N.math('POWER',e,4),.62))
    if not run: q=N.math('ADD',q,N.math('MULTIPLY',N.math('POWER',N.math('FRACT',N.math('SUBTRACT',N.math('MULTIPLY',u.outputs[0],3),1.1)),7),.75))
    q=N.math('MULTIPLY',q,N.math('SUBTRACT',1,N.math('MULTIPLY',w,N.math('SUBTRACT',.82,N.math('MULTIPLY',N.math('POWER',e,6),.8)))))
    if run:
        P_,A_=N.n('ShaderNodeValue'),N.n('ShaderNodeValue'); P_.name,A_.name='POS','AMP'; A_.outputs[0].default_value=0.; d=N.math('DIVIDE',N.math('SUBTRACT',u.outputs[0],P_.outputs[0]),.03); q=N.math('ADD',q,N.math('MULTIPLY',N.math('MULTIPLY',N.math('EXPONENT',N.math('MULTIPLY',N.math('MULTIPLY',d,d),-1)),N.math('MULTIPLY',A_.outputs[0],seen(N))),N.math('SUBTRACT',1,N.math('MULTIPLY',w,.6))))
    N.t.links.new(q,p.inputs['Emission Strength']); return m
# ---------- 형상 도구 ----------
def mesh(F,name,v,f,uv=None,mi=None,mats=(),smooth=True,glow=False,sharp=38):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(q) for q in v],[],f)
    if uv: me.uv_layers.new(name='UVMap').data.foreach_set('uv',[c for q in uv for c in q])
    for m in mats: me.materials.append(M[m])
    if mi: me.polygons.foreach_set('material_index',mi)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(f)); me.set_sharp_from_angle(angle=rad(sharp))
    me.update(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.matrix_world=F
    if glow: o['lg']='glow'
    return o
def grid(F,name,G,m,uv=False,closev=False,flip=False,**k):
    """G[i][j] 점 격자 → 곡면"""
    n,q=len(G),len(G[0]); v=[p for r in G for p in r]; f=[]; U=[]
    for i in range(n-1):
        for j in range(q if closev else q-1):
            a,b,c,d=i*q+j,(i+1)*q+j,(i+1)*q+(j+1)%q,i*q+(j+1)%q; f.append((a,b,c,d) if not flip else (a,d,c,b)); w=[(i/(n-1),j/(q-1)),((i+1)/(n-1),j/(q-1)),((i+1)/(n-1),(j+1)/(q-1)),(i/(n-1),(j+1)/(q-1))]; U+=w if not flip else [w[0],w[3],w[2],w[1]]
    return mesh(F,name,v,f,U if uv else None,None,[m],glow=k.get('glow',False),sharp=k.get('sharp',60))
def ribbon(F,name,P,Nr,W,u,th=.035,lip=.016,glowm='kh_rib',metal='kh_brass'):
    """띠: 앞면 발광판 + 금속 몸체. P 중심선, Nr 앞면 법선, W 폭, u 색 위치"""
    n=len(P); P=[Vector(p) for p in P]; A=[];B=[]; UV=[]; fg=[]; fb=[]
    for i in range(n):
        T=(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized(); w=T.cross(Vector(Nr[i])).normalized(); e=w.cross(T).normalized(); w2=W[i]/2
        A+=[tuple(P[i]+w*(-w2+lip+(W[i]-2*lip)*j/6)+e*(th/2-.005)) for j in range(7)]; B+=[tuple(P[i]+w*a+e*b) for a,b in((-w2+lip,th/2-.006),(-w2+lip,th/2),(-w2,th/2),(-w2,-th/2),(w2,-th/2),(w2,th/2),(w2-lip,th/2),(w2-lip,th/2-.006))]
    for i in range(n-1):
        for j in range(6): fg.append((i*7+j,i*7+7+j,i*7+8+j,i*7+1+j)); UV+=[(u[i],j/6),(u[i+1],j/6),(u[i+1],(j+1)/6),(u[i],(j+1)/6)]
        for j in range(7): fb.append((i*8+j,i*8+j+1,i*8+9+j,i*8+8+j))
    mesh(F,name+'_g',A,fg,UV,None,[glowm],glow=True); return mesh(F,name+'_m',B,fb,None,None,[metal],sharp=30)
def tube(F,name,P,r,m,glow=False,n=10,closed=False):
    P=[Vector(p) for p in P]; G=[]; L=len(P); a0=None
    for i,p in enumerate(P):
        d=((P[(i+1)%L]-P[i-1]) if closed else (P[min(i+1,L-1)]-P[max(i-1,0)])).normalized(); a=a0-d*a0.dot(d) if a0 else d.cross(Vector((0,0,1)) if abs(d.z)<.95 else Vector((1,0,0))); a.normalize(); a0=a; e=d.cross(a); G.append([tuple(p+(a*math.cos(q*TAU/n)+e*math.sin(q*TAU/n))*r) for q in range(n)])
    if closed: G.append(G[0])
    return grid(F,name,G,m,closev=True,glow=glow)
def smoothp(P,n=60):
    """Catmull-Rom 곡선"""
    P=[Vector(p) for p in P]; o=[]; L=len(P)-1
    for k in range(n+1):
        t=k/n*L; i=min(int(t),L-1); t-=i; a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,L)]; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o
def ceil_oval(R,x0,x1,y0,y1,z,cx,cy,rx,ry,top=3.54,rings=1,sky=True,m='kh_ceil',ledm='kh_ledp',e=300,step=.42,fins=110,finl=2.1,finm='kh_oakx'):
    """타원 천창이 뚫린 곡면 천장: 둥근 입술 → 안쪽 계단 고리(간접광) → 하늘빛 막"""
    F=R.F; A=sorted(set([i*TAU/144 for i in range(144)]+[math.atan2(y-cy,x-cx)%TAU for x in(x0,x1) for y in(y0,y1)])); out=[]
    for a in A:
        c,s=math.cos(a),math.sin(a); t=min([(x1-cx)/c if c>1e-9 else 1e9,(x0-cx)/c if c<-1e-9 else 1e9,(y1-cy)/s if s>1e-9 else 1e9,(y0-cy)/s if s<-1e-9 else 1e9]); out.append((cx+c*t,cy+s*t))
    L=.13; ell=lambda d,zz:[(cx+(rx+d)*math.cos(a),cy+(ry+d)*math.sin(a),zz) for a in A]
    G=[[(*p,z) for p in out],ell(L,z)]+[ell(L*(1-math.sin(q)),z+L*(1-math.cos(q))) for q in np.linspace(.15,1.5708,8)]+[ell(0,z+L+.03)]
    grid(F,'kh_ceil',G,m,closev=True,flip=True); zz=z+L+.03; d=.0
    for k in range(rings):                       # 안쪽 고리: 홈(발광) + 다음 단
        h=(top-zz)/(rings); grid(F,'kh_cove',[ell(-d,zz),ell(-d+.10,zz+.012),ell(-d+.10,zz+.05)],ledm,closev=True,flip=True,glow=True); d+=step if k<rings-1 else 0
        G=[ell(-(d-step if k<rings-1 else d)+.10,zz+.05),ell(-(d if k<rings-1 else d),zz+.05),ell(-d,zz+min(h,.05+.09))] if k<rings-1 else [ell(-d+.10,zz+.05),ell(-d+.10,top)]
        grid(F,'kh_step',G,m,closev=True,flip=True); zz+=h
    if sky:
        E0=ell(-d+.10,top-.012); tri=[tuple(range(len(A)))[::-1]]; mesh(F,'kh_lid',E0,tri,None,None,['kh_night'],smooth=False)
        for q,g in enumerate(('day','dawn','dusk')): o=mesh(F,'kh_sky'+g,[(x,y,z_-.004*(q+1)) for x,y,z_ in E0],tri,None,None,['kh_sky_'+g],smooth=False); o['lg']='env_'+g
        st=R.mb(); r=R_(int(cx*7)); dx,dy=rx-d,ry-d
        for _ in range(150): a=r.random()*TAU; q=math.sqrt(r.random())*.96; k=r.choice([.006,.008,.008,.012,.018]); st.sph((cx+dx*q*math.cos(a),cy+dy*q*math.sin(a),top-.03),k,M['kh_star'],6)
        R.out(st,'kh_stars',0,True,glow=True)
    else: mesh(F,'kh_lid',ell(-d+.10,top-.02),[tuple(range(len(A)))[::-1]],None,None,[m],smooth=False)
    b=R.mb(); b.b(x0,x1,y0,y1,top+.03,top+.06,M['r_dark']); R.out(b,'kh_top',0); 
    for g,k,c in(('env_day',1.,(.98,.99,1)),('env_dawn',.6,(1,.85,.78)),('env_dusk',.3,(1,.72,.66)),('int',.12,(.8,.85,1.1))): l=R.light(cx,cy,top-.05,rx*1.3,ry*1.3,e*k,c); l.data.shape='ELLIPSE'; l['lg']=g
    for i in range(fins):                        # 천창에서 퍼져 나가는 얇은 살
        a=i*TAU/fins; c_,s_=math.cos(a),math.sin(a); r0=1/math.hypot(c_/(rx+.22),s_/(ry+.22)); w=min([(x1-.15-cx)/c_ if c_>1e-6 else 99,(x0+.15-cx)/c_ if c_<-1e-6 else 99,(12.0-cy)/s_ if s_>1e-6 else 99,(.45-cy)/s_ if s_<-1e-6 else 99]); r1=min(r0+finl*(1+.18*math.sin(i*1.7)),w)
        if r1-r0<.12: continue
        f_=MB(R.F); n=14; T=.011; V=[]
        for j in range(n+1): t=j/n; q=r0+(r1-r0)*t; hh=.105*(1-t)**.8*min(1,t*7+.25); V+=[(cx+q*c_-u*s_*T,cy+q*s_+u*c_*T,zz_) for u in(-1,1) for zz_ in(z+.004,z-hh)]
        f_.add(V,[t for j in range(n) for k in(j*4,) for t in((k,k+4,k+5,k+1),(k+2,k+3,k+7,k+6),(k+1,k+5,k+7,k+3))]+[(0,1,3,2)],M[finm]); f_.obj('kh_fin')
def part(R,name,ends,x,y,z,rot=0,s=1.,off=None):
    """여러 변형이 한 파일에 나란히 든 모델에서 필요한 것만 원점으로 옮겨 배치"""
    k=name+'|'+'|'.join(ends)
    if k not in COL:
        O=[o for o in asset(name).objects if re.sub(r'\.\d+$','',o.name).endswith(tuple(ends))]; c=bpy.data.collections.new('P_'+k[:50]); [c.objects.link(o) for o in O]; c.instance_offset=(*(off or O[0].location[:2]),0); COL[k]=c
    o=bpy.data.objects.new('i_part',None); o.instance_type='COLLECTION'; o.instance_collection=COL[k]; bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z')@Matrix.Scale(s,4); return o
def tree(R,x,y,v='d',s=1.05,rot=0,z=.02,m='kh_wht'):
    b=R.mb(); b.lathe((x,y,z),[(.001,0),(.2,0),(.235,.02),(.3,.28),(.31,.44),(.295,.46),(.275,.44),(.27,.38),(.001,.38)],M[m],48); b.cyl((x,y,z+.36),.272,.03,M['trunk'],24); R.out(b,'kh_pot',0,True); part(R,'pachira_aquatica_01',(f'leaves_{v}',f'bark_{v}'),x,y,z+.385,rot,s)
def books(R,x,y,z,rot=0,i0=0,n=6,s=1.):
    """책 n권을 나란히. 로컬 x 로 꽂힌다"""
    L=sorted((round(o.location.x,3),re.sub(r'\.\d+$','',o.name)) for o in asset('decorative_book_set_01').objects)[i0:i0+n]; part(R,'decorative_book_set_01',tuple(q[1] for q in L),x,y,z,rot,s,((L[0][0]+L[-1][0])/2,0))
def tea(R,x,y,z,rot=0,s=1.15):
    c,q=math.cos(rot),math.sin(rot); part(R,'tea_set_01',('teapot_01','teapot_01_lid'),x,y,z,rot,s)
    for a,b_ in((.24,.07),(.2,-.13)): part(R,'tea_set_01',('cup_small_01',),x+a*c-b_*q,y+a*q+b_*c,z,rot+a*9,s)
def chair(R,x,y,z,rot,m='kh_boucp'):
    """휜 참나무 등받이 의자. 정면 +y"""
    def g(b):
        b.lathe((0,0,.42),[(.001,0),(.2,0),(.225,.012),(.232,.03),(.215,.052),(.15,.062),(.001,.062)],M[m],40); b.lathe((0,0,.395),[(.001,0),(.2,0),(.215,.008),(.215,.024),(.001,.024)],M['kh_oak'],40)
        for sx in(-1,1): b.rod((sx*.16,.15,.4),(sx*.2,.2,0),.016,M['kh_oak'],12); b.rod((sx*.17,-.13,.4),(sx*.22,-.22,0),.016,M['kh_oak'],12); b.rod((sx*.185,-.12,.4),(sx*.235,-.11,.7),.013,M['kh_oak'],12)
        P=[(.27*math.cos(rad(a)),.25*math.sin(rad(a))+.0,.70+.055*max(0,-math.sin(rad(a)))) for a in np.linspace(-192,12,26)]; n=len(P)
        for hh,q in((-.0,.0),): 
            V=[]; 
            for i,c in enumerate(P): k=1-.03/math.hypot(c[0],c[1]); h=.022+.045*max(0,-c[1]/.25)**2; V+=[(c[0],c[1],c[2]-h),(c[0],c[1],c[2]+h),(c[0]*k,c[1]*k,c[2]+h),(c[0]*k,c[1]*k,c[2]-h)]
            b.add(V,[(i*4+q,i*4+4+q,i*4+4+(q+1)%4,i*4+(q+1)%4) for i in range(n-1) for q in range(4)]+[(3,2,1,0),(n*4-4,n*4-3,n*4-2,n*4-1)],M['kh_oak'])
        b.rod((0,-.19,.42),(0,-.245,.72),.013,M['kh_oak'],12)
    inst(R,'kh_chair'+m,g,x,y,z,rot,bevel=.004)
def stool(R,x,y,z=.02,h=.66,m='kh_boucs'):
    def g(b): b.lathe((0,0,h-.07),[(.001,0),(.17,0),(.19,.015),(.195,.045),(.18,.07),(.12,.078),(.001,.078)],M[m],40); [b.rod((.13*math.cos(a),.13*math.sin(a),h-.07),(.2*math.cos(a),.2*math.sin(a),0),.011,M['kh_brass'],10) for a in(.4,1.97,3.54,5.11)]; b.lathe((0,0,.2),[(.17,0),(.18,.008),(.17,.016),(.162,.008),(.17,0)],M['kh_brass'],40)
    inst(R,'kh_stool'+m+str(h),g,x,y,z,0,bevel=0)
def pouf(R,x,y,m='kh_boucp',r_=.32,h=.4,z=.02):
    b=R.mb(); b.lathe((x,y,z),[(.001,0),(r_-.05,0),(r_-.02,.02),(r_,.08),(r_,h-.1),(r_-.02,h-.04),(r_-.07,h),(.001,h+.01)],M[m],48); R.out(b,'kh_pouf',0,True)
def csofa(R,C,r0,a0,a1,m='kh_boucle',z=.02,back=1):
    """곡선 소파. back=1 이면 등받이가 바깥쪽"""
    F=R.F; r1=r0+.82; arcbox(F,'kh_sofb',C,r0+.06,r1-.06,z,z+.1,a0+.6,a1-.6,'kh_oak',.01); n=max(1,round(abs(rad(a1-a0))*r0/.95))
    for i in range(n): q=(a1-a0)/n; arcbox(F,'kh_sofs',C,r0,r1,z+.1,z+.43,a0+q*i+.12,a0+q*(i+1)-.12,m,.075)
    (u,v)=(r1-.2,r1) if back else (r0,r0+.2)
    for i in range(n): q=(a1-a0)/n; arcbox(F,'kh_sofk',C,u,v,z+.4,z+.74,a0+q*i+.12,a0+q*(i+1)-.12,m,.08)
def ringin(R,C,r0,r1,m,a0=0,a1=360,z=.0212):
    n=int(abs(a1-a0)/2)+2; A=np.linspace(rad(a0),rad(a1),n); v=[(C[0]+q*math.cos(a),C[1]+q*math.sin(a),z) for a in A for q in(r0,r1)]; mesh(R.F,'kh_inl',v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n-1)],None,None,[m],smooth=False)
def bandin(R,P,w,m,z=.0211):
    """바닥 상감 띠"""
    P=smoothp([(*p,0) for p in P],90); v=[]
    for i,p in enumerate(P): d=(P[min(i+1,90)]-P[max(i-1,0)]).normalized(); k=(w[0]+(w[1]-w[0])*i/90)/2; v+=[(p.x-d.y*k,p.y+d.x*k,z),(p.x+d.y*k,p.y-d.x*k,z)]
    mesh(R.F,'kh_inl',v,[(2*i+1,2*i+3,2*i+2,2*i) for i in range(90)],None,None,[m],smooth=False)
    for sg in(0,1):
        q=[]; 
        for i,p in enumerate(P): d=(P[min(i+1,90)]-P[max(i-1,0)]).normalized(); k=(w[0]+(w[1]-w[0])*i/90)/2; t=1 if sg else -1; q+=[(p.x+t*d.y*(k+h),p.y-t*d.x*(k+h),z+.0006) for h in(-.012,.012)]
        mesh(R.F,'kh_inb',q,[((2*i,2*i+2,2*i+3,2*i+1) if not sg else (2*i,2*i+1,2*i+3,2*i+2))[::(1 if sg==0 else -1)] for i in range(90)],None,None,['kh_brass'],smooth=False)
DAY=(('env_day',.36),('env_dawn',.3),('env_dusk',.16),('int',.3))
def dlight(R,x,y,z,w,h,e,col=(.97,.98,1),up=False,split=DAY,rot=0):
    """낮빛 조명: 시간대 그룹별로 나눠 밤에는 어둑해진다"""
    for g,k in split:
        o=R.light(x,y,z,w,h,e*k,col,rot); o['lg']=g
        if up: o.matrix_world=o.matrix_world@Matrix.Rotation(math.pi,4,'X')
def wash(R,x,y,w,h,e,z=2.2,col=(.95,.98,1.03)): dlight(R,x,y,z,w,h,e,col,True)
def sunin(R,x0,x1,z0=.5,z1=3.1):
    """남쪽 창으로 드는 햇빛(이 층에만 닿는 좁은 평행광)"""
    for g,d,col,e in(('sun_day',(.34,1,-.46),(1,.96,.88),SUNE[0]),('sun_dusk',(.75,1,-.20),(1,.86,.72),SUNE[1]),('sun_dawn',(-.55,1,-.27),(1,.9,.8),SUNE[2])):
        v=Vector(d).normalized(); c=Vector(((x0+x1)/2,0,(z0+z1)/2))-v*7; l=bpy.data.lights.new('sunin','AREA'); l.shape='RECTANGLE'; l.size=x1-x0; l.size_y=(z1-z0)*1.05; l.energy=e*(x1-x0); l.color=col; l.spread=rad(2.2); o=bpy.data.objects.new('sunin',l); bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@Matrix.Translation(c)@v.to_track_quat('-Z','Y').to_matrix().to_4x4(); o.visible_camera=False; o.visible_glossy=False; o['lg']=g
def ceil_flat(R,x0,x1,y0,y1,z,m='kh_ceil'): b=R.mb(); b.b(x0,x1,y0,y1,z,z+.06,M[m]); R.out(b,'kh_ceilf',0)
def arcwall(R,name,C,r,t,H,a0,a1,op=(),mi='kh_pink',mo='kh_plas',cap='kh_oak'):
    """둥근 벽. op: (중심각, 반폭각, 아래, 아치 시작 높이) 아치 개구부"""
    F=R.F; A=set(np.linspace(a0,a1,int((a1-a0)/1.5)+2).tolist())
    for c,h,_,_ in op: A={a for a in A if not c-h-1e-6<a<c+h+1e-6}|set((c+h*np.cos(np.linspace(0,math.pi,25))).tolist())
    A=sorted(A); P=lambda a,q,z:(C[0]+q*math.cos(rad(a)),C[1]+q*math.sin(rad(a)),z); I_=MB();O_=MB();E_=MB(); ri,ro=r,r+t; W=[0,.35,H*.5,H]
    q=lambda b,a,c,d,e,m:b.add([a,c,d,e],[(0,1,2,3)],M[m])
    def hole(a,b):
        for c,h,zb,zs in op:
            if c-h-1e-6<=a and b<=c+h+1e-6: k=lambda x:zs+rad(1)*r*math.sqrt(max(h*h-(x-c)**2,0)); return zb,k(a),k(b)
    for a,b in zip(A,A[1:]):
        o=hole(a,b); S=[(0,0,H,H)] if not o else ([(0,0,o[0],o[0])] if o[0]>0 else [])+[(o[1],o[2],H,H)]
        for za,zb,zc,zd in S: q(I_,P(b,ri,zb),P(a,ri,za),P(a,ri,zc),P(b,ri,zd),mi); q(O_,P(a,ro,za),P(b,ro,zb),P(b,ro,zd),P(a,ro,zc),mo)
        if o:
            q(E_,P(a,ri,o[1]),P(b,ri,o[2]),P(b,ro,o[2]),P(a,ro,o[1]),cap)
            if o[0]>0: q(E_,P(a,ri,o[0]),P(a,ro,o[0]),P(b,ro,o[0]),P(b,ri,o[0]),cap)
        q(E_,P(a,ri,H),P(a,ro,H),P(b,ro,H),P(b,ri,H),cap)
    for c,h,zb,zs in op:
        for a in(c-h,c+h): q(E_,P(a,ri,zb),P(a,ro,zb),P(a,ro,zs),P(a,ri,zs),cap)
    for a in(a0,a1): q(E_,P(a,ri,0),P(a,ro,0),P(a,ro,H),P(a,ri,H),cap)
    for b,k in((I_,'i'),(O_,'o'),(E_,'e')):
        o=mesh(F,name+k,b.v,b.f,None,b.m,[m.name for m in b.mats],smooth=False); bm=__import__('bmesh').new(); bm.from_mesh(o.data); __import__('bmesh').ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bm.to_mesh(o.data); bm.free(); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.set_sharp_from_angle(angle=rad(30))
def arcbox(F,name,C,r0,r1,z0,z1,a0,a1,m,bev=.02,glow=False):
    """평면이 부채꼴인 덩어리(모서리 둥글림)"""
    n=max(8,int(abs(a1-a0)/2)); G=[]
    for a in np.linspace(rad(a0),rad(a1),n+1):
        p=lambda r,z:(C[0]+r*math.cos(a),C[1]+r*math.sin(a),z); G.append([p(r1,z0),p(r1,z1-bev),p(r1-bev*.3,z1-bev*.3),p(r1-bev,z1),p(r0+bev,z1),p(r0+bev*.3,z1-bev*.3),p(r0,z1-bev),p(r0,z0)])
    o=grid(F,name,G,m,closev=True,glow=glow,sharp=50); q=len(G[0]); me=MB(); me.add(G[0],[tuple(range(q))[::-1]],M[m]); me.add(G[-1],[tuple(range(q))],M[m]); e=me.obj(name+'c'); e.matrix_world=F; return o
def ell(cx,cy,rx,ry,n=120): return [(cx+rx*math.cos(i*TAU/n),cy+ry*math.sin(i*TAU/n)) for i in range(n)]
# ---------- 층층이 쌓은 사람 조각 ----------
def sdf(prims,X,Y,z,k=.022):
    s=0
    for p in prims:
        if p[0]=='e':
            c,r=p[1],p[2]; q=np.sqrt(((X-c[0])/r[0])**2+((Y-c[1])/r[1])**2+((z-c[2])/r[2])**2); d=(q-1)*min(r)
        elif p[0]=='k':                               # 밑단이 반듯한 치마
            a,b=p[1],p[2]; t=min(max((a[2]-z)/(a[2]-b[2]),0),1); d=np.maximum(np.hypot(X-a[0]-(b[0]-a[0])*t,(Y-a[1]-(b[1]-a[1])*t)*1.12)-(p[3]+(p[4]-p[3])*t**.8),max(b[2]-z,z-a[2]-.02)*3)
        else:
            a,b=np.array(p[1],float),np.array(p[2],float); ab=b-a; t=np.clip(((X-a[0])*ab[0]+(Y-a[1])*ab[1]+(z-a[2])*ab[2])/max(ab@ab,1e-9),0,1); d=np.sqrt((X-a[0]-ab[0]*t)**2+(Y-a[1]-ab[1]*t)**2+(z-a[2]-ab[2]*t)**2)-(p[3]+(p[4]-p[3])*t)
        s=s+np.exp(np.clip(-d/k,-60,60))
    return -k*np.log(s+1e-30)
def contour(D,xs,ys):
    """부호거리 격자의 0 등고선 → 닫힌 다각형들"""
    S=D<0; n,m=D.shape; nx={}; pt={}
    def pe(i,j,k):                                    # k=0: (i,j)-(i,j+1), 1: (i,j)-(i+1,j)
        if (i,j,k) not in pt: a=D[i,j]; b=D[i,j+1] if k==0 else D[i+1,j]; t=a/(a-b); pt[(i,j,k)]=(xs[j]+(xs[j+1]-xs[j])*t,ys[i]) if k==0 else (xs[j],ys[i]+(ys[i+1]-ys[i])*t)
        return (i,j,k)
    c=S[:-1,:-1].astype(int)+S[1:,:-1]+S[:-1,1:]+S[1:,1:]
    for i,j in zip(*np.nonzero((c>0)&(c<4))):
        s=[S[i,j],S[i,j+1],S[i+1,j+1],S[i+1,j]]; E=[(i,j,0),(i,j+1,1),(i+1,j,0),(i,j,1)]; x=[q for q in range(4) if s[q]!=s[(q+1)%4]]
        for q in x:                                   # 안→밖으로 나가는 변에서 시작
            if s[q]:
                o=[w for w in x if not s[w]]; w=min(o,key=lambda w:(q-w)%4); a,b=pe(*E[w]),pe(*E[q]); nx[a]=b
    L=[]
    while nx:
        a,b=nx.popitem(); l=[a]
        while b in nx and b!=a: l.append(b); b=nx.pop(b)
        if len(l)>5: L.append([pt[q] for q in l])
    return L
def body(leg,tor,hr,w,pose='walk',skirt=0,lean=0,g=1.,arm=.5):
    """걷는 사람(+y 앞). leg 엉덩이 높이, tor 몸통, hr 머리 반지름, w 폭 비율"""
    k=leg/.9; sh=leg+tor; ly=lambda z:lean*(z-leg) if z>leg else 0; c=lambda a,b,ra,rb:('c',a,b,ra*g,rb*g); P=[]
    st=.27*k*g if pose=='walk' else .06
    P+=[c((.085*w,0,leg),(.088*w,st*.72,leg*.54),.088*w,.06*w),c((.088*w,st*.72,leg*.54),(.09*w,st*.95,.1*k),.057*w,.037*w),c((.09*w,st*.95,.055),(.095*w,st*.95+.15*k,.035),.042*w,.032*w)]
    P+=[c((-.085*w,0,leg),(-.088*w,-st*.1,leg*.53),.088*w,.06*w),c((-.088*w,-st*.1,leg*.53),(-.09*w,-st*1.05,.17*k),.057*w,.037*w),c((-.09*w,-st*1.08,.13*k),(-.092*w,-st*.75,.035),.038*w,.032*w)]
    e=lambda z,rx,ry,rz,dy=0:('e',(0,ly(z)+dy,z),(rx*w*g,ry*w*g,rz))
    P+=[e(leg+.05*tor/.53,.158,.112,.13*tor/.53,-.005),e(leg+.36*tor,.13,.092,.17*tor/.53),e(leg+.72*tor,.158,.108,.2*tor/.53,.005),c((-.145*w,ly(sh),sh-.015),(.145*w,ly(sh),sh-.015),.052*w,.052*w)]
    hz=sh+.075*k+hr*1.12; hy=ly(sh)+.025+lean*.18; P+=[c((0,ly(sh)-.005,sh),(0,hy-.01,sh+.1*k),.052*w,.047*w),('e',(0,hy,hz),(hr*.72,hr*.86,hr*1.06)),('e',(0,hy-.018,hz+hr*.22),(hr*.76,hr*.88,hr*.92))]
    if skirt: P+=[('k',(0,ly(leg),leg+.1),(0,.01,leg*.5),.125*w,skirt)]
    al=tor*.52; x=.185*w
    for s,q in((-1,1),(1,-1)): 
        y0=ly(sh); a=(s*x,y0,sh-.03); b=(s*(x+.035*w),y0+q*arm*al*.45,sh-.03-al*.95); h=(s*(x+.02*w),b[1]+al*(.55 if q>0 else .28),b[2]-al*(.62 if q>0 else .8)); P+=[c(a,b,.05*w,.038*w),c(b,h,.037*w,.026*w),c(h,(h[0],h[1]+.03*k,h[2]-.06*k),.03*w,.022*w)]
    return P,hz+hr*1.1
def crawl():
    return [('c',(0,-.13,.235),(0,.13,.255),.088,.085),('e',(0,.285,.335),(.075,.09,.088)),('c',(0,.14,.27),(0,.24,.31),.05,.045)]+[q for s in(-1,1) for q in(('c',(s*.075,.13,.23),(s*.09,.17+s*.05,.12),.036,.028),('c',(s*.09,.17+s*.05,.12),(s*.09,.2+s*.05,.03),.027,.022),('c',(s*.065,-.14,.2),(s*.085,-.1-s*.05,.05),.055,.04),('c',(s*.085,-.1-s*.05,.045),(s*.08,-.29-s*.05,.04),.038,.026))],.44
def sliced(R,name,prims,H,x,y,z,rot,m,pitch=.025,th=.012,step=.011):
    P=[p for q in prims for p in((q[1],) if q[0]=='e' else (q[1],q[2]))]; x0,x1=min(p[0] for p in P)-.22,max(p[0] for p in P)+.22; y0,y1=min(p[1] for p in P)-.25,max(p[1] for p in P)+.25; xs=np.arange(x0,x1,step); ys=np.arange(y0,y1,step); X_,Y_=np.meshgrid(xs,ys); b=MB()
    for zz in np.arange(.012,H+.03,pitch):
        for l in contour(sdf(prims,X_,Y_,zz+th/2),xs,ys): b.prism(l,zz,zz+th,m)
    o=b.obj(name,0,False); o.matrix_world=R.F@Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z'); o['lg']='glow'; return o
# ---------- 1 생애주기 리본 ----------
# 동작(12초): 아장아장 걷는 아이가 리본 위를 걸어가며 자라 노년에 이른다. 지나는 자리의 인물상이 차례로 밝아지고, 빛은 리본을 타고 올라간다
FIGA=(62,95,116,136,155,176,208); RW=3.41                      # 인물상이 선 각도, 걷는 길의 반지름
#        각도  다리   몸통   머리   너비  숙임  팔흔들림
LIFE=[(76,.36,.28,.094,.64,.0,.35),(95,.40,.30,.099,.68,.0,.5),(116,.60,.38,.108,.77,.0,.6),(136,.82,.48,.113,.88,.0,.62),(155,.88,.51,.114,.96,.0,.6),(176,.90,.54,.116,1.02,.03,.55),(192,.86,.51,.114,.99,.18,.42),(206,.80,.48,.112,.95,.36,.28)]
def life(a):
    if a<=LIFE[0][0]: return LIFE[0][1:]
    for p,q in zip(LIFE,LIFE[1:]):
        if a<=q[0]: u=(a-p[0])/(q[0]-p[0]); return tuple(i+(j-i)*u for i,j in zip(p[1:],q[1:]))
    return LIFE[-1][1:]
WA=(80.,202.); WT=(.4,10.0)
STEPS=[]; PACE=[]
def steps():
    """발 디딤 자리(호의 길이). 다리가 길어질수록 보폭이 커진다"""
    if STEPS: return STEPS
    k=math.radians(1)*RW; s0,s1=WA[0]*k,WA[1]*k; f=[s0,s0]; L=[s0]
    while L[-1]<s1: v=life(L[-1]/k); L.append(L[-1]+v[0]*(.74-.75*v[4]))
    c=(s1-s0)/(L[-2]-s0); STEPS[:]=[s0]+[s0+(q-s0)*c for q in L[:-1]]+[s1]; return STEPS
def swing(p):
    """나가는 발: 짧게 떠나고 고르게 간다"""
    e=.22; p=min(max(p,0.),1.); q=min(p,1-p); y=q*q/(2*e) if q<e else q-e/2; y/=1-e; return y if p<.5 else 1-y
def gait(x):
    """시각 → (몸의 자리 s, 디딘 발 번호, 걸음 안의 진행 0..1)"""
    f=steps(); e=1.1; a,b=WT; I_=lambda y:0. if y<=0 else e*(lambda q:q**4*(q*q-3*q+2.5))(y/e) if y<e else y-e/2; L=b-a-e; y=min(max(x-a,0.),b-a); u=(I_(y) if y<(b-a)/2 else L-I_(b-a-y))/L
    if not PACE: k=math.radians(1)*RW; S=np.linspace(f[0],f[-1],400); v=np.array([life(q/k)[0]**.4*(1-.35*life(q/k)[4]) for q in S]); t=np.concatenate([[0],np.cumsum((S[1]-S[0])/((v[1:]+v[:-1])/2))]); PACE[:]=[t/t[-1],S]         # 아이와 노인은 천천히
    s=float(np.interp(u,*PACE)); m=[(p+q)/2 for p,q in zip(f,f[1:])]; k=1
    while k<len(m)-1 and s>m[k]: k+=1
    return s,k,min(max((s-m[k-1])/max(m[k]-m[k-1],1e-6),0),1)
def walk(R):
    F=R.F; cx,cy=C1; m=acryl('kh_walk','#ff7a5c',.42,.08,.12); T=m.node_tree; N=NT(T); out=[n for n in T.nodes if n.type=='OUTPUT_MATERIAL'][0]; mixn=out.inputs[0].links[0].from_node; prin=T.nodes['Principled BSDF']; mixn.inputs[2].links[0].from_node.inputs['Color'].default_value=(1,1,1,1); boost(m,0.).default_value=.42; GL=[boost(M[f'kh_fig{i}'],.26) for i in range(len(FIGA))]
    LT,LS,UA,FA=.445,.405,.275,.235                       # 어른 기준 마디 길이(허벅지·정강이·위팔·아래팔)
    def part(name,P,z0,z1,pitch=.034,th=.026,step=.011,pad=.2):
        q=[p for r in P for p in((r[1],) if r[0]=='e' else (r[1],r[2]))]; xs=np.arange(min(p[0] for p in q)-pad,max(p[0] for p in q)+pad,step); ys=np.arange(min(p[1] for p in q)-pad,max(p[1] for p in q)+pad,step); X_,Y_=np.meshgrid(xs,ys); b=MB()
        for z in np.arange(z0,z1,pitch):
            for l in contour(sdf(P,X_,Y_,z+th/2),xs,ys): b.prism(l,z,z+th,m)
        o=b.obj('kh_w_'+name); o['lg']='glow'; o.matrix_world=F@T4((cx,cy,0)); return o
    c=lambda a,b,ra,rb:('c',a,b,ra,rb); e=lambda z,rx,ry,rz,dy=0:('e',(0,dy,z),(rx,ry,rz)); O={}
    O['torso']=part('torso',[e(.05,.158,.112,.13,-.005),e(.194,.13,.092,.17),e(.389,.158,.108,.2,.005),c((-.145,0,.525),(.145,0,.525),.052,.052),c((0,0,.54),(0,.015,.63),.052,.047)],-.09,.62)
    O['head']=part('head',[('e',(0,.01,0),(.72,.86,1.06)),('e',(0,-.15,.22),(.76,.88,.92))],-1.05,1.1,.034/.116,.026/.116,.09,1.3)
    for k in 'LR':
        O['th'+k]=part('th'+k,[c((0,0,0),(0,0,-LT),.088,.06)],-LT-.03,.07); O['sh'+k]=part('sh'+k,[c((0,0,0),(0,0,-LS+.02),.057,.037),e(-.12,.05,.056,.12,-.012)],-LS,.045); O['ft'+k]=part('ft'+k,[c((0,-.035,-.03),(0,.15,-.045),.042,.03)],-.078,.03,.021,.017)
        O['ua'+k]=part('ua'+k,[c((0,0,0),(0,0,-UA),.05,.038)],-UA-.02,.05); O['fa'+k]=part('fa'+k,[c((0,0,0),(0,0,-FA),.037,.026),c((0,0,-FA),(0,.02,-FA-.06),.03,.022)],-FA-.085,.03)
    kk=math.radians(1)*RW; on=lambda x:ramp(x,.3,1.05)*(1-ramp(x,10.1,10.9)); memo=[None,None]
    def pose(x):
        """시각 → 마디마다의 행렬(방 가운데 기준)"""
        if memo[0]==x: return memo[1]
        s,k,ph=gait(x); f=steps(); a=s/kk; leg,tor,hr,w,lean,sw=life(a); g=leg/.9; ank=.075*g; L=(leg-ank); lt,ls=L*LT/(LT+LS),L*LS/(LT+LS)
        B=R4(math.radians(a),4,'Z')@T4((RW,0,.137)); hz=leg*(.925-.028*math.cos(2*math.pi*ph))*(1-.03*lean); D={}; go=min(1,max(0,(s-f[0])/(.5*(f[2]-f[0])),0),max(0,(f[-1]-s)/(.5*(f[-1]-f[-3]))))
        if s>=f[-1]-1e-6 or s<=f[0]+1e-6: hz=leg*.965
        else: hz+=(leg*.965-hz)*(1-go)
        for sd,j in(('L',-1),('R',1)):                   # 디딘 발은 그 자리에 붙어 있고, 다른 발이 앞으로 나간다
            st_=(k%2==0)==(j>0); y=f[k]-s if st_ else f[k-1]+(f[k+1]-f[k-1])*swing(ph)-s; up=0 if st_ else math.sin(math.pi*min(max((ph-.03)/.94,0),1))**1.3; z=ank+(.15*leg*up if not st_ else 0); pit=0.
            if st_: r_=max(0,(ph-.62)/.38); z+=.055*leg*r_*r_*go; pit=-.42*r_*r_*go
            else: r_=max(0,1-ph/.35); z+=.055*leg*r_*r_*go; pit=(-.42*r_*r_-.35*up*(1-ph)+.22*max(0,(ph-.7)/.3)*(1-max(0,(ph-.93)/.07)))*go
            H=Vector((j*.085*w,0,hz)); d=Vector((0,y,z-hz)); n=min(d.length,(lt+ls)*.9995); th=math.atan2(y,hz-z); kn=math.acos(max(-1,min(1,(lt*lt+n*n-ls*ls)/(2*lt*n)))); a1=th+kn; K=H+Vector((0,lt*math.sin(a1),-lt*math.cos(a1))); A_=H+d.normalized()*n; a2=math.atan2(A_.y-K.y,K.z-A_.z)
            D['th'+sd]=T4(H)@R4(a1,4,'X')@Matrix.Diagonal((w,w,lt/LT,1)); D['sh'+sd]=T4(K)@R4(a2,4,'X')@Matrix.Diagonal((w,w,ls/LS,1)); D['ft'+sd]=T4(A_)@R4(pit,4,'X')@Matrix.Diagonal((w,g*1.05,max(g,.55),1))
        T_=T4((0,0,hz))@R4(-lean-.03*go,4,'X')@R4(.10*go*(1 if k%2 else -1)*math.cos(math.pi*ph),4,'Z'); D['torso']=T_@Matrix.Diagonal((w,w,tor/.54,1)); nk=T_@Vector((0,.012,tor*1.10)); D['head']=T4(nk+Vector((0,.03*w+lean*.05,hr*1.02)))@R4(-lean*.35,4,'X')@Matrix.Scale(hr,4)
        for sd,j in(('L',-1),('R',1)):
            c_=(1 if (k%2==0)==(j>0) else -1)*math.cos(math.pi*ph); an=-.66*sw*c_*go; ua,fa=UA*tor/.54,FA*tor/.54; S=T_@Vector((j*.172*w,0,tor*.965)); q=T4(S)@R4(j*(.10+.25*max(0,.8-w)),4,'Y').inverted()@R4(an+lean*.35,4,'X'); D['ua'+sd]=q@Matrix.Diagonal((w,w,ua/UA,1)); D['fa'+sd]=q@T4((0,0,-ua))@R4(.34+.2*max(0,an)+(.5 if w<.7 else 0),4,'X')@Matrix.Diagonal((w,w,fa/FA,1))
        memo[:]=[x,{q:B@v for q,v in D.items()}]; return memo[1]
    for k,o in O.items(): move(o,0,lambda x,k=k:pose(x)[k] if on(x)>.002 else pose(x)[k]@OFFM)
    pos=lambda x:gait(x)[0]/kk+(0 if x<9.1 else 85*(lambda y:y*y/2.4 if y<1.2 else y-.6)(x-9.1))
    def tick(x):
        v=on(x); mixn.inputs[0].default_value=1-(1-.08)*v; a=gait(x)[0]/kk; u=min(max((a-62)/146,0),1)*(len(STOPS)-3); i=min(int(u),len(STOPS)-2); q=[p*(1-u+i)+r*(u-i) for p,r in zip(hexc(STOPS[i]),hexc(STOPS[i+1]))]; col=tuple(c_**1.45 for c_ in q[:3])+(1,); prin.inputs['Emission Color'].default_value=col; prin.inputs['Base Color'].default_value=col
        for i,A_ in enumerate(FIGA):
            g_=math.exp(-((a-A_)/9.5)**2)*ramp(x,.35,1.2)*(1-ramp(x,9.8,11.4)) if i else ramp(x,.1,.75)*(1-ramp(x,1.1,2.5)); GL[i].default_value=(1.15 if i else .9)*g_
        n=M['kh_rib1'].node_tree.nodes; n['POS'].outputs[0].default_value=(pos(x)-50)/672*.93; n['AMP'].outputs[0].default_value=2.5*ramp(x,.3,1.3)*(1-ramp(x,11.,11.95))
    driver(R,0,tick)
def room1(R):
    F=R.F; b=R.mb(); s=R.mb(); g=R.mb(); cx,cy=C1; r=R_(2)
    # 좌대: 얕은 물거울 + 테라조 + 놋쇠 테 + 바닥 틈 조명
    s.lathe((cx,cy,0),[(2.12,.05),(2.12,.095),(3.72,.095),(3.76,.08),(3.76,.045)],M['kh_marb'],128); s.cyl((cx,cy,.05),2.13,.012,M['kh_pool'],96); s.lathe((cx,cy,0),[(2.09,.06),(2.09,.104),(2.13,.104),(2.13,.09)],M['kh_brass'],128); g.lathe((cx,cy,0),[(3.70,.021),(3.70,.045),(3.72,.045)],M['kh_ledp'],128); s.lathe((cx,cy,0),[(3.8,.021),(3.8,.026),(3.84,.026),(3.84,.021)],M['kh_brass'],128)
    # 리본 중심선
    A=np.linspace(50,722,420); P=[];Q=[];W=[];U=[]
    for a in A:
        t=rad(a); z=.118+2.74*ss((a-208)/300); q=2.92+.42*ss((a-205)/110)-.72*ss((a-330)/170)-.25*ss((a-520)/120); f=rad(90-78*ss((a-206)/75)-62*ss((a-330)/150)-40*ss((a-560)/120)); w=1.12-.5*ss((a-205)/90)-.24*ss((a-500)/200)
        P.append((cx+q*math.cos(t),cy+q*math.sin(t),z)); Q.append(Vector((-math.cos(t)*math.cos(f),-math.sin(t)*math.cos(f),math.sin(f)))); W.append(w); U.append((a-50)/672*.93)
    p0=Vector(P[-1]); d=(p0-Vector(P[-2])).normalized(); p3=Vector((18.3,13.0,2.93)); B=[]
    for t in np.linspace(0,1,60)[1:]: a_,b_,c_,d_=p0,p0+d*4.2,p3-Vector((4.6,0,0)),p3; u=1-t; B.append(u**3*a_+3*u*u*t*b_+3*u*t*t*c_+t**3*d_)
    P+=B; Q+=[Vector((0,0,-1))]*len(B); W+=[.38]*len(B); U+=[.93+.07*i/len(B) for i in range(len(B))]; ribbon(F,'kh_life',P,Q,W,U,glowm='kh_rib1')
    for i in range(150,len(P),26):                       # 매단 줄
        p=Vector(P[i])
        if p.z>1.9: s.rod(p+Vector((0,0,.02)),(p.x,p.y,3.5 if math.hypot(p.x-cx,p.y-cy)<3.9 else ZC),.0035,M['kh_chr'],6)
    for a in(238,262,288,314): t=rad(a); i=int(np.argmin(abs(A-a))); p=Vector(P[i]); e=Vector((math.cos(t),math.sin(t),0))*.05; s.rod((p.x+e.x,p.y+e.y,.02),p+e,.014,M['kh_brass'],12)
    # 탄생에서 노년까지: 층층이 쌓은 아크릴 사람
    for i,(a,f) in enumerate(((62,crawl()),(95,body(.37,.29,.098,.66,g=1.)),(116,body(.6,.38,.108,.76)),(136,body(.84,.49,.113,.9)),(155,body(.86,.5,.113,.93,skirt=.2)),(176,body(.9,.54,.116,1.06)),(208,body(.79,.47,.112,.96,lean=.42,arm=.25)))):
        t=rad(a); m=acryl(f'kh_fig{i}',['#ee5a70','#f77468','#fb8f66','#f6a968','#e8bd74','#a9c987','#6bb79b'][i],.26,.42,.06); x,y=cx+2.92*math.cos(t),cy+2.92*math.sin(t); sliced(R,f'kh_man{i}',f[0],f[1],x,y,.14,t+(.95 if i==0 else 0),m)
        z=.27 if i==0 else (1.3 if i==6 else f[1]*.86); 
        if i: g.cyl((x,y,.14),.0085,z-.1,M['kh_core'],10)
        if i==6: e=Vector((math.cos(t),math.sin(t))); n=Vector((-e.y,e.x)); h=Vector((x,y))+e*.21+n*.42; s.rod((h.x,h.y,.14),(h.x,h.y,.86),.011,M['kh_brass'],12); s.rod((h.x,h.y,.86),(h.x-n.x*.1,h.y-n.y*.1,.875),.013,M['kh_brass'],12)
    walk(R)
    # 매달린 유리 구슬: 두 번째 나선
    glass('kh_bead','#fff1e6',.08,.02,.06)
    for i in range(64):
        t=i/63; a=rad(230+t*560); q=1.75-.9*t+r.uniform(-.12,.12); z=.75+2.1*t+r.uniform(-.1,.1); k=r.choice([.035,.045,.06,.075]); x,y=cx+q*math.cos(a),cy+q*math.sin(a); s.sph((x,y,z),k,M['kh_bead'],14); g.sph((x,y,z),k*.36,M['kh_core'],8); s.rod((x,y,z+k),(x,y,3.52),.0018,M['kh_chr'],5)
    # 끝벽: 생애 단계별 아치 벽감
    x0,x1=17.36,17.88; Y=[1.55+i*1.62 for i in range(6)]; hw,zb,zs=.55,.42,1.75; f=R.mb(); arc=[(-hw,zb),(hw,zb)]+[(hw*math.cos(q),zs+hw*math.sin(q)) for q in np.linspace(0,math.pi,25)]
    for i,y in enumerate(Y):
        ya,yb=(.36 if i==0 else y-.81),(10.95 if i==5 else y+.81); o=[]; n=len(arc)
        for (u,v) in arc:
            c_,s_=u,v-1.3; t=min([(yb-y)/c_ if c_>1e-6 else 1e9,(ya-y)/c_ if c_<-1e-6 else 1e9,(ZC-1.3)/s_ if s_>1e-6 else 1e9,-1.3/s_ if s_<-1e-6 else 1e9]); o.append((y+c_*t,1.3+s_*t))
        cor=[(ya,0),(yb,0),(yb,ZC),(ya,ZC)]; V=[(x0,y+u,v) for u,v in arc]+[(x0,*q) for q in o]+[(x0,*q) for q in cor]; fc=[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
        for k,q in enumerate(cor):                      # 모서리 삼각형
            j=min(range(n),key=lambda j:min(0,0)+(0 if ((o[j][0]-y)*(q[0]-y)>=0 and True) else 9)+abs(math.atan2(o[j][1]-1.3,o[j][0]-y)-math.atan2(q[1]-1.3,q[0]-y))); an=lambda j:math.atan2(o[j][1]-1.3,o[j][0]-y); t=math.atan2(q[1]-1.3,q[0]-y); 
            for j in range(n):
                a_,b_=an(j),an((j+1)%n); 
                if b_<a_: b_+=TAU
                tt=t if t>=a_ else t+TAU
                if a_<tt<b_: fc.append((j+n,(j+1)%n+n,2*n+k)); break
        f.add(V,[q[::-1] for q in fc],M['kh_plas'])
        V=[(x0,y+u,v) for u,v in arc]+[(x1,y+u,v) for u,v in arc]; f.add(V,[(j,j+n,(j+1)%n+n,(j+1)%n) for j in range(n)],M['kh_plas']); m=f'kh_nic{i}'; zgrad(m,[grad(.95-i*.16)]*2+['#ffe6cc'],.4,2.4,.55); g.add([(x1-.01,y+u,v) for u,v in arc],[tuple(range(n))[::-1]],M[m])
        s.b(x0+.05,x1-.02,y-hw,y+hw,.98,1.02,M['kh_oak']); g.b(x1-.05,x1-.03,y-hw+.04,y+hw-.04,.965,.978,M['kh_led']); R.spot((x0+.06,y,2.2),(x1-.1,y,1.0),5,70)
    f.add([(x0,10.95,0),(x1+.03,10.95,0),(x1+.03,10.95,ZC),(x0,10.95,ZC)],[(0,1,2,3)],M['kh_plas']); R.out(f,'kh_niche',0)
    N=lambda i,k,dx=0,dy=0,z=1.02,rot=0,sc=1.: place(k,F,17.62+dx,Y[i]+dy,z,rot,sc)
    N(5,'rubber_duck_toy',0,.16,rot=1.57); N(5,'potted_plant_04',.05,-.22,sc=1.1); N(5,'wicker_basket_01',0,0,.44,1.57,1.6); part(R,'football',('_inflated',),17.6,Y[4]-.22,1.13); books(R,17.66,Y[4]+.17,1.02,1.5708,0,7); books(R,17.66,Y[4]+.1,.44,1.5708,20,12)
    N(3,'classic_laptop',0,0,1.03,-1.57,.7); books(R,17.68,Y[3]+.38,1.02,1.5708,9,4); N(3,'wicker_basket_01',0,0,.44,1.57,1.6); N(2,'standing_picture_frame_01',.02,.2,rot=-1.57,sc=1.5); N(2,'ceramic_vase_02',.02,-.2); N(2,'ceramic_vase_03',0,0,.44,0,1.1); tea(R,17.6,Y[1]+.05,1.02,1.57,1.3); N(1,'jug_01',.02,-.33); N(1,'ceramic_vase_04',0,.1,.44); N(0,'potted_plant_02',.02,0,1.12,1,.72)
    # 왼쪽: 곡면 안내대, 라운지, 연구 책상
    arcbox(F,'kh_rec',(5.2,20.2),2.7,3.25,.08,1.04,-128,-52,'kh_pink',.05); arcbox(F,'kh_rect',(5.2,20.2),2.62,3.33,1.04,1.085,-129,-51,'kh_marb',.012); arcbox(F,'kh_recl',(5.2,20.2),2.75,3.2,.022,.08,-127,-53,'kh_ledp',.004,True)
    place('potted_plant_02',F,3.9,17.35,1.09,0,.8); place('classic_laptop',F,5.7,17.45,1.09,3.1,.55); place('ceramic_vase_01',F,6.5,17.6,1.09)
    for i,x in enumerate((3.8,5.2,6.6)): s.sph((x,17.3,2.3+.12*(i%2)),.17,M['kh_bead'],20); g.sph((x,17.3,2.3+.12*(i%2)),.075,M['kh_core'],12); s.rod((x,17.3,2.47+.12*(i%2)),(x,17.3,ZC),.004,M['kh_brass'],6)
    for i in range(3): scrdesk(R,10.4+i*2.3,17.0,0,i)
    baffles(R,.4,17.6,15.7,19.0,2.93,'kh_oakx',.22)
    b.b(1.5,17.3,YW-.05,YW-.012,.09,ZC,M['kh_oak']); [b.cyl((x,YW-.05,.09),.034,ZC-.09,M['kh_oak'],10) for x in np.arange(1.55,17.3,.074)]
    tree(R,1.2,18.4,'d',1.05); tree(R,8.7,18.5,'c',1.3,2); tree(R,16.4,16.4,'d',1.0,4); tree(R,1.3,1.5,'d',1.0,1); tree(R,15.9,1.3,'d',1.05,3); tree(R,16.7,2.6,'a',1.0,1,m='kh_sagel')
    csofa(R,C1,5.1,155,200,'kh_boucle'); pouf(R,3.4,8.6); pouf(R,2.7,7.9,'kh_boucs',.26,.36); s.cyl((3.05,6.6,.02),.2,.02,M['kh_brass'],40); s.cyl((3.05,6.6,.04),.018,.46,M['kh_brass'],14); s.cyl((3.05,6.6,.5),.3,.028,M['kh_marb'],56); tea(R,3.0,6.6,.53,.7,1.0)
    for q0,q1,m in((3.86,4.3,'kh_in1'),(4.3,4.33,'kh_brass'),(4.62,4.65,'kh_brass')): ringin(R,C1,q0,q1,m)
    bandin(R,[(0,12.6),(3.5,12.2),(6.2,10.9),(9.6,11.0),(13.0,12.4),(18,13.0)],(.55,1.5),'kh_in1'); bandin(R,[(0,14.0),(4,13.6),(7.0,12.3),(10.2,12.3),(13.6,13.6),(18,14.1)],(.3,.5),'kh_in2')
    ceil_oval(R,0,18,.12,10.9,ZC,cx,cy,4.3,4.25,rings=2,e=330); ceil_flat(R,0,18,10.9,YW,ZC); lightline(R,.4,17.6,15.3); lightline(R,1,17,17.6); wash(R,9,6,15,9,120); wash(R,9,15,16,7,110); [dlight(R,x,12.2,ZC-.02,3,.5,34*1.2) for x in(3,9,15)]
    for a in(135,60,215): t=rad(a); R.spot((cx+3.9*math.cos(t),cy+3.9*math.sin(t),ZC-.03),(cx+2.6*math.cos(t),cy+2.6*math.sin(t),.9),60,60)
    sunin(R,.6,17.4); R.glow(cx,cy,3.42,3,3,40,(1,.78,.72)); R.out(b,'kh1',.004); R.out(s,'kh1s',0,True); R.out(g,'kh1g',0,True,glow=True)
def lightline(R,x0,x1,y,z=ZC,e=9):
    b=R.mb(); b.b(x0,x1,y-.014,y+.014,z-.004,z+.01,M['kh_led']); R.out(b,'kh_ll',0); n=max(1,round((x1-x0)/4)); w=(x1-x0)/n
    for i in range(n): R.light(x0+w*(i+.5),y,z-.01,w*.95,.06,w*e)
def scrdesk(R,x,y,rot,i=0):
    """둥근 모서리 연구 책상 + 넓은 화면"""
    def g(b):
        b.prism([(.95*math.copysign(abs(math.cos(a))**.35,math.cos(a)),.4*math.copysign(abs(math.sin(a))**.35,math.sin(a))) for a in np.linspace(0,TAU,60,endpoint=False)],.715,.745,M['kh_oak']); [b.rod((sx*.78,sy*.28,.0),(sx*.72,sy*.26,.72),.018,M['kh_brass'],12) for sx in(-1,1) for sy in(-1,1)]; b.b(-.8,.8,.37,.385,.745,1.1,M['kh_boucs'])
        b.cyl((0,.2,.745),.13,.012,M['kh_wht'],32); b.cyl((0,.24,.75),.018,.3,M['kh_wht'],14); b.box((0,.225,1.14),(.86,.025,.38),M['r_blk']); b.box((0,-.12,.752),(.43,.13,.014),M['r_wht']); b.box((.34,-.12,.752),(.06,.1,.02),M['r_wht'])
    inst(R,'kh_desk',g,x,y,.02,rot,smooth=False); c,s=math.cos(rot),math.sin(rot); T=lambda a,q:(x+a*c-q*s,y+a*s+q*c); I.scr(R.F,(*T(0,.21),1.16),.83,.35,'kihasa_scr1' if i%2 else 'kihasa_scr2',rot+math.pi,e=.9,frame_=False); ochair(R,*T(.05,-.68),rot+.3*(-1)**i)
    place('potted_plant_04' if i%2 else 'ceramic_vase_04',R.F,*T(.74,.1),.765,i); part(R,'office_notepads',('_a4_stack',),*T(-.6,-.1),.765,rot+.3)
# ---------- 2 스마트 돌봄 주거 실험실 ----------
def still(n):
    """배경의 작은 팔은 첫 장 자세로 세워 둔다"""
    k,B,a=I.ANIM.pop(n); bpy.data.objects[n].matrix_world=B@R4((math.pi if 2<a[0]<3 else 0)+.55*math.sin(I.T0*1.1+a[0]),4,'Z')
# 동작(10초): 돌봄 로봇이 식탁으로 다가가 몸을 숙여 찻잔을 자리 앞에 놓고, 고개 숙여 인사한 뒤 제자리로 돌아온다
HOME=(24.75,8.35,rad(62)); SERVE=(23.68,7.55,rad(64.2)); TT=.73      # 자리와 방향(로컬 +y 가 앞), 식탁 윗면(로봇 기준 높이)
CUP0=Vector((.085,.435,.803)); CUP1=Vector((.265,.555,TT)); GRIP=Vector((.050,-.052,.075)); RIM=Vector((.17,.345,.74))
def bot(x):
    """시각 → (자리, 몸 숙임, 고개 숙임, 고개 돌림, 오른손 자리, 찻잔 자리)"""
    u=ramp(x,.35,2.75)-ramp(x,6.95,9.35); c_=(24.36,7.22); px=[(1-u)**2*a+2*u*(1-u)*c+u*u*b for a,c,b in zip(HOME,c_,SERVE)]+[HOME[2]+(SERVE[2]-HOME[2])*u]; px[2]+=rad(46 if x<5 else 12)*math.sin(math.pi*u**.8)*(1-.45*u)          # 식탁 앞에서는 곧게 다가가고 곧게 물러난다
    lean=rad(8.5)*(ramp(x,2.6,3.5)-ramp(x,4.75,5.6))+rad(7)*(ramp(x,5.65,6.1)-ramp(x,6.35,6.85)); nod=rad(18)*(ramp(x,2.5,3.3)-ramp(x,4.8,5.5))+rad(26)*(ramp(x,5.65,6.1)-ramp(x,6.35,6.85)); yaw=-rad(12)*(ramp(x,2.5,3.3)-ramp(x,4.8,5.5))
    h=Vector(lerpk(x,[(a,tuple(b)) for a,b in((2.45,RIM),(3.3,CUP0+GRIP),(3.5,CUP0+GRIP),(4.55,CUP1+GRIP),(4.72,CUP1+GRIP),(5.6,RIM))]))
    for a,b,k,z in((2.45,3.3,.8,.06),(3.5,4.55,1.6,.115),(4.72,5.6,.7,.06)): h.z+=z*math.sin(math.pi*ramp(x,a,b)**k)               # 포물선으로 들어 옮긴다
    c=CUP0 if x<3.5 else h-GRIP if x<4.7 else CUP1; return px,lean,nod,yaw,h,c
def robot(R):
    """돌봄 로봇: 유광 셸 + 검은 유리 얼굴 + 이동 바퀴 받침. 허리·목·어깨·팔꿈치가 움직인다"""
    w,k,q=M['kh_wht'],M['kh_rub'],M['kh_sagel']; F=R.F; UL,FL=.235,.30
    def piece(name,b,fn,gl=False,bev=.002): o=b.obj('kh_robot_'+name,bev,True); o.matrix_world=F; o['lg']='glow' if gl else 'int'; move(o,1,fn); return o
    base=lambda x:(lambda p:T4((p[0],p[1],.1))@R4(p[2],4,'Z'))(bot(x)[0]); PV=T4((0,0,.42)); tors=lambda x:base(x)@PV@R4(-bot(x)[1],4,'X')@PV.inverted(); NK=T4((0,-.01,1.05)); head=lambda x:tors(x)@NK@R4(bot(x)[3],4,'Z')@R4(-bot(x)[2],4,'X')@NK.inverted()
    b=MB(); g=MB(); b.lathe((0,0,0),[(.001,.025),(.245,.025),(.262,.05),(.262,.11),(.235,.165),(.16,.2),(.12,.24)],k,48); b.lathe((0,0,0),[(.264,.112),(.268,.13),(.24,.175),(.165,.21),(.125,.25),(.112,.33),(.118,.42)],w,48); g.lathe((0,0,0),[(.263,.098),(.27,.104),(.27,.112),(.263,.118)],M['kh_leds'],64); b.sph((0,0,.42),.112,q,24); piece('base',b,base); piece('baseg',g,base,True,0)
    b=MB(); g=MB(); b.lathe((0,0,0),[(.118,.42),(.122,.425),(.122,.5),(.118,.505)],q,48); b.lathe((0,-.01,0),[(.118,.5),(.15,.56),(.185,.66),(.198,.77),(.19,.87),(.16,.95),(.11,1.0),(.062,1.02),(.055,1.05)],w,56); b.lathe((0,-.01,0),[(.056,1.02),(.056,1.09)],k,32); b.b(-.075,.075,.165,.186,.735,.84,M['kh_visor']); g.b(-.05,.05,.1865,.188,.78,.79,M['kh_eye']); [b.sph((a*.205,0,.89),.07,w,16) for a in(-1,1)]; piece('torso',b,tors); piece('torsog',g,tors,True,0)
    b=MB(); g=MB(); b.sph((0,.0,1.21),.165,w,28,.86); b.sph((0,.022,1.212),.152,M['kh_visor'],28,.80); [g.sph((a*.052,.166,1.225),.017,M['kh_eye'],10,1.5) for a in(-1,1)]; [b.cyl((a*.15,0,1.21),.05,.022,q,28,axis=Vector((a,0,0))) for a in(-1,1)]; piece('head',b,head); piece('headg',g,head,True,0)
    def arm_(x,a):
        """어깨·팔꿈치·손 자리(층 로컬). 손 목표는 늘 받침 기준이라 몸을 숙여도 쟁반은 수평이다"""
        p,lean,_,_,h,_=bot(x); Bm=base(x); S=PV@R4(-lean,4,'X')@PV.inverted()@Vector((a*.205,0,.89)); H=h if a>0 else Vector((-RIM.x,RIM.y,RIM.z)); d=H-S; n=min(d.length,(UL+FL)*.999); u=d.normalized(); H=S+u*n; c=(UL*UL+n*n-FL*FL)/(2*UL*n); w_=(ramp(x,2.35,2.75)-ramp(x,5.0,5.6)) if a>0 else 0.; pole=Vector((a*(.75+.25*w_),-.25,-.75+.72*w_)); v=(pole-u*pole.dot(u)).normalized(); E=S+u*UL*c+v*UL*math.sqrt(max(0,1-c*c)); return [Bm@q_ for q_ in(S,E,H)]
    bone=lambda p,q_:T4(p)@(q_-p).to_track_quat('Z','Y').to_matrix().to_4x4()
    for a in(-1,1):
        t='R' if a>0 else 'L'; b=MB(); b.cyl((0,0,0),.046,UL,w,24); piece('ua'+t,b,lambda x,a=a:(lambda A:bone(A[0],A[1]))(arm_(x,a))); b=MB(); b.sph((0,0,0),.054,q,16); b.cyl((0,0,0),.043,FL,w,24,.037); piece('fa'+t,b,lambda x,a=a:(lambda A:bone(A[1],A[2]))(arm_(x,a)))
        b=MB(); b.sph((0,0,0),.046,k,14); b.rod((0,0,0),(-a*.040,.055,.03),.017,k,12); b.rod((0,0,.01),(-a*.052,.028,.036),.014,k,12); piece('hd'+t,b,lambda x,a=a:T4(arm_(x,a)[2])@R4(bot(x)[0][2],4,'Z'))
    b=MB(); b.cyl((0,.458,.772),.19,.014,M['kh_oak'],48); b.lathe((0,.458,.772),[(.19,0),(.2,.002),(.2,.03),(.19,.03)],M['kh_oak'],48); b.lathe((-.07,.468,.788),[(.001,0),(.045,0),(.062,.03),(.066,.06),(.060,.06),(.050,.03),(.001,.012)],M['kh_marb'],28); piece('tray',b,base)
    glaze=mat('kh_cup','#ec6f58',.18,coat=.8)
    for i in range(2):                                   # 찻잔: 놓인 잔이 식탁에서 사라지는 동안 새 잔이 쟁반에 나타난다
        b=MB(); b.lathe((0,0,0),[(.001,.006),(.05,.006),(.066,.012),(.064,.016),(.03,.010),(.001,.010)],M['kh_marb'],36); b.lathe((0,0,.010),[(.001,0),(.026,0),(.030,.006),(.041,.045),(.043,.074),(.039,.074),(.036,.046),(.001,.040)],glaze,36); grow=(lambda x:1-ramp(x,9.2,9.65)) if i==0 else (lambda x:ramp(x,9.4,9.85)); show=(lambda x:x<9.99) if i==0 else (lambda x:9.4<x)
        piece(f'cup{i}',b,(lambda x,g_=grow:(base(x)@T4(bot(x)[5]) if x<4.7 else base(5.)@T4(CUP1))@Matrix.Scale(max(g_(x),1e-4),4)) if i==0 else (lambda x,g_=grow:base(x)@T4(CUP0)@Matrix.Scale(max(g_(x) if x>1 else 0,1e-4),4)),bev=0)
def bed(R,x,y,rot):
    """등판이 올라간 돌봄 침대. 로컬 +x 가 머리 쪽"""
    F=R.F@Matrix.Translation((x,y,.1))@Matrix.Rotation(rot,4,'Z'); b=MB(); c=MB(); W=.5
    for sx in(.25,1.8):
        for sy in(-.4,.4): b.cyl((sx,sy-.02,.06),.06,.04,M['kh_rub'],24,axis=Vector((0,1,0))); b.rod((sx,sy,.1),(sx,sy,.2),.018,M['kh_chr'],10)
    b.b(.12,1.95,-.42,.42,.2,.27,M['kh_wht']); [b.b(q-.1,q+.1,-.2,.2,.27,.42,M['kh_wht']) for q in(.55,1.5)]; b.b(0,2.06,-W,W,.42,.47,M['kh_wht']); [b.b(.02,2.04,s*W-.02,s*W+.02,.37,.52,M['kh_oak']) for s in(-1,1)]
    def panel(xx,z0,z1,q):
        n=40; P=[(-W-.02,z0),(W+.02,z0)]+[((W+.02)*math.copysign(abs(math.cos(a))**.4,math.cos(a)),z1-q+q*abs(math.sin(a))**.6) for a in np.linspace(0,math.pi,n)]; c.add([(xx-.018,*p) for p in P]+[(xx+.018,*p) for p in P],[tuple(range(len(P)))[::-1],tuple(range(len(P),2*len(P)))]+[(i,(i+1)%len(P),(i+1)%len(P)+len(P),i+len(P)) for i in range(len(P))],M['kh_oakx'])
    panel(2.09,.25,1.12,.3); panel(-.04,.25,.78,.2)
    prof=smoothp([(0,0,.49),(.4,0,.5),(.78,0,.56),(1.05,0,.49),(1.3,0,.58),(1.65,0,.78),(2.0,0,.95)],50); th=.15; G=[]
    for i,p in enumerate(prof):
        d=(prof[min(i+1,50)]-prof[max(i-1,0)]).normalized(); n=Vector((-d.z,0,d.x)); e=.03; G.append([tuple(p+n*h+Vector((0,w,0))) for w,h in((-W+.04,0),(-W+.02,.02),(-W+.02,th-e),(-W+.03,th-.01),(-W+.05,th),(-.2,th),(.2,th),(W-.05,th),(W-.03,th-.01),(W-.02,th-e),(W-.02,.02),(W-.04,0))])
    grid(F,'kh_matt',G,'kh_linen',closev=True); r=R_(3)
    top=lambda i:(lambda d:prof[i]+Vector((-d.z,0,d.x))*(th+.012))((prof[min(i+1,50)]-prof[max(i-1,0)]).normalized())
    G=[];G2=[]
    for i in np.linspace(0,33,90):
        k=int(i); f=i-k; p=top(k)*(1-f)+top(k+1)*f; row=[]
        for j in range(61):
            v=(j/60*2-1)*.86; a=abs(v); s=math.copysign(1,v); w=noise.noise(Vector((p.x*3.2,v*2.6,1.7)))*.028+noise.noise(Vector((p.x*8,v*6.5,4)))*.012; puff=.045*(1-ss((a-.3)/.25))
            if a<W-.03: q=(p.x+w*.4,v,p.z+puff+abs(w)*1.1)
            else: h=a-(W-.03); q=(p.x+w*.6,s*(W-.03+.05*math.sin(min(h/.09,1)*1.5708)+.03*math.sin(p.x*17+s)*ss(h/.3)+w*.6),p.z+abs(w)-max(0,h-.045)*1.0)
            row.append(q)
        G.append(row)
    grid(F,'kh_duv',G,'kh_duvet',flip=True,sharp=180); G2=[[(q[0]+.0,q[1]*1.004,q[2]+.016) for q in row] for row in G[-22:]]; grid(F,'kh_fold',G2,'kh_linen',flip=True,sharp=180)
    G=[]; hd=prof[46]; dr=(prof[50]-prof[42]).normalized(); nn=Vector((-dr.z,0,dr.x))         # 베개
    for i in range(33):
        a=i/32*math.pi; row=[]
        for j in range(48): t=j/48*TAU; sp=lambda v,e:math.copysign(abs(v)**e,v); q=dr*(.2*sp(math.cos(a),.5)) +Vector((0,1,0))*(.34*sp(math.sin(a),.6)*sp(math.cos(t),.55))+nn*(.085*math.sin(a)*math.sin(t)*(1+.15*noise.noise(Vector((i*.3,j*.2,0))))); row.append(tuple(hd-dr*.03+nn*(th+.075)+q))
        G.append(row)
    grid(F,'kh_pil',G,'kh_linen',closev=True,sharp=180)
    for s in(-1,1): tube(F,'kh_rail',smoothp([(1.12,s*.545,.5),(1.12,s*.545,.8),(1.2,s*.545,.9),(1.7,s*.545,.98),(1.8,s*.545,.9),(1.8,s*.545,.5)],50),.014,'kh_wht'); [b.rod((q,s*.545,.55),(q,s*.545,.92+(q-1.2)*.1),.007,M['kh_wht'],8) for q in(1.28,1.45,1.62)]
    o=b.obj('kh_bed',.006); o.matrix_world=F; o=c.obj('kh_bedp',.006); o.matrix_world=F; return F
def room2(R):
    F=R.F; b=R.mb(); s=R.mb(); g=R.mb(); r=R_(8); cx,cy=C2; WI=.72
    # 문턱 없는 집 바닥: 가장자리는 완만한 경사
    P0,P1=ell(27.2,5.75,7.35,4.95),ell(27.2,5.75,6.85,4.5); m=MB(); n=len(P0); m.add([(*p,.021) for p in P0]+[(*p,.1) for p in P1],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(n,2*n))],M['kh_deck']); R.out(m,'kh_deck',0)
    tube(F,'kh_dled',[(*p,.024) for p in ell(27.2,5.75,7.39,4.99)],.012,'kh_ledp',True,8,True)
    # 배 늑골처럼 벽에서 천장으로 휘어 오르는 목재 리브
    def rib(b):
        c=[(WI,0)]+[(WI,z) for z in np.linspace(.2,1.75,8)]+[(WI+1.45-1.45*math.cos(a),1.75+1.45*math.sin(a)) for a in np.linspace(.08,1.5,16)]+[(y,3.2+.02*(y-2.2)) for y in np.linspace(2.5,10.5,18)]; n=len(c); A=[];B=[]
        for i,p in enumerate(c):
            q,w=c[max(i-1,0)],c[min(i+1,n-1)]; d=Vector((w[0]-q[0],w[1]-q[1])).normalized(); nn=Vector((d.y,-d.x)); t=i/(n-1); h=.13+.2*math.exp(-((i-16)/6.5)**2)-.05*ss((i-24)/18); A.append(Vector(p)-nn*.14); B.append(Vector(p)+nn*h)
        L=[tuple(q) for q in A]+[tuple(q) for q in B[::-1]]; k=len(L); T=.034; v=[(-T,*q) for q in L]+[(T,*q) for q in L]; f=[(i,i+k,(i+1)%k+k,(i+1)%k) for i in range(k)]
        for i in range(n-1): j=k-1-i; f+=[(i,i+1,j-1,j),(j+k,j-1+k,i+1+k,i+k)]
        b.add(v,f,M['kh_oak'])
    X_=np.arange(18.75,35.7,.8)
    for x in X_: inst(R,'kh_ribw',rib,x,0,.02,0,smooth=True,bevel=.007)
    for i,x in enumerate(X_[:-1]+.4):
        b.b(x-.36,x+.36,1.9,10.5,3.5,3.53,M['kh_ceil'])
        if i%2==0: g.b(x-.012,x+.012,2.6,10.3,3.485,3.5,M['kh_led']); dlight(R,x,6.4,3.47,.1,7.6,60,(1,.97,.93))
    # 둥근 집 벽: 분홍 안쪽, 세이지 바깥, 아치문 둘 + 아치창 둘
    arcwall(R,'kh_home',(cx,cy),3.5,.17,2.5,-172,58,[(-140,14,.1,1.45),(-92,10,.85,1.35),(-62,10,.85,1.35),(24,13,.1,1.45)],'kh_pink','kh_sage')
    a=np.linspace(-172,58,150); tube(F,'kh_hled',[(cx+3.585*math.cos(rad(q)),cy+3.585*math.sin(rad(q)),2.508) for q in a],.011,'kh_ledp',True,8)
    for q in(-150,-100,-50,-5,45): R.glow(cx+3.1*math.cos(rad(q)),cy+3.1*math.sin(rad(q)),2.56,1.1,.25,16,(1,.8,.66),rad(q)+1.5708,True)
    # 하루 주기 원반 조명 + 침대
    am=rad(-20); q=3.4; cz=1.72; D=.86; v=[(cx+q*math.cos(am),cy+q*math.sin(am),cz)]; e=Vector((-math.sin(am),math.cos(am),0)); ring=[]; f=[]; uv=[]; K=[0,.3,.6,.85,1]
    V=[tuple(Vector(v[0])+e*D*k*math.cos(i*TAU/72)+Vector((0,0,D*k*math.sin(i*TAU/72)))) for k in K for i in range(72)]
    for k in range(4):
        for i in range(72): j=(i+1)%72; f.append((k*72+i,k*72+72+i,k*72+72+j,k*72+j)); uv+=[(K[k],0),(K[k+1],0),(K[k+1],0),(K[k],0)]
    mesh(F,'kh_moon',V,f,uv,None,['kh_moon'],glow=True); L=Matrix.Translation(v[0])@Matrix.Rotation(am-math.pi/2,4,'Z')@Matrix.Rotation(math.pi/2,4,'X'); m=MB(F@L); m.lathe((0,0,0),[(D-.005,-.03),(D-.005,.03),(D+.03,.03),(D+.03,-.07)],M['kh_brass'],96); m.obj('kh_moonr',0,True)
    R.glow(cx+2.9*math.cos(am),cy+2.9*math.sin(am),1.75,1.5,1.5,20,(1,.72,.56)).matrix_world=F@Matrix.Translation((cx+3.2*math.cos(am),cy+3.2*math.sin(am),1.75))@Vector((-math.cos(am),-math.sin(am),0)).to_track_quat('-Z','Y').to_matrix().to_4x4()
    bx,by=cx+1.05*math.cos(am),cy+1.05*math.sin(am); bed(R,bx,by,am); o=lambda u,w:(bx+u*math.cos(am)-w*math.sin(am),by+u*math.sin(am)+w*math.cos(am))
    for w in(-.95,.95):
        x,y=o(1.75,w); s.cyl((x,y,.1),.17,.02,M['kh_brass'],32); s.cyl((x,y,.12),.016,.42,M['kh_brass'],12); s.cyl((x,y,.54),.23,.03,M['kh_marb'],48)
    x,y=o(1.75,-.95); place('ceramic_vase_02',F,x,y,.57,0,.8); x,y=o(1.75,.95); g.sph((x,y,.75),.085,M['kh_led'],16); s.cyl((x,y,.57),.05,.1,M['kh_brass'],24); x,y=o(.6,.15); m=MB(); m.b(-1.7,1.7,-1.5,1.5,0,.014,M['kh_rug']); c_=m.obj('kh_rug2',.004); c_.matrix_world=F@Matrix.Translation((x,y,.1))@Matrix.Rotation(am,4,'Z')
    for a,z,sc in((-48,1.55,.0),(2,1.62,1.),(9.5,1.38,.8),(9.5,1.8,.7)):
        if sc: q=C2[0]+3.46*math.cos(rad(a)),C2[1]+3.46*math.sin(rad(a)); s.box((*q,z),(.5*sc,.03,.62*sc),M['kh_oak'],rad(a)-1.5708); s.box((q[0]-.018*math.cos(rad(a)),q[1]-.018*math.sin(rad(a)),z),(.44*sc,.012,.56*sc),M['kh_linen'],rad(a)-1.5708); s.cyl((q[0]-.03*math.cos(rad(a)),q[1]-.03*math.sin(rad(a)),z+.04),.12*sc,.004,M[['kh_boucp','kh_sagel','kh_brass'][int(sc*10)%3]],32,axis=Vector((-math.cos(rad(a)),-math.sin(rad(a)),0)))
    # 천장 곡선 레일 + 이동 리프트
    P=smoothp([(*o(1.5,0),2.86),(*o(.2,.2),2.86),(26.9,6.9,2.86),(25.2,7.2,2.86),(23.7,6.2,2.86),(22.9,4.6,2.86)],90); Q=[Vector((0,0,-1))]*len(P); ribbon(F,'kh_rail',P,Q,[.075]*len(P),[.35+.3*i/90 for i in range(91)],.05,.022,metal='kh_wht')
    for i in range(4,91,14): s.rod(P[i]+Vector((0,0,.02)),P[i]+Vector((0,0,.36)),.009,M['kh_wht'],10)
    p=P[69]; s.box((p.x,p.y,2.74),(.34,.2,.15),M['kh_wht'],.6); s.box((p.x,p.y,2.665),(.28,.15,.01),M['kh_visor'],.6); s.rod((p.x,p.y,2.66),(p.x,p.y,2.05),.006,M['kh_rub'],8); H=[(p.x+.3*math.cos(.6)*k,p.y+.3*math.sin(.6)*k,2.0) for k in(-1,1)]; tube(F,'kh_sprd',smoothp([H[0],(p.x,p.y,2.08),H[1]],20),.017,'kh_chr')
    G=[]                                                    # 천 슬링
    for i in range(25):
        u=i/24*2-1; row=[]
        for j in range(13): w=j/12*2-1; row.append((p.x+(.3*u)*math.cos(.6)-w*.24*math.sin(.6)*(1-.3*abs(u)),p.y+(.3*u)*math.sin(.6)+w*.24*math.cos(.6)*(1-.3*abs(u)),1.28+.72*abs(u)**2.6+.05*w*w+.012*math.sin(9*w+5*u)))
        G.append(row)
    grid(F,'kh_sling',G,'kh_boucs',sharp=180); robot(R); place('wheelchair_01',F,30.0,7.35,.1,rad(-110))
    for i,(x,y) in enumerate(smoothp([(*o(.3,.95),0),(27.2,7.0,0),(28.8,7.3,0),(31.0,7.55,0),(32.6,7.7,0)],30)[k][:2] for k in range(31)): g.cyl((x,y,.1),.017,.004,M['kh_leds'],14)
    # 부엌: 부채꼴 조리대(세로 골 참나무), 대리석 상판, 다관절 팔
    K=(21.7,2.2); arcbox(F,'kh_isl',K,1.15,1.78,.14,.9,15,165,'kh_oak',.01); arcbox(F,'kh_islt',K,1.02,1.98,.9,.945,12,168,'kh_marb',.014); arcbox(F,'kh_isll',K,1.75,1.76,.105,.135,16,164,'kh_led',.002,True)
    for a in np.linspace(16,164,78): s.cyl((K[0]+1.785*math.cos(rad(a)),K[1]+1.785*math.sin(rad(a)),.14),.022,.75,M['kh_oak'],8)
    arm(R,'kh_arm0',K[0]+1.45*math.cos(rad(60)),K[1]+1.45*math.sin(rad(60)),.945,2.4,1.1); still('kh_arm0'); T=lambda a,q=1.5:(K[0]+q*math.cos(rad(a)),K[1]+q*math.sin(rad(a)))
    for k,a,z,sc in(('wooden_bowl_01',100,.947,1.3),('food_apple_01',98,1.0,1),('food_apple_01',103,1.0,1),('food_lime_01',100,1.03,1),('wooden_cutting_board',145,.947,1),('jug_01',34,.947,1.2)): place(k,F,*T(a),z,a,sc)
    for a in(45,80,115): x,y=T(a,2.42); stool(R,x,y,.1)
    for a in(50,90,130): x,y=T(a,1.5); s.lathe((x,y,1.98),[(.012,.3),(.05,.28),(.17,.12),(.19,.0),(.18,.0),(.16,.11),(.03,.26)],M['kh_sagel'],40); g.sph((x,y,2.03),.06,M['kh_core'],12); s.rod((x,y,2.27),(x,y,3.4),.005,M['kh_brass'],6); R.spot((x,y,2.0),(x,y,.9),16,95)
    tea(R,*T(125),.947,.6,1.1); b.b(19.0,24.2,.75,1.32,.12,.86,M['kh_wht']); b.b(18.95,24.25,.72,1.35,.86,.9,M['kh_marb']); [b.b(x,x+.006,1.32,1.325,.14,.84,M['r_dark']) for x in np.arange(19.6,24.1,.6)]; tube(F,'kh_tap',smoothp([(21.6,.82,.9),(21.6,.82,1.2),(21.6,.92,1.27),(21.6,1.06,1.22),(21.6,1.07,1.12)],30),.013,'kh_brass')
    place('ceramic_vase_01',F,19.5,1.0,.9); place('potted_plant_02',F,23.4,1.0,.98,1,.8); place('ceramic_vase_04',F,20.2,1.0,.9); place('jug_01',F,22.4,1.0,.9,1)
    x,y=22.75,8.0; s.cyl((x,y,.8),.62,.03,M['kh_oak'],72); s.lathe((x,y,.1),[(.34,0),(.33,.015),(.09,.05),(.05,.2),(.05,.55),(.12,.68),(.2,.7)],M['kh_brass'],48); tea(R,x-.1,y+.05,.83,.4,1.1); place('wooden_bowl_01',F,x+.13,y-.38,.83,0,1.); place('food_apple_01',F,x+.10,y-.38,.88); place('food_lime_01',F,x+.18,y-.35,.88); place('ceramic_vase_04',F,x-.32,y-.28,.83,0,.8)
    for a in(.3,2.2,4.3): chair(R,x+.82*math.cos(a),y+.82*math.sin(a),.1,a+math.pi/2,'kh_boucle')
    s.lathe((x,y,1.95),[(.012,.3),(.06,.28),(.26,.1),(.29,.0),(.28,.0),(.25,.09),(.03,.26)],M['kh_boucp'],48); g.sph((x,y,2.0),.07,M['kh_core'],12); s.rod((x,y,2.24),(x,y,3.3),.005,M['kh_brass'],6); R.spot((x,y,1.98),(x,y,.8),18,100)
    # 뒤쪽 거실: 하루 리듬 화면
    ledwall(F,35.9,1.3,10.3,.75,2.95,'kihasa_day',1.35); b.b(35.885,35.91,1.24,10.36,.69,3.01,M['kh_brass']); b.b(35.5,35.88,1.0,10.6,.1,.52,M['kh_oak'])
    m=MB(); m.cyl((0,0,0),1.6,.014,M['kh_rug'],64); c_=m.obj('kh_rug3',.004); c_.matrix_world=F@Matrix.Translation((33.2,8.0,.045)); place('Rockingchair_01',F,33.0,9.0,-.02,2.5,1.05); place('mid_century_lounge_chair',F,33.6,6.9,.06,.5); s.cyl((34.3,8.2,.05),.018,.5,M['kh_brass'],14); s.cyl((34.3,8.2,.055),.17,.015,M['kh_brass'],32); s.cyl((34.3,8.2,.55),.27,.026,M['kh_marb'],48); tea(R,34.25,8.2,.576,1,.95)
    baffles(R,18.4,35.6,15.7,19.0,2.93,'kh_oakx',.22)
    # 왼쪽: 보조기기 시험대, 책상
    for i in range(3): scrdesk(R,20.6+i*2.3,17.2,0,i+1)
    b.b(27.4,34.4,18.5,19.3,.86,.91,M['kh_marb']); b.b(27.5,34.3,18.6,19.25,.1,.86,M['kh_sage'])
    for i,(k,x,sc) in enumerate((('wicker_basket_01',28,1.4),('classic_laptop',29.4,.6),('industrial_microscope',30.8,1),('ceramic_vase_03',31.6,1),('potted_plant_02',33.6,.8))): place(k,F,x,18.9,.92+(.08 if 'potted' in k else 0),0 if i else 1.57,sc)
    arm(R,'kh_arm1',32.5,18.9,.91,.4,1.2); still('kh_arm1')
    for z in(1.55,2.05): b.b(27.6,34.2,19.25,YW,z,z+.035,M['kh_oak']); g.b(27.7,34.1,19.3,19.32,z-.012,z,M['kh_led'])
    for i,x in enumerate(np.arange(28,34,.62)): place(['ceramic_vase_02','ceramic_vase_04','ceramic_vase_04','potted_plant_04','standing_picture_frame_01'][i%5],F,x,19.42,1.585 if i%2 else 2.085,0 if i%5!=4 else 3.14)
    place('wheelchair_01',F,26.2,18.6,.02,3.0); tree(R,18.9,18.6,'d',1.05); tree(R,35.0,17.2,'d',1.0,2); tree(R,35.2,10.9,'c',1.25,4); tree(R,18.9,1.6,'a',1.3,1,m='kh_sagel'); tree(R,31.5,1.5,'d',1.0,2); csofa(R,(27.5,8.05),1.42,52,128,'kh_boucs',z=.09); pouf(R,29.4,9.3,'kh_boucp',.27,.36,.09); s.cyl((27.4,8.6,.1),.2,.02,M['kh_brass'],40); s.cyl((27.4,8.6,.12),.018,.3,M['kh_brass'],14); s.cyl((27.4,8.6,.42),.36,.028,M['kh_marb'],56); tea(R,27.35,8.6,.448,.3)
    for i in range(4): books(R,28.4+i*1.6,19.4,1.585,0,i*11,9)
    for q0,q1,m in((0,1,'kh_in1'),): bandin(R,[(18,13.0),(21.5,12.4),(25,11.75),(30,11.75),(33,12.4),(36,13)],(1.5,1.5),m); bandin(R,[(18,14.1),(22,13.8),(27,13.3),(31,13.4),(36,14.1)],(.5,.5),'kh_in2')
    wash(R,27,6,15,7,130,2.7); wash(R,27,15,16,7,110); [dlight(R,x,12.4,ZC-.02,3,.5,34*1.2) for x in(21,27,33)]; [dlight(R,x,17.2,ZC-.02,4,.5,50*1.2) for x in(22,30)]
    # 동선 천장 + 이어지는 리본
    ceil_flat(R,18,36,10.75,YW,ZC); b.b(18,36,10.7,10.78,ZC-.02,3.6,M['kh_ceil']); lightline(R,18.4,35.6,15.3); lightline(R,18.6,35.4,17.6); g.b(18.1,35.9,10.66,10.69,ZC+.02,ZC+.05,M['kh_led']); b.b(18,36,.1,10.75,3.56,3.6,M['r_dark']); b.b(18,36,.1,1.9,3.5,3.53,M['kh_ceil'])
    X_=np.linspace(17.7,36.3,120); ribbon(F,'kh_life2',[(x,13+.22*math.sin((x-18)/18*TAU),2.93) for x in X_],[Vector((0,0,-1))]*120,[.38]*120,[1-.55*i/119 for i in range(120)])
    sunin(R,18.6,35.4); R.spot((23.4,10.4,3.2),(24.7,8.0,.9),45,40); R.spot((26.5,9.8,3.2),(*o(1,0),.7),70,42); R.spot((30,10,3.2),(29.3,8.1,.5),35,36); R.out(b,'kh2',.004); R.out(s,'kh2s',0,True); R.out(g,'kh2g',0,True,glow=True)
# ---------- 3 인구 구조 조각 ----------
def popdata():
    from PIL import Image
    return np.asarray(Image.open(I.TX+'kihasa_popdata.png')).astype(float).reshape(2,101,116)*16
# 동작(12초): 지금(2026년, 항아리형)의 층이 아래부터 차례로 1960년의 피라미드형으로 돌아갔다가, 해가 흐르면서 종형(1990년)을 지나 다시 지금이 된다. 화면의 세로줄은 그 해의 자리
YR=[(0,66.),(.3,66.),(3.6,0.),(4.2,0.),(6.9,30.),(7.4,30.),(10.8,66.),(20,66.)]
year=lambda x:lerpk(x,[(a,(b,)) for a,b in YR])[0]
def popmix(Y,x):
    """해마다의 너비 비율 Y 에서 시각 x 의 값. 되돌아갈 때는 두 모양 사이를 바로 잇고, 흐를 때는 해마다의 실제 값을 따라간다"""
    if x<3.6: u=ramp(x,.3,3.6); return Y[66]+(Y[0]-Y[66])*u
    y=year(x); i=min(int(y),114); return Y[i]+(Y[i+1]-Y[i])*(y-i)
def room3(R):
    F=R.F; b=R.mb(); s=R.mb(); g=R.mb(); cx,cy=C3; r=R_(4); A=popdata(); mx=A[:,:,66].max(); A2=A.copy(); A2[:,80:,:40]=A[:,79:80,:40]*np.exp(-(np.arange(21)+1)/5.5)[None,:,None]       # 1999년까지는 80세 이상이 합계뿐이라 완만한 꼬리로 잇는다
    ST=['#ffd9b0','#ffb184','#f5785f','#dc4a6c','#a83c86']; SM=['#ecebb8','#c2d99c','#80bf93','#469b90','#34748f']; z0,z1=.56,3.2
    zgrad('kh_pf',ST,z0,z1,.16,.45); zgrad('kh_pfe',ST,z0,z1,.42); zgrad('kh_pm',SM,z0,z1,.16,.45); zgrad('kh_pme',SM,z0,z1,.46); [nofloor(M[k_]) for k_ in('kh_pf','kh_pfe','kh_pm','kh_pme')]
    # 2026년 인구 1세별 → 두 살 묶음 원판 51장. 왼쪽 남, 오른쪽 여
    vd=math.atan2(cy-12.9,cx-38.2)+.22; n=64; pz=(z1-z0)/51
    for k in range(51):
        z=z0+k*pz
        for sx,(q,mf,me) in enumerate((('m','kh_pm','kh_pme'),('f','kh_pf','kh_pfe'))):
            rr=1.62*A[sx,2*k:2*k+2,66].mean()/mx; rr=max(rr,.05); sg=1 if sx==0 else -1; a0=vd; P=[(cx+rr*math.cos(a0+sg*(i/n*math.pi))+.006*sg*math.cos(a0+1.5708),cy+rr*math.sin(a0+sg*(i/n*math.pi))+.006*sg*math.sin(a0+1.5708)) for i in range(n+1)]
            if sg<0: P=P[::-1]
            c=MB(); N=len(P); v=[(*p,z) for p in P]+[(*p,z+pz*.38) for p in P]; c.add(v,[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)],M[me]); c.add(v,[tuple(range(N,2*N)),tuple(range(N-1,-1,-1))],M[mf]); o=c.obj('kh_pop'); o['lg']='glow'; o.matrix_world=F; Y_=[max(1.62*q_/mx,.05)/rr for q_ in A2[sx,2*k:2*k+2].mean(0)]; move(o,2,lambda x,k=k,Y_=Y_:(lambda q_:T4((cx,cy,0))@Matrix.Diagonal((q_,q_,1,1))@T4((-cx,-cy,0)))(popmix(Y_,x-k/51*.75)))
    g.cyl((cx,cy,.45),.016,z1-.46,M['kh_led'],24); [s.rod((cx+.16*math.cos(a),cy+.16*math.sin(a),.4),(cx+.16*math.cos(a),cy+.16*math.sin(a),z1-.35),.006,M['kh_brass'],8) for a in(vd+.8,vd-.8,vd+2.3,vd-2.3)]
    s.lathe((cx,cy,0),[(1.02,.021),(1.02,.40),(1.0,.43),(.9,.44),(.001,.44)],M['kh_marb'],128); s.lathe((cx,cy,0),[(.9,.44),(.9,.455),(.86,.455),(.86,.44)],M['kh_brass'],96); g.lathe((cx,cy,0),[(1.03,.024),(1.06,.024),(1.06,.05),(1.03,.05)],M['kh_ledp'],128)
    for q in(1.9,2.7,3.5): s.lathe((cx,cy,0),[(q,.0205),(q,.0225),(q+.03,.0225),(q+.03,.0205)],M['kh_brass'],160)
    g.lathe((cx,cy,0),[(3.62,.0205),(3.62,.0235),(3.66,.0235),(3.66,.0205)],M['kh_ledp'],160)
    # 원형 극장: 인구 지도 곡면 화면(왼쪽 1960 → 오른쪽 2075) + 계단 좌대
    a0,a1=30,-96; RL=5.32; zl,zh=1.02,2.98; arcwall(R,'kh_apse',(cx,cy),RL+.05,.18,ZC+.02,a1-1.5,a0+1.5,(),'kh_rose','kh_plas','kh_brass')
    m=mat('kh_lex','#050505',.22); N,p=nt(m); t=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeUVMap').outputs[0]); t.image=bpy.data.images.load(I.TX+'kihasa_lexis.jpg',check_existing=True); N.t.links.new(t.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=1.25
    G=[[(cx+RL*math.cos(rad(a)),cy+RL*math.sin(rad(a)),z) for z in(zl,zh)] for a in np.linspace(a0,a1,120)]; grid(F,'kh_lexw',G,'kh_lex',uv=True,glow=True)
    m=mat('kh_mark','#fff3e2',.5,emit=4.5); b_=MB(); b_.b(RL-.045,RL-.030,-.012,.012,zl,zh,m); b_.b(RL-.055,RL-.02,-.05,.05,zl-.035,zl-.005,M['kh_brass']); b_.b(RL-.055,RL-.02,-.05,.05,zh+.005,zh+.035,M['kh_brass']); o=b_.obj('kh_mark'); o['lg']='glow'; o.visible_glossy=o.visible_diffuse=False; o.matrix_world=F@T4((cx,cy,0)); move(o,2,lambda x:R4(rad(a0+(a1-a0)*year(x)/115),4,'Z'))
    for z in(zl-.02,zh+.02): tube(F,'kh_lexr',[(cx+(RL-.01)*math.cos(rad(a)),cy+(RL-.01)*math.sin(rad(a)),z) for a in np.linspace(a0,a1,120)],.016,'kh_brass')
    arcbox(F,'kh_t1',C3,4.52,5.33,.02,.52,a1,a0,'kh_sage',.03); arcbox(F,'kh_t2',C3,3.95,4.52,.02,.27,a1,a0,'kh_sage',.03)
    for q,z in((4.53,.02),(3.96,.02)): arcbox(F,'kh_tl',C3,q-.03,q-.012,z if q<4 else .272,(z if q<4 else .272)+.02,a1,a0,'kh_ledp',.002,True)
    lathes=[]                                               # 5년 간격 작은 인구 조각 24개: 화면 아래 자기 연도 자리에 선다
    for i,yr in enumerate(range(1960,2076,5)):
        a=rad(a0+(a1-a0)*(yr-1960)/115*.965-2.2); x,y=cx+4.94*math.cos(a),cy+4.94*math.sin(a); T=A[:,:,yr-1960].sum(0); w=T.max(); mm=f'kh_yr{i%2}'
        if i<2: zgrad(mm,['#ffb9a0','#ffd9b0','#e9efc4','#a8d8bb'] if i==0 else ['#ff9f90','#ffc6a0','#fbe6bd','#b9dcae'],.6,1.06,.6,.12)
        s.cyl((x,y,.52),.17,.03,M['kh_marb'],40); s.cyl((x,y,.55),.172,.006,M['kh_brass'],40)
        for k in range(25): rr=.158*T[4*k:4*k+4].mean()/930e3; g.cyl((x,y,.575+k*.0185),max(rr,.006),.011,M[mm],28)
        g.cyl((x,y,.556),.005,.5,M['kh_core'],8)
    for i,a in enumerate((12,-6,-34,-60,-82)): x,y=cx+4.23*math.cos(rad(a)),cy+4.23*math.sin(rad(a)); m=MB(); m.cyl((0,0,0),.21,.05,M['kh_boucle' if i%2 else 'kh_duvet'],40); c_=m.obj('kh_cush',.02,True); c_.matrix_world=F@Matrix.Translation((x,y,.272))
    # 끝벽: 아치 서가
    for i,y in enumerate((10.1,16.4)):
        w=1.15 if i==0 else 2.3; xb=R.END-.12; n=30; A=[(-w,.02),(w,.02)]+[(w*math.cos(q),1.55+min(w,1.25)*math.sin(q)) for q in np.linspace(0,math.pi,n)]; N=len(A)
        for (r0,xa,xc,m) in((1.06,xb-.42,xb,'kh_oak'),): v=[(xa,y+u,z) for u,z in A]+[(xa,y+u*1.05,.02 if z<.03 else 1.55+(z-1.55)*1.05) for u,z in A]+[(xc,y+u,z) for u,z in A]+[(xc,y+u*1.05,.02 if z<.03 else 1.55+(z-1.55)*1.05) for u,z in A]; mesh(F,'kh_shf',v,[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(1,N)]+[(j,j+2*N,(j+1)%N+2*N,(j+1)%N) for j in range(N)]+[(j+N,(j+1)%N+N,(j+1)%N+3*N,j+3*N) for j in range(1,N)],None,None,[m],sharp=30)
        zgrad('kh_shb',['#e8a48c','#f0c4a4','#f3dcc2'],.1,2.8,.1); g.add([(xb-.01,y+u,z) for u,z in A],[tuple(range(N))[::-1]],M['kh_shb'])
        for k,z in enumerate((.1,.55,1.0,1.45,1.9,2.32)):
            h=w if z<1.55 else w*math.sqrt(max(0,1-((z-1.55)/min(w,1.25))**2)); s.b(xb-.4,xb-.02,y-h,y+h,z,z+.03,M['kh_oak']); g.b(xb-.06,xb-.045,y-h+.04,y+h-.04,z-.012,z,M['kh_led']); q=-h+.32
            while q<h-.25:
                nb=r.randrange(5,10)
                if r.random()<.75 and z<2.2: books(R,xb-.2,y+q,z+.03,1.5708,r.randrange(0,40),nb)
                else: place(r.choice(['ceramic_vase_02','ceramic_vase_04','potted_plant_04']),F,xb-.2,y+q,z+.03,q,.8)
                q+=.52
    # 조각 위를 도는 리본 고리
    P=[Vector((35.7,13,2.93))]; 
    for t in np.linspace(0,1,50)[1:]: a_,b_,c_,d_=Vector((35.7,13,2.93)),Vector((40.5,13,2.93)),Vector((cx-2.5,cy+4.6,2.9)),Vector((cx-2.5,cy,2.88)); u=1-t; P.append(Vector(u**3*a_+3*u*u*t*b_+3*u*t*t*c_+t**3*d_))
    for a in np.linspace(180,180+400,170)[1:]: P.append(Vector((cx+(2.5-.35*(a-180)/400)*math.cos(rad(a)),cy+(2.5-.35*(a-180)/400)*math.sin(rad(a)),2.88+.42*ss((a-180)/400))))
    ribbon(F,'kh_life3',P,[Vector((0,0,-1))]*len(P),[.38-.16*i/len(P) for i in range(len(P))],[.45-.45*i/len(P) for i in range(len(P))])
    for i in range(20,len(P),24): s.rod(P[i]+Vector((0,0,.02)),(P[i].x,P[i].y,3.5 if math.hypot(P[i].x-cx,P[i].y-cy)<3.2 else ZC),.0035,M['kh_chr'],6)
    baffles(R,36.4,52.2,15.7,19.0,2.93,'kh_oakx',.22)
    # 왼쪽 연구석, 끝벽
    for i in range(3): scrdesk(R,38.2+i*2.3,17.2,0,i)
    s.cyl((47.6,17.0,.71),1.0,.035,M['kh_oak'],72); s.lathe((47.6,17.0,.02),[(.4,0),(.38,.02),(.09,.1),(.06,.4),(.1,.62),(.3,.69)],M['kh_brass'],48)
    for i in range(5): a=i*TAU/5+.3; chair(R,47.6+1.2*math.cos(a),17+1.2*math.sin(a),.02,a+math.pi/2,'kh_boucp')
    place('potted_plant_04',F,47.6,17.1,.745,0,1.2); s.sph((47.6,17,2.15),.26,M['kh_bead'],24); g.sph((47.6,17,2.15),.1,M['kh_core'],14); s.rod((47.6,17,2.41),(47.6,17,ZC),.005,M['kh_brass'],6)
    b.b(36.4,52.2,YW-.05,YW-.012,.09,ZC,M['kh_oak']); [b.cyl((x,YW-.05,.09),.034,ZC-.09,M['kh_oak'],10) for x in np.arange(36.45,52.2,.074)]
    tree(R,37.2,18.5,'d',1.0); tree(R,44.9,18.6,'c',1.3,2); tree(R,51.4,17.6,'d',1.05,3); tree(R,37.4,1.5,'d',1.05,5); tree(R,38.9,1.2,'a',1.0,2,m='kh_sagel')
    for q0,q1,m in((3.7,4.1,'kh_in1'),(4.1,4.13,'kh_brass')): ringin(R,C3,q0,q1,m,45,248)
    bandin(R,[(36,13),(39.5,12.6),(42.5,11.2),(46,10.9),(49.5,12.0),(52.4,13.2)],(1.5,.8),'kh_in1'); bandin(R,[(36,14.1),(40,13.7),(43.5,12.3),(46.6,12.2),(49.6,13.4),(52.4,14.6)],(.5,.3),'kh_in2')
    csofa(R,C3,4.95,146,190,'kh_boucle',back=0); pouf(R,40.9,10.15,'kh_boucp',.3,.38); pouf(R,40.15,10.5,'kh_boucs',.25,.34); s.cyl((39.35,8.95,.02),.2,.02,M['kh_brass'],40); s.cyl((39.35,8.95,.04),.018,.46,M['kh_brass'],14); s.cyl((39.35,8.95,.5),.3,.028,M['kh_marb'],56); tea(R,39.3,8.95,.53,.9,1.); wash(R,44,6,14,9,95); wash(R,44,15,15,7,105); [dlight(R,x,12.4,ZC-.02,3,.5,34*1.2) for x in(39,45,50)]; [dlight(R,x,17.2,ZC-.02,4,.5,50*1.2) for x in(40,48)]
    # plant(R,44.9,18.6,s=1.25,rot=2); plant(R,51.3,18.4,s=1.3,rot=3); plant(R,51.2,13.6,s=1.3,rot=5); plant(R,37.6,1.6,s=1.2,rot=5); place('sofa_02',F,51.7,11.9-.3,.02,1.57,1.05) if False else None
    ceil_oval(R,36,R.END,.12,10.9,ZC,cx,cy,3.35,3.35,rings=2,e=260); ceil_flat(R,36,R.END,10.9,YW,ZC); lightline(R,36.4,52,15.3); lightline(R,37,52,17.6)
    sunin(R,36.6,52); R.glow(cx,cy,3.42,2.4,2.4,34,(1,.76,.74))
    for a in(150,95,-160): t=rad(a); R.spot((cx+3.6*math.cos(t),cy+3.6*math.sin(t),ZC-.03),(cx,cy,1.4),50,40)
    R.out(b,'kh3',.004); R.out(s,'kh3s',0,True); R.out(g,'kh3g',0,True,glow=True)
LABS=[ # 이름, 카메라, 시선, 렌즈
 ('security',(2.5,12.75,1.6),(9.9,6.3,1.42),21),('care',(20.3,12.8,1.6),(28.0,6.0,1.4),21),('population',(38.2,12.85,1.6),(45.4,5.9,1.52),21)]
def build(R):
    FR[0]=R.F; kmats(); old=set(bpy.data.objects); shell(R,('kh_floor','kh_floor','kh_terr'),('open',)*3,'kh_plas','kh_oak')
    for o in set(bpy.data.objects)-old:
        if o.name.startswith('RB_ceil'): bpy.data.objects.remove(o)          # 노출천장 대신 곡면 천장을 직접 만든다
    for f in(room1,room2,room3): f(R)
