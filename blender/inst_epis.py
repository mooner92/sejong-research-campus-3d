"""농림수산식품교육문화정보원(EPIS) 내부: 돌보면 자라는 것들. 배치와 사물은 모두 창작.
  0 스마트농업실 · 방을 덮은 유리 온실: 딸기 재배대가 안쪽으로 길게 이어진다. 앞 지붕의 차광막이 닫히면 뒤 지붕이 반 박자 늦게 따라 닫히고, 다시 걷히며 천창이 열리면 새로 맺힌 딸기가 햇빛에 함께 붉게 익는다(우수 농가의 온실 제어를 배워 다른 농가로 옮기는 연구, 스마트농업데이터 활용 우수사례집)
  1 청년농지원처 · 갈라 보인 언덕: 겉흙, 황토, 진흙, 자갈 켜 사이로 구근에서 흰 뿌리가 내려가고, 자리를 잡은 것부터 들꽃 언덕에 싹이 올라 꽃이 핀다. 자라는 튤립과 수선화 22송이 = 영농정착 우수사례집에 실린 청년농업인 22명, 양옆은 먼저 뿌리내린 이웃
  2 반려문화실 · 잔디 언덕 위, 한 줄로 그린 개와 사람: 휘어 만든 나무 띠로 그린 개가 뒤로 버티면 붉은 줄이 팽팽하고, 스스로 다가와 앉아 내민 손바닥에 앞발을 얹으면 줄이 느슨해진다(맹견·사고견 행동지도 프로그램, 벌보다 보상을 앞세우는 행동지도 윤리 가이드). 벽은 겹겹의 구릉, 천장은 물결치는 나무 살
공통 재료: 낟알 테라초, 볏짚 섞은 흙미장, 올리브빛 삼베 벽, 광목을 늘어뜨린 통로 천장. 그림은 tex_epis.py. 동작은 방마다 12초"""
from real import *
TAU=2*math.pi; PI=math.pi; T4=Matrix.Translation; R4=Matrix.Rotation; I4=Matrix.Identity(4); OFF=Matrix.Scale(1e-4,4)
RX=lambda a:R4(a,4,'X'); RY=lambda a:R4(a,4,'Y'); RZ=lambda a:R4(a,4,'Z'); SC=lambda x,y,z:Matrix.Diagonal((x,y,z,1))
YC=11.3; H=5.0; HL=3.2; WM=(1,.975,.935); NE=(1,.988,.968)               # 통로 경계, 전시 구역 천장, 통로 천장
ACT={0:12,1:12,2:12}
LABS=[('greenhouse',(2.2,10.3,1.82),(5.862,9.285,1.782),21),('roots',(19.2,11.0,1.62),(23.262,8.840,1.500),21),('leash',(38.75,11.95,1.55),(43.45,7.95,1.60),21.5)]
# ================= 메시 도구 =================
class NB:
    """넘파이 메시 빌더. L 을 두면 그 자리로 옮겨 더한다"""
    def __init__(s): s.V=[];s.F=[];s.MI=[];s.U=[];s.ms=[];s.n=0;s.L=None
    def add(s,V,F,m,uv=None):
        V=np.asarray(V,'f8').reshape(-1,3); F=np.asarray(F,'i8')
        if s.L is not None: L=np.array(s.L); V=V@L[:3,:3].T+L[:3,3]
        if m not in s.ms: s.ms.append(m)
        s.V.append(V); s.F.append(F+s.n); s.MI.append(np.full(len(F),s.ms.index(m),'i4')); s.U.append(np.zeros((F.size,2)) if uv is None else np.asarray(uv,'f8')[F.ravel()]); s.n+=len(V)
    def grid(s,P,m,wu=False,wv=False,uv=None,flip=False):
        a,b,_=P.shape; i,j=np.meshgrid(np.arange(a if wu else a-1),np.arange(b if wv else b-1),indexing='ij'); i,j=i.ravel(),j.ravel(); q=lambda i,j:(i%a)*b+j%b
        F=np.stack([q(i,j),q(i+1,j),q(i+1,j+1),q(i,j+1)],1); s.add(P.reshape(-1,3),F[:,::-1] if flip else F,m,uv)
    def tube(s,P,r,m,n=8,cap=True,uv=None):
        """uv: (마디마다 u, 상수 v)"""
        P=np.asarray(P,'f8'); K=len(P); r=np.broadcast_to(np.asarray(r,'f8'),(K,)); d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-12
        u=np.cross(d[0],(0,0,1.)); u=u if np.linalg.norm(u)>1e-3 else np.array([1.,0,0]); a=np.arange(n)*TAU/n; c,q=np.cos(a),np.sin(a); O=np.empty((K,n,3))
        for i in range(K): u=u-d[i]*(u@d[i]); u/=np.linalg.norm(u)+1e-12; w=np.cross(d[i],u); O[i]=P[i]+r[i]*(c[:,None]*u+q[:,None]*w)
        U=None if uv is None else np.stack([np.repeat(np.asarray(uv[0],'f8'),n),np.full(K*n,uv[1])],1); s.grid(O,m,wv=True,uv=U)
        if cap:
            for q_,f in((0,np.arange(n)[::-1]),(-1,np.arange(n))): s.add(O[q_],[f],m,None if U is None else np.full((n,2),(uv[0][q_],uv[1])))
    def rod(s,a,b,r,m,n=12): s.tube(np.array([a,b],'f8'),r,m,n)
    def lathe(s,c,prof,m,n=48,uv=False):
        a=np.arange(n)*TAU/n; P=np.stack([np.stack([c[0]+r*np.cos(a),c[1]+r*np.sin(a),np.full(n,c[2]+z)],-1) for r,z in prof],1); k=len(prof); s.grid(P,m,wu=True,uv=np.stack([np.tile(np.linspace(0,1,k),n),np.repeat(np.arange(n)/n,k)],1) if uv else None)
    def ball(s,c,r,m,n=12,sz=1.):
        a=np.linspace(-PI/2,PI/2,n); s.lathe(c,[(max(r*math.cos(q),1e-5),r*sz*math.sin(q)) for q in a],m,2*n)
    def box(s,x0,x1,y0,y1,z0,z1,m): s.add([(x,y,z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    def prism(s,P,z0,z1,m):
        n=len(P); s.add([(x,y,z) for z in(z0,z1) for x,y in P],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m); s.add([(x,y,z1) for x,y in P],[tuple(range(n))],m); s.add([(x,y,z0) for x,y in P],[tuple(range(n))[::-1]],m)
    def mesh(s,name,smooth=True,sharp=38):
        V=np.concatenate(s.V); me=bpy.data.meshes.new('epis_'+name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype('f4').ravel()); L=np.concatenate([f.ravel() for f in s.F]); T=np.concatenate([np.full(len(f),f.shape[1]) for f in s.F])
        me.loops.add(len(L)); me.loops.foreach_set('vertex_index',L.astype('i4')); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start',np.concatenate([[0],np.cumsum(T)[:-1]]).astype('i4')); me.polygons.foreach_set('material_index',np.concatenate(s.MI)); me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.concatenate(s.U).astype('f4').ravel())
        for m in s.ms: me.materials.append(M['epis_'+m])
        me.update(calc_edges=True); me.validate()
        if smooth:
            me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
            if sharp<180: me.set_sharp_from_angle(angle=math.radians(sharp))
        return me
    def out(s,name,L=None,glow=False,bevel=0,smooth=True,sharp=38): return ob(s.mesh(name,smooth,sharp),name,L,glow,bevel)
CUR=None
def ob(me,name,L=None,glow=False,bevel=0):
    o=bpy.data.objects.new('epis_'+name,me); bpy.context.scene.collection.objects.link(o); o.matrix_world=CUR.F@(L or I4)
    if glow: o['lg']='glow'
    if bevel: q=o.modifiers.new('b','BEVEL'); q.width=bevel; q.segments=2; q.limit_method='ANGLE'
    return o
def anim(o,f): I.anim(o,'fn',f); return o
def paint(o,*c):
    """물체 색을 재질에 넘기는 값으로 쓴다"""
    c=(*c,0,0,0)[:3]+(1,)
    if max(abs(a-b) for a,b in zip(o.color,c))>1e-3: o.color=c
def flip(a,b): return R4(b-a,4,'Z')
def round_rect(x0,x1,y0,y1,r,n=12): return [(cx+r*math.cos(a+i*PI/2/n),cy+r*math.sin(a+i*PI/2/n)) for cx,cy,a in((x1-r,y1-r,0),(x0+r,y1-r,PI/2),(x0+r,y0+r,PI),(x1-r,y0+r,PI*1.5)) for i in range(n+1)]
def wash(p,w,h,e,d,col=WM,lg='glow',gl=False):
    """방향 d 를 보는 면광원. gl: 윤기에 비친다(눈, 잎, 유리의 반짝임)"""
    o=CUR.light(*p,w,h,e,col); o['lg']=lg; o.visible_glossy=gl; o.matrix_world=CUR.F@T4(p)@Vector(d).to_track_quat('-Z','Y').to_matrix().to_4x4(); return o
def key(p,w,h,e,d,col=WM,gl=False,n=.5):
    """주인공 빛. n 만큼은 밤에도 남고 나머지는 낮에만 켜져, 밤에는 방이 가라앉고 주인공만 남는다"""
    wash(p,w,h,e*n,d,col,'glow',gl); wash(p,w,h,e*(1-n)*1.06,d,col,'int',gl)
def day(p,w,h,e,d=(0,0,-1)):
    """낮과 새벽의 하늘빛 채움. 밤에는 꺼진다"""
    for g,k,c in(('env_day',1.,(.97,.985,1)),('env_dawn',.45,(1,.95,.9)),('env_dusk',.18,(1,.92,.86))): wash(p,w,h,e*k,d,c,g)
def rs(u,a,b): return I.smooth((u-a)/(b-a))
# ================= 재질 =================
def obj(N): return N.n('ShaderNodeTexCoord').outputs['Object']
def uvn(N): q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); return q.outputs[0],q.outputs[1]
def ocol(N): q=N.n('ShaderNodeSeparateColor',i0=N.n('ShaderNodeObjectInfo').outputs['Color']); return q.outputs[0],q.outputs[1],q.outputs[2]
def link(N,a,b): N.t.links.new(a,b)
def bump(N,p,h,s=.3,d=.004): link(N,N.n('ShaderNodeBump',Strength=s,Distance=d,Height=h).outputs[0],p.inputs['Normal'])
def rmp(N,v,a,b): return N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=v,**{'From Min':a,'From Max':b}).outputs[0]
def outm(m): return [n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL'][0]
def through(m,col,f):
    """얇은 천과 꽃잎, 잎: 빛이 비쳐 나온다. col 은 색 또는 소켓"""
    N,p=nt(m); tl=N.n('ShaderNodeBsdfTranslucent',Color=col); link(N,N.n('ShaderNodeMixShader',i0=f,i1=p.outputs[0],i2=tl.outputs[0]).outputs[0],outm(m).inputs[0])
def picture(name,f,scale,rough,val=1.,sat=1.,flat=0.,flatc='#b5ad9d',h=None,bs=.2,rot=0.):
    """tex_epis.py 그림을 상자 투영으로 입힌다. flat: 무늬 대비를 낮추는 정도"""
    m=mat('epis_'+name,'#ffffff',rough); N,p=nt(m); mp=N.n('ShaderNodeMapping',Vector=obj(N),Scale=(1/scale,)*3,Rotation=(0,0,rot)).outputs[0]
    def im(s,cs): x=N.n('ShaderNodeTexImage',{'projection':'BOX','projection_blend':.1},Vector=mp); x.image=bpy.data.images.load(f'{I.TX}epis_{f}_{s}.jpg',check_existing=True); x.image.colorspace_settings.name=cs; return x.outputs[0]
    c=N.n('ShaderNodeHueSaturation',Saturation=sat,Value=val,Color=im('c','sRGB')).outputs[0]
    if flat: c=N.mix(flat,c,hexc(flatc))
    link(N,c,p.inputs['Base Color'])
    if h=='r': link(N,N.math('MULTIPLY_ADD',N.math('SUBTRACT',im('r','Non-Color'),.45),.6,rough),p.inputs['Roughness'])
    if h=='h': bump(N,p,im('h','Non-Color'),bs,.004)
    return m
def leaf(name,a,b,vein,ro=.42,tr=.34,k=9.,side=True):
    """잎: 조각마다 빛깔이 다르고, UV(u 길이, v 폭)로 잎맥을 그린다"""
    m=mat('epis_'+name,a,ro); N,p=nt(m); r=N.n('ShaderNodeNewGeometry').outputs['Random Per Island']; u,v=uvn(N); av=N.math('ABSOLUTE',v); c=N.mix(N.math('MULTIPLY_ADD',r,.7,N.math('MULTIPLY',N.noise(obj(N),30,3),.3)),hexc(a),hexc(b)); w=N.math('SUBTRACT',1,rmp(N,av,.0,.07))
    if side: w=N.math('MAXIMUM',w,N.math('MULTIPLY',rmp(N,N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',N.math('SUBTRACT',N.math('MULTIPLY',u,k),N.math('MULTIPLY',av,2.2))),.5)),.40,.5),.55))
    c=N.mix(N.math('MULTIPLY',w,.5),c,hexc(vein)); link(N,c,p.inputs['Base Color']); bump(N,p,w,-.35,.002); through(m,N.n('ShaderNodeHueSaturation',Saturation=1.1,Value=1.7,Color=c).outputs[0],tr); return m
def petal(name,base,mid,tip,ro=.45,tr=.42,dark=None):
    """꽃잎: u 는 밑동에서 끝, 세로 결이 있다"""
    m=mat('epis_'+name,mid,ro,coat=.05); N,p=nt(m); u,v=uvn(N); r=N.n('ShaderNodeNewGeometry').outputs['Random Per Island']; c=N.ramp(u,[(0,base),(.28,mid),(1,tip)]); s=N.noise(N.n('ShaderNodeCombineXYZ',i0=N.math('MULTIPLY',v,14),i1=N.math('MULTIPLY',u,1.4),i2=N.math('MULTIPLY',r,40)).outputs[0],1.,4,.6); c=N.n('ShaderNodeHueSaturation',Value=N.math('MULTIPLY_ADD',s,.5,.76),Color=c).outputs[0]
    if dark: c=N.mix(N.math('MULTIPLY',N.math('SUBTRACT',1,rmp(N,N.math('ABSOLUTE',v),.05,.42)),N.math('MULTIPLY',N.math('SUBTRACT',1,rmp(N,u,.55,.98)),.75)),c,hexc(dark))
    link(N,c,p.inputs['Base Color']); bump(N,p,s,.12,.001); p.inputs['Sheen Weight'].default_value=.15; through(m,N.n('ShaderNodeHueSaturation',Saturation=1.05,Value=1.25,Color=c).outputs[0],tr); return m
def solid(name,early,late,ring=.013,ax='x',off=(0,0,0),ro=.46,cut=.0,val=1.,coat=.12):
    """통나무를 깎은 나무: 나이테가 굽은 면을 따라 드러난다. cut: 끌로 파낸 자국"""
    m=mat('epis_'+name,early,ro,coat=coat); N,p=nt(m); o=N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=obj(N),i1=off).outputs[0]; st={'x':(.12,1,1),'z':(1,1,.12)}[ax]; q=N.n('ShaderNodeMapping',Vector=o,Scale=st).outputs[0]; w=N.n('ShaderNodeVectorMath',{'operation':'SCALE'},i0=N.n('ShaderNodeVectorMath',{'operation':'SUBTRACT'},i0=N.n('ShaderNodeTexNoise',Vector=q,Scale=3.2,Detail=3.,Roughness=.5).outputs['Color'],i1=(.5,.5,.5)).outputs[0],Scale=.15).outputs[0]; q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=q,i1=w).outputs[0])
    a,b=(q.outputs[1],q.outputs[2]) if ax=='x' else (q.outputs[0],q.outputs[1]); d=N.math('SQRT',N.math('ADD',N.math('MULTIPLY',a,a),N.math('MULTIPLY',b,b))); d=N.math('ADD',d,N.math('MULTIPLY',N.math('SUBTRACT',N.noise(N.n('ShaderNodeMapping',Vector=o,Scale=st).outputs[0],7.,2,.5),.5),ring*2.6)); t=N.math('FRACT',N.math('DIVIDE',d,ring)); g=N.math('MULTIPLY',rmp(N,t,.35,.9),N.math('SUBTRACT',1,rmp(N,t,.93,1.)))
    fib=N.noise(N.n('ShaderNodeMapping',Vector=o,Scale=(5,150,150) if ax=='x' else (150,150,5)).outputs[0],1.,3,.6); big=N.noise(o,4.,3); c=N.mix(N.math('MULTIPLY',g,N.math('MULTIPLY_ADD',N.noise(o,9.,2),.36,.10)),hexc(early),hexc(late)); c=N.n('ShaderNodeHueSaturation',Value=N.math('MULTIPLY',val,N.math('ADD',N.math('MULTIPLY_ADD',fib,.34,.70),N.math('MULTIPLY',big,.28))),Color=c).outputs[0]; link(N,c,p.inputs['Base Color']); link(N,N.math('MULTIPLY_ADD',fib,.22,ro-.11),p.inputs['Roughness'])
    if cut:
        v=N.n('ShaderNodeTexVoronoi',{'feature':'SMOOTH_F1'},Vector=N.n('ShaderNodeMapping',Vector=o,Scale=(.55,1,1) if ax=='x' else (1,1,.55)).outputs[0],Scale=27.); v.inputs['Smoothness'].default_value=.12; dd=N.math('MULTIPLY',v.outputs[0],v.outputs[0]); link(N,N.n('ShaderNodeBump',Strength=cut,Distance=.012,Height=N.math('ADD',dd,N.math('MULTIPLY',fib,.05))).outputs[0],p.inputs['Normal'])
    else: bump(N,p,fib,.12,.002)
    return m
def kmats():
    picture('floor','grain',2.3,.27,.60,.50,.42,'#a5a199','r'); picture('straw','straw',2.0,.93,.98,.48,h='h',bs=.45); picture('stage','straw',2.4,.50,.075,.8,h='h',bs=.08)
    pbr('epis_olive','rough_linen',.42,tint='#5a603e',rough=1.1,bump=1.8,sat=.18,val=1.10); pbr('epis_oliveb','rough_linen',.42,tint='#3e442c',rough=1.1,bump=1.6,sat=.18,val=1.0); pbr('epis_ash','white_oak_veneer',1.5,tint='#f5e2c2',rough=.95,bump=.4,val=1.12,sat=.75); pbr('epis_ashz','white_oak_veneer',1.5,tint='#f5e2c2',rough=.95,bump=.4,val=1.12,sat=.75,rot=PI/2)
    pbr('epis_cotton','rough_linen',.55,tint='#f1e6cd',rough=1.1,bump=.9,sat=.35,val=1.75); m=M['epis_cotton']; through(m,hexc('#f3e2bf'),.42)
    pbr('epis_sheer','rough_linen',.5,tint='#f6eedd',rough=1.1,bump=.5,sat=.25,val=1.9); m=M['epis_sheer']; through(m,hexc('#f5ead2'),.58)
    pbr('epis_blanket','wool_boucle',.35,tint='#d9c9a5',rough=1.,bump=2.2,sat=.5,val=1.25)
    mat('epis_blk','#15160f',.45,.35); mat('epis_ceil','#14150f',.9); mat('epis_bat','#1f2016',.7); mat('epis_brass','#c7a15a',.26,1); mat('epis_steel','#c9ccc9',.28,1); mat('epis_white','#e9e7de',.38); mat('epis_ring','#201e15',.5)
    for n,c,e in(('led','#ffe3b0',5.),('led2','#fff0d8',8.),('lamp','#ffedd0',11.),('edge','#ffd68c',3.4)): mat('epis_'+n,c,.5,emit=e).cycles.emission_sampling='NONE'
    glass('epis_glass','#f1f6f0',.03,.004,.015); [setattr(n.inputs[1],'default_value',.48) for n in M['epis_glass'].node_tree.nodes if n.type=='MATH' and n.operation=='MULTIPLY' and abs(n.inputs[1].default_value-.85)<.01]
    pbr('epis_oak','white_oak_veneer',1.5,tint='#856a50',rough=.9,bump=.45,val=.70,sat=.65); pbr('epis_oakz','white_oak_veneer',1.5,tint='#856a50',rough=.9,bump=.45,val=.70,sat=.65,rot=PI/2)
# ================= 몸체 =================
def swag(b,x0,x1,y0,y1,z,sag,n=14,ny=30,m='cotton'):
    """두 막대 사이에 늘어뜨린 광목. 가장자리로 갈수록 살짝 덜 처진다"""
    u=np.linspace(0,1,n); v=np.linspace(0,1,ny); X=x0+(x1-x0)*u[:,None]*np.ones(ny)[None]; Y=y0+(y1-y0)*v[None]*np.ones(n)[:,None]; Z=z-sag*4*u[:,None]*(1-u[:,None])*(1+.05*np.sin(v*7+x0*3))[None]-.006*np.sin(v*41+x0)[None]*np.sin(u*PI)[:,None]; b.grid(np.stack([X,Y,Z],-1),m)
def shell_(R):
    b=R.mb(); w=NB(); E=R.END; X_=[0]+R.PX+[E]; k=M
    b.b(0,E,0,YW,-.02,.02,k['epis_floor']); [b.b(x-.002,x+.002,0,YW,.0198,.0204,k['epis_brass']) for x in np.arange(3.6,E,3.6)]; [b.b(0,E,y-.002,y+.002,.0198,.0204,k['epis_brass']) for y in(YC,YC-3.6,YC-7.2,15.)]
    for x in R.PX: w.box(x-.2,x+.2,0,DOOR[0],0,H+.2,'straw'); w.box(x-.2,x+.2,DOOR[1],YW,0,HL+.6,'straw'); w.box(x-.2,x+.2,DOOR[0],DOOR[1],2.80,HL+.6,'straw')
    w.box(0,E,YW,YW+.4,0,HL+.6,'straw'); w.box(E,E+.3,0,YW,0,H+.2,'straw'); w.box(-.2,.0,0,YW,3.,H+.2,'straw'); w.box(-.2,0,0,DOOR[0],0,3.,'straw'); w.box(-.2,0,DOOR[1],YW,0,3.,'straw'); w.out('walls',smooth=False)
    for x in R.PX:
        for y in(DOOR[0],DOOR[1]-.05): b.b(x-.235,x+.235,y,y+.05,.02,2.81,k['epis_ashz'])
        b.b(x-.235,x+.235,DOOR[0],DOOR[1],2.76,2.815,k['epis_ash'])
    # 전시 구역: 검은 올리브빛 천장과 가는 살대. 통로와 만나는 앞머리는 물푸레
    b.b(-.2,E+.3,-.5,YC+.1,H+.02,H+.2,k['epis_ceil']); b.b(-.2,E+.3,YC,YW+.4,HL+.62,HL+.7,k['epis_ceil']); b.b(0,E,YC,YC+.08,HL-.10,H+.1,k['epis_straw']); b.b(0,E,YC-.02,YC+.10,HL-.16,HL-.04,k['epis_ash'])
    for x in np.arange(.3,E,.45): b.b(x-.02,x+.02,0,YC,H-.10,H+.02,k['epis_bat'])
    R.out(b,'epis_shell',.004)
    # 통로: 광목을 늘어뜨린 천장과 그 위의 빛
    c=NB(); q=NB(); d=1.2
    for i in range(int(E/d)):
        x=i*d; hit=[p for p in R.PX if x-.01<p-.2<x+d or x<p+.2<x+d+.01]; swag(c,x+.02,x+d-.02,YC+.12,YW-.05,HL,.17); q.rod((x,YC+.10,HL),(x,YW,HL),.014,'ash',10)
    c.out('swag',sharp=180); q.out('swagrod')
    for x0,x1 in zip(X_,X_[1:]): wash(((x0+x1)/2,15.4,HL+.45),x1-x0-.6,7.2,650,(0,0,-1),(1,.965,.915),'int'); u=wash(((x0+x1)/2,15.6,1.2),x1-x0-1.,5.,26,(0,0,1),NE,'int')
def backdrop(R,i,m='olive',x=None,y0=.55,y1=11.1,z1=H-.25,w=1.18):
    """칸막이 앞에 선 삼베 벽판. 판 사이는 가는 그늘, 바닥에는 숨은 빛"""
    x=(R.PX+[R.END])[i]-.2 if x is None else x; b=NB(); n=round((y1-y0)/w); q=(y1-y0)/n
    for j in range(n): b.box(x-.075,x-.03,y0+q*j+.006,y0+q*(j+1)-.006,.12,z1,m)
    b.out('back%d'%i,bevel=.012); g=NB(); g.box(x-.05,x-.03,y0,y1,.055,.075,'edge'); g.out('backled%d'%i,glow=True); u=NB(); u.box(x-.029,x-.0,y0-.02,y1+.02,.02,z1+.02,'blk'); u.out('backblk%d'%i)
def arcwall(name,c,face,W,h=3.5,bow=.9,w=.92,m='olive'):
    """무대 뒤에 선 굽은 삼베 벽. c: 가운데, face: 보는 쪽(단위), W: 길이. 판 사이 그늘과 바닥의 숨은 빛"""
    f=np.array(face)/np.linalg.norm(face); s=np.array([-f[1],f[0]]); n=round(W/w); b=NB(); g=NB(); u=NB(); P=lambda k,o=0.:np.array(c)+s*k*W/2+f*(bow*k*k+o); k_=np.linspace(-1,1,n+1)
    for a,e in zip(k_,k_[1:]):
        p,q=P(a),P(e); d=(q-p)/np.linalg.norm(q-p); N_=np.array([-d[1],d[0]]); N_=N_ if N_@f>0 else -N_; p2,q2=p+d*.006,q-d*.006; b.prism([tuple(p2),tuple(q2),tuple(q2+N_*.045),tuple(p2+N_*.045)],.12,h,m); u.prism([tuple(p-N_*.10),tuple(q-N_*.10),tuple(q-N_*.001),tuple(p-N_*.001)],.02,h+.02,'blk')
        g.prism([tuple(p+N_*.004),tuple(q+N_*.004),tuple(q+N_*.022),tuple(p+N_*.022)],.055,.073,'edge')
    b.out(name,bevel=.010); u.out(name+'b'); g.out(name+'l',glow=True); m_=(k_[1:]+k_[:-1])/2; return [tuple(P(k)) for k in m_],[tuple(f)]*n
def graze(R,P,N,e=95,up=.42,z=H-.16):
    """벽 위에서 천을 스치며 내려오는 작은 등. P: 벽을 따라 놓인 자리, N: 자리마다 벽에서 방 쪽(단위)"""
    b=NB(); g=NB()
    for p,n in zip(P,N): a=Vector((p[0]+n[0]*up,p[1]+n[1]*up,z)); b.rod(a,a+Vector((0,0,.15)),.040,'blk',18); g.rod(a-Vector((0,0,.002)),a+Vector((0,0,.004)),.028,'lamp',16); R.spot(tuple(a-Vector((0,0,.01))),(p[0]+n[0]*.05,p[1]+n[1]*.05,.5),e,62,WM)
    b.out('gz%d'%int(P[0][0]*97+P[0][1]*31)); g.out('gzl%d'%int(P[0][0]*97+P[0][1]*31),glow=True)
def line(x0,x1,y,z=H-.12,w=.022):
    """살대 사이에 끼운 가는 선조명"""
    g=NB(); g.box(x0,x1,y-w,y+w,z-.012,z,'led2'); g.out('line%d'%int(x0*10+y*100),glow=True); b=NB(); b.box(x0-.02,x1+.02,y-w-.014,y+w+.014,z-.006,z+.05,'blk'); b.out('lineb%d'%int(x0*10+y*100)); wash(((x0+x1)/2,y,z-.03),x1-x0,.06,55*(x1-x0)/6,(0,0,-1),WM,'int')
def rail(R,pts,z,tg,e=60,ang=34,col=WM):
    """천장에 매단 전시 조명 레일. tg: 비추는 자리들"""
    b=NB(); P=[Vector((*p,z)) for p in pts]
    for a,c in zip(P,P[1:]): b.rod(a,c,.017,'blk',10)
    for p in P[::max(1,len(P)-1)]: b.rod(p,(p.x,p.y,H),.006,'blk',6)
    g=NB(); L=[(c-a).length for a,c in zip(P,P[1:])]; S=sum(L)
    for j,t in enumerate(tg):
        s=S*(j+.5)/len(tg); k=0
        while s>L[k]: s-=L[k]; k+=1
        p=P[k].lerp(P[k+1],s/L[k])-Vector((0,0,.13)); d=(Vector(t)-p).normalized(); b.rod(p+Vector((0,0,.13)),p,.006,'blk',6); b.rod(p-d*.07,p+d*.08,.036,'blk',18); g.rod(p+d*.0805,p+d*.082,.026,'lamp',16); R.spot(tuple(p+d*.09),t,e,ang,col)
    b.out('rail%d'%int(z*1000+pts[0][0]*7)); g.out('raill%d'%int(z*1000+pts[0][0]*7),glow=True)
def stage(name,P,h=.12,m='stage',edge=True):
    """낮은 무대: 아래쪽에 밀빛 선"""
    b=NB(); b.prism(P,.055,h,m); o=b.out(name,bevel=.012,sharp=30); c=np.array(P); q=c.mean(0); P2=[tuple(q+(p-q)*(1-.07/np.linalg.norm(p-q))) for p in c]; b=NB(); b.prism(P2,.02,.056,'blk'); b.out(name+'b')
    if edge: P3=[tuple(q+(p-q)*(1-.045/np.linalg.norm(p-q))) for p in c]; g=NB(); g.tube(np.array([(*p,.047) for p in P3+P3[:1]]),.0065,'edge',6,False); g.out(name+'e',glow=True)
WIN=[(.4,10.4),(18.6,28.4),(36.6,46.4)]
def windows(R):
    """세로로 긴 창과 창 전체를 덮는 얇은 광목 커튼. 밖은 비쳐 보이기만 한다"""
    b=NB(); g=NB(); E=R.END; b.box(-.6,E+.6,-1.,0,-.45,.06,'straw'); b.box(-.6,E+.6,-1.,.05,H-.35,H+.5,'straw'); b.box(-.4,E+.4,0,YW,-.45,-.02,'blk'); xs=[-.4]+[q for w in WIN for q in w]+[E+.4]
    for x0,x1 in zip(xs[::2],xs[1::2]): b.box(x0,x1,-.9,.0,0,H,'straw')
    for x0,x1 in WIN:
        n=round((x1-x0)/1.65); d=(x1-x0)/n
        for i in range(n+1): b.box(x0+i*d-.045,x0+i*d+.045,-.55,-.12,.02,H,'ashz')
        g.box(x0,x1,-.36,-.35,.06,H-.35,'glass'); b.box(x0,x1,-.40,-.30,2.62,2.67,'blk')
    b.out('win',smooth=False); g.out('winglass',smooth=False)
    c=NB(); r=R_(4)
    for x0,x1 in WIN:
        n=int((x1-x0+.5)/.022); x=np.linspace(x0-.25,x1+.25,n); f=np.cumsum([r.uniform(.75,1.25) for _ in range(n)])*.022*TAU/.155; Z=np.linspace(.035,H-.37,9); A=.052*(1+.25*np.sin(x*1.7)); P=np.stack([np.stack([x+.012*np.cos(f)*q,.17+A*np.sin(f+.35*q),np.full(n,z)],-1) for z,q in zip(Z,np.linspace(1,0,9))],1); c.grid(P,'sheer'); q=NB(); q.rod((x0-.3,.17,H-.36),(x1+.3,.17,H-.36),.014,'blk',10); q.out('crod%d'%int(x0))
    c.out('sheer',sharp=180)
# ================= 온실과 언덕이 함께 쓰는 도구 =================
def cub(u): u=min(max(u,0.),1.); return u*u*(3-2*u)
def nstep(x,a,b): x=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return x*x*(3-2*x)
SKYC=dict(dawn=('#8aa3cb','#f2c6a4','#fbe3cf',.50,('#b09fa6','#87848a','#5f6a58')),day=('#4f8fc9','#d3e2e0','#ffffff',.62,('#9fb7b8','#71936f','#4d6f3f')),dusk=('#4d679c','#ee9a62','#ffcba1',.46,('#a37a7c','#6f5859','#453f3a')),night=('#123d60','#5b8399','#5f87a0',.52,('#2f5266','#1c3a4b','#102530')))      # 하늘 위, 지평선, 구름, 밝기, 겹산 셋
HB=(1.75,1.05,.21,1.),(1.20,.80,.33,9.),(.62,.50,.50,23.)                 # 겹산: 바닥 높이, 높낮이, 잦기, 씨
def skymat(k,name,hz,zt,lift=0.,cl=.5):
    """빛나는 하늘막. 시간대마다 한 장씩 겹쳐 두고 그 시간의 빛 묶음으로만 켠다. UV 는 (가로 m, 높이 m). hz<0 이면 천장이라 구름만"""
    n=f'epis_sky{name}_{k}'; zen,hor,clo,st,hl=SKYC[k]; m=bpy.data.materials.new(n); M[n]=m; m.use_nodes=True; m.node_tree.nodes.clear(); N=NT(m.node_tree); u,v=uvn(N); P=lambda a,b,s=0.:N.n('ShaderNodeCombineXYZ',i0=N.math('MULTIPLY',u,a),i1=N.math('MULTIPLY',v,b),i2=s).outputs[0]
    n1=N.noise(P(.16,.30 if hz<0 else .55,3.),1.,6,.56); w=N.math('MULTIPLY',rmp(N,n1,.46,.70),cl)
    if hz<0: c=N.mix(w,hexc(zen),hexc(clo))
    else:
        c=N.mix(rmp(N,v,hz,zt),hexc(hor),hexc(zen)); c=N.mix(N.math('MULTIPLY',w,rmp(N,v,hz+.2,hz+1.2)),c,hexc(clo))
        for (b,a,f,s),h in zip(HB,hl):
            top=N.math('ADD',b+lift-a*.5,N.math('MULTIPLY',N.noise(N.n('ShaderNodeCombineXYZ',i0=N.math('MULTIPLY',u,f),i1=s).outputs[0],1.,5,.5),a*2.)); d=N.math('SUBTRACT',top,v); hc=N.mix(N.math('MULTIPLY',rmp(N,d,.0,.80),.50),hexc(h),hexc(hor)); c=N.mix(rmp(N,d,-.035,.035),c,hc)
    e=N.n('ShaderNodeEmission',Color=c,Strength=st); N.n('ShaderNodeOutputMaterial',i0=N.n('ShaderNodeAddShader',i0=e.outputs[0],i1=N.n('ShaderNodeBsdfTransparent').outputs[0]).outputs[0]); m.cycles.emission_sampling='NONE'; return m
def sky(name,quad,**kw):
    """quad(b,i,m): 하늘막 한 장을 b 에 더한다. i 번째는 조금씩 앞으로"""
    for i,k in enumerate(('dawn','day','dusk','night')): skymat(k,name,**kw); b=NB(); quad(b,i*.004,f'sky{name}_{k}'); o=b.out(f'sky{name}_{k}',sharp=180); o['lg']='env_'+k; o.visible_shadow=False
SUNC=(('env_dawn',2.3,(1,.74,.55)),('env_day',6.3,(1,.94,.83)),('env_dusk',3.0,(1,.60,.34)),('env_night',1.5,(.80,.90,1.)))
def sunlight(name,at,to,O,k=1.,recv=None):
    """해: 나란한 빛. O 만 그늘을 만들고 recv(없으면 O) 만 비춘다. 건물의 지붕은 막지 않는다. 밤에는 엷은 달빛"""
    cs=[]
    for n,q in(('b',O),('r',recv or O)): c=bpy.data.collections.new(f'epis_{name}_{n}'); [c.objects.link(o) for o in q]; cs.append(c)
    for g,e,col in SUNC: l=bpy.data.lights.new('sn','SUN'); l.energy=e*k; l.angle=.020; l.color=col; o=bpy.data.objects.new('sn',l); bpy.context.scene.collection.objects.link(o); o['lg']=g; o.matrix_world=CUR.F@T4(at)@Vector(to).to_track_quat('Z','Y').to_matrix().to_4x4(); o.light_linking.blocker_collection=cs[0]; o.light_linking.receiver_collection=cs[1]
def fresh(old): return [o for o in bpy.data.objects if o.type=='MESH' and o.name not in old and not o.name.startswith('epis_sky')]
def names(): return {o.name for o in bpy.data.objects}
def join(c,t,L=I4):
    """다른 빌더 t 를 자리 L 로 옮겨 c 에 더한다"""
    A=np.array(L); n0=c.n; [c.ms.append(m) for m in t.ms if m not in c.ms]; mp=np.array([c.ms.index(m) for m in t.ms])
    for V,F,I_,U in zip(t.V,t.F,t.MI,t.U): c.V.append(V@A[:3,:3].T+A[:3,3]); c.F.append(F+n0); c.MI.append(mp[I_].astype('i4')); c.U.append(U)
    c.n+=t.n; return c
def bricks(b,C,H,z0,z1,m,bend=None,seed=1,ch=.004):
    """모서리를 깎은 벽돌 깔기. C: 가운데 (n,2), H: 반 크기 (n,2)"""
    r=np.random.default_rng(seed); n=len(C); s=np.array([(-1,-1),(1,-1),(1,1),(-1,1)],float); dz=r.normal(0,.0009,n)[:,None]+r.normal(0,.0012,(n,1))*s[None,:,0]; Q=C[:,None]+H[:,None]*s[None]; q=C[:,None]+(H-ch)[:,None]*s[None]; V=np.concatenate([np.dstack([Q,np.full((n,4),z0)]),np.dstack([Q,z1-ch*.8+dz]),np.dstack([q,z1+dz])],1).reshape(-1,3); V=bend(V) if bend else V; k=np.arange(4); j=(k+1)%4
    f=np.concatenate([np.stack([k+o,j+o,j+o+4,k+o+4],1) for o in(0,4)]+[np.array([[8,9,10,11]])]); b.add(V,(np.arange(n)[:,None,None]*12+f[None]).reshape(-1,4),m)
def mats7():
    if 'epis_brick' in M: return
    m=mat('epis_brick','#a4713f',.72); N,p=nt(m); o=obj(N); r=N.n('ShaderNodeNewGeometry').outputs['Random Per Island']; c=N.ramp(r,[(0,'#74523a'),(.25,'#8a6244'),(.5,'#97704b'),(.75,'#835d42'),(1,'#a27d58')]); g=N.noise(o,38,5,.65); c=N.n('ShaderNodeHueSaturation',Value=N.math('MULTIPLY_ADD',g,.60,.62),Saturation=.92,Color=c).outputs[0]; c=N.mix(N.ramp(N.noise(o,150,3,.7),[(.60,0.),(.75,.35)]),c,hexc('#e0c39a')); link(N,c,p.inputs['Base Color']); link(N,N.math('MULTIPLY_ADD',g,.40,.42),p.inputs['Roughness']); bump(N,p,g,.35,.003)
    mat('epis_sand','#8a7356',.95); m=mat('epis_moss','#43573b',.36,coat=.25); mat('epis_mossm','#43573b',.85); mat('epis_alu7','#dfe2db',.33,.55)
    m=mat('epis_gravel','#b8ab95',.6); N,p=nt(m); q=N.n('ShaderNodeNewGeometry').outputs['Random Per Island']; o=obj(N); c=N.ramp(q,[(0,'#8d857a'),(.3,'#b5a88f'),(.55,'#cfc5b0'),(.8,'#9b8f7e'),(1,'#ddd5c4')]); c=N.mix(N.ramp(N.noise(o,70,4),[(.4,.35),(.62,0.)]),c,hexc('#6a5d4d')); link(N,c,p.inputs['Base Color']); bump(N,p,N.noise(o,120,3),.2,.002)
    # 김이 서린 온실 유리: 비탈 아래로 갈수록 뿌옇다. 그늘을 만들 때는 맑은 유리로 친다
    m=bpy.data.materials.new('epis_gpane'); M['epis_gpane']=m; m.use_nodes=True; m.node_tree.nodes.clear(); N=NT(m.node_tree); u,v=uvn(N); P=lambda a,b:N.n('ShaderNodeCombineXYZ',i0=N.math('MULTIPLY',u,a),i1=N.math('MULTIPLY',v,b)).outputs[0]; fog=N.math('MULTIPLY',rmp(N,N.math('ADD',N.math('MULTIPLY',v,.62),N.math('MULTIPLY',N.noise(P(.9,2.6),1.,5,.62),.72)),.52,1.02),.46); dr=N.math('MULTIPLY',rmp(N,N.noise(P(26.,1.6),1.,4,.6),.60,.74),.10); fog=N.math('ADD',fog,dr)
    fr=N.math('ADD',N.math('MULTIPLY',N.n('ShaderNodeLayerWeight',Blend=.25).outputs['Fresnel'],.34),.015); tr=N.n('ShaderNodeBsdfTransparent',Color=hexc('#f2f8f1')).outputs[0]; di=N.n('ShaderNodeAddShader',i0=N.n('ShaderNodeBsdfDiffuse',Color=(.27,.34,.31,1)).outputs[0],i1=N.n('ShaderNodeBsdfTranslucent',Color=(.44,.46,.45,1)).outputs[0]).outputs[0]
    s=N.n('ShaderNodeMixShader',i0=fr,i1=N.n('ShaderNodeMixShader',i0=fog,i1=tr,i2=di).outputs[0],i2=N.n('ShaderNodeBsdfGlossy',Color=(.93,.96,1,1),Roughness=.035).outputs[0]).outputs[0]; sh=N.n('ShaderNodeMixShader',i0=N.n('ShaderNodeLightPath').outputs['Is Shadow Ray'],i1=s,i2=N.n('ShaderNodeBsdfTransparent',Color=N.mix(fog,hexc('#f0f5ee'),hexc('#8f938e'))).outputs[0]).outputs[0]; N.n('ShaderNodeOutputMaterial',i0=sh)
# ================= 0. 스마트농업: 방을 덮은 유리 온실 =================
GX0,GX1,GP=1.2,17.6,2.05; YL=(11.12,5.74,.36); GB=(8.43,3.05); GH=2.69; EV=3.0; TH=math.radians(28); RG=EV+GH*math.tan(TH); SL=GH/math.cos(TH)      # 앞뒤 끝, 틀 간격, 기둥 줄, 두 지붕의 용마루 자리, 반 폭, 처마, 물매, 용마루 높이, 비탈 길이
ROW=((8.85,4.80),(6.95,4.05),(4.45,5.6),(2.35,7.4)); RX1=16.95; BZ=1.20; XV=9.4; SKZ=4.86      # 재배대 줄(y, 앞 끝 x), 뒤 끝, 높이, 천창과 차광막이 시작하는 x, 하늘막 높이
NP=92; SD=.105; LAG=.9; CX=2.2                                          # 차광막 주름 수, 유리 아래로 떨어진 거리, 뒷줄이 늦는 시간, 카메라 x
def g_vent(t,r):
    """천창이 열린 정도(0..1). r=0 앞 지붕, 1 뒤 지붕"""
    x=I.lt(t,12)-r*LAG; return 1-cub((x-2.0)/2.0)+cub((x-4.9)/2.1)
def g_shade(t,r):
    """차광막이 걷힌 정도"""
    x=I.lt(t,12)-r*LAG; return 1-cub((x-1.0)/2.9)+cub((x-5.5)/2.9)
def g_fruit(t,r,j):
    """(크기, 익은 정도). 막이 덮인 사이 딴 자리에서 새 열매가 맺혀 햇빛에 익는다"""
    x=I.lt(t,12)-r*LAG-j; s=1-cub((x-3.5)/.9)
    if x>4.4: s=.55*cub((x-4.4)/1.1)+.45*cub((x-5.6)/3.6)
    return max(s,1e-3),(1. if x<4.4 else cub((x-6.9)/3.6))
def leaflet(b,L,w,D,up,seed,m='leaf',nu=9,nv=7,fold=.35,curl=.5):
    """톱니가 있는 잎 하나. D: 뻗는 방향(단위), up: 윗면 쪽"""
    r=np.random.default_rng(seed); u=np.linspace(0,1,nu); v=np.linspace(-1,1,nv); D=np.asarray(D,float); D/=np.linalg.norm(D); S=np.cross(D,up); S/=np.linalg.norm(S); N=np.cross(S,D); W=w*np.sin(PI*np.clip(u,0,1)**.78)**.75; W[0]=.02*w; W[-1]=.05*w; tooth=1+.10*((np.arange(nu)%2)*2-1)
    U,V_=np.meshgrid(u,v,indexing='ij'); ww=(W[:,None]*np.where(np.abs(V_)>.99,tooth[:,None],1.)); h=fold*np.abs(V_)*ww-curl*L*U*U*.6+.05*w*np.sin(U*24)*np.abs(V_); return b.grid((U*L*(1-.12*np.abs(V_)))[...,None]*D+(V_*ww)[...,None]*S+h[...,None]*N,m,uv=np.stack([U,V_],-1).reshape(-1,2))
def straw_plant(b,seed):
    """딸기 한 포기: 세 장씩 붙은 잎, 흰 꽃"""
    r=R_(seed); n=r.randint(9,11)
    for k in range(n):
        a=k*2.4+r.uniform(-.3,.3); t=.25+.75*(k/n); ln=r.uniform(.13,.19)*(1.12-.35*(1-t)); el=1.35-.95*t; d=np.array([math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)]); q=np.linspace(0,1,6)[:,None]; P=q*d*ln+np.array([0,0,-.04*t])*q*q; b.tube(P,.0028,'stemg',6); e=P[-1]; o=np.array([math.cos(a),math.sin(a),.32-.5*t]); L=r.uniform(.075,.10)
        for j,da in enumerate((0,1.25,-1.25)): c,s=math.cos(da),math.sin(da); D=np.array([o[0]*c-o[1]*s,o[0]*s+o[1]*c,o[2]*(1 if j==0 else .6)]); b.L=T4(e); leaflet(b,L*(1 if j==0 else .9),L*.42,D,np.array([-.35*o[0],-.35*o[1],1.]),seed*100+k*3+j); b.L=None
    for k in range(r.randint(1,3)):
        a=r.uniform(0,TAU); q=np.linspace(0,1,6)[:,None]; d=np.array([math.cos(a)*.09,math.sin(a)*.09,.17]); P=q*d; b.tube(P,.002,'stemg',5); n_=Vector((math.cos(a)*.6,math.sin(a)*.6,.8)); b.L=T4(P[-1])@n_.to_track_quat('Z','Y').to_matrix().to_4x4(); b.ball((0,0,.004),.0085,'yolk',7,.7)
        for j in range(5): f=j*TAU/5; u=np.linspace(0,1,5); v=np.linspace(-1,1,5); U,V_=np.meshgrid(u,v,indexing='ij'); W=.0155*np.sin(PI*(.12+.80*u))**.6; X=.006+U*.022; Y=V_*W[:,None]; Z=.004*U+.004*V_**2; b.grid(np.stack([X*math.cos(f)-Y*math.sin(f),X*math.sin(f)+Y*math.cos(f),Z],-1),'flower',uv=np.stack([U,V_],-1).reshape(-1,2))
        b.L=None
def berry(b,p,L,seed):
    """딸기 한 알: 어깨가 넓고 끝이 둥근 원뿔, 꽃받침. UV u 는 꼭지에서 끝"""
    r=np.random.default_rng(seed); n=18; k=13; u=np.linspace(0,1,k); R=L*.43*np.clip(np.sin(PI*np.clip(.16+.84*u,0,1)**.62),0,1)**.62*(1-.22*u); R[0]=L*.12; R[-1]=1e-5; a=np.arange(n)*TAU/n; q=1+.07*np.sin(a*2+r.uniform(0,6))+.03*np.sin(a*5+r.uniform(0,6)); P=np.stack([np.cos(a)[:,None]*q[:,None]*R[None],np.sin(a)[:,None]*q[:,None]*R[None],np.tile(-u*L,(n,1))],-1); t=Matrix.Rotation(r.uniform(-.28,.28),3,'X')@Matrix.Rotation(r.uniform(-.28,.28),3,'Y'); P=P@np.array(t).T+np.asarray(p); b.grid(P,'berry',wu=True,flip=True,uv=np.stack([np.tile(u,n),np.repeat(np.arange(n)/n,k)],1))
    for j in range(7): f=j*TAU/7+r.uniform(-.2,.2); D=np.array([math.cos(f),math.sin(f),-.10+r.uniform(-.2,.35)]); b.L=T4(np.asarray(p)+np.array([0,0,.002])); leaflet(b,L*.42,L*.10,D,np.array([0,0,1.]),seed+j,'calyx',5,3,.2,-.25); b.L=None
def truss(seed,side):
    """꽃대 하나와 열매 셋. 원점은 재배대 가장자리의 뿌리목. side: +1 이면 +y 로 늘어진다"""
    b=NB(); r=np.random.default_rng(seed); n=3
    for i in range(n):
        dx=(i-1)*.052+r.uniform(-.012,.012); L=r.uniform(.052,.070); dz=-(.05+.055*((i*2+seed)%3)+r.uniform(0,.02)); e=np.array([dx,side*(.075+r.uniform(0,.03)),dz]); q=np.linspace(0,1,9)[:,None]; P=np.concatenate([q*e[0],side*(1-(1-q)**2)*abs(e[1]),.03*np.sin(q*PI)*(1-q)+q**2*e[2]],1); b.tube(P,.0021,'stemg',6); berry(b,P[-1],L,seed*10+i)
    return b
def lead_x(t,i,x0,x1):
    """차광막 앞머리의 x. 화면에서 고르게 움직이도록 카메라에서 먼 쪽은 빨리, 가까운 쪽은 천천히"""
    u=g_shade(t,i); return CX+1/((1-u)/(x0-CX)+u/(x1-CX))
def room0(R):
    mats7(); old=names(); r=R_(11); FX_=np.arange(GX0,GX1+.1,GP)
    m=mat('epis_berry','#b3121b',.24,coat=.35); N,p=nt(m); u,v=uvn(N); ri=N.n('ShaderNodeNewGeometry').outputs['Random Per Island']; k,_,_=ocol(N); q=N.math('SUBTRACT',N.math('MULTIPLY',k,1.62),N.math('ADD',N.math('MULTIPLY',ri,.30),N.math('MULTIPLY',N.math('SUBTRACT',1,u),.30))); c=N.ramp(q,[(0.,'#93ad4f'),(.24,'#c9cf88'),(.42,'#efd9b4'),(.62,'#e4502f'),(.86,'#c0141a'),(1.,'#a30d17')]); vo=N.n('ShaderNodeTexVoronoi',Vector=obj(N),Scale=165.); sd=N.math('SUBTRACT',1,rmp(N,vo.outputs[0],.10,.24)); c=N.mix(N.math('MULTIPLY',sd,.75),c,hexc('#e9c86a')); c=N.mix(N.math('MULTIPLY',N.math('SUBTRACT',1,rmp(N,u,.02,.16)),.16),c,hexc('#e8c9a0')); link(N,c,p.inputs['Base Color']); bump(N,p,rmp(N,vo.outputs[0],.05,.35),.5,.003); p.inputs['Subsurface Weight'].default_value=.12; p.inputs['Subsurface Radius'].default_value=(.02,.006,.003)
    leaf('leaf','#26431f','#46662f','#9ab06a'); leaf('calyx','#3f6b28','#5f8f36','#8fb050',side=False); mat('epis_stemg','#7d9a4a',.5); m=mat('epis_flower','#f7f4ea',.6); through(m,hexc('#fbf7ea'),.35); mat('epis_yolk','#e2b52c',.7); mat('epis_film','#f1efe6',.42,coat=.1); mat('epis_coir','#3b2a1c',.95)
    # 바닥: 황토 벽돌을 헤링본으로 깔고, 재배대 아래는 자갈
    W=.105; g=.0024; x0,x1,y0,y1=.62,17.76,.32,11.22; i,j=np.meshgrid(np.arange(int((x1-x0)/W)+1),np.arange(-1,int((y1-y0)/W)+1),indexing='ij'); i,j=i.ravel(),j.ravel(); c_=(i-j)%4; h=c_==0; w=c_==3; C=np.concatenate([np.stack([(i[h]+1)*W,(j[h]+.5)*W],1),np.stack([(i[w]+.5)*W,(j[w]+1)*W],1)])+(x0,y0); H=np.concatenate([np.tile((W-g,W/2-g),(h.sum(),1)),np.tile((W/2-g,W-g),(w.sum(),1))])
    lo=np.maximum(C-H,(x0,y0)); hi=np.minimum(C+H,(x1,y1)); C,H=(lo+hi)/2,(hi-lo)/2; ok=(H>.008).all(1); b=NB()
    bed=[(a-.35,x_-.25) for a,x_ in ROW]
    for a,xa in bed: ok&=~((C[:,0]>xa)&(C[:,0]<17.3)&(C[:,1]>a)&(C[:,1]<a+.70))
    bricks(b,C[ok],H[ok],.020,.046,'brick',ch=.0026); b.box(x0,x1,y0,y1,.019,.040,'sand'); b.box(x0,x1,y1+.002,y1+.030,.02,.050,'mossm')
    for a,xa in bed: b.box(xa,17.3,a,a+.70,.019,.024,'sand'); [b.box(*q,.03,.060,'mossm') for q in((xa-.02,17.3,a-.02,a),(xa-.02,17.3,a+.70,a+.72),(xa-.02,xa,a,a+.70))]
    b.out('gfloor',sharp=20); ST_=[]
    for k in range(3):                                                     # 재배대 아래의 강자갈
        b=NB(); q=np.random.default_rng(k+60)
        for n in range(330): s=q.uniform(.012,.030); cobble(b,(q.uniform(.0,.5),q.uniform(s,.70-s),.026+q.uniform(.0,.014)),(s*q.uniform(1.,1.45),s*.62,s),'gravel',k*1000+n,6)
        ST_.append(b.mesh(f'gravel{k}',True,180))
    for a,xa in bed:
        for n,x in enumerate(np.arange(xa+.02,17.3-.48,.49)): ob(ST_[(n*2+int(a))%3],'gravel',T4((x,a,0)) if n%2 else T4((x+.5,a+.70,0))@RZ(PI))
    # 뼈대: 이끼색을 입힌 가는 강철
    b=NB(); g=NB(); bar=lambda x,yc,s,a,e,w,d,dz=0.:(setattr(b,'L',T4((x,yc,RG))@RX(-s*TH)),b.box(-w,w,min(s*a,s*e),max(s*a,s*e),-d+dz,dz,'moss'),setattr(b,'L',None))
    for k,x in enumerate(FX_):
        for n,y in enumerate(YL):
            if n==0 and x in FX_[2:4]: continue                            # 통로 쪽은 넓게 터 둔다
            b.box(x-.032,x+.032,y-.032,y+.032,.045,EV,'moss'); b.box(x-.055,x+.055,y-.055,y+.055,.045,.062,'moss')
        for yc in GB:
            for s in(-1,1): bar(x,yc,s,0,SL,.026,.085)
            b.rod((x,yc-GH,EV+.05),(x,yc+GH,EV+.05),.013,'moss',10); b.rod((x,yc,EV+.05),(x,yc,RG-.04),.010,'moss',8)
    for x in np.arange(GX0+GP/4,GX1,GP/4):
        for yc in GB:
            for s in(-1,1): bar(x,yc,s,(.50*SL if s<0 and x>XV else .02),SL,.009,.036)
    for y,w in zip(YL,(.05,.09,.05)): b.box(GX0,GX1,y-w,y+w,EV-.015,EV+.055,'moss')
    for yc in GB:
        b.box(GX0,GX1,yc-.030,yc+.030,RG-.075,RG+.012,'moss')
        for s in(-1,1): P=T4((0,yc,RG))@RX(-s*TH)@Vector((0,s*SL*.5,-.030)); b.rod((GX0,P.y,P.z),(GX1,P.y,P.z),.013,'moss',10)
    def pane(P,U_,m='gpane'): g.add(P,[(0,1,2,3)],m,uv=U_)
    for n,yc in enumerate(GB):
        for s in(-1,1):
            o=lambda t:(yc+s*GH*t,RG+(EV-RG)*t+.004)
            for xa,xb,f0 in(((GX0,XV,.01),(XV,GX1,.505)) if s<0 else ((GX0,GX1,.01),)): A,B=o(f0),o(.985); pane([(xa,*A),(xb,*A),(xb,*B),(xa,*B)],[(xa+n*31,f0),(xb+n*31,f0),(xb+n*31,1),(xa+n*31,1)])
    # 뒤쪽 유리 벽과 통로 쪽 유리문, 그 너머의 겹산
    x=GX1; b.box(x-.03,x+.03,YL[2],YL[0],2.18,2.24,'moss'); b.box(x-.03,x+.03,YL[2],YL[0],.045,.16,'moss')
    for yc in GB:
        for y in np.linspace(yc-GH,yc+GH,7)[1:-1]: b.box(x-.018,x+.018,y-.014,y+.014,.1,RG-abs(y-yc)*math.tan(TH)-.03,'moss')
        g.add([(x,yc-GH,.1),(x,yc+GH,.1),(x,yc+GH,EV),(x,yc,RG),(x,yc-GH,EV)],[(0,1,2,3,4)],'gpane',uv=[(yc,.42),(yc+5,.42),(yc+5,.15),(yc+2.5,0),(yc,.15)])
    for xa,xb in zip(FX_[4:],FX_[5:]):
        b.box(xa,xb,YL[0]-.018,YL[0]+.018,2.18,2.22,'moss'); b.box(xa,xb,YL[0]-.02,YL[0]+.02,.045,.14,'moss'); xm=(xa+xb)/2; b.box(xm-.014,xm+.014,YL[0]-.016,YL[0]+.016,.1,EV,'moss'); pane([(xa,YL[0],EV),(xb,YL[0],EV),(xb,YL[0],.1),(xa,YL[0],.1)],[(xa,0),(xb,0),(xb,.8),(xa,.8)])
    b.out('gframe',bevel=.003,sharp=35); g.out('gglass',sharp=20)
    b=NB(); b.box(17.775,17.79,.2,11.29,.02,SKZ+.03,'blk'); b.out('gback',sharp=20)
    sky('c',lambda b,d,m:b.add([(.0,.2,SKZ-d),(17.76,.2,SKZ-d),(17.76,11.29,SKZ-d),(.0,11.29,SKZ-d)],[(0,3,2,1)],m,uv=[(0,0),(17.8,0),(17.8,11.2),(0,11.2)]),hz=-1,zt=0,cl=.55)
    sky('w',lambda b,d,m:b.add([(17.76-d,.2,.0),(17.76-d,11.29,.0),(17.76-d,11.29,SKZ),(17.76-d,.2,SKZ)],[(0,1,2,3)],m,uv=[(11,0),(0,0),(0,SKZ),(11,SKZ)]),hz=1.6,zt=5.2)
    # 재배대: 지붕에서 가는 줄로 내려 건 흰 홈통
    b=NB()
    for yc,a0 in ROW:
        P=[(-.13,.0),(-.15,.0),(-.13,-.13),(-.06,-.17),(.06,-.17),(.13,-.13),(.15,.0),(.13,.0),(.115,-.11),(-.115,-.11)]; a1=RX1; Q=np.array([[(x,yc+p,BZ+z) for p,z in P] for x in(a0,a1)]); b.grid(Q,'film',wv=True); K_=np.array([(-.153,.005),(-.153,-.132),(-.063,-.174),(.063,-.174),(.153,-.132),(.153,.005)]); [(b.grid(np.array([[(x_+e,yc+p,BZ+z) for p,z in K_] for e in(-.006,.004)]),'film',wv=True),b.add([(x_-.006,yc+p,BZ+z) for p,z in K_],[tuple(range(6))],'film'),b.add([(x_+.004,yc+p,BZ+z) for p,z in K_],[tuple(range(6))[::-1]],'film')) for x_ in(a0,a1)]; b.box(a0+.02,a1-.02,yc-.118,yc+.118,BZ-.09,BZ-.018,'coir'); b.rod((a0-.02,yc,BZ+.008),(a1,yc,BZ+.008),.008,'blk',8)
        for x in FX_:
            if x<a0: continue
            b.box(x-.016,x+.016,yc-.158,yc+.158,BZ-.182,BZ-.170,'alu7')
            for s in(-1,1): b.rod((x,yc+s*.155,BZ-.176),(x,yc+s*.155,EV+.045),.0028,'blk',6)
    b.out('bench')
    PL=[]
    for k in range(5): b=NB(); straw_plant(b,k+3); PL.append(b.mesh(f'plant{k}',True,180))
    for yc,a0 in ROW:
        for j,x in enumerate(np.arange(a0+.12,RX1-.08,.17)): ob(PL[r.randrange(5)],'pl',T4((x+r.uniform(-.02,.02),yc+(.066 if j%2 else -.066),BZ-.015))@RZ(r.uniform(0,TAU))@Matrix.Scale(r.uniform(1.30,1.62),4))
    # 열매: 앞줄은 송이마다, 먼 줄은 묶음으로
    TR={(s,k):truss(20+s*7+k,s) for k in range(6) for s in(1,-1)}; T1=[TR[1,k].mesh(f'truss{k}',True,60) for k in range(6)]
    def grow(o,i,j):
        def f(t): z,c=g_fruit(t,i,j); paint(o,c); return Matrix.Scale(z,4)
        anim(o,f); paint(o,1)
    for x in np.arange(ROW[0][1]+.10,RX1-.1,.135): grow(ob(T1[r.randrange(6)],'truss',T4((x+r.uniform(-.02,.02),ROW[0][0]+.125,BZ+.012))@Matrix.Scale(r.uniform(1.22,1.50),4)),0,r.uniform(-.28,.28)+.10*(x-GX0)/16)
    for n,y in enumerate((-.085,.01,.10)): grow(ob(T1[(n*2+1)%6],'trussf',T4((ROW[0][1]-.012,ROW[0][0]+y,BZ+.014))@RZ(PI/2+(.35-.35*n))@Matrix.Scale(1.18+.05*n,4)),0,-.1+.1*n)      # 재배대 앞머리로 늘어진 송이
    def seg(s,L,k):
        b=NB(); q=R_(k)
        for d in np.arange(.07,L,.14): join(b,TR[s,q.randrange(6)],T4((d+q.uniform(-.02,.02),0,0))@Matrix.Scale(q.uniform(1.2,1.45),4))
        return b.mesh(f'seg{s}{k}{L}',True,60)
    for n,(s,L) in enumerate(((-1,1.0),(1,.6),(-1,1.2),(1,1.0),(1,1.2))):
        yc,a0=ROW[(0,1,1,2,3)[n]]; S_=[seg(s,L,k+n*10) for k in range(3)]
        for x in np.arange(a0+.05,RX1-L*.7,L):
            o=ob(S_[r.randrange(3)],'seg',T4((x,yc+s*.125,BZ+.012))); i=int(n>2); j=r.uniform(-.2,.2)
            def f(t,o=o,i=i,j=j): z,c=g_fruit(t,i,j); paint(o,c); return SC(1,z,z)
            anim(o,f); paint(o,1)
    # 천창: 용마루에 매달린 긴 창. 두 지붕의 해 드는 쪽
    VL=SL*.49
    for i,yc in enumerate(GB):
        hg=T4((0,yc-.02,RG+.016)); b=NB(); g=NB(); b.rod((XV+.02,0,0),(GX1,0,0),.013,'moss',8); b.box(XV+.02,GX1,-VL-.016,-VL+.016,-.020,.014,'moss'); [b.box(x-.009,x+.009,-VL,0,-.030,.004,'moss') for x in np.arange(XV+.03,GX1,GP/4)]; g.add([(XV+.02,-.01,0),(GX1,-.01,0),(GX1,-VL,0),(XV+.02,-VL,0)],[(0,1,2,3)],'gpane',uv=[(XV+i*31,.0),(GX1+i*31,.0),(GX1+i*31,.6),(XV+i*31,.6)])
        f=lambda t,i=i:RX(TH-math.radians(31)*g_vent(t,i))
        for o in(b.out(f'vent{i}',hg),g.out(f'ventg{i}',hg,sharp=20)): anim(o,f)
    # 차광막: 비탈 안쪽에 걸린 잔주름 광목이 접히면서 뒤로 물러난다
    ap=math.radians(24); s0,s1=.12,SL-.16; XL,XR=XV+.04,GX1-.06; PW=(XR-XL)/NP/math.cos(ap); hw=(s1-s0)/2; k=np.arange(NP+1); X=np.repeat(-k*PW*math.cos(ap),2)[1:-1]; Zg=np.repeat(np.where(k%2,1.,-1.)*PW/2*math.sin(ap),2)[1:-1]; Y=np.linspace(-hw,hw,9); b=NB()
    for q in range(NP): b.grid(np.stack(np.broadcast_arrays(X[2*q:2*q+2,None],Y[None],Zg[2*q:2*q+2,None]),-1),'sheer')
    pm=b.mesh('pleat',False); XP=XR-NP*PW*math.cos(math.radians(86.5)); cs=lambda t,i:(XR-lead_x(t,i,XL,XP))/(NP*PW)
    for i,yc in enumerate(GB):
        B_=T4((XR,yc,RG))@RX(TH)@T4((0,-(s0+hw),-SD-.03)); o=ob(pm,f'pleat{i}',B_); o.visible_glossy=False; anim(o,lambda t,i=i:SC(cs(t,i)/math.cos(ap),1,math.sqrt(1-cs(t,i)**2)/math.sin(ap)))
        b=NB(); b.box(-.014,.014,-hw-.03,hw+.03,-.013,.013,'moss'); o=b.out(f'lead{i}',B_); anim(o,lambda t,i=i:T4((-NP*PW*cs(t,i)-.012,0,0))); b=NB(); [b.rod((XV,-q,-SD-.03),(GX1,-q,-SD-.03),.0028,'steel',5) for q in(s0+.03,s1-.03)]; b.out(f'wire{i}',T4((0,yc,RG))@RX(TH))
    # 빛: 비스듬히 드는 해, 줄마다 긴 재배등
    O=fresh(old); g=NB(); b=NB(); z=2.70
    for yc,a0 in ROW:
        for a,c in zip(FX_,FX_[1:]):
            if a<4.5: continue
            g.box(a+.12,c-.12,yc-.014,yc+.014,z-.012,z-.004,'lamp'); b.box(a+.10,c-.10,yc-.022,yc+.022,z-.004,z+.030,'alu7'); [b.rod((q,yc,z+.03),(q,yc,EV+.05),.0022,'blk',5) for q in(a+.3,c-.3)]
        wash(((a0+RX1)/2,yc,z-.03),RX1-a0,.10,250,(0,0,-1),(1,.955,.87))
    g.out('glamp',glow=True); b.out('glampb',sharp=20); fl=[o for o in O if o.name.startswith(('epis_gfloor','epis_gravel'))]; cl=[o for o in O if o.name.startswith(('epis_pleat','epis_lead','epis_vent','epis_truss','epis_seg'))]; to=(.757,-.311,.574); sunlight('sun0',(9.,5.,4.),to,O,recv=[o for o in O if o not in fl]); sunlight('sun0f',(9.,5.,4.),to,[o for o in O if o not in cl],.78,recv=fl)
    key((2.2,11.0,2.9),1.6,.7,70,(.65,-.45,-.45),NE,False,.45)
# ================= 1. 청년농지원처: 언덕을 갈라 보인 땅속 =================
HC=(22.4,20.3); HR=12.; HB0=.10; HS0,HS1=-3.4,8.32; YE=11.10            # 굽은 단면의 중심과 반지름, 아래 높이, 오른쪽·왼쪽 끝(호를 따라 잰 m), 통로와 만나는 y
NFL=22; FO=[0]*64                                                       # 자라는 꽃의 수(영농정착 우수사례집의 청년농업인 22명), 차례
def bend(V):
    """(호를 따라 s, 보는 쪽 +y, z) → 방 자리"""
    V=np.asarray(V,float); a=V[:,0]/HR; r=HR-V[:,1]; return np.stack([HC[0]+r*np.sin(a),HC[1]-r*np.cos(a),V[:,2]],1)
def bf(s,y=0.,z=0.): a=s/HR; return T4((HC[0]+(HR-y)*math.sin(a),HC[1]-(HR-y)*math.cos(a),z))@RZ(a)
def bent(b): b.V=[bend(v) for v in b.V]; return b
def htop(s): return 1.30+.60*nstep(s,-2.6,7.4)                           # 언덕의 윗선: 왼쪽으로 갈수록 높다
def hrise(y): return .62*nstep(-np.asarray(y,float),.15,3.0)
def soil_grid(nx=1900,nz=330,Hz=2.0):
    """흙 단면의 굴곡(앞으로 나온 정도, m). 덩어리진 흙알, 굵은 켜, 켜마다 다른 단단함"""
    r=np.random.default_rng(21); L=HS1-HS0
    def ns(k,kz=None):
        a,b=max(2,int(L*k)),max(2,int(Hz*(kz or k))); g=r.random((a+2,b+2)); x=np.linspace(0,a,nx); z=np.linspace(0,b,nz); i=x.astype(int); j=z.astype(int); f=x-i; h=z-j; f=(f*f*(3-2*f))[:,None]; h=(h*h*(3-2*h))[None]; i0,j0=i[:,None],j[None]; return (g[i0,j0]*(1-f)+g[i0+1,j0]*f)*(1-h)+(g[i0,j0+1]*(1-f)+g[i0+1,j0+1]*f)*h
    return .085*(ns(.9)-.5)+.045*(ns(2.4)-.5)+.026*(ns(7)-.5)+.022*np.abs(ns(15)-.5)*2+.016*np.abs(ns(34)-.5)*2+.009*ns(76)+.030*(ns(.8,9)-.5)
def fl_times(i):
    """꽃 i 의 차례(초): 뿌리 시작. 왼쪽에서 오른쪽으로, 조금씩 어긋나게"""
    return 3.9+.092*FO[i]
def f_root(t,i):
    x=I.lt(t,12); a=fl_times(i); return 1-cub((x-2.3-.02*FO[i])/1.2) if x<3.75 else cub((x-a)/2.7)
def f_stem(t,i):
    x=I.lt(t,12); a=fl_times(i)+1.75; return 1-cub((x-1.0-.022*FO[i])/1.9) if x<3.75 else cub((x-a)/2.5)
def f_open(t,i):
    x=I.lt(t,12); a=fl_times(i)+3.35; return 1-cub((x-.9-.022*FO[i])/1.1) if x<3.75 else cub((x-a)/1.5)
def tulip(b,m,h=.150,R=.056,seed=0):
    """튤립: 꽃잎 여섯 장이 겹친 잔"""
    r=np.random.default_rng(seed); u=np.linspace(0,1,13); v=np.linspace(-1,1,9); U,V_=np.meshgrid(u,v,indexing='ij')
    for k in range(6):
        inn=k%2; a0=k*PI/3+r.uniform(-.05,.05); hh=h*(1. if not inn else .97)*r.uniform(.96,1.04); rad=R*(1.-.06*inn)*np.sin(np.clip(.10+u*1.12,0,None)*PI*.5)**.8*(1-.20*np.clip(u-.45,0,1)**1.3*2)*(1+.10*(1-inn)*np.clip(u-.8,0,1)*5*.5); rad[0]=.008; wd=(np.sin(PI*np.clip(.17+u*.81,0,1)**1.15)**.62)*.80; wd[-1]=.05
        A=a0+V_*wd[:,None]*(1.02-.10*inn); lift=.004*np.abs(V_)**2*(1-U); rr=rad[:,None]*(1+.05*V_**2*(U>.3)-.03*np.cos(V_*PI)*U)+.002*np.sin(U*9+V_*4+k); Z=hh*(U**.92)[...]-.012*np.abs(V_)**2.2*U+lift; b.grid(np.stack([rr*np.cos(A),rr*np.sin(A),Z],-1),m,uv=np.stack([U,V_],-1).reshape(-1,2))
    b.ball((0,0,.002),.0095,'stemf',8,.6)
def daffodil(b,seed=0):
    """수선화: 화피 여섯 장과 가운데 나팔. +z 가 꽃이 보는 쪽"""
    r=np.random.default_rng(seed); u=np.linspace(0,1,10); v=np.linspace(-1,1,7); U,V_=np.meshgrid(u,v,indexing='ij')
    for k in range(6):
        a=k*PI/3+(.0 if k%2 else .03); L=.074*r.uniform(.95,1.05); W=.031*np.sin(PI*np.clip(.10+.88*u,0,1)**.92)**.7; W[-1]=.001; X=.012+U*L; Y=V_*W[:,None]; Z=.004*(k%2)-.012*np.sin(U*PI*.9+.3)+.006*V_**2+.006*np.sin(U*6+k)*np.abs(V_); b.grid(np.stack([X*math.cos(a)-Y*math.sin(a),X*math.sin(a)+Y*math.cos(a),Z],-1),'dtep',uv=np.stack([U,V_],-1).reshape(-1,2))
    n=48; q=np.linspace(0,1,9); a=np.arange(n)*TAU/n; rr=.016+.011*q+.009*np.clip(q-.72,0,1)*3.2; P=np.stack([np.stack([(rr[j]*(1+.07*np.sin(a*12)*max(0,q[j]-.6)*2.5))*np.cos(a),(rr[j]*(1+.07*np.sin(a*12)*max(0,q[j]-.6)*2.5))*np.sin(a),np.full(n,.052*q[j])],-1) for j in range(9)],1); b.grid(P,'dcor',wu=True,uv=np.stack([np.tile(q,n),np.repeat(np.sin(a*12),9)],1)); [b.tube(np.array([[.004*math.cos(k*TAU/6),.004*math.sin(k*TAU/6),0],[.006*math.cos(k*TAU/6),.006*math.sin(k*TAU/6),.036]]),.0018,'yolk2',6) for k in range(6)]
    b.lathe((0,0,-.034),[(.0045,0),(.009,.010),(.010,.022),(.013,.034)],'stemf',14)
def blade(b,base,yaw,L,w,lean,m,seed,nu=14,cup=.35,tw=.5):
    """긴 잎: 밑에서 감싸고 위에서 휘어 넘어간다"""
    r=np.random.default_rng(seed); u=np.linspace(0,1,nu); v=np.linspace(-1,1,7); W=w*np.clip(np.sin(PI*np.clip(.20+.80*u,0,1)**1.05),0,1)**.8; W[-1]=.0008; ph=lean*u**1.7; x=np.cumsum(np.sin(ph))*L/nu; z=np.cumsum(np.cos(ph))*L/nu; x-=x[0]; z-=z[0]; d=np.array([math.cos(yaw),math.sin(yaw),0]); s=np.array([-math.sin(yaw),math.cos(yaw),0]); U,V_=np.meshgrid(u,v,indexing='ij'); q=tw*(u-.3)+.10*np.sin(u*7+seed); S=s[None]*np.cos(q)[:,None]+d[None]*np.sin(q)[:,None]; N=np.stack([-np.cos(ph)*d[0],-np.cos(ph)*d[1],np.sin(ph)],1)
    P=np.asarray(base)+(x[:,None]*d+z[:,None]*np.array([0,0,1.]))[:,None]+(V_*W[:,None])[...,None]*S[:,None]-(cup*V_**2*W[:,None])[...,None]*N[:,None]+(.004*np.sin(U*16+V_*2+seed)*np.abs(V_))[...,None]*N[:,None]; b.grid(P,m,uv=np.stack([U,V_],-1).reshape(-1,2))
def turf(seed,n,rad,h0,h1,front=0.,w=.0038):
    """풀 한 무더기. front: 앞(+y)으로 눕는 정도"""
    r=np.random.default_rng(seed); K=5; u=np.linspace(0,1,K); a=r.uniform(0,TAU,n); q=rad*np.sqrt(r.random(n)); bx,by=q*np.cos(a),q*np.sin(a); y=r.uniform(0,TAU,n); L=r.uniform(h0,h1,n); le=r.uniform(.15,.75,n); dx,dy=np.cos(y),np.sin(y)+front; k=np.hypot(dx,dy)+1e-6; dx,dy=dx/k,dy/k; x=L[:,None]*le[:,None]*u[None]**2*.8; z=L[:,None]*(u[None]-.30*le[:,None]*u[None]**2); W=w*(1-u[None]**1.6)*r.uniform(.7,1.4,n)[:,None]+.0002; C=np.stack([bx[:,None]+dx[:,None]*x,by[:,None]+dy[:,None]*x,z],-1); S=np.stack([-dy,dx,0*dx],-1)[:,None]*W[...,None]; V=np.stack([C-S,C+S],2).reshape(-1,3); i,j=np.meshgrid(np.arange(n),np.arange(K-1),indexing='ij'); o=(i*K+j).ravel()*2
    b=NB(); b.add(V,np.stack([o,o+1,o+3,o+2],1),'grass',uv=np.stack([np.repeat(np.tile(u,n),2),np.tile([-1.,1.],n*K)],1)); return b
def daisy(b,p,n_,s,seed):
    """흰 들꽃 한 송이"""
    r=np.random.default_rng(seed); b.L=T4(p)@Vector(n_).to_track_quat('Z','Y').to_matrix().to_4x4()@RZ(r.uniform(0,TAU))@Matrix.Scale(s,4); k=13; u=np.array([0,.35,.75,1.]); W=np.array([.0022,.0046,.0050,.0022])
    for j in range(k): a=j*TAU/k; X=.005+u*.020; Z=.003*np.sin(u*PI)-.004*u*u+r.uniform(-.0015,.0015); c,q=math.cos(a),math.sin(a); P=np.stack([np.stack([X*c-e*W*q,X*q+e*W*c,Z],-1) for e in(-1,1)],1); b.grid(P,'dais',uv=np.stack(np.meshgrid(u,[-1.,1.],indexing='ij'),-1).reshape(-1,2))
    b.ball((0,0,.001),.0068,'yolk2',6,.55); b.L=None
def wild(seed,n=7):
    """들꽃 한 무더기"""
    b=NB(); r=np.random.default_rng(seed)
    for k in range(n): a=r.uniform(0,TAU); q=.17*math.sqrt(r.random()); h=r.uniform(.22,.40); lx,ly=r.uniform(-.06,.06,2); u=np.linspace(0,1,6); P=np.stack([q*math.cos(a)+lx*u**2,q*math.sin(a)+ly*u**2,h*u],1); b.tube(P,.0017,'grass',4,False,uv=(u,.5)); daisy(b,P[-1],(lx*4+r.uniform(-.3,.3),ly*4+.75,.9),r.uniform(1.15,1.6),seed*50+k)
    return b
def cobble(b,c,s,m,seed,n=11):
    """물에 닳은 돌"""
    w=np.random.default_rng(seed); a=np.linspace(-PI/2,PI/2,n); th=np.arange(2*n)*TAU/(2*n); X=np.stack([np.cos(th)[:,None]*np.cos(a)[None],np.sin(th)[:,None]*np.cos(a)[None],np.tile(np.sin(a),(2*n,1))],-1); k=1.
    for _ in range(5): d=w.normal(size=3); d/=np.linalg.norm(d); k=k+w.uniform(-.10,.10)*np.sin((X@d)*w.uniform(1.4,3.4)+w.uniform(0,6))
    X=X*np.asarray(k)[...,None]*np.asarray(s); b.grid(X@np.array(Matrix.Rotation(w.uniform(0,6),3,'Y')@Matrix.Rotation(w.uniform(-.4,.4),3,'X')).T+np.asarray(c),m,wu=True)
def room1(R):
    mats7(); r=R_(5); backdrop(R,1,'oliveb'); old=names(); E1=R.PX[1]-.25; X0=R.PX[0]+.21
    # 재질: 켜가 보이는 흙(위는 검은 겉흙, 가운데는 황토, 아래는 붉은 진흙과 자갈)
    m=mat('epis_soil','#2c1c11',.95); N,p=nt(m); o=obj(N); u,v=uvn(N); g=N.noise(o,46,6,.72); g2=N.noise(o,170,3,.7); big=N.noise(N.n('ShaderNodeCombineXYZ',i0=N.math('MULTIPLY',u,.8),i1=N.math('MULTIPLY',v,1.6)).outputs[0],1.,5,.6); w=N.math('ADD',v,N.math('MULTIPLY',N.math('SUBTRACT',big,.5),.24)); w=N.math('ADD',w,N.math('MULTIPLY',N.math('SUBTRACT',g,.5),.07))
    c=N.ramp(w,[(0.,'#57514a'),(.10,'#665a4b'),(.14,'#6b4a33'),(.29,'#7d573c'),(.34,'#9c7a4a'),(.53,'#8d6b42'),(.58,'#5f452d'),(.70,'#3b2a1d'),(.86,'#241911'),(1.,'#18110b')]); la=N.noise(N.n('ShaderNodeCombineXYZ',i0=N.math('MULTIPLY',u,.35),i1=N.math('MULTIPLY',w,34.)).outputs[0],1.,3,.6); c=N.n('ShaderNodeHueSaturation',Value=N.math('ADD',N.math('MULTIPLY_ADD',la,.85,.30),N.math('MULTIPLY',g,.62)),Color=c).outputs[0]
    c=N.mix(N.ramp(g,[(.32,.70),(.47,0.)]),c,hexc('#1a100a')); c=N.mix(N.ramp(g2,[(.62,0.),(.76,.40)]),c,hexc('#c9a273')); link(N,c,p.inputs['Base Color']); bump(N,p,N.math('ADD',N.math('ADD',g,N.math('MULTIPLY',g2,.45)),N.math('MULTIPLY',la,.5)),1.,.009); link(N,N.math('MULTIPLY_ADD',big,.35,.64),p.inputs['Roughness'])
    m=mat('epis_loam','#22170e',.95); N,p=nt(m); g=N.noise(obj(N),60,5,.7); link(N,N.ramp(g,[(.3,'#120b06'),(.55,'#2a1c11'),(.8,'#4a3521')]),p.inputs['Base Color']); bump(N,p,g,.9,.006)
    m=mat('epis_stone','#8d8172',.62); N,p=nt(m); q=N.n('ShaderNodeNewGeometry').outputs['Random Per Island']; c=N.ramp(q,[(0,'#6b6156'),(.25,'#8f8370'),(.5,'#a89c86'),(.75,'#5b534b'),(1,'#b7a892')]); o=obj(N); c=N.mix(N.ramp(N.noise(o,34,5,.65),[(.38,.55),(.62,0.)]),c,hexc('#4a3a2b')); c=N.mix(N.ramp(N.noise(o,190,2),[(.60,0.),(.75,.35)]),c,hexc('#dcd2bf')); link(N,c,p.inputs['Base Color']); bump(N,p,N.noise(o,60,5,.65),.35,.004)
    m=mat('epis_root','#efe6cf',.5); N,p=nt(m); u,v=uvn(N); a,s,_=ocol(N); c=N.mix(rmp(N,u,.0,.9),hexc('#d8c7a0'),hexc('#f6f0df')); c=N.mix(rmp(N,v,.4,.6),c,hexc('#cfd8a0')); link(N,c,p.inputs['Base Color']); lim=N.math('ADD',N.math('MULTIPLY',a,N.math('SUBTRACT',1,N.math('GREATER_THAN',v,.5))),N.math('MULTIPLY',s,N.math('GREATER_THAN',v,.5))); vis=N.math('LESS_THAN',u,N.math('MULTIPLY_ADD',lim,1.02,-.005)); link(N,N.n('ShaderNodeMixShader',i0=vis,i1=N.n('ShaderNodeBsdfTransparent').outputs[0],i2=p.outputs[0]).outputs[0],outm(m).inputs[0])
    m=mat('epis_root0','#ece2c6',.5); N,p=nt(m); u,v=uvn(N); link(N,N.mix(rmp(N,v,.4,.6),N.mix(rmp(N,u,.0,.9),hexc('#d8c7a0'),hexc('#f6f0df')),hexc('#cfd8a0')),p.inputs['Base Color'])
    for n_,c1,c2,c3 in(('tunic','#5b3a28','#3a2317','#7d5840'),('tunic2','#8c7452','#604a31','#b09a74')):
        m=mat('epis_'+n_,c1,.48,coat=.06); N,p=nt(m); u,v=uvn(N); s=N.noise(N.n('ShaderNodeCombineXYZ',i0=N.math('MULTIPLY',v,34),i1=N.math('MULTIPLY',u,1.6)).outputs[0],1.,5,.6); c=N.ramp(s,[(.3,c2),(.5,c1),(.72,c3)]); c=N.mix(rmp(N,u,.80,.98),c,hexc('#d9cf9d')); link(N,c,p.inputs['Base Color']); bump(N,p,s,.35,.003)
    petal('tred','#a87a48','#6d1029','#98253f',.32,.30,'#3d0713'); petal('twht','#e4e2a6','#f3ecd9','#fbf7ec',.42,.46,'#dfe2b6'); petal('tros','#efd9a0','#e98a5e','#f5b48c',.40,.42,'#cc5f3c'); petal('dtep','#dcc65a','#ecd772','#f3e6a0',.5,.42); petal('dcor','#d58f1c','#e09a20','#d97a18',.45,.36); mat('epis_yolk2','#e8b52a',.7)
    leaf('tleaf','#3f5646','#5a7460','#87a086',.46,.16,3.,False); leaf('dleaf','#34523a','#4c6c49','#6f8d64',.46,.16,3.,False); leaf('grass','#35481f','#7f8447','#98a05e',.55,.24,3.,False); m=mat('epis_dais','#f6f2e6',.6); through(m,hexc('#fbf6e6'),.4); m=mat('epis_stemf','#7fa05c',.45); p=nt(m)[1]; p.inputs['Subsurface Weight'].default_value=.08; p.inputs['Subsurface Radius'].default_value=(.01,.015,.004)
    FELT=[('#e6d9bd',1.5),('#ddc79a',1.4),('#cfae76',1.3),('#b98f55',1.2),('#8f8a52',1.15),('#6d7746',1.1),('#4f613b',1.05)]
    for k,(t,e) in enumerate(FELT): pbr(f'epis_felt{k}','rough_linen',.6,tint=t,rough=1.1,bump=.9,sat=.25,val=e)
    # 흙 단면
    D=soil_grid(); nx,nza=D.shape; X=np.linspace(HS0,HS1,nx); nz=250; T_=htop(X); v=np.linspace(0,1,nz)
    fz=(HB0+v[None]*(T_[:,None]-HB0))/2.0*(nza-1); j=np.minimum(fz.astype(int),nza-2); f=fz-j; ii=np.arange(nx)[:,None]; Y=-.075+D[ii,j]*(1-f)+D[ii,j+1]*f; Y[:,-8:]-=np.linspace(0,.06,8)[None]**1.; Z=HB0+v[None]*(T_[:,None]-HB0)
    b=NB(); b.grid(np.stack([np.repeat(X[:,None],nz,1),Y,Z],-1),'soil',uv=np.stack([np.repeat(X,nz),np.tile(v,nx)],1)); bent(b).out('soil',sharp=180)
    def face(x,z): i=int(np.clip((x-HS0)/(HS1-HS0)*(nx-1),0,nx-1)); j=int(np.clip(z/2.0*(nza-1),0,nza-1)); return float(D[max(0,i-3):i+4,max(0,j-3):j+4].max())-.075
    HA,HZ=-1.42,4.45; ST=[-2.34,-1.86]+list(np.arange(HZ+.40,HS1-.15,.42))      # 자라는 꽃이 서는 구간, 먼저 자리 잡은 이웃
    # 언덕 위의 땅과 풀, 들꽃
    q=np.random.default_rng(9); sx=np.linspace(HS0,11.4,220); yy=np.linspace(0,1,44); lim=lambda s:np.maximum(HR,(HC[1]-YE+.02)/np.cos(s/HR)); b=NB(); ya=HR-lim(sx); ya=np.where(ya>-.001,np.interp(sx,X,Y[:,-1]),ya); YY=ya[:,None]*(1-yy)[None]-3.12*yy[None]; ok=ya>-3.05; ZZ=htop(sx)[:,None]+hrise(YY)+.022*q.random(YY.shape)*np.clip(yy*12,0,1)[None]; b.grid(np.stack([np.repeat(sx[:,None],44,1),YY,ZZ],-1)[ok],'loam',flip=True); bent(b).out('field',sharp=180)
    def spot_ok(s,y): P=bend([(s,y,0)])[0]; return P[1]<YE-.10 and P[0]>X0+.1
    GR=[turf(k,190,.17,.09,.21) for k in range(4)]; GF=[turf(k+9,120,.10,.06,.14,.9) for k in range(3)]; WD=[wild(k+3) for k in range(5)]; lawn=NB(); wl=NB()
    for k in range(1150):
        s=q.uniform(HS0+.1,11.2); y=-.12-2.9*q.random()**1.5
        if spot_ok(s,y): join(lawn,GR[k%4],bf(s,y,float(htop(s)+hrise(y))-.004)@RZ(q.uniform(0,TAU))@Matrix.Scale(q.uniform(.8,1.25),4))
    for s in np.arange(HS0+.05,HS1-.02,.075): y=face(s,float(htop(s))-.03)-.075; join(lawn,GF[q.integers(3)],bf(s,y,float(htop(s))-.012)@RZ(q.uniform(-.5,.5))@Matrix.Scale(q.uniform(.8,1.2),4))
    for k in range(230):
        s=q.uniform(HS0+.1,11.2); y=-.75-2.2*q.random()
        if spot_ok(s,y): join(wl,WD[k%5],bf(s,y,float(htop(s)+hrise(y))-.004)@RZ(q.uniform(-.6,.6))@Matrix.Scale(q.uniform(.9,1.25),4))
    lawn.out('lawn',sharp=180); wl.out('wild',sharp=180)
    # 돌: 아래로 갈수록 굵다. 알뿌리 자리는 비운다
    BX=[HA+(HZ-HA)*(i+.5)/NFL for i in range(NFL)]+ST
    b=NB(); q=np.random.default_rng(4)
    for k in range(330):
        x=q.uniform(HS0+.05,HS1-.06); h=float(htop(x))-HB0; vv=q.random()**2.1*.80; z=HB0+.03+vv*h; cl=min(abs(x-e) for e in BX)<.17 and z>htop(x)-.55; s=(q.uniform(.030,.085) if vv<.14 else q.uniform(.014,.040) if vv<.36 else q.uniform(.006,.018)); cl or cobble(b,(x,face(x,z)-s*.42,max(z,HB0+s*.6)),(s*q.uniform(1.0,1.5),s*.85,s*q.uniform(.6,.9)),'stone',k,13 if s>.03 else 7)
    for k in range(700): x=q.uniform(HS0+.03,HS1-.03); z=HB0+.02+(float(htop(x))-HB0-.05)*q.random(); s=q.uniform(.004,.013); cobble(b,(x,face(x,z)-s*.1,z),(s,s,s*.8),'soil' if q.random()<.0 else 'loam' if z>htop(x)-.45 else 'stone',900+k,5)
    bent(b).out('pebble',sharp=180)
    # 알뿌리, 뿌리, 싹, 꽃. 가운데 스물둘은 자라고, 양옆은 먼저 뿌리내린 이웃
    kinds=[0,1,2,0,1,2,1,0,2,0,1,2,0,1,2,0,1,2,1,0,2,1]; cols=['tred','twht','tros']; order=sorted(range(NFL),key=lambda i:-i+q.uniform(-2.6,2.6))
    for k,i in enumerate(order): FO[i]=k
    TB=[NB() for _ in range(6)]; [tulip(TB[k],cols[k//2],seed=k) for k in range(6)]; TB=[b.mesh(f'tulip{k}',True,180) for k,b in enumerate(TB)]; DB=[NB() for _ in range(2)]; [daffodil(b,k) for k,b in enumerate(DB)]; DB=[b.mesh(f'daf{k}',True,60) for k,b in enumerate(DB)]
    for i in range(NFL+len(ST)):
        mv=i<NFL; kd=kinds[i%22]; daf=kd==1; x=HA+(HZ-HA)*(i+.5)/NFL+q.uniform(-.03,.03) if mv else ST[i-NFL]; tp=float(htop(x)); go=(lambda o,f:anim(o,f)) if mv else (lambda o,f:setattr(o,'matrix_world',o.matrix_world@f(I.T0)))
        zb=tp-q.uniform(.34,.42); s=q.uniform(1.42,1.62)*(1. if not daf else .95); yb=max(face(x+e,zb+h) for e in(-.075,-.04,0,.04,.075) for h in(.0,.05,.10,.15,.20))-.030; b=NB(); L=T4((x,yb,zb))@RZ(q.uniform(0,6))@RX(q.uniform(-.10,.10))@RY(q.uniform(-.10,.10))@Matrix.Scale(s,4)
        prof=[(.012,-.004),(.026,.0),(.046,.018),(.056,.044),(.054,.070),(.042,.096),(.024,.120),(.011,.140),(.006,.150)]; prof=[(a*(.92 if daf else 1),z*(1.08 if daf else 1)) for a,z in prof]; b.L=L; b.lathe((0,0,0),prof,'tunic2' if daf else 'tunic',32,True); b.L=None; bent(b).out(f'bulb{i}',sharp=180)
        # 뿌리: 밑동 둘레에서 나와 아래로 퍼진다. 흙 단면 위에 반쯤 묻힌 채 이어진다
        b=NB(); n=q.integers(17,22); lo=HB0+.10
        for k in range(n):
            a=(k+.5)/n*2-1+q.uniform(-.10,.10); ln=(q.uniform(.62,1.02) if k%3 else q.uniform(.30,.58))*(1-.34*abs(a)); ln=min(ln,(zb-lo)/max(.55,math.cos(a*.7))); m_=34; u=np.linspace(0,1,m_); ph=a*(1.32-.98*u)+.20*np.sin(u*q.uniform(6,11)+q.uniform(0,6))*u+.13*np.sin(u*q.uniform(18,34)+q.uniform(0,6))*u**.5; px=x+a*.026*s+np.cumsum(np.sin(ph))*ln/m_; pz=zb+.004-np.cumsum(np.cos(ph))*ln/m_; px=np.clip(px,HS0+.02,HS1-.02); pz=np.maximum(pz,lo-.02); py=np.array([face(X_,Z_) for X_,Z_ in zip(px,pz)]); py=np.convolve(np.pad(py,2,'edge'),np.ones(5)/5,'valid')+.005; py[:3]=np.minimum(py[:3],yb+.04)*.5+py[:3]*.5; rt='root' if mv else 'root0'; rad=(.0035*(1-u)**.75+.0010)*q.uniform(.75,1.25); b.tube(np.stack([px,py,pz],1),rad,rt,6,uv=(u*ln/1.03,0.))
            if ln>.34:                                         # 곁뿌리
                for e in(q.integers(5,9),q.integers(9,13),q.integers(13,17),q.integers(17,21),q.integers(21,25),q.integers(25,30)): lt_=q.uniform(.06,.19); w=np.linspace(0,1,9); dx=(1 if q.random()<.5 else -1); qx=np.clip(px[e]+dx*lt_*w*.85,HS0+.02,HS1-.02); qz=np.maximum(pz[e]-lt_*.8*w**1.3,lo-.02); b.tube(np.stack([qx,np.array([face(A_,B_) for A_,B_ in zip(qx,qz)])+.003,qz],1),.0015*(1-w)+.0005,rt,4,uv=(u[e]*ln/1.03+w*lt_/1.03,0.))
        y0=-(.17+.20*((i*7)%11)/10); zt=zb+.146*s; zg=tp+float(hrise(y0)); w=np.linspace(0,1,8); b.tube(np.stack([np.full(8,x),np.linspace(yb,y0,8),np.linspace(zt-.02,zg-.012,8)],1),np.linspace(.013,.015,8),'root' if mv else 'root0',10,uv=(w,1.)); o=bent(b).out(f'root{i}',sharp=180); G0=bf(x,y0,zg-.012)
        if mv:
            def fr(t,o=o,i=i): paint(o,f_root(t,i),min(1,f_stem(t,i)*6)); return I4
            anim(o,fr)
        paint(o,1,1)
        FS=(lambda t,i=i:f_stem(t,i)) if mv else (lambda t:1.); FP=(lambda t,i=i:f_open(t,i)) if mv else (lambda t:1.)
        # 잎
        hs=(q.uniform(.70,.98) if not daf else q.uniform(.62,.86))*(.80 if x<HA else 1.); b=NB()
        if daf: [blade(b,(q.uniform(-.02,.02),q.uniform(-.02,.02),0),q.uniform(0,TAU),hs*q.uniform(.72,1.0),.014,q.uniform(.15,.55),'dleaf',int(i*9+k),cup=.5,tw=.9) for k in range(7)]
        else:
            y_=q.uniform(0,TAU)
            for k in range(3): blade(b,(.013*math.cos(y_+k*2.2),.013*math.sin(y_+k*2.2),0),y_+k*2.2,hs*[.84,.70,.56][k]*q.uniform(.92,1.05),[.066,.055,.042][k],q.uniform(.45,.85),'tleaf',int(i*9+k))
        o=b.out(f'leaf{i}',G0,sharp=180); go(o,lambda t,FS=FS:(lambda s:SC(.35+.65*s,.35+.65*s,max(s,1e-3)) if s>2e-3 else OFF)(min(1,FS(t)*1.12)))
        # 줄기와 꽃
        lx,ly=q.uniform(-.06,.06),q.uniform(-.02,.07); w=np.linspace(0,1,12); b=NB(); b.tube(np.stack([lx*w**1.8,ly*w**1.8,hs*w],1),.0082 if not daf else .0068,'stemf',10); o=b.out(f'stem{i}',G0,sharp=180); go(o,lambda t,FS=FS:(lambda s:SC(1,1,s) if s>2e-3 else OFF)(FS(t)))
        tip=Vector((lx,ly,hs)); yw=q.uniform(0,TAU); sc=q.uniform(1.42,1.68)
        if daf:
            o=ob(DB[i%2],f'fl{i}',G0); c_=bf(x,y0).inverted()@Vector((19.2,11.0,0)); az=math.atan2(-c_.x,c_.y)+q.uniform(-.45,.45)
            def ff(t,FS=FS,FP=FP,tip=tip,az=az,sc0=sc): s=FS(t); k=FP(t); g=cub(s/.34); sc=sc0*(.22+.78*g); z_=sc*(.44+.56*k); return T4((tip.x,tip.y,tip.z*s-.06*(1-g)))@RZ(az)@RX(-math.radians(8+70*k))@T4((0,0,.031*z_))@SC(*((sc*(.30+.70*k),)*2),z_) if s>2e-3 else OFF
        else:
            o=ob(TB[(0 if kd==0 else 2 if (i*5)%3==0 else 4)+(i%2)],f'fl{i}',G0); til=Vector((lx,ly,hs*.55)).to_track_quat('Z','Y').to_matrix().to_4x4()
            def ff(t,FS=FS,FP=FP,tip=tip,yw=yw,sc0=sc,til=til): s=FS(t); k=FP(t); g=cub(s/.34); sc=sc0*(.22+.78*g); return T4((tip.x,tip.y,tip.z*s-.004-.06*(1-g)))@til@RZ(yw)@SC(*((sc*(.46+.54*k),)*2),sc*(.80+.20*k)) if s>2e-3 else OFF
        go(o,ff)
    # 단면 아래의 그늘 틈과 숨은 빛, 나무 단, 황토 벽돌 이랑
    arc=lambda b,ya,yb,za,zb_,m,s0=HS0,s1=HS1,n=90:[b.add(bend([(a,y,z) for z in(za,zb_) for a,y in((p,ya),(e,ya),(e,yb),(p,yb))]),[(3,2,1,0),(4,5,6,7),(0,1,5,4),(2,3,7,6)]+([(3,0,4,7)] if k==0 else [])+([(1,2,6,5)] if k==n-1 else []),m) for k,(p,e) in enumerate(zip(np.linspace(s0,s1,n+1)[:-1],np.linspace(s0,s1,n+1)[1:]))]
    b=NB(); arc(b,-.40,-.10,.02,HB0+.03,'blk'); arc(b,-.10,.60,.02,.055,'blk',HS0,7.5); b.out('foot',sharp=20); b=NB(); n=int((HS1-HS0)/.17); a=HS0+(np.arange(n)+.5)*(HS1-HS0)/n; ok=bend(np.stack([a,0*a+.62,0*a],1))[:,1]<YE-.05; bricks(b,np.stack([a,0*a+.255],1)[ok],np.tile((.0825,.34),(ok.sum(),1)),.055,.098,'ashz',bend,3,.004); arc(b,.598,.632,.052,.101,'ash',HS0,7.52,160); b.out('deck',sharp=20); g=NB(); arc(g,.606,.622,.036,.048,'edge',HS0,7.52,160); g.out('deckl',glow=True)
    C=[];Hb=[]
    for k,y in enumerate(np.arange(.70,3.0,.122)):
        n=int(18/.26); a=-7.+(np.arange(n)+.5*(k%2))*.26*1.; C.append(np.stack([a,0*a+y],1)); Hb.append(np.tile((.1265,.0575),(n,1)))
    C,Hb=np.concatenate(C),np.concatenate(Hb); P=bend(np.concatenate([C,0*C[:,:1]],1)); ok=(P[:,1]<YE+.08)&(P[:,0]>X0+.12); b=NB(); clipd=lambda V:(lambda P:np.stack([np.maximum(P[:,0],X0),np.minimum(P[:,1],YE+.095),P[:,2]],1))(bend(V)); bricks(b,C[ok],Hb[ok],.020,.046,'brick',clipd,5); b.box(X0,29.2,YE+.10,YE+.14,.02,.049,'ash'); b.out('courses',sharp=20)
    b=NB(); s_=np.linspace(-6.6,9.6,120); Q=np.stack([bend(np.stack([s_,0*s_+y,0*s_+.040],1)) for y in(.60,3.05)],1); Q[...,1]=np.minimum(Q[...,1],YE+.12); Q[...,0]=np.maximum(Q[...,0],X0); b.grid(Q,'sand',flip=True); b.out('coursesb',sharp=20)
    # 통로 쪽 끝막이와 하늘막
    b=NB(); xe=float(bend([(HS1,0,0)])[0,0]); cx=np.linspace(xe-.03,34.75,40); rr_=np.hypot(cx-HC[0],HC[1]-YE); ct=htop(HR*np.arctan2(cx-HC[0],HC[1]-YE))+hrise(np.minimum(HR-rr_,0))+.045; b.grid(np.stack([np.stack([cx,0*cx+y,z],1) for y,z in((YE-.01,0*cx+.02),(YE-.01,ct),(YE+.10,ct),(YE+.10,0*cx+.02))],1),'ashz',wv=True); b.box(34.74,34.76,YE-.01,YE+.10,.02,float(ct[-1]),'ashz'); b.box(xe-.09,xe+.07,YE-.10,YE+.12,.02,H-.02,'ashz'); b.out('endcap',bevel=.006,sharp=20); RS=HR+3.15; a0,a1=math.asin((X0-HC[0])/RS),math.acos((HC[1]-YE+.03)/RS); th=np.linspace(a0,a1,96)
    def dome(b,d,m): q=RS-d; P=np.stack([np.stack([HC[0]+q*np.sin(th),HC[1]-q*np.cos(th),0*th+z],1) for z in(.02,H-.02)],1); b.grid(P,m,flip=False,uv=np.stack([np.repeat(-th*RS,2),np.tile((.02,H-.02),96)],1))
    sky('h',dome,hz=2.5,zt=4.8,lift=1.22,cl=.6); b=NB(); q=RS+.05; b.grid(np.stack([np.stack([HC[0]+q*np.sin(th),HC[1]-q*np.cos(th),0*th+z],1) for z in(.02,H)],1),'blk'); b.out('domeb')
    # 천장: 언덕과 나란히 굽은 천 살. 밀빛에서 이끼빛으로
    keep_=fresh(old); RF=np.arange(9.55,15.0,.36)
    for k,rr in enumerate(RF):
        a0,a1=max(-math.acos(min(1,(HC[1]-YE-.06)/rr)),math.asin((X0-HC[0])/rr)),math.acos(min(1,(HC[1]-YE-.06)/rr)); n=max(6,int((a1-a0)*rr/.22)); t=np.linspace(a0,a1,n); w=k/(len(RF)-1); z0=3.42+.86*w**1.15; b=NB(); q=[(-.022,z0),(.022,z0),(.022,z0+.34),(-.022,z0+.34)]; P=np.stack([np.stack([HC[0]+(rr+d)*np.sin(t),HC[1]-(rr+d)*np.cos(t),0*t+z],1) for d,z in q],1); m='felt%d'%min(6,int(w*7)); b.grid(P,m,wv=True); b.add(P[0],[(0,1,2,3)],m); b.add(P[-1],[(3,2,1,0)],m); b.out(f'fin{k}',bevel=.004,sharp=30)
    # 빛
    W=lambda s,y,z:tuple(bend([(s,y,z)])[0]); sunlight('sun1',(25.,9.,4.),(.60,.22,.77),keep_)
    rail(R,[W(s,1.30,0)[:2] for s in np.arange(-2.6,5.61,.4)],3.30,[W(s,0,.95) for s in np.linspace(-1.9,5.2,7)],170,46); wash(W(1.5,-2.2,4.6),7.,.6,330,(0,.55,-1),(1,.965,.91),'glow'); [wash(W(s,-.6,2.95),2.6,1.8,40,(0,0,1),(1,.93,.82)) for s in(-1.,2.,5.)]; key(W(-1.8,2.3,3.0),1.0,.7,60,(.35,-.8,-.5),NE,True,.4)
# ================= 2. 반려문화실: 잔디 언덕 위, 한 줄로 그린 개와 사람 =================
# 휘어 만든 나무 띠 하나로 개의 윤곽을, 또 하나로 한쪽 무릎을 꿇고 손을 내민 사람을 그린다. 둘을 잇는 것은 붉은 줄 하나.
# 개가 뒤로 버티면 줄이 팽팽하고, 스스로 다가와 앉아 손바닥에 앞발을 얹으면 줄이 느슨해진다(맹견·사고견 행동지도, 벌보다 보상)
DG_S=1.38; DG_Z=.28; DG_A=math.atan2(-.768,-.640)+math.radians(8); DG_M=T4((42.95,7.45,DG_Z))@RZ(DG_A)      # 크기(한 칸 = 1.38 m), 언덕마루 높이, 띠가 놓인 면. 로컬 +x 는 화면 오른쪽, -y 는 보는 사람 쪽
DG_K='n0 n1 e0 e1 e2 e3 e4 e5 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 t0 c0 c1 a0 a1 a2 a3 a4 a5 a6 a7 b0 b1 b2 b3 b4 b5 b6 b7 y0 y1 r0 r1 r2 r3 r4 r5 r6 r7 r8 q0 q1 q2 q3 q4 s0 s1 s2 s3'.split()      # 목덜미, 귀, 머리, 목, 가슴, 앞다리 둘, 배, 뒷다리, 꼬리, 등
DG_SIT=np.array([(.265,1.00),(.295,1.15),(.375,1.285),(.465,1.265),(.485,1.12),(.405,.975),(.305,1.02),(.305,1.185),(.40,1.335),(.53,1.385),(.65,1.335),(.715,1.245),(.82,1.215),(.915,1.19),(.955,1.145),(.925,1.09),(.83,1.055),(.72,1.01),(.645,.93),(.672,.79),(.685,.65),
 (.66,.50),(.63,.30),(.625,.13),(.70,.075),(.755,.03),(.69,.0),(.585,.01),(.56,.20),(.545,.34),(.53,.25),(.515,.12),(.55,.05),(.535,.0),(.45,.005),(.435,.13),(.42,.32),(.36,.44),(.28,.44),
 (.24,.34),(.20,.20),(.24,.10),(.33,.05),(.30,.0),(.08,.0),(-.14,.02),(-.24,.05),(-.30,.09),(-.48,.045),(-.70,.07),(-.88,.19),(-.71,.155),(-.51,.14),(-.355,.23),(-.32,.42),(-.17,.66),(.05,.86)])
DG_I={k:i for i,k in enumerate(DG_K)}; DG_STA=DG_SIT+np.array([(.10,.06) if k[0] in 'neht' else (0,0) for k in DG_K])
for k_,p_ in dict(c0=(.71,.83),c1=(.70,.67),a0=(.66,.50),y0=(.34,.46),y1=(.16,.50),b7=(.42,.34),r0=(-.02,.54),r1=(-.17,.46),r2=(-.255,.28),r3=(-.24,.11),r4=(-.19,.055),r5=(-.15,.02),r6=(-.23,.0),r7=(-.35,.01),r8=(-.345,.13),q0=(-.405,.43),q1=(-.505,.36),q2=(-.665,.20),q3=(-.605,.40),q4=(-.545,.58),s0=(-.49,.72),s1=(-.38,.88),s2=(-.08,.95),s3=(.24,.99)).items(): DG_STA[DG_I[k_]]=p_
DG_MAN=np.array([(1.06,.475),(1.17,.488),(1.275,.565),(1.35,.645),(1.392,.63),(1.378,.53),(1.405,.34),(1.415,.13),(1.345,.075),(1.245,.03),(1.345,.0),(1.545,.01),(1.58,.20),(1.66,.455),(1.785,.485),(1.83,.27),(1.80,.05),(1.945,.0),(2.275,.0),(2.525,.01),(2.55,.12),(2.36,.165),(2.245,.25),(2.285,.47),(2.25,.76),(2.165,1.05),(2.055,1.30),(1.945,1.46),(1.875,1.56),(1.915,1.70),(1.855,1.84),(1.725,1.90),(1.605,1.83),(1.57,1.73),(1.515,1.67),(1.56,1.62),(1.575,1.545),(1.675,1.50),(1.68,1.36),(1.585,1.12),(1.455,.90),(1.31,.71),(1.17,.585),(1.04,.548),(.97,.515)])
_dgs=lambda s:np.array([DG_I[k] for k in s.split()])
DG_L1,DG_L2,DG_LH,DG_TL=_dgs('a0 a1 a2 a3 a4 a5 a6 a7'),_dgs('b1 b2 b3 b4 b5 b6 b7'),_dgs('r1 r2 r3 r4 r5 r6 r7 r8'),_dgs('q0 q1 q2 q3 q4'); DG_WT=np.array([.35,.75,1.,.75,.35])
DG_WN=np.array([1. if k[0] in 'eh' else 0. for k in DG_K]); DG_WH=DG_WN.copy()
for k_,a_,b_ in(('n0',.62,.0),('n1',.92,.6),('e4',1,.9),('h9',.95,.55),('t0',.62,.0),('c0',.16,0),('s3',.14,0)): DG_WN[DG_I[k_]]=a_; DG_WH[DG_I[k_]]=b_
def dg_rot(P,c,a,w=1.): a=a*np.broadcast_to(w,len(P)); q=P-c; s,k=np.sin(a),np.cos(a); return c+np.stack([q[:,0]*k-q[:,1]*s,q[:,0]*s+q[:,1]*k],1)
def dg_step(x,a,b,c,d):
    """발 하나: (뒤로 물러난 정도, 든 높이)"""
    if x<a or x>=d: return 0.,0.
    if b<=x<c: return 1.,0.
    u=(x-a)/(b-a) if x<b else (x-c)/(d-c); return cub(u) if x<b else 1-cub(u),math.sin(PI*u)**1.4
def dg_ky(x,K):
    K=list(K)+[(12.,K[0][1])]
    for (a,p),(b,q) in zip(K,K[1:]):
        if x<=b: return p+(q-p)*I.smooth((x-a)/max(b-a,1e-6))
    return K[0][1]
def dg_paw(x): return dg_ky(x,[(0,1),(1.15,1),(3.2,0),(9.0,0),(11.05,1)])      # 앞발: 땅 0, 손바닥 위 1
def dg_side(x):
    """앞발이 손 옆으로 비켜 올라갔다가 위에서 내려앉도록, 보는 쪽으로 나오는 정도(m)"""
    u=dg_paw(x); e=np.zeros(len(DG_K)); e[DG_L1]=.215*cub(u/.38)*(1-cub((u-.78)/.21)); e[DG_L1[0]]*=.35; e[DG_I['b0']]=e[DG_L1[1]]*.25
    q=(x+2.)%12; e[DG_TL]+=DG_WT*.12*cub((q-.5)/.7)*(1-cub((q-3.0)/.8))*math.sin(TAU*1.2*(q-.5)); return e      # 손을 얹고 있는 동안 꼬리를 좌우로 흔든다
def dg_pose(x):
    """x 초의 개 윤곽(점 57개): 앉은 그림과 선 그림 사이를 오가고, 발은 디딘 자리에서 미끄러지지 않는다"""
    P0=DG_I; bk=-.42; w=dg_ky(x,[(0,1),(2.6,1),(4.0,0),(7.8,0),(9.3,1)]); B=dg_ky(x,[(0,0),(2.9,0),(4.9,1),(6.5,1),(8.7,0)]); u=dg_paw(x); g=dg_ky(x,[(0,0),(3.0,0),(4.9,1),(5.8,1),(6.9,.0)])
    P=DG_STA+(DG_SIT-DG_STA)*w; P[:,1]+=.015*math.sin(PI*w); y=np.clip(P[:,1]/.46,0,1); y=y*y*(3-2*y); X=np.full(len(P),B*bk); F=[(DG_L1,dg_step(x,4.1,4.9,6.6,7.4)),(DG_L2,dg_step(x,3.5,4.3,7.1,7.9)),(DG_LH,dg_step(x,2.9,3.9,7.7,8.7))]
    for ix,(f,l) in F: X[ix]=X[ix]*y[ix]+bk*f*(1-y[ix]); P[ix,1]+=l*.075*(1-y[ix])
    X[DG_TL]=X[DG_LH[-1]]*(1-y[DG_TL])+B*bk*y[DG_TL]; P[:,0]+=X; h=np.clip((P[:,1]-.1)/.8,0,1); P[:,0]-=g*.13*h; P[:,1]-=g*.05*h      # 버티기: 무게를 뒤로
    na=math.radians(-40*g+dg_ky(x,[(0,3),(1.6,3),(2.6,-7),(3.6,0),(8.6,0),(9.6,-3),(10.8,3)])); ha=math.radians(16*g+dg_ky(x,[(0,7),(1.6,7),(2.6,-9),(3.6,0),(7.0,0),(7.9,6),(9.4,4),(10.0,-6),(10.9,7)]))
    P=dg_rot(P,P[P0['s3']]*.45+P[P0['c0']]*.55,na,DG_WN); P=dg_rot(P,P[P0['n1']]*.55+P[P0['h9']]*.45,ha,DG_WH)
    if u>0:      # 앞발을 손바닥에 얹는다: 어깨, 팔꿈치, 발목이 차례로 돈다
        o=np.zeros(2); one_=lambda p,c,a:dg_rot(p[None],c,a)[0]; sh=P[P0['c1']]+(-.09,.0); el=P[P0['b0']]+(.035,.08); wr=(P[P0['a2']]+P[P0['a7']])/2+(0,-.04); b_=cub(u/.82); hop=.085*math.sin(PI*min(max((u-.46)/.54,0),1))**1.3; t1,t2,t3=[math.radians(q)*b_ for q in(60,125,14)]; e2=one_(el,sh,t1); w2=e2+one_(wr-el,o,t2); Q=P.copy()
        for k in('a1','a7'): Q[P0[k]]=e2+one_(P[P0[k]]-el,o,t2)
        for k in('a2','a3','a4','a5','a6'): Q[P0[k]]=w2+one_(P[P0[k]]-wr,o,t3)
        up=b_; Q[P0['a0']]+=np.array([.095,.125])*up; Q[P0['a2']]+=np.array([-.03,.02])*up; Q[P0['a6']]+=np.array([.0,.03])*up; Q[P0['b0']]+=np.array([.15,.11])*b_; Q[DG_L1[1:],1]+=.022*b_+hop; Q[P0['a0'],1]+=hop*.4; P=Q
    b=(P[P0['s0']]+P[P0['r8']])/2; P[DG_TL]=dg_rot(P[DG_TL],b,math.radians(dg_ky(x,[(0,-20),(1.8,-20),(3.,0),(4.6,22),(6.0,22),(7.4,-14),(8.9,-2),(9.9,0),(11.,-20)])),DG_WT); return P
def dg_cr(P,n=9,closed=True):
    """점을 모두 지나는 매끈한 곡선(구심 캣멀롬). 열이 여럿이면 나머지 열도 같이 잇는다"""
    P=np.asarray(P,'f8'); Q=np.concatenate([P[-1:],P,P[:2]]) if closed else np.concatenate([2*P[:1]-P[1:2],P,2*P[-1:]-P[-2:-1]]); p0,p1,p2,p3=[Q[k:len(Q)-3+k][:,None] for k in range(4)]; d=lambda a,b:np.maximum(np.linalg.norm((b-a)[...,:2],axis=-1,keepdims=True),1e-6)**.5; t1=d(p0,p1); t2=t1+d(p1,p2); t3=t2+d(p2,p3); u=t1+(t2-t1)*(np.arange(n)/n)[None,:,None]
    A=(t1-u)/t1*p0+u/t1*p1; B=(t2-u)/(t2-t1)*p1+(u-t1)/(t2-t1)*p2; C=(t3-u)/(t3-t2)*p2+(u-t2)/(t3-t2)*p3; D=(t2-u)/t2*A+u/t2*B; E=(t3-u)/(t3-t1)*B+(u-t1)/(t3-t1)*C; O=((t2-u)/(t2-t1)*D+(u-t1)/(t2-t1)*E).reshape(-1,P.shape[1]); return O if closed else np.concatenate([O,P[-1:]])
class DGBand:
    """휘어 만든 띠: 단면은 모를 살짝 접은 네모. K 는 점마다 (띠의 반너비, 보는 쪽으로 나온 정도, 반두께) m"""
    CS=[(-1,-.80),(-1,.80),(-.93,1),(.93,1),(1,.80),(1,-.80),(.93,-1),(-.93,-1)]      # (너비 -1..1, 두께 -1 안 .. 1 밖)
    def __init__(s,P,K,name,n=9,mi=('dgash','dgedge','dgochre')):
        s.K=dg_cr(np.concatenate([P,K],1),n)[:,2:]; s.n=n; L=dg_cr(P,n)*DG_S; d=np.linalg.norm(np.roll(L,-1,0)-L,axis=1); u=np.concatenate([[0],np.cumsum(d)]); m=len(L); c=8; i,j=np.meshgrid(np.arange(m),np.arange(c),indexing='ij'); i,j=i.ravel(),j.ravel(); q=lambda a,b:(a%m)*c+b%c
        F=np.stack([q(i,j),q(i,j+1),q(i+1,j+1),q(i+1,j)],1); mt={0:1,1:1,2:0,3:1,4:1,5:1,6:2,7:1}; b=NB(); V=s.verts(P); b.add(V,F,mi[0]); me=b.mesh(name,True,180); [me.materials.append(M['epis_'+k]) for k in mi[1:]]
        me.polygons.foreach_set('material_index',np.array([mt[k] for k in j],'i4')); cu=np.array([0,.8,.93,1.86+.93,2.9,3.7,3.8,5.7,5.8])*.12; U=np.stack([np.stack([u[i],cu[j]],1),np.stack([u[i],cu[j+1]],1),np.stack([u[i+1],cu[j+1]],1),np.stack([u[i+1],cu[j]],1)],1); me.uv_layers[0].data.foreach_set('uv',U.astype('f4').ravel())
        e=np.zeros(len(me.edges)*2,'i4'); me.edges.foreach_get('vertices',e); e=e.reshape(-1,2); me.attributes.new('sharp_edge','BOOLEAN','EDGE').data.foreach_set('value',(e[:,0]%c==e[:,1]%c)&np.isin(e[:,0]%c,(0,1,2,3,4,5,6,7))) if 'sharp_edge' not in me.attributes else me.attributes['sharp_edge'].data.foreach_set('value',e[:,0]%c==e[:,1]%c)
        s.me=me; me.update()
    def verts(s,P,e=None):
        L=dg_cr(P,s.n)*DG_S; d=np.roll(L,-1,0)-np.roll(L,1,0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; d=d+.5*(np.roll(d,1,0)+np.roll(d,-1,0)); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; nr=np.stack([-d[:,1],d[:,0]],1); w,o,h=s.K.T; o=o if e is None else o+dg_cr(np.concatenate([P,e[:,None]],1),s.n)[:,2]; V=np.empty((len(L),8,3))
        for k,(a,e) in enumerate(s.CS): q=L+nr*(h*e)[:,None]; V[:,k]=np.stack([q[:,0]-.85*DG_S,-(o+w*a),q[:,1]+.030],1)
        return V.reshape(-1,3)
    def set(s,P,e=None): s.me.vertices.foreach_set('co',s.verts(P,e).astype('f4').ravel()); s.me.update(); s.me.update_tag()
def dg_key(D,base):
    """부분마다 다른 값: 이름 첫 글자로 정하고, 이름 전체로 고친다"""
    return np.array([D.get(k,D.get(k[0],base)) for k in DG_K],float)
DG_KD=dg_key({'e0':(.085,.0,.026),'e1':(.062,.135,.023),'e2':(.056,.195,.021),'e3':(.054,.205,.021),'e4':(.056,.205,.021),'e5':(.060,.195,.023),'h0':(.072,.155,.026),'h1':(.090,.085,.029),'h2':(.100,.03,.030),'a':(.078,.084,.026),'b':(.075,-.084,.025),'b0':(.085,.0,.025),'a0':(.095,.05,.029),'b7':(.085,-.06,.027),'c1':(.120,.01,.032),'r':(.100,.0,.029),'q':(.080,.0,.026),'q2':(.052,.0,.018),'h':(.105,.0,.030),'h6':(.090,.0,.027),'n':(.110,.0,.032),'n1':(.095,.0,.029),'s':(.145,.0,.040),'y':(.115,.0,.030),'t':(.120,.0,.031)},(.130,.0,.034))
DG_KM=np.array([(.085,.0,.024),(.090,.0,.025)]+[(.110,.0,.029)]*5+[(.125,.0,.033)]*16+[(.145,.0,.039)]*5+[(.120,.0,.032)]*10+[(.120,.0,.032)]*3+[(.110,.0,.030),(.100,.0,.027),(.090,.0,.025),(.080,.0,.022)])
def dg_uv(N): u,v=uvn(N); return u,v
def dg_mats():
    T=PH+'tex/'
    def wood(name,f,sw,sc,val,sat,tint,ro,coat=.0):
        m=mat('epis_'+name,'#ffffff',ro,coat=coat); N,p=nt(m); u,v=uvn(N); a,b=(v,u) if sw else (u,v); vec=N.n('ShaderNodeCombineXYZ',i0=N.math('DIVIDE',a,sc),i1=N.math('DIVIDE',b,sc*1.6),i2=0.).outputs[0]
        def im(s,cs): x=N.n('ShaderNodeTexImage',Vector=vec); x.image=bpy.data.images.load(f'{T}{f}_{s}.jpg',check_existing=True); x.image.colorspace_settings.name=cs; return x.outputs[0]
        c=N.n('ShaderNodeHueSaturation',Saturation=sat,Value=val,Color=im('diff','sRGB')).outputs[0]; c=N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=1.,i6=c,i7=hexc(tint)).outputs[2]; link(N,c,p.inputs['Base Color']); g=N.n('ShaderNodeSeparateColor',i0=im('nor','Non-Color')).outputs[1]; bump(N,p,g,.12,.004); return m,N,p,c
    wood('dgash','white_oak_veneer',True,1.1,2.05,.55,'#fff0d6',.40,.15)
    m,N,p,c=wood('dgedge','white_oak_veneer',True,1.1,2.05,.55,'#fff0d6',.42,.12); u,v=uvn(N); s=N.math('FRACT',N.math('MULTIPLY',v,58.)); k=N.math('SUBTRACT',1,rmp(N,N.math('ABSOLUTE',N.math('SUBTRACT',s,.5)),.06,.16)); link(N,N.mix(N.math('MULTIPLY',k,.55),c,hexc('#5b3a1c')),p.inputs['Base Color'])      # 얇은 켜를 겹쳐 휜 자리
    wood('dgochre','white_oak_veneer',True,1.1,1.78,.74,'#d59f55',.36,.22)      # 안쪽 면: 황토빛으로 물들인 물푸레
    m=mat('epis_dgred','#b3261c',.52,coat=.15); N,p=nt(m); a=N.noise(obj(N),60,4,.6); link(N,N.mix(a,hexc('#640f0a'),hexc('#962114')),p.inputs['Base Color']); bump(N,p,a,.25,.002)
    m=mat('epis_dgcord','#b3261c',.7); N,p=nt(m); u,v=uvn(N); s=N.math('FRACT',N.math('ADD',N.math('MULTIPLY',u,26.),N.math('MULTIPLY',v,2.))); k=N.math('SINE',N.math('MULTIPLY',s,PI)); link(N,N.mix(k,hexc('#6a100b'),hexc('#ab2a1a')),p.inputs['Base Color']); bump(N,p,k,.5,.004); p.inputs['Sheen Weight'].default_value=.3
    # 잔디 잎: 조각마다 빛깔이 다르고, 끝으로 갈수록 밝다
    m=mat('epis_dggrass','#4c7a26',.46,spec=.35); N,p=nt(m); u,v=uvn(N); r=N.n('ShaderNodeNewGeometry').outputs['Random Per Island']; big=N.noise(obj(N),.75,3,.55); c=N.mix(N.math('MULTIPLY_ADD',r,.55,N.math('MULTIPLY',rmp(N,big,.30,.70),.45)),hexc('#33491a'),hexc('#87984a')); c=N.mix(N.math('MULTIPLY',N.math('GREATER_THAN',r,.93),.7),c,hexc('#b8a873')); c=N.mix(rmp(N,u,.0,.75),N.mix(.62,c,hexc('#16260b')),c); link(N,c,p.inputs['Base Color']); through(m,N.n('ShaderNodeHueSaturation',Hue=.49,Saturation=.92,Value=1.55,Color=c).outputs[0],.34)
    m=mat('epis_dgpetal','#f4f1e6',.55); through(m,hexc('#f6f0dc'),.3); mat('epis_dgpollen','#d9a227',.7)
    m=mat('epis_dgsoil','#22300f',.95); N,p=nt(m); link(N,N.mix(N.noise(obj(N),22,4,.7),hexc('#141d08'),hexc('#334616')),p.inputs['Base Color'])
    # 겹겹의 구릉: 삼베를 씌운 판. 앞 능선에 가까울수록 숨은 빛이 밝다. UV u 는 벽을 따라간 길이, v 는 앞 능선에서 올라간 높이(m)
    for i,(c0,c1,e) in enumerate(DG_RIDGE):
        m=pbr(f'epis_dghill{i}','rough_linen',.42,tint=c0,rough=1.1,bump=1.7,sat=.18,val=1.15); N,p=nt(m); u,v=uvn(N); g=N.math('EXPONENT',N.math('MULTIPLY',N.math('MAXIMUM',v,0),-11.0)); g2=N.math('EXPONENT',N.math('MULTIPLY',N.math('MAXIMUM',v,0),-3.2)); f=N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',N.math('DIVIDE',u,.36)),.5)); f=N.math('SUBTRACT',1,N.math('MULTIPLY',rmp(N,f,.478,.494),.75)); link(N,N.n('ShaderNodeVectorMath',{'operation':'SCALE'},i0=hexc(c1)[:3],Scale=f).outputs[0],p.inputs['Emission Color']); link(N,N.math('MULTIPLY',N.math('ADD',N.math('MULTIPLY',g,.72),N.math('MULTIPLY',g2,.28)),e),p.inputs['Emission Strength'])
DG_RIDGE=[('#4f5a2c','#ffcf86',.0),('#5e6a3a','#ffd08a',.95),('#485a34','#ffcd86',1.0),('#3a4d27','#ffca82',1.0),('#2c3d20','#ffc87e',.95),('#223019','#ffc67a',.80)]
DG_HZ=[lambda s:1.02+.26*math.sin(TAU*(s*1.15+.06)),lambda s:1.72+.34*math.sin(TAU*(s*1.30+.52)),lambda s:2.42+.36*math.sin(TAU*(s*1.05+.84)),lambda s:3.12+.34*math.sin(TAU*(s*1.25+.30)),lambda s:3.86+.28*math.sin(TAU*(s*.95+.62)),lambda s:4.94]
DG_WP=np.array([(53.5,10.95),(52.9,1.0),(42.3,.74)])
def dg_wall():
    """전시 구역 뒤를 감싸는 굽은 벽: 구릉 여섯 겹. 겹마다 물푸레 테두리가 능선을 긋는다"""
    q=np.linspace(0,1,241)[:,None]; a,c,b=DG_WP; L=(1-q)**2*a+2*q*(1-q)*c+q*q*b; d=np.gradient(L,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); nr=np.stack([d[:,1],-d[:,0]],1); nr*=np.sign((nr@(np.array([42.9,7.4])-L[120]))[120]); u=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]); n=len(u); Hs=[np.array([f(s) for s in u/u[-1]]) for f in DG_HZ]
    for k in range(6):
        P=L+nr*(.62-.115*k); z=Hs[k]; z0=Hs[k-1]-.10 if k else np.full(n,.0); b_=NB(); G=np.stack([np.column_stack([P,z0+(z-z0)*t]) for t in np.linspace(0,1,24)],1); U=np.stack([np.stack([u,(z0+(z-z0)*t)-(Hs[k-1] if k else 0)],1) for t in np.linspace(0,1,24)],1).reshape(-1,2); b_.grid(G,f'dghill{k}',uv=U); b_.out(f'dghill{k}',glow=True,sharp=180)
        if k<5: t=NB(); th=.030; R4_=[(.012,.0),(.012,.026),(-.055,.026),(-.055,.0)]; Q=np.stack([np.column_stack([P+nr*o,z+h]) for o,h in R4_],1); t.grid(Q,'ash',wv=True); t.out(f'dgridge{k}',sharp=30)
    return L,nr
DG_EDGE=[(54.2,10.72),(50.6,10.68),(47.3,10.50),(44.9,10.02),(42.9,9.20),(41.2,7.95),(39.95,6.10),(39.35,3.9),(39.45,1.9),(40.5,.72),(42.6,.52),(54.2,.40)]
def dg_edge(): return dg_cr(DG_EDGE,16,False)
def dg_sd(x,y,B):
    """잔디 가장자리까지의 거리(안쪽이 +)"""
    x,y=np.asarray(x,'f8').ravel(),np.asarray(y,'f8').ravel(); A=B; C=np.roll(B,-1,0); D=np.full(len(x),1e9); ins=np.zeros(len(x),bool)
    for a,c in zip(A,C):
        e=c-a; t=np.clip(((x-a[0])*e[0]+(y-a[1])*e[1])/(e@e+1e-12),0,1); D=np.minimum(D,(x-a[0]-t*e[0])**2+(y-a[1]-t*e[1])**2)
        if a[1]!=c[1]: ins^=((a[1]>y)!=(c[1]>y))&(x<(c[0]-a[0])*(y-a[1])/(c[1]-a[1])+a[0])
    return np.where(ins,1,-1)*np.sqrt(D)
def dg_ground(x,y,sd):
    """언덕의 높이: 주인공 자리는 평평한 마루, 뒤로 갈수록 부드럽게 솟는다"""
    s3=lambda u:np.clip(u,0,1)**2*(3-2*np.clip(u,0,1)); c,s=math.cos(DG_A),math.sin(DG_A); dx,dy=x-DG_M.translation.x,y-DG_M.translation.y; lx,ly=dx*c+dy*s,-dx*s+dy*c; h=DG_Z+s3((ly-.9)/3.6)*(.62+.30*np.sin(lx*.85+1.1)+.10*np.sin(lx*1.9+ly*.8))+.16*s3((np.abs(lx)-3.6)/2.2)*np.sin(ly*.9+lx*.5+.6)
    p=np.sqrt((lx/3.9)**2+(ly/1.15)**2); w=1-s3((p-.95)/.55); h=h*(1-w)+DG_Z*w; e=s3(sd/1.25); return .135+(h-.135)*e
def dg_turf(cam):
    """잔디밭: 흙바닥과 잎. 고정된 카메라에서 먼 곳은 성기고 굵게 심는다"""
    B=dg_edge(); st=.10; X=np.arange(39.1,54.3,st); Y=np.arange(.3,10.9,st); Gx,Gy=np.meshgrid(X,Y,indexing='ij'); sd=dg_sd(Gx,Gy,B); Z=dg_ground(Gx.ravel(),Gy.ravel(),np.maximum(sd,0)).reshape(Gx.shape); sd=sd.reshape(Gx.shape); b=NB(); a_,c_=Gx.shape; q=np.arange(a_*c_).reshape(a_,c_); ok=(sd>-.0)[:-1,:-1]&(sd>0)[1:,:-1]&(sd>0)[1:,1:]&(sd>0)[:-1,1:]; F=np.stack([q[:-1,:-1][ok],q[1:,:-1][ok],q[1:,1:][ok],q[:-1,1:][ok]],1); b.add(np.stack([Gx,Gy,Z-.004],-1),F,'dgsoil'); b.out('dgsoil',sharp=180)
    R=np.random.default_rng(12); n=2600000; x=R.uniform(39.2,53.6,n); y=R.uniform(.5,10.8,n); D=np.hypot(x-cam[0],y-cam[1]); rho=np.clip(11500*(4.2/D)**1.75,900,11500); m=R.random(n)<rho/(n/(14.4*10.3)); x,y,D=x[m],y[m],D[m]; s=dg_sd(x,y,B[::3]); m=s>.02; x,y,D,s=x[m],y[m],D[m],s[m]; k=len(x); z=dg_ground(x,y,s)
    h=R.uniform(.034,.070,k)*(1+.35*np.sin(x*2.1+y*1.3)*np.sin(y*1.7-x*.6)); w=.0021*(D/4.2)**.95*R.uniform(.8,1.3,k); f=R.uniform(0,TAU,k); ln=R.uniform(.15,.75,k)*h; lf=R.uniform(0,TAU,k); bx,by=np.cos(f)*w,np.sin(f)*w; lx,ly=np.cos(lf)*ln,np.sin(lf)*ln; T=[]
    for t,wt in((0,1.),(.45,.92),(.80,.62),(1.,0.)):
        cx,cy,cz=x+lx*t*t,y+ly*t*t,z-.006+h*(t-.18*t*t); T+=[np.stack([cx,cy,cz],1)] if wt==0 else [np.stack([cx-bx*wt,cy-by*wt,cz],1),np.stack([cx+bx*wt,cy+by*wt,cz],1)]
    V=np.stack(T,1).reshape(-1,3); o=np.arange(k)[:,None]*7; uv=np.tile(np.array([(0,-1),(0,1),(.45,-1),(.45,1),(.8,-1),(.8,1),(1,0)],'f4'),(k,1)); F4=np.concatenate([o+np.array([[0,1,3,2]]),o+np.array([[2,3,5,4]])]); F3=o+np.array([[4,5,6]]); b=NB(); b.add(V,F4,'dggrass',uv); b.n=0; b.V.append(np.zeros((0,3))); b.F.append(F3); b.MI.append(np.zeros(len(F3),'i4')); b.U.append(uv[F3.ravel()]); b.out('dgturf',sharp=180); print('잔디 잎',k,flush=True)
    r=R_(5); b=NB(); fl=[]; cs=[(47.2,8.0,.8),(45.6,9.2,.55),(44.2,4.6,.9),(41.3,5.6,.7),(46.2,5.2,1.0),(43.0,3.6,.6),(50.0,7.2,.9)]
    for cx,cy,rd in cs:
        for _ in range(int(46*rd)): fl.append((r.gauss(cx,rd*.55),r.gauss(cy,rd*.5)))
    F_=np.array(fl); sf=dg_sd(F_[:,0],F_[:,1],B); c_,s_=math.cos(DG_A),math.sin(DG_A); fx,fy=F_[:,0]-DG_M.translation.x,F_[:,1]-DG_M.translation.y; ok_=(sf>.25)&~((np.abs(fx*c_+fy*s_)<3.6)&(np.abs(-fx*s_+fy*c_)<.55)); F_=F_[ok_]; zf=dg_ground(F_[:,0],F_[:,1],sf[ok_])
    for (x_,y_),z_ in zip(F_,zf):
        hh=r.uniform(.060,.095); q0=r.uniform(0,TAU); tl=T4((x_,y_,z_+hh))@RZ(q0)@RX(r.uniform(-.5,.5)); R0=r.uniform(.015,.021); b.L=tl; k_=9
        for i in range(k_): q=i*TAU/k_; c_,s_=math.cos(q),math.sin(q); b.add([(.25*R0*c_-.16*R0*s_,.25*R0*s_+.16*R0*c_,0),(.25*R0*c_+.16*R0*s_,.25*R0*s_-.16*R0*c_,0),(R0*c_+.24*R0*s_,R0*s_-.24*R0*c_,.10*R0),(R0*c_-.24*R0*s_,R0*s_+.24*R0*c_,.10*R0)],[(0,1,2,3)],'dgpetal')
        b.lathe((0,0,-.0005),[(.34*R0,.0),(.28*R0,.16*R0),(.0001,.24*R0)],'dgpollen',8); b.L=None; b.rod((x_,y_,z_-.01),(x_,y_,z_+hh),.0011,'dggrass',4)
    b.out('dgdaisy',sharp=180); print('들꽃',len(F_))
    # 테두리: 휘어 두른 물푸레 띠와 바닥의 숨은 빛
    P=np.concatenate([B]); d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); nr=np.stack([d[:,1],-d[:,0]],1); nr*=-1 if dg_sd(*(P[60]+nr[60]*.1),B)[0]>0 else 1; b=NB(); Q=np.stack([np.column_stack([P+nr*o,np.full(len(P),z)]) for o,z in((-.022,.060),(.032,.060),(.036,.064),(.036,.176),(.032,.180),(-.018,.180),(-.022,.176))],1); b.grid(Q,'dgcurb',wv=True,uv=None); b.out('dgcurb',sharp=30); g=NB(); g.tube(np.column_stack([P+nr*.006,np.full(len(P),.047)]),.0075,'edge',6,False); g.out('dgcurbl',glow=True); u=NB(); Q=np.stack([np.column_stack([P-nr*o,np.full(len(P),z)]) for o,z in((.03,.02),(.03,.065))],1); u.grid(Q,'blk'); u.out('dgcurbb')
def dg_tree(R,x,y,z,s,rot,only='LOD0'): return place('tree_small_02',R.F,x,y,z,rot,s,only=only)
DG_TREE=(48.7,8.9,.93,2.1); DG_OC=(48.75,8.55,1.75)
def dg_canopy(R):
    """물결치는 물푸레 살 천장. 나무 위는 둥글게 비워 하늘빛이 내려온다"""
    Y=np.linspace(.25,YC-.06,64); S=[NB() for _ in range(3)]; cx,cy,cr_=DG_OC
    for i,x in enumerate(np.arange(37.2,53.8,.30)):
        z=4.45+.25*np.sin(.62*x+.55*Y+.4)+.11*np.sin(1.05*Y-.35*x); r=np.hypot(x-cx,Y-cy); keep=r>cr_; j=0
        while j<len(Y):
            if not keep[j]: j+=1; continue
            e=j
            while e+1<len(Y) and keep[e+1]: e+=1
            if e-j>1: y,zz=Y[j:e+1],z[j:e+1]; Q=np.stack([np.stack([np.full(len(y),x+o),y,zz+(0 if h==0 else 0)] if h==0 else [np.full(len(y),x+o),y,np.full(len(y),4.93)],1) for o,h in((-.019,1),(-.019,0),(.019,0),(.019,1))],1); b=S[(i*7)%3]; U=np.stack([np.repeat(y,4),np.tile([.0,.4,.44,.84],len(y))],1)+np.array([i*.37,0]); b.grid(Q,f'dgrib{(i*7)%3}',uv=U); b.add(Q[0],[(0,1,2,3)],f'dgrib{(i*7)%3}'); b.add(Q[-1],[(3,2,1,0)],f'dgrib{(i*7)%3}')
            j=e+1
    [b.out(f'dgrib{k}',sharp=40) for k,b in enumerate(S)]; gx,gy=np.arange(36.3,54,.1),np.arange(.05,YC,.1); X_,Y_=np.meshgrid(gx,gy,indexing='ij'); q=np.arange(X_.size).reshape(X_.shape); ok=(np.hypot(X_-cx,Y_-cy)>cr_+.02)[:-1,:-1]; b=NB(); b.add(np.stack([X_,Y_,0*X_+4.905],-1),np.stack([q[:-1,:-1][ok],q[:-1,1:][ok],q[1:,1:][ok],q[1:,:-1][ok]],1),'dgdeck'); b.out('dgdeck',sharp=180); a=np.linspace(0,TAU,73); g=NB(); Q=np.stack([np.stack([cx+r*np.cos(a),cy+r*np.sin(a),np.full(73,z)],1) for r,z in((cr_-.05,4.94),(cr_-.05,4.10),(cr_,4.10),(cr_,4.94))],1); g.grid(Q,'dgcurb',wv=False); g.out('dgoc',sharp=30); s=NB(); s.add([(cx+(cr_-.06)*math.cos(q),cy+(cr_-.06)*math.sin(q),4.88) for q in a[:-1]],[tuple(range(72))[::-1]],'dgsky'); s.out('dgsky')
DG_TR=((40.35,10.15),(41.95,8.72))
def dg_trail():
    """전시 구역의 짙은 올리브빛 테라초 바닥과, 보는 이의 자리에서 언덕으로 나란히 이어지는 사람과 개의 황동 발자국"""
    b=NB(); b.box(36.21,53.99,.0,YC-.012,.0195,.0212,'dgfloor'); b.out('dgfloor',smooth=False); b=NB()
    def poly(P,o,a,sx=1.,k=1.): c,s=math.cos(a)*k,math.sin(a)*k; b.prism([(o[0]+x*c-y*sx*s,o[1]+x*s+y*sx*c) for x,y in(P if sx>0 else P[::-1])],.0205,.0220,'dgbrs')
    el=lambda x,y,rx,ry,t=0.,n=18:[(x+rx*math.cos(q)*math.cos(t)-ry*math.sin(q)*math.sin(t),y+rx*math.cos(q)*math.sin(t)+ry*math.sin(q)*math.cos(t)) for q in np.arange(n)*TAU/n]
    sole=[tuple(p) for p in dg_cr([(.150,.004),(.138,.036),(.085,.050),(.020,.040),(-.030,.030),(-.030,-.026),(.025,-.034),(.085,-.044),(.135,-.032)],6)]; heel=[tuple(p) for p in dg_cr([(-.052,.029),(-.105,.033),(-.138,.018),(-.142,-.012),(-.112,-.031),(-.052,-.026)],6)]; pad=[tuple(p) for p in dg_cr([(.030,.0),(.012,.030),(-.022,.044),(-.036,.022),(-.026,.0),(-.036,-.022),(-.022,-.044),(.012,-.030)],6)]
    a0,a1=np.array(DG_TR[0]),np.array(DG_TR[1]); a=math.atan2(*(a1-a0)[::-1]); t=(a1-a0)/np.linalg.norm(a1-a0); n_=np.array([-t[1],t[0]]); LN=np.linalg.norm(a1-a0)
    for i,s_ in enumerate(np.arange(.17,LN-.12,.50)): e=1 if i%2 else -1; p=a0+t*s_+n_*(-.30+e*.095); poly(sole,p,a-e*.09,-e,1.12); poly(heel,p,a-e*.09,-e,1.12)
    for i,s_ in enumerate(np.arange(.10,LN-.08,.30)):
        e=1 if i%2 else -1; p=a0+t*(s_+.03*e)+n_*(.30+e*.080); poly(pad,p,a,1.,1.45); [poly(el(x,y,.019,.0125,q),p,a,1.,1.45) for x,y,q in((.052,.018,.1),(.052,-.018,-.1),(.022,.050,.35),(.022,-.050,-.35))]
    b.out('dgtrail',smooth=False)
def dg_cat(a,b,L,n=33,zf=.02):
    """길이 L 인 줄이 두 점 사이에 늘어진 모양"""
    d=b[0]-a[0]; h=b[1]-a[1]; D=math.hypot(d,h); t=np.linspace(0,1,n)
    if L<=D*1.0008: return a+(b-a)*t[:,None]
    r=math.sqrt(max(L*L-h*h,1e-9))/abs(d); lo,hi=1e-4,30.
    for _ in range(60):
        m=(lo+hi)/2; lo,hi=(m,hi) if math.sinh(m)/m<r else (lo,m)
    k=abs(d)/2/lo; x0=abs(d)/2-k*math.asinh(h/(2*k*math.sinh(lo))); X=abs(d)*t; Z=k*(np.cosh((X-x0)/k)-math.cosh(x0/k)); return np.stack([a[0]+np.sign(d)*X,np.maximum(a[1]+Z,zf)],1)
def dg_neck(P): I_=DG_I; a=P[I_['n0']]*.35+P[I_['n1']]*.65; b=P[I_['t0']]*.72+P[I_['h9']]*.28; return a,b
DG_HAND=DG_MAN[2]+(0,-.01)
def dg_len(): return max(np.linalg.norm((dg_neck(dg_pose(x))[1]-DG_HAND)) for x in np.arange(0,12,.1))*1.003
def room2(R):
    cam=LABS[2][1]; D=DG_M; dg_mats(); mat('epis_dgsky','#f3f7f4',.6,emit=3.2).cycles.emission_sampling='NONE'; pbr('epis_dgcurb','white_maple_veneer',1.3,tint='#f3e2c2',rough=.9,bump=.3,val=1.05,sat=.85)
    for k,(t,v) in enumerate((('#f6e8cf',1.06),('#efdfc2',1.0),('#e6d3b2',.95))): m=pbr(f'epis_dgrib{k}','white_maple_veneer',1.6,tint=t,rough=.95,bump=.25,val=v,sat=.8,rot=PI/2)
    pbr('epis_dgdeck','smoked_walnut_veneer',1.4,tint='#8a7a5a',rough=1.,bump=.3,val=.9,sat=.6); picture('dgfloor','grain',2.3,.13,.36,.6,.45,'#66675a','r'); m=mat('epis_dgbrs','#e6c88c',.36,.82)
    dg_wall(); dg_turf(cam); dg_canopy(R); tx,ty,ts,tr=DG_TREE; tz=float(dg_ground(np.array([tx]),np.array([ty]),dg_sd([tx],[ty],dg_edge()))[0]); dg_tree(R,tx,ty,tz-.03,ts,tr)
    # 띠 두 줄: 개는 모양이 바뀌고 사람은 머문다
    mi=('dgash','dgedge','dgochre'); w=DGBand(dg_pose(0.),DG_KD,'dgdog',mi=mi); o=ob(w.me,'dgdog',D)
    last={}
    def fd(t):
        x=round(I.lt(t,12),5)
        if last.get('d')!=x: last['d']=x; w.set(dg_pose(x),dg_side(x)); bpy.context.view_layer.update()      # 같은 시각이면 다시 만들지 않는다. update: 움직인 뒤의 테두리 상자로 속도와 영역을 재게
        return I4
    anim(o,fd); ob(DGBand(DG_MAN[::-1],DG_KM[::-1],'dgman',mi=mi).me,'dgman',D)
    # 목걸이와 이름표, 붉은 줄
    toL=lambda p,d=0.:Vector(((p[0]-.85)*DG_S,-d,p[1]*DG_S+.030)); hl=.5; dp=.142; n=80; a=np.arange(n)*TAU/n; sq=lambda c,e:np.sign(c)*np.abs(c)**e; e_=.42; b=NB(); rg=[(0,-.040),(.010,-.044),(.013,-.040),(.013,.040),(.010,.044),(0,.040)]; Q=np.stack([np.stack([(hl+r)*sq(np.cos(a),e_),(dp+r)*sq(np.sin(a),e_),np.full(n,z)],1) for r,z in rg],1); b.grid(Q,'dgred',wu=True,wv=True); o=b.out('dgcollar',sharp=35)
    def fc(t):
        p,q=dg_neck(dg_pose(I.lt(t,12))); c=toL((p+q)/2); d=(toL(q)-toL(p)); l=d.length/2+.036; x=d.normalized(); z=Vector((0,-1,0)).cross(x).normalized(); y=z.cross(x); return D@T4(c)@Matrix((x,y,z)).transposed().to_4x4()@SC(l/hl,1,1)
    anim(o,fc); b=NB(); b.lathe((0,0,-.0),[(.0,-.004),(.056,-.004),(.060,-.002),(.060,.002),(.056,.004),(.0,.004)],'dgbrs',40); b.L=T4((0,.070,0)); q=np.linspace(0,TAU,25); b.tube(np.stack([.016*np.cos(q),.016*np.sin(q),0*q],1),.0035,'brass',8,False); b.L=None; o=b.out('dgtag',smooth=False)
    def ft(t): p,q=dg_neck(dg_pose(I.lt(t,12))); return D@T4(toL(q,dp+.018)+Vector((-.030,0,-.125)))@RX(PI/2)
    anim(o,ft); L=dg_len(); n=33; m=10
    def cord(x): 
        q=dg_neck(dg_pose(x))[1]+(-.02,-.01); C=dg_cat(q,DG_HAND,L); d=-.150+0*C[:,0]; d[-3:]=(-.146,-.142,-.138); P=np.array([tuple(toL(c,e)) for c,e in zip(C,d)]); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; N1=np.cross(T,(0,1,0)); N1/=np.linalg.norm(N1,axis=1,keepdims=True)+1e-9; N2=np.cross(T,N1); f=np.arange(m)*TAU/m; return (P[:,None]+.0175*(np.cos(f)[None,:,None]*N1[:,None]+np.sin(f)[None,:,None]*N2[:,None])).reshape(-1,3)
    b=NB(); b.grid(cord(0.).reshape(n,m,3),'dgcord',wv=True,uv=np.stack([np.repeat(np.linspace(0,L*DG_S,n),m),np.tile(np.arange(m)/m,n)],1)); me=b.mesh('dgcord',True,180); o=ob(me,'dgcord')
    o.matrix_world=CUR.F@D
    def fr(t):
        x=round(I.lt(t,12),5)
        if last.get('c')==x: return I4
        last['c']=x; me.vertices.foreach_set('co',cord(x).astype('f4').ravel()); me.update(); me.update_tag(); return I4
    anim(o,fr); g_=(DG_MAN[3]-DG_MAN[1]); ga=math.atan2(g_[1],g_[0]); b=NB(); rg=[(0,-.034),(.007,-.037),(.010,-.034),(.010,.034),(.007,.037),(0,.034)]; Q=np.stack([np.stack([(.037+r)*sq(np.cos(a),e_),(.124+r)*sq(np.sin(a),e_),np.full(80,z)],1) for r,z in rg],1); b.L=T4(toL(DG_MAN[2]))@RY(PI/2-ga); b.grid(Q,'dgred',wu=True,wv=True); b.L=None; b.out('dgcuff',D,sharp=35)      # 손목에 찬 가죽 띠
    dg_trail()
    # 빛
    W=lambda x,y,z:tuple(D@Vector((x,y,z))); dr=lambda x,y,z:tuple(D.to_3x3()@Vector((x,y,z)))
    key(W(-1.6,-2.6,3.6),2.2,1.0,520,dr(.30,.75,-.95),(1,.955,.885),False,.45); key(W(2.6,1.7,3.35),2.2,.6,280,dr(-.35,-.65,-1),(1,.94,.86),False,.45); day((45.2,5.4,4.0),9.,6.,760,(0,0,-1)); day((DG_OC[0],DG_OC[1],4.6),2.6,2.6,520,(-.12,-.1,-1)); wash((45.,5.6,3.0),12.,8.,190,(0,0,1),(1,.95,.88),'int'); wash((45.,5.6,3.0),12.,8.,60,(0,0,1),(1,.88,.72),'glow')
    A_=dg_cr([(40.6,5.2),(41.5,7.4),(43.2,9.0),(45.2,9.85),(46.0,10.05)],8,False); rail(R,[tuple(p) for p in A_],3.86,[W(2.1,0,.6),W(1.5,0,1.7),W(.3,0,.8),W(-.5,0,1.2),W(-1.6,0,.6),(48.7,8.6,1.6)],190,27)
# ================= 조립 =================
ROOMS=(0,1,2)
def hold(R,k,old):
    """방 k 의 동작은 카메라가 그 방에 있을 때만 움직인다. 문 너머로 보이는 다른 방은 쉬는 자세"""
    Fi=R.F.inverted(); cam=lambda:bpy.context.scene.camera; here=lambda:cam() is not None and sum((Fi@cam().location).x>x for x in R.PX)==k
    for q in set(I.ANIM)-old: kind,B,a=I.ANIM[q]; I.ANIM[q]=(kind,B,(lambda t,g=a[0]:g(t if here() else I.T0),))
def build(R):
    global CUR
    CUR=R; kmats(); shell_(R)
    for i,f in enumerate((room0,room1,room2)):
        if i in ROOMS: n=set(I.ANIM); f(R); hold(R,i,n)
