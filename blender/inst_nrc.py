"""경제·인문사회연구회(NRC) A동 8층: 협동연구부 / 성과확산부 / 전략기획부. 배치와 사물은 창작.
  협동연구부 · 스물여섯 갈래가 한 그루로: 스물여섯 석재 북자리에서 시작한 금속 갈래가 바닥을 타고 모여 줄기로 꼬이고, 천장에서 은행잎으로 퍼진다(소관 연구기관 26곳)
  성과확산부 · 날아오르는 보고서: 펼친 큰 책에서 낱장과 책이 소용돌이로 날아오른다. 뒤는 책가도를 본뜬 서가
  전략기획부 · 다섯 의제를 짚는 해시계: 앙부일구 안면에 다섯 갈래 의제(정치행정, 혁신경제, 균형성장, 기본사회, 외교안보)의 상감이 박혀 있고, 바늘 그림자가 하나씩 짚으면 그 자리에서 나온 금속선이 앞의 표석까지 밝아진다. 뒤는 석판을 겹겹이 쌓은 일월오봉, 오른쪽은 발간물 독서대, 위는 부챗살 서까래
층 좌표: x=0 앞면 격자 유리, y=0 창, y=19.6 안쪽 벽. 그림은 tex_nrc.py. 움직임은 방마다 정한 주기(ACT: 10, 10, 12초)로 되풀이되어 이음매가 없다
동작: 협동연구부는 바닥 상감 26줄의 빛이 줄기로 모여 잎까지 번지고, 성과확산부는 책장이 넘어가며 낱장이 물결을 따라 흐르고, 전략기획부는 해 조명을 따라 바늘 그림자가 다섯 상감을 차례로 짚고 바닥의 다섯 줄이 이어받는다"""
from real import *
LABS=[('coop',(4.3,12.5,1.56),(10.6,6.35,1.90),20),('spread',(22.3,12.5,1.56),(28.6,6.35,2.02),20),('vision',(39.5,12.5,1.58),(46.0,6.9,1.66),20)]
ACT={0:10,1:10,2:12}                                              # 동작 한 바퀴(초)
WM=(1,.955,.895)                                                   # 전시 조명 색
T4=Matrix.Translation; R4=Matrix.Rotation; TAU=2*math.pi; LOOP=10.
CH,CHD,LED='nrc_ch','nrc_chd','nrc_led'
YA,YB=11.2,14.8                                                   # 통로 양옆 보
# ================= 메시 도구 =================
class NB:
    """넘파이 메시 빌더: 큰 격자와 관을 빠르게 만든다"""
    def __init__(s): s.V=[];s.F=[];s.MI=[];s.U=[];s.ms=[];s.n=0
    def add(s,V,F,m,uv=None):
        V=np.asarray(V,'f8').reshape(-1,3); F=np.asarray(F,'i8')
        if m not in s.ms: s.ms.append(m)
        s.V.append(V); s.F.append(F+s.n); s.MI.append(np.full(len(F),s.ms.index(m),'i4')); s.U.append(np.zeros((F.size,2)) if uv is None else np.asarray(uv,'f8')[F.ravel()]); s.n+=len(V)
    def grid(s,P,m,wu=False,wv=False,uv=None,flip=False):
        """P: (nu,nv,3) 점 격자"""
        a,b,_=P.shape; i,j=np.meshgrid(np.arange(a if wu else a-1),np.arange(b if wv else b-1),indexing='ij'); i,j=i.ravel(),j.ravel(); q=lambda i,j:(i%a)*b+j%b
        F=np.stack([q(i,j),q(i+1,j),q(i+1,j+1),q(i,j+1)],1); s.add(P.reshape(-1,3),F[:,::-1] if flip else F,m,uv)
    def tube(s,P,r,m,n=8,cap=True,us=None):
        """us: 고리마다의 값(빛이 흐르는 순서). UV 의 u 로 들어간다"""
        P=np.asarray(P,'f8'); K=len(P); r=np.broadcast_to(np.asarray(r,'f8'),(K,)); d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-12
        u=np.cross(d[0],(0,0,1.)); u=u if np.linalg.norm(u)>1e-3 else np.array([1.,0,0]); a=np.arange(n)*TAU/n; c,q=np.cos(a),np.sin(a); O=np.empty((K,n,3))
        for i in range(K): u=u-d[i]*(u@d[i]); u/=np.linalg.norm(u)+1e-12; w=np.cross(d[i],u); O[i]=P[i]+r[i]*(c[:,None]*u+q[:,None]*w)
        s.grid(O,m,wv=True,uv=None if us is None else np.stack([np.repeat(np.asarray(us,'f8'),n),np.zeros(K*n)],1)); q=None if us is None else np.full((n,2),-9.)
        if cap: s.add(O[0],[np.arange(n)[::-1]],m,q); s.add(O[-1],[np.arange(n)],m,q)
    def log(s,p0,p1,r,m,n=20,seed=0.):
        """통나무: 결이 길이를 따라가도록 UV 를 준다(u=둘레, v=길이, 미터)"""
        p0,p1=np.asarray(p0,'f8'),np.asarray(p1,'f8'); d=p1-p0; L=np.linalg.norm(d); d/=L; u=np.cross(d,(0,0,1.)); u/=np.linalg.norm(u); w=np.cross(d,u); a=np.linspace(0,TAU,n+1); K=max(2,int(L/.5)+1); t=np.linspace(0,L,K); O=p0+d*t[:,None,None]+r*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*w); s.grid(O,m,uv=np.stack(np.broadcast_arrays(a[None]*r+seed*.731,t[:,None]+seed*1.37),-1).reshape(-1,2))
    def lathe(s,c,prof,m,n=48,rf=None):
        """prof: (r,z) 목록. rf(각)=반지름 배율"""
        a=np.arange(n)*TAU/n; k=np.ones(n) if rf is None else rf(a); P=np.stack([np.stack([c[0]+r*k*np.cos(a),c[1]+r*k*np.sin(a),np.full(n,c[2]+z)],-1) for r,z in prof],1); s.grid(P,m,wu=True)
    def out(s,R,name,smooth=True,glow=False,L=None,sharp=38,bevel=0):
        me=s.mesh(name,smooth,sharp); return put(R,me,name,L,glow,bevel)
    def mesh(s,name,smooth=True,sharp=38):
        V=np.concatenate(s.V); me=bpy.data.meshes.new('nrc_'+name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype('f4').ravel()); L=np.concatenate([f.ravel() for f in s.F]); T=np.concatenate([np.full(len(f),f.shape[1]) for f in s.F])
        me.loops.add(len(L)); me.loops.foreach_set('vertex_index',L.astype('i4')); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start',np.concatenate([[0],np.cumsum(T)[:-1]]).astype('i4')); me.polygons.foreach_set('material_index',np.concatenate(s.MI)); me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.concatenate(s.U).astype('f4').ravel())
        for m in s.ms: me.materials.append(M[m])
        me.update(calc_edges=True); me.validate()
        if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(sharp))
        return me
def put(R,me,name,L=None,glow=False,bevel=0):
    o=bpy.data.objects.new('nrc_'+name,me); bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@(L or Matrix())
    if glow: o['lg']='glow'
    if bevel: q=o.modifiers.new('b','BEVEL'); q.width=bevel; q.segments=2; q.limit_method='ANGLE'
    return o
def spl(P,n=10):
    """점을 지나는 부드러운 곡선"""
    P=np.asarray(P,'f8'); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); t=(np.arange(n)/n)[:,None]; o=[]
    for i in range(1,len(Q)-2): a,b,c,d=Q[i-1:i+3]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.vstack(o+[P[-1:]])
def frame3(p,x,z):
    """원점 p, 앞 방향 x, 위쪽 z 로 만든 행렬"""
    x=Vector(x).normalized(); y=Vector(z).cross(x).normalized(); z=x.cross(y); return Matrix(((x[0],y[0],z[0],p[0]),(x[1],y[1],z[1],p[1]),(x[2],y[2],z[2],p[2]),(0,0,0,1)))
def ring(cx,cy,r,n=96,z=0.,a0=0.,a1=TAU,ry=None): a=np.linspace(a0,a1,n+1); return np.stack([cx+r*np.cos(a),cy+(ry or r)*np.sin(a),np.full(n+1,z)],1)
def band(b,cx,cy,r0,r1,z0,z1,m,n=128,a0=0.,a1=TAU,k=1.):
    """원호 띠(사각 단면). k: y 반지름 배율"""
    a=np.linspace(a0,a1,n+1); f=lambda r,z:np.stack([cx+r*np.cos(a),cy+k*r*np.sin(a),np.full(n+1,z)],1); b.grid(np.stack([f(r0,z0),f(r1,z0),f(r1,z1),f(r0,z1)],1),m,wv=True)
    if a1-a0<TAU-1e-6:
        for i,fl in((0,1),(n,-1)): b.add([f(r,z)[i] for r,z in((r0,z0),(r1,z0),(r1,z1),(r0,z1))],[[0,1,2,3][::fl]],m)
def strip(b,P,w,z,m,us=None):
    """바닥에 박은 금속선: 폭이 있는 얇은 띠"""
    P=np.asarray(P)[:,:2]; d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; n=np.stack([-d[:,1],d[:,0]],1); w=np.broadcast_to(np.asarray(w,'f8'),(len(P),))[:,None]; f=lambda q:np.column_stack([q,np.full(len(q),z)]); b.grid(np.stack([f(P-n*w/2),f(P+n*w/2)],1),m,uv=None if us is None else np.stack([np.repeat(us,2),np.zeros(2*len(P))],1))
def wash(R,x,y,z,w,h,e,up=False,k=.05):
    """간접 조명: 거의 일반 조명이라 밤에는 잦아든다. k 는 밤에도 남길 몫"""
    o=R.light(x,y,z,w,h,e*(1-k)*1.02,WM)
    if up: o.matrix_world=o.matrix_world@R4(math.pi,4,'X')
    if k: R.glow(x,y,z,w,h,e*k,WM,up=up)
def env(R,x,y,z,w,h,e,g='day',col=(1,1,1)):
    """한 시간대에만 있는 하늘빛 채움(천창과 창에서 번져 드는 빛). 다른 시간대에는 꺼진다"""
    o=R.light(x,y,z,w,h,e,col); o['lg']='env_'+g; return o
wave=lambda t,ph=0.,k=1:math.sin(TAU*k*t/LOOP+ph)
FLOW=[None]
def flowgroup():
    """빛의 물결: s(0 바닥 바깥 → 1 잎 끝) 자리를 앞이 또렷하고 뒤가 긴 빛이 지나간다. C 값 하나로 모든 재질이 함께 움직인다"""
    g=bpy.data.node_groups.new('nrc_flow','ShaderNodeTree'); g.interface.new_socket('s',in_out='INPUT',socket_type='NodeSocketFloat'); g.interface.new_socket('k',in_out='OUTPUT',socket_type='NodeSocketFloat'); N=NT(g); c=N.n('ShaderNodeValue'); d=N.math('SUBTRACT',c.outputs[0],N.n('NodeGroupInput').outputs[0])
    f=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=d,From_Min=-.03,From_Max=.03).outputs[0]; k=N.math('MULTIPLY',f,N.math('EXPONENT',N.math('MULTIPLY',N.math('MAXIMUM',d,0),-1/.10))); g.links.new(k,N.n('NodeGroupOutput').inputs[0]); FLOW[0]=(g,c.outputs[0])
def flow(m,s,e0,e1,col=None):
    """재질 m 의 발광 세기 = e0 + e1 x 물결. s: 노드 소켓을 주는 함수"""
    T=M[m].node_tree; N=NT(T); p=[n for n in T.nodes if n.type=='BSDF_PRINCIPLED'][0]; q=N.n('ShaderNodeGroup'); q.node_tree=FLOW[0][0]; T.links.new(s(N),q.inputs[0]); T.links.new(N.math('ADD',e0,N.math('MULTIPLY',q.outputs[0],e1)),p.inputs['Emission Strength'])
    if col: p.inputs['Emission Color'].default_value=hexc(col)
def quiet(*ms):
    """빛나는 작은 면이 아주 많은 재질: 광원 목록에서 뺀다(되비침으로만 밝힌다)"""
    for k in ms: M[k].cycles.emission_sampling='NONE'
# ================= 재질 =================
def stone(name,f,scale,tint=None,rough=1.,val=1.,sat=1.,slab=None,coat=0,gam=1.,bump=.15,emit=0,spread=.10,jc='#4a4236',jw=.0016,oy=0.,spec=.5):
    """석재: 판마다 무늬 자리와 밝기가 다르다. slab=(가로,세로) 바닥판과 줄눈, 없으면 떨어진 조각(판재 한 장)마다"""
    m=mat(name,'#ffffff',.5,coat=coat,spec=spec); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; J=None
    if slab:
        q=N.n('ShaderNodeSeparateXYZ',i0=o); yy=N.math('SUBTRACT',q.outputs[1],oy); row=N.math('FLOOR',N.math('DIVIDE',yy,slab[1])); fx=N.math('ADD',N.math('DIVIDE',q.outputs[0],slab[0]),N.math('MULTIPLY',N.math('MODULO',row,2),.5)); fy=N.math('DIVIDE',yy,slab[1])
        rn=N.n('ShaderNodeTexWhiteNoise',{'noise_dimensions':'3D'},Vector=N.n('ShaderNodeCombineXYZ',i0=N.math('FLOOR',fx),i1=row).outputs[0]); e=lambda v,s:N.math('GREATER_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',v),.5)),.5-jw/s); J=N.math('MAXIMUM',e(fx,slab[0]),e(fy,slab[1]))
    else: rn=N.n('ShaderNodeTexWhiteNoise',{'noise_dimensions':'1D'},W=N.math('MULTIPLY',N.n('ShaderNodeNewGeometry').outputs['Random Per Island'],91.7))
    v=N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=o,i1=N.n('ShaderNodeVectorMath',{'operation':'SCALE'},i0=rn.outputs['Color'],Scale=23.).outputs[0]).outputs[0]; mp=N.n('ShaderNodeMapping',Vector=v,Scale=(1/scale,)*3).outputs[0]
    def im(s,cs): x=N.n('ShaderNodeTexImage',{'projection':'BOX','projection_blend':.12},Vector=mp); x.image=bpy.data.images.load(f'{I.TX}nrc_{f}_{s}.jpg',check_existing=True); x.image.colorspace_settings.name=cs; return x.outputs[0]
    c=im('c','sRGB'); c=N.n('ShaderNodeGamma',Color=c,Gamma=gam).outputs[0] if gam!=1 else c; c=N.n('ShaderNodeHueSaturation',Saturation=sat,Value=N.math('MULTIPLY',val,N.math('ADD',1-spread/2,N.math('MULTIPLY',rn.outputs['Value'],spread))),Color=c).outputs[0]
    if tint: c=N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=1,i6=c,i7=hexc(tint)).outputs[2]
    r=N.math('MULTIPLY',im('r','Non-Color'),rough)
    if J: c=N.mix(J,c,hexc(jc)); r=N.math('ADD',r,N.math('MULTIPLY',J,.5))
    N.t.links.new(c,p.inputs['Base Color']); N.t.links.new(r,p.inputs['Roughness'])
    if bump: N.t.links.new(N.n('ShaderNodeBump',Strength=bump,Distance=.004,Height=im('h','Non-Color')).outputs[0],p.inputs['Normal'])
    if emit: N.t.links.new(c,p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=emit
    return m
def metal(name,col,rough=.24,var=.12,sc=6,stretch=(1,1,1),aniso=0,coat=0,met=1.):
    """얼룩과 결이 있는 금속"""
    m=mat(name,col,rough,met,coat=coat); N,p=nt(m); v=N.n('ShaderNodeMapping',Vector=N.n('ShaderNodeTexCoord').outputs['Object'],Scale=stretch).outputs[0]; a=N.noise(v,sc,6,.62); b=N.noise(v,sc*9,3,.6); q=N.math('ADD',N.math('MULTIPLY',a,.65),N.math('MULTIPLY',b,.35)); N.t.links.new(N.math('ADD',rough-var/2,N.math('MULTIPLY',q,var)),p.inputs['Roughness']); c=hexc(col)
    N.t.links.new(N.mix(a,tuple(x*.82 for x in c[:3])+(1,),tuple(min(1,x*1.12) for x in c[:3])+(1,)),p.inputs['Base Color']); p.inputs['Anisotropic'].default_value=aniso; return m
def thin(name,col,trans=.5,rough=.45,tex=None,rib=0,vary=.12,tcol=None,emit=0,edge=None):
    """얇은 재료(잎, 종이): 앞면 반사 + 빛 비침"""
    m=bpy.data.materials.new(name); M[name]=m; m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); g=N.n('ShaderNodeNewGeometry').outputs['Random Per Island']; oi=N.n('ShaderNodeObjectInfo').outputs['Random']; rn=N.math('FRACT',N.math('ADD',g,oi)); uv=N.n('ShaderNodeUVMap').outputs[0]
    if tex:                                                       # 뒤에서 보아도 글이 뒤집히지 않게 칸(가로 4) 안에서 좌우를 바꾼다
        q=N.n('ShaderNodeSeparateXYZ',i0=uv); x=N.math('MULTIPLY',q.outputs[0],4); f=N.math('FRACT',x); bf=N.n('ShaderNodeNewGeometry').outputs['Backfacing']; f=N.math('ADD',N.math('MULTIPLY',f,N.math('SUBTRACT',1,N.math('MULTIPLY',bf,2))),bf); t=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeCombineXYZ',i0=N.math('DIVIDE',N.math('ADD',N.math('FLOOR',x),f),4),i1=q.outputs[1]).outputs[0]); t.image=bpy.data.images.load(I.TX+tex+'.jpg',check_existing=True); c=t.outputs[0]
    else: c=hexc(col) if not edge else N.mix(N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=N.n('ShaderNodeSeparateXYZ',i0=uv).outputs[1],From_Min=.12,From_Max=1.).outputs[0],hexc(col),hexc(edge))
    c=N.n('ShaderNodeHueSaturation',Hue=N.math('ADD',.5-vary*.1,N.math('MULTIPLY',rn,vary*.2)),Value=N.math('ADD',1-vary,N.math('MULTIPLY',rn,vary*2)),Color=c).outputs[0]; kw={}
    if rib: s=N.math('SINE',N.math('MULTIPLY',N.n('ShaderNodeSeparateXYZ',i0=uv).outputs[0],rib)); kw['Normal']=N.n('ShaderNodeBump',Strength=.7,Distance=.0015,Height=s).outputs[0]; c=N.n('ShaderNodeHueSaturation',Value=N.math('ADD',.89,N.math('MULTIPLY',s,.11)),Color=c).outputs[0]
    pr=N.n('ShaderNodeBsdfPrincipled',Base_Color=c,Roughness=rough,**kw); tl=N.n('ShaderNodeBsdfTranslucent',Color=N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=1,i6=c,i7=hexc(tcol or '#ffffff')).outputs[2],**kw)
    if emit: T.links.new(c,pr.inputs['Emission Color']); pr.inputs['Emission Strength'].default_value=emit
    N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeMixShader',i0=trans,i1=pr.outputs[0],i2=tl.outputs[0]).outputs[0]); return m
def clear(name,tint,refl,k):
    m=bpy.data.materials.new(name); M[name]=m; m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); f=N.math('ADD',N.math('MULTIPLY',N.math('POWER',N.n('ShaderNodeLayerWeight',Blend=.2).outputs['Facing'],4),k),refl)
    N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeMixShader',i0=f,i1=N.n('ShaderNodeBsdfTransparent',Color=hexc(tint)).outputs[0],i2=N.n('ShaderNodeBsdfGlossy',Color=(.93,.96,1,1),Roughness=.0).outputs[0]).outputs[0]); return m
def uvwood(name,tex,scale,tint,rough,val,sat,coat=0,bump=.4):
    """결이 UV 의 v 방향을 따라가는 나무(통널, 서까래)"""
    m=mat(name,'#ffffff',.5,coat=coat); N,p=nt(m); mp=N.n('ShaderNodeMapping',Vector=N.n('ShaderNodeUVMap').outputs[0],Scale=(1/scale,)*3).outputs[0]
    def im(s,cs): x=N.n('ShaderNodeTexImage',Vector=mp); x.image=bpy.data.images.load(f'{PH}tex/{tex}_{s}.jpg',check_existing=True); x.image.colorspace_settings.name=cs; return x.outputs[0]
    c=N.n('ShaderNodeHueSaturation',Saturation=sat,Value=val,Color=im('diff','sRGB')).outputs[0]; N.t.links.new(N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=1,i6=c,i7=hexc(tint)).outputs[2],p.inputs['Base Color']); N.t.links.new(N.math('MULTIPLY',im('rough','Non-Color'),rough),p.inputs['Roughness']); N.t.links.new(N.n('ShaderNodeBump',Strength=bump,Distance=.003,Height=N.n('ShaderNodeSeparateColor',i0=im('nor','Non-Color')).outputs[1]).outputs[0],p.inputs['Normal']); return m
def leather():
    """북에 메운 소가죽: 얼룩과 잔주름"""
    m=mat('nrc_hide','#dcc294',.5); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; a=N.noise(o,5,6,.62); b=N.noise(o,38,4,.6); N.t.links.new(N.mix(N.math('ADD',N.math('MULTIPLY',a,.75),N.math('MULTIPLY',b,.25)),hexc('#b98d57'),hexc('#efdcb8')),p.inputs['Base Color']); N.t.links.new(N.math('ADD',.36,N.math('MULTIPLY',b,.3)),p.inputs['Roughness'])
    x=N.n('ShaderNodeTexImage',{'projection':'BOX','projection_blend':.2},Vector=N.n('ShaderNodeMapping',Vector=o,Scale=(4,4,4)).outputs[0]); x.image=bpy.data.images.load(PH+'tex/brown_leather_nor.jpg',check_existing=True); x.image.colorspace_settings.name='Non-Color'; N.t.links.new(N.n('ShaderNodeBump',Strength=.35,Distance=.0015,Height=N.n('ShaderNodeSeparateColor',i0=x.outputs[0]).outputs[1]).outputs[0],p.inputs['Normal'])
def mats():
    flowgroup(); stone('nrc_trav','trav',2.2,rough=1.,val=1.06,sat=.62,bump=.25); stone('nrc_carve','trav',2.6,rough=1.15,val=1.08,sat=.6,bump=.2,spread=0); stone('nrc_navy','navy',2.0,tint='#6f90d6',rough=.9,val=1.15,gam=1.2,sat=1.1,bump=0,coat=.3); stone('nrc_onyx','onyx',2.4,rough=.8,emit=.55,sat=1.1,tint='#ffe9cb',bump=0); stone('nrc_ronyx','red',2.6,rough=.7,emit=.75,sat=1.15,gam=1.25,bump=0); stone('nrc_trav2','trav',1.6,tint='#b7ab98',val=1.0,sat=.5,bump=.3)
    stone('nrc_fivo','ivo',2.6,rough=.8,val=.98,sat=.65,slab=(1.5,1.5),bump=.05,coat=.15,spread=.12); stone('nrc_ftrav','trav',2.4,rough=.62,val=1.0,sat=.62,slab=(1.8,.9),bump=.08,spread=.16); stone('nrc_fnavy','navy',2.6,tint='#5a78bd',rough=1.5,val=.9,gam=1.35,sat=1.15,slab=(1.5,1.5),bump=0,coat=.0,spread=.25); stone('nrc_pnavy','navy',1.7,tint='#6d8ddb',rough=.55,val=1.25,gam=1.25,sat=1.2,slab=(1.65,1.1),bump=0,spread=.45,jc='#b89a68',jw=.0042,oy=11.35,spec=.32); stone('nrc_disc','navy',3.2,tint='#4c69ab',rough=.22,val=.5,gam=1.6,sat=1.1,bump=0,coat=.6)
    stone('nrc_bowl','ivo',2.2,rough=1.1,val=.64,sat=.7,bump=0,coat=.10)
    leather(); uvwood('nrc_wal','walnut_veneer',.55,'#7a4630',.62,1.25,.9,coat=.55); uvwood('nrc_raf','white_oak_veneer',1.05,'#ecd2a8',.95,1.55,.85,bump=.6)
    for k,c in(('nrc_fab','#2b4a8c'),('nrc_fabr','#a32c26')): pbr(k,'poly_wool_herringbone',.22,sat=0,val=2.3,tint=c,bump=3.); q=M[k].node_tree.nodes['Principled BSDF']; q.inputs['Sheen Weight'].default_value=.3; q.inputs['Roughness'].links and M[k].node_tree.links.remove(q.inputs['Roughness'].links[0]); q.inputs['Roughness'].default_value=.88
    m=mat('nrc_hon','#ece3d2',.42,coat=.1); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; N.t.links.new(N.mix(N.noise(N.n('ShaderNodeMapping',Vector=o,Scale=(2,2,14)).outputs[0],2.2,5,.6),hexc('#ddd0ba'),hexc('#f4ecde')),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=.08,Distance=.001,Height=N.noise(o,140,3)).outputs[0],p.inputs['Normal'])
    metal(CH,'#d9c3a0',.22,.12); metal(CHD,'#8d7a5e',.34,.16); metal('nrc_brz','#3a3630',.38,.2,4); metal('nrc_chb','#d6c0a0',.3,.1,3,(1,1,40),.4); mat('nrc_gold','#e2c48f',.16,1)
    m=mat('nrc_plas','#f6f0e4',.82); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; N.t.links.new(N.n('ShaderNodeBump',Strength=.12,Distance=.002,Height=N.noise(o,55,4,.6)).outputs[0],p.inputs['Normal']); N.t.links.new(N.mix(N.noise(o,.8,3),hexc('#f1eadc'),hexc('#faf5ea')),p.inputs['Base Color']); pbr('nrc_navyp','white_plaster_02',2.4,bump=.3,val=1.3,sat=0,tint='#1a2c54'); mat('nrc_nlac','#0e1b38',.22,coat=.8); mat('nrc_rlac','#8f1a18',.24,coat=.8); mat('nrc_ilac','#efe6d4',.3,coat=.4); mat('nrc_dark','#12151c',.6)
    for k,c,s in(('nrc_vel','#1d315f',(.35,.5,1,1)),('nrc_velr','#8c1f20',(1,.45,.4,1)),('nrc_veli','#d8cbb4',(1,.95,.85,1))): pbr(k,'velour_velvet',.8,sat=0,val=1.5,tint=c,bump=1.2); q=M[k].node_tree.nodes['Principled BSDF']; q.inputs['Sheen Weight'].default_value=.35; q.inputs['Sheen Tint'].default_value=s
    pbr('nrc_oak','white_oak_veneer',1.8,rough=.9,bump=.2,val=1.85,sat=.5,tint='#f6ecda'); pbr('nrc_rug','wool_boucle',.5,tint='#41588f',bump=2,val=1.6)
    pbr('nrc_rugi','wool_boucle',.5,tint='#efe6d6',bump=2,val=1.25); mat(LED,'#ffead0',.5,emit=5); mat('nrc_halo','#ffdcae',.5,emit=34); mat('nrc_led2','#ffd9a6',.5,emit=4); mat('nrc_ledr','#ff4a2c',.5,emit=5); mat('nrc_core','#ffb45c',.5,emit=9); mat('nrc_white','#fff4e2',.5,emit=2.2)
    thin('nrc_leaf','#d6ac3e',.52,.42,rib=230,tcol='#ffc94e',vary=.16,emit=.1,edge='#fbc84c'); thin('nrc_leafi','#d9b85c',.52,.40,rib=230,tcol='#ffdc86',vary=.12,emit=.1,edge='#fbe3a4'); thin('nrc_leafr','#7c1a16',.4,.38,rib=230,tcol='#ff6a4a',emit=.1,edge='#c23a2c'); metal('nrc_leafg','#efd9ab',.42,.1,20)
    thin('nrc_page','#f5eedd',.42,.7,tex='nrc_page',tcol='#fff0d2',vary=.05,emit=.20); thin('nrc_cover','#ffffff',.0,.35,tex='nrc_cover',vary=.03); thin('nrc_cover1','#ffffff',.0,.35,tex='nrc_cover',vary=.0); thin('nrc_sheer','#f1eadc',.5,.9,vary=0,tcol='#fff6e6')
    N=NT(M['nrc_sheer'].node_tree); o=[n for n in N.t.nodes if n.type=='OUTPUT_MATERIAL'][0]; s=o.inputs[0].links[0].from_socket; N.t.links.new(N.n('ShaderNodeMixShader',i0=.42,i1=s,i2=N.n('ShaderNodeBsdfTransparent').outputs[0]).outputs[0],o.inputs[0])
    clear('nrc_glass','#f4f7f8',.03,.35); mat('nrc_porc','#f2f0ea',.12,coat=.8)
    m=mat('nrc_mir','#27314d',.15,1); N,p=nt(m); N.t.links.new(N.n('ShaderNodeBump',Strength=.05,Distance=.02,Height=N.noise(N.n('ShaderNodeTexCoord').outputs['Object'],.7,2)).outputs[0],p.inputs['Normal'])
    m=mat('nrc_edge','#e9dcc0',.8); N,p=nt(m); z=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']).outputs[2]; q=N.n('ShaderNodeTexWhiteNoise',{'noise_dimensions':'1D'},W=N.math('FLOOR',N.math('MULTIPLY',z,420))).outputs['Value']; N.t.links.new(N.mix(q,hexc('#b9a67f'),hexc('#f4ead2')),p.inputs['Base Color'])
    m=mat('nrc_big','#ffffff',.6); N,p=nt(m); t=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeUVMap').outputs[0]); t.image=bpy.data.images.load(I.TX+'nrc_book.jpg',check_existing=True); N.t.links.new(t.outputs[0],p.inputs['Base Color'])
    skies(); m=mat('nrc_opal','#fff0d6',.25,emit=2,coat=.6); N,p=nt(m); N.t.links.new(N.mix(N.n('ShaderNodeLayerWeight',Blend=.42).outputs['Facing'],hexc('#ffe2ae'),hexc('#f09a45')),p.inputs['Emission Color']); metal('nrc_tree','#d9bd8c',.24,.12); metal('nrc_inl','#d9c3a0',.22,.12)
    for i,c in enumerate(['#1a2c55','#ece3d0','#8f1f1e','#c4aa7c','#0f1830','#dcd3c1','#33507f','#5d1518','#8a8f99','#f3efe6']): mat(f'nrc_b{i}',c,.42,coat=.15)
def skies():
    """천창 뒤 하늘: 시간대마다 따로 켜지는 얇은 발광면을 겹친다. 밤은 짙은 남색"""
    for k,e,c in(('day',.78,('#fff6e6','#e6eefb','#8fb4ea')),('dusk',.62,('#f3b48e','#b98bb0','#46539e')),('dawn',.7,('#ffe0bd','#c9c8e6','#7f9bd6')),('night',.30,('#1c4a94','#0d2f6c','#06183c'))):
        m=bpy.data.materials.new('nrc_sky_'+k); M['nrc_sky_'+k]=m; m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); q=N.n('ShaderNodeVectorMath',{'operation':'LENGTH'},i0=N.n('ShaderNodeVectorMath',{'operation':'DIVIDE'},i0=N.n('ShaderNodeVectorMath',{'operation':'SUBTRACT'},i0=N.n('ShaderNodeTexCoord').outputs['Object'],i1=(TX_,TY_,3.5)).outputs[0],i1=(6.1,4.85,99)).outputs[0]).outputs['Value']
        cl=N.noise(N.n('ShaderNodeTexCoord').outputs['Object'],.55,5,.55); e_=N.math('MULTIPLY',e,N.math('ADD',.72,N.math('MULTIPLY',cl,.56))); N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeAddShader',i0=N.n('ShaderNodeEmission',Color=N.ramp(q,[(0,c[0]),(.55,c[1]),(1,c[2])]),Strength=e_).outputs[0],i1=N.n('ShaderNodeBsdfTransparent').outputs[0]).outputs[0])
    m=mat('nrc_ribn','#000000',.5,emit=1); m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,.60,.27,1); m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=2.3; m.cycles.emission_sampling='NONE'      # 밤에만 보이는 살대 빛
TX_,TY_=11.0,5.75                                                 # 나무 자리
# ================= 층 껍데기 =================
def vault(R,x0,x1):
    """통로 위 상아색 낮은 볼트: 갈빗대와 양옆 간접 조명"""
    b=NB(); a=np.linspace(0,math.pi,25); f=lambda x,o:np.stack([np.full(25,x),13+(1.8-o)*np.cos(a),3.05+(.47-o)*np.sin(a)],1); b.grid(np.stack([f(x0,0),f(x1,0)]),'nrc_plas'); n=max(1,round((x1-x0)/1.8))
    for i in range(n+1):
        x=x0+(x1-x0)*i/n; w=.055; b.grid(np.stack([f(max(x-w,x0),0),f(max(x-w,x0),.05),f(min(x+w,x1),.05),f(min(x+w,x1),0)]),'nrc_plas')
    b.out(R,'vault',sharp=50); c=R.mb(); l=R.mb()
    for s,y in((1,YA),(-1,YB)):
        c.b(x0,x1,y-.17*s,y+.0*s,2.96,3.6,M['nrc_plas']); c.b(x0,x1,y-.17*s,y+.09*s,2.94,2.965,M['nrc_plas']); c.b(x0,x1,y-.176*s,y-.150*s,2.925,2.96,M[CH]); c.b(x0,x1,y+.075*s,y+.096*s,2.93,3.02,M[CH]); l.b(x0+.05,x1-.05,y+.02*s,y+.05*s,2.97,2.985,M[LED])
        for i in range(3): wash(R,x0+(i+.5)*(x1-x0)/3,y+.12*s,3.03,(x1-x0)/3*.97,.05,5.2*n/3,True,k=0)
    R.out(c,'nrc_beam',.004); R.out(l,'nrc_cove',0,glow=True)
def panels(b,ax,at,u0,u1,z0,z1,w,m,face=-1,th=.028,gap=.006):
    """벽 판재: ax='x' 면은 x=at 에 서고 y 로 이어진다"""
    n=max(1,round((u1-u0)/w)); q=(u1-u0)/n
    for i in range(n):
        a,c=u0+q*i+gap/2,u0+q*(i+1)-gap/2
        if ax=='x': b.b(at,at+face*th,a,c,z0,z1,m)
        else: b.b(a,c,at,at+face*th,z0,z1,m)
def shellN(R):
    PX,END=R.PX,R.END; xs=[.22]+PX+[END]; b=R.mb(); w=R.mb(); g=R.mb(); c=R.mb(); t=R.mb(); l=R.mb()
    for i,(f,r) in enumerate((('nrc_fivo','nrc_pnavy'),('nrc_fnavy','nrc_fivo'),('nrc_ftrav','nrc_pnavy'))):
        x0,x1=xs[i],xs[i+1]; b.b(x0,x1,.12,11.3,0,.02,M[f]); b.b(x0,x1,11.35,14.65,0,.02,M[r]); b.b(x0,x1,14.7,YW,0,.02,M[f])
        for y in(11.3,14.65): b.b(x0,x1,y,y+.05,0,.021,M[CH])
        vault(R,x0+(.32 if i else .06),x1-.32); c.b(x0,x1,YB+.17,YW,3.3,3.36,M['nrc_plas'])                 # 왼쪽 구역 천장
        for x in np.arange(x0+2.2,x1-1,3.4): l.b(x-1.2,x+1.2,17.18,17.24,3.29,3.302,M[LED]); R.light(x,17.2,3.27,2.4,.1,62); R.glow(x,17.2,3.26,2.4,.1,5,WM)
    # 칸막이와 석재 문틀
    for x in PX+[END]:
        last=x==END; w.b(x-.12,x+.12,.35,YA,0,3.6,M['nrc_dark']); panels(w,'x',x-.12,.4,YA,.1,3.6,.95,M['nrc_trav']); w.b(x-.14,x-.12,.4,YA,.02,.1,M[CHD])
        if not last: panels(w,'x',x+.12,.55,YA,.1,3.6,.95,M['nrc_trav'],1); w.b(x+.12,x+.14,.55,YA,.02,.1,M[CHD])
        if last: w.b(x-.12,x+.12,YA,YW,0,3.6,M['nrc_dark']); panels(w,'x',x-.12,YA,YW,.1,3.6,.95,M['nrc_trav']); w.b(x-.14,x-.12,YA,YW,.02,.1,M[CHD]); continue
        for y0,y1 in((YA,YA+.24),(YB-.24,YB)): w.b(x-.32,x+.32,y0,y1,0,2.9,M['nrc_trav'])
        w.b(x-.32,x+.32,YA,YB,2.7,3.6,M['nrc_trav'])
        for y in(YA+.24,YB-.24): s=1 if y<13 else -1; t.b(x-.30,x+.30,y,y+.02*s,.02,2.7,M[CH]); l.b(x-.012,x+.012,y+.02*s,y+.024*s,.1,2.66,M[LED])
        t.b(x-.30,x+.30,YA+.24,YB-.24,2.68,2.7,M[CH]); l.b(x-.012,x+.012,YA+.3,YB-.3,2.676,2.68,M[LED]); R.light(x,13,2.66,.1,2.6,30,rot=0)
        g.b(x-.008,x+.008,YB,YW,.05,3.3,M['nrc_glass']); [t.b(x-.025,x+.025,y-.02,y+.02,0,3.3,M[CHD]) for y in np.linspace(YB+.02,YW-.02,4)]; [t.b(x-.025,x+.025,YB,YW,z-.02,z+.02,M[CHD]) for z in(.04,3.28)]
    sidewall(R,'R'); sidewall(R,'L'); w.b(.22,.28,.1,YA-.16,3.2,3.64,M['nrc_plas']); w.b(.22,.28,YB+.16,YW,3.3,3.64,M['nrc_plas']); q=NB(); a=np.linspace(0,math.pi,25); f=lambda z:np.stack([np.full(25,.27),13+1.8*np.cos(a),z],1); q.grid(np.stack([f(3.05+.47*np.sin(a)),f(np.full(25,3.64))]),'nrc_plas'); q.out(R,'front')
    w.b(.22,END,.1,.95,3.42,3.6,M['nrc_plas']); t.b(.22,END,.93,.955,3.39,3.6,M[CH])
    for x in np.arange(1.5,36,3): wash(R,x,.86,3.40,2.6,.05,16)                                                       # 창벽을 훑는 빛
    R.out(b,'nrc_floor',0); R.out(w,'nrc_wall',.004); R.out(g,'nrc_glassp',0); R.out(c,'nrc_ceil',0); R.out(t,'nrc_trim',.002); R.out(l,'nrc_lines',0,glow=True)
def windows(side):
    """8층 옆 창 [(x0,x1)]. 건물 파일(bld_a)의 목록을 그대로 쓴다"""
    try: import bld_a; return [(q[0],q[1]) for q in bld_a.windows(8,side)]
    except Exception as e: print('bld_a 창 목록 없음',type(e).__name__,e); return [(x,x+.78) for x in np.arange(4.4,52,1.6)]
def sidewall(R,side):
    """두꺼운 석벽에 세로 창. 넓은 벽면은 세로 골판과 위에서 훑는 빛"""
    RS=side=='R'; Y=(lambda d:.50-d) if RS else (lambda d:YW+d); w=R.mb(); t=R.mb(); l=R.mb(); fl=NB(); xs=[.22]+R.PX+[R.END]; W=windows(side); sg=1 if RS else -1; D=.40 if RS else .44; fm='nrc_trav' if RS else 'nrc_nlac'
    for i in range(3):
        x0,x1=xs[i]+(.12 if i else 0),xs[i+1]-.12; V=[(max(a,x0),min(c,x1)) for a,c in W if min(c,x1)-max(a,x0)>.45]; E=[x0]+[q for v in V for q in v]+[x1]
        for a,c in zip(E[::2],E[1::2]):                           # 벽
            if c-a<.03: continue
            if c-a<1.75: w.b(a,c,Y(0),Y(D),.02,3.6,M['nrc_trav']); continue
            w.b(a,c,Y(.045),Y(D),.02,3.6,M['nrc_trav']); w.b(a,a+.14,Y(0),Y(.05),.02,3.6,M['nrc_trav']); w.b(c-.14,c,Y(0),Y(.05),.02,3.6,M['nrc_trav']); w.b(a+.14,c-.14,Y(-.02),Y(.05),.02,.14,M['nrc_navy']); w.b(a+.14,c-.14,Y(-.05),Y(.05),3.28,3.6,M['nrc_plas']); n=max(2,round((c-a-.28)/.115)); pt=(c-a-.28)/n; ph=np.linspace(0,math.pi,9)
            for k in range(n): xc=a+.14+pt*(k+.5); fl.grid(np.stack([np.stack([xc-pt*.46*np.cos(ph),Y(.045)+sg*pt*.46*np.sin(ph),np.full(9,z)],1) for z in(.14,3.28)]),fm)
            l.b(a+.16,c-.16,Y(-.035),Y(-.02),3.265,3.28,M[LED]); m=max(1,round((c-a)/2.6)); [wash(R,a+(c-a)*(k+.5)/m,Y(-.075),3.255,(c-a)/m*.92,.03,28 if RS else 44) for k in range(m)]
        for k,(a,c) in enumerate(V):                              # 창: 금속 테두리, 돌 턱, 머리 간접등, 얇은 커튼
            for x in(a,c-.014): t.b(x,x+.014,Y(-.006),Y(.05),.02,3.5,M[CH])
            big=c-a>1.5; z0,z1=(.12,2.80) if big else (.76,2.80); w.b(a,c,Y(.10),Y(D),.02,z0-.03,M['nrc_navy']); w.b(a+.014,c-.014,Y(-.03),Y(D),z0-.03,z0,M['nrc_trav']); w.b(a,c,Y(.10),Y(D),z1,3.6,M['nrc_plas']); t.b(a,c,Y(.085),Y(.10),z1-.012,z1+.012,M[CH]); l.b(a+.05,c-.05,Y(.06),Y(.09),z1+.03,z1+.04,M[LED]); RS and wash(R,(a+c)/2,Y(.05),z1+.06,(c-a)*.85,.05,5.4,True,k=0)
            if c-a>1.5: curtain(R,a+.03,a+.75,k+3,Y(.16),z0,z1); curtain(R,c-.95,c-.03,k+9,Y(.16),z0,z1)
            elif k%3!=1: h=.5 if k%2 else .4; curtain(R,a+.02 if k%2 else c-.02-h*(c-a),a+.02+h*(c-a) if k%2 else c-.02,k+i*20,Y(.17),z0,z1)
    n_='R' if RS else 'L'; R.out(w,'nrc_side'+n_,.005); R.out(t,'nrc_sidet'+n_,0); R.out(l,'nrc_sidel'+n_,0,glow=True); fl.out(R,'flute'+n_,sharp=60)
def curtain(R,x0,x1,seed,y=.72,z0=.09,z1=3.5):
    r=R_(seed); b=NB(); n=int((x1-x0)/.016); u=np.linspace(0,1,n+1); ph=np.cumsum(np.interp(u,np.linspace(0,1,9),[r.uniform(.8,1.25) for _ in range(9)]))*.34; z=np.linspace(z0,z1,7); P=np.empty((n+1,7,3))
    for j,q in enumerate(z): s=1-.08*(1-q/3.4); P[:,j]=np.stack([x0+(x1-x0)*(.5+(u-.5)*(2-s)/1.08),y+.04*(1.15-.35*q/3.4)*np.sin(ph+.12*math.sin(q*2+seed)),np.full(n+1,q)],1)
    b.grid(P,'nrc_sheer'); b.out(R,'curtain',sharp=80)
def drum(pad=None):
    """앉는 북: 배가 부른 호두나무 통널, 위아래로 메운 소가죽, 황동 못 두 줄씩, 고리. pad: 누빈 방석"""
    b=NB(); n=240; a=np.linspace(0,TAU,n+1); H0,H1=.035,.425; rz=lambda z:.226+.060*np.sin(math.pi*np.clip((z-H0)/(H1-H0),0,1))**.75; z=np.linspace(H0,H1,17); g=np.exp(-((np.abs((a/TAU*24)%1-.5)-.5)/.05)**2); f=lambda r,z:np.stack([r*np.cos(a),r*np.sin(a),np.broadcast_to(z,a.shape)],1)
    b.grid(np.stack([f(rz(q)-.0045*g,q) for q in z],1),'nrc_wal',uv=np.stack(np.broadcast_arrays((a*.27+np.floor(a/TAU*24+1e-6)*.137)[:,None],z[None]),-1).reshape(-1,2)); b.lathe((0,0,0),[(1e-3,.0),(.205,.0),(.212,.004),(.212,.04)],'nrc_brz',64)
    e=.004*np.sin(a*17)+.003*np.sin(a*29+1)+.002*np.sin(a*47)                                                   # 가죽 끝단은 조금씩 들쭉날쭉하다
    b.grid(np.stack([f(rz(.350+e)-.002,.350+e),f(rz(.351+e)+.0045,.351+e)]+[f(rz(q)+.0045,q) for q in np.linspace(.365,.415,5)]+[f(np.full(n+1,r),q) for r,q in((.229,.427),(.222,.4355),(.205,.4395),(.12,.4375),(1e-3,.4365))],1),'nrc_hide'); b.grid(np.stack([f(np.full(n+1,.214),.030),f(np.full(n+1,.228),.036)]+[f(rz(q)+.0045,q) for q in np.linspace(.045,.095,5)]+[f(rz(.110+e)+.0045,.110+e),f(rz(.111+e)-.002,.111+e)],1),'nrc_hide')
    u=np.linspace(0,math.pi/2,4); hw=np.arange(10)*TAU/10; H=np.stack([np.stack([np.full(10,.0052*math.sin(q)),.0078*math.cos(q)*np.cos(hw)+0*hw,.0078*math.cos(q)*np.sin(hw)],1) for q in u],0)       # 못 머리(+x 로 솟은 반구)
    for z_,o in((.402,0),(.376,.5),(.060,0),(.086,.5)):
        for k in range(34): t=TAU*(k+o)/34; c,s=math.cos(t),math.sin(t); r=rz(z_)+.0042; Q=H+(r,0,z_); b.grid(np.stack([Q[...,0]*c-Q[...,1]*s,Q[...,0]*s+Q[...,1]*c,Q[...,2]],-1),CH,wv=True)
    for t in(.4,.4+math.pi):                                      # 고리와 받침쇠
        L=np.array(R4(t,4,'Z')); f3=lambda P:np.asarray(P)@L[:3,:3].T; q=np.linspace(0,TAU,33); r=rz(.245); b.tube(f3(np.stack([np.full(33,r+.013),.034*np.sin(q),.212+.034*np.cos(q)],1)),.0048,CH,10,False); w=np.arange(20)*TAU/20; b.grid(np.stack([f3(np.stack([np.full(20,r+x),k*np.cos(w),.246+k*np.sin(w)],1)) for k,x in((.024,-.004),(.024,.003),(.017,.006),(.008,.017),(1e-3,.018))]),CH,wv=True)
    if pad:
        q=np.linspace(0,1,18); w=np.linspace(0,TAU,97); d=np.abs((w/TAU*8+.5)%1-.5)/8*TAU; Q,D=np.meshgrid(q,d,indexing='ij'); h=.4405+.058*np.sqrt(np.clip(1-Q**5,0,1))-.0085*np.exp(-(D*np.maximum(Q,.1)*.262/.0075)**2)*np.minimum(1,(1-Q)*9)-.014*np.exp(-(Q/.11)**2); rr=.262*Q+1e-4      # 여덟 갈래 누빔과 가운데 단추
        b.grid(np.stack([rr*np.cos(w),rr*np.sin(w),h],-1),pad); a2=ring(0,0,1,96); b.tube(a2*(.263,.263,0)+(0,0,.4445),.0062,pad,8,False); b.tube(a2*(.258,.258,0)+(0,0,.470),.0042,'nrc_hide',8,False); b.lathe((0,0,.4845),[(.018,-.002),(.017,.004),(.010,.0085),(1e-3,.0095)],'nrc_hide',20)
    return b.mesh('drum'+(pad or ''),sharp=42)
# ================= 1. 협동연구부 =================
def leafmesh(b,L,size,m,r):
    """은행잎 한 장: 부채꼴, 가운데 갈라짐, 물결 가장자리, 가는 잎자루"""
    n,k=22,4; w=r.uniform(1.0,1.2); a=np.linspace(-w,w,n+1); q=np.linspace(.04,1,k+1); ph=r.random()*6; c0=r.uniform(-.08,.08); edge=(1-r.uniform(.28,.46)*np.exp(-((a-c0)/.075)**2))*(1+.03*np.sin(a*9+ph)+.016*np.sin(a*23+ph*2))*(1-.16*(np.abs(a)/w)**4); A,Q=np.meshgrid(a,q,indexing='ij'); rr=Q*edge[:,None]; cup=r.uniform(.02,.14); P=np.stack([rr*np.cos(A),rr*np.sin(A),cup*rr**2*(np.abs(A)/w)**1.5+.03*rr*np.sin(A*5+ph)*Q+r.uniform(-.12,.03)*rr**2],-1)*size
    uv=np.stack([A/2.3+.5,Q],-1).reshape(-1,2); L=np.array(L); f=lambda P:P@L[:3,:3].T+L[:3,3]; b.grid(f(P.reshape(-1,3)).reshape(P.shape),m,uv=uv); s=np.linspace(0,1,6); b.tube(f(np.stack([-(1-s)*.95,0*s,.22*(1-s)**2*-1],1)*size),.013*size,m,4,False)
def cluster(v,m):
    """짧은 가지 끝에 모여 난 잎 한 다발: 앞면이 들어서는 사람 쪽을 향한다"""
    r=R_(v+7); b=NB(); n=r.randrange(3,6); cam=Vector((-.70,.70,-.12))
    for i in range(n):
        nm=(cam+Vector((r.gauss(0,.40),r.gauss(0,.40),r.uniform(-.25,.65)))).normalized(); e1=nm.cross(Vector((0,0,1))).normalized(); e2=e1.cross(nm); a=TAU*(i+.5)/n+r.uniform(-.35,.35); d=e1*math.cos(a)+e2*(math.sin(a)-.25); s=r.uniform(.098,.138); leafmesh(b,frame3(d.normalized()*s*.95+nm*r.uniform(-.035,.035),d,nm),s,m,r)
    return b.mesh(f'leaf{v}')
def room1(R):
    cx,cy=TX_,TY_; r=R_(26); x0,x1=0,R.PX[0]
    # 천장: 타원 천창
    ex,ey=6.0,4.75; b=NB(); n=160; a=np.linspace(0,TAU,n+1); E=np.stack([cx+ex*np.cos(a),cy+ey*np.sin(a)],1); X0,X1,Y0,Y1=.0,x1-.12,.95,YA-.17
    c,s=np.cos(a),np.sin(a); k=np.minimum(np.where(c>0,(X1-cx)/np.maximum(c,1e-9),(X0-cx)/np.minimum(c,-1e-9)),np.where(s>0,(Y1-cy)/np.maximum(s,1e-9),(Y0-cy)/np.minimum(s,-1e-9))); O=np.stack([cx+k*c,cy+k*s],1); O[:,0]=np.clip(O[:,0],X0,X1); z3=lambda P,z:np.column_stack([P,np.full(len(P),z)])
    m=3*26*12; a2=np.linspace(0,TAU,m+1); c2,s2=np.cos(a2),np.sin(a2); k=np.minimum(np.where(c2>1e-9,(X1-cx)/np.maximum(c2,1e-9),np.where(c2<-1e-9,(X0-cx)/np.minimum(c2,-1e-9),99)),np.where(s2>1e-9,(Y1-cy)/np.maximum(s2,1e-9),np.where(s2<-1e-9,(Y0-cy)/np.minimum(s2,-1e-9),99))); O=np.stack([cx+k*c2,cy+k*s2],1)
    for px in(X0,X1):
        for py in(Y0,Y1): O[int(np.argmin(np.hypot(O[:,0]-px,O[:,1]-py)))]=(px,py)                                      # 네 모서리에 점을 맞춘다
    E2=np.stack([cx+ex*c2,cy+ey*s2],1); q=np.linspace(0,1,9); fl=.05*(1-np.abs(np.sin(a2*39)))**.8; b.grid(np.stack([np.column_stack([E2*(1-t)+O*t,3.2-fl*min(1,t*7)*(1-.5*t)]) for t in q],1),'nrc_plas')
    e=lambda q:np.stack([cx+(ex+q)*np.cos(a),cy+(ey+q)*np.sin(a)],1)
    b.grid(np.stack([z3(e(0),3.2),z3(e(0),3.27),z3(e(.12),3.27),z3(e(.12),3.6)],1),'nrc_plas'); b.out(R,'c1',sharp=50); b=NB(); b.grid(np.stack([z3(e(.02),3.06),z3(e(-.03),3.06),z3(e(-.03),3.275),z3(e(.02),3.275)],1),CH,wv=True); b.out(R,'c1rim'); b=NB(); b.grid(np.stack([z3(e(.022),3.07),z3(e(.05),3.07),z3(e(.05),3.085),z3(e(.022),3.085)],1),LED,wv=True); b.out(R,'c1led',glow=True)
    for h_,k in enumerate(('day','dusk','dawn','night')): b=NB(); c_=np.linspace(0,TAU,65); b.grid(np.stack([np.stack([cx+(ex+.12)*q*np.cos(c_),cy+(ey+.12)*q*np.sin(c_),np.full(65,3.55+.006*h_)],1) for q in(1e-3,1)],1),'nrc_sky_'+k); b.out(R,'sky_'+k)['lg']='env_'+k
    b=NB(); c_=np.linspace(0,TAU,65); b.grid(np.stack([np.stack([cx+(ex+.13)*q*np.cos(c_),cy+(ey+.13)*q*np.sin(c_),np.full(65,3.585)],1) for q in(1e-3,1)],1),'nrc_nlac'); b.out(R,'skyback'); rn=NB(); b=NB()                    # 천창 살대: 가운데서 퍼지는 잎맥
    for i in range(78):
        t=TAU*i/78; q=np.linspace((.12,.34,.56)[0 if i%6==0 else 1 if i%3==0 else 2],1,4); b.tube(np.stack([cx+(ex+.1)*q*math.cos(t),cy+(ey+.1)*q*math.sin(t),np.full(4,3.515)],1),.011 if i%3==0 else .007,CH,6,False); i%3==0 and rn.tube(np.stack([cx+(ex+.1)*q*math.cos(t),cy+(ey+.1)*q*math.sin(t),np.full(4,3.503)],1),.0045,'nrc_ribn',5,False)
    for q in(.12,.34,.56,.80): b.tube(np.stack([cx+(ex+.1)*q*np.cos(a),cy+(ey+.1)*q*np.sin(a),np.full(n+1,3.515)],1),.011,CH,6,False); rn.tube(np.stack([cx+(ex+.1)*q*np.cos(a),cy+(ey+.1)*q*np.sin(a),np.full(n+1,3.503)],1),.0045,'nrc_ribn',5,False)
    b.out(R,'skyrib'); rn.out(R,'skyribn')['lg']='env_night'
    # 바닥: 거울 같은 남색 원판과 스물여섯 갈래
    b=NB(); b.lathe((cx,cy,0),[(1e-3,.0212),(3.85,.0212),(3.85,.0)],'nrc_disc',160); R0=4.42; band(b,cx,cy,3.85,3.9,.0,.0225,CH,160); band(b,cx,cy,R0-.34,R0-.32,.0,.0222,CH,160); band(b,cx,cy,R0+.32,R0+.34,.0,.0222,CH,160); band(b,cx,cy,3.9,R0-.34,0,.0208,'nrc_trav',160)
    Dm={k:drum(k) for k in(None,'nrc_fab','nrc_fabr')}; tw=1.75; Z1=1.42; W=[]; tips=[]; led=NB()
    rad=lambda z:.285+.98*max(0,1-math.sqrt(z/.95))**1.5
    for i in range(26):
        th=TAU*i/26; ang=lambda z:th+tw*z/Z1
        L=T4((cx+R0*math.cos(th-1.02),cy+R0*math.sin(th-1.02),.02))@R4(r.random()*6,4,'Z'); put(R,Dm['nrc_fabr' if i in(4,17) else 'nrc_fab' if i%2 else None],'drum',L)
        q=np.linspace(0,1,40); rr=R0-.32-(R0-.32-1.265)*q; aa=th-1.02+1.02*q**1.35; strip(b,np.stack([cx+rr*np.cos(aa),cy+rr*np.sin(aa)],1),.034,.0232,'nrc_inl',np.linspace(0,.22,40))
        q=np.linspace(0,1,40); rr=R0+.34+(6.4 if i%2 else 4.6)*q; aa=th-1.02-.62*q**.9; X=np.stack([cx+rr*np.cos(aa),cy+rr*np.sin(aa)],1); X=X[(X[:,1]>1.0)&(X[:,1]<11.25)&(X[:,0]>.3)&(X[:,0]<17.6)]; len(X)>3 and strip(b,X,np.linspace(.034,.014,len(X)),.0232,CH if i!=4 else 'nrc_rlac')
        C=[(rad(z),ang(z),z+.02) for z in(0,.012,.05,.12,.24,.42,.68,.98,1.2,Z1)]; Rt=(4.75,3.3,2.15,4.1)[i%4]+r.uniform(-.3,.3); a1=ang(Z1); j=r.uniform(-.08,.08); zt=r.uniform(2.95,3.2)
        C+=[(.36,a1+.22,1.74),(.68,a1+.42,2.12),(Rt*.42+.15,a1+.55+j,2.50+r.uniform(-.06,.12)),(Rt*.72,a1+.6+j*2,2.78+r.uniform(-.08,.1)),(Rt,a1+.62+j*3,zt)]
        P=spl([(cx+q0*math.cos(q1)*1.08,cy+q0*math.sin(q1)*.96,q2) for q0,q1,q2 in C],7); K=len(P); u=np.linspace(0,1,K); W.append((P,np.interp(u,[0,.10,.62,.8,1],[.010,.036,.033,.022,.009]),'nrc_tree'))
        S=np.linalg.norm(P[:,:2]-(cx,cy),axis=1); up=np.nonzero(P[:,2]>2.3)[0]; m_=int(4+Rt*1.25)
        for q,h in enumerate(np.linspace(0,.98,m_)):
            i0=up[0]+int((K-2-up[0])*h); p=P[i0]; d=P[i0+1]-P[i0-1]; d/=np.linalg.norm(d); sg=1 if q%2 else -1; al=sg*r.uniform(.45,1.0); d2=np.array([d[0]*math.cos(al)-d[1]*math.sin(al),d[0]*math.sin(al)+d[1]*math.cos(al),r.uniform(.05,.35)]); Ln=r.uniform(.75,1.45)*(1-.25*h); e=np.array([d2[1],-d2[0],0])*r.uniform(-.3,.3); t=np.linspace(0,1,9)[:,None]
            B=p+d2*Ln*t+e*Ln*t*t+np.array([0,0,-.16*Ln])*t*t; B[:,2]=np.minimum(B[:,2],3.45); ok=(B[:,1]>.95)&(B[:,1]<11.0)&(B[:,0]<17.5); B=B[:max(2,int(ok.sum()))]
            if len(B)<4: continue
            W.append((B,np.linspace(.0115,.004,len(B)),CH)); 
            for f in(.36,.58,.80,1.):
                k_=min(len(B)-1,int(f*(len(B)-1))); d3=B[k_]-B[k_-1]; d3/=np.linalg.norm(d3)+1e-9; al=r.uniform(-1.3,1.3); o=np.array([d3[0]*math.cos(al)-d3[1]*math.sin(al),d3[0]*math.sin(al)+d3[1]*math.cos(al),r.uniform(-.7,.45)]); tp=B[k_]+o*r.uniform(.05,.18); tp[2]=min(tp[2],3.44); W.append((np.stack([B[k_],(B[k_]+tp)/2+(0,0,.01),tp]),np.array([.005,.004,.003]),CH)); tips.append((tp,o))
    b.out(R,'inlay',sharp=30,glow=True); b=NB(); op=NB()
    for i,(P,_,_) in enumerate([w for w in W if len(w[0])>60]):
        p=P[-1 if i%3 else int(len(P)*.86)]; ln=r.uniform(.12,.34); rr=r.uniform(.05,.085); b.tube([p,p-(0,0,ln)],.0025,CH,5); b.lathe(tuple(p-(0,0,ln+.012)),[(1e-3,.02),(rr*.5,.012),(rr*.55,-.006)],CH,20); a_=np.linspace(math.pi/2,-math.pi/2,14); op.lathe(tuple(p-(0,0,ln+rr)),[(max(rr*math.cos(t),1e-3),rr*math.sin(t)) for t in a_],'nrc_opal',24)
    op.out(R,'opal',glow=True)
    
    def order(P):
        """빛이 닿는 차례: 줄기까지는 길이, 그 뒤로는 줄기에서 떨어진 거리"""
        h=np.hypot(P[:,0]-cx,P[:,1]-cy); o=.42+.58*np.clip((h-.3)/4.9,0,1)
        if len(P)>30: j=int(np.argmax(P[:,2]>Z1)); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); o[:j]=.22+.20*L[:j]/L[j]
        return o
    [b.tube(P,q,'nrc_tree' if m==CH else m,10 if len(P)>30 else 6,us=order(P)) for P,q,m in W]; b.out(R,'tree',glow=True); wc=R.F@Vector((cx,cy,0)); ux=lambda N:N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]).outputs[0]
    def far(N): q=N.n('ShaderNodeVectorMath',{'operation':'SUBTRACT'},i0=N.n('ShaderNodeNewGeometry').outputs['Position'],i1=tuple(wc)).outputs[0]; q=N.n('ShaderNodeVectorMath',{'operation':'LENGTH'},i0=N.n('ShaderNodeVectorMath',{'operation':'MULTIPLY'},i0=q,i1=(1,1,0)).outputs[0]).outputs['Value']; return N.math('ADD',.42,N.math('MULTIPLY',.58,N.math('MINIMUM',1.05,N.math('MAXIMUM',0,N.math('DIVIDE',N.math('SUBTRACT',q,.3),4.9)))))
    flow('nrc_tree',ux,0,.62,'#ffb25a'); flow('nrc_inl',ux,0,5.5,'#ffbf66'); [flow(k,far,a_,b_) for k,a_,b_ in(('nrc_leaf',.13,.75),('nrc_leafi',.12,.65),('nrc_leafr',.12,.9),('nrc_opal',1.15,2.6))]; quiet('nrc_tree','nrc_inl','nrc_leaf','nrc_leafi','nrc_leafr')
    V=[cluster(v,m) for v,m in enumerate(['nrc_leaf']*5+['nrc_leafi']*4+['nrc_leafg']*2+['nrc_leafr'])]; wt=[5]*5+[4.5]*4+[1.1]*2+[1]
    for p,o in tips: put(R,r.choices(V,wt)[0],'lf',T4(p)@R4(r.uniform(-.55,.55),4,'Z')@R4(r.uniform(-.25,.25),4,'X')@Matrix.Scale(r.uniform(.85,1.3),4),glow=True)
    for i in range(13):
        a_=TAU*(i+.5)/13; px,py=cx+(ex+1.0)*math.cos(a_),cy+(ey+.6)*math.sin(a_)
        if .6<px<17.2 and py<10.6: wash(R,px,py,2.55,1.3,1.3,9.,True,k=.08)
    # 줄기 속 빛
    b=NB(); b.tube([(cx,cy,z) for z in(.10,.5,1.0,1.55)],[.03,.045,.045,.02],'nrc_core',12); o=b.out(R,'core',glow=True); o.visible_camera=False
    tb=np.interp(np.linspace(0,1,401),[0,.25,.44,.76,1],[-.05,.22,.42,1.02,1.9]); tb=np.convolve(np.pad(tb,20,mode='edge'),np.ones(41)/41,'valid'); C_=FLOW[0][1]
    def beat(t): C_.default_value=float(np.interp((t/LOOP)%1,np.linspace(0,1,401),tb)); return Matrix()
    I.anim(o,'fn',beat); beat(I.T0)
    for i in range(8): a_=TAU*i/8+.2; R.spot((cx+1.5*math.cos(a_),cy+1.5*math.sin(a_),.06),(cx+2.9*math.cos(a_+.5),cy+2.7*math.sin(a_+.5),3.2),55,70,WM)
    # 떨어지는 잎과 바닥에 앉은 잎
    F=[]
    for v in range(4): b=NB(); leafmesh(b,Matrix(),.13,('nrc_leaf','nrc_leafi','nrc_leafg','nrc_leafr')[v],R_(v+60)); F.append(b.mesh(f'fall{v}'))
    for i in range(10):
        a_,q=r.random()*TAU,r.uniform(1.2,4.4); px,py=cx+q*math.cos(a_),cy+q*.92*math.sin(a_); ph=(i+.5)/10; o=put(R,F[r.choice([0,0,1,1,2,3])],'fall',glow=True)
        def fn(t,px=px,py=py,ph=ph,s=r.uniform(.8,1.15),w=r.uniform(.12,.3),k=r.choice([1,2])):
            f=(t/LOOP+ph)%1; z=2.75-2.7*f; return T4((px+w*math.sin(TAU*2*f+ph*9),py+w*math.cos(TAU*2*f+ph*7),z))@R4(TAU*k*f+ph*20,4,'Z')@R4(.9*math.sin(TAU*3*f+ph*11),4,'X')@R4(.6*math.cos(TAU*2*f+ph*5),4,'Y')@Matrix.Scale(s*min(1,f*30,(1-f)*30)+1e-4,4)
        I.anim(o,'fn',fn)
    for i in range(70): a_,q=r.random()*TAU,abs(r.gauss(0,2.3))+.9; q=min(q,5.4); put(R,F[r.choice([0,0,1,1,2,3])],'lie',T4((cx+q*math.cos(a_),cy+q*.9*math.sin(a_),.032))@R4(r.random()*6.28,4,'Z')@R4(r.uniform(-.12,.12),4,'X')@Matrix.Scale(r.uniform(.8,1.1),4))
    # 나이테 부조 벽
    ny,nz=1050,310; y=np.linspace(.62,YA-.06,ny); z=np.linspace(.14,3.12,nz); Y,Z=np.meshgrid(y,z,indexing='ij'); dy,dz=Y-7.7,(Z-1.5)*1.06; A=np.arctan2(dz,dy); q=np.hypot(dy,dz); q=q*(1+.045*np.sin(2*A+.6)+.03*np.sin(3*A+2+q*.5)+.018*np.sin(5*A+1-q)+.008*np.sin(11*A+q*3))+.02*np.sin(Y*2.1+1)*np.sin(Z*2.7); rs=np.random.RandomState(26); wd=rs.uniform(.045,.135,140)*(1+.4*np.sin(np.arange(140)*.35)); Rr=np.concatenate([[0],np.cumsum(wd)]); f=np.interp(q,Rr,np.arange(141)); fr=f-np.floor(f); H=.062*fr**1.6*np.minimum(1,(1-fr)*7)+.05*np.exp(-(q/.5)**2)
    xw=x1-.15; b=NB(); b.grid(np.stack([xw-.01-H,Y,Z],-1),'nrc_carve',flip=True); b.out(R,'rings',sharp=80)
    c=R.mb(); c.b(xw-.05,xw,.5,YA,.02,.14,M['nrc_navy']); c.b(xw-.09,xw,.5,YA,3.12,3.2,M[CH]); c.b(xw-.06,xw,.5,.62,.14,3.12,M[CH]); R.out(c,'nrc_r1f',.003); c=R.mb(); c.b(xw-.075,xw-.055,.65,YA-.05,3.105,3.12,M[LED]); R.out(c,'nrc_r1l',0,glow=True)
    for k in range(4): yy=.62+(k+.5)*2.62; wash(R,xw-.16,yy,3.10,.04,2.5,50,k=.12)
    # 창가 낮은 석재 벤치와 왼쪽 구역
    b=R.mb(); [b.b(x,x+2.6,1.05,1.5,.1,.40,M['nrc_trav']) or b.b(x+.04,x+2.56,1.09,1.46,.02,.1,M['nrc_brz']) or b.b(x+.02,x+2.58,1.06,1.49,.40,.47,M['nrc_fab']) for x in(1.0,4.2)]; R.out(b,'nrc_bench1',.012)
    b=R.mb(); b.b(5.2,12.8,15.6,18.9,.02,.035,M['nrc_rug']); R.out(b,'nrc_rug1',.008); place('sofa_02',R.F,9,18.2,.035,math.pi); [place('modern_arm_chair_01',R.F,x,16.2,.035,q) for x,q in((7.4,math.pi-.4),(10.6,math.pi+.4))]; place('modern_coffee_table_01',R.F,9,17.0,.035); place('ceramic_vase_03',R.F,9,17,.45)
    for x in(2.2,15.8): tree_(R,x,18.4,1.25,x)
def tree_(R,x,y,s=1.,seed=0):
    b=NB(); b.lathe((x,y,.02),[(1e-3,0),(.2,0),(.25,.03),(.32,.35),(.33,.52),(.31,.55),(.29,.52),(.27,.46),(1e-3,.45)],'nrc_ilac',56); b.lathe((x,y,.02),[(.2,.0),(.225,.0),(.225,.02)],CH,48); b.out(R,'pot'); b=R.mb(); b.cyl((x,y,.44),.27,.03,M['trunk'],24); R.out(b,'nrc_soil',0); one('pachira_aquatica_01',R.F,x,y,.47,seed*2.1,s,int(seed))
# ================= 2. 성과확산부 =================
def pagemesh(v):
    """보고서 낱장: 앞방향 +x, 휘고 비틀린 종이"""
    r=R_(v+11); n,k=13,9; U,Q=np.meshgrid(np.linspace(-1,1,n),np.linspace(-1,1,k),indexing='ij'); c1,c2,t=r.uniform(.10,.42),r.uniform(-.25,.35),r.uniform(-.3,.3); W,H=.15,.21; z=c1*np.abs(Q)**1.7*W+c2*np.maximum(U,0)**2*H+t*U*Q*W*.7+.06*W*np.sin(U*2.6+v); b=NB(); i=v%8; u=((i%4)+.03+.94*(Q+1)/2)/4; w=(1-(i//4)+.02+.96*(U+1)/2)/2; b.grid(np.stack([U*H,-Q*W,z],-1),'nrc_page',uv=np.stack([u,w],-1).reshape(-1,2)); return b.mesh(f'page{v}',sharp=80)
def birdmesh(v,ph=0.):
    """펼친 보고서: 책등을 몸통으로, 책장을 날개로"""
    r=R_(v+31); b=NB(); i=v%8; H=.15; n=9; U=np.linspace(0,1,n)
    def leaf(a0,bend,ln,m,uv0,sg,th=0):
        a=a0+bend*U**1.3; y=np.concatenate([[0],np.cumsum(np.cos((a[1:]+a[:-1])/2))])*ln/(n-1); z=np.concatenate([[0],np.cumsum(np.sin((a[1:]+a[:-1])/2))])*ln/(n-1)+th; P=np.stack([np.stack([np.full(n,x),sg*y,z],1) for x in(-H,H)]); j,q0=uv0; uv=np.stack([np.stack([((j%4)+.03+.94*(U if sg>0 else 1-U))/4,np.full(n,(1-(j//4)+f)/2)],1) for f in(.02,.98)]).reshape(-1,2); b.grid(P,m,uv=uv)
    for sg in(1,-1):
        leaf(.42+r.uniform(-.05,.05),-.55,.222,'nrc_cover',(i,0),sg,-.004)
        for q in range(6): leaf(.50+.17*q+r.uniform(-.03,.03),-.75-.10*q+r.uniform(-.1,.1),.21-.004*q,'nrc_page',((i+q*3)%8,0),sg,.002*q)
    b.tube([(-H-.004,0,-.004),(H+.004,0,-.004)],.006,CH,8); return b.mesh(f'bird{v}',sharp=80)
BKX,BKY=28.6,5.5                                                  # 큰 책 자리
def hide(f):
    """반사에 점으로 찍히지 않는 조명"""
    def g(*a,**k): o=f(*a,**k); o.visible_glossy=False; return o
    return g
def bigbook(R):
    """펼친 큰 책: 석재 독서대, 책배의 종이 결, 넘어가는 책장"""
    d=math.atan2(12.5-BKY,22.5-BKX); rot=d+math.pi/2; tilt=math.radians(17); L0=T4((BKX,BKY,.02))@R4(rot,4,'Z'); b=NB(); b.lathe((0,0,0),[(1.95,.0),(1.97,.02),(1.97,.10),(1.95,.115),(1e-3,.115)],'nrc_trav',120); b.out(R,'bkbase',L=L0,sharp=30); b=NB(); band(b,0,0,1.985,2.0,.012,.035,LED,120); b.out(R,'bkled',glow=True,L=L0)
    q=MB(); W,Dp=1.02,.62; z0,z1=.60,.60+2*Dp*math.tan(tilt); q.add([(-W*.8,-Dp*.7,.11),(W*.8,-Dp*.7,.11),(W*.8,Dp*.8,.11),(-W*.8,Dp*.8,.11),(-W,-Dp,z0),(W,-Dp,z0),(W,Dp,z1),(-W,Dp,z1)],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],M['nrc_navy']); o=q.obj('nrc_bkpl',.012); o.matrix_world=R.F@L0
    LB=L0@T4((0,0,(z0+z1)/2+.012))@R4(tilt,4,'X'); W,Dp=1.22,.82; b=NB(); nx,ny=48,5; u=np.linspace(0,1,nx); h=lambda u:.035+.17*(1-np.exp(-u*11))*(1-.42*u**1.2); yy=np.linspace(-Dp,Dp,ny)
    for sg in(1,-1):
        P=np.stack([np.stack([sg*u*W,np.full(nx,y),h(u)],1) for y in yy]); uv=np.stack([np.stack([.5+sg*u*.5,np.full(nx,(y+Dp)/2/Dp)],1) for y in yy]).reshape(-1,2); b.grid(P,'nrc_big',uv=uv,flip=sg>0)
        for y,fl in((-Dp,sg<0),(Dp,sg>0)): b.grid(np.stack([np.stack([sg*u*W,np.full(nx,y),h(u)],1),np.stack([sg*(u*W+.03*(1-u)),np.full(nx,y),np.full(nx,.012)],1)]),'nrc_edge',flip=fl)
        b.grid(np.stack([np.stack([np.full(ny,sg*W),yy,np.full(ny,h(1.))],1),np.stack([np.full(ny,sg*W),yy,np.full(ny,.012)],1)]),'nrc_edge')
    b.out(R,'bigbook',L=LB,sharp=50); q=MB(); [q.b(sg*.0,sg*(W+.035),-Dp-.035,Dp+.035,-.012,.012,M['nrc_rlac']) for sg in(1,-1)]; q.rod((0,-Dp-.036,-.0),(0,Dp+.036,-.0),.03,M['nrc_rlac'],16); o=q.obj('nrc_bkcov',.006); o.matrix_world=R.F@LB
    b=NB(); y=np.linspace(-Dp-.34,Dp*.1,30); z=np.where(y>-Dp-.02,.05,np.maximum(.05-(-Dp-.02-y)*1.1,-.30)); b.grid(np.stack([np.stack([np.full(30,x)+.012*np.sin(y*5),y,z],1) for x in(.30,.345)]),'nrc_velr'); b.out(R,'ribbon',L=LB,sharp=80)          # 가름끈
    q=MB(); q.b(-.010,.010,-Dp*.9,Dp*.9,.024,.030,M['nrc_led2']); o=q.obj('nrc_gut',0); o.matrix_world=R.F@LB; o['lg']='glow'
    # 넘어가는 책장 세 장: 오른쪽에 누웠다가 일어나 왼쪽에 눕는다. 앞뒤 그림이 아래 책장과 같아 되풀이가 보이지 않는다
    n=30; ny=7; u=np.linspace(0,1,241); cx_,cz_=u*W,h(u)+.0015; L=np.concatenate([[0],np.cumsum(np.hypot(np.diff(cx_),np.diff(cz_)))]); s=np.linspace(0,1,n); X=np.interp(s*L[-1],L,cx_); Z=np.interp(s*L[-1],L,cz_); a0=np.arctan2(np.diff(Z),np.diff(X)); sm=(s[1:]+s[:-1])/2; ds=np.hypot(np.diff(X),np.diff(Z)); yv=np.linspace(-Dp,Dp,ny)
    def sheet(w):
        """w 0(오른쪽)~1(왼쪽): 끝이 뒤따라오는 종이의 휨"""
        P=np.empty((ny,n,3)); k=math.sin(math.pi*w)
        for i,y in enumerate(yv): a=(1-w)*a0+w*(math.pi-a0)+k*(.72*(1+.22*y/Dp)*(.42-sm**1.25)); P[i]=np.stack([np.concatenate([[0],np.cumsum(ds*np.cos(a))]),np.full(n,y),Z[0]+np.concatenate([[0],np.cumsum(ds*np.sin(a))])],1)
        t=np.gradient(P[ny//2],axis=0); m=np.stack([-t[:,2],0*t[:,0],t[:,0]],1); m/=np.linalg.norm(m,axis=1,keepdims=True); return np.concatenate([(P+m*.0006).reshape(-1,3),(P-m*.0006).reshape(-1,3)])
    for j in range(3):
        b=NB(); V=sheet(.5).reshape(2,ny,n,3); f=np.repeat(s[None],ny,0); g=np.repeat(((yv+Dp)/2/Dp)[:,None],n,1); b.grid(V[0],'nrc_big',uv=np.stack([.5+f*.5,g],-1).reshape(-1,2)); b.grid(V[1],'nrc_big',uv=np.stack([.5-f*.5,g],-1).reshape(-1,2),flip=True); me=b.mesh(f'turn{j}',sharp=180); o=put(R,me,'turn',LB)
        def fn(t,me=me,j=j): p=(t/LOOP+(j+.12)/3)%1; me.vertices.foreach_set('co',sheet(p*p*(3-2*p)).astype('f4').ravel()); me.update(); me.update_tag(); return Matrix()
        I.anim(o,'fn',fn)
    R.glow(BKX,BKY,1.0,.9,1.4,22,WM,rot,up=True); return LB
def stream(Q):
    """책에서 솟아 한 바퀴 반을 감아 오르며 넓어지는 띠: 가운데 선, 옆 방향의 기울기, 낱장 크기"""
    rr=.20+4.1*Q**1.5; aa=math.radians(132)+TAU*1.35*(Q**.75-.88)
    return np.stack([BKX+1.12*rr*np.cos(aa),BKY+.35*Q+.98*rr*np.sin(aa),1.35+1.65*Q**.95],1),np.stack([np.cos(aa),np.sin(aa),0*Q],1),.85+.35*Q,.35+.72*Q**.9
def flock(R):
    """책에서 솟아 천장 아래로 퍼지는 띠. 책 가까이는 작고 촘촘하게, 멀수록 크고 성기게. 여섯 줄 가운데 두 줄은 물결을 따라 천천히 흐른다"""
    r=R_(8); rods=NB(); PG=[pagemesh(v) for v in range(16)]; BD=[birdmesh(v) for v in range(8)]; n=nb=mv=0; NL,FL=6,(1,4); Q=np.linspace(0,1,320)
    C,E,be,SC=stream(Q); D=E*np.cos(be)[:,None]+np.array([0,0,1.])*np.sin(be)[:,None]; wd=NL*.30*SC*1.08*(.55+.45*np.minimum(1,Q/.35)**.7)                   # 띠 너비: 책 가까이는 좁게 모인다
    for j in range(NL):
        l=j; lat=(l+.5)/NL-.5; P=C+D*(lat*wd)[:,None]; P[:,2]=np.minimum(P[:,2],3.36); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); U=np.cross(D,T); U/=np.linalg.norm(U,axis=1,keepdims=True)
        S=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); at=lambda A,s:np.array([np.interp(s,S,A[:,k]) for k in range(3)]); sc=lambda s:float(np.interp(s,S,SC)); rods.tube(P-U*.004,np.linspace(.005,.003,320),CH,5)
        K=[.12+.20*(l%2)]                                         # 자리: 낱장 길이에 맞춘 간격, 이웃 줄과 엇갈리게
        while K[-1]<S[-1]: K.append(K[-1]+.42*sc(K[-1])*(1.04+.30*(K[-1]/S[-1])**2)*(1 if l in FL else r.uniform(.90,1.12)))
        K=np.array(K[:-1]); m=len(K)
        if l in FL:                                               # 흐르는 줄: 한 바퀴에 두 자리 나아가 앞 장의 자리를 잇는다
            ms=[PG[(j+q*5)%16] for q in(0,1)]; jt=[(r.gauss(0,.10),r.gauss(0,.10)) for _ in(0,1)]; ix=np.arange(m)
            for i in range(m-2):
                def fn(t,i=i,K=K,at=at,sc=sc,P=P,T=T,U=U,m=m,jt=jt):
                    x=i+2*((t/LOOP)%1); s=float(np.interp(x,np.arange(m),K)); f=min(1,x/1.6,(m-1-x)/1.6); f=max(1e-3,f*f*(3-2*f)); p=at(P,s); z=min(1,x/3); z=z*z*(3-2*z); p=p*z+np.array([BKX,BKY,1.0])*(1-z); u=at(U,s); d=at(T,s); w=.16*math.sin(s*2.3+i%2); return frame3(p,d+u*.10*math.sin(s*3.1),u+np.cross(d,u)*w+np.array([jt[i%2][0],jt[i%2][1],0]))@T4((0,0,.012))@Matrix.Scale(sc(s)*f,4)
                o=put(R,ms[i%2],'fl',None,glow=True); o.matrix_world=R.F; I.anim(o,'fn',fn); mv+=1
            continue
        for i,s in enumerate(K):
            f=s/S[-1]; bird=f>.18 and (i*3+j*4)%7==0; p,u,d=at(P,s),at(U,s),at(T,s); w=.08+.17*f*f; up=u+np.array([r.gauss(0,w*1.3),r.gauss(0,w*1.3),r.gauss(0,w)]); d=d+np.array([r.gauss(0,w),r.gauss(0,w),r.gauss(0,w*.8)]); p=p+u*r.gauss(0,.03+.14*f**3); k=sc(s)*r.uniform(.90,1.06)*(1.12 if bird else 1); p=p-u*(.10 if bird else 0)
            o=put(R,BD[nb%8] if bird else r.choice(PG),'pg',frame3(p,d,up)@T4((0,0,.012))@Matrix.Scale(k,4),glow=True); n+=1; nb+=bird
            if (i+l)%2: ph=r.random()*TAU; am=r.uniform(.02,.05); I.anim(o,'fn',lambda t,ph=ph,am=am:R4(am*wave(t,ph),4,'X')@R4(am*.7*wave(t,ph+1.3),4,'Y'))
    rods.out(R,'rods'); print('낱장',n-nb,'책',nb,'흐르는 낱장',mv)
def jar(b,c,s=1.,m='nrc_porc',kind=0):
    """달항아리와 병"""
    pr=[[(1e-3,0),(.085,0),(.09,.015),(.15,.07),(.195,.15),(.205,.205),(.19,.27),(.145,.335),(.095,.37),(.092,.385),(.1,.395),(.088,.395),(.08,.38)],[(1e-3,0),(.06,0),(.075,.02),(.11,.09),(.115,.15),(.08,.24),(.035,.31),(.028,.38),(.045,.42),(.036,.42)],[(1e-3,0),(.05,0),(.055,.02),(.05,.04),(.09,.08),(.13,.13),(.135,.14),(.125,.138),(.05,.07)]][kind]; b.lathe(c,[(q*s,z*s) for q,z in pr],m,40)
def shelves(R):
    """책가도를 본뜬 서가: 칸마다 폭과 높이가 다르고, 빛나는 칸과 색칠한 칸이 섞인다"""
    r=R_(1776); xb,xf=R.PX[1]-.15,R.PX[1]-.60; Y0,Y1,Z0,Z1=.6,YA-.04,.14,3.44; b=R.mb(); t=R.mb(); g=R.mb(); bk=R.mb(); J=NB(); CV=NB(); e=.02
    b.b(xf-.03,xb,Y0-.04,Y1,.02,Z0-.02,M['nrc_navy']); b.b(xf-.02,xb,Y0-.04,Y1,Z1+.02,3.6,M['nrc_ilac']); [b.b(xf,xb,y-e,y+e,Z0,Z1,M['nrc_ilac']) for y in(Y0-.02,Y1-.02)]; b.b(xf,xb,Y0,Y1,Z0-.02,Z0+.02,M['nrc_ilac']); b.b(xf,xb,Y0,Y1,Z1-.02,Z1+.02,M['nrc_ilac']); [t.b(xf-.008,xf,Y0-.04,Y1,z-.02,z+.02,M[CH]) for z in(Z0,Z1)]; cells=[]
    def split(y0,y1,z0,z1,d):
        w,h=y1-y0,z1-z0
        if (w<1.05 or r.random()<.10*d) and h<1.0 and w<1.75: cells.append((y0,y1,z0,z1)); return
        if w/1.45>h and w>1.0:
            q=y0+w*r.choice([.36,.42,.5,.58,.64]); b.b(xf,xb,q-e,q+e,z0,z1,M['nrc_ilac']); t.b(xf-.008,xf,q-e,q+e,z0,z1,M[CH]); split(y0,q-e,z0,z1,d+1); split(q+e,y1,z0,z1,d+1)
        else: q=z0+h*r.choice([.34,.42,.5,.56,.62]); b.b(xf,xb,y0,y1,q-.016,q+.016,M['nrc_ilac']); t.b(xf-.008,xf,y0,y1,q-.016,q+.016,M[CH]); split(y0,y1,z0,q-.016,d+1); split(y0,y1,q+.016,z1,d+1)
    n=4; Q=np.linspace(Y0,Y1-.04,n+1)
    for i in range(n):
        if i: b.b(xf-.02,xb,Q[i]-.03,Q[i]+.03,Z0,Z1,M['nrc_ilac']); t.b(xf-.03,xf-.02,Q[i]-.03,Q[i]+.03,Z0,Z1,M[CH])
        split(Q[i]+(.03 if i else 0),Q[i+1]-.03,Z0+.02,Z1-.02,0)
    C=lambda:M[f"nrc_b{r.choice([0,0,0,1,1,1,2,3,3,4,5,5,6,7,8,9,9])}"]
    def upright(y0,y1,z,H):
        y=y0
        while y<y1-.04:
            m=C(); k=r.randrange(4,13); w=r.uniform(.013,.036); h=min(H-.03,r.choice([.25,.27,.297,.297,.31])); d=r.uniform(.17,.21); same=r.random()<.6
            for _ in range(k):
                if not same: m=C(); w=r.uniform(.011,.04); h=min(H-.03,r.uniform(.22,.31)); d=r.uniform(.16,.215)
                if y+w>y1: return
                x=xf+.06+r.uniform(0,.012); bk.b(x,x+d,y+.0005,y+w-.0005,z,z+h,m); bk.b(x+.004,x+d-.004,y+.0018,y+w-.0018,z+h-.004,z+h+.0004,M['nrc_edge'])
                if w>.015: bk.b(x-.0008,x,y+w*.18,y+w*.82,z+h*.70,z+h*.90,M['nrc_b9' if m is not M['nrc_b9'] and m is not M['nrc_b1'] else 'nrc_b0']); bk.b(x-.0008,x,y+w*.12,y+w*.88,z+h*.10,z+h*.115,M[CH])
                y+=w
            y+=r.choice([0,0,.02,.07])
    def stack(y,z,H,wd=.27):
        zz=z; m=r.choice([M['nrc_b0'],M['nrc_b1'],M['nrc_b1'],M['nrc_b3']])
        while zz<z+H and zz<z+.5:                                 # 실로 맨 옛 책 묶음
            h=r.uniform(.022,.045); q=r.uniform(-.05,.05); c=(xf+.20+r.uniform(-.01,.01),y+r.uniform(-.008,.008),zz+h/2); bk.box(c,(.20,wd,h*.86),M['nrc_edge'],q); bk.box((c[0],c[1],zz+.0015),(.206,wd+.006,.003),m,q); bk.box((c[0],c[1],zz+h-.0025),(.206,wd+.006,.003),m,q)
            for s in(-.36,-.12,.12,.36): bk.box((c[0]-.1035,c[1]+s*wd,zz+h/2),(.0015,.003,h),M['nrc_velr'],q)
            zz+=h
            if r.random()<.15: m=r.choice([M['nrc_b0'],M['nrc_b1'],M['nrc_b2']])
        return zz
    def cover(y,z,h,i):
        """앞을 보이게 세운 보고서"""
        w=h*.7; x=xf+.07; a=.16; P=[(x+a*(0),y+w/2,z),(x,y-w/2,z),(x+a*h,y-w/2,z+h),(x+a*h,y+w/2,z+h)]; j=i%8; u0,v0=(j%4)/4,(1-j//4)/2; CV.add(P,[[0,1,2,3]],'nrc_cover',[(u0+.002,v0+.002),(u0+.248,v0+.002),(u0+.248,v0+.498),(u0+.002,v0+.498)]); bk.add([(p[0]+.0015,p[1],p[2]) for p in P]+[(p[0]+.014,p[1],p[2]) for p in P],[(4,7,6,5),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],M['nrc_edge'])
    ci=0
    for y0,y1,z0,z1 in cells:
        w,h=y1-y0,z1-z0; k=r.random(); back='nrc_onyx' if k<.26 else 'nrc_rlac' if k<.34 else 'nrc_nlac' if k<.8 else 'nrc_navyp'; (g if back=='nrc_onyx' else b).b(xb-.02,xb-.01,y0,y1,z0,z1,M[back]); g.b(xf+.03,xf+.045,y0+.03,y1-.03,z1-.008,z1-.001,M[LED]); q=r.random()
        if h>.62 and q<.8: 
            if w>.75: upright(y0+.02,y0+w*.52,z0,h); J_y=y0+w*.76
            else: J_y=(y0+y1)/2
            kd=r.choice([0,0,1]); s=min(h*.88/(.40 if kd==0 else .43),w*(.46 if w>.75 else .8)/(.41 if kd==0 else .24),1.7); jar(J,(xf+.24,J_y,z0),s,r.choice(['nrc_porc','nrc_porc','nrc_ch','nrc_nlac']),kd)
        elif q<.18 and w>.45 and h>.33: cover(y0+w*.3,z0,min(h*.86,.34),ci); ci+=1; w>.8 and cover(y0+w*.72,z0,min(h*.86,.34),ci); ci+=1
        elif q<.42: 
            m=int(w/.36); [stack(y0+(j+.5)*w/max(m,1),z0,h*r.uniform(.35,.8)) for j in range(m)]
        elif q<.52: top=stack(y0+w*.3,z0,h*.4); jar(J,(xf+.2,y0+w*.3,top),min(.8,(h*.5)/.42),'nrc_porc',2); upright(y0+w*.58,y1-.02,z0,h)
        else: upright(y0+.01,y1-.01,z0,h)
    R.out(b,'nrc_shelf',.003); R.out(t,'nrc_shtrim',0); R.out(g,'nrc_shglow',0,glow=True); R.out(bk,'nrc_books',0); J.out(R,'jars'); CV.out(R,'covers',False)
def gallery(R):
    """들어온 벽의 안쪽: 보고서 표지 액자, 낮은 유리 진열장, 작은 읽기 자리"""
    x=R.PX[0]+.148; b=R.mb(); t=R.mb(); l=R.mb(); g=R.mb(); CV=NB(); W,H=.80,.80*850/600
    def face(P,j): u0,v0=(j%4)/4,(1-j//4)/2; CV.add(P,[[0,1,2,3]],'nrc_cover1',[(u0+.002,v0+.003),(u0+.248,v0+.003),(u0+.248,v0+.497),(u0+.002,v0+.497)])
    for i,yc in enumerate(np.linspace(1.75,9.65,6)):              # 액자: 황동 테, 흰 여백 판, 그림 비추는 막대등
        z0=1.10; a,c=yc-W/2,yc+W/2; b.b(x,x+.022,a-.09,c+.09,z0-.09,z0+H+.09,M['nrc_ilac']); face([(x+.026,c,z0),(x+.026,a,z0),(x+.026,a,z0+H),(x+.026,c,z0+H)],i)
        for y in(a-.10,c+.10): t.b(x,x+.045,y-.012,y+.012,z0-.112,z0+H+.112,M[CH])
        for z in(z0-.10,z0+H+.10): t.b(x,x+.045,a-.112,c+.112,z-.012,z+.012,M[CH])
        zt=z0+H+.24; t.b(x,x+.17,yc-.008,yc+.008,zt-.006,zt+.006,M[CH]); t.b(x+.15,x+.185,yc-.27,yc+.27,zt-.012,zt+.014,M[CH]); l.b(x+.155,x+.18,yc-.26,yc+.26,zt-.016,zt-.012,M[LED]); wash(R,x+.17,yc,zt-.02,.03,.5,11,k=.30)
    ya,yb=2.0,9.4; b.b(x,x+.52,ya,yb,.02,.10,M['nrc_brz']); b.b(x,x+.60,ya-.04,yb+.04,.10,.56,M['nrc_navy']); b.b(x,x+.60,ya-.04,yb+.04,.56,.585,M['nrc_trav']); n=4; q=(yb-ya)/n      # 진열장
    for z in(.585,.80): t.b(x+.585,x+.60,ya-.04,yb+.04,z-.004,z+.008,M[CH])
    g.b(x+.590,x+.596,ya-.03,yb+.03,.59,.80,M['nrc_glass']); g.b(x+.01,x+.60,ya-.03,yb+.03,.800,.808,M['nrc_glass'])
    for i in range(n+1): y=ya-.03+(yb-ya+.06)*i/n; g.b(x+.01,x+.59,y-.003,y+.003,.59,.80,M['nrc_glass']); t.b(x+.585,x+.60,y-.007,y+.007,.585,.80,M[CH])
    l.b(x+.02,x+.035,ya,yb,.775,.79,M[LED]); wash(R,x+.10,(ya+yb)/2,.78,.05,yb-ya,16,k=.25); r=R_(5)
    for i in range(14):
        y=ya+.32+i*(yb-ya-.64)/13; a=r.uniform(-.09,.09); w,h_=.21,.297; c=(x+.31,y); th=r.uniform(.012,.028); ca,sa=math.cos(a),math.sin(a); f=lambda u,v,z:(c[0]+u*ca-v*sa,c[1]+u*sa+v*ca,z); z=.587; b.box((*c,z+th/2),(h_-.004,w-.004,th),M['nrc_edge'],a); face([f(h_/2,-w/2,z+th+.001),f(h_/2,w/2,z+th+.001),f(-h_/2,w/2,z+th+.001),f(-h_/2,-w/2,z+th+.001)],(i*3+6)%8)
    R.out(b,'nrc_gal',.003); R.out(t,'nrc_galt',.001); R.out(l,'nrc_gall',0,glow=True); R.out(g,'nrc_galg',0); CV.out(R,'gcov',False)
    q=NB(); q.lathe((21.0,5.7,.02),[(1e-3,.016),(1.75,.016),(1.78,.008),(1.78,0)],'nrc_rugi',72); q.out(R,'rugg',sharp=50); [place('modern_arm_chair_01',R.F,21.0,y,.036,a) for y,a in((4.75,math.pi-.35),(6.65,-.35))]; place('coffee_table_round_01',R.F,21.0,5.7,.036)
def room2(R):
    x0,x1=R.PX[0],R.PX[1]; gallery(R); c=R.mb(); c.b(x0+.12,x1-.12,.95,YA-.17,3.5,3.54,M['nrc_mir'])
    R.out(c,'nrc_mirror',0); shelves(R); bigbook(R); flock(R)
    b=NB()                                                       # 바닥에 이어지는 소용돌이 금속선
    for j in range(13): a0=TAU*j/13+.3; q=np.linspace(0,1,60); rr=2.05+2.7*q; aa=a0+1.3+.9*q; P=np.stack([BKX+1.1*rr*np.cos(aa),BKY+rr*np.sin(aa)],1); P=P[(P[:,1]>1.0)&(P[:,1]<11.2)&(P[:,0]<35.2)&(P[:,0]>18.4)]; len(P)>3 and strip(b,P,np.linspace(.03,.008,len(P)),.0225,CH)
    b.out(R,'swirl',sharp=30)
    for i in range(5): a=TAU*i/5+.5; hide(R.spot)((BKX+3.4*math.cos(a),BKY+3.2*math.sin(a),3.44),(BKX+.9*math.cos(a+1.5),BKY+.9*math.sin(a+1.5),2.0),92,66,(1,.955,.89))
    for i in range(6): a=TAU*i/6; R.glow(BKX+2.6*math.cos(a),BKY+2.6*math.sin(a),.13,.6,.6,24,(1,.95,.88),up=True)
    for y in(2.4,5.2,8.2): hide(R.spot)((32.4,y,3.44),(35.3,y+.1,1.5),75,75,(1,.92,.82))
    q=(25.0,2.35); b=NB(); b.lathe((q[0],q[1],.02),[(1e-3,.016),(1.55,.016),(1.58,.008),(1.58,0)],'nrc_rugi',72); b.out(R,'rugr',sharp=50); [place('mid_century_lounge_chair',R.F,q[0]+dx,q[1]+dy,.036,a) for dx,dy,a in((-.95,-.1,2.35),(.95,-.1,-2.95))]; place('side_table_tall_01',R.F,q[0],q[1]-.55,.036); place('ceramic_vase_04',R.F,q[0],q[1]-.55,.797,0,.8)
    b=R.mb(); b.b(x0+3.4,x0+12.6,15.7,18.9,.02,.035,M['nrc_rug']); R.out(b,'nrc_rug2',.008); q=x0+8; b=R.mb(); b.b(q-2.1,q+2.1,16.8,17.8,.70,.75,M['nrc_oak']); [b.b(q+s*1.6-.05,q+s*1.6+.05,17,17.6,.035,.7,M['nrc_brz']) for s in(-1,1)]; R.out(b,'nrc_table2',.006); [place('dining_chair_02',R.F,q+dx,16.45 if s>0 else 18.15,.035,0 if s>0 else math.pi) for dx in(-1.3,0,1.3) for s in(1,-1)]
    for x in(x0+2,x1-2): tree_(R,x,18.4,1.2,x+1)
# ================= 3. 전략기획부 =================
SX,SY,SZ,SR=45.2,4.95,1.92,1.62; FA=math.atan2(12.5-SY,39.5-SX); EL=math.radians(37.5)      # 해시계 구 중심, 반지름, 바라보는 방위, 열린 면의 기울기(축이 곧게 서도록)
# 다섯 의제: 안면 상감 다섯 자리와 쉬는 자리 하나(도, 화면 왼쪽부터), 절기선의 기울기, 해 조명 레일 반지름, 짚는 때(초)
SLOT=[-42.5,-25.5,-8.5,8.5,25.5,42.5]; DEC=11.725; RR=3.85; HIT=[4.35,5.65,6.9,8.15,9.4]
FANG=[-25.2,-15.4,-6.0,2.9,11.4]; FR=4.86                          # 바닥 금속선 다섯의 방위(도, 해시계에서 방 입구 쪽을 볼 때 오른쪽이 +)와 표석까지의 거리
def dpt(r,a,z=0.): a=FA+math.radians(a); return SX+r*math.cos(a),SY+r*math.sin(a),z
def shade(t):
    """바늘 그림자의 자리(도). 0초에는 다섯을 다 짚고 쉬는 자리에 있다 → 빛이 잦아드는 동안 처음으로 돌아가 → 하나씩 짚는다"""
    x=I.lt(t,12.)
    def ramp_(u,k): u=min(max(u,0),1); v=1/(1-k); return v*u*u/(2*k) if u<k else 1-v*(1-u)**2/(2*k) if u>1-k else v*(u-k/2)      # 천천히 떠나 고르게 가다 천천히 멈춘다
    if x<=HIT[0]: return SLOT[5]+(SLOT[0]-SLOT[5])*ramp_((x-.7)/(HIT[0]-.7),.28)
    T_=HIT+[10.7]
    for i in range(5):
        if x<=T_[i+1]: u=(x-T_[i])/(T_[i+1]-T_[i]); return SLOT[i]+(SLOT[i+1]-SLOT[i])*(.70*I.smooth(u)+.30*(u if 0<i<4 else ramp_(u,.3)))      # 자리마다 잠시 느려진다
    return SLOT[5]
def lit(t,i,d,w):
    """i 번째 빛의 세기 0..1: 짚은 뒤 d 초부터 w 초에 걸쳐 밝아지고, 모두 함께 잦아든다"""
    x=I.lt(t,12.); return 1-I.smooth((x-.7)/1.9) if x<HIT[0]-.3 else I.smooth((x-HIT[i]-d)/w)
VAL={}
def texp(n):
    """그림 자리: data/tex 에 없으면 이 파일 옆이나 작업 폴더에서 찾는다"""
    import os; return next(p for p in(I.TX+n,os.path.join(os.path.dirname(os.path.abspath(__file__)),n),'/srv/render/fx/fx6/tex/'+n) if os.path.exists(p))
def agenda_mats():
    """상감 판: 짙은 남색 돌에 황동 무늬. 빛나는 정도는 시간 노드 하나로 바뀐다"""
    for i in range(5):
        for k,e in(('d',.75),('m',.42)):
            nm=f'nrc_ag{k}{i}'; m=mat(nm,'#ffffff',.3,coat=.35); N,p=nt(m); uv=N.n('ShaderNodeUVMap').outputs[0]; q=N.n('ShaderNodeSeparateXYZ',i0=uv); im=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeCombineXYZ',i0=N.math('DIVIDE',N.math('ADD',q.outputs[0],i),5),i1=q.outputs[1]).outputs[0]); im.image=bpy.data.images.load(texp('nrc_agenda.png'),check_existing=True); im.image.colorspace_settings.name='Non-Color'; im.extension='EXTEND'; a=im.outputs[0]
            o=N.n('ShaderNodeTexCoord').outputs['Object']; nz=N.noise(o,9,6,.62); fi=N.noise(N.n('ShaderNodeMapping',Vector=o,Scale=(1,14,1)).outputs[0],30,3,.6); st=N.n('ShaderNodeTexImage',{'projection':'BOX','projection_blend':.12},Vector=N.n('ShaderNodeMapping',Vector=o,Location=(i*.37,i*.21,0),Scale=(.8,.8,.8)).outputs[0]); st.image=bpy.data.images.load(I.TX+'nrc_navy_c.jpg',check_existing=True); sc=N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=1,i6=N.n('ShaderNodeGamma',Color=st.outputs[0],Gamma=1.25).outputs[0],i7=hexc('#5f80c8')).outputs[2]
            N.t.links.new(N.mix(a,sc,N.mix(nz,hexc('#cdae74'),hexc('#f4dcaa'))),p.inputs['Base Color']); N.t.links.new(a,p.inputs['Metallic']); N.t.links.new(N.math('ADD',N.math('MULTIPLY',a,.20),N.math('ADD',.13,N.math('MULTIPLY',fi,.18))),p.inputs['Roughness']); N.t.links.new(N.n('ShaderNodeBump',Strength=.55,Distance=.003,Height=a).outputs[0],p.inputs['Normal'])
            v=N.n('ShaderNodeValue'); v.outputs[0].default_value=1; VAL[k,i]=v.outputs[0]; p.inputs['Emission Color'].default_value=hexc('#ffbc6a'); N.t.links.new(N.math('MULTIPLY',N.math('MULTIPLY',a,N.math('MULTIPLY',e,N.math('ADD',.45,N.math('MULTIPLY',nz,1.1)))),v.outputs[0]),p.inputs['Emission Strength']); m.cycles.emission_sampling='NONE'
        m=metal(f'nrc_agl{i}','#cfae74',.26,.14,7); N,p=nt(m); u=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]).outputs[0]; v=N.n('ShaderNodeValue'); w=N.n('ShaderNodeValue'); VAL['f',i]=v.outputs[0]; VAL['l',i]=w.outputs[0]      # f: 빛의 앞머리(0..1), l: 전체 세기
        g=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=N.math('SUBTRACT',v.outputs[0],u),From_Min=0.,From_Max=.22).outputs[0]; p.inputs['Emission Color'].default_value=hexc('#ffc279'); N.t.links.new(N.math('MULTIPLY',N.math('MULTIPLY',g,2.4),w.outputs[0]),p.inputs['Emission Strength'])
        r=metal(f'nrc_agr{i}','#d9bb82',.2,.12,7); N,p=nt(r); v=N.n('ShaderNodeValue'); VAL['r',i]=v.outputs[0]; p.inputs['Emission Color'].default_value=hexc('#ffc279'); N.t.links.new(N.math('MULTIPLY',v.outputs[0],.55),p.inputs['Emission Strength'])
    mat('nrc_led3','#ffdcae',.5,emit=1.9); mat('nrc_led4','#ffe0b8',.5,emit=.5); metal('nrc_drum','#cdb084',.27,.16,5)
def agenda_time(R):
    """시간 노드를 움직이는 작은 물체 하나(보이지 않는다)"""
    o=put(R,bpy.data.meshes.new('nrc_agt'),'agt')
    def f(t):
        x=I.lt(t,12.)
        for i in range(5):
            VAL['d',i].default_value=lit(t,i,-.25,.6); VAL['m',i].default_value=VAL['r',i].default_value=lit(t,i,.95,.7); VAL['l',i].default_value=lit(t,i,-.1,.3); VAL['f',i].default_value=1.25 if x<HIT[0]-.3 else 1.25*min(max((x-HIT[i])/1.15,0),1)
        return Matrix()
    I.anim(o,'fn',f)
def agenda_dial(b,C):
    """안면의 다섯 상감: 절기선 위, 구면을 따라 휜 원판과 황동 테"""
    r0=.165; S_=SR-.007; n=40
    for i in range(5):
        a=FA+math.pi-math.radians(SLOT[i]); e=math.radians(DEC); d=np.array([math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),-math.sin(e)]); rt=np.array([math.sin(a),-math.cos(a),0.]); up=np.cross(rt,d); up/=np.linalg.norm(up); up*=np.sign(up[2]); rt=np.cross(d,up)
        th=np.arange(n)*TAU/n; c,q=np.cos(th),np.sin(th); f=lambda r,k=0.:(lambda V:C+V/np.linalg.norm(V,axis=1,keepdims=True)*(S_-k))(d*S_+r*(c[:,None]*rt+q[:,None]*up)); Q=[f(r) for r in(1e-4,.05,.10,r0-.012)]; P=np.stack(Q,1); g=(r0-.012)*1.06; uv=np.stack([np.stack([.5+.5*r/g*c,.5+.5*r/g*q],1) for r in(1e-4,.05,.10,r0-.012)],1).reshape(-1,2); b.grid(P,f'nrc_agd{i}',wu=True,uv=uv)
        b.grid(np.stack([f(r0-.020,.001),f(r0-.017,.009),f(r0-.003,.009),f(r0,-.004)],1),CH,wu=True)
def agenda_floor(R):
    """해시계 받침에서 앞으로 뻗은 다섯 금속선과, 그 끝에 비스듬히 놓인 다섯 표석"""
    def fluted(c,ex,ey,RO,z0,tl):
        N_=960; th=np.arange(N_)*TAU/N_; r=RO-.008-.006*(1-np.abs(np.sin(th*40))); q=c+r[:,None]*(np.cos(th)[:,None]*ex+np.sin(th)[:,None]*ey); st.grid(np.stack([np.column_stack([q,np.full(N_,.040)]),np.column_stack([q,z0-tl*r*np.cos(th)-.022])],1),'nrc_drum',wu=True)
    ln=NB(); st=NB(); W=.031
    for i,a in enumerate(FANG):
        m=f'nrc_agl{i}'; A=math.radians(a)+FA; u=np.array([math.cos(A),math.sin(A)]); v=np.array([-u[1],u[0]]); L=[(1.15,2.245,.2215),(2.27,2.745,.1215),(2.79,FR-.20,.0225)]; tot=sum(q[1]-q[0] for q in L)+.12; s0=0.
        for r0,r1,z in L:
            r=np.linspace(r0,r1,24); c=np.array([SX,SY])+u*r[:,None]; w=W*(1 if z>.03 else 1.); h=.0035; us=(s0+r-r0)/tot; f=lambda k,zz:np.column_stack([c+v*k,np.full(24,zz)]); ln.grid(np.stack([f(-w/2,z-.004),f(-w/2+.003,z+h*.4),f(w/2-.003,z+h*.4),f(w/2,z-.004)],1),m,uv=np.repeat(np.stack([us,np.zeros(24)],1),4,0)); s0+=r1-r0+.05
            if z>.03:                                             # 단의 앞면을 타고 내려온다
                z1=z-.10; rr=r1+.0215 if z>.2 else r1+.021; q=np.array([SX,SY])+u*rr; e_=(s0-.03)/tot; P=np.array([[(*(q-v*w/2),z-.012),(*(q+v*w/2),z-.012)],[(*(q-v*w/2),z1+.022),(*(q+v*w/2),z1+.022)]]); ln.grid(P,m,uv=np.full((4,2),e_))
        # 표석: 트래버틴 원통을 비스듬히 자르고 남색 돌판과 황동 테를 앉혔다. 방 입구에서 바로 보이게 돌린다
        c=np.array([SX,SY])+u*FR; to=np.array([39.5,12.5])-c; g=math.atan2(to[1],to[0]); ex=np.array([math.cos(g),math.sin(g)]); ey=np.array([-ex[1],ex[0]]); RO=.295; n=72; th=np.arange(n)*TAU/n; co,si=np.cos(th),np.sin(th); tl=.38; z0=.158; hz=lambda r,k=0.:z0-tl*r*co+k
        F=lambda r,z:np.column_stack([c+r*(co[:,None]*ex+si[:,None]*ey),z if np.ndim(z) else np.full(n,z)])
        st.grid(np.stack([F(RO-.022,.02),F(RO-.022,.034)],1),'nrc_brz',wu=True); st.grid(np.stack([F(RO-.03,.034),F(RO-.010,.034),F(RO-.008,.040)],1),'nrc_drum',wu=True); fluted(c,ex,ey,RO,z0,tl); st.grid(np.stack([F(RO-.007,hz(RO-.007,-.024)),F(RO,hz(RO,-.018)),F(RO,hz(RO,-.006)),F(RO-.004,hz(RO-.004,-.001)),F(RO-.009,hz(RO-.009)),F(RO-.036,hz(RO-.036))],1),'nrc_drum',wu=True)
        st.grid(np.stack([F(RO-.036,hz(RO-.036)),F(RO-.037,hz(RO-.037,.005)),F(RO-.040,hz(RO-.04,.007)),F(RO-.052,hz(RO-.052,.007)),F(RO-.055,hz(RO-.055,.005)),F(RO-.056,hz(RO-.056,-.004))],1),f'nrc_agr{i}',wu=True)
        q=[1e-4,.08,.16,RO-.055]; uv=np.stack([np.stack([.5+.5*r/(q[-1]*1.10)*si,.5-.5*r/(q[-1]*1.10)*co],1) for r in q],1).reshape(-1,2); st.grid(np.stack([F(r,hz(r,-.003)) for r in q],1),f'nrc_agm{i}',wu=True,uv=uv)
    ln.out(R,'agline',sharp=30,glow=True); st.out(R,'agstone',sharp=34,glow=True)
def reports(R):
    """발간물 독서대: 돌 받침 위 비스듬한 남색 판에 전략기획부의 실제 보고서 네 권을 세워 놓았다"""
    a,l=3.28,2.56; c=(SX+a*math.cos(FA)-l*math.sin(FA),SY+a*math.sin(FA)+l*math.cos(FA)); g=FA-math.radians(13); L=T4((c[0],c[1],0))@R4(g,4,'Z')      # 놓인 자리: 앞면(+x)이 방 입구를 본다. +y 가 화면 오른쪽
    W=1.50; b=NB(); q=NB(); nf=44; hw,hd=.62,.165                # 몸: 양끝이 둥근 받침에 세로 골을 팠다
    def oval(w,d,k=0.,m=420):
        """양끝이 반원인 길쭉한 윤곽. k: 세로 골의 깊이"""
        P=np.concatenate([np.stack([d*np.cos(t),(w-d)+d*np.sin(t)],1) for t in(np.linspace(0,math.pi,120),)]+[np.stack([-d*np.cos(t),-(w-d)-d*np.sin(t)],1) for t in(np.linspace(0,math.pi,120),)]); C_=np.vstack([P,P[:1]]); s_=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(C_,axis=0),axis=1))]); u=np.linspace(0,s_[-1],m,endpoint=False); P=np.stack([np.interp(u,s_,C_[:,j]) for j in(0,1)],1); T=np.roll(P,-1,0)-np.roll(P,1,0); T/=np.linalg.norm(T,axis=1,keepdims=True); N_=np.stack([T[:,1],-T[:,0]],1); return P+N_*(k*(np.abs(np.sin(np.pi*nf*u/s_[-1]))-1))[:,None]
    lay=lambda B,L_,m,**o_:B.grid(np.stack([np.column_stack([p,np.full(len(p),z)]) for p,z in L_],1),m,wu=True,**o_)
    lay(b,[(oval(hw-.03,hd-.03),.02),(oval(hw-.03,hd-.03),.07)],'nrc_brz'); lay(b,[(oval(hw-.02,hd-.02),.07),(oval(hw,hd,.018,1320),.082),(oval(hw,hd,.018,1320),.945),(oval(hw-.02,hd-.02),.955)][1:3],'nrc_trav'); lay(b,[(oval(hw+.004,hd+.004),.945),(oval(hw+.004,hd+.004),.962)],CH); lay(b,[(oval(hw-.02,hd-.02),.082),(oval(hw,hd,0),.082)],'nrc_trav')
    lay(b,[(oval(hw,hd),.962),(oval(W/2-.008,.232),.962),(oval(W/2,.24),.970),(oval(W/2,.24),1.004),(oval(W/2-.008,.232),1.012)],'nrc_navy'); f_=oval(W/2-.008,.232); b.add(np.column_stack([f_,np.full(len(f_),1.012)]),[np.arange(len(f_))],'nrc_navy'); b.out(R,'rpb',sharp=40,L=L)
    W=1.44; P=L@T4((.085,0,1.014))@R4(-math.radians(20),4,'Y'); b=R.mb(); b.b(-.030,-.004,-W/2+.01,W/2-.01,.0,.50,M['nrc_nlac']); o=R.out(b,'nrc_rpk',.004); o.matrix_world=R.F@P; b=R.mb(); b.b(-.004,.056,-W/2+.01,W/2-.01,.0,.012,M[CH]); b.b(.050,.056,-W/2+.01,W/2-.01,.0,.034,M[CH]); b.b(-.034,.0,-W/2+.004,W/2-.004,.50,.512,M[CH]); b.b(-.02,.10,-W/2+.05,W/2-.05,.548,.560,M[CH]); [b.b(-.024,-.012,y-.006,y+.006,.50,.556,M[CH]) for y in(-W/2+.09,0,W/2-.09)]; o=R.out(b,'nrc_rpt',.0015); o.matrix_world=R.F@P
    b=R.mb(); b.b(.02,.09,-W/2+.07,W/2-.07,.5455,.548,M['nrc_led3']); o=R.out(b,'nrc_rpg',0,glow=True); o.matrix_world=R.F@P; q=R.glow(0,0,0,.05,W-.2,1.2,(1,.90,.76)); q.matrix_world=R.F@P@T4((.075,0,.54))@R4(math.radians(16),4,'Y')
    m=mat('nrc_agbk','#ffffff',.5,coat=.05); N,p=nt(m); t=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeUVMap').outputs[0]); t.image=bpy.data.images.load(texp('nrc_agbook.jpg'),check_existing=True); N.t.links.new(t.outputs[0],p.inputs['Base Color']); o_=N.n('ShaderNodeTexCoord').outputs['Object']; N.t.links.new(N.math('ADD',.42,N.math('MULTIPLY',N.noise(o_,14,5,.6),.22)),p.inputs['Roughness'])
    w,h=.312,.312*1.4; bk=NB(); e=R.mb()
    for i,th in enumerate((.034,.026,.030,.022)):
        y=(-1.5+i)*(w+.052); r=.004; x0,x1=.004,.004+th; u0,u1=(i+.001)/4,(i+.999)/4; zb=.014
        e.b(x0+.002,x1-.002,y-w/2+.004,y+w/2-.005,zb+.004,zb+h-.004,M['nrc_edge']); bk.add([(x1,y-w/2,zb),(x1,y+w/2,zb),(x1,y+w/2,zb+h),(x1,y-w/2,zb+h),(x1-.002,y-w/2,zb),(x1-.002,y+w/2,zb),(x1-.002,y+w/2,zb+h),(x1-.002,y-w/2,zb+h)],[[0,1,2,3],[4,5,1,0],[5,6,2,1],[6,7,3,2],[7,4,0,3]],'nrc_agbk',[(u0,.002),(u1,.002),(u1,.998),(u0,.998)]*2)
        bk.add([(x0,y-w/2,zb),(x1,y-w/2,zb),(x1,y-w/2,zb+h),(x0,y-w/2,zb+h)],[[0,1,2,3]],'nrc_agbk',[(u0,.01),(u0+.004,.01),(u0+.004,.99),(u0,.99)])
    bk.out(R,'rpbook',False,L=P); o=R.out(e,'nrc_rpe',0); o.matrix_world=R.F@P
DIAL=[None]*3; SUNL=[None]
def sundial(R):
    """기울인 앙부일구: 상아석 안면에 시각선(세로)과 절기선(가로)을 금속으로 상감하고, 테두리에 하루 아흔여섯 각의 눈금을 새겼다"""
    n=np.array([math.cos(EL)*math.cos(FA),math.cos(EL)*math.sin(FA),math.sin(EL)]); u=np.array([-math.sin(FA),math.cos(FA),0]); v=np.cross(n,u); C=np.array([SX,SY,SZ]); b=NB()
    disc=lambda r,h,k=144:C+n*h+r*(np.cos(np.linspace(0,TAU,k,endpoint=False))[:,None]*u+np.sin(np.linspace(0,TAU,k,endpoint=False))[:,None]*v)
    cap=lambda r,m,flip:b.grid(np.stack([disc(r*math.sin(a)+1e-4,-r*math.cos(a)) for a in np.linspace(0,math.pi/2,44)]),m,wv=True,flip=flip)
    cap(SR,'nrc_bowl',False); cap(SR+.075,'nrc_brz',True); RO=SR+.235
    pf=lambda L,m:b.grid(np.stack([disc(r,h) for r,h in L]),m,wv=True,flip=True); pf([(SR,0),(SR+.004,.012),(SR+.045,.012),(SR+.045,.004)],CH); pf([(SR+.045,.004),(RO-.045,.004)],'nrc_nlac'); pf([(RO-.045,.004),(RO-.045,.012),(RO-.008,.012),(RO,.004),(RO,-.07),(RO-.01,-.08),(SR+.07,-.08)],CH)
    for i in range(96):
        a=TAU*i/96; d=np.cos(a)*u+np.sin(a)*v; r0,r1=(SR+.06,RO-.06) if i%8==0 else (SR+.10,RO-.06) if i%4==0 else (SR+.135,RO-.06); b.tube([C+d*r0+n*.006,C+d*r1+n*.006],.0065 if i%8==0 else .0032,CH if i%8 or i else 'nrc_rlac',6)
    def line(P,rad_):                                             # 구 안쪽에서 열린 면 아래만 남긴다
        P=np.asarray(P); k=(P-C)@n<-.004; idx=np.nonzero(k)[0]
        if len(idx)<3: return
        for g in np.split(idx,np.nonzero(np.diff(idx)>1)[0]+1):
            if len(g)>2: b.tube(P[g],rad_,'nrc_brz' if rad_>.004 else CHD,6)
    S=SR-.001; ax=FA+math.pi
    for i in range(-24,25):                                       # 시각선: 한 줄이 한 각
        h=ax+math.radians(i*3.75); ph=np.radians(np.linspace(66.55 if i%4 else 0,113.45,70)); line(np.stack([SX+S*np.sin(ph)*math.cos(h),SY+S*np.sin(ph)*math.sin(h),SZ-S*np.cos(ph)],1),.0085 if i%8==0 else .0052 if i%4==0 else .0024)
    for i in range(13):                                           # 절기선 열셋
        d=23.45*math.sin(math.pi*(i-6)/12); ph=math.radians(90+d); a=np.linspace(-1.9,1.9,160)+ax; line(np.stack([SX+S*math.sin(ph)*np.cos(a),SY+S*math.sin(ph)*np.sin(a),np.full(160,SZ-S*math.cos(ph))],1),.0080 if i in(0,6,12) else .0046)
    z=np.linspace(0,1,40); pr=.012+.075*(1-z)**.8*(1-.45*np.exp(-((z-.13)/.05)**2))+.03*np.exp(-((z-.42)/.07)**2)*(1-z); pr=np.where(z>.55,.030+.024*(1-z)/.45,pr); b.lathe((SX,SY,SZ-SR+.0),list(zip(pr,z*(SR))),'nrc_gold',28); b.lathe((SX,SY,SZ),[(max(.080*math.cos(t_),1e-3),.080*math.sin(t_)) for t_ in np.linspace(-math.pi/2,math.pi/2,17)],'nrc_gold',32); b.lathe((SX,SY,SZ-SR),[(.17,.004),(.165,.022),(.13,.03),(.10,.034)],CH,48); agenda_dial(b,C); DIAL[0]=b.out(R,'dial',sharp=32)
    # 받침: 석재 세 단, 우묵한 받침돌, 네 다리
    b=NB(); [b.lathe((SX,SY,0),[(r1,z0),(r1+.012,z0+.012),(r1+.012,z1-.012),(r1,z1),(r0,z1)],'nrc_trav',144) for r1,r0,z0,z1 in((2.75,2.2,.02,.12),(2.25,.95,.12,.22))]; ri=lambda z:math.sqrt(max((SR+.085)**2-(SZ-z)**2,.0)); b.lathe((SX,SY,0),[(1.02,.22),(1.0,.25),(.93,.28),(.90,.36)]+[(ri(.40)+.05,.40),(ri(.40),.40),(ri(.33)+.0,.33)],'nrc_navy',96); DIAL[1]=b.out(R,'dialbase',sharp=30); b=NB(); band(b,SX,SY,2.765,2.785,.022,.040,'nrc_led4',96,FA-.80,FA+.80); band(b,SX,SY,2.265,2.283,.122,.138,'nrc_led4',120,FA-1.35,FA+1.35); b.out(R,'dialled',glow=True); b=NB()
    for a in(78,142,-142,-78):
        a=math.radians(a); d=np.cos(FA+a),np.sin(FA+a); p=C-n*.05+(RO-.03)*(math.sin(a)*u-math.cos(a)*v)
        K=[(SX+1.95*d[0],SY+1.95*d[1],.22),(SX+1.99*d[0],SY+1.99*d[1],.55),(SX+2.02*d[0],SY+2.02*d[1],1.0),((SX+2.02*d[0]+p[0])/2,(SY+2.02*d[1]+p[1])/2,(1.0+p[2])/2+.1),tuple(p)] if p[2]>.9 else [(SX+1.75*d[0],SY+1.75*d[1],.22),(SX+1.8*d[0],SY+1.8*d[1],.42),tuple((np.array([SX+1.8*d[0],SY+1.8*d[1],.42])+p)/2+(0,0,.05)),tuple(p)]
        P=spl(K,10); b.tube(P,np.interp(np.linspace(0,1,len(P)),[0,.1,.5,1],[.075,.05,.038,.045]),CH,14); b.lathe((K[0][0],K[0][1],.22),[(.12,0),(.12,.02),(.09,.035),(.05,.04)],CH,32)
    DIAL[2]=b.out(R,'legs')
    # 해 조명: 둥근 레일을 따라 돈다
    b=NB(); rr=RR; zz=3.37; zs=SZ+RR*math.tan(math.radians(DEC)); b.tube(ring(SX,SY,rr,90,zz,FA-1.08,FA+1.08),.016,CH,10); b.tube(ring(SX,SY,rr+.09,90,zz,FA-1.08,FA+1.08),.007,CH,8)
    for a in np.linspace(-1.05,1.05,8): b.tube([(SX+rr*math.cos(FA+a),SY+rr*math.sin(FA+a),zz),(SX+rr*math.cos(FA+a),SY+rr*math.sin(FA+a),3.6)],.006,CH,8)
    b.out(R,'rail'); s=NB(); s.lathe((0,0,0),[(1e-3,-.085)]+[(.085*math.cos(a),.085*math.sin(a)) for a in np.linspace(-1.5,1.5,18)],'nrc_sun',32); so=s.out(R,'sun',glow=True); h=NB(); h.lathe((0,0,0),[(.03,.075),(.05,.08),(.05,.12),(.012,.14),(.008,.16),(.008,zz-zs-.03),(.03,zz-zs-.02),(.03,zz-zs+.02)],CH,24); h.lathe((0,0,0),[(.098,-.012),(.104,0),(.098,.012),(.094,0)],CH,48); ho=h.out(R,'sunh'); pos=lambda t:FA-math.radians(shade(t))      # 그림자가 화면에서 왼쪽 → 오른쪽으로 가려면 조명은 거꾸로 간다
    f=lambda t:T4((SX+rr*math.cos(pos(t)),SY+rr*math.sin(pos(t)),zs)); I.anim(so,'fn',f); I.anim(ho,'fn',f)
    l=R.spot((0,0,0),(0,0,-1),1500,46,(1,.92,.78)); l.data.shadow_soft_size=.014; l.data.spot_blend=.10; l.matrix_world=R.F; tgt=Vector((SX,SY,SZ-.05)); g=lambda t:(lambda p:T4(p+(tgt-p).normalized()*.12)@(tgt-p).to_track_quat('-Z','Y').to_matrix().to_4x4())(f(t).translation); I.anim(l,'fn',g); l.visible_glossy=False; SUNL[0]=l
def link(name,objs,lights,on):
    """빛 묶기: on 이면 lights 가 objs 만 비추고, 아니면 objs 만 빼고 비춘다"""
    c=bpy.data.collections.new(name); [c.objects.link(o) for o in objs]
    for q in c.collection_objects: q.light_linking.link_state='INCLUDE' if on else 'EXCLUDE'
    for l in lights: l.light_linking.receiver_collection=c
def sundial_light(R):
    """해 조명은 해시계만 비추고(벽으로 새지 않게), 방의 다른 조명은 오목한 안면을 비추지 않아 그림자가 진하다"""
    inv=R.F.inverted(); link('nrc_ll_sun',DIAL,[SUNL[0]],True); link('nrc_ll_room',DIAL[:1],[o for o in bpy.data.objects if o.type=='LIGHT' and o is not SUNL[0] and (o.data.type!='SUN') and (inv@o.matrix_world.translation).x>R.PX[1]+.2 and o.name.startswith('rl')],False)
def ridge(yc,w,h,k,seed,z0):
    """봉우리 윤곽: 둥근 어깨가 겹친 가파른 산"""
    u=np.linspace(-1,1,221); s=np.abs(u); z=h*(1-s**2.6)**.62*(1-.05*np.cos(u*7+seed)*(1-s))+.03*h*np.sin(u*11+seed*2)*(1-u**2); return np.stack([yc+w*u*k*(1+.05*np.sin(z*k*4+seed)),z0+np.maximum(z*k,0)],1)
def vnoise(x,y,seed):
    G=np.random.RandomState(seed).rand(97,97); xi,yi=np.floor(x).astype(int),np.floor(y).astype(int); a,b=x-xi,y-yi; a,b=a*a*a*(a*(a*6-15)+10),b*b*b*(b*(b*6-15)+10); g=lambda i,j:G[(xi+i)%97,(yi+j)%97]; return (g(0,0)*(1-a)+g(1,0)*a)*(1-b)+(g(0,1)*(1-a)+g(1,1)*a)*b
def rock(name,f,**k):
    """깎은 돌: 골이 깊은 곳은 때가 앉아 짙다(UV 의 v 에 골의 깊이를 담는다)"""
    m=stone(name,f,**k); N,p=nt(m); l=p.inputs['Base Color'].links[0]; c=l.from_socket; v=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]).outputs[1]; N.t.links.new(N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=1,i6=c,i7=N.ramp(v,[(0,'#5d5348' if f=='trav' else '#46546f'),(.42,'#cfc6b8' if f=='trav' else '#b4c0d8'),(1,'#ffffff')])).outputs[2],p.inputs['Base Color']); return m
def peaks(R):
    """일월오봉: 도톰한 석판을 여섯 겹씩 쌓은 다섯 봉우리(겹마다 머리를 둥글려 깎았다), 설화석고 달과 붉은 해, 남색 돌 물결"""
    xw=R.END-.15; Y0,Y1=.55,11.15; Z0=.14; s=R.mb(); s.b(xw-.02,xw,Y0,Y1,Z0,3.5,M['nrc_navyp']); s.b(xw-.88,xw,Y0-.06,Y0,.02,3.55,M[CH]); s.b(xw-.88,xw,Y1,Y1+.05,.02,3.55,M[CH]); s.b(xw-.5,xw,Y0,Y1,3.44,3.55,M['nrc_plas']); s.b(xw-.92,xw,Y0-.06,Y1+.05,.02,Z0+.02,M['nrc_navy']); s.b(xw-.46,xw,Y0,Y1,Z0,Z0+.44,M['nrc_navyp']); R.out(s,'nrc_opan',.004); led=NB(); cyy=6.1
    rock('nrc_rk0','trav',scale=2.4,rough=1.0,val=1.04,sat=.6,bump=.4,spread=.12); rock('nrc_rk1','navy',scale=1.7,tint='#7c9ade',rough=1.05,val=1.12,gam=1.2,sat=1.05,bump=.1,coat=.2,spread=.22); rock('nrc_rk2','trav',scale=1.5,tint='#b3a48c',rough=1.1,val=.95,sat=.55,bump=.5,spread=.12)
    for yc,w,h,m,d,sd in((cyy,1.55,2.72,'nrc_rk0',.03,5),(cyy+2.05,1.32,2.12,'nrc_rk1',.10,3),(cyy-2.05,1.32,2.12,'nrc_rk1',.10,8),(cyy+3.85,1.25,1.62,'nrc_rk2',.18,2),(cyy-3.85,1.35,1.62,'nrc_rk2',.18,11)):
        r_=np.random.RandomState(sd); b0=np.array([yc,Z0]); g=NB(); J=6; sx=1 if yc<cyy else -1 if yc>cyy else .6
        for j in range(J):                                        # 뒤에서 앞으로 한 겹씩. 겹마다 윗머리는 둥글게 나오고 아래로 갈수록 물러나 다음 겹의 그늘에 든다
            q_=(1.,.87,.735,.60,.465,.33)[j]; E=ridge(yc,w*(q_+.02*j/J),h*q_,1.,sd+j*(.55+.1*r_.rand()),Z0); E=(E-b0)*(1+.012*np.sin(np.linspace(0,1,len(E))*(23+5*j)+sd+j))[:,None]+b0; E[:,0]=np.clip(E[:,0]+sx*.035*j*np.clip((E[:,1]-Z0)/h,0,1),Y0+.01,Y1-.01)
            x0=xw-d-.036*j; lip=.078; ra=.030; ln_=np.linalg.norm(E-b0,axis=1); a=np.linspace(0,math.pi/2,8); prof=[(0.,.0)]+[(ra*(1-math.cos(t)),lip-ra+ra*math.sin(t)) for t in a]+[(ra+u,lip-.040*(3*(v:=min(u/.46,1))**2-2*v**3)) for u in(.03,.07,.12,.18,.25,.33,.42,.52)]      # (가장자리에서 안으로 들어간 거리, 벽에서 나온 깊이)
            P=[]; cav=[]
            for e_,dp in prof+[(9.,lip-.040)]:
                k=np.maximum(1-e_/ln_,.02); y,z=(b0+(E-b0)*k[:,None]).T; dp_=np.zeros(len(E))+dp+(0 if e_<.02 else .010*(vnoise(y*2.6+30+j,z*2.6+9,sd+j)-.5)+.004*(vnoise(y*11+3,z*7+40,sd+j+4)-.5))*min(e_/.06,1); P.append(np.stack([x0-dp_,y,z],-1)); cav.append(np.full(len(E),1. if e_<.10 else 1-.55*min((e_-.10)/.30,1)))
            cav=np.stack(cav,1); g.grid(np.stack(P,1),m,uv=np.stack([np.zeros(cav.size),cav.ravel()],1))
            if j==0: q=b0+(E-b0)*(.994,.995); q=q[(q[:,0]>Y0)&(q[:,0]<Y1)][::4]; led.tube(np.column_stack([np.full(len(q),xw-d+.012),q]),.007,'nrc_halo3',6)
        g.out(R,'peak',sharp=60)
    led.out(R,'pkled',glow=True)
    # 해와 달: 도톰한 원판. 뒤에서 새어 나온 빛이 벽을 은은히 적신다
    for y,m,h in((cyy-3.35,'nrc_red','nrc_ledr'),(cyy+3.35,'nrc_moon','nrc_led3')):
        rr=.45; t=np.linspace(0,math.pi/2,16); P=[(rr,.0),(rr,.055)]+[(rr-.035+.035*math.cos(q),.055+.03*math.sin(q)) for q in t[1:]]+[(rr*.8,.092),(rr*.55,.099),(rr*.28,.103),(1e-3,.104)]; a=np.arange(96)*TAU/96; b=NB(); b.grid(np.stack([np.stack([np.full(96,xw-.06-z),y+q*np.cos(a),2.80+q*np.sin(a)],1) for q,z in P],0),m,wv=True); b.out(R,'lum',glow=True,sharp=50); c=np.linspace(0,TAU,97)
        b=NB(); b.tube(np.stack([np.full(97,xw-.075),y+(rr+.010)*np.cos(c),2.80+(rr+.010)*np.sin(c)],1),.011,CH,10); b.out(R,'lumr'); b=NB(); b.tube(np.stack([np.full(97,xw-.035),y+(rr-.02)*np.cos(c),2.80+(rr-.02)*np.sin(c)],1),.012,h,6); b.out(R,'lumh',glow=True)
    # 물결: 둥글게 굴린 동심원 골. 남색 돌 한 가지로 눌러 제목 뒤가 조용하다
    W=[]; a=np.linspace(0,math.pi,49)
    for k,m in enumerate(('nrc_wv0','nrc_wv1')):
        b=NB(); pr=[(.312,.06),(.312,.012)]
        for j in range(5): r1=.31-.062*j; pr+=[(r1-.031+.031*math.cos(q),-.013*j-.024*math.sin(q)) for q in np.linspace(.15,math.pi-.15,9) if r1-.031+.031*math.cos(q)>0]
        b.grid(np.stack([np.stack([np.full(49,x),r_*np.cos(a),r_*np.sin(a)],1) for r_,x in pr]),m); b.tube(np.stack([np.full(49,.0),.312*np.cos(a),.312*np.sin(a)],1),.0048,CH,6); W.append(b.mesh(f'wave{k}',sharp=50))
    sc=(Y1-Y0)/17/.62
    for row in range(5):
        for i in range(17+row%2):
            y=Y0+.62*sc*(i+(.5 if row%2==0 else 0)); k=int((i*5+row*3)%7==0)
            if Y0+.05<y<Y1-.05: put(R,W[k],'wv',T4((xw-.56-.045*row,y,Z0+.50-.155*row*sc))@Matrix.Scale(sc,4))
    for y in np.arange(Y0+1.2,Y1,2.1): wash(R,xw-.98,y,3.40,.1,1.9,30,k=.34)
def rafters(R):
    """부챗살로 뻗은 서까래와 짙은 남색 천장. 가운데 둥근 나무 받침이 끝을 받고, 끝마다 황동 마구리를 끼운다"""
    x0,x1=R.PX[1]+.12,R.END-.12; y0,y1=.95,YA-.17; c=R.mb(); c.b(x0,x1,y0,y1,3.60,3.64,M['nrc_navyp']); R.out(c,'nrc_c3',0); b=NB(); q=NB(); n=60; rs=np.random.RandomState(9)
    for i in range(n):
        a=TAU*(i+.5)/n; d=(math.cos(a),math.sin(a)); s=min((x1-SX)/d[0] if d[0]>1e-6 else (x0-SX)/d[0] if d[0]<-1e-6 else 99,(y1-SY)/d[1] if d[1]>1e-6 else (y0-SY)/d[1] if d[1]<-1e-6 else 99); r0=1.98 if i%2 else 1.24; at=lambda r:(SX+d[0]*r,SY+d[1]*r,3.525)
        if s>r0+.3: b.log(at(r0+.05),at(s),.068,'nrc_raf',20,rs.uniform(0,9)); q.tube([at(r0-.012),at(r0-.012+.0001),at(r0+.10)],[.064,.0725,.0725],CH,20); q.tube([at(r0+.13),at(r0+.145)],.0705,CH,20)
    b.out(R,'raft',sharp=50); q.out(R,'raftc',sharp=50); b=NB(); q=NB(); l=NB(); m=24                                    # 받침판: 결이 바깥으로 뻗는 스물네 쪽
    for i in range(m):
        a0,a1=TAU*(i+.012)/m,TAU*(i+.988)/m; a=np.linspace(a0,a1,7); rr=np.array([.40,.415,1.045,1.06]); zz=np.array([3.412,3.405,3.405,3.412]); G=np.stack([np.stack([SX+rr*math.cos(t),SY+rr*math.sin(t),zz],1) for t in a]); b.grid(G,'nrc_raf',uv=np.stack(np.broadcast_arrays((a-a.mean())[:,None]*rr[None]+i*.317,rr[None]+i*.53),-1).reshape(-1,2))
    b.grid(np.stack([np.stack([SX+1.055*np.cos(t),SY+1.055*np.sin(t),np.full(97,z)],1) for t in(np.linspace(0,TAU,97),) for z in(3.41,3.60)],1),'nrc_nlac'); b.out(R,'hub',sharp=40); band(q,SX,SY,1.06,1.10,3.395,3.60,CH,96); band(q,SX,SY,.372,.398,3.385,3.60,CH,72); q.lathe((SX,SY,3.40),[(1e-3,-.055),(.10,-.050),(.17,-.028),(.20,.0),(.20,.03)],CH,48); q.out(R,'hubm',sharp=40); band(l,SX,SY,.335,.368,3.43,3.445,LED,72); l.out(R,'raftl',glow=True); c=R.mb(); c.cyl((SX,SY,3.45),.372,.15,M['nrc_nlac'],48); R.out(c,'nrc_hubb',0)
    for i in range(12): a=TAU*(i+.5)/12; k=min(4.4,abs((y1-SY)/math.sin(a)) if math.sin(a)>0 else abs((y0-SY)/math.sin(a)))*.82; wash(R,SX+k*math.cos(a),SY+k*math.sin(a),2.95,.9,.9,24,True)
def room3(R):
    mat('nrc_sun','#ffc988',.2,emit=4); agenda_mats(); mat('nrc_halo3','#ffd6a0',.5,emit=20)
    stone('nrc_wv0','navy',1.4,tint='#6c88c6',rough=1.1,val=.95,gam=1.25,sat=1.0,bump=0,spread=.35); stone('nrc_wv1','trav',1.6,tint='#cbbfa9',rough=1.1,val=.9,sat=.55,bump=.2,spread=.15); stone('nrc_ring3','navy',2.8,tint='#5877bb',rough=.85,val=.72,gam=1.4,sat=1.1,bump=0,coat=.25,spread=0)
    for k,c0,c1,e in(('nrc_red','#d4452a','#6a0f0a',.50),('nrc_moon','#ffeccb','#b79a6c',.62)):      # 뒤에서 비친 설화석고: 결을 따라 밝기가 다르고 가장자리가 짙다
        m=mat(k,c1,.22,emit=e,coat=.7); N,p=nt(m); f=N.n('ShaderNodeLayerWeight',Blend=.42).outputs['Facing']; o=N.n('ShaderNodeTexCoord').outputs['Object']; q=N.noise(o,2.6,7,.62); v=N.noise(N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=o,i1=N.n('ShaderNodeVectorMath',{'operation':'SCALE'},i0=N.n('ShaderNodeTexNoise',Vector=o,Scale=2.2,Detail=4).outputs['Color'],Scale=.7).outputs[0]).outputs[0],3.4,5,.7); vn=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=N.math('ABSOLUTE',N.math('SUBTRACT',v,.5)),From_Min=0.,From_Max=.05,To_Min=.55,To_Max=0.).outputs[0]
        N.t.links.new(N.mix(N.math('MINIMUM',N.math('ADD',N.math('ADD',N.math('MULTIPLY',f,.9),N.math('MULTIPLY',N.math('SUBTRACT',q,.38),1.5)),vn),1),hexc(c0),hexc(c1)),p.inputs['Emission Color'])
    sundial(R); peaks(R); rafters(R); agenda_floor(R); agenda_time(R); reports(R); b=NB(); x0,x1=R.PX[1],R.END
    # 바닥: 다섯 표석이 놓이는 남색 돌 띠와 황동 테, 받침 둘레의 짧은 눈금
    r0,r1=FR-.46,FR+.46; a0,a1=FA-3.2,FA+2.05; a=np.linspace(a0,a1,420); clipy=lambda P:P[(P[:,1]<11.27)&(P[:,1]>.62)]; g=lambda r,z:np.stack([SX+r*np.cos(a),SY+r*np.sin(a),np.full(420,z)],1); k=(g(r1,0)[:,1]<11.27)&(g(r1,0)[:,1]>.62)&(g(r0,0)[:,1]>.62); q=np.nonzero(k)[0]; a=a[q[0]:q[-1]+1]; g=lambda r,z:np.stack([SX+r*np.cos(a),SY+r*np.sin(a),np.full(len(a),z)],1)
    fl=NB(); fl.grid(np.stack([g(r0,.0212),g(r1,.0212)],1),'nrc_ring3'); fl.out(R,'ring3',sharp=30); [strip(b,g(r,0),.018,.0222,CH) for r in(r0,r1)]; [strip(b,np.array([dpt(r0,q_),dpt(r1,q_)]),.007,.0219,CH) for q_ in np.arange(-90,91,7.5) if dpt(r1,q_)[1]<11.2]
    for i in range(-24,25): q=np.linspace(2.92,3.10 if i%4 else 3.24,3); P=np.stack([SX+q*np.cos(FA+math.radians(i*3.75)),SY+q*np.sin(FA+math.radians(i*3.75))],1); P=clipy(P); len(P)==3 and strip(b,P,.012 if i%4==0 else .006,.0222,CH)
    b.out(R,'hours',sharp=30); b=NB()
    bx,by0,by1=50.05,5.35,8.75; ys=np.arange(by0,by1,.0115); w=.017*np.abs(np.sin((ys-by0)*36.5)); f=lambda x,z:np.stack([np.broadcast_to(x,ys.shape),ys,np.full(len(ys),z)],1)      # 부조 앞의 긴 돌 의자 하나(골을 판 옆면, 모직 방석 넷)
    for s_ in(-1,1): b.grid(np.stack([f(bx+s_*(.24-w),.10),f(bx+s_*(.24-w),.36)]),'nrc_trav')
    q=R.mb(); q.b(bx-.27,bx+.27,by0-.03,by1+.03,.36,.415,M['nrc_trav']); q.b(bx-.19,bx+.19,by0+.05,by1-.05,.02,.10,M['nrc_brz']); q.b(bx-.222,bx+.222,by0,by0+.02,.10,.36,M['nrc_trav']); q.b(bx-.222,bx+.222,by1-.02,by1,.10,.36,M['nrc_trav']); R.out(q,'nrc_seatt',.007); n=4; q=(by1-by0)/n
    for i in range(n): c=R.mb(); c.b(bx-.225,bx+.225,by0+q*i+.008,by0+q*(i+1)-.008,.416,.488,M['nrc_fabr' if i==0 else 'nrc_fab']); R.out(c,'nrc_cush',.016,True)
    b.out(R,'seat',sharp=50)
    b=R.mb(); q=x0+9; b.b(q-4,q+4,15.6,18.9,.02,.035,M['nrc_rug']); R.out(b,'nrc_rug3',.008); [place('mid_century_lounge_chair',R.F,x,y,.035,a) for x,y,a in((q-1.6,16.4,2.8),(q+1.6,16.4,-2.8),(q-1.6,18.2,.4),(q+1.6,18.2,-.4))]; place('coffee_table_round_01',R.F,q,17.3,.035)
    for x in(x0+2,x1-2): tree_(R,x,18.4,1.25,x)
def finale(R):
    """통로 끝 벽감: 빛나는 석재 앞의 큰 달항아리"""
    x=R.END-.15; b=R.mb(); g=R.mb(); t=R.mb(); g.b(x-.03,x-.02,11.95,14.05,.30,2.75,M['nrc_ronyx']); [t.b(x-.10,x,y-.02,y+.02,.28,2.77,M[CH]) for y in(11.93,14.07)]; [t.b(x-.10,x,11.91,14.09,z-.02,z+.02,M[CH]) for z in(.28,2.77)]; R.out(g,'nrc_fing',0,glow=True); R.out(t,'nrc_fint',.004); b.b(x-1.25,x-.35,12.55,13.45,.02,.52,M['nrc_trav']); b.b(x-1.27,x-.33,12.53,13.47,.52,.56,M['nrc_navy']); R.out(b,'nrc_finp',.008); J=NB(); jar(J,(x-.80,13,.56),2.35); J.out(R,'finjar'); R.spot((x-2.6,12.6,3.2),(x-.80,13,1.1),110,34,WM)
def general(R):
    """낮의 고른 밝기와 새벽·노을의 하늘빛: 그 시간대에만 있고 밤에는 남지 않는다"""
    for x,y,z,w,h,e in [(x,y,3.15,2.6,1.6,95) for x in(2.6,) for y in(3.4,8.4)]+[(x,y,3.44,2.6,2.0,95) for x in(21,26,31) for y in(3.4,8.2)]+[(x,y,3.38,2.8,2.0,105) for x in(38.5,43,48,51.6) for y in(3.2,8.4)]: env(R,x,y,z,w,h,e*.72,'day',(1,.985,.955))
    for x,z,w,e in((9.5,3.02,13,150),(27,3.44,13,130),(45,3.38,13,130)): env(R,x,6,z,w,8,e,'dusk',(.62,.70,1)); env(R,x,6,z,w,8,e*1.1,'dawn',(.84,.90,1))
    for x in(4,9,14,22,27,32,40,45,50): R.light(x,17.2,3.24,3,1.6,52,(1,.98,.95))
def build(R): mats(); shellN(R); general(R); room1(R); room2(R); room3(R); finale(R); sundial_light(R)
