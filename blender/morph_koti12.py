"""AI모빌리티(KOTI_1) → 철도·항공우주·물류(KOTI_2)
자율주행차가 전조등을 켜고 뒤를 낮추며 달려 나간다 → 그 방향 그대로 고속열차가 도로 화면을 뚫고 들어와 길게 줄이며 멈춘다. 열차 앞머리에서 양옆으로 벌어진 쐐기 면이 지나간 자리부터 방이 바뀐다 → 이착륙장에 앉아 있던 도심항공기가 떠오르고, 로봇들이 줄지어 멈춘다
엔진은 morph_core_koti12.py(48 fps): python morph_core_koti12.py morph_koti12 seq"""
from morph_core_koti12 import *
import inst_koti as KO
K='KOTI'; I0=1; SEC=118/48; OFF=(17.3,0.); HZ=480
pi=math.pi; YC=2.95; NX=41.4-OFF[0]                                              # 열차 중심선 y, 멈춘 앞머리 x(앞 방 기준)
WB=2.96; RA=-1.46; CP=(27.3,6.75); CH=math.radians(166)                          # 차: 축거, 뒤축 자리, 회전대 중심, 방향
g3=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
TT=np.arange(int(SEC*HZ)+2)/HZ
def spring(a,w,z):
    """용수철과 감쇠기로 받친 몸이 a 를 따라가는 모양"""
    x=v=0.; o=[]
    for q in a: v+=(w*w*(q-x)-2*z*w*v)/HZ; x+=v/HZ; o.append(x)
    return np.array(o)
at=lambda A,t:float(np.interp(t,TT,A)); cum=lambda a:np.r_[0,np.cumsum((a[1:]+a[:-1])/2)/HZ]
rest=1-g3((TT-SEC+.22)/.2)                                                      # 끝에서는 정지 화면 자세
# ---- 차: 밀어 주는 힘이 먼저 차오르고(뒤가 가라앉고) 바퀴가 따라 구른다
CA=17.5*g3((TT-.02)/.22); CS=cum(cum(CA*(TT>.03))); SQ=spring(g3(TT/.14)*(1-.45*g3((TT-.6)/.5)),21,.62)
def steer(s): return .16*(1-g3((s-.15)/.6))-SK*g3((s-.4)/1.6)*(1-g3((s-3.0)/2.0))
SK=.22
def path():
    """뒤축이 차 방향으로 끌려가는 길(자전거 모형). 틀어 둔 앞바퀴를 곧 반대로 돌려 카메라 쪽으로 휜다(뒤에 선 윤축 전시대를 비켜 간다)"""
    x,y,h=CP[0]+RA*math.cos(CH),CP[1]+RA*math.sin(CH),CH; o=[]; ds=.01
    for i in range(2600): s=i*ds; o.append((x,y,h)); d=float(steer(s)); h+=math.tan(d)/WB*ds; x+=math.cos(h)*ds; y+=math.sin(h)*ds
    return np.array(o)
PA=path(); pth=lambda s:[float(np.interp(s,np.arange(len(PA))*.01,PA[:,k])) for k in range(3)]
def drop(s,ax):
    """회전대(높이 77 mm)에서 내려서는 바퀴의 높이"""
    x,y,h=pth(s); r=math.hypot(x+(ax-RA)*math.cos(h)-CP[0],y+(ax-RA)*math.sin(h)-CP[1]); return -.077*float(g3((r-2.93)/.20))
HF,HR=(np.array([drop(s,a) for s in CS]) for a in(1.50,RA)); BF,BR=spring(HF,19,.42),spring(HR,19,.42)
# ---- 열차: 빠르게 들어와 길게 줄인다. 남은 거리 = D(1-τ)^p
T0,T1,D,PW=.45,2.05,17.4,3.4; V0=PW*D/(T1-T0); tau=np.clip((TT-T0)/(T1-T0),0,1); TR=D*(1-tau)**PW+V0*np.maximum(T0-TT,0); TB=spring(np.where((TT>T0)&(TT<T1),(1-tau)**(PW-2),0),13,.55)*rest
def edge(t):
    """쐐기 면의 꼭짓점 x. 열차가 빠를 때는 앞머리에 붙어 있고, 열차가 줄이면 밀려 나간 바람처럼 먼저 나아간다"""
    return NX+at(TR,t)-10.5*float(g3((t-1.0)/.80))+10*max(0.,1-t/.4)**2
VY=.45; XL=.6
shape=lambda p:p[...,0]-VY*(np.sqrt((p[...,1]-YC)**2+.36)-.6)-.12*(p[...,2]-1.2)-XL*np.clip(p[...,0]-31,0,None)*g3((p[...,1]-5.5)/2)      # 끝 항: 왼쪽 안쪽(선반 자리)은 열차가 화면을 뚫은 다음에 바뀐다
EYE=np.array([20.4,12.6,1.6])
def inroom(p):
    """창밖과 문 너머의 점은 창 면·끝벽 면으로 당겨, 바깥 풍경이 창과 함께 바뀌게 한다"""
    k=np.minimum(1,(EYE[1]-.1)/np.maximum(EYE[1]-p[...,1],1e-3)); q=EYE+(p-EYE)*np.where(p[...,1]<.1,k,1)[...,None]; k=(36.7-EYE[0])/np.maximum(q[...,0]-EYE[0],1e-3); return EYE+(q-EYE)*np.where(q[...,0]>36.7,k,1)[...,None]
def wid(t): return float(np.clip(abs(edge(t+.02)-edge(t-.02))/.04/24*.45,.10,.45))
def reach(c,t):
    """자리 c 의 물건이 드러난 정도(면이 지나는 동안 0→1)"""
    return float(S(-.35,.35,shape(np.array([c],float))[0]-edge(t)))
def _rng():
    d=lambda a,b:(np.array([27.4,5.55,1.42])-EYE)/np.linalg.norm(np.array([27.4,5.55,1.42])-EYE); f=d(0,0); r_=np.cross(f,[0,0,1]); r_/=np.linalg.norm(r_); up=np.cross(r_,f); T=36/2/19.9; o=[]
    for x in np.linspace(-1,1,41):
        for y in np.linspace(-1,1,25):
            q=f+r_*x*T+up*y*T*9/16; L=[60.]+([-EYE[2]/q[2]] if q[2]<0 else [])+([(3.6-EYE[2])/q[2]] if q[2]>0 else [])+([(.1-EYE[1])/q[1]] if q[1]<0 else [])+([(36.7-EYE[0])/q[0]] if q[0]>0 else []); o+=[EYE+q*v for v in np.linspace(1.2,max(1.3,min(L)),14)]
    v=shape(np.array(o)); return float(v.min()),float(v.max())
RNG=_rng()
def layers(u):
    """이 장에 필요한 겹. 면이 보이는 범위에 들어오기 전에는 앞 방만, 다 지나간 뒤에는 다음 방만 렌더한다"""
    if u<=0: return 'A'
    if u>=1: return 'B'
    t=u*SEC; e,w=edge(t),.5; return 'A' if e-w>RNG[1] else 'B' if e+w<RNG[0] else 'AB'
def wipe(p,u): t=u*SEC; w=wid(t); return S(-w,w,shape(inroom(p))-edge(t))
def front(p,u,l,pa=None):
    """l='A' 앞 방 겹, 'B' 다음 방 겹. 다음 방 겹에서는 앞 방의 배경(pa)이 이미 바뀐 화소도 1 로 돌려주어, 경계보다 앞으로 나온 로봇이 단면으로 잘려 보이지 않게 한다"""
    t=u*SEC; s=wipe(p,u)
    if l=='B':
        s=np.maximum(s,wipe(pa,u)*((pa[...,0]<36.2)|(pa[...,1]<9.5)))                                  # 문 너머 먼 곳은 빼서, 끝벽이 바뀔 때 함께 바뀐다
        for c,q,h,k in G['solid'](t):                                              # 바닥이 아직 앞 방이어도 로봇과 전시대는 밑동까지 온전히 보인다
            if c[2]>-1 and k>0: s=np.maximum(s,k*((np.hypot(p[...,0]-c[0],p[...,1]-c[1])<q)&(p[...,2]>.035)&(p[...,2]<h)))
    return s
EVR=(22.9,29.6)                                                                  # 도심항공기(날개 끝까지)의 shape 범위
def late(u):
    """면이 도심항공기를 지나는 동안에만 따로 렌더할 물건"""
    e=edge(u*SEC); return G['evo'] if 0<u<1 and EVR[0]-.5<e<EVR[1]+.5 else []
# ---- 도심항공기: 바로 아래 이착륙장(H)에 앉아 있다가 면이 지나며 드러나고, 회전날개가 빨라진 뒤 떠올라 제자리에 선다
E0,E1,ED=1.22,2.26,1.28; et=np.clip((TT-E0)/(E1-E0),0,1); EU=-ED*(1-et)**3*(1+3*et); OM=9.5*g3((TT-.80)/.45)*(1-g3((TT-1.75)/.66)); SP=cum(OM); SP=SP[-1]-SP; EP=spring(np.where((TT>E0)&(TT<E1),12*et*(1-et)**2,0),10,.6)*rest
# ---- 상자를 실은 앞 로봇: 두 방에 똑같이 있는 복도 바닥에서 들어와 제자리에 선다
AG0,AG1,AGP=.92,2.12,1.9
def agpath(p3,h):
    P=[np.array(q) for q in((25.75,13.7),(25.55,12.3))]+[np.array(p3)-1.5*np.array([math.cos(h),math.sin(h)]),np.array(p3)]; v=np.linspace(0,1,400)[:,None]; X=(1-v)**3*P[0]+3*v*(1-v)**2*P[1]+3*v*v*(1-v)*P[2]+v**3*P[3]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]; d=np.gradient(X,axis=0); return X,L,np.unwrap(np.arctan2(d[:,1],d[:,0]))
WON=1.018                                                                         # 윤축 전시대를 켜는 때: 차가 온전히 가리는 순간
def new(o,mat,e=None):
    m=mat.copy(); m.name='mo_'+mat.name; o.data=o.data.copy(); o.data.materials.clear(); o.data.materials.append(m); return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength']
def lamp(name,e_ang,r,col):
    l=bpy.data.lights.new(name,'SPOT'); l.energy=0; l.spot_size=math.radians(e_ang); l.spot_blend=.9; l.shadow_soft_size=r; l.color=col; o=bpy.data.objects.new(name,l); bpy.context.scene.collection.objects.link(o); o.lightgroup='glow'; return o
def split(o):
    """선로와 대차가 한 물체로 묶여 있어 대차만 떼어 낸다"""
    b=o.copy(); b.data=o.data.copy(); b.name='tr_bogie'; bpy.context.scene.collection.objects.link(b)
    for q,keep in((o,False),(b,True)):
        B=bmesh.new(); B.from_mesh(q.data); B.verts.ensure_lookup_table(); seen=set(); dead=[]
        for v in B.verts:
            if v.index in seen: continue
            st=[v]; isl=[]; seen.add(v.index)
            while st:
                c=st.pop(); isl.append(c)
                for e in c.link_edges:
                    n=e.other_vert(c)
                    if n.index not in seen: seen.add(n.index); st.append(n)
            if (max(c.co.z for c in isl)>.3)!=keep: dead+=isl
        bmesh.ops.delete(B,geom=dead,context='VERTS'); B.to_mesh(q.data); B.free()
    return b
import bmesh
G={}
def fnode(N,offx=0.):
    """shape() 와 같은 식의 노드"""
    m_=N.math; q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']); x=m_('SUBTRACT',q.outputs[0],offx); y=q.outputs[1]; dy=m_('SUBTRACT',y,YC); f=m_('SUBTRACT',x,m_('MULTIPLY',VY,m_('SUBTRACT',m_('SQRT',m_('ADD',m_('MULTIPLY',dy,dy),.36)),.6))); f=m_('SUBTRACT',f,m_('MULTIPLY',.12,m_('SUBTRACT',q.outputs[2],1.2)))
    k=N.n('ShaderNodeClamp',i0=m_('DIVIDE',m_('SUBTRACT',y,5.5),2.)).outputs[0]; k=m_('MULTIPLY',m_('MULTIPLY',k,k),m_('SUBTRACT',3.,m_('MULTIPLY',2.,k))); return m_('SUBTRACT',f,m_('MULTIPLY',m_('MULTIPLY',XL,m_('MAXIMUM',m_('SUBTRACT',x,31.),0.)),k))
def gate(o,base):
    """경계가 지나간 뒤 등이 차례로 켜진다(열차를 따라 불이 이어진다)"""
    m=base.copy(); m.name='mo_g_'+o.name; o.data=o.data.copy(); o.data.materials.clear(); o.data.materials.append(m); N,p=nt(m); v=N.n('ShaderNodeValue'); f=fnode(N,OFF[0])
    k=N.n('ShaderNodeClamp',i0=N.math('DIVIDE',N.math('SUBTRACT',N.math('SUBTRACT',f,v.outputs[0]),.5),2.2)).outputs[0]; e=p.inputs['Emission Strength']; src=e.links[0].from_socket if e.links else e.default_value; N.t.links.new(N.math('MULTIPLY',k,src),e); return v.outputs[0]
def fade(m):
    """면이 지나간 만큼 실제로 꺼지는 재질. 반사 속 경계도 위쪽 경계처럼 부드럽게 풀린다"""
    N,p=nt(m); v=N.n('ShaderNodeValue'); v.outputs[0].default_value=99.; k=N.n('ShaderNodeClamp',i0=N.math('ADD',N.math('DIVIDE',N.math('SUBTRACT',v.outputs[0],fnode(N)),.60),.5)).outputs[0]; N.t.links.new(k,p.inputs['Alpha']); return v.outputs[0]
def setup(C):
    F=C.F; ob=lambda *n:[o for o in bpy.data.objects if o.name.startswith(n)]; T=Matrix.Translation
    # 차
    cc=F@T((*CP,.097))@Matrix.Rotation(CH,4,'Z'); car=[o for o in C.objs(24,31,['car_']) if o.name in I.ANIM]; w=[o for o in car if o.name.startswith('car_w')]; body=[o for o in car if o not in w]; mid=lambda o:cc.inverted()@o.matrix_world@(sum((Vector(q) for q in o.bound_box),Vector())/8); print('차',len(body),'바퀴',[(o.name,[round(q,2) for q in mid(o)]) for o in w]); assert len(w)==4
    G['car']=(cc,[(o,o.matrix_world.copy()) for o in body],[(o,o.matrix_world.copy(),*((1.50,math.copysign(.86,mid(o).y),.16) if mid(o).x>0 else (RA,math.copysign(.875,mid(o).y),0))) for o in w])
    G['cl']=[(new(o,M['koti_w']),5.5) for o in body if o.name.startswith(('car_f','car_px')) and not o.name.startswith('car_f2')]
    G['cs']=[(lamp('mo_carlamp',58,.05,(.93,.97,1)),cc@T((2.42,s*.62,.62))@(Vector((6,s*.25,-.75))).to_track_quat('-Z','Y').to_matrix().to_4x4()) for s in(-1,1)]; C.only([o for o,_ in G['cs']],'A')
    # 열차
    bg=split(bpy.data.objects['tr_t']); tb=[o for o in ob('tr_') if o.name not in('tr_t','tr_tl',bg.name)]; tf=F@T((41.4,YC,.20))
    G['tl']=[(new(o,M['koti_w']),5.5) for o in tb if o.name.startswith('tr_h') and not o.name.startswith(('tr_h2','tr_hb'))]
    ls=[(lamp('mo_trlamp',64,.10,(1,.96,.90)),tf@T((-.05,s*.62,.72))@(Vector((-7,s*.6,-.85))).to_track_quat('-Z','Y').to_matrix().to_4x4()) for s in(-1,1)]
    G['train']=(tf,[(o,o.matrix_world.copy()) for o in tb]+ls,[(bg,bg.matrix_world.copy())]); G['ts']=[o for o,_ in ls]; print('열차',len(tb))
    C.dup(tb+[bg]+G['ts'])
    # 도심항공기
    ev=ob('ev_'); G['ev']=(F@T((45.4,7.92,2.06))@Matrix.Rotation(math.radians(188),4,'Z'),[(o,o.matrix_world.copy()) for o in ev if not o.name.startswith(('ev_p','ev_h'))],[(o,o.matrix_world.copy(),1 if i%2==0 else -1) for i,o in enumerate(ob('ev_p'))],[(o,o.matrix_world.copy()) for o in ob('ev_h')])
    G['evo']=ev; print('항공기 shape',[round(float(f([float(shape(np.array([tuple(C.inv@o.matrix_world@Vector(v)-C.off-Vector((0,0,1.0)))]))[0]) for o in ev for v in o.bound_box if not o.name.startswith('ev_h')])),1) for f in(min,max)])
    # 물류 로봇
    lp=KO.spl([(42.9,5.8,0),(47.0,5.5,0),(51.0,6.0,0),(51.7,8.3,0),(50.6,10.5,0),(47.2,10.85,0),(43.0,10.75,0),(41.9,8.4,0)],.06,True); n=len(lp); tot=float(np.linalg.norm(np.diff(lp,axis=0),axis=1).sum()); A_=sorted([o for o in ob('agv') if o.name not in I.ANIM],key=lambda o:o.name); print('로봇',[o.name for o in A_],'길',round(tot,1))
    def pos(u): u=(u%1)*(n-1); k=int(u); p=lp[k]+(lp[(k+1)%n]-lp[k])*(u-k); d=lp[(k+3)%n]-lp[k]; return T((p[0],p[1],.02))@Matrix.Rotation(math.atan2(d[1],d[0]),4,'Z')
    G['agv']=[(o,o.matrix_world.copy(),u+I.T0*.012) for o,u in zip(A_,(.02,.27,.42,.60,.80))]; G['pos']=(pos,tot)
    for o,B,u in G['agv']: e=(F@pos(u)).translation-B.translation; assert e.length<.02,(o.name,e)
    rb=[o for o,*_ in G['agv']]+[bpy.data.objects['agv'],bpy.data.objects['k3cargo']]; at_=lambda M_:tuple(C.inv@M_.translation-C.off)
    ped=ob('k2zeb','k2ped_'); C.only(ped,'B'); print('보이지 않는 보행자 표시',len(ped))      # 정지 자세에서는 투명하지만 거리 값을 흐트러뜨린다
    G['bot']=([(bpy.data.objects[n],bpy.data.objects[n].matrix_world.copy()) for n in('agv','k3cargo')],0)
    G['solid']=lambda t:[(at_(o.matrix_world),.62,1.05,1. if o is A_[4] else reach(at_(o.matrix_world),t)) for o in rb]+[(at_(G['ws'][0]),1.55,1.4,float(t>=WON-1e-6))]
    # 윤축 전시대, 창고 승강기
    G['ws']=(F@T((38.9,6.3,.81))@Matrix.Rotation(-.75,4,'Z'),[(o,o.matrix_world.copy()) for o in ob('ws_b','ws_c','wsl')],[(o,o.matrix_world.copy()) for o in ob('ws_w')]); L=bpy.data.objects['k3lift']; G['lift']=(L,L.matrix_world.copy())
    # 앞 방 문 너머로 보이는 다음 방은 정지 화면 그대로 둔다: 움직이는 것은 다음 방 겹에만, 멈춘 복제는 앞 방 겹에만
    mv_=[o for o,*_ in G['agv']]+[o for o,_ in G['bot'][0]]+ev+[L]+[o for q in(1,2) for o,_ in G['ws'][q]]; st=[]
    for o in mv_: d=o.copy(); d.name='mo_st_'+o.name; bpy.context.scene.collection.objects.link(d); d.matrix_world=o.matrix_world.copy(); st.append(d)
    C.only(st,'A'); C.only(mv_+tb+[bg]+G['ts'],'B')
    G['gate']=[gate(o,o.data.materials[0]) for o in ob('k3ch','k3ln','k3gl','k3pad') if not o.name.startswith(('k3ch_b','k3ln_b'))]; print('차례로 켜지는 등',len(G['gate'])); wsO=[o for q in(1,2) for o,_ in G['ws'][q]]; C.dup([A_[4]]+wsO)
    q=C.inv@G['agv'][4][1]; G['a4']=agpath((q.translation.x-OFF[0],q.translation.y),math.atan2(q[1][0],q[0][0])); print('앞 로봇 길',round(float(G['a4'][1][-1]),2),'끝 방향',round(math.degrees(G['a4'][2][-1])),'자리',[round(v,2) for v in G['a4'][0][-1]])
    # 도로 화면은 쐐기 면이 지나간 만큼 실제로도 꺼져서, 바닥 반사와 차에 비친 빛까지 같이 사라진다
    m=M['led_koti_drive']; im=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE'); f='/srv/render/morph/koti_drive_2400.png'      # 그림이 화면보다 훨씬 촘촘하면 표본마다 다른 화소를 집어 끓는다
    if not os.path.exists(f): Image.MAX_IMAGE_PIXELS=None; q=Image.open(bpy.path.abspath(im.image.filepath)).convert('RGB'); t_=f'{f}.{os.getpid()}.png'; q.resize((2400,round(q.height*2400/q.width)),Image.LANCZOS).save(t_); os.replace(t_,f)
    im.image=bpy.data.images.load(f); G['cut']=[fade(m)]; nf=0; dk=M['koti_dk'].copy(); dk.name='mo_koti_dk'
    for o in ob('k2'):                                                              # 화면 뒤의 검은 판
        if o.type!='MESH': continue
        i=[k for k,q in enumerate(o.data.materials) if q==M['koti_dk']]
        if not i: continue
        P=np.empty(len(o.data.polygons)*3,'f4'); o.data.polygons.foreach_get('center',P); X=np.array(C.inv@o.matrix_world); P=P.reshape(-1,3)@X[:3,:3].T+X[:3,3]; I_=np.empty(len(P),'i4'); o.data.polygons.foreach_get('material_index',I_); d=np.hypot(P[:,0]-28.2,P[:,1]-5.9); k=np.isin(I_,i)&(d>5.05)&(d<5.36)&(P[:,2]<3.42)
        if k.any(): o.data.materials.append(dk); I_[k]=len(o.data.materials)-1; o.data.polygons.foreach_set('material_index',I_); o.data.update(); nf+=int(k.sum())
    G['cut'].append(fade(dk)); tl=[o for o in ob('k2ft')]; q=M['koti_t'].copy(); q.name='mo_k2ft'
    for o in tl: o.data=o.data.copy(); o.data.materials.clear(); o.data.materials.append(q)
    G['cut'].append(fade(q)); print('화면 뒤판 면',nf)
def shade(C,t):
    """도로 화면이 꺼지면 노을 해가 앞 방 바닥에 정면으로 비쳐 번쩍인다(두 방의 정지 화면에는 없는 빛). 그동안 앞 방 겹에서만 해의 거울 반사를 끈다"""
    sd=bpy.data.objects['sun_dusk']; f=G.setdefault('layer0',C.layer)
    def layer(l): f(l); sd.visible_glossy=not(l=='A' and 1.12<t<SEC-1e-6); sd.update_tag()
    C.layer=layer
def pose(C,u):
    T=Matrix.Translation; R=Matrix.Rotation; t=u*SEC; mid=0<u<1; bpy.context.view_layer.update(); shade(C,t)
    # 차
    s=at(CS,t); x,y,h=pth(s); cc,B,W=G['car']; ci=cc.inverted(); go=ci@C.F@T((x-RA*math.cos(h),y-RA*math.sin(h),.097))@R(h,4,'Z'); a0f=float(steer(s))
    sq=at(SQ,t); bf,br=at(BF,t),at(BR,t); pit=-.045*sq-(bf-br)/WB; bod=go@T((0,0,(bf+br)/2-.014*sq))@T((0,0,.45))@R(pit,4,'Y')@T((0,0,-.45)); Mb=cc@bod@ci
    for o,b in B: o.matrix_world=Mb@b
    for o,b,ax,ay,a0 in W: J=T((ax,ay,.385)); o.matrix_world=cc@go@T((0,0,at(HF if ax>0 else HR,t)))@J@R(a0f if a0 else 0,4,'Z')@R(s/.383,4,'Y')@R(-a0,4,'Z')@J.inverted()@ci@b
    on=float(g3(t/.17)); 
    for q,e in G['cl']: q.default_value=e+15*on
    for o,b in G['cs']: o.matrix_world=Mb@b; o.data.energy=150*on
    # 열차
    r=at(TR,t); tf,B,W=G['train']; ti=tf.inverted(); d=at(TB,t); Mt=tf@T((r,0,-.012*d))@T((9.,0,.6))@R(-.008*d,4,'Y')@T((-9.,0,-.6))@ti
    for o,b in B: o.matrix_world=Mt@b
    for o,b in W: o.matrix_world=tf@T((r,0,0))@ti@b
    k=float(g3((t-.3)/.25)*(1-g3((t-1.6)/.7))) if mid else 0.
    for q,e in G['tl']: q.default_value=e+16*k
    for o in G['ts']: o.data.energy=420*k
    # 도심항공기: 앞(기수)=로컬 +x. 떠오르며 기수를 살짝 들었다가 바로잡는다
    ef,B,P,H=G['ev']; ei=ef.inverted(); up=at(EU,t); e=at(EP,t); Me=ef@T((0,0,up))@R(-.020*e,4,'Y')@R(.012*e,4,'X')@ei
    for o,b in B: o.matrix_world=Me@b
    sp=at(SP,t) if mid else 0.
    for o,b,sg in P: o.matrix_world=Me@b@R(-sg*sp,4,'Z')
    for o,b in H: p=C.F@T((0,0,3.58)); top=b; o.matrix_world=top if abs(up)<1e-5 else top@Matrix.Diagonal((1,1,max(.05,(b.to_scale().z-up)/b.to_scale().z),1))
    if mid and edge(t)>=EVR[1]+.5:
        for o in G['evo']: o.matrix_world=T((0,0,-60))@o.matrix_world
    # 물류 로봇: 유도선을 따라 줄지어 들어와 차례로 멈춘다
    pos,tot=G['pos']
    for i,(o,b,u0) in enumerate(G['agv']):
        if i==4:
            X,Lc,hh=G['a4']; v=float(np.clip((t-AG0)/(AG1-AG0),0,1)); m=float(Lc[-1])*(1-v)**AGP; q=[float(np.interp(Lc[-1]-m,Lc,k)) for k in(X[:,0],X[:,1],hh)]; o.matrix_world=b if m<1e-4 else T((0,0,-60))@b if t<AG0 else C.F@T((q[0]+OFF[0],q[1],.02))@R(q[2],4,'Z')@R(.010*(1-v)**.3*float(g3(v/.4)),4,'Y'); continue
        a,z=(.95,1.95) if i==0 else (.62,1.95+.0625*((i*3)%5)); v=float(np.clip((t-a)/(z-a),0,1)); m=(1.2,5.2,3.6,2.4)[i]*(1-v)**2.05; o.matrix_world=b if m<1e-4 else C.F@pos(u0-m/tot)@R(.010*(1-v)**.3*float(g3(v/.4)),4,'Y')
    # 윤축 전시대: 차 뒤에 서 있던 것. 차가 온전히 가리는 순간부터 보인다
    for q in(1,2):
        for o,b in G['ws'][q]: o.matrix_world=b if t>=WON-1e-6 or u>=1 else T((0,0,-60))@b
    L,b=G['lift']; v=float(np.clip((t-.62)/1.53,0,1)); L.matrix_world=C.F@T((0,-2.5*(1-v)**2.4,0))@C.inv@b
    for v in G['cut']: v.default_value=edge(t)+.1 if mid else 99.
    for v in G['gate']: v.default_value=edge(t) if mid else -99.
    # 면이 아직 닿지 않은 로봇은 바닥 아래에 치워 둔다
    bot,cg=G['bot']; k=.9*(1-float(np.clip((t-.62)/1.33,0,1)))**2 if mid else 0.                 # 상자를 받을 로봇도 창고 앞에서 함께 굴러 나온다(지나가는 로봇과 80 cm 넘게 떨어진다)
    for o,b in bot: o.matrix_world=C.F@T((k,-.1*k,0))@C.inv@b
    for O,c in [([o],o) for o,*_ in G['agv'][:4]]+[([o for o,_ in bot],bot[0][0])]:
        q=C.inv@c.matrix_world.translation-C.off
        if mid and reach(tuple(q),t)<=0:
            for o in O: o.matrix_world=T((0,0,-60))@o.matrix_world
