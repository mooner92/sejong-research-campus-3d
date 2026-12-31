"""국가과학기술연구회(NST) 6층: 국가 연구 성과를 실물 크기로 잘라 보여 주는 과학관.
1 전략연구지원단: 핵융합 토카막을 잘라 플라스마까지 보인 실물 크기 모형
2 융합연구부: 두 결정 격자(면심입방 14 + 체심입방 9)가 맞물린 원자 23개. 소관 출연(연) 23곳의 융합연구를 뜻한다
3 기술사업화부: 잘라 보인 액체 로켓엔진 모형과 유리관 속 분류. 연구실의 성과가 시장으로 날아가는 순간
연구회는 연구를 지원하고 묶는 기관이라 장치는 모두 '출연(연)의 연구를 상징한 절개 모형'이고, 왼쪽 구역은 성과 진열대와 기획 탁자다.
공통 언어: 티타늄과 흰색. 붉은 칠은 잘라 낸 면과 이어 붙인 자리에만, 청록 빛은 플라스마와 불꽃 안에만 쓴다. 나머지 선조명은 흰빛. 배치와 사물은 모두 창작"""
from real import *
TAU=2*math.pi; ZT=3.54
LABS=[('tokamak',(2.5,12.6,1.62),(9.5,6.2,1.62),21),('molecule',(21.3,12.4,1.62),(26.95,6.75,1.66),24),('engine',(41.72,11.84,1.62),(46.9,5.75,1.80),20)]
ACT={0:10,1:10,2:10}          # 동작 한 바퀴(초)
# ---------- 재질 ----------
def brushed(name,col,r0,r1,scale=(3,3,160),metal=1.,bump=0.):
    """결이 있는 금속: 길게 늘인 노이즈로 거칠기를 흔든다"""
    m=mat(name,col,r0,metal); N,p=nt(m); v=N.n('ShaderNodeMapping',Vector=N.n('ShaderNodeTexCoord').outputs['Object'],Scale=scale).outputs[0]; f=N.noise(v,1,3); big=N.noise(N.n('ShaderNodeTexCoord').outputs['Object'],2.3,4)
    N.t.links.new(N.math('ADD',N.math('ADD',r0,N.math('MULTIPLY',f,r1-r0)),N.math('MULTIPLY',N.math('SUBTRACT',big,.5),.12)),p.inputs['Roughness'])
    if bump: b=N.n('ShaderNodeBump',Strength=bump,Distance=.002,Height=f); N.t.links.new(b.outputs[0],p.inputs['Normal'])
    return m
def island(name,cols,r0,r1,metal=0.,coat=0.):
    """조각(섬)마다 색과 거칠기가 조금씩 다른 재질"""
    m=mat(name,cols[0],r0,metal,coat=coat); N,p=nt(m); u=N.n('ShaderNodeNewGeometry').outputs['Random Per Island']; k=len(cols); N.t.links.new(N.ramp(u,[(i/max(1,k-1),c) for i,c in enumerate(cols)]),p.inputs['Base Color'])
    w=N.math('FRACT',N.math('MULTIPLY',u,17.31)); N.t.links.new(N.math('ADD',r0,N.math('MULTIPLY',w,r1-r0)),p.inputs['Roughness']); return m
def glowshell(name,rim,core,e,p=2.2,streak=0.,inv=False,far=None,conv=False,front=0.):
    """빛나는 얇은 막(가산 혼합): 비스듬히 볼수록 두껍게 보이는 기체처럼. 겹쳐서 부피를 만든다. UV: u=흐름 방향, v=둘레.
    노드 값: AMP 밝기, TIME 무늬 흐름(1마다 되풀이), FRONT 빛이 차오른 자리(국소 z, 폭 front)"""
    m=bpy.data.materials.new(name); M[name]=m; m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); f=N.n('ShaderNodeLayerWeight',Blend=.5).outputs['Facing']; f=N.math('SUBTRACT',1,f) if inv else f
    k=N.math('POWER',f,p); s=N.math('ADD',.10,N.math('MULTIPLY',k,.9)); c=N.mix(k,hexc(core),hexc(rim)); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0])
    if streak:
        tm=N.n('ShaderNodeValue'); tm.name='TIME'; a=N.math('MULTIPLY',N.math('ADD',N.math('SUBTRACT',N.math('MULTIPLY',q.outputs[1],3.),N.math('MULTIPLY',q.outputs[0],2.)),tm.outputs[0]),TAU); v=N.n('ShaderNodeCombineXYZ',i0=N.math('COSINE',a),i1=N.math('SINE',a),i2=N.math('MULTIPLY',N.math('COSINE',N.math('MULTIPLY',q.outputs[1],TAU)),.8)).outputs[0]
        n=N.noise(v,2.6,3,.5); n=N.n('ShaderNodeMapRange',Value=n,**{'From Min':.40,'From Max':.68,'To Min':1-streak,'To Max':1+streak*2.2}).outputs[0]; s=N.math('MULTIPLY',s,n)
    if far: s=N.math('MULTIPLY',s,N.ramp(q.outputs[0],far)); 
    if front: fr=N.n('ShaderNodeValue'); fr.name='FRONT'; fr.outputs[0].default_value=99.; z=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']).outputs[2]; s=N.math('MULTIPLY',s,N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=N.math('SUBTRACT',fr.outputs[0],z),**{'From Min':0.,'From Max':front}).outputs[0])
    am=N.n('ShaderNodeValue'); am.name='AMP'; am.outputs[0].default_value=1.; s=N.math('MULTIPLY',s,am.outputs[0])
    em=N.n('ShaderNodeEmission',Color=c,Strength=N.math('MULTIPLY',s,e)); tr=N.n('ShaderNodeBsdfTransparent'); N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeAddShader',i0=em.outputs[0],i1=tr.outputs[0]).outputs[0]); return m
def setv(m,k,v): M[m].node_tree.nodes[k].outputs[0].default_value=v
def drive(name,f):
    """매 프레임 f(t) 를 부르는 보이지 않는 물체(재질 값, 등 밝기)"""
    o=bpy.data.objects.new(name,None); bpy.context.scene.collection.objects.link(o); I.anim(o,'fn',lambda t:(f(t),Matrix())[1])
def ease(x): x=min(max(x,0.),1.); return x*x*(3-2*x)
def nst_mats():
    pbr('nst_fdk','brushed_concrete',3.4,tint='#c9cccd',rough=.60,bump=.14,sat=.08,val=2.05,coat=.06); pbr('nst_fwh','terrazzo_tiles',2.4,tint='#e9eef0',rough=.36,bump=.06,sat=.12,val=1.3,coat=.3); pbr('nst_fgr','brushed_concrete',3.4,tint='#cccecd',rough=.56,bump=.14,sat=.08,val=2.0,coat=.08); pbr('nst_path','terrazzo_tiles',1.8,tint='#cfd6d9',rough=.5,bump=.1,sat=.1,val=1.05)
    pbr('nst_plate','metal_plate',1.1,tint='#c2c7ca',rough=.8,bump=1.2,sat=.1,val=1.5,metal=.8); pbr('nst_seat','poly_wool_herringbone',.3,tint='#c9ced1',bump=1.5,val=1.2,sat=.1); pbr('nst_wedge','poly_wool_herringbone',.5,tint='#aab3b8',bump=1.6,val=2.1,sat=.1); pbr('nst_seatr','poly_wool_herringbone',.3,tint='#c2131c',bump=1.5,val=1.0)
    brushed('nst_ti','#bcb9b4',.26,.44,(4,4,120)); brushed('nst_tix','#b9b7b3',.24,.42,(2,140,140)); brushed('nst_tid','#6b6d71',.3,.5,(4,4,90)); brushed('nst_steel','#dcdfe1',.13,.27,(6,6,60)); mat('nst_chr','#f0f2f3',.035,1); brushed('nst_cop','#d08455',.2,.36,(50,50,4)); mat('nst_brz','#8d6a45',.34,1)
    m=mat('nst_red','#b80a12',.2,coat=.9); mat('nst_redm','#a80d14',.42); mat('nst_wht','#eceeee',.24,coat=.5); mat('nst_whm','#e4e7e7',.5); mat('nst_blk','#0c0e10',.4); mat('nst_void','#3a4045',.8); mat('nst_blg','#07090b',.1,coat=.8); mat('nst_rub','#15171a',.62); mat('nst_cable','#1b1e22',.5)
    island('nst_panel',['#dfe3e4','#e6e9ea','#d9dedf','#e3e6e6'],.3,.42,.0,.25); island('nst_tile',['#2c2f33','#3b3f44','#25282c','#4a4e53','#33373b'],.22,.42,.55); island('nst_tung',['#8c9095','#777b80','#9a9da1'],.2,.36,1.); island('nst_strand',['#e19a6c','#cf8353','#eab089','#c0764a'],.18,.34,1.)
    # 은박 단열재: 구겨진 알루미늄
    m=mat('nst_foil','#d9dcdf',.17,1); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; w=N.n('ShaderNodeTexVoronoi',{'feature':'F1'},Vector=o,Scale=24).outputs[0]; h=N.math('ADD',w,N.math('MULTIPLY',N.noise(o,60,3),.5)); b=N.n('ShaderNodeBump',Strength=.75,Distance=.012,Height=h); N.t.links.new(b.outputs[0],p.inputs['Normal'])
    for n,c,e in(('w','#cfe8fb',4.4),('w2','#cbe6f8',1.9),('w3','#d2e8f6',.75),('soft','#d3e9fa',1.15),('cell','#d6eaf8',2.1),('pk','#ff8ab4',1.1)): mat('nst_l'+n,c,.5,emit=e)
    # 티타늄 날(칠), 짙은 골조, 천장 벌집, 단열 배관 검정
    m=mat('nst_fin','#c2c5c7',.42,.22); mat('nst_frame','#43484c',.42,.25,coat=.2); mat('nst_hex','#a7adb1',.55); mat('nst_hexd','#565c61',.6); mat('nst_seal','#0c0d0f',.7)
    glass('nst_glass','#f4fbfb',.012,.003,.004); [setattr(n.inputs[1],'default_value',.62) for n in M['nst_glass'].node_tree.nodes if n.type=='MATH' and n.operation=='MULTIPLY' and abs(n.inputs[1].default_value-.85)<.01]
    # 플라스마: 바깥은 수소의 분홍빛, 속으로 갈수록 청록에서 흰빛
    for i,(a,c,e,p,k) in enumerate((('#ff78ac','#2c0a20',.56,2.3,.95),('#ff9cc4','#220c30',.20,2.0,.9),('#9c8cff','#10204a',.22,1.8,.9),('#35d0ee','#063642',.30,1.7,.8),('#36e0f2','#063642',.20,1.7,.7),('#aef4ff','#0a5a68',.08,1.4,.4),('#d8fbff','#0a5a68',.07,1.4,.3))): glowshell('nst_p%d'%i,a,c,e,p,k)
    glass('nst_case','#ffffff',.006,.002,.0); [setattr(n.inputs[1],'default_value',.42) for n in M['nst_case'].node_tree.nodes if n.type=='MATH' and n.operation=='MULTIPLY' and abs(n.inputs[1].default_value-.85)<.01]
    glowshell('nst_px','#ff86ae','#c84a78',.45,1.2,.5); glowshell('nst_line','#ffe9f2','#ffe9f2',2.2,.01)
# ---------- 형태 ----------
def put(b,name,L=None,bevel=0,smooth=True,glow=False,F=None):
    o=b.obj('nst_'+name,bevel,smooth); o.matrix_world=(F or CUR.F)@(L or Matrix())
    if glow: o['lg']='glow'
    return o
CUR=None
FW=1.3          # 불꽃 앞머리의 폭(m)
def exmats():
    """전시물 재질: 지구 단면, 암석, 얼음, 단백질 리본, 규소 덩어리"""
    m=mat('nst_geo','#6b3a28',.55); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; v=N.n('ShaderNodeVectorMath',{'operation':'SUBTRACT'},i0=o,i1=(0,0,.25)).outputs[0]; r=N.n('ShaderNodeVectorMath',{'operation':'LENGTH'},i0=v).outputs['Value']; g=N.noise(v,34,6,.7); w=N.noise(v,11,4,.6); r=N.math('ADD',N.math('DIVIDE',r,.24),N.math('ADD',N.math('MULTIPLY',N.math('SUBTRACT',w,.5),.10),N.math('MULTIPLY',N.math('SUBTRACT',g,.5),.05)))
    c=N.ramp(r,[(0,'#d8b27a'),(.36,'#c08444'),(.47,'#7c4526'),(.56,'#5b382c'),(.74,'#74584a'),(.86,'#646049'),(.955,'#4c463c'),(1,'#8b857a')]); c=N.mix(N.math('MULTIPLY',g,.55),c,N.n('ShaderNodeHueSaturation',Value=.35,Color=c).outputs[0]); N.t.links.new(c,p.inputs['Base Color']); N.t.links.new(c,p.inputs['Emission Color']); N.t.links.new(N.math('MULTIPLY',N.ramp(r,[(0,1.),(.34,.55),(.52,0.),(1,0.)]),1.3),p.inputs['Emission Strength']); N.t.links.new(N.n('ShaderNodeBump',Strength=.5,Distance=.004,Height=g).outputs[0],p.inputs['Normal'])
    m=mat('nst_rock','#7f7a70',.7); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; a=N.noise(o,7,8,.62); b=N.noise(o,38,5,.7); c=N.ramp(N.math('ADD',a,N.math('MULTIPLY',N.math('SUBTRACT',b,.5),.16)),[(.36,'#2c3a44'),(.49,'#3c4c55'),(.515,'#8d8673'),(.60,'#6d6a55'),(.72,'#b8b2a4')]); N.t.links.new(c,p.inputs['Base Color']); N.t.links.new(N.ramp(a,[(.48,.18),(.53,.75)]),p.inputs['Roughness']); N.t.links.new(N.n('ShaderNodeBump',Strength=.6,Distance=.006,Height=N.math('MAXIMUM',a,.5)).outputs[0],p.inputs['Normal'])
    m=mat('nst_ice','#dcebf0',.16,trans=.72,coat=.3); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; x=N.n('ShaderNodeSeparateXYZ',i0=o).outputs[0]; h=N.n('ShaderNodeTexNoise',{'noise_dimensions':'1D'},W=N.math('MULTIPLY',x,60.),Scale=1.,Detail=5.).outputs[0]; N.t.links.new(N.ramp(h,[(.38,'#7fa4b4'),(.48,'#d3e6ee'),(.62,'#f2f7f8'),(.72,'#a9c2cc')]),p.inputs['Base Color']); N.t.links.new(N.math('ADD',.08,N.math('MULTIPLY',N.noise(o,22,4),.4)),p.inputs['Roughness']); p.inputs['IOR'].default_value=1.31
    for n,c in(('pa','#a84a50'),('pb','#d9dde0'),('pc','#6f8792')): m=mat('nst_'+n,c,.24,trans=.32,coat=.6); m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.35; m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(.02,.012,.01)
    mat('nst_ingot','#8f949b',.07,1); mat('nst_wrap','#30363b',.34,coat=.4); mat('nst_nick','#cfc9bd',.25,1); mat('nst_brass','#c2a266',.26,1); mat('nst_pom','#e8e9e6',.38,coat=.2); mat('nst_glz','#9fb2ba',.04,0,trans=.9)
def nst_mats2():
    glowshell('nst_j0','#ff9a72','#4a2018',.10,1.5,.8,far=[(0,.0),(.10,.8),(.70,.5),(1,0)],front=FW); glowshell('nst_j1','#0fc8e2','#053844',.24,2.0,.9,far=[(0,1.),(.7,.8),(1,0)],front=FW); glowshell('nst_j4','#d8fbff','#38c4da',.62,1.2,front=FW)
    for i,e in enumerate((1.25,.85,.5)): glowshell(f'nst_j2{i}a','#8cf0ff','#0fa2bc',e,1.6,.2,far=[(0,0.),(.35,.18),(.93,1)],front=FW); glowshell(f'nst_j2{i}b','#8cf0ff','#0fa2bc',e,1.6,.2,far=[(0,1.),(.6,.18),(.93,0.)],front=FW)
    glowshell('nst_j3','#e9fdff','#2fd6ea',.50,2.2,0,True,front=FW)
    m=brushed('nst_noz','#c9c4bc',.24,.40,(60,60,3)); N,p=nt(m); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']); u=N.math('ADD',N.math('DIVIDE',N.math('ADD',q.outputs[2],1.25),1.25),N.math('MULTIPLY',N.math('SUBTRACT',N.noise(N.n('ShaderNodeTexCoord').outputs['Object'],3,3),.5),.10)); N.t.links.new(N.ramp(u,[(0,'#6a4a3a'),(.10,'#8a6a52'),(.22,'#6d7f9c'),(.32,'#a08a9a'),(.45,'#c8a878'),(.62,'#c6bfb2'),(1,'#d2cfca')]),p.inputs['Base Color']); mat('nst_nozi','#5a4c44',.5,1); brushed('nst_nozs','#c9c1b4',.22,.38,(60,60,3))
    mat('nst_mir','#75838a',.0,1); mat('nst_mf','#c9d2d6',.03,1); mat('nst_frost','#c9d2d6',.32,coat=.4); mat('nst_cell','#0b1c4a',.12,.5,coat=1); mat('nst_gph','#33383b',.62); exmats()
    m=mat('nst_wafer','#c9ccd6',.09,1); p=M['nst_wafer'].node_tree.nodes['Principled BSDF']; N=NT(m.node_tree); f=N.n('ShaderNodeLayerWeight',Blend=.4).outputs['Facing']; o=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']); N.t.links.new(N.ramp(N.math('FRACT',N.math('ADD',N.math('MULTIPLY',f,2.2),N.math('MULTIPLY',o.outputs[2],2.6))),[(0,'#8fcfd6'),(.25,'#d9dcae'),(.5,'#e0a08c'),(.75,'#a88cc0'),(1,'#8fcfd6')]),p.inputs['Base Color'])
    m=mat('nst_flow','#0a2a30',.4); N,p=nt(m); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); t=N.n('ShaderNodeValue'); t.name='TIME'; f=N.math('POWER',N.math('FRACT',N.math('SUBTRACT',N.math('ADD',N.math('MULTIPLY',q.outputs[0],.8),q.outputs[1]),t.outputs[0])),2.6); N.t.links.new(N.mix(f,hexc('#8fd6ea'),hexc('#ffffff')),p.inputs['Emission Color']); N.t.links.new(N.math('ADD',1.5,N.math('MULTIPLY',f,8)),p.inputs['Emission Strength'])
T_=Matrix.Translation; RZ=lambda a:Matrix.Rotation(a,4,'Z'); RX=lambda a:Matrix.Rotation(a,4,'X'); RY=lambda a:Matrix.Rotation(a,4,'Y')
def aim(p,d,up='Y'):
    """+Z 가 d 를 향하는 좌표계"""
    return T_(p)@Vector(d).to_track_quat('Z',up).to_matrix().to_4x4()
def dcurve(R0,a,k,d=.42,n=64,rmin=None): return [(max(R0+a*math.cos(t+d*math.sin(t)),rmin or -9),k*a*math.sin(t)) for t in(TAU*i/n for i in range(n))]
def offs(P,q,closed=True):
    """진행 방향 오른쪽(반시계 곡선이면 바깥쪽)으로 q 만큼"""
    n=len(P); o=[]
    for i in range(n):
        (x0,y0),(x1,y1)=(P[i-1],P[(i+1)%n]) if closed else (P[max(i-1,0)],P[min(i+1,n-1)]); dx,dy=x1-x0,y1-y0; l=math.hypot(dx,dy) or 1; o.append((P[i][0]+dy/l*q,P[i][1]-dx/l*q))
    return o
def resamp(P,n,closed=True):
    A=np.array(P+[P[0]] if closed else P,'f8'); s=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(A,axis=0).T))]); u=np.linspace(0,s[-1],n+1)[:n] if closed else np.linspace(0,s[-1],n); return [(float(np.interp(q,s,A[:,0])),float(np.interp(q,s,A[:,1]))) for q in u]
def rev(b,P,a0,a1,N,m,closed=True,cap=None):
    """(r,z) 단면을 a0..a1 만큼 돌린다. cap: 잘린 면 재질"""
    k=len(P); full=abs(a1-a0-TAU)<1e-6; n=N if full else N+1; vs=[(r*math.cos(a),r*math.sin(a),z) for a in(a0+(a1-a0)*i/N for i in range(n)) for r,z in P]; kk=k if closed else k-1
    b.add(vs,[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k) for i in range(N) for j in range(kk)],m)
    if cap and not full: b.add(vs[:k],[tuple(range(k))],cap); b.add(vs[-k:],[tuple(range(k-1,-1,-1))],cap)
def strip(b,A,B,a,m,q=0.):
    """각도 a 의 절단면: 두 곡선 사이를 메운다"""
    k=len(A); c,s=math.cos(a),math.sin(a); vs=[(r*c-q*s,r*s+q*c,z) for P in(A,B) for r,z in P]; b.add(vs,[(j,(j+1)%k,(j+1)%k+k,j+k) for j in range(k)],m)
def dring(b,Po,Pi,y0,y1,m):
    """xz 평면의 두 곡선 사이 판을 y0..y1 로 두껍게"""
    k=len(Po); vs=[(r,y,z) for P,y in((Po,y0),(Pi,y0),(Pi,y1),(Po,y1)) for r,z in P]; b.add(vs,[(q*k+j,q*k+(j+1)%k,((q+1)%4)*k+(j+1)%k,((q+1)%4)*k+j) for q in range(4) for j in range(k)],m)
def tube(b,p,r,m,n=8,cap=True):
    """비틀림 없는 관. r 은 숫자 또는 점마다의 반지름"""
    p=[Vector(q) for q in p]; L=len(p); u=None; vs=[]; rr=r if hasattr(r,'__len__') else [r]*L
    for i,c in enumerate(p):
        d=(p[min(i+1,L-1)]-p[max(i-1,0)]).normalized(); u=d.orthogonal().normalized() if u is None else u-d*u.dot(d); u=u.normalized() if u.length>1e-6 else d.orthogonal().normalized(); w=d.cross(u); vs+=[c+(u*math.cos(q*TAU/n)+w*math.sin(q*TAU/n))*rr[i] for q in range(n)]
    b.add(vs,[(i*n+q,i*n+(q+1)%n,(i+1)*n+(q+1)%n,(i+1)*n+q) for i in range(L-1) for q in range(n)]+([tuple(range(n-1,-1,-1)),tuple(range((L-1)*n,L*n))] if cap else []),m)
def pipe(P,rb=.12,n=7):
    """꺾인 선의 모서리를 둥글린다"""
    P=[Vector(q) for q in P]; o=[P[0]]
    for a,c,d in zip(P,P[1:],P[2:]):
        u,v=(a-c),(d-c); q=min(rb,u.length*.48,v.length*.48); s,e=c+u.normalized()*q,c+v.normalized()*q; o+=[s*(1-t)**2+c*2*t*(1-t)+e*t*t for t in(i/n for i in range(n+1))]
    return o+[P[-1]]
def bez(a,b,c,d,n=14): return [Vector(a)*(1-t)**3+Vector(b)*3*t*(1-t)**2+Vector(c)*3*t*t*(1-t)+Vector(d)*t**3 for t in(i/n for i in range(n+1))]
def flange(b,p,d,r,m,t=.03,n=8,bm='nst_steel',s=None,seg=36):
    """볼트 박은 원형 플랜지(두 장)"""
    d=Vector(d).normalized(); p=Vector(p); u=d.orthogonal().normalized(); w=d.cross(u); s=s or r*.075
    b.cyl(p-d*(t+.002),r,t,M[m],seg,axis=d); b.cyl(p+d*.002,r,t,M[m],seg,axis=d)
    for i in range(n): q=p+(u*math.cos(TAU*i/n)+w*math.sin(TAU*i/n))*(r-s*1.75); b.cyl(q-d*(t+s*.9),s,2*t+s*1.8,M[bm],6,axis=d)
def boltring(b,p,d,R0,s,n,m='nst_steel',a0=0.,h=None):
    d=Vector(d).normalized(); p=Vector(p); u=d.orthogonal().normalized(); w=d.cross(u); h=h or s
    for i in range(n): a=a0+TAU*i/n; q=p+(u*math.cos(a)+w*math.sin(a))*R0; b.cyl(q,s*1.55,h*.25,M[m],10,axis=d); b.cyl(q+d*h*.25,s,h,M[m],6,axis=d)
def ann(b,c,r0,r1,z0,z1,m,a0=0,a1=TAU,n=96):
    b.fr=T_((c[0],c[1],0)); rev(b,[(r0,z0),(r1,z0),(r1,z1),(r0,z1)],a0,a1,n,m,cap=m); b.fr=Matrix()
def blade(b,P,z0,z1,w,m):
    """평면 곡선을 따라 세운 얇은 날"""
    n=len(P); O=offs(P,w/2,False); I_=offs(P,-w/2,False); vs=[(x,y,z) for Q,z in((O,z0),(O,z1),(I_,z1),(I_,z0)) for x,y in Q]; b.add(vs,[(q*n+j,q*n+j+1,((q+1)%4)*n+j+1,((q+1)%4)*n+j) for q in range(4) for j in range(n-1)]+[(0,n,2*n,3*n),(n-1,4*n-1,3*n-1,2*n-1)],m)
PR={}
def proto(k,parts,L,F=None):
    """같은 물건을 여러 번: parts() 는 [(MB, 모서리깎기, 부드럽게, 발광)] 를 돌려준다"""
    if k not in PR: PR[k]=[]; [PR[k].append((b.obj(f'nst_{k}{i}',bv,sm),gl)) for i,(b,bv,sm,gl) in enumerate(parts())]; [bpy.context.scene.collection.objects.unlink(o) for o,_ in PR[k]]
    O=[]
    for s,gl in PR[k]:
        o=bpy.data.objects.new(s.name,s.data); bpy.context.scene.collection.objects.link(o); o.matrix_world=(F or CUR.F)@L; O.append(o)
        for d in s.modifiers: q=o.modifiers.new('b','BEVEL'); q.width=d.width; q.segments=d.segments; q.limit_method='ANGLE'
        if gl: o['lg']='glow'
    return O
def uvmesh(name,P,k,u,v,m,closed=(True,True),L=None):
    """k x n 격자 점 → UV 있는 매끈한 면(발광 막)"""
    n=len(P)//k; me=bpy.data.meshes.new(name); K=k if closed[0] else k-1; Q=n if closed[1] else n-1; f=[(i*n+j,((i+1)%k)*n+j,((i+1)%k)*n+(j+1)%n,i*n+(j+1)%n) for i in range(K) for j in range(Q)]; me.from_pydata([tuple(p) for p in P],[],f)
    me.uv_layers.new(name='UVMap').data.foreach_set('uv',[c for i in range(K) for j in range(Q) for a,e in((i,j),(i+1,j),(i+1,j+1),(i,j+1)) for c in(a/u,e/v)]); me.materials.append(M[m]); me.shade_smooth(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.matrix_world=CUR.F@(L or Matrix()); o['lg']='glow'; o.visible_shadow=False; return o
def spots(R,pts,z=3.3):
    """천장 매입 스포트: 보이는 등기구와 빛"""
    b=R.mb(); g=R.mb()
    for (x,y),t,e,ang,col in pts:
        p=Vector((x,y,z)); d=(Vector(t)-p).normalized(); b.cyl((x,y,z+.02),.012,ZT-z,M['nst_blk'],10); b.cyl(p-d*.09,.042,.17,M['nst_blk'],24,axis=d); g.cyl(p+d*.081,.034,.002,M['nst_lw2'],20,axis=d); R.spot(tuple(p+d*.1),t,e,ang,col)
    put(b,'spot',None,.002); put(g,'spotg',None,0,True,True)
def fill(R,x0,x1,y0,y1,e,col=(.93,.97,1),z=3.2): R.light((x0+x1)/2,(y0+y1)/2,z,x1-x0,y1-y0,e,col)
# ---------- 공통 껍데기 ----------
DAYL=dict(dawn=(('#ffc09a','#c3cfe6'),.62),day=(('#cfe2ee','#eef7fc'),.62),dusk=(('#f8935a','#f3bb9c'),.80),night=(('#0c2148','#1d5290'),.62))
def lightwall(x0,x1,y=.36,z0=.39,z1=3.26):
    """오른쪽 창가의 반투명 골판유리. A동 6층 오른쪽은 창이 없는 벽이라, 옆 유리 상자에서 드는 빛을 시간대별 발광 막으로 만든다(새벽·낮·노을·밤 조명 그룹에 하나씩)"""
    b=MB(); b.b(x0,x1,.12,y-.002,z0,z1,M['nst_frost']); put(b,'frost',None,0,False); b=MB(); [b.b(x0,x1,y,y+.05,z-.018,z+.018,M['nst_ti']) for z in(1.32,2.42)]; [b.b(x-.008,x+.008,y,y+.02,z0,z1,M['nst_steel']) for x in np.arange(x0+.7,x1,.9)]; put(b,'frostb',None,.002,False)
    for i,(k,((lo,hi),e)) in enumerate(DAYL.items()):
        n='nst_day_'+k
        if n not in M:
            m=bpy.data.materials.new(n); M[n]=m; m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); X_=N.math('MULTIPLY',q.outputs[0],x1-x0); fl=N.math('ADD',.86,N.math('MULTIPLY',.14,N.math('SINE',N.math('MULTIPLY',X_,TAU/.10))))
            bar=lambda c,p,w,d:N.math('SUBTRACT',1,N.math('MULTIPLY',d,N.math('EXPONENT',N.math('MULTIPLY',-1,N.math('POWER',N.math('DIVIDE',N.math('MULTIPLY',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',N.math('DIVIDE',c,p)),.5)),p),w),2)))))      # 유리 너머 구조물의 흐린 그림자
            fl=N.math('MULTIPLY',fl,N.math('MULTIPLY',bar(X_,2.6,.10,.42),bar(N.math('MULTIPLY',q.outputs[1],z1-z0),1.55,.09,.36))); big=N.noise(N.n('ShaderNodeCombineXYZ',i0=N.math('MULTIPLY',X_,.35),i1=q.outputs[1]).outputs[0],1.6,2); v=N.math('ADD',.60,N.math('MULTIPLY',.55,q.outputs[1])); g=N.math('MULTIPLY',N.math('MULTIPLY',fl,v),N.math('ADD',.45,N.math('MULTIPLY',big,1.1)))
            em=N.n('ShaderNodeEmission',Color=N.mix(q.outputs[1],hexc(lo),hexc(hi)),Strength=N.math('MULTIPLY',g,e)); N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeAddShader',i0=em.outputs[0],i1=N.n('ShaderNodeBsdfTransparent').outputs[0]).outputs[0])
        Y=y+.002*i; me=bpy.data.meshes.new(n); me.from_pydata([(x1,Y,z0),(x0,Y,z0),(x0,Y,z1),(x1,Y,z1)],[],[(0,1,2,3)]); me.uv_layers.new(name='UVMap').data.foreach_set('uv',[1,0,0,0,0,1,1,1]); me.materials.append(M[n]); o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o); o.matrix_world=CUR.F.copy(); o['lg']='env_'+k; o.visible_shadow=False
def shell_(R):
    PX,END=R.PX,R.END; xs=[.2]+PX+[END]; O=.2; b=R.mb(); c=R.mb(); g=R.mb(); w=R.mb(); s=R.mb()
    for i,f in enumerate(('nst_fdk','nst_fwh','nst_fgr')): b.b(xs[i],xs[i+1],.12,YW,0,.02,M[f])
    # 통로: 밝은 띠 + 23개 마디가 있는 빛의 선(소관 출연연 23곳)
    b.b(O,END,11.56,14.5,.02,.024,M['nst_path']); s.b(O,END,11.5,11.56,.02,.027,M['nst_steel']); s.b(O,END,14.5,14.53,.02,.027,M['nst_steel']); g.b(O,END,11.524,11.536,.02,.0285,M['nst_lw2'])
    for i in range(23): x=1.2+i*2.35; s.cyl((x,11.53,.02),.075,.0095,M['nst_steel'],40); s.cyl((x,11.53,.02),.045,.0105,M['nst_tid'],32)
    c.b(O,END,.1,YW,3.585,3.60,M['nst_void'])
    # 왼쪽 천장판과 갈비뼈 아치
    for x in np.arange(0,END,1.5): c.b(max(O,x+.012),x+1.488,11.2,YW,3.47,3.5,M['nst_ti'])
    c.b(O,END,10.93,11.2,3.22,3.58,M['nst_wht']); g.b(O,END,11.03,11.07,3.214,3.221,M['nst_lw'])
    def rib():
        q=MB(); h=MB(); n=44; In=[]; Out=[]
        for k in range(n+1):
            t=math.pi/2*k/n; e=2/3.3; y=11.16+8.12*max(0,math.cos(t))**e; z=.02+3.28*max(0,math.sin(t))**e; In.append((y,z))
        N_=offs(In,-1,False)                         # 안쪽 법선
        for k,(p,o) in enumerate(zip(In,N_)): d=.30-.20*(k/n)**.8; u=(p[0]-o[0],p[1]-o[1]); Out.append((min(p[0]+u[0]*d,YW-.01),min(p[1]+u[1]*d,3.5)))
        def sl(mb,A,B,x0,x1,m): k=len(A); vs=[(x,y,z) for P,x in((A,x0),(B,x0),(B,x1),(A,x1)) for y,z in P]; mb.add(vs,[(a*k+j,a*k+j+1,((a+1)%4)*k+j+1,((a+1)%4)*k+j) for a in range(4) for j in range(k-1)]+[(0,k,2*k,3*k),(k-1,4*k-1,3*k-1,2*k-1)],m)
        sl(q,In,Out,-.05,-.014,M['nst_wht']); sl(q,In,Out,.014,.05,M['nst_wht']); mid=[(a[0]+(o[0]-a[0])*.12,a[1]+(o[1]-a[1])*.12) for a,o in zip(In,Out)]; sl(q,mid,Out,-.014,.014,M['nst_tid']); m2=[(a[0]+(o[0]-a[0])*.09,a[1]+(o[1]-a[1])*.09) for a,o in zip(In,Out)]; sl(h,m2,mid,-.009,.009,M['nst_lw'])
        q.b(-.09,.09,19.2,YW,.02,.05,M['nst_steel']); return [(q,.004,True,False),(h,0,True,True)]
    for x in np.arange(.75,END,1.5): proto('rib',rib,T_((x,0,0)))
    for x in np.arange(2.25,END,3.): R.light(x,14.9,3.38,.5,4.2,95,(.92,.97,1)); R.glow(x,13,3.36,.3,2.6,7,(.85,.96,1))
    # 왼쪽 벽 패널
    w.b(O,END,YW,YW+.45,0,3.6,M['nst_blk']); w.b(O,END,YW-.05,YW,0,.09,M['nst_tid'])
    for x in np.arange(0,END,1.5):
        for z0,z1 in((.1,1.18),(1.195,2.3),(2.315,3.45)): w.b(max(O,x+.006),x+1.494,YW-.03,YW,z0,z1,M['nst_panel'])
    # 오른쪽 창가: 낮은 장, 깊은 티타늄 세로날
    w.b(O,END,.1,.5,.02,.36,M['nst_wht']); w.b(O,END,.08,.54,.36,.39,M['nst_ti']); w.b(O,END,.08,.5,3.26,3.6,M['nst_wht'])
    for x in np.arange(.45,END,.9): w.b(x-.014,x+.014,.12,.46,.39,3.26,M['nst_ti'])
    lightwall(O,END)
    # 칸막이와 문틀
    for x in PX:
        w.b(x-.12,x+.12,.12,11.4,0,3.6,M['nst_tid']); w.b(x-.1,x+.1,14.62,YW,2.96,3.6,M['nst_whm'])
        for y0,y1 in((11.32,11.56),(14.44,14.68)): w.b(x-.34,x+.34,y0,y1,.02,3.12,M['nst_wht'])
        w.b(x-.34,x+.34,11.56,14.44,2.94,3.12,M['nst_wht']); w.b(x-.34,x+.34,11.32,14.68,3.12,3.6,M['nst_panel'])
        g.b(x-.008,x+.008,11.56,11.566,.02,2.94,M['nst_lw2']); g.b(x-.008,x+.008,14.434,14.44,.02,2.94,M['nst_lw2']); g.b(x-.008,x+.008,11.56,14.44,2.934,2.94,M['nst_lw2'])          # 문틀: 흰빛 한 줄
        s.b(x-.34,x+.34,11.56,14.44,.02,.0265,M['nst_steel']); s.b(x-.006,x+.006,14.68,YW,.05,2.96,M['nst_glass'])
        for y in np.linspace(14.7,YW-.03,5): s.b(x-.03,x+.03,y-.018,y+.018,.02,2.96,M['nst_steel'])
        for z in(.04,2.94): s.b(x-.03,x+.03,14.68,YW,z-.02,z+.02,M['nst_steel'])
    put(b,'floor',None,0,False); put(c,'ceil',None,.002,False); put(w,'wall',None,.004,False); put(s,'trim',None,.0015,False); put(g,'shg',None,0,False,True)
def fins(R,x0,x1,fn,y0=.62,y1=10.9,pitch=.13,z0=3.32,z1=3.5,lit=7,step=.12,hole=None,ring=None,lm=('nst_lw',),m='nst_fin',ks=None):
    """천장 티타늄 날: fn(x,k)=y 인 곡선들. 몇 줄마다 아래에 빛의 선"""
    b=R.mb(); g=R.mb(); X_=np.arange(x0,x1+step/2,step)
    for i,k in enumerate(np.arange(y0-6,y1+6,pitch) if ks is None else ks):
        seg=[]; S=[]
        for x in X_:
            y=fn(x,k)
            if y is not None and y0<=y<=y1 and not(hole and hole(x,y)): seg.append((float(x),float(y)))
            elif len(seg)>2: S.append(seg); seg=[]
            else: seg=[]
        if len(seg)>2: S.append(seg)
        for q in S:
            blade(b,q,z0,z1,.016,M[m])
            if i%lit==0: blade(g,q,z0-.006,z0+.001,.02,M[lm[(i//lit)%len(lm)]])
    put(b,'fins',None,0,True); put(g,'finsg',None,0,True,True)
# ---------- 1. 토카막 (전략연구지원단) ----------
TC=(10.1,5.75,1.82); CUT=(math.radians(82),math.radians(82+112.5))
def tfcoil():
    b=MB(); s=MB(); C=resamp(dcurve(1.87,1.24,1.115,.42,240,.69),150); A0,A1=offs(C,-.10),offs(C,.10); B0,B1=offs(C,-.135),offs(C,-.10); D0,D1=offs(C,.10),offs(C,.135)
    dring(b,A1,A0,-.095,.095,M['nst_ti']); dring(s,B1,B0,-.13,.13,M['nst_steel']); dring(s,D1,D0,-.13,.13,M['nst_steel'])
    N_=offs(C,1.)
    for i in range(0,150,3):
        (r,z),(r1,z1)=C[i],C[(i+1)%150]; f=math.atan2(-(z1-z),r1-r); n=(N_[i][0]-r,N_[i][1]-z)
        for y in(-1,1):
            for q in(-.055,.055): b.box((r+n[0]*q,y*.112,z+n[1]*q),(.022,.034,.075),M['nst_ti'],0,(f,'Y'))
            for q in(-.118,.118): s.cyl((r+n[0]*q,y*.13,z+n[1]*q),.0095,.012*y if y>0 else .012,M['nst_tid'],6,axis=Vector((0,y,0)))
        if r>1.2: s.cyl((r+n[0]*.135,.07,z+n[1]*.135),.012,.014,M['nst_tid'],6,axis=Vector((n[0],0,n[1]))); s.cyl((r+n[0]*.135,-.07,z+n[1]*.135),.012,.014,M['nst_tid'],6,axis=Vector((n[0],0,n[1])))
    for z in(-.95,.95): b.b(3.18,3.36,-.09,.09,z-.05,z+.05,M['nst_ti'])
    return [(b,.004,True,False),(s,.003,True,False)]
def tfcut(sg):
    """절개면을 바라보는 양 끝 코일: 반으로 갈라 구리 도체 감김을 보인다. sg: 열린 쪽(+y/-y)"""
    b=MB(); s=MB(); C=resamp(dcurve(1.87,1.24,1.115,.42,240,.69),170); o=lambda q:offs(C,q); dring(b,o(.135),o(.108),-.13,.13,M['nst_steel']); dring(b,o(-.108),o(-.135),-.13,.13,M['nst_steel']); y=.05*sg; dring(b,o(.108),o(-.108),min(-.13*sg,y),max(-.13*sg,y),M['nst_redm'])
    for q in np.linspace(-.088,.088,6): P=o(q); tube(s,[(a,y+.004*sg,z) for a,z in P+[P[0]]],.0162,M['nst_cop'],10,False)
    N_=offs(C,1.)
    for i in range(0,170,4):
        (r,z)=C[i]; n=(N_[i][0]-r,N_[i][1]-z)
        for q in(-.1215,.1215): s.cyl((r+n[0]*q,.13*sg,z+n[1]*q),.0085,.011,M['nst_tid'],6,axis=Vector((0,sg,0)))
    return [(b,.003,True,False),(s,0,True,False)]
def tokamak(R):
    L=T_(TC); a0,a1=CUT; A0,A1=a1,a0+TAU; b=MB(); s=MB(); g=MB(); t=MB(); r_=R_(4); n16=TAU/16
    ang=[a1+n16*(k+.5) for k in range(11)]
    for a in ang[1:-1]: proto('tf',tfcoil,L@RZ(a))
    proto('tfa',lambda:tfcut(-1),L@RZ(ang[0]-.12)); proto('tfb',lambda:tfcut(1),L@RZ(ang[-1]+.12))
    # 진공용기: 이중벽. 잘린 면은 붉은 칠
    V=dcurve(1.75,.76,1.44,.42,96); Vi,V1,V2,Vo=offs(V,-.012),offs(V,0),offs(V,.075),offs(V,.09); rev(s,Vo,A0,A1,132,M['nst_steel']); rev(s,Vi[::-1],A0,A1,132,M['nst_tid'])
    for a,e in((A0,-1),(A1,1)): strip(b,Vo,V2,a,M['nst_steel']); strip(b,V2,V1,a,M['nst_red'],.002*e); strip(b,V1,Vi,a,M['nst_steel'])
    for a in np.linspace(A0+.05,A1-.05,34): O_=offs(V,.118); rev(b,O_,a-.006,a+.006,1,M['nst_steel']); strip(b,O_,Vo,a-.006,M['nst_steel']); strip(b,O_,Vo,a+.006,M['nst_steel'])
    for z0 in(-.62,.62):
        rev(b,[(2.93,z0-.085),(3.06,z0-.085),(3.06,z0+.085),(2.93,z0+.085)],A0,A1,110,M['nst_tid'],cap=M['nst_tix'])
        for a,e in((A0,-1),(A1,1)): b.fr=RZ(a); b.b(2.952,3.038,.004*e-.004,.004*e+.004,z0-.06,z0+.06,M['nst_redm']); [s.cyl(Vector((3.*math.cos(a)-.008*e*math.sin(a),3.*math.sin(a)+.008*e*math.cos(a),z0+q)),.014,.012,M['nst_steel'],6,axis=Vector((-math.sin(a)*e,math.cos(a)*e,0))) for q in(-.035,.035)]; b.fr=Matrix()
    # 텅스텐·흑연 타일 벽
    W=resamp(offs(V,-.02),46); Wi=offs(W,-.026); NT_=92; port=[a+n16/2 for a in ang[:-1]]
    for i in range(NT_):
        p0=A0+(A1-A0)*i/NT_; p1=A0+(A1-A0)*(i+1)/NT_; pm=(p0+p1)/2
        for j in range(46):
            q0,q1,o0,o1=W[j],W[(j+1)%46],Wi[j],Wi[(j+1)%46]; zm=(q0[1]+q1[1])/2; rm=(q0[0]+q1[0])/2
            if zm<-.84 or(rm>2.2 and abs(zm)<.27 and any(abs(pm-u)<.115 for u in port)): continue
            e=.0022; u0,u1=p0+e/rm,p1-e/rm; k=e/max(.02,math.hypot(q1[0]-q0[0],q1[1]-q0[1])); X0=lambda P,Q,f:(P[0]+(Q[0]-P[0])*f,P[1]+(Q[1]-P[1])*f); Z=[(X0(q0,q1,k),u0),(X0(q0,q1,1-k),u0),(X0(q0,q1,1-k),u1),(X0(q0,q1,k),u1),(X0(o0,o1,k),u0),(X0(o0,o1,1-k),u0),(X0(o0,o1,1-k),u1),(X0(o0,o1,k),u1)]
            t.add([(p[0]*math.cos(a),p[0]*math.sin(a),p[1]) for p,a in Z],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],M['nst_tile'])
    # 창(적도 포트), 안테나
    for i,a in enumerate(port):
        for mb in(b,s,g): mb.fr=RZ(a)
        X_=Vector((1,0,0)); s.b(2.44,3.5,-.27,.27,-.33,.33,M['nst_steel']); b.b(3.5,3.55,-.35,.35,-.41,.41,M['nst_ti']); b.b(3.555,3.6,-.35,.35,-.41,.41,M['nst_ti'])
        for y in np.linspace(-.31,.31,6):
            for z in(-.372,.372): s.cyl((3.6,y,z),.013,.016,M['nst_tid'],6,axis=X_)
        for z in np.linspace(-.29,.29,5):
            for y in(-.312,.312): s.cyl((3.6,y,z),.013,.016,M['nst_tid'],6,axis=X_)
        for z,e in((1.02,1),(-1.02,-1)): s.b(1.9,2.3,-.14,.14,z,z+.42*e,M['nst_steel']); b.b(1.86,2.34,-.18,.18,z+.42*e,z+.46*e,M['nst_ti'])
        if i==0:                                             # 빔 가열 탱크로 이어지는 관: 고정 관 → 은박 주름관 → 맞물린 플랜지
            s.cyl((3.6,0,0),.27,.12,M['nst_steel'],48,axis=X_); flange(b,(3.76,0,0),X_,.355,'nst_steel',.035,20,'nst_tid')
            for q in range(13): b.cyl((3.812+q*.026,0,0),.292 if q%2 else .262,.026,M['nst_foil'],56,.262 if q%2 else .292,axis=X_)
            flange(b,(DR,0,0),X_,.36,'nst_steel',.045,20,'nst_tid')
        elif i%3!=1: s.cyl((3.6,0,0),.2,.05,M['nst_steel'],48,axis=X_); boltring(s,(3.65,0,0),X_,.172,.011,14,'nst_tid'); g.cyl((3.651,0,0),.125,.003,M['nst_lpk'],48,axis=X_)
        else: flange(b,(3.66,0,0),X_,.27,'nst_ti',.03,14); tube(s,pipe([(3.66,0,0),(3.95,0,0),(3.95,0,-1.64)],.24,10),.16,M['nst_foil'],28); flange(b,(3.95,0,-1.60),Vector((0,0,1)),.23,'nst_ti',.03,12)          # 배기관: 기단으로 내려간다
        b.fr=s.fr=g.fr=Matrix()
        # 용기 안쪽: 구리 안테나 격자
        b.fr=RZ(a)
        for y in np.linspace(-.2,.2,7): b.b(2.40,2.45,y-.012,y+.012,-.24,.24,M['nst_cop'])
        for z in np.linspace(-.22,.22,5): b.b(2.385,2.402,-.225,.225,z-.006,z+.006,M['nst_steel'])
        b.fr=Matrix()
    # 다이버터: 카세트마다 안쪽·바깥쪽 표적판과 돔
    n=74
    for i in range(n):
        a=A0+(A1-A0)*(i+.5)/n; b.fr=RZ(a); w=lambda r:r*(A1-A0)/n-.004
        for k in range(5): q=k/4; b.box((1.19+.13*q,0,-.80-.17*q),(.018,w(1.2+.1*q),.05),M['nst_tung'],0,(math.radians(-38),'Y')); b.box((1.93-.15*q,0,-.76-.20*q),(.018,w(1.9-.15*q),.055),M['nst_tung'],0,(math.radians(37),'Y'))
        b.box((1.44,0,-.99),(.13,w(1.42),.03),M['nst_tung'],0,(math.radians(18),'Y')); b.box((1.56,0,-.985),(.13,w(1.56),.03),M['nst_tung'],0,(math.radians(-20),'Y')); b.fr=Matrix()
    for r,z in((1.262,-.862),(1.852,-.838)): rev(g,[(r,z-.012),(r+.012,z),(r,z+.012),(r-.012,z)],A0+.004,A1-.004,140,M['nst_lpk'])
    # 중심 솔레노이드
    for k in range(8):
        z=-1.38+k*.345; P=[(.2,z+.006)]; [P.extend([(.455,z+.02+q*.0305),(.455,z+.044+q*.0305),(.447,z+.045+q*.0305),(.447,z+.05+q*.0305)]) for q in range(10)]; P.append((.2,z+.33)); rev(b,P,0,TAU,72,M['nst_cop'],False); rev(b,[(.2,z-.012),(.478,z-.012),(.478,z+.012),(.2,z+.012)],0,TAU,72,M['nst_wht'])
    rev(b,[(.2,1.38),(.5,1.38),(.5,1.46),(.2,1.46)],0,TAU,72,M['nst_steel']); rev(b,[(.2,-1.47),(.5,-1.47),(.5,-1.39),(.2,-1.39)],0,TAU,72,M['nst_steel']); [s.rod((.505*math.cos(a),.505*math.sin(a),-1.46),(.505*math.cos(a),.505*math.sin(a),1.46),.013,M['nst_steel'],10) for a in np.arange(0,TAU,TAU/12)]; boltring(s,(0,0,1.46),(0,0,1),.42,.018,18)
    # 폴로이달 코일: 고리 6개, 잘린 면에 도체 격자
    for r,z,w,h in((1.30,1.60,.13,.065),(1.30,-1.60,.13,.065),(2.72,1.42,.10,.08),(2.72,-1.42,.10,.08),(3.44,.95,.075,.12),(3.44,-.95,.075,.12)):
        rev(s,[(r-w,z-h),(r+w,z-h),(r+w,z+h),(r-w,z+h)],A0,A1,132,M['nst_tix'],cap=M['nst_redm']); nx,nz=max(2,round(w*2/.05)),max(2,round(h*2/.05)); pr=min(w*1.74/nx,h*1.74/nz)*.47
        for a,e in((A0,-1),(A1,1)):
            for i in range(nx):
                for j in range(nz): u=r-w*.87+w*1.74*(i+.5)/nx; v=z-h*.87+h*1.74*(j+.5)/nz; c,q=math.cos(a),math.sin(a); s.cyl((u*c,u*q,v),pr,.012,M['nst_strand'],18,axis=Vector((-q*e,c*e,0))); s.cyl((u*c,u*q,v),pr*.42,.0126,M['nst_blk'],12,axis=Vector((-q*e,c*e,0)))
        for a in np.linspace(A0+.05,A1-.05,58): b.fr=RZ(a); s.fr=RZ(a); s.b(r-w-.003,r+w+.003,-.012,.012,z-h-.003,z+h+.003,M['nst_steel']); b.fr=s.fr=Matrix()
        for a in ang[::1]: b.fr=RZ(a+n16/2); b.b(r-w-.012,r+w+.012,-.03,.03,z-h-.012,z+h+.012,M['nst_steel']); b.fr=Matrix()
    # 받침: 다리, 고리보
    rev(b,[(2.35,-1.68),(3.15,-1.68),(3.15,-1.60),(2.35,-1.60)],0,TAU,120,M['nst_tid'])
    for a in ang: b.fr=RZ(a); [b.b(x-.02,x+.02,-.17,.17,-1.6,-1.24+(.36 if x>3 else 0),M['nst_ti']) for x in(2.62,2.72,3.02,3.12)]; b.fr=Matrix()
    # 냉각 배관: 은박 고리관과 코일마다 내려오는 관, 붉은 모선
    ar=np.linspace(A0+.06,A1-.06,90); tube(s,[(3.28*math.cos(a),3.28*math.sin(a),1.30) for a in ar],.062,M['nst_foil'],14); tube(s,[(3.05*math.cos(a),3.05*math.sin(a),1.52) for a in ar],.036,M['nst_steel'],12); tube(b,[(3.62*math.cos(a),3.62*math.sin(a),.62) for a in ar],.022,M['nst_cop'],12); tube(b,[(3.62*math.cos(a),3.62*math.sin(a),.54) for a in ar],.022,M['nst_cop'],12)
    for a in ang:
        P=lambda r,u,z,a=a:((r*math.cos(a)-u*math.sin(a)),(r*math.sin(a)+u*math.cos(a)),z); tube(s,pipe([P(3.28,.2,1.30),P(3.28,.2,1.0),P(3.16,.2,.8),P(3.12,.14,.4)],.1),.024,M['nst_foil'],10); tube(s,pipe([P(3.05,.24,1.52),P(3.3,.24,1.4),P(3.34,.24,.7),P(3.62,.24,.62)],.1),.012,M['nst_steel'],8); tube(s,pipe([P(3.62,-.2,.54),P(3.40,-.2,.4),P(3.34,-.2,-.3),P(3.44,-.2,-.8)],.1),.013,M['nst_cable'],8); flange(s,P(3.28,.2,1.12),(0,0,1),.05,'nst_steel',.012,6)
    put(b,'tok',L,.003); put(s,'toks',L,0); put(t,'tokt',L,.0025,False); put(g,'tokg',L,0,True,True)
    # 플라스마: 겹겹의 빛 막 + 자기력선 + 분리면 다리. 무늬와 자기력선은 반 바퀴마다 같은 모양이라 10초에 반 바퀴 돌면 이어진다
    W=TAU/2/ACT[0]
    for i,f in enumerate((1.,.95,.87,.76,.62,.46,.28)):
        D=dcurve(1.72+.03*(1-f),.52*f,1.53+.05*(1-f),.40,56); N=150; o=uvmesh('nst_pl%d'%i,[(r*math.cos(TAU*k/N),r*math.sin(TAU*k/N),z) for k in range(N) for r,z in D],N,N,56,'nst_p%d'%i,L=L); I.anim(o,'rotz',W,.3*i)
    for (x0,z0),(x1,z1) in(((1.51,-.80),(1.262,-.862)),((1.51,-.80),(1.852,-.838))): N=120; o=uvmesh('nst_leg',[(r*math.cos(TAU*k/N),r*math.sin(TAU*k/N),z) for k in range(N) for r,z in[(x0+(x1-x0)*q/4,z0+(z1-z0)*(q/4)**1.6) for q in range(5)]],N,N,5,'nst_px',(True,False),L=L)
    h=MB(); D_=lambda f,t_:(1.72+.52*f*math.cos(t_+.40*math.sin(t_)),1.53*.52*f*math.sin(t_))
    for k in(0,2):
        pts=[]
        for i in range(541): u=i/540; a=TAU*3*u; r,z=D_(1.012,TAU*(u+k/4)); pts.append((r*math.cos(a),r*math.sin(a),z))
        tube(h,pts,.0036,M['nst_line'],6,False)
    o=put(h,'line',L,0,True,True); o.visible_shadow=False; I.anim(o,'rotz',W,0); PL=[]
    for k in range(15): a=TAU*k/15; l=bpy.data.lights.new('pl','POINT'); l.energy=9; l.color=(1,.70,.84) if k%2 else (.55,.90,1); l.shadow_soft_size=.24; o=bpy.data.objects.new('pl',l); bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@L@T_((1.74*math.cos(a),1.74*math.sin(a),0)); o['lg']='glow'; o.visible_camera=False; o.visible_glossy=False; PL.append(l)
    def burn(t):
        """불씨에서 자라는 플라스마: 바깥 막부터 잦아들었다가, 가운데 가는 고리에서 시작해 밖으로 한 겹씩 차오른다"""
        q=I.lt(t,ACT[0]); A=[]
        for i in range(7): lo=(0,0,0,.10,.25,.45,.6)[i]; off=ease((q-1.6-.20*i)/1.5); on=ease((q-4.6-.42*(6-i))/1.9); A.append(1-(1-lo)*(off-on)); setv('nst_p%d'%i,'AMP',A[i])
        e=1-ease((q-1.6)/1.3)+ease((q-7.3)/1.9); setv('nst_px','AMP',e); setv('nst_line','AMP',e); w=.12+.88*(.45*A[0]+.25*A[1]+.15*A[3]+.15*A[5])
        for l in PL: l.energy=9*w
    drive('nst_burn',burn)
def cable_stub(R,x,y,rot):
    """초전도 도체 단면을 수십 배로 키운 조형물"""
    b=MB(); s=MB(); L=T_((x,y,0))@RZ(rot)@Matrix.Scale(.78,4); b.b(-.40,.40,-.56,.56,.02,.09,M['nst_seal']); b.b(-.42,.42,-.58,.58,.09,.62,M['nst_whm']); b.b(-.43,.43,-.59,.59,.62,.65,M['nst_ti']); conductor(b,s,T_((0,0,1.17))@RX(math.radians(-90)))
    b.b(-.3,.3,-.36,-.3,.65,.86,M['nst_ti']); b.b(-.3,.3,.2,.26,.65,.86,M['nst_ti']); put(b,'stub',L,.005); put(s,'stubs',L,0)
DR=4.20          # 주름관 끝과 탱크 노즐이 맞닿는 자리(토카막 축에서 잰 거리)
def injector(R):
    """중성입자빔 가열장치를 닮은 진공 탱크. 217도 포트의 축 위에 놓여 주름관과 플랜지로 이어진다"""
    a=CUT[1]+TAU/16; r=DR+1.945; p=(TC[0]+r*math.cos(a),TC[1]+r*math.sin(a)); yaw=a-math.pi
    L=T_((p[0],p[1],0))@RZ(yaw); b=MB(); s=MB(); g=MB(); X_=Vector((1,0,0)); z=TC[2]; Q=[(.001,-1.36),(.3,-1.33),(.5,-1.24),(.62,-1.1),(.66,-.95),(.66,1.05),(.6,1.2),(.42,1.32),(.27,1.36),(.27,1.9)]
    b.fr=s.fr=T_((0,0,z))@RY(math.pi/2); b.lathe((0,0,0),Q,M['nst_wht'],72); [s.lathe((0,0,x),[(.655,-.045),(.75,-.045),(.75,-.004),(.75,.004),(.75,.045),(.655,.045)],M['nst_ti'],72) for x in(-.95,.1,1.05)]; [boltring(s,(0,0,x+.045),(0,0,1),.705,.014,30) for x in(-.95,.1,1.05)]; [b.lathe((0,0,x),[(.661,-.012),(.668,-.012),(.668,.012),(.661,.012)],M['nst_steel'],72) for x in(-.62,.62)]
    b.fr=s.fr=Matrix(); 
    for x in(-.7,.8):
        b.b(x-.16,x+.16,-.66,.66,.02,.05,M['nst_ti']); b.b(x-.09,x+.09,-.52,.52,z-.72,z-.66,M['nst_ti'])
        for e in(-1,1): b.b(x-.09,x+.09,e*.50-.03,e*.50+.03,.05,z-.66,M['nst_ti']); b.b(x-.012,x+.012,e*.50-.10*e,e*.24,z-.95,z-.72,M['nst_ti']); s.rod((x,e*.47,.10),(x,-e*.47,z-.78),.016,M['nst_steel'],12); [s.cyl((x+q,e*.60,.05),.018,.02,M['nst_steel'],6) for q in(-.11,.11)]; vs=[(e*.10,z-.66),(e*.50,z-.66),(e*.50,z-.42),(e*.40,z-.53),(e*.25,z-.615)]; b.add([(x+q,u,v) for q in(-.05,.05) for u,v in vs],[(0,1,2,3,4),(9,8,7,6,5)]+[(i,(i+1)%5,(i+1)%5+5,i+5) for i in range(5)],M['nst_ti'])
    for x,a in((-.4,.9),(.42,.9)): d=Vector((0,math.sin(a),math.cos(a))); c=Vector((x,0,z)); s.cyl(c+d*.6,.17,.3,M['nst_steel'],40,axis=d); flange(s,c+d*.9,d,.225,'nst_ti',.02,12); s.cyl(c+d*.925,.12,.004,M['nst_blg'],40,axis=d)
    d=Vector((0,0,1)); s.cyl((.1,0,z+.62),.2,.42,M['nst_foil'],36); flange(b,(.1,0,z+1.08),d,.27,'nst_ti',.02,14); tube(s,pipe([(.1,0,z+1.1),(.1,0,3.42),(.1,-1.9,3.42)],.25),.1,M['nst_foil'],18); tube(s,pipe([(-1.0,.3,z+.4),(-1.15,.55,z+.2),(-1.15,.6,.3),(-1.5,.6,.06)],.15),.026,M['nst_cable'],10); tube(s,pipe([(-1.0,.2,z+.45),(-1.2,.5,z+.3),(-1.22,.66,.3),(-1.6,.7,.06)],.15),.02,M['nst_cable'],10)
    put(b,'nbi',L,.004); put(s,'nbis',L,0)
def meissner(a,c):
    """초전도체가 자기력선을 밀어내는 모양: 원 둘레를 돌아가는 흐름선"""
    def fn(x,k):
        X_=x-c[0]; f=k-c[1]; s=1 if f>=0 else -1; f=abs(f)
        lo,hi=math.sqrt(max(0,a*a-X_*X_)),f+a+1
        for _ in range(40):
            m=(lo+hi)/2; v=m*(1-a*a/max(1e-9,X_*X_+m*m)); lo,hi=(m,hi) if v<f else (lo,m)
        return c[1]+s*(lo+hi)/2
    return fn
def rail(b,P,h=.46,m='nst_ti',closed=False):
    """무릎 높이 난간: 가는 기둥과 강선 두 줄. 전시물과 관람 자리를 나눈다"""
    for p in P: b.cyl((p[0],p[1],.02),.055,.012,M['nst_steel'],32); b.cyl((p[0],p[1],.03),.0115,h-.03,M[m],16); b.sph((p[0],p[1],h),.0165,M['nst_steel'],8)
    for a,c in zip(P,P[1:]): [b.rod((*a,z),(*c,z),.0045,M['nst_steel'],8) for z in(h-.03,h*.55)]
def pane(b,x0,x1,y0,y1,z0,z1,m='nst_case'):
    """네 면이 유리 한 겹인 상자"""
    b.add([(x,y,z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))],[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],M[m])
def vitrine(x,y,k,rot=0.,h=.94,w=.60,g=.60,s=1.05):
    """성과 진열대: 흰 받침, 유리 상자, 위에서 비추는 얇은 등"""
    def parts():
        b=MB(); q=MB(); l=MB(); e=w/2; b.b(-e+.05,e-.05,-e+.05,e-.05,.02,.08,M['nst_seal']); b.b(-e,e,-e,e,.08,h-.02,M['nst_whm']); b.b(-e,e,-e,e,h-.012,h,M['nst_ti']); b.b(-e+.02,e-.02,-e+.02,e-.02,h,h+.006,M['nst_gph']); c=e-.012
        pane(q,-c,c,-c,c,h+.006,h+g); [b.b(x*c-.0035,x*c+.0035,y*c-.0035,y*c+.0035,h+.006,h+g,M['nst_steel']) for x in(-1,1) for y in(-1,1)]
        b.b(-e,e,-e,e,h+g,h+g+.022,M['nst_ti']); l.b(-e+.06,e-.06,-e+.06,e-.06,h+g-.004,h+g,M['nst_lw2']); return [(b,.004,False,False),(q,0,False,False),(l,0,False,True)]
    L=T_((x,y,0))@RZ(rot); proto('vit',parts,L); show(k,L@T_((0,0,h+.008))@Matrix.Scale(s,4))
def roundtable(R,x,y,k,rad=1.30,n=8,seed=0):
    """둥근 기획 탁자: 가운데에 연구 모형, 둘레에 의자와 서류"""
    b=R.mb(); g=R.mb(); r=R_(seed); b.lathe((x,y,0),[(.001,.715),(rad-.10,.715),(rad-.012,.735),(rad,.745),(rad-.006,.757),(.44,.757),(.44,.752),(.001,.752)],M['nst_wht'],120); b.lathe((x,y,0),[(.415,.752),(.44,.752),(.44,.760),(.415,.760),(.415,.752)],M['nst_ti'],96); b.cyl((x,y,.752),.414,.004,M['nst_gph'],96)
    b.lathe((x,y,0),[(.001,.715),(.62,.715),(.40,.66),(.20,.45),(.17,.25),(.30,.075),(.52,.045),(.54,.02),(.001,.02)],M['nst_tix'],96); show(k,T_((x,y,.758))@RZ(seed)@Matrix.Scale(1.05,4))
    for i in range(n):
        a=TAU*(i+.5)/n+.1; ochair(R,x+(rad+.42)*math.cos(a),y+(rad+.42)*math.sin(a),a+math.pi/2+r.uniform(-.25,.25)); c=(x+(rad-.36)*math.cos(a),y+(rad-.36)*math.sin(a))
        if i%2==0: b.box((*c,.7605),(.21,.297,.006),M['nst_pom'],a+math.pi/2+r.uniform(-.2,.2)); b.box((c[0]+.2*math.sin(a),c[1]-.2*math.cos(a),.762),(.012,.14,.008),M['nst_blk'],a+r.uniform(-.4,.4))
        else: b.box((*c,.7625),(.26,.185,.009),M['nst_blg'],a+math.pi/2+r.uniform(-.15,.15)); b.lathe((x+(rad-.30)*math.cos(a+.24),y+(rad-.30)*math.sin(a+.24),.757),[(.001,.004),(.030,.004),(.034,.10),(.032,.10),(.028,.008)],M['nst_glass'],24)
    b.fr=g.fr=T_((x,y,0)); rev(b,[(.86,2.46),(.92,2.46),(.92,2.50),(.86,2.50)],0,TAU,120,M['nst_ti']); rev(g,[(.872,2.452),(.908,2.452),(.908,2.459),(.872,2.459)],0,TAU,120,M['nst_lw']); b.fr=g.fr=Matrix(); [b.rod((x+.89*math.cos(a),y+.89*math.sin(a),2.5),(x+.89*math.cos(a),y+.89*math.sin(a),3.0),.003,M['nst_steel'],6) for a in(.3,2.4,4.5)]
    R.glow(x,y,2.44,1.5,1.5,26,(.98,.98,1)); put(b,'rtab',None,.002); put(g,'rtabg',None,0,True,True)
def room1(R):
    cx,cy,_=TC; b=R.mb(); g=R.mb(); s=R.mb()
    tokamak(R)
    # 기단: 코일 수와 같은 16각 강판. 구획마다 이음매, 빛 띠는 두지 않는다
    b.fr=s.fr=g.fr=T_((cx,cy,0))@RZ(CUT[1]); rev(b,[(.001,.02),(3.86,.02),(3.86,.12),(.001,.12)],0,TAU,16,M['nst_plate']); rev(s,[(3.86,.02),(4.26,.02),(4.26,.115),(4.23,.135),(3.86,.135)],0,TAU,16,M['nst_ti'])
    for i in range(16): s.fr=T_((cx,cy,0))@RZ(CUT[1]+TAU*i/16); s.b(.6,4.24,-.004,.004,.119,.1362,M['nst_seal']); [s.cyl((4.04*math.cos(a_),4.04*math.sin(a_),.135),.020,.006,M['nst_steel'],6) for a_ in(.10,.196,.292)]
    for r in(1.2,2.4): b.fr=T_((cx,cy,0))@RZ(CUT[1]); rev(b,[(r,.12),(r+.03,.12),(r+.03,.126),(r,.126)],0,TAU,16,M['nst_steel'])
    b.fr=s.fr=g.fr=Matrix()
    # 바닥에 새긴 자기력선(천장과 같은 곡선): 강철 상감
    fn=meissner(4.3,(cx,cy))
    for i,k in enumerate(np.arange(.9,11.3,.52)):
        P=[(float(x),fn(x,k)) for x in np.arange(.05,17.8,.1)]; P=[p for p in P if .62<p[1]<11.45]
        if len(P)>3: blade(s,P,.0195,.0222,.014 if i%4 else .026,M['nst_steel'])
    injector(R); cable_stub(R,13.6,10.05,math.radians(71)); lectern(R,cx+5.15*math.cos(math.radians(165)),cy+5.15*math.sin(math.radians(165)),math.radians(-135),'nst_ui0')
    rail(s,[(cx+4.75*math.cos(a),cy+4.75*math.sin(a)) for a in np.radians(np.arange(40,203,11.25))])
    # 천장: 자기력선을 따라 휘는 티타늄 날. 빛은 세 줄만
    fins(R,.15,17.8,meissner(3.55,(cx,cy)),lit=26); b.fr=g.fr=T_((cx,cy,0)); rev(b,[(3.42,3.30),(3.50,3.30),(3.50,3.6),(3.42,3.6)],0,TAU,160,M['nst_ti']); b.fr=Matrix(); g.fr=Matrix()
    for i in range(16): g.fr=T_((cx,cy,0)); rev(g,[(1.75,3.565),(3.15,3.565),(3.15,3.57),(1.75,3.57)],TAU*i/16+.03,TAU*(i+1)/16-.03,8,M['nst_lsoft'],cap=M['nst_lsoft'])
    g.fr=Matrix(); R.glow(cx,cy,3.55,5.4,5.4,120,(.95,.98,1))
    # 끝벽: 난류 화면과 틀
    X_=17.88; b.b(X_-.16,X_,.5,11.32,.02,.22,M['nst_ti']); b.b(X_-.16,X_,.5,11.32,3.36,3.56,M['nst_ti']); ledwall(R.F,X_-.09,.55,11.28,.24,3.34,'nst_turb',1.25)
    # 왼쪽: 기획 탁자와 출연(연) 성과 진열대
    roundtable(R,4.6,17.0,14,seed=2)
    for i,k in enumerate((2,16,13,15,5,21,12,19,11,10,17,8)): vitrine(8.7+(i%6)*1.5+(.75 if i>5 else 0),15.85 if i<6 else 17.75,k,.3*math.sin(i*2.1))
    fill(R,1.5,16.5,15,19,420); fill(R,1.5,16.5,2,10.4,820); R.glow(9.,8.,.2,15,6,42,(.97,.98,1),up=True)
    put(b,'r1',None,.003); put(s,'r1s',None,.002); put(g,'r1g',None,0,True,True)
    spots(R,[((4.4,9.6),(8.6,8.2,1.4),230,34,(1,.96,.9)),((6.2,10.4),(9.2,8.6,2.2),210,34,(1,.96,.9)),((12.6,10.3),(11.2,8.4,1.6),220,36,(.95,.98,1)),((4.0,3.6),(6.8,4.6,1.6),180,40,(1,.95,.88)),((11.8,10.7),(13.6,10.05,1.0),70,30,(1,.96,.9)),((2.6,4.4),(4.9,2.4,1.8),130,40,(1,.96,.92)),((15.2,3.0),(12.6,4.6,1.8),190,40,(.92,.97,1))])
# ---------- 2. 원자 23개 (융합연구부) ----------
FCC=[[.614,-.892,.518],[.344,-1.451,2.251],[-1.06,-.127,.504],[-1.33,-.686,2.236],[1.33,.686,1.139],[1.06,.127,2.872],[-.344,1.451,1.125],[-.614,.892,2.857],[.358,.789,1.998],[-.837,.382,1.681],[-.135,-.28,2.554],[-.358,-.789,1.377],[.837,-.382,1.695],[.135,.28,.822]]      # 면심입방 단위격자 14개(꼭짓점 8 + 면 6)
BCC=[[-.489,-3.143,.694],[-.721,-3.313,2.541],[-2.238,-2.507,.533],[-2.471,-2.677,2.379],[.126,-1.394,.933],[-.107,-1.564,2.779],[-1.624,-.758,.771],[-1.856,-.928,2.617],[-1.172,-2.035,1.656]]      # 체심입방 단위격자 9개(꼭짓점 8 + 중심 1). 14+9=23
CO=(27.3,7.75)
KIND='C W C C T C R C G G G G G G C C W R C T W C H'.split()      # G 유리 원자(안에 전시물) H 큰 유리 원자 C 크롬 W 흰 세라믹 R 붉은 래커 T 티타늄
RAD={'G':.37,'H':.50,'C':.28,'W':.27,'R':.28,'T':.26}
def fit(name,x,y,z,size,rot=0,tilt=None,L=None):
    """실사 모델을 size 크기에 맞춰 중심을 맞춰 놓는다"""
    import assets as A_; lo,hi,_=A_.dims(A_.asset(name)); k=size/max(hi[i]-lo[i] for i in range(3)); c=Vector(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2])); o=bpy.data.objects.new('i_'+name,None); o.instance_type='COLLECTION'; o.instance_collection=A_.asset(name); bpy.context.scene.collection.objects.link(o); o.matrix_world=CUR.F@(L or Matrix())@T_((x,y,z))@RZ(rot)@(tilt or Matrix())@Matrix.Scale(k,4)@T_(-c); return o
def ribbon(mb,P,U_,w,t,m,n=14):
    """단면이 타원인 둥근 리본. U_: 폭 방향, 양 끝은 가늘어진다"""
    L=len(P); vs=[]
    for i in range(L):
        T=(P[min(i+1,L-1)]-P[max(i-1,0)]).normalized(); u=(U_[i]-T*T.dot(U_[i])).normalized(); v=T.cross(u); k=min(1,.25+i/7,.25+(L-1-i)/7); vs+=[P[i]+u*(w*k*math.cos(TAU*q/n))+v*(t*math.sin(TAU*q/n)) for q in range(n)]
    mb.add(vs,[(i*n+q,i*n+(q+1)%n,(i+1)*n+(q+1)%n,(i+1)*n+q) for i in range(L-1) for q in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range((L-1)*n,L*n))],m)
def helix(mb,c0,c1,r,turns,w,t,m,ph=0.):
    c0,c1=Vector(c0),Vector(c1); ax=(c1-c0).normalized(); u=ax.orthogonal().normalized(); v=ax.cross(u); n=int(turns*30); f=lambda i:TAU*turns*i/n+ph
    P=[c0+(c1-c0)*i/n+(u*math.cos(f(i))+v*math.sin(f(i)))*r for i in range(n+1)]; ribbon(mb,P,[ax]*(n+1),w,t,m); return P[0],P[-1]
def blisk(s,c,r0=.075,r1=.215,n=34,ax=(0,1,0),k=1.):
    """터빈 날개바퀴: 비틀린 날개(두께 있음), 원판, 허리띠, 축"""
    A=aim(c,ax); o=s.fr; s.fr=o@A@Matrix.Scale(k,4); s.lathe((0,0,0),[(.022,-.085),(.034,-.085),(.036,-.05),(.055,-.042),(r0,-.036),(r0,.036),(.055,.042),(.036,.05),(.03,.10),(.022,.12),(.001,.125)],M['nst_steel'],64); [s.cyl((.047*math.cos(a),.047*math.sin(a),.040),.0045,.006,M['nst_tid'],6) for a in np.arange(0,TAU,TAU/12)]
    for i in range(n):
        b=TAU*i/n; d=Vector((math.cos(b),math.sin(b),0)); w=Vector((-math.sin(b),math.cos(b),0)); z=Vector((0,0,1)); vs=[]; K=5
        for q in range(K):
            f=q/(K-1); R=r0-.004+(r1-r0+.004)*f; tw=.95-.55*f; c_=.030-.004*f; t=.0034*(1-.55*f); C=w*math.sin(tw)+z*math.cos(tw); N_=w*math.cos(tw)-z*math.sin(tw)
            vs+=[d*R+C*c_*u+N_*(t*h+.009*(1-u*u)) for u,h in((-1,0),(-.4,1),(.35,1),(1,0),(.35,-1),(-.4,-1))]
        s.add(vs,[(q*6+e,q*6+(e+1)%6,(q+1)*6+(e+1)%6,(q+1)*6+e) for q in range(K-1) for e in range(6)]+[tuple(range((K-1)*6,K*6))],M['nst_ti'])
    s.fr=o
def conductor(b,s,A):
    """초전도 도체 단면: 강철 재킷 안에 여섯 갈래로 꼰 구리 가닥. +Z 가 잘라 낸 면"""
    o1,o2=b.fr,s.fr; s.fr=o2@A; b.fr=o1@A; r=R_(5); q=.44; k=.13; sq=[(sx*(q-k)+k*math.cos(a),sy*(q-k)+k*math.sin(a)) for sx,sy,a_ in((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)) for a in(math.pi/2*(a_+i/8) for i in range(9))]; ci=[(.365*math.cos(a),.365*math.sin(a)) for a in(math.atan2(v,u) for u,v in sq)]; n=len(sq); z0,z1=-.5,.40
    vs=[(u,v,z) for P,z in((sq,z0),(sq,z1),(ci,z1),(ci,z0)) for u,v in P]; b.add(vs,[(e*n+j,e*n+(j+1)%n,(e+1)*n+(j+1)%n,(e+1)*n+j) for e in(0,2) for j in range(n)],M['nst_steel']); mc=[(u*.93+a*.07,v*.93+c*.07) for (u,v),(a,c) in zip(ci,sq)]; vs=[(u,v,z1) for P in(sq,mc,ci) for u,v in P]; b.add(vs,[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],M['nst_tix']); s.add(vs,[(n+j,n+(j+1)%n,2*n+(j+1)%n,2*n+j) for j in range(n)],M['nst_red'])
    b.cyl((0,0,-.5),.36,.02,M['nst_blk'],48)
    for p in range(6):
        a=TAU*p/6+.2; cx,cy=.232*math.cos(a),.232*math.sin(a); tube(s,[(.232*math.cos(a+z*.5),.232*math.sin(a+z*.5),z) for z in np.linspace(-.48,.44,7)],.111,M['nst_foil'],28)
        for i in range(61):
            f=i*2.399963; e=.0122*math.sqrt(i)*1.04
            if e<.103: s.cyl((cx+e*math.cos(f),cy+e*math.sin(f),.36),.0085,.115+r.uniform(-.004,.012),M['nst_strand'],10)
    s.lathe((0,0,-.48),[(.098,0),(.108,0),(.108,.96),(.098,.96),(.098,0)],M['nst_steel'],36); b.fr,s.fr=o1,o2
def exhibit(k,b,s,g):
    """연구 성과 모형(반지름 .28 m, 높이 .5 m 안). z=0 이 받침 위. b 는 모서리를 깎는다"""
    X_,Y_,Z_=Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))
    if k==2:                                                                              # 위성
        c=Vector((0,0,.27)); b.box(tuple(c),(.15,.15,.19),M['nst_foil'],-.35); [b.box(tuple(c+Z_*e*.1),(.162,.162,.012),M['nst_ti'],-.35) for e in(-1,1)]; s.lathe((0,0,.385),[(.001,.0),(.05,.010),(.092,.042),(.0935,.040),(.05,.004),(.001,-.004)],M['nst_wht'],48); [s.rod((.08*math.cos(a),.08*math.sin(a),.418),(0,0,.475),.0022,M['nst_steel'],6) for a in(.4,2.5,4.6)]; s.cyl((0,0,.468),.012,.014,M['nst_ti'],16)
        s.cyl((0,0,.0),.10,.010,M['nst_ti'],48); s.cyl((0,0,.01),.012,.16,M['nst_steel'],16)
        for e in(-1,1):
            d=Vector((math.cos(-.35),math.sin(-.35),0))*e; w=Vector((-d.y,d.x,0)); s.rod(c,d*.12+c,.005,M['nst_steel'],10)
            for q in range(2):
                p=c+d*(.17+q*.088); b.box(tuple(p),(.150,.082,.005),M['nst_ti'],-.35)
                for i in range(5):
                    for j in range(3): b.box(tuple(p+w*(i-2)*.029+d*(j-1)*.026+Z_*.0032),(.027,.024,.0016),M['nst_cell'],-.35)
        s.cyl(c+Vector((.05,.09,.03)),.022,.05,M['nst_blk'],24,.03,axis=Vector((.45,.85,.2)))
    elif k==3:                                                                            # 지구 내부: 암석 결의 단면
        c=(0,0,.25); t=np.linspace(-math.pi/2,math.pi/2,41); a0,a1=.9,.9+TAU*.74; s.fr=RZ(4.79); rev(s,[(.24*math.cos(u),.25+.24*math.sin(u)) for u in t],a0,a1,72,M['nst_rock'],False)
        for a in(a0,a1): s.add([(.2385*math.cos(u)*math.cos(a),.2385*math.cos(u)*math.sin(a),.25+.2385*math.sin(u)) for u in t],[tuple(range(41))],M['nst_geo'])
        s.fr=Matrix(); s.sph(c,.084,M['nst_brass'],24); s.lathe((0,0,0),[(.001,0),(.085,0),(.085,.008),(.02,.016),(.012,.03),(.012,.05),(.001,.05)],M['nst_steel'],40)
    elif k==5:                                                                            # 전지 묶음: 금속 캔과 단자
        for i in range(4):
            for j in range(3):
                x,y=(i-1.5)*.088,(j-1)*.088; s.lathe((x,y,.035),[(.001,0),(.036,0),(.038,.004),(.038,.026)],M['nst_steel'],36); s.lathe((x,y,.035),[(.0384,.020),(.0386,.022),(.0386,.214),(.0384,.216)],M['nst_wrap'],36); s.lathe((x,y,.035),[(.038,.214),(.038,.226),(.0345,.230),(.0345,.234),(.038,.238),(.0375,.250),(.034,.254),(.001,.254)],M['nst_steel'],36); s.lathe((x,y,.289),[(.024,0),(.024,.003),(.001,.003)],M['nst_blk'],28); s.lathe((x,y,.292),[(.014,0),(.013,.008),(.001,.009)],M['nst_nick'],24)
        for z in(.03,.262): [b.b(-.185,.185,y-.006,y+.006,z,z+.026,M['nst_pom']) for y in(-.137,-.044,.044,.137)]; [b.b(x-.006,x+.006,-.137,.137,z,z+.026,M['nst_pom']) for x in(-.181,-.088,0,.088,.181)]
        b.b(-.20,.20,-.155,.155,0,.03,M['nst_ti']); [b.b(e*.194-.004,e*.194+.004,-.145,.145,.03,.29,M['nst_ti']) for e in(-1,1)]
        for y in(-.088,0,.088): b.b(-.150,.150,y-.013,y+.013,.301,.3035,M['nst_nick']); [s.cyl((x+q,y,.3035),.0022,.0008,M['nst_tid'],8) for x in(-.132,-.044,.044,.132) for q in(-.006,.006)]
        for e in(-1,1): b.b(.150*e-.012,.150*e+.012,-.10,.10,.3035,.307,M['nst_cop']); s.cyl((.150*e,.0,.307),.010,.018,M['nst_brass'],20); tube(s,bez((.15*e,0,.322),(.15*e,-.04,.39),(.21*e,-.10,.36),(.215*e,-.15,.02),22),.0085,M['nst_cable'],12)
    elif k==6:                                                                            # 웨이퍼
        for i in range(6): s.cyl((-.15+i*.06,0,.235),.2,.0035,M['nst_wafer'],96,axis=Vector((1,.0,.10)))
        for y in(-.10,.10): b.b(-.20,.20,y-.012,y+.012,0,.10,M['nst_pom']); [b.b(-.185+i*.02,-.177+i*.02,y-.02,y+.02,.03,.12,M['nst_pom']) for i in range(19)]
        b.b(-.20,.20,-.10,.10,0,.014,M['nst_pom'])
    elif k==7:                                                                            # 단백질: 둥근 리본
        P=[]
        for c0,c1,m,ph in(((-.13,-.02,.07),(-.09,.03,.44),'pa',0),((.02,.12,.06),(.07,.09,.42),'pc',2.),((.13,-.08,.12),(.02,-.13,.43),'pb',4.)): P.append(helix(s,c0,c1,.052,5.4,.021,.0055,M['nst_'+m],ph))
        for e in range(4): u=Vector((.9,.42,0)).normalized(); q=[Vector((-.05,-.045,.12+.0))+u*(e*.044)+Vector((.014*math.sin(v*7.5+e),.016*math.sin(v*5.),.26*v)) for v in np.linspace(0,1,40)]; ribbon(s,q if e%2 else q[::-1],[u]*40,.0165,.0045,M['nst_pb' if e%2 else 'nst_pa'])
        for p,q in((P[0][1],P[1][1]),(P[1][0],P[2][0]),(P[2][1],Vector((-.05,-.045,.38)))): z=.09 if p.z>.25 else -.07; tube(s,bez(p,p+Vector((0,0,z)),q+Vector((0,0,z)),q,22),.0055,M['nst_pb'],12)
        s.cyl((0,0,0),.12,.010,M['nst_ti'],56); s.cyl((0,0,.01),.004,.11,M['nst_steel'],10)
    elif k==8:                                                                            # 터빈 날개바퀴
        blisk(s,(0,-.02,.26)); b.b(-.10,.10,-.07,.07,0,.018,M['nst_ti']); b.b(-.022,.022,.055,.078,.018,.27,M['nst_ti']); s.cyl((0,.05,.26),.034,.035,M['nst_blk'],32,axis=Y_)
    elif k==10:                                                                           # 규소 단결정
        s.lathe((-.05,0,.012),[(.001,0),(.10,0),(.112,.02),(.113,.27),(.108,.31),(.085,.36),(.045,.395),(.014,.41),(.009,.43),(.010,.47),(.001,.475)],M['nst_ingot'],72); [s.cyl((.10+i*.045,-.05+i*.02,.115),.105,.0035,M['nst_wafer'],72,axis=Vector((1,-.2,.16))) for i in range(3)]; b.b(-.19,.24,-.14,.14,0,.012,M['nst_ti']); b.b(.08,.23,-.09,-.07,.012,.05,M['nst_pom']); b.b(.08,.23,.02,.04,.012,.05,M['nst_pom'])
    elif k==11:                                                                           # 얼음 기둥
        s.fr=T_((0,0,.21))@RY(.10); s.cyl((-.25,0,0),.075,.5,M['nst_ice'],56,axis=X_); s.fr=Matrix()
        for x in(-.16,.16): z=.21-.1*x; vs=[(-.12,0),(.12,0),(.12,z+.01),(.085,z+.01),(.0,z-.085),(-.085,z+.01),(-.12,z+.01)]; k_=len(vs); b.add([(x+e,u,v) for e in(-.012,.012) for u,v in vs],[(0,1,4),(1,2,3,4),(0,4,5,6),(k_+4,k_+1,k_),(k_+4,k_+3,k_+2,k_+1),(k_+6,k_+5,k_+4,k_)]+[(i,k_+i,k_+(i+1)%k_,(i+1)%k_) for i in range(k_)],M['nst_ti'])
        b.b(-.22,.22,-.13,.13,0,.012,M['nst_ti'])
    elif k==12:                                                                           # 연료전지 묶음
        for i in range(44): x=-.165+i*.0076; b.b(x,x+.0058,-.105,.105,.075,.325,M['nst_gph' if i%2 else 'nst_steel'])
        for e in(-1,1): b.b(e*.195-.018,e*.195+.018,-.125,.125,.055,.345,M['nst_ti']); [s.cyl((e*.213,y,z),.016,.014*e if e>0 else .014,M['nst_steel'],6,axis=X_*e) for y in(-.112,0,.112) for z in(.068,.332)]
        [s.rod((-.21,y,z),(.21,y,z),.006,M['nst_steel'],12) for y in(-.112,0,.112) for z in(.068,.332)]; [(s.cyl((.213,y,z),.024,.045,M['nst_brass'],28,axis=X_),s.cyl((.250,y,z),.030,.012,M['nst_steel'],6,axis=X_)) for y in(-.06,.06) for z in(.13,.27)]; [b.b(x-.02,x+.02,-.13,.13,0,.055,M['nst_blk']) for x in(-.13,.13)]
        tube(s,pipe([(.26,.06,.27),(.29,.06,.27),(.29,.06,.0)],.03),.017,M['nst_foil'],14)
    elif k==13:                                                                           # 연료봉 다발
        n=9; p=.0225; c0=(n-1)/2
        for i in range(n):
            for j in range(n): s.cyl(((i-c0)*p,(j-c0)*p,.045),.0078,.385,M['nst_brass' if (i,j) in((2,2),(2,6),(6,2),(6,6),(4,4)) else 'nst_steel'],14)
        e=n*p/2+.004
        for z in(.10,.215,.33): [b.b(u-.0009,u+.0009,-e,e,z,z+.028,M['nst_ti']) for u in np.linspace(-e,e,n+1)]; [b.b(-e,e,u-.0009,u+.0009,z,z+.028,M['nst_ti']) for u in np.linspace(-e,e,n+1)]
        b.b(-e,e,-e,e,.030,.046,M['nst_ti']); [b.b(x*e*.8-.016,x*e*.8+.016,y*e*.8-.016,y*e*.8+.016,0,.03,M['nst_ti']) for x in(-1,1) for y in(-1,1)]; b.b(-e,e,-e,e,.43,.446,M['nst_ti']); [b.b(-e,e,y*e-.006*y-.006,y*e-.006*y+.006,.446,.475,M['nst_ti']) for y in(-1,1)]; [s.cyl((x*.07,y*.07,.446),.010,.03,M['nst_steel'],16) for x in(-1,1) for y in(-1,1)]
    elif k==14:                                                                           # 전파 망원경
        s.lathe((0,0,0),[(.001,0),(.13,0),(.13,.012),(.075,.03),(.05,.14),(.05,.16),(.001,.16)],M['nst_wht'],48); [b.b(e*.072-.010,e*.072+.010,-.03,.05,.15,.30,M['nst_ti']) for e in(-1,1)]; b.b(-.082,.082,-.03,.05,.14,.16,M['nst_ti']); s.cyl((-.09,.0,.27),.016,.18,M['nst_steel'],24,axis=X_)
        s.fr=T_((0,0,.27))@RX(math.radians(48))@T_((0,0,.05)); P=[(q,.62*q*q) for q in np.linspace(.001,.225,16)]; s.lathe((0,0,0),P,M['nst_wht'],80); s.lathe((0,0,-.006),P[::-1],M['nst_ti'],80); s.lathe((0,0,0),[(.2235,.0306),(.229,.031),(.229,.024),(.2235,.0245)],M['nst_ti'],80)
        for i in range(16): a=TAU*i/16; c,d=math.cos(a),math.sin(a); s.add([(q*c-e*d,q*d+e*c,z) for e in(-.0015,.0015) for q,z in((.03,-.035),(.12,-.018),(.222,.022),(.12,.0025),(.03,-.006))],[(0,1,2,3,4),(9,8,7,6,5),(0,5,6,1),(1,6,7,2)],M['nst_ti'])
        [s.rod((.15*math.cos(a),.15*math.sin(a),.014),(.02*math.cos(a),.02*math.sin(a),.165),.0028,M['nst_steel'],8) for a in(.785,2.356,3.927,5.498)]; s.lathe((0,0,.16),[(.001,0),(.028,.006),(.03,.012),(.001,.016)],M['nst_wht'],32); s.cyl((0,0,0),.022,.05,M['nst_steel'],24,.012); s.fr=Matrix()
    elif k==15:                                                                           # 단층촬영 장치
        s.fr=T_((0,.05,.255))@RX(math.pi/2); s.lathe((0,0,0),[(.108,-.055),(.120,-.082),(.205,-.085),(.232,-.066),(.238,-.03),(.238,.03),(.232,.066),(.205,.085),(.120,.082),(.108,.055),(.108,-.055)],M['nst_wht'],96); s.lathe((0,0,0),[(.1085,-.02),(.1055,-.02),(.1055,.02),(.1085,.02)],M['nst_blg'],80); s.lathe((0,0,.0835),[(.165,0),(.172,.0),(.172,.0016),(.165,.0016)],M['nst_ti'],80); g.lathe((0,0,.0835),[(.126,0),(.129,.0),(.129,.0016),(.126,.0016)],M['nst_lw2'],80); s.fr=Matrix()
        b.b(-.17,.17,-.02,.12,0,.055,M['nst_wht']); b.b(-.05,.05,-.27,-.10,0,.17,M['nst_whm']); b.b(-.056,.056,-.29,.10,.170,.180,M['nst_gph']); b.b(-.052,.052,-.288,.08,.180,.194,M['nst_pom']); b.b(-.034,.034,.02,.075,.194,.208,M['nst_gph']); b.b(.10,.15,-.040,-.034,.30,.335,M['nst_blg'])
    elif k==16:                                                                           # 로봇 집게
        s.lathe((0,0,0),[(.001,0),(.11,0),(.11,.012),(.062,.02),(.056,.03),(.056,.115),(.062,.12),(.062,.135),(.001,.135)],M['nst_ti'],56); boltring(s,(0,0,.135),Z_,.048,.005,8,'nst_tid'); b.b(-.115,.115,-.045,.045,.135,.215,M['nst_wrap']); b.b(-.118,.118,-.02,.02,.196,.222,M['nst_steel'])
        for e in(-1,1): b.b(e*.075-.030,e*.075+.030,-.030,.030,.222,.246,M['nst_ti']); vs=[(.092,.246),(.052,.246),(.060,.32),(.030,.38),(.030,.45),(.046,.455),(.052,.385),(.092,.325)]; k_=len(vs); b.add([(e*u,q,v) for q in(-.018,.018) for u,v in vs],[tuple(range(k_)),tuple(range(2*k_-1,k_-1,-1))]+[(i,k_+i,k_+(i+1)%k_,(i+1)%k_) for i in range(k_)],M['nst_ti']); b.b(e*.0305-.0035,e*.0305+.0035,-.015,.015,.385,.448,M['nst_rub'])
        s.sph((0,0,.418),.0262,M['nst_chr'],20); tube(s,bez((.05,.05,.16),(.10,.12,.18),(.12,.12,.05),(.09,.06,.012),18),.006,M['nst_cable'],10)
    elif k==17:                                                                           # 초전도 도체
        conductor(b,s,T_((0,-.02,.245))@RX(math.radians(62))@Matrix.Scale(.40,4)); [b.b(x-.014,x+.014,-.17,.12,0,.10,M['nst_ti']) for x in(-.11,.11)]; b.b(-.18,.18,-.19,.17,0,.012,M['nst_ti'])
    elif k==19:                                                                           # 인공 관절
        P=bez((-.055,0,.05),(-.035,0,.16),(-.03,0,.24),(.045,0,.315),26); tube(s,P,[.010+.024*(i/26)**.9 if i<21 else .034-.017*((i-20)/6) for i in range(27)],M['nst_ti'],28); tube(s,P[9:20],[.0245+.0125*(i/10) for i in range(11)],M['nst_tid'],28); d=(P[-1]-P[-2]).normalized(); s.cyl(P[-1]-d*.01,.0165,.05,M['nst_steel'],28,.0145,axis=d); c=P[-1]+d*.066; s.sph(tuple(c),.052,M['nst_wht'],32)
        s.fr=aim(c,(.45,0,.9)); t=np.linspace(math.pi/2,.02,20); s.lathe((0,0,.014),[(.0555*math.sin(v),.0555*math.cos(v)) for v in t]+[(.066*math.sin(v),.066*math.cos(v)) for v in t[::-1]]+[(.0555,0.)],M['nst_tix'],64); s.fr=Matrix(); s.lathe((-.055,0,0),[(.001,0),(.11,0),(.11,.010),(.016,.018),(.013,.06),(.001,.06)],M['nst_steel'],48)
    elif k==21:                                                                           # 위성용 반작용 바퀴
        b.b(-.13,.13,-.10,.10,0,.014,M['nst_ti']); [b.b(e*.075-.008,e*.075+.008,-.05,.09,.014,.17,M['nst_ti']) for e in(-1,1)]; s.fr=T_((0,0,.25))@RX(math.radians(58)); s.lathe((0,0,0),[(.001,-.055),(.06,-.055),(.075,-.045),(.185,-.04),(.200,-.028),(.200,.028),(.185,.04),(.075,.045),(.06,.055),(.045,.06),(.001,.06)],M['nst_tix'],96)
        for i in range(12): a=TAU*i/12; s.fr=T_((0,0,.25))@RX(math.radians(58))@RZ(a); [s.b(.07,.186,-.0035,.0035,e*.04-.005,e*.04+.009,M['nst_ti']) for e in(-1,1)]; [s.cyl((.192,0,e*.026),.0055,.010*e if e>0 else .010,M['nst_steel'],6,axis=Z_*e) for e in(-1,1)]
        s.fr=T_((0,0,.25))@RX(math.radians(58)); s.lathe((0,0,.06),[(.030,0),(.030,.012),(.012,.016),(.001,.016)],M['nst_brass'],40); s.fr=Matrix(); b.box((.0,-.115,.12),(.10,.045,.055),M['nst_wrap']); [s.cyl((x,-.142,.12),.012,.02,M['nst_brass'],20,axis=Vector((0,-1,0))) for x in(-.025,.025)]
def show(k,L):
    """모형 하나를 놓고 물체 목록을 돌려준다(메시는 함께 쓴다)"""
    if k==0:                                                                              # 식물 표본실
        def pot(): s=MB(); s.lathe((0,0,0),[(.001,.03),(.24,.03),(.27,0),(.001,0)],M['nst_gph'],56); [s.sph((.15*math.cos(a),.15*math.sin(a),.035),.028+.01*math.sin(a*3),M['nst_tid'],10) for a in(.4,1.5,2.9,3.6,5.2)]; return [(s,0,True,False)]
        F=CUR.F@L; return proto('pot',pot,L)+[one('calathea_orbifolia_01',F,.03,-.02,.02,1.,.85,1),one('calathea_orbifolia_01',F,-.10,.05,.02,2.4,.65,0),one('anthurium_botany_01',F,.07,.10,.02,4.,.5,0)]
    if k==18:                                                                             # 감지기 기판
        def foot(): b=MB(); b.b(-.16,.16,-.09,.09,0,.014,M['nst_ti']); [b.box((e*.10,.035,.14),(.012,.012,.28),M['nst_steel'],0,(math.radians(-14),'X')) for e in(-1,1)]; return [(b,.002,False,False)]
        return proto('brd',foot,L)+[fit('circuit_board',0,-.015,.243,.44,0,RX(math.radians(76)),L)]
    if k==20:                                                                             # 현미경
        return [fit('industrial_microscope',0,0,0,.50,0,None,L)]
    def parts(): b,s,g=MB(),MB(),MB(); exhibit(k,b,s,g); return [q for q in((b,.0018,True,False),(s,0,True,False),(g,0,True,True)) if q[0].v]
    return proto(f'ex{k}_',parts,L)
def honey(R,x0,x1,y0,y1,rh=.60,hero=(26.9,6.8)):
    """벌집 천장(그래핀): 판은 일반 조명(밤에 어두워진다), 판 사이 가는 틈은 전시 조명"""
    b=R.mb(); g=R.mb(); e=R.mb(); r=R_(6); dx=rh*1.5; dy=rh*math.sqrt(3); k=0
    for i in range(int((x1-x0)/dx)+2):
        for j in range(int((y1-y0)/dy)+2):
            cx=x0+rh*.5+i*dx; cy=y0+dy*.5*(i%2)+j*dy; V=[(cx+rh*math.cos(TAU*q/6),cy+rh*math.sin(TAU*q/6)) for q in range(6)]
            if not(x0-.05<cx<x1+.05 and y0<cy<y1+.1): continue
            cl=lambda P:[(min(max(x,x0),x1),min(max(y,y0),y1)) for x,y in P]; O=cl([(cx+(x-cx)*1.,cy+(y-cy)*1.) for x,y in V]); I0=cl([(cx+(x-cx)*.955,cy+(y-cy)*.955) for x,y in V]); I1=cl([(cx+(x-cx)*.90,cy+(y-cy)*.90) for x,y in V]); n=noise.noise(Vector((cx*.33,cy*.42,3.1))); d=math.hypot(cx-hero[0],(cy-hero[1])*1.3); z0=3.26+.05*math.sin(i*1.7+j*2.3)*(1 if d>2 else .5)
            vs=[(x,y,z0) for x,y in O]+[(x,y,z0) for x,y in I0]+[(x,y,3.56) for x,y in I1]+[(x,y,3.56) for x,y in O]; b.add(vs,[(a*6+q,a*6+(q+1)%6,(a+1)*6+(q+1)%6,(a+1)*6+q) for a in range(3) for q in range(6)],M['nst_hex'])
            t=r.random(); lit=t<.95-.10*d+.5*n; (g if lit else b).add([(x,y,3.545) for x,y in I1],[(5,4,3,2,1,0)],M['nst_lcell' if lit else 'nst_hexd'])
            if d<4.6: G0,G1=cl([(cx+(x-cx)*1.002,cy+(y-cy)*1.002) for x,y in V]),cl([(cx+(x-cx)*.987,cy+(y-cy)*.987) for x,y in V]); e.add([(x,y,z0-.0015) for P in(G0,G1) for x,y in P],[(q+6,(q+1)%6+6,(q+1)%6,q) for q in range(6)],M['nst_lw3'])
    put(b,'honey',None,.004,False); put(g,'honeyg',None,0,False); put(e,'honeye',None,0,False,True)
def lattice(R,L,W,H,D=.86,p=.40,hot=None):
    """거울 상자 속 결정 격자: 끝없이 이어져 보인다. 국소 좌표 u 폭, w 깊이, z 높이"""
    b=R.mb(); s=R.mb(); g=R.mb(); q=R.mb(); r=R_(int(W*10)); t=.09
    b.b(-t,W+t,-.05,D+.05,-t,0,M['nst_ti']); b.b(-t,W+t,-.05,D+.05,H,H+t,M['nst_ti']); b.b(-t,0,-.05,D+.05,0,H,M['nst_ti']); b.b(W,W+t,-.05,D+.05,0,H,M['nst_ti'])
    q.b(0,W,D,D+.01,0,H,M['nst_mir']); q.b(-.005,.001,0,D,0,H,M['nst_mir']); q.b(W-.001,W+.005,0,D,0,H,M['nst_mir']); q.b(0,W,0,D,-.005,.001,M['nst_mir']); q.b(0,W,0,D,H-.001,H+.005,M['nst_mir'])
    nu,nz,nw=round(W/p),round(H/p),max(1,round(D/p)); pu,pz,pw=W/nu,H/nz,D/nw; U_=[pu*(i+.5) for i in range(nu)]; Z_=[pz*(i+.5) for i in range(nz)]; W_=[pw*(i+.5) for i in range(nw)]
    for w in W_: [s.cyl((u,w,0),.004,H,M['nst_steel'],6,cap=False) for u in U_]; [s.cyl((0,w,z),.004,W,M['nst_steel'],6,axis=Vector((1,0,0)),cap=False) for z in Z_]
    for u in U_:
        for z in Z_:
            s.cyl((u,0,z),.004,D,M['nst_steel'],6,axis=Vector((0,1,0)),cap=False)
            for w in W_:
                s.sph((u,w,z),.026,M['nst_chr'],8); k=r.random(); m='nst_lw' if k<.5 else 'nst_lw2'
                if u<W-pu and z<H-pz: g.sph((u+pu/2,w,z+pz/2),.017 if k<.9 else .024,M[m],7)
    put(b,'lat',L,.004,False); put(s,'lats',L,0); put(g,'latg',L,0,True,True); put(q,'mir',L,0,False)
def ptable(R,x0,y,z0,w=.75,h=.262):
    """글자 없는 주기율표: 원소 118칸의 입체 벽"""
    b=R.mb(); g=R.mb(); r=R_(9); C=[]
    for row in range(7):
        for c in range(18):
            if row==0 and 0<c<17: continue
            if row in(1,2) and 1<c<12: continue
            C.append((c,row,'s' if c<2 else 'd' if c<12 else 'n' if c==17 else 'p'))
    C+=[(c+2,row+7.45,'f') for row in(0,1) for c in range(15)]
    for c,row,k in C:
        e=.045; x=x0+c*w+(.045 if c%2==0 else 0); X1=x+w-.045-.012; Z1=z0+(9.45-row)*h; Z0=Z1-h+.012; d={'s':.10,'d':.05,'p':.085,'n':.12,'f':.035}[k]+r.uniform(0,.045); m={'s':'nst_tix','d':'nst_whm','p':'nst_ti','n':'nst_blg','f':'nst_tid'}[k]; b.b(x,X1,y-d,y,Z0,Z1,M[m]); g.b(x+.02,X1-.02,y-.012,y-.004,Z0-.008,Z0-.002,M['nst_lw2'])
        if r.random()<.10: g.b(x+.03,X1-.03,y-d-.002,y-d,Z0+.02,Z0+.028,M['nst_lw'])
    put(b,'ptab',None,.005,False); put(g,'ptabg',None,0,False,True)
def pairs(R,x0,x1,y,ks,seed=0):
    """융합 과제 모형 전시대: 서로 다른 분야의 모형 둘을 붉은 이음쇠로 묶어 한 쌍씩 놓는다"""
    b=R.mb(); s=R.mb(); g=R.mb(); n=len(ks)//2; h=.90; b.b(x0+.06,x1-.06,y-.36,y+.36,.02,.09,M['nst_seal']); b.b(x0,x1,y-.42,y+.42,.09,h-.03,M['nst_whm']); b.b(x0-.02,x1+.02,y-.44,y+.44,h-.03,h,M['nst_ti']); w=(x1-x0)/n
    for x in np.arange(x0+w/2,x1-.2,w/2)[:2*n-1]: b.b(x-.004,x+.004,y-.4215,y-.418,.09,h-.03,M['nst_seal'])
    for i in range(n):
        c=x0+w*(i+.5); u=.42; [b.lathe((c+e*u,y,h),[(.001,.05),(.29,.05),(.30,.042),(.30,0),(.001,0)],M['nst_gph'],80) for e in(-1,1)]; [b.lathe((c+e*u,y,h),[(.30,.0),(.315,.0),(.315,.054),(.30,.054)],M['nst_ti'],80) for e in(-1,1)]
        b.b(c-.17,c+.17,y-.045,y+.045,h+.004,h+.040,M['nst_red']); [b.b(c+e*.135-.035,c+e*.135+.035,y-.10,y+.10,h+.004,h+.040,M['nst_red']) for e in(-1,1)]; [s.cyl((c+e*.135,y+q,h+.040),.014,.010,M['nst_steel'],6) for e in(-1,1) for q in(-.07,.07)]          # 붉은 이음쇠
        for e in(-1,1): show(ks[2*i+(e>0)],T_((c+e*u,y,h+.052))@RZ(.5*e+seed)@Matrix.Scale(1.12,4))
        q=.80; pane(s,c-q,c+q,y-.40,y+.40,h+.002,h+.74); [b.b(c+e*q-.004,c+e*q+.004,y+f*.40-.004,y+f*.40+.004,h,h+.74,M['nst_steel']) for e in(-1,1) for f in(-1,1)]; b.b(c-q-.006,c+q+.006,y-.406,y+.406,h+.74,h+.765,M['nst_ti']); g.b(c-q+.06,c+q-.06,y-.30,y-.24,h+.734,h+.74,M['nst_lw']); g.b(c-q+.06,c+q-.06,y+.24,y+.30,h+.734,h+.74,M['nst_lw2'])
    put(b,'pair',None,.004,True); put(s,'pairs',None,0); put(g,'pairg',None,0,False,True)
def cutball(b,s,p,q,az,e=1):
    """앞쪽을 잘라 낸 원자: 잘린 면은 붉은 칠, 속에는 작은 핵"""
    n=30; t=[-math.pi/2+math.pi*i/n for i in range(n+1)]; az+=e*.70; a0,a1=az+.80,az-.80+TAU; O=[(q*math.cos(u),q*math.sin(u)) for u in t]; I_=[(q*.74*math.cos(u),q*.74*math.sin(u)) for u in t]; s.fr=b.fr=T_(p); rev(s,O,a0,a1,56,M['nst_tix'],False); rev(s,I_[::-1],a0,a1,56,M['nst_steel'],False)
    for a in(a0,a1): m=n+1; s.add([(r*math.cos(a),r*math.sin(a),z) for P in(O,I_) for r,z in P],[(j,j+1,j+1+m,j+m) for j in range(n)],M['nst_red'])
    s.sph((0,0,0),q*.40,M['nst_chr'],28); s.rod((0,0,-q*.75),(0,0,q*.75),.010,M['nst_steel'],14); s.fr=b.fr=Matrix()
SD=.60          # 두 격자가 벌어지는 거리(m)
def slide(t):
    """체심입방 쪽이 천장 궤도를 따라 물러났다가 돌아와 맞물린다(0 맞물림, 1 벌어짐)"""
    return I.keys(t,[(0,0.),(1.4,0.),(4.3,1.),(5.0,1.),(8.3,0.)],ACT[1])
def slider(o,D):
    """물체를 층 좌표의 D 방향으로 미끄러뜨린다"""
    Bi=o.matrix_world.inverted(); B=o.matrix_world.copy(); W=CUR.F.to_3x3()@D; I.anim(o,'fn',lambda t:Bi@T_(W*slide(t))@B); return o
def room2(R):
    P=[Vector((CO[0]+x,CO[1]+y,z)) for x,y,z in FCC+BCC]; rad=[RAD[k] for k in KIND]; order=[3,2,5,7,8,6]; cam=Vector(LABS[1][1])
    honey(R,18.36,35.9,.55,10.9)
    lattice(R,Matrix(((0,1,0,34.95),(-1,0,0,11.12),(0,0,1,.18),(0,0,0,1))),9.5,2.98); lattice(R,Matrix(((-1,0,0,34.86),(0,-1,0,1.60),(0,0,1,.18),(0,0,0,1))),8.6,2.98)
    c1,c2=sum(P[:14],Vector())/14,sum(P[14:],Vector())/9; D=Vector((c2.x-c1.x,c2.y-c1.y,0)).normalized()*SD
    G=[(R.mb(),R.mb(),R.mb()) for _ in range(2)]; EX=[]          # 0: 면심입방(멈춰 있음) 1: 체심입방(미끄러진다)
    for i,(p,k) in enumerate(zip(P,KIND)):
        q=rad[i]; h=i>13; b,s,g=G[h]
        if k in'GH':
            c=MB(); c.sph((0,0,0),q,M['nst_glass'],40); EX+=[(h,put(c,'atom',T_(p)))]; s.lathe(tuple(p),[(q-.014,-.016),(q+.010,-.016),(q+.010,.016),(q-.014,.016),(q-.014,-.016)],M['nst_steel'],80)
            zf=-q*.58; rf=math.sqrt(q*q-zf*zf)-.012; b.lathe(tuple(p+Vector((0,0,zf-.035))),[(.001,0),(rf*.9,0),(rf,.035),(.001,.035)],M['nst_whm'],72); g.lathe(tuple(p+Vector((0,0,zf))),[(rf-.020,.001),(rf-.010,.001),(rf-.010,.005),(rf-.020,.005)],M['nst_lw'],72)
            L=T_(p+Vector((0,0,zf)))@RZ(-2.5)@Matrix.Scale(q/.40*1.10,4); EX+=[(h,o) for o in show(order[i-8] if k=='G' else 0,L)]
            l=R.glow(p.x,p.y,p.z+q*.75,.22,.22,11,(.98,.99,1)); l.visible_camera=False; EX+=[(h,l)]
        elif k=='R': d=cam-p; cutball(b,s,p,q,math.atan2(d.y,d.x),-1 if h else 1)
        else:
            s.sph(tuple(p),q,M[{'C':'nst_chr','W':'nst_wht','T':'nst_tix'}[k]],40)
            if k!='C': s.lathe(tuple(p),[(q-.002,-.007),(q+.002,-.007),(q+.002,.007),(q-.002,.007)],M['nst_steel'],72)
    cube=[(a,a^(1<<i)) for a in range(8) for i in range(3) if a<a^(1<<i)]; d_=lambda i,j:(P[i]-P[j]).length
    near=[(c,f) for f in range(8,14) for c in sorted(range(8),key=lambda c:d_(c,f))[:4]]; core=[(14+c,22) for c in range(8)]
    X_=sorted(((d_(i,j)-rad[i]-rad[j],i,j) for i in range(14) for j in range(14,23)))[:14]; fus=[]; used=[]
    for d,i,j in X_:
        if used.count(i)<2 and used.count(j)<2 and len(fus)<6: fus.append((i,j)); used+=[i,j]
    fp=[[],[]]
    def ends(i,j): d=(P[j]-P[i]).normalized(); return d,P[i]+d*(rad[i]-.008),P[j]-d*(rad[j]-.008)
    def collar(s,a,c,d,q,m): [(s.cyl(e-v*.012,q*1.55,.05,M['nst_ti'],36,q*1.35,axis=v),s.cyl(e+v*.038,q*1.35,.018,M[m],36,axis=v)) for e,v in((a,d),(c,-d))]
    s=G[0][1]
    for i,j in cube: d,a,c=ends(i,j); collar(s,a,c,d,.045,'nst_steel'); s.cyl(a,.040,(c-a).length,M['nst_glass'],28,axis=d,cap=False); fp[0].append((a,c))
    for i,j in near: d,a,c=ends(i,j); s.cyl(a,.0095,(c-a).length,M['nst_steel'],12,axis=d,cap=False)
    s=G[1][1]
    for i,j in[(14+a,14+c) for a,c in cube]: d,a,c=ends(i,j); collar(s,a,c,d,.040,'nst_steel'); s.cyl(a,.034,(c-a).length,M['nst_ti'],28,axis=d,cap=False)
    for i,j in core: d,a,c=ends(i,j); collar(s,a,c,d,.036,'nst_steel'); s.cyl(a,.030,(c-a).length,M['nst_glass'],24,axis=d,cap=False); fp[1].append((a,c))
    for i,j in fus:                                                                       # 붉은 이음봉: 체심입방 쪽에 붙어 있다가 면심입방 원자의 소켓에 닿는다
        d,a,c=ends(i,j); s.cyl(c+d*.012,.085,.05,M['nst_ti'],36,.074,axis=-d); s.cyl(c-d*.038,.074,.018,M['nst_steel'],36,axis=-d); s.cyl(a+d*.036,.05,(c-a).length-.036,M['nst_red'],36,axis=d); L_=(c-a).length; [s.cyl(a+d*(L_*t-.010),.0545,.020,M['nst_steel'],36,axis=d) for t in((.40,.62) if L_>.3 else (.55,))]; G[0][1].cyl(a-d*.012,.078,.045,M['nst_ti'],36,.070,axis=d)
    F_=R.F
    for h in(0,1):                                                                        # 결합 속을 흐르는 빛
        n_=8; vs=[]; uv=[]; fc=[]
        for k,(a,c) in enumerate(fp[h]):
            d=(c-a).normalized(); u=d.orthogonal().normalized(); w=d.cross(u); o0=len(vs); vs+=[tuple(a+(c-a)*i/13+(u*math.cos(q*TAU/n_)+w*math.sin(q*TAU/n_))*.0125) for i in range(14) for q in range(n_)]
            for i in range(13):
                for q in range(n_): fc.append((o0+i*n_+q,o0+i*n_+(q+1)%n_,o0+(i+1)*n_+(q+1)%n_,o0+(i+1)*n_+q)); uv+=[i/13,k*.37,i/13,k*.37,(i+1)/13,k*.37,(i+1)/13,k*.37]
        me=bpy.data.meshes.new('nst_bond'); me.from_pydata(vs,[],fc); me.uv_layers.new(name='UVMap').data.foreach_set('uv',uv); me.materials.append(M['nst_flow']); o=bpy.data.objects.new('nst_bond',me); bpy.context.scene.collection.objects.link(o); o.matrix_world=F_.copy(); o['lg']='glow'; EX.append((h,o))
    drive('nst_flowd',lambda t:setv('nst_flow','TIME',t*.4))
    # 매단 강선. 체심입방 쪽은 천장 궤도의 작은 수레에 매달려 함께 움직인다
    u=D.normalized(); v=Vector((-u.y,u.x,0)); T0_=R.mb()
    for i in range(23):
        if P[i].z+rad[i]>2.3:
            p=P[i]; s=G[i>13][1]; top=3.4 if i<14 else 3.165; s.cyl((p.x,p.y,p.z+rad[i]-.012),.035,.03,M['nst_steel'],20,.012); s.cyl((p.x,p.y,p.z+rad[i]),.003,top-p.z-rad[i],M['nst_steel'],6,cap=False)
            if i>13:
                s.fr=T_((p.x,p.y,0))@RZ(math.atan2(u.y,u.x)); s.b(-.055,.055,-.011,.011,3.150,3.172,M['nst_blk']); s.fr=Matrix()
                T0_.fr=T_((p.x,p.y,0))@RZ(math.atan2(u.y,u.x)); [T0_.b(-.12,SD+.12,e*.024-.006,e*.024+.006,3.145,3.180,M['nst_ti']) for e in(-1,1)]; T0_.b(-.12,SD+.12,-.030,.030,3.180,3.188,M['nst_ti']); [T0_.cyl((x,0,3.188),.006,.30,M['nst_steel'],10) for x in(0,SD)]; T0_.fr=Matrix()
    put(T0_,'track',None,.002)
    # 바닥: 거울 육각판(브릴루앙 영역)과 결정의 투영선
    b,s,g=G[0]; c0=(CO[0]-.55,CO[1]-.95); hx=lambda q,a0=.35:[(c0[0]+q*math.cos(a0+TAU*k/6),c0[1]+q*math.sin(a0+TAU*k/6)) for k in range(6)]; b.prism(hx(3.02),.02,.030,M['nst_steel']); b.prism(hx(2.93),.02,.034,M['nst_mf'])
    for q,m,w in((3.13,'nst_lw2',.012),(3.5,'nst_steel',.016),(3.9,'nst_steel',.016),(4.4,'nst_steel',.016)): h=hx(q)+[hx(q)[0]]; [blade(g if m[-3:]=='lw2' else s,[a,e],.0195,.0232,w,M[m]) for a,e in zip(h,h[1:])]
    for a,e in zip(hx(3.13),hx(4.4)): blade(s,[a,e],.0195,.0232,.016,M['nst_steel']); s.cyl((*e,.0195),.05,.0045,M['nst_ti'],28)
    h=hx(3.72); rl=[]; [rl.extend([(h[i][0]+(h[i+1][0]-h[i][0])*t/3,h[i][1]+(h[i+1][1]-h[i][1])*t/3) for t in range(3)]) for i in(1,2)]; rail(s,rl+[h[3]])
    R.glow(c0[0],c0[1],.045,3.2,3.2,15,(.90,.97,1),up=True)
    for x0 in(19.6,22.9): b.b(x0,x0+3.0,.98,1.52,.12,.40,M['nst_whm']); b.b(x0+.1,x0+2.9,1.03,1.47,.02,.12,M['nst_seal']); [b.b(x0+.02+q*.75,x0+.73+q*.75,1.0,1.5,.405,.47,M['nst_seat']) for q in range(4)]
    ptable(R,20.25,YW-.03,.42); lectern(R,30.9,9.7,math.radians(150),'nst_ui2'); pairs(R,20.7,25.3,16.6,(14,11,16,19),.2); pairs(R,27.0,31.6,16.6,(2,12,15,7),.5); fill(R,19.5,34.5,15,19,420); fill(R,19.5,33.5,2.2,10.4,760)
    for h in(0,1): b,s,g=G[h]; EX+=[(h,put(b,'r2',None,.005,False)),(h,put(s,'r2s',None,0)),(h,put(g,'r2g',None,0,True,True))]
    [slider(o,D) for h,o in EX if h]
    spots(R,[((22.6,10.3),(25.6,6.4,1.7),105,40,(1,.98,.95)),((25.0,10.5),(26.6,7.2,1.9),105,40,(1,.98,.95)),((29.6,10.4),(27.6,7.6,1.8),90,44,(.94,.98,1)),((22.4,3.4),(25.4,5.4,1.6),90,44,(.94,.98,1))],3.2)
# ---------- 3. 연소시험대 (기술사업화부) ----------
EB=(45.0,5.9,1.78); EH=math.radians(3)
def nozr(z): return .155+.645*math.sin(max(0,min(1,(z+1.42)/1.42))*math.pi/2)**.82
def chr_(z): return nozr(z) if z>-1.42 else float(np.interp(z,[-2.05,-1.74,-1.62,-1.52,-1.45,-1.42],[.25,.25,.236,.2,.163,.155]))
def ibeam(b,s,p0,p1,h=.24,w=.2,m='nst_frame',st=.55,side=(0,1,0)):
    """H 형강: 웨브, 플랜지, 보강판, 끝판과 볼트"""
    p0,p1=Vector(p0),Vector(p1); d=(p1-p0); L=d.length; d.normalize(); y=Vector(side); y=(y-d*y.dot(d)).normalized(); x=y.cross(d); B=Matrix((( x.x,y.x,d.x,p0.x),(x.y,y.y,d.y,p0.y),(x.z,y.z,d.z,p0.z),(0,0,0,1))); o,o2=b.fr,s.fr; b.fr=o@B; s.fr=o2@B; t=.014
    b.b(-t/2,t/2,-h/2+t,h/2-t,0,L,M[m]); [b.b(-w/2,w/2,e*h/2-t/2,e*h/2+t/2,0,L,M[m]) for e in(-1,1)]; [b.b(-w/2+.01,w/2-.01,-h/2+t,h/2-t,z-.005,z+.005,M[m]) for z in np.arange(st,L-st*.4,st)]
    for z,e in((0,1),(L,-1)): b.b(-w/2-.03,w/2+.03,-h/2-.03,h/2+.03,z-.0,z+.02*e,M[m]); [s.cyl((i*(w/2-.01),j*(h/2-.05),z+.02*e),.014,.018,M['nst_steel'],6,axis=Vector((0,0,e))) for i in(-1,1) for j in(-1,1)]
    b.fr=o; s.fr=o2
def engine(R):
    """액체 로켓엔진: 관을 엮은 노즐, 잘라 보인 연소실, 터보펌프, 가스발생기, 배관"""
    L=aim(EB,(math.cos(EH),math.sin(EH),0)); b=MB(); s=MB(); g=MB(); n=MB(); r=R_(11); Z=Vector((0,0,1)); pol=lambda a,q,z:Vector((q*math.cos(a),q*math.sin(a),z)); rad=math.radians
    # 노즐: 냉각관 184가닥
    NT_=184; K=40; J=NT_*6; vs=[]
    for i in range(K+1):
        z=-1.22+1.22*i/K; q=nozr(z); w=.013*q/.8; vs+=[((q+w*abs(math.sin(math.pi*j/6))**.8)*math.cos(TAU*j/J),(q+w*abs(math.sin(math.pi*j/6))**.8)*math.sin(TAU*j/J),z) for j in range(J)]
    n.add(vs,[(i*J+j,i*J+(j+1)%J,(i+1)*J+(j+1)%J,(i+1)*J+j) for i in range(K) for j in range(J)],M['nst_noz']); rev(n,[(nozr(z)-.004,z) for z in np.linspace(0,-1.22,24)],0,TAU,96,M['nst_nozi'],False)
    for z in(-.86,-.68,-.51,-.35,-.19): q=nozr(z)+.012; rev(b,[(q,z-.022),(q+.03,z-.016),(q+.03,z+.016),(q+nozr(z+.022)-nozr(z),z+.022)],0,TAU,120,M['nst_ti']); boltring(s,(0,0,z+.017),(0,0,1),q+.018,.0055,60,'nst_steel')
    ring=lambda mb,q,z,t,m,a0=0,a1=TAU,k=96:tube(mb,[pol(a0+(a1-a0)*i/k,q,z) for i in range(k+1)],t,m,14)
    ring(b,.822,-.035,.034,M['nst_steel']); ring(b,nozr(-1.02)+.055,-1.02,.052,M['nst_ti']); rev(b,[(nozr(-1.09),-1.09),(nozr(-1.09)+.05,-1.09),(nozr(-.95)+.05,-.95),(nozr(-.95),-.95)],0,TAU,96,M['nst_steel'])
    # 연소실: 위·앞쪽을 잘라 구리 안벽과 불꽃이 보인다
    c0,c1=rad(58),rad(58+278); zz=[-2.05,-1.9,-1.74,-1.66,-1.58,-1.52,-1.47,-1.42,-1.36,-1.29,-1.21]; inn=[(chr_(z),z) for z in zz]; mid=[(q+.026,z) for q,z in inn]; out=[(q+.055+.02*(z<-1.7),z) for q,z in inn]
    rev(b,mid+inn[::-1],c0,c1,96,M['nst_cop'],cap=M['nst_cop']); rev(b,out+mid[::-1],c0,c1,96,M['nst_ti'],cap=M['nst_red'])
    for a in(c0,c1):
        for z in np.linspace(-2.02,-1.24,40): q=chr_(z)+.013; e=.004 if a==c1 else -.004; p=pol(a,q,z); t=Vector((-math.sin(a),math.cos(a),0)); s.cyl(p,.0052,.0022,M['nst_blk'],8,axis=t if a==c1 else -t)
    for z in(-1.98,-1.80): rev(b,[(.31,z-.03),(.352,z-.03),(.352,z+.03),(.31,z+.03)],c0,c1,96,M['nst_steel'],cap=M['nst_red'])
    b.cyl((0,0,-2.09),.25,.035,M['nst_cop'],64); [s.cyl((.0245*math.sqrt(i)*math.cos(i*2.399963),.0245*math.sqrt(i)*math.sin(i*2.399963),-2.055),.009,.028,M['nst_steel'],12) for i in range(1,92)]
    b.lathe((0,0,0),[(.36,-2.05),(.36,-2.10),(.30,-2.105),(.285,-2.16),(.24,-2.24),(.15,-2.31),(.075,-2.335),(.001,-2.335)][::-1],M['nst_steel'],96); boltring(s,(0,0,-2.10),(0,0,-1),.332,.0105,36,'nst_tid')
    b.cyl((0,0,-2.44),.062,.11,M['nst_ti'],40); b.sph((0,0,-2.47),.078,M['nst_chr'],20); [b.box((e*.0,0,-2.49),(.30,.05,.08),M['nst_ti']) for e in(1,)]; b.box((0,0,-2.53),(.06,.30,.07),M['nst_ti'])
    # 불꽃과 빛
    for k,(f,m) in enumerate(((.86,'nst_j1'),(.6,'nst_j4'),(.34,'nst_j4'))): zs=np.linspace(-2.02,-1.05,26); uvmesh('nst_fl',[pol(TAU*j/40,chr_(z)*f*min(1,(z+2.04)*9+.15),z) for z in zs for j in range(40)],26,26,40,m,(False,True),L)
    # 터보펌프
    tx,ty=.10,.60; b.lathe((tx,ty,0),[(.001,-2.46),(.10,-2.46),(.10,-2.36),(.115,-2.34),(.13,-2.25),(.20,-2.16),(.205,-2.04),(.15,-1.99),(.12,-1.93),(.125,-1.84),(.21,-1.77),(.215,-1.64),(.15,-1.58),(.115,-1.52),(.13,-1.45),(.235,-1.40),(.24,-1.24),(.16,-1.18),(.12,-1.12),(.001,-1.12)],M['nst_steel'],72)
    for z,q,m in((-2.42,.145,'nst_ti'),(-1.95,.165,'nst_ti'),(-1.56,.165,'nst_brass'),(-1.42,.262,'nst_ti'),(-1.22,.262,'nst_ti')): b.cyl((tx,ty,z-.014),q,.028,M[m],48); boltring(s,(tx,ty,z+.014),(0,0,1),q-.018,.0085,20,'nst_tid')
    def volute(z,R0,t0,t1,a0,tail,m): k=40; pts=[Vector((tx+R0*math.cos(a0+5.9*i/k),ty+R0*math.sin(a0+5.9*i/k),z)) for i in range(k+1)]; rr=[t0+(t1-t0)*i/k for i in range(k+1)]; d=(pts[-1]-pts[-2]).normalized(); T=pipe([pts[-1],pts[-1]+d*.12]+tail,.09)[1:]; tube(b,pts+T,rr+[t1]*len(T),m,18); return pts[-1]+d*.12
    volute(-2.1,.185,.03,.06,2.4,[Vector((-.30,.30,-2.12)),Vector((-.22,.0,-2.2)),Vector((-.10,0,-2.22))],M['nst_ti']); volute(-1.70,.195,.03,.062,.6,[Vector((-.42,.42,-1.5)),Vector((-.50,.10,-1.2)),Vector((-.44,-.02,-1.03))],M['nst_ti'])
    # 터빈 배기관: 노즐을 따라 내려간다(주름관, 은박)
    a=rad(74); E_=[Vector((tx,ty+.1,-1.2)),Vector((tx+.02,ty+.17,-1.02))]+[pol(a,nozr(z)+.155,z) for z in np.linspace(-.86,-.16,8)]; E_=pipe(E_,.12); tube(b,E_,.078,M['nst_foil'],24); q0,q1=pol(a,nozr(-.62)+.155,-.62),pol(a,nozr(-.5)+.155,-.5); d=(q1-q0).normalized(); [b.cyl(q0+d*.022*i,.095,.010,M['nst_steel'],32,axis=d) for i in range(8)]; flange(b,pol(a,nozr(-.72)+.155,-.72),d,.115,'nst_ti',.014,14); flange(b,pol(a,nozr(-.36)+.155,-.36),d,.115,'nst_ti',.014,14); b.cyl(E_[-1],.08,.10,M['nst_cop'],32,.115,axis=(E_[-1]-E_[-2]))
    # 가스발생기, 밸브, 전자 상자
    gx=Vector((.40,.70,-1.62)); b.lathe(tuple(gx),[(.001,-.24),(.05,-.235),(.085,-.2),(.09,.1),(.07,.18),(.045,.24),(.045,.30)],M['nst_cop'],40); [flange(b,gx+Z*z,Z,.115,'nst_steel',.012,12) for z in(-.12,.1)]; tube(b,pipe([gx+Z*.3,gx+Z*.36,Vector((.33,.66,-1.24))],.06),.044,M['nst_foil'],16)
    for p,d in(((.31,.30,-2.02),(1,.6,0)),((.36,-.30,-1.86),(1,-.7,0)),((-.05,.98,-2.0),(0,1,0)),((.46,.36,-1.06),(1,.8,0)),((.12,-.42,-1.9),(.2,-1,0))): p,d=Vector(p),Vector(d).normalized(); b.cyl(p-d*.06,.052,.12,M['nst_ti'],32,axis=d); b.cyl(p+d*.06,.066,.014,M['nst_steel'],6,axis=d); b.cyl(p+d*.074,.036,.13,M['nst_wrap'],28,axis=d); b.cyl(p+d*.204,.040,.02,M['nst_steel'],24,axis=d); w=d.orthogonal().normalized(); b.cyl(p-w*.11,.026,.22,M['nst_steel'],20,axis=w)
    for p,q in(((.30,.92,-1.92),(.16,.10,.26)),((.44,-.12,-2.22),(.10,.20,.16)),((.24,-.50,-1.55),(.2,.1,.3))): b.box(p,q,M['nst_wht']); b.box((p[0]+q[0]/2+.004,p[1],p[2]),(.008,q[1]*.8,q[2]*.8),M['nst_ti']); [s.cyl((p[0]+q[0]/2,p[1]-q[1]*.25,p[2]+q[2]*(.3*e)),.014,.05,M['nst_steel'],14,axis=Vector((1,0,0))) for e in(-1,0,1)]
    # 가는 배관과 전선 다발
    def surf(a,z,h): return pol(a,chr_(z)+.075+h,z)
    for i in range(30):
        a=rad(r.choice([r.uniform(62,120),r.uniform(-55,-26),r.uniform(-120,-60),r.uniform(130,200)])); h=r.uniform(.012,.07); q=r.choice([.006,.008,.010,.013]); z0,z1=r.uniform(-2.12,-1.7),r.uniform(-1.25,-.55); m=M[r.choice(['nst_steel','nst_steel','nst_cop','nst_cable','nst_cable','nst_brass'])]; am=a+r.uniform(-.5,.5) if rad(62)<a<rad(200) else a+r.uniform(-.22,.0); zm=r.uniform(-1.6,-1.35)
        P_=[surf(a,z0,h),surf(a,(z0+zm)/2,h),surf(am,zm+.02,h+.05),surf(am,(zm+z1)/2,h)]+[surf(am,z1,h)]; tube(s,pipe(P_,.07,5),q,m,9); [s.cyl(surf(am,z,h-.012),.012,.03,M['nst_steel'],8,axis=surf(am,z,h)-surf(am,z,0)) for z in((zm+z1)/2,)]
    for i in range(9): a=rad(r.uniform(20,150)); p=Vector((tx+.24*math.cos(a),ty+.24*math.sin(a),r.uniform(-2.2,-1.3))); q=Vector((tx+.24*math.cos(a+r.uniform(-.7,.7)),ty+.24*math.sin(a),p.z+r.uniform(.25,.6))); e=r.uniform(.05,.12); u=Vector((math.cos(a),math.sin(a),0)); tube(s,bez(p,p+u*e*1.6,q+u*e*1.6,q,12),r.choice([.007,.010,.014]),M[r.choice(['nst_steel','nst_cop','nst_cable'])],8)
    for a_ in(-.9,-1.15): tube(s,[pol(a_+.10*math.sin(z*7),nozr(z)+.045 if z>-1.2 else chr_(z)+.10,z) for z in np.linspace(-2.0,-.08,40)],.014,M['nst_cable'],10)
    # 추력기 조종 구동기
    for sx,sy in((.62,-.50),(-.62,-.50)):
        p0,p1=Vector((sx,sy,-2.60)),pol(math.atan2(sy,sx),nozr(-.95)+.06,-.95); d=(p1-p0).normalized(); D=(p1-p0).length; b.cyl(p0+d*.05,.052,D*.52,M['nst_wht'],32,axis=d); b.cyl(p0+d*(.05+D*.52),.058,.03,M['nst_ti'],32,axis=d); b.cyl(p0+d*(.08+D*.52),.022,D*.48-.13,M['nst_chr'],24,axis=d); b.sph(p1-d*.03,.042,M['nst_steel'],14); b.sph(p0+d*.03,.05,M['nst_steel'],14); b.cyl(p0+d*.18-Vector((0,.085,0)),.028,.42,M['nst_steel'],20,axis=d)
    # 시험대 골조: 붉은 형강
    fl=-1.755; up=.98; zf=-2.80
    for x in(-.46,.46): ibeam(b,s,(x,fl,zf),(x,up,zf),.26,.22,side=(0,0,1)); b.b(x-.24,x+.24,fl,fl+.03,zf-.26,zf+.26,M['nst_tid']); ibeam(b,s,(x,up-.14,zf-.10),(x,fl+.08,zf-1.5),.16,.15,side=(1,0,0)); ibeam(b,s,(x,-.5,zf-.12),(x,fl+.08,zf-.85),.13,.12,side=(1,0,0)); b.b(x-.16,x+.16,fl,fl+.05,zf-1.66,zf-1.34,M['nst_tid'])
    for y in(-.46,.46,up-.10): ibeam(b,s,(-.35,y,zf),(.35,y,zf),.20,.16,side=(0,0,1))
    ibeam(b,s,(-.62,1.40,-4.2),(-.62,1.40,-.1),.20,.14,side=(0,1,0)); b.b(-.72,-.52,1.20,1.29,-1.62,-1.30,M['nst_wht']); b.b(-.69,-.55,1.02,1.20,-1.56,-1.36,M['nst_ti']); [s.rod((-.62+e,1.03,-1.46),(-.62+e,.78,-1.46),.006,M['nst_steel'],8) for e in(-.02,.02)]; tube(s,[(-.62+.045*math.cos(a),.72+.05*math.sin(a),-1.46) for a in np.linspace(1.4,6.0,14)],.013,M['nst_steel'],10)
    for z in(-3.9,-2.1,-.5): s.rod((-.62,1.5,z),(-.62,1.80,z),.014,M['nst_steel'],12)
    b.cyl((0,0,zf+.12),.40,.05,M['nst_ti'],64); boltring(s,(0,0,zf+.17),(0,0,1),.36,.014,24); [s.rod((e*.30,f*.30,zf+.15),(e*.10,f*.10,-2.52),.024,M['nst_ti'],16) for e in(-1,1) for f in(-1,1)]
    for y0,y1 in((-1.6,-.62),(-.62,-1.6)): s.rod((-.36,y0,zf-.02),(.36,y1,zf-.02),.014,M['nst_steel'],12)
    # 공급 배관: 은박으로 감싼 액체산소관, 흰 연료관 → 창가 탱크
    P1=[(tx,ty,-2.46),(tx,ty,-3.02),(tx,1.16,-3.02),(-2.2,1.16,-3.02),(-3.7,1.16,-3.0),(-3.7,.85,-3.0)]; tube(b,pipe(P1,.18),.085,M['nst_foil'],22); [b.cyl((tx,ty,-2.52-.026*i),.112,.012,M['nst_steel'],32) for i in range(9)]; [flange(b,p,d,.125,'nst_ti',.014,14) for p,d in(((tx,ty,-2.80),(0,0,1)),((-.6,1.16,-3.02),(1,0,0)),((-2.0,1.16,-3.02),(1,0,0)))]
    P2=[(tx+.21,ty+.02,-1.7),(tx+.42,ty+.12,-1.75),(tx+.42,ty+.12,-2.4),(tx+.42,1.02,-2.9),(tx+.42,1.02,-3.2),(-2.0,1.02,-3.26),(-3.2,1.02,-1.9),(-3.7,1.02,-1.7),(-3.7,.85,-1.7)]; tube(b,pipe(P2,.16),.052,M['nst_wht'],18); [flange(b,p,d,.082,'nst_steel',.012,10) for p,d in(((tx+.42,ty+.12,-2.1),(0,0,1)),((-.9,1.02,-3.225),(1,0,.02)))]
    put(n,'noz',L,0); put(b,'eng',L,.0025); put(s,'engs',L,0)
    l=bpy.data.lights.new('fl','POINT'); l.energy=26; l.color=(.75,.95,1); l.shadow_soft_size=.1; o=bpy.data.objects.new('fl',l); bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@L@T_((0,0,-1.75)); o['lg']='glow'; o.visible_camera=False; o.visible_glossy=False; return l
def chamber(R,lf):
    """유리관과 그 안의 초음속 분류(충격파 마디). lf: 연소실 등"""
    L=aim(EB,(math.cos(EH),math.sin(EH),0)); b=MB(); s=MB(); g=MB(); c=MB(); Q=1.33; LN=6.4; fl=-1.755; pol=lambda a,q,z:Vector((q*math.cos(a),q*math.sin(a),z))
    rev(b,[(.85,.0),(1.10,.0),(1.105,.012),(1.125,.012),(1.13,.0),(1.47,.0),(1.47,.07),(.85,.07)],0,TAU,128,M['nst_tix']); rev(b,[(.835,-.03),(.90,-.03),(.90,.0),(.835,.0)],0,TAU,128,M['nst_steel']); boltring(s,(0,0,0),(0,0,-1),1.40,.017,36,'nst_steel'); boltring(s,(0,0,-.0),(0,0,-1),.955,.012,32,'nst_steel')
    for k in range(16): b.fr=RZ(TAU*(k+.5)/16); b.b(1.15,1.33,-.007,.007,-.07,.0,M['nst_steel']); b.fr=Matrix()
    Zr=[1.28*i for i in range(1,6)]
    for z in Zr: rev(b,[(Q,z-.045),(1.47,z-.045),(1.47,z+.045),(Q,z+.045)],0,TAU,128,M['nst_ti']); boltring(s,(0,0,z-.045),(0,0,-1),1.40,.014,40,'nst_steel')
    for k in range(12): a=TAU*(k+.5)/12; s.rod(pol(a,1.435,.05),pol(a,1.435,LN),.013,M['nst_steel'],12)
    rev(c,[(Q,.07),(Q,LN)],0,TAU,128,M['nst_glass'],False); put(c,'cyl',L,0)
    rev(b,[(1.47,LN+.045),(1.30,LN+.35),(.86,LN+.72),(.60,LN+.86),(.60,LN+2.5),(.56,LN+2.5),(.56,LN+.86),(.82,LN+.70),(1.25,LN+.33),(1.40,LN+.045)],0,TAU,96,M['nst_tix']); [flange(b,(0,0,LN+z),(0,0,1),.70,'nst_steel',.03,28,s=.02) for z in(1.0,1.9)]
    b.cyl((0,0,LN+.92),.565,.02,M['nst_blk'],48)
    for k in range(20): b.fr=RZ(TAU*k/20); b.box((1.13,0,LN+.50),(.05,.012,.62),M['nst_steel'],0,(math.radians(-49),'Y')); b.fr=Matrix()
    # 받침: 유리관을 아래에서 감싸 안는 받침판과 고무 띠, 바닥 궤도
    aa=np.radians(np.linspace(216,324,33)); arc=lambda q:[(q*math.cos(u),q*math.sin(u)) for u in aa]
    for z in(.64,3.2,5.76):
        rev(b,[(Q+.002,z-.10),(Q+.040,z-.10),(Q+.040,z+.10),(Q+.002,z+.10)],aa[0],aa[-1],60,M['nst_rub'],cap=M['nst_rub']); rev(b,[(Q+.040,z-.115),(Q+.062,z-.115),(Q+.062,z+.115),(Q+.040,z+.115)],aa[0],aa[-1],60,M['nst_ti'],cap=M['nst_ti'])
        vs=arc(Q+.060)+[(1.20,-1.02),(.98,fl+.10),(-.98,fl+.10),(-1.20,-1.02)]; k=len(vs)
        for e in(-.062,.062): b.add([(u,v,z+e+f) for f in(-.014,.014) for u,v in vs],[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],M['nst_whm']); [s.cyl((x,-1.545,z+e*1.26),.045,.004,M['nst_blk'],28,axis=Vector((0,0,1 if e>0 else -1))) for x in(-.62,.62)]
        b.b(-1.06,1.06,fl+.08,fl+.12,z-.13,z+.13,M['nst_ti']); [s.cyl((x-.03,fl+.065,z+q),.055,.06,M['nst_steel'],28,axis=Vector((1,0,0))) for x in(-.78,.78) for q in(-.07,.07)]
    for x in(-.78,.78): b.b(x-.035,x+.035,fl,fl+.022,-.4,LN+1.4,M['nst_steel']); b.b(x-.075,x+.075,fl-.006,fl+.004,-.4,LN+1.4,M['nst_blk'])
    [b.b(-.42,-.42+(.24 if i%5==0 else .12),fl-.002,fl+.003,.2*i-.004,.2*i+.004,M['nst_steel']) for i in range(34)]
    put(b,'cham',L,.003); put(s,'chams',L,0)
    # 분류: 전단층(옅은 주홍), 청록 몸통, 충격파 마디
    C=1.06; JL=[]; N=64; rb=lambda z:.775*(1-.022*z)*(1+.055*math.cos(TAU*z/C)); zs=np.linspace(-.02,6.2,110)
    for f,m in((1.07,'nst_j0'),(1.0,'nst_j1'),(.86,'nst_j1'),(.66,'nst_j1')): o=uvmesh('nst_jet',[pol(TAU*j/N,rb(z)*(f+(.035*max(0,z) if m=='nst_j0' else 0)),z) for z in zs for j in range(N)],110,110,N,m,(False,True),L); o.data.materials[0]=M[m]
    for k in range(6):
        d=.86**k; a=k*C; R0=.70*(1-.02*a)
        for z0,z1,q0,q1,t in((a+.01,a+.50*C,R0,.10*d+.02,'a'),(a+.52*C,a+C,.10*d+.02,R0*.98,'b')): zz=np.linspace(z0,z1,14); uvmesh('nst_sh',[pol(TAU*j/N,q0+(q1-q0)*(z-z0)/(z1-z0),z) for z in zz for j in range(N)],14,14,N,'nst_j2%d%s'%(min(2,k//2),t),(False,True),L)
        for q,e in((.30,'nst_j3'),(.19,'nst_j3'),(.10,'nst_j3')): P_=[pol(TAU*j/40,q*d*math.sin(math.pi*i/20)+1e-4,a+.56*C-q*1.35*math.cos(math.pi*i/20)) for i in range(21) for j in range(40)]; uvmesh('nst_md',P_,21,21,40,e,(False,True),L)
        l=bpy.data.lights.new('jl','POINT'); l.energy=22*d; l.color=(.55,.93,1); l.shadow_soft_size=.2; o=bpy.data.objects.new('jl',l); bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@L@T_((0,0,a+.55*C)); o['lg']='glow'; o.visible_camera=False; o.visible_glossy=False; JL.append((l,22*d,a+.55*C))
    JM=['nst_j0','nst_j1','nst_j4','nst_j3']+[f'nst_j2{i}{t}' for i in range(3) for t in'ab']
    def jet(t):
        """빛이 노즐 쪽으로 잦아들어 연소실의 불씨만 남았다가, 연소실에서부터 충격파 마디가 하나씩 켜지며 다시 뻗는다"""
        F=I.keys(t,[(0,8.2),(1.8,8.2),(4.4,-1.6),(5.1,-1.6),(8.5,8.2)],ACT[2]); on=lambda z:ease((F-z)/FW)
        for m in JM:
            setv(m,'FRONT',F)
            if 'TIME' in M[m].node_tree.nodes: setv(m,'TIME',t*.4)
        for l,e,z in JL: l.energy=e*(.02+.98*on(z))
        lf.energy=26*(.18+.82*on(-1.6))
    drive('nst_jetd',jet)
def tanks(R):
    b=R.mb(); s=R.mb(); g=R.mb()
    for i,(x,m) in enumerate(((41.7,'nst_wht'),(43.0,'nst_wht'),(44.3,'nst_ti'))):
        y=1.62; q=.50; P=[(.001,.30),(.2,.32),(.38,.40),(.47,.52),(q,.66),(q,2.42),(.47,2.56),(.38,2.68),(.2,2.76),(.09,2.78),(.09,2.86),(.001,2.86)]; b.lathe((x,y,0),P,M[m],72); [b.lathe((x,y,z),[(q-.002,-.03),(q+.012,-.03),(q+.012,.03),(q-.002,.03)],M['nst_steel'],72) for z in(.72,1.54,2.36)]; b.lathe((x,y,1.86),[(q-.001,-.02),(q+.008,-.02),(q+.008,.02),(q-.001,.02)],M['nst_steel'],72)
        for a in(.6,2.7,4.8): c_,s_=math.cos(a),math.sin(a); b.box((x+.45*c_,y+.45*s_,.35),(.05,.09,.66),M['nst_ti'],a); b.box((x+.46*c_,y+.46*s_,.03),(.16,.16,.02),M['nst_ti'],a)
        s.cyl((x+.2,y+q-.03,1.2),.075,.06,M['nst_steel'],32,axis=Vector((.3,1,0))); s.cyl((x+.22,y+q+.03,1.2),.066,.004,M['nst_wht'],32,axis=Vector((.3,1,0))); s.cyl((x-.18,y+q-.02,1.18),.05,.05,M['nst_steel'],32,axis=Vector((-.3,1,0))); s.cyl((x-.19,y+q+.031,1.18),.018,.003,M['nst_brass'],20,axis=Vector((-.3,1,0)))
        tube(s,pipe([(x,y,2.86),(x,y,3.02),(x+.0,y+.35,3.02),(x+1.0 if i<2 else x-.4,y+.35,3.02)],.1),.045,M['nst_foil' if i<2 else 'nst_steel'],16); flange(b,(x,y,2.90),(0,0,1),.085,'nst_ti',.012,10); tube(s,pipe([(x+.3,y+.3,.42),(x+.36,y+.42,.24),(x+.36,y+.42,.10),(x+1.1,y+.42,.10)],.08),.022,M['nst_steel'],12)
    b.b(40.9,45.1,1.0,2.25,.02,.05,M['nst_plate']); put(b,'tank',None,.003); put(s,'tanks',None,0)
def lectern(R,x,y,rot,img):
    """안내대: 접은 티타늄 판과 기울어진 화면"""
    L=T_((x,y,0))@RZ(rot); b=MB(); g=MB(); b.b(-.30,.30,-.17,.17,.02,.035,M['nst_ti']); b.b(-.20,.20,.022,.055,.035,1.0,M['nst_ti']); b.b(-.20,.20,-.055,-.022,.035,.93,M['nst_ti']); b.b(-.19,.19,-.022,.022,.035,.93,M['nst_seal']); b.box((0,0,1.02),(.84,.52,.03),M['nst_ti'],0,(math.radians(28),'X')); b.box((0,-.004,1.034),(.80,.48,.012),M['nst_blg'],0,(math.radians(28),'X')); put(b,'lec',L,.003,False)
    K=T_((0,0,1.02))@RX(math.radians(28))@T_((0,0,.024))@Matrix(((-1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1)))@T_((0,-.035,0)); I.scr(R.F@L@K,(0,0,0),.76,.4275,img,0,0,e=1.5,frame_=False)
def capsules(R,X_=53.86,y0=7.35,y1=11.1,z0=.34,z1=3.2,nc=4,nr=3):
    """연구 성과가 제품이 되는 벽: 칸마다 모형 하나. 위 앞쪽에서 비춘다"""
    b=R.mb(); g=R.mb(); w=(y1-y0)/nc; h=(z1-z0)/nr; D=.50; ks=(2,15,5,14,16,19,12,21,18,10,13,8); b.b(X_-.02,X_,y0,y1,z0,z1,M['nst_whm'])
    for i in range(nc+1): b.b(X_-D,X_,y0+i*w-.012,y0+i*w+.012,z0,z1,M['nst_wht'])
    for k in range(nr+1): b.b(X_-D,X_,y0-.012,y1+.012,z0+k*h-.012,z0+k*h+.012,M['nst_wht'])
    b.b(X_-D-.02,X_,y0-.06,y1+.06,.02,z0-.012,M['nst_ti']); b.b(X_-D-.02,X_,y0-.06,y1+.06,z1+.012,3.58,M['nst_ti'])
    for i in range(nc):
        for k in range(nr):
            y=y0+(i+.5)*w; z=z0+k*h+.012; b.b(X_-.026,X_-.02,y-w/2+.012,y+w/2-.012,z,z+h-.024,M['nst_pom']); b.b(X_-D+.012,X_-D+.022,y-w/2+.02,y+w/2-.02,z+h-.07,z+h-.024,M['nst_ti']); g.b(X_-D+.03,X_-D+.075,y-w/2+.05,y+w/2-.05,z+h-.034,z+h-.026,M['nst_lw'])
            b.lathe((X_-D*.54,y,z),[(.001,.05),(.215,.05),(.222,.044),(.222,0),(.001,0)],M['nst_gph'],64); show(ks[i*nr+k],T_((X_-D*.54,y,z+.052))@RZ(-1.57+.35*math.sin(i*2+k*1.3))@Matrix.Scale(1.26 if ks[i*nr+k] not in(18,) else 1.2,4)); l=R.glow(X_-D+.06,y,z+h-.04,.03,w*.8,7,(.98,.99,1)); l.visible_camera=False
    put(b,'caps',None,.003,True); put(g,'capsg',None,0,False,True)
def wedges(R,L,W,H,c=.44,d=.36):
    """무향실처럼 쐐기 흡음재를 엇갈려 붙인 벽"""
    b=R.mb(); nu,nz=round(W/c),round(H/c); cu,cz=W/nu,H/nz; b.b(0,W,0,.05,0,H,M['nst_blk'])
    for i in range(nu):
        for k in range(nz):
            u0,z0=i*cu+.008,k*cz+.008; u1,z1=u0+cu-.016,z0+cz-.016; n=3
            for q in range(n):
                if (i+k)%2: a,e=u0+(u1-u0)*q/n,u0+(u1-u0)*(q+1)/n; v=[(a,-.0,z0),(e,-.0,z0),((a+e)/2,-d,z0),(a,-.0,z1),(e,-.0,z1),((a+e)/2,-d,z1)]
                else: a,e=z0+(z1-z0)*q/n,z0+(z1-z0)*(q+1)/n; v=[(u0,0,a),(u0,0,e),(u0,-d,(a+e)/2),(u1,0,a),(u1,0,e),(u1,-d,(a+e)/2)]
                b.add(v,[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],M['nst_wedge'])
    put(b,'wedge',L,.006,False)
def parts(R,x,y,rot):
    """분해한 엔진 부품 넷: 분사판, 펌프 임펠러, 터빈 날개바퀴, 냉각관 벽. 잘라 낸 면은 붉은 칠"""
    L=T_((x,y,0))@RZ(rot); b=MB(); s=MB(); n=MB(); h=.34; b.b(-1.85,1.85,-.40,.40,.02,.08,M['nst_seal']); b.b(-1.90,1.90,-.45,.45,.08,h-.02,M['nst_tix']); b.b(-1.91,1.91,-.46,.46,h-.02,h,M['nst_ti']); [b.lathe((x_,0,h),[(.001,.022),(.32,.022),(.325,.018),(.325,0),(.001,0)],M['nst_gph'],80) for x_ in(-1.38,-.46,.46,1.38)]
    A=T_((-1.38,0,h+.245))@RX(math.radians(-58)); b.fr=s.fr=A          # 분사판(앞=+y)
    b.lathe((0,0,0),[(.001,-.05),(.20,-.05),(.235,-.03),(.27,-.03),(.27,.012),(.225,.012),(.215,.020),(.001,.020)],M['nst_steel'],96); b.lathe((0,0,0),[(.205,.0202),(.205,.026),(.001,.026)],M['nst_cop'],96); boltring(s,(0,0,.012),(0,0,1),.248,.0075,28,'nst_tid')
    for j in range(1,8): [(s.cyl((.0275*j*math.cos(a),.0275*j*math.sin(a),.026),.0085,.010,M['nst_steel'],14),s.cyl((.0275*j*math.cos(a),.0275*j*math.sin(a),.0362),.0045,.0004,M['nst_blk'],10)) for a in np.arange(0,TAU-.01,TAU/(6*j))]
    b.fr=s.fr=Matrix(); [b.b(-1.38+e*.13-.008,-1.38+e*.13+.008,-.16,.06,h+.022,h+.15,M['nst_ti']) for e in(-1,1)]
    s.fr=T_((-.46,0,h+.022))                                                               # 임펠러
    hub=lambda u:.030+.17*(1-u)**2.2; s.lathe((0,0,0),[(.001,0),(.25,0),(.25,.022)]+[(.05+.20*u,hub(u)) for u in np.linspace(1,0,18)]+[(.036,.215),(.03,.235),(.001,.24)],M['nst_steel'],96)
    for i in range(12):
        vs=[]; K=14; m_=1. if i%2==0 else .62
        for q in range(K):
            u=1-(q/(K-1))*m_; r=.05+.197*u; a=TAU*i/12-1.25*u; z0_=hub(u)-.004; z1_=z0_+.052+.055*(1-u); t=.0022; c,d=math.cos(a),math.sin(a); vs+=[(r*c-e*t*d,r*d+e*t*c,z) for e,z in((-1,z0_),(-1,z1_),(1,z1_),(1,z0_))]
        s.add(vs,[(q*4+e,q*4+(e+1)%4,(q+1)*4+(e+1)%4,(q+1)*4+e) for q in range(K-1) for e in range(4)]+[(0,1,2,3),((K-1)*4+3,(K-1)*4+2,(K-1)*4+1,(K-1)*4)],M['nst_ti'])
    s.fr=T_((.46,0,h+.022)); blisk(s,(0,.0,.255),.085,.235,46,(-.25,1,.12)); s.b(-.12,.12,-.05,.05,0,.012,M['nst_ti']); s.b(-.02,.02,-.10,-.075,0,.26,M['nst_ti']); s.fr=Matrix()
    k=.44; J=30*6; K=30; a0,a1=math.radians(58),math.radians(122); vs=[]; n.fr=b.fr=s.fr=T_((1.38,-.36,h+.022+1.2*k+.01))                                  # 냉각관을 엮은 노즐 벽 조각
    for i in range(K+1):
        z=-1.18+1.0*i/K; q=nozr(z)*k; w=.0105*q/(.8*k); vs+=[((q+w*abs(math.sin(math.pi*j/6))**.8)*math.cos(a0+(a1-a0)*j/J),(q+w*abs(math.sin(math.pi*j/6))**.8)*math.sin(a0+(a1-a0)*j/J),z*k) for j in range(J+1)]
    n.add(vs,[(i*(J+1)+j,i*(J+1)+j+1,(i+1)*(J+1)+j+1,(i+1)*(J+1)+j) for i in range(K) for j in range(J)],M['nst_nozs']); Z_=np.linspace(-1.18,-.18,24); I0=[(nozr(z)*k-.012,z*k) for z in Z_]; O0=[(nozr(z)*k+.003,z*k) for z in Z_]; rev(b,I0,a0,a1,40,M['nst_cop'],False)
    for a in(a0,a1): c,d=math.cos(a),math.sin(a); b.add([(r*c,r*d,z) for P in(I0,O0) for r,z in P],[(j,j+1,j+25,j+24) for j in range(23)],M['nst_red'])
    for z in(-1.18,-.18): q=nozr(z)*k; b.add([(r*math.cos(a),r*math.sin(a),z*k) for r in(q-.012,q+.010) for a in np.linspace(a0,a1,33)],[(j,j+1,j+34,j+33) for j in range(32)],M['nst_red'])
    for z in(-.92,-.62,-.36): q=nozr(z)*k; rev(b,[(q+.004,z*k-.008),(q+.020,z*k-.006),(q+.020,z*k+.006),(q+.004,z*k+.008)],a0,a1,40,M['nst_ti'],cap=M['nst_red'])
    n.fr=b.fr=s.fr=Matrix(); put(b,'part',L,.002); put(s,'parts',L,0); put(n,'partn',L,0)
def room3(R):
    b=R.mb(); s=R.mb(); g=R.mb(); r=R_(31); chamber(R,engine(R)); tanks(R); capsules(R)
    wedges(R,Matrix(((0,1,0,53.84),(-1,0,0,7.22),(0,0,1,.12),(0,0,0,1))),6.6,3.2); wedges(R,Matrix(((-1,0,0,53.4),(0,-1,0,.60),(0,0,1,.12),(0,0,0,1))),7.4,3.2); b.b(45.9,46.0,.5,1.1,.02,3.5,M['nst_ti']); b.b(53.3,53.86,7.2,7.30,.02,3.5,M['nst_ti'])
    R.glow(49.7,1.75,3.25,7,.2,62,(.90,.96,1)); R.glow(52.7,4.2,3.25,.2,5.6,58,(.90,.96,1))
    # 천장: 마하 원뿔을 닮은 쐐기 날
    ya=lambda x:EB[1]+(x-EB[0])*math.tan(EH); mu=.62; ks=np.arange(26,54,.235)
    for e in(-1,1): fins(R,36.2,53.8,lambda x,k,e=e:(ya(x)+e*mu*(x-k)) if x-k>.10 else None,ks=ks,lit=36,z0=3.36,z1=3.52,step=.22)
    # 바닥: 분류가 지나는 자리의 쐐기 줄, 안전선
    for i,k in enumerate(np.arange(30.2,52.6,.62)):
        for e in(-1,1):
            P=[(x,ya(x)+e*mu*(x-k)) for x in np.arange(max(36.4,k+1.72/mu),53.3,.15)]; P=[p for p in P if (.62 if p[0]<45.8 else 1.2)<p[1]<(11.42 if p[0]<53 else 0)]
            if len(P)>4: blade(s,P,.0195,.0222,.012 if i%4 else .022,M['nst_steel'])
    for e in(-1,1): blade(s,[(x,ya(x)+e*1.62) for x in(41.2,52.4)],.0195,.0225,.035,M['nst_steel'])
    b.b(53.86,54.0,.1,YW,0,3.6,M['nst_tid']); b.b(53.80,53.86,11.32,YW,.02,.55,M['nst_ti']); b.b(53.80,53.86,11.32,YW,3.16,3.56,M['nst_ti']); ledwall(R.F,53.86,11.75,19.3,.58,3.14,'nst_jet',1.5)
    # 왼쪽: 성과 발표 계단 객석, 상담 탁자, 진열대
    for i in range(3):
        y=16.5+i*.92; b.b(38.4,45.4,y,19.42,.02+.42*i,.42*(i+1),M['nst_wht']); b.b(38.4,45.4,y-.012,y+.05,.42*(i+1)-.03,.42*(i+1)+.004,M['nst_ti']); g.b(38.45,45.35,y-.006,y+.002,.42*(i+1)-.05,.42*(i+1)-.04,M['nst_lw2'])
        for k in range(11): x=38.75+k*.62+(.2 if i%2 else 0); b.b(x,x+.52,y+.12,y+.62,.42*(i+1),.42*(i+1)+.075,M['nst_seat']) if x<44.85 else None
    roundtable(R,48.0,17.1,16,1.12,6,4); [vitrine(x,y,k,.2*(i-1)) for i,(x,y,k) in enumerate(((50.7,15.8,5),(52.2,15.8,19),(50.7,17.7,10),(52.2,17.7,3)))]; lectern(R,50.6,10.1,math.radians(160),'nst_ui1'); parts(R,46.05,9.25,EH); rail(s,[(x,8.15+(x-45)*math.tan(EH)) for x in np.arange(42.9,52.6,1.2)]); fill(R,37.5,52.5,15,19,420); fill(R,37.5,52.5,1.5,10.4,900); R.glow(45.,9.,.2,15,4,40,(.97,.98,1),up=True)
    put(b,'r3',None,.008,False); put(s,'r3s',None,0); put(g,'r3g',None,0,True,True)
    spots(R,[((44.6,10.6),(46.0,9.25,.5),110,44,(1,.97,.93)),((47.6,10.6),(46.6,9.25,.5),90,44,(.97,.98,1)),((50.6,9.2),(53.6,9.2,1.5),120,60,(.98,.99,1)),((40.6,9.6),(43.4,6.2,1.8),290,34,(1,.96,.9)),((42.4,10.3),(44.4,6.2,1.9),280,34,(1,.96,.9)),((40.2,6.6),(43.0,6.0,2.2),160,40,(.93,.98,1)),((44.0,9.4),(42.4,5.8,2.2),160,36,(1,.97,.93)),((47.4,2.6),(44.2,5.6,2.2),150,40,(.9,.98,1))],3.24)
def clear_shell(R):
    """임시: bld_a.build((6,)) 이 6층 안쪽에 남기는 7층 조각(유리벽 3칸, 붉은 패널 3장, 비스듬한 처마 3장)을 지운다. bld_a.py 가 고쳐지면 아무 일도 하지 않는다"""
    Fi=R.F.inverted(); n=0; bpy.context.view_layer.update()
    for o in list(bpy.data.objects):
        if o.type!='MESH' or o.get('b')!='A' or o.get('f') not in(6,7) or o.get('k') not in('bay','panel','soffit'): continue
        P=[Fi@(o.matrix_world@Vector(c)) for c in o.bound_box]; lo,hi=[min(p[i] for p in P) for i in range(3)],[max(p[i] for p in P) for i in range(3)]
        if hi[0]>25 and lo[0]<53.7 and hi[1]>1. and lo[1]>13. and lo[1]<19.4 and hi[2]>.12 and lo[2]<3.4: bpy.data.objects.remove(o); n+=1
    if n: print('NST: 6층 안쪽에 남은 건물 조각',n,'개를 지움')
def build(R):
    global CUR; CUR=R; PR.clear(); clear_shell(R); nst_mats(); nst_mats2(); shell_(R); r=os.environ.get('ROOMS','123')
    for i,f in enumerate((room1,room2,room3)):
        if str(i+1) in r: f(R)
