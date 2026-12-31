"""한국법제연구원(KLRI) 내부: 규칙이 사람에게 닿는 순간. 배치와 사물은 모두 창작.
  1 입법조사평가센터 · 파문: 금속 막대 3,400개가 선 둥근 들판에 금빛 추가 내려앉으면 안쪽부터 바깥으로 물결이 번진다. 추는 새 법, 막대는 그 법을 겪는 사람들(3,400은 2025년 국민법의식 실태조사 대상 가구 수). 가장자리의 키 작은 막대는 미래세대
  2 규제혁신법제팀 · 열리는 미로: 허리 높이의 흰 돌벽이 하나씩 바닥으로 내려가 곧은 길이 열리고 전동 킥보드가 지나간다. 양옆의 낮은 옥색 유리벽은 남는다(막는 규제는 걷고 안전 규칙은 남긴다)
  3 지속가능·기후변화법제팀 · 접히는 굴뚝: 금빛 해 앞에 선 붉고 흰 발전소 굴뚝이 위에서부터 한 단씩 접혀 밑동만 남고, 그 안에 서 있던 태양광 판이 부채처럼 펼쳐지면 둘레의 집에 불이 하나씩 켜진다(석탄화력 폐지와 햇빛소득마을)
공통 언어: 잿빛으로 가라앉힌 석재 통로와 먹빛 전시장, 흰 돌, 옥색 유리의 은은한 빛, 방마다 금색 한 점. 그림은 tex_klri.py. 동작은 방마다 12초"""
from real import *
TAU=2*math.pi; PI=math.pi; T4=Matrix.Translation; R4=Matrix.Rotation; WM=(1,.955,.895); I4=Matrix.Identity(4)
YA,YB=11.2,14.8; HC=3.34                                         # 통로 양옆 보, 먹빛 천장 높이
ACT={0:12,1:12,2:12}
LABS=[ # 연구실 멈춤: 이름, 카메라, 시선, 렌즈
 ('assess',(3.0,12.0,2.35),(10.1,6.32,1.30),23),('reform',(19.3,12.2,2.15),(26.2,8.1,.76),26),('climate',(37.4,12.4,1.72),(42.2,8.45,1.06),25)]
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
    def tube(s,P,r,m,n=8,cap=True,us=None):
        P=np.asarray(P,'f8'); K=len(P); r=np.broadcast_to(np.asarray(r,'f8'),(K,)); d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-12
        u=np.cross(d[0],(0,0,1.)); u=u if np.linalg.norm(u)>1e-3 else np.array([1.,0,0]); a=np.arange(n)*TAU/n; c,q=np.cos(a),np.sin(a); O=np.empty((K,n,3))
        for i in range(K): u=u-d[i]*(u@d[i]); u/=np.linalg.norm(u)+1e-12; w=np.cross(d[i],u); O[i]=P[i]+r[i]*(c[:,None]*u+q[:,None]*w)
        s.grid(O,m,wv=True,uv=None if us is None else np.stack([np.repeat(np.asarray(us,'f8'),n),np.zeros(K*n)],1))
        if cap: s.add(O[0],[np.arange(n)[::-1]],m); s.add(O[-1],[np.arange(n)],m)
    def lathe(s,c,prof,m,n=48):
        a=np.arange(n)*TAU/n; P=np.stack([np.stack([c[0]+r*np.cos(a),c[1]+r*np.sin(a),np.full(n,c[2]+z)],-1) for r,z in prof],1); s.grid(P,m,wu=True)
    def box(s,x0,x1,y0,y1,z0,z1,m): s.add([(x,y,z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    def prism(s,P,z0,z1,m):
        n=len(P); s.add([(x,y,z) for z in(z0,z1) for x,y in P],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m); s.add([(x,y,z1) for x,y in P],[tuple(range(n))],m); s.add([(x,y,z0) for x,y in P],[tuple(range(n))[::-1]],m)
    def mesh(s,name,smooth=True,sharp=38):
        V=np.concatenate(s.V); me=bpy.data.meshes.new('klri_'+name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype('f4').ravel()); L=np.concatenate([f.ravel() for f in s.F]); T=np.concatenate([np.full(len(f),f.shape[1]) for f in s.F])
        me.loops.add(len(L)); me.loops.foreach_set('vertex_index',L.astype('i4')); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start',np.concatenate([[0],np.cumsum(T)[:-1]]).astype('i4')); me.polygons.foreach_set('material_index',np.concatenate(s.MI)); me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.concatenate(s.U).astype('f4').ravel())
        for m in s.ms: me.materials.append(M[m])
        me.update(calc_edges=True); me.validate()
        if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(sharp))
        return me
    def out(s,R,name,L=None,glow=False,bevel=0,smooth=True,sharp=38): return ob(R,s.mesh(name,smooth,sharp),name,L,glow,bevel)
def ob(R,me,name,L=None,glow=False,bevel=0):
    o=bpy.data.objects.new('klri_'+name,me); bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@(L or Matrix())
    if glow: o['lg']='glow'
    if bevel: q=o.modifiers.new('b','BEVEL'); q.width=bevel; q.segments=2; q.limit_method='ANGLE'
    return o
def arc(cx,cy,r,z=0.,n=96,a0=0.,a1=TAU): a=np.linspace(a0,a1,n+1); return np.stack([cx+r*np.cos(a),cy+r*np.sin(a),np.full(n+1,z)],1)
def band(b,cx,cy,r0,r1,z0,z1,m,n=128,a0=0.,a1=TAU):
    """원호 띠(사각 단면)"""
    f=lambda r,z:arc(cx,cy,r,z,n,a0,a1); b.grid(np.stack([f(r0,z0),f(r1,z0),f(r1,z1),f(r0,z1)],1),m,wv=True)
    if a1-a0<TAU-1e-6:
        for i,fl in((0,1),(n,-1)): b.add([f(r,z)[i] for r,z in((r0,z0),(r1,z0),(r1,z1),(r0,z1))],[[0,1,2,3][::fl]],m)
def spl(P,n=10):
    P=np.asarray(P,'f8'); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); t=(np.arange(n)/n)[:,None]; o=[]
    for i in range(1,len(Q)-2): a,b,c,d=Q[i-1:i+3]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.vstack(o+[P[-1:]])
def panels(b,ax,at,u0,u1,z0,z1,w,m,face=-1,th=.028,gap=.005):
    """벽 판재: ax='x' 면은 x=at 에 서고 y 로 이어진다"""
    n=max(1,round((u1-u0)/w)); q=(u1-u0)/n
    for i in range(n):
        a,c=u0+q*i+gap/2,u0+q*(i+1)-gap/2
        if ax=='x': b.b(at,at+face*th,a,c,z0,z1,M[m])
        else: b.b(a,c,at,at+face*th,z0,z1,M[m])
def sky(R,x,y,w,h,e,z=3.2):
    """낮과 새벽에만 있는 하늘빛 채움. 밤에는 꺼져 어둠이 산다"""
    for g,k,c in(('env_day',1.,(.97,.985,1)),('env_dawn',.42,(1,.94,.88)),('env_dusk',.16,(1,.9,.86))): o=R.light(x,y,z,w,h,e*k,c); o['lg']=g
def up(o): o.matrix_world=o.matrix_world@R4(PI,4,'X'); return o
# ================= 재질 =================
def stone(name,f,scale,rough=1.,val=1.,sat=1.,slab=None,bump=.12,spread=.08,jc='#77756f',jw=.0014,coat=0,oy=0.,tint=None):
    """석재: 판마다 무늬 자리와 밝기가 다르다. slab=(가로,세로) 바닥판과 줄눈, 없으면 떨어진 조각마다"""
    m=mat(name,'#ffffff',.5,coat=coat); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; J=None
    if slab:
        q=N.n('ShaderNodeSeparateXYZ',i0=o); yy=N.math('SUBTRACT',q.outputs[1],oy); row=N.math('FLOOR',N.math('DIVIDE',yy,slab[1])); fx=N.math('ADD',N.math('DIVIDE',q.outputs[0],slab[0]),N.math('MULTIPLY',N.math('MODULO',row,2),.5)); fy=N.math('DIVIDE',yy,slab[1])
        rn=N.n('ShaderNodeTexWhiteNoise',{'noise_dimensions':'3D'},Vector=N.n('ShaderNodeCombineXYZ',i0=N.math('FLOOR',fx),i1=row).outputs[0]); e=lambda v,s:N.math('GREATER_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',v),.5)),.5-jw/s); J=N.math('MAXIMUM',e(fx,slab[0]),e(fy,slab[1]))
    else: rn=N.n('ShaderNodeTexWhiteNoise',{'noise_dimensions':'1D'},W=N.math('MULTIPLY',N.n('ShaderNodeNewGeometry').outputs['Random Per Island'],91.7))
    v=N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=o,i1=N.n('ShaderNodeVectorMath',{'operation':'SCALE'},i0=rn.outputs['Color'],Scale=23.).outputs[0]).outputs[0]; mp=N.n('ShaderNodeMapping',Vector=v,Scale=(1/scale,)*3).outputs[0]
    def im(s,cs): x=N.n('ShaderNodeTexImage',{'projection':'BOX','projection_blend':.12},Vector=mp); x.image=bpy.data.images.load(f'{I.TX}klri_{f}_{s}.jpg',check_existing=True); x.image.colorspace_settings.name=cs; return x.outputs[0]
    c=N.n('ShaderNodeHueSaturation',Saturation=sat,Value=N.math('MULTIPLY',val,N.math('ADD',1-spread/2,N.math('MULTIPLY',rn.outputs['Value'],spread))),Color=im('c','sRGB')).outputs[0]
    if tint: c=N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=1,i6=c,i7=hexc(tint)).outputs[2]
    r=N.math('MULTIPLY',im('r','Non-Color'),rough)
    if J: c=N.mix(J,c,hexc(jc)); r=N.math('ADD',r,N.math('MULTIPLY',J,.5))
    N.t.links.new(c,p.inputs['Base Color']); N.t.links.new(r,p.inputs['Roughness'])
    if bump: N.t.links.new(N.n('ShaderNodeBump',Strength=bump,Distance=.004,Height=im('h','Non-Color')).outputs[0],p.inputs['Normal'])
    return m
def metal(name,col,rough=.24,var=.12,sc=6,stretch=(1,1,1),coat=0):
    m=mat(name,col,rough,1,coat=coat); N,p=nt(m); v=N.n('ShaderNodeMapping',Vector=N.n('ShaderNodeTexCoord').outputs['Object'],Scale=stretch).outputs[0]; a=N.noise(v,sc,6,.62); b=N.noise(v,sc*9,3,.6); q=N.math('ADD',N.math('MULTIPLY',a,.65),N.math('MULTIPLY',b,.35)); N.t.links.new(N.math('ADD',rough-var/2,N.math('MULTIPLY',q,var)),p.inputs['Roughness']); c=hexc(col)
    N.t.links.new(N.mix(a,tuple(x*.86 for x in c[:3])+(1,),tuple(min(1,x*1.1) for x in c[:3])+(1,)),p.inputs['Base Color']); return m
def jade(name,e0,e1,z0=0.,h=.3,scale=1.6,op=1.,cx=None,rr=1.,deep='#4c9c88',hi='#e4fbf0',base='#4d9784',var=1.1):
    """부어 만든 옥색 유리: 결마다 두께가 달라 빛이 고르지 않다. 빛은 z0 에서 가장 밝고 h 만큼 올라가며 잦아든다(cx 가 있으면 그 점에서 반지름 rr 로). op<1 이면 뒤가 비친다"""
    m=mat(name,base,.10,coat=.6); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; mp=N.n('ShaderNodeMapping',Vector=o,Scale=(1/scale,)*3).outputs[0]; t=N.n('ShaderNodeTexImage',{'projection':'BOX','projection_blend':.25},Vector=mp); t.image=bpy.data.images.load(I.TX+'klri_jade.jpg',check_existing=True); t.image.colorspace_settings.name='Non-Color'; k=t.outputs[0]
    if cx: q=N.n('ShaderNodeVectorMath',{'operation':'LENGTH'},i0=N.n('ShaderNodeVectorMath',{'operation':'SUBTRACT'},i0=o,i1=cx).outputs[0]).outputs['Value']; f=N.math('EXPONENT',N.math('MULTIPLY',N.math('POWER',N.math('DIVIDE',q,rr),2.),-1.))
    else: q=N.math('MAXIMUM',N.math('SUBTRACT',N.n('ShaderNodeSeparateXYZ',i0=o).outputs[2],z0),0); f=N.math('EXPONENT',N.math('MULTIPLY',q,-1/h))
    g=N.math('MULTIPLY',N.math('ADD',1-var*.5,N.math('MULTIPLY',k,var)),N.math('MULTIPLY_ADD',f,e1,e0)); N.t.links.new(g,p.inputs['Emission Strength']); N.t.links.new(N.mix(N.math('MINIMUM',N.math('MULTIPLY',N.math('ADD',f,N.math('MULTIPLY',N.math('SUBTRACT',k,.5),.8*var)),.8),1),hexc(deep),hexc(hi)),p.inputs['Emission Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=.25,Distance=.01,Height=k).outputs[0],p.inputs['Normal'])
    if op<1: tr=N.n('ShaderNodeBsdfTransparent',Color=hexc('#a9e6d3')); out=[n for n in N.t.nodes if n.type=='OUTPUT_MATERIAL'][0]; N.t.links.new(N.n('ShaderNodeMixShader',i0=op,i1=tr.outputs[0],i2=p.outputs[0]).outputs[0],out.inputs[0])
    return m
def lamp_mat(name,col,e,base='#12161a',line=False):
    """물체 색(o.color[0], 0..1)이 커지면 켜지는 빛. line: UV 의 u 를 따라 앞에서부터 차오른다"""
    m=mat(name,base,.25,1. if line else 0.,coat=.4); N,p=nt(m); v=N.n('ShaderNodeSeparateColor',i0=N.n('ShaderNodeObjectInfo').outputs['Color']).outputs[0]
    if line: u=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]).outputs[0]; v=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=N.math('SUBTRACT',N.math('MULTIPLY',v,1.15),u),**{'From Min':0.,'From Max':.15}).outputs[0]
    p.inputs['Emission Color'].default_value=hexc(col); N.t.links.new(N.math('MULTIPLY',v,e),p.inputs['Emission Strength']); return m
def rod_mat():
    """막대: 결이 있는 강철. 물결이 지나 솟는 동안(o.color[0]) 끝이 옅은 옥빛으로 밝아진다"""
    m=metal('klri_rod','#dde1e2',.20,.12,8,(6,6,1)); N,p=nt(m); v=N.n('ShaderNodeSeparateColor',i0=N.n('ShaderNodeObjectInfo').outputs['Color']).outputs[0]; z=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']).outputs[2]; p.inputs['Emission Color'].default_value=hexc('#d6fbec'); N.t.links.new(N.math('ADD',N.math('MULTIPLY',v,N.math('MULTIPLY',N.math('EXPONENT',N.math('MULTIPLY',z,1/.075)),1.15)),N.math('MULTIPLY',N.math('EXPONENT',N.math('MULTIPLY',z,1/.012)),.38)),p.inputs['Emission Strength']); m.cycles.emission_sampling='NONE'
def painted(name,col,dirt='#6d665d',k=.35):
    """콘크리트에 칠한 도장: 거푸집 줄눈, 빗물 자국, 얇게 바랜 자리"""
    m=mat(name,col,.55); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; a=N.noise(N.n('ShaderNodeMapping',Vector=o,Scale=(9,9,.8)).outputs[0],2.2,5,.6); b=N.noise(o,7,5,.6); z=N.n('ShaderNodeSeparateXYZ',i0=o).outputs[2]; j=N.math('GREATER_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',N.math('DIVIDE',z,.14)),.5)),.487); s=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=N.math('ADD',N.math('MULTIPLY',a,.6),N.math('MULTIPLY',b,.4)),**{'From Min':.46,'From Max':.72}).outputs[0]; c=hexc(col)
    x=N.mix(N.math('MULTIPLY',s,k),c,hexc(dirt)); x=N.mix(N.math('MULTIPLY',j,.35),x,tuple(q*.4 for q in c[:3])+(1,)); N.t.links.new(x,p.inputs['Base Color']); N.t.links.new(N.math('ADD',.42,N.math('MULTIPLY',b,.3)),p.inputs['Roughness']); N.t.links.new(N.n('ShaderNodeBump',Strength=.25,Distance=.003,Height=N.math('SUBTRACT',N.noise(o,60,4,.6),N.math('MULTIPLY',j,1.5))).outputs[0],p.inputs['Normal']); return m
def kmats():
    stone('klri_sw','wht',2.6,rough=.72,val=1.0); stone('klri_fw','wht',2.8,rough=.36,val=.40,slab=(1.2,1.2),oy=.8,bump=.05); stone('klri_lane','wht',2.2,rough=.34,val=.84,slab=(60,60),bump=.05); stone('klri_fi','ink',2.8,rough=.46,val=.95,slab=(1.5,1.5),bump=.03,spread=.3,jc='#050607'); stone('klri_si','ink',2.4,rough=1.15,val=1.15,spread=.25,bump=.2); stone('klri_ring','ink',3.0,rough=1.7,val=1.25,spread=0,bump=.05); stone('klri_stage','ink',3.4,rough=.62,val=1.0,spread=0,bump=.03)
    m=mat('klri_plas','#f3f0ea',.85); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; N.t.links.new(N.n('ShaderNodeBump',Strength=.10,Distance=.002,Height=N.noise(o,55,4,.6)).outputs[0],p.inputs['Normal'])
    m=mat('klri_inkp','#1a1e23',.8); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; a=N.noise(o,1.6,6,.62); N.t.links.new(N.mix(a,hexc('#101317'),hexc('#262b31')),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=.22,Distance=.003,Height=N.noise(o,42,5,.65)).outputs[0],p.inputs['Normal'])
    mat('klri_ceil','#0d0f12',.9); mat('klri_bat','#1b1f24',.6); mat('klri_blk','#101214',.42,.3); mat('klri_rub','#141516',.78); mat('klri_gun','#33383d',.34,.9); mat('klri_body','#16181b',.36,coat=.35)
    metal('klri_steel','#d7dadb',.24,.12,8,(6,6,1)); metal('klri_steel2','#aab0b3',.30,.12,8,(6,6,1)); rod_mat(); metal('klri_gold','#e9c073',.13,.07,3); metal('klri_goldb','#dcb469',.27,.12,5,(1,1,12))
    mat('klri_led','#ffeeda',.5,emit=5); mat('klri_led2','#fff1e2',.5,emit=9); mat('klri_soft','#fff3e6',.6,emit=1.5); mat('klri_ledj','#aef2dc',.5,emit=2.4); mat('klri_lens','#fff7ea',.2,emit=7); mat('klri_red','#c4241a',.3,emit=.45)
    jade('klri_jfloor',.03,.24,cx=(C0[0],C0[1],.27),rr=2.9,scale=2.6,base='#143a33'); jade('klri_jwall',.14,1.25,.02,.18,scale=1.1,op=.86); jade('klri_jport',.22,1.1,.0,1.5,scale=2.6,var=.6); jade('klri_jslab',.16,.6,.0,1.6,scale=2.4,var=.6); jade('klri_jmoon',.30,.62,cx=(0,.40,0),rr=1.5,scale=3.4,deep='#6fb9a3',hi='#eefdf3',var=.35); jade('klri_sun',.10,1.02,cx=(0,.62,0),rr=1.25,scale=3.0,deep='#d9731e',hi='#ffdf9e',base='#3a2208',var=.35); mat('klri_jpv','#0a111c',.10,.1,coat=1.); m=mat('klri_sheen','#000000',1.); N,p=nt(m); u=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); f=lambda v:N.math('POWER',N.math('SINE',N.math('MULTIPLY',v,PI)),2.); p.inputs['Emission Color'].default_value=hexc('#e6efff'); N.t.links.new(N.math('MULTIPLY',N.math('MULTIPLY',f(u.outputs[0]),f(u.outputs[1])),3.2),p.inputs['Emission Strength']); m.cycles.emission_sampling='NONE'
    for k in('klri_lens','klri_red','klri_ledj','klri_led','klri_led2','klri_jslab'): M[k].cycles.emission_sampling='NONE'            # 보이기만 하는 작은 빛: 광원 목록에서 빼야 천장의 곧은 빛이 장면마다 고르게 잡힌다(실제 조명은 면광원이 맡는다)
    painted('klri_cred','#86190f',dirt='#4a3a33',k=.55); painted('klri_cwht','#ebe6dc',dirt='#6f675c',k=.6); lamp_mat('klri_win','#ffb14f',3.4); lamp_mat('klri_line','#ffb65a',3.6,'#c89a55',True)
    m=mat('klri_cell','#0b1424',.16,.2,coat=1.); N,p=nt(m); u=N.n('ShaderNodeNewGeometry').outputs['Random Per Island']; N.t.links.new(N.mix(u,hexc('#0a1322'),hexc('#122440')),p.inputs['Base Color']); mat('klri_bus','#c6ccd0',.3,1)
    for i,c in enumerate(('#ebe7de','#d9d4c8','#1d2329','#2c343b','#3c5f58','#e4e0d7','#12171c')): mat(f'klri_b{i}',c,.55)
    mat('klri_fpage','#efe9dc',.8); pbr('klri_fab','poly_wool_herringbone',.24,sat=0,val=2.0,tint='#5b636b',bump=2.4); pbr('klri_fabw','rough_linen',.5,tint='#e9e4da',bump=1.6,val=1.7,sat=.0); pbr('klri_rug','wool_boucle',.55,tint='#6a7177',bump=2,val=1.5,sat=.0); pbr('klri_wal','smoked_walnut_veneer',1.5,rough=.8,bump=.4,sat=.55,val=.55)
# ================= 껍데기 =================
def battens(R,x0,x1,y0=.36,y1=YA-.16,p=.17,hole=None):
    """먹빛 천장 살: x 로 길게. hole=(cx,cy,r) 안쪽은 비운다"""
    b=R.mb()
    for y in np.arange(y0+p/2,y1,p):
        S=[(x0,x1)]
        if hole and abs(y-hole[1])<hole[2]: h=math.sqrt(hole[2]**2-(y-hole[1])**2); S=[(x0,hole[0]-h),(hole[0]+h,x1)]
        for a,c in S:
            if c-a>.05: b.b(a,c,y-.018,y+.018,HC-.085,HC,M['klri_bat'])
    R.out(b,'klri_bat',0)
def flatceil(R,x0,x1,y0,y1,z,m,hole=None):
    b=NB()
    if not hole: b.box(x0,x1,y0,y1,z,z+.04,m); return b.out(R,'ceil',smooth=False)
    cx,cy,r=hole; a=np.linspace(0,TAU,721); c,s=np.cos(a),np.sin(a); k=np.minimum(np.where(c>1e-9,(x1-cx)/np.maximum(c,1e-9),np.where(c<-1e-9,(x0-cx)/np.minimum(c,-1e-9),99)),np.where(s>1e-9,(y1-cy)/np.maximum(s,1e-9),np.where(s<-1e-9,(y0-cy)/np.minimum(s,-1e-9),99))); O=np.stack([cx+k*c,cy+k*s,np.full(721,z)],1)
    for px in(x0,x1):
        for py in(y0,y1): O[int(np.argmin(np.hypot(O[:,0]-px,O[:,1]-py)))][:2]=(px,py)
    b.grid(np.stack([arc(cx,cy,r,z,720),O],1),m); return b.out(R,'ceil',smooth=False)
def shellK(R):
    END=R.END; X=[0,18,36,END]; f=R.mb(); w=R.mb(); t=R.mb(); l=R.mb(); g=R.mb(); c=R.mb()
    for i in range(3):
        x0,x1=X[i]+(.1 if i else 0),X[i+1]-.1; gf='klri_fw' if i==2 else 'klri_fi'
        f.b(X[i],X[i+1],.0,YA-.06,0,.02,M[gf]); f.b(X[i],X[i+1],YA-.02,YB+.02,0,.02,M['klri_fw']); f.b(X[i],X[i+1],YB+.06,YW,0,.02,M['klri_fw' if i==1 else 'klri_fi'])
        for y in(YA-.06,YB+.02): f.b(X[i],X[i+1],y,y+.04,0,.0195,M['klri_blk'])
        # 통로: 흰 보가 되풀이되는 회랑
        n=round((x1-x0)/.9); q=(x1-x0)/n
        for k in range(n): x=x0+(k+.5)*q; w.b(x-.065,x+.065,YA,YB,3.0,3.6,M['klri_plas'])
        for y in(YA-.16,YB): w.b(x0,x1,y,y+.16,2.86,3.62,M['klri_plas'])
        c.b(x0,x1,YA,YB,3.6,3.64,M['klri_plas']); c.b(x0,x1,YB+.16,YW,3.2,3.26,M['klri_plas'])
        for y,s in((YA,1),(YB,-1)): l.b(x0+.05,x1-.05,y+s*.01,y+s*.035,3.585,3.598,M['klri_led'])
        R.light((x0+x1)/2,13,3.59,x1-x0-.6,3.0,120,WM); R.glow((x0+x1)/2,13,3.59,x1-x0-.6,3.0,12,WM); sky(R,(x0+x1)/2,13,x1-x0-.6,3.0,(130,60,100)[i],3.585); sky(R,(x0+x1)/2,17.2,x1-x0-1,3.4,200,3.18); sky(R,(x0+x1)/2,5.8,x1-x0-2,9.4,(200,16,110)[i],3.22)
        l.b(x0+.6,x1-.6,17.2,17.24,3.19,3.202,M['klri_led']); R.light((x0+x1)/2,17.2,3.18,x1-x0-1.4,.12,150,WM); R.glow((x0+x1)/2,17.2,3.18,x1-x0-1.4,.12,9,WM)
    # 칸막이: 전시장 쪽은 먹빛 석판, 통로는 두꺼운 흰 돌 문틀
    for x in(18,36,END):
        last=x==END; w.b(x-.1,x+.1,.2,YA-.02,0,3.72,M['klri_inkp']); panels(w,'x',x-.1,.36,YA-.18,.08,HC-.10,1.5,'klri_si')
        if not last: panels(w,'x',x+.1,.36,YA-.18,.08,HC-.10,1.5,'klri_si',1)
        if last: w.b(x-.1,x+.1,YA-.02,YW,0,3.72,M['klri_sw']); g.b(x-.14,x-.105,12.55,13.45,.02,2.9,M['klri_jslab']); continue
        for y0,y1 in((YA-.02,YA+.24),(YB-.24,YB+.02)): w.b(x-.34,x+.34,y0,y1,.0,2.86,M['klri_sw'])
        w.b(x-.34,x+.34,YA-.02,YB+.02,2.66,3.62,M['klri_sw']); l.b(x-.012,x+.012,YA+.3,YB-.3,2.655,2.661,M['klri_led']); R.light(x,13,2.64,.1,2.6,16,WM)
        g.b(x-.008,x+.008,YB+.02,YW,.05,3.2,M['r_glass']); [t.b(x-.02,x+.02,y-.018,y+.018,0,3.2,M['klri_blk']) for y in np.linspace(YB+.04,YW-.02,4)]; [t.b(x-.02,x+.02,YB+.02,YW,z-.018,z+.018,M['klri_blk']) for z in(.03,3.18)]
    w.b(-.3,END+.2,YW+.03,YW+.4,0,3.72,M['klri_blk']); panels(w,'y',YW+.03,0,END,.07,3.2,1.8,'klri_sw'); t.b(0,END,YW+.005,YW+.03,.0,.07,M['klri_blk'])
    c.b(-.6,END+.2,-.62,YW+.4,3.72,3.86,M['klri_ceil'])                       # 지붕판(하늘빛이 새지 않게)
    R.out(f,'klri_floor',0); R.out(w,'klri_wall',.005); R.out(t,'klri_trim',.002); R.out(l,'klri_lines',0,glow=True); R.out(g,'klri_g',0,glow=True); R.out(c,'klri_c',0)
def windows(R):
    """깊은 흰 돌기둥 사이의 좁은 세로 창. 기둥 옆면이 비스듬해 빛이 번져 든다(건물 입면을 따른다)"""
    b=NB(); k=R.mb(); g=R.mb(); E=R.END; p=1.2; n=int(round(E/p)); hi,hg,ho=.30,.20,.30
    for i in range(n+1):
        x0,x1=max(-.6,(i-.5)*p),min(E+.2,(i+.5)*p); a=lambda h:x0+h if i else x0; c=lambda h:x1-h if i<n else x1; b.prism([(a(ho),-.62),(c(ho),-.62),(c(hg),-.28),(c(hi),.34),(a(hi),.34),(a(hg),-.28)],0,3.72,'klri_sw'); k.b(a(hi)+.004,c(hi)-.004,.34,.362,.08,HC,M['klri_inkp'])
    for i in range(n):
        xc=(i+.5)*p; [k.b(xc+s*hg-.022,xc+s*hg+.022,-.33,-.25,.1,3.3,M['klri_blk']) for s in(-1,1)]; [k.b(xc-hg,xc+hg,-.33,-.25,z-.02,z+.02,M['klri_blk']) for z in(.12,.98,3.28)]; g.b(xc-hg,xc+hg,-.30,-.285,.1,3.3,M['glassC'])
    k.b(-.6,E+.2,-.62,.36,-.05,.1,M['klri_sw']); k.b(-.6,E+.2,-.62,.36,3.30,3.72,M['klri_sw'])
    # 들어오는 끝면(x=0)
    n2=9
    for i in range(n2+1): y=.36+i*(YA-.36)/n2; k.b(-.6,.0,y-.32,y+.32,0,3.72,M['klri_sw'])
    for y in(YB+.2,16.6,18.1,YW): k.b(-.6,.0,y-.3,y+.3,0,3.72,M['klri_sw'])
    k.b(-.6,0,.0,YW,3.2,3.72,M['klri_sw']); [g.b(-.32,-.30,a,c,.0,3.2,M['glassC']) for a,c in((.3,YA+.02),(YB-.02,YW))]; [k.b(-.35,-.27,y-.025,y+.025,0,3.2,M['klri_blk']) for y in(YA+.02,YB-.02)]
    k.b(-.6,E+.2,-.62,YW+.4,-.6,-.02,M['r_dark']); b.out(R,'pier',bevel=.006,smooth=False); R.out(k,'klri_wink',.003); R.out(g,'klri_wing',0)
# ================= 1. 입법조사평가센터: 3,400개의 막대와 금빛 추 =================
C0=(9.9,5.8); RF=3.72; NR=3400; DR=.045; NK=47; ZP=.27; RB=.42; V0,LAM,TC=.86,1.30,2.7; SH0=6.5         # SH0: 정지 화면이 놓이는 이야기 시각
def tip0(r): return ZP+.22+.30*max(0.,1-(r/RF)**2)**1.1                 # 쉬는 막대의 끝 높이. 가장자리(미래세대)는 짧다
BL,BH_=tip0(0)-.17+RB,2.62                                               # 추 중심의 낮은 자리와 높은 자리
def ball(s): return I.smooth(s/2.9)*(1-I.smooth((s-7.2)/3.6))*(BL-BH_)+BH_
def wave(r,s):
    u=V0*(s-TC)-r
    if u<=0: return 0.
    return (.205-.06*r/RF)*I.smooth(u/.8)*(1-I.smooth((u-1.8)/1.9))*math.sin(TAU*u/LAM)
def tip(r,s):
    z=tip0(r)+wave(r,s); return min(z,ball(s)-math.sqrt(RB*RB-r*r)-.003) if r<RB else z
def room1(R):
    cx,cy=C0; hole=(cx,cy,4.35); flatceil(R,.0,17.9,.3,YA-.16,HC,'klri_ceil',hole); battens(R,.0,17.9,hole=(cx,cy,4.37))
    # 천장: 파문처럼 물러나는 세 겹의 흰 단
    b=NB(); g=NB(); rr=[4.35,3.35,2.35]; zz=[HC,3.47,3.59,3.70]
    for i,r in enumerate(rr):
        n=arc(cx,cy,r,0,160); at=lambda q,z:arc(cx,cy,q,z,160); b.grid(np.stack([at(r,zz[i]-(.0 if i else .02)),at(r,zz[i+1])],1),'klri_plas'); r2=rr[i+1] if i<2 else 1e-3; b.grid(np.stack([at(r2,zz[i+1]),at(r,zz[i+1])],1),'klri_plas')
        band(b,cx,cy,r-.10,r-.088,zz[i]-.012,zz[i]+.045,'klri_plas',160); band(b,cx,cy,r-.10,r,zz[i]-.012,zz[i],'klri_plas',160); band(g,cx,cy,r-.06,r-.03,zz[i]+.004,zz[i]+.012,'klri_led2',160)
    b.out(R,'dome',sharp=50); g.out(R,'domel',glow=True)
    # 받침: 떠 있는 흰 돌 테두리와 옥색 유리 바닥
    b=NB(); band(b,cx,cy,3.9,5.30,.0,.0206,'klri_ring',200); band(b,cx,cy,5.30,5.314,.0,.0209,'klri_steel2',200); b.out(R,'ring',sharp=30)      # 둘레 길: 잔잔하게 간 돌이라 추가 비치지 않는다
    b=NB(); b.lathe((cx,cy,0),[(1e-3,.02),(3.96,.02),(3.96,.10),(4.25,.10),(4.25,ZP+.03),(3.86,ZP+.03),(3.86,ZP-.05)],'klri_sw',200); b.out(R,'plinth',bevel=.006); b=NB(); b.lathe((cx,cy,0),[(1e-3,ZP),(3.86,ZP)],'klri_jfloor',160); b.out(R,'jfloor',glow=True); b=NB(); band(b,cx,cy,3.97,3.99,.04,.075,'klri_ledj',160); b.out(R,'plinthl',glow=True)
    # 막대: 해바라기 씨 배열. 같은 거리의 막대끼리 한 물체가 되어 오르내린다
    c_=RF/math.sqrt(NR); G={}; ga=PI*(3-math.sqrt(5)); va=math.atan2(LABS[0][1][1]-cy,LABS[0][1][0]-cx)          # 바깥 고리는 네 토막(다시 렌더할 네모가 좁아지게)
    for i in range(NR): q=c_*math.sqrt(i+.5); k=int(q/DR); a=(i*ga-va)%TAU; j=int(((a+PI/4)%TAU)//(PI/2)) if k>=NK else 0; G.setdefault((k,j),[]).append((q,a-j*PI/2))
    tot=0
    for (k,j),P in G.items():
        q0=(k+.5)*DR; b=NB(); H=tip0(q0)
        for q,a in P: b.lathe((q*math.cos(a),q*math.sin(a),0),[(.0100,-(H-ZP+.21)),(.0100,-.004),(.0070,0),(1e-4,0)],'klri_rod',10); tot+=1
        o=b.out(R,f'rod{k:02d}{j}',T4((cx,cy,0))@R4(va+j*PI/2,4,'Z'),sharp=30,glow=True); o.color=(0,0,0,1)
        def fn(t,q0=q0,o=o):
            x=(I.lt(t,12)+SH0)%12; v=min(1.,max(0.,wave(q0,x)/.18))**1.3
            if abs(o.color[0]-v)>1e-3: o.color=(v,v,v,1)
            return T4((0,0,tip(q0,x)))
        I.anim(o,'fn',fn)
    assert tot==NR,tot
    b=NB(); a=np.linspace(-PI/2,PI/2,49); b.lathe((0,0,0),[(max(RB*math.cos(q),1e-4),RB*math.sin(q)) for q in a],'klri_gold',96); b.lathe((0,0,RB-.012),[(.045,0),(.045,.02),(.026,.03),(.026,.075),(.012,.085),(.012,.10)],'klri_gold',40); o=b.out(R,'pend',T4((cx,cy,0)),sharp=30); I.anim(o,'fn',lambda t:T4((0,0,ball((I.lt(t,12)+SH0)%12)))); zt=BH_+RB+.14; b=NB(); b.lathe((cx,cy,0),[(.005,zt),(.005,3.7)],'klri_steel2',10); b.out(R,'cord0'); b=NB(); b.lathe((0,0,0),[(.005,-1.),(.005,0)],'klri_steel2',10); o=b.out(R,'cord',T4((cx,cy,zt)))
    I.anim(o,'fn',lambda t:Matrix.Diagonal((1,1,zt-RB-.08-ball((I.lt(t,12)+SH0)%12),1)))
    # 빛: 위에서 곧게 떨어지는 빛 하나와 둘레의 낮은 빛
    R.glow(cx,cy,3.66,2.6,2.6,230,WM); R.light(cx,cy,3.66,2.6,2.6,60,WM)
    for i in range(6): a=TAU*i/6+.35; R.spot((cx+4.0*math.cos(a),cy+4.0*math.sin(a),3.30),(cx+1.0*math.cos(a+.4),cy+1.0*math.sin(a+.4),.6),200,62,WM)
    b=NB()
    for a0,a1 in((-1.20,-.42),(-2.72,-1.94)): band(b,cx,cy,4.84,5.26,.10,.44,'klri_sw',40,a0,a1); band(b,cx,cy,4.92,5.18,.02,.10,'klri_blk',40,a0+.02,a1-.02)
    b.out(R,'bench',bevel=.012)
    R.glow(17.62,5.8,3.22,.05,10.4,75,WM)                                 # 먹빛 석벽을 고르게 훑는 빛
    library(R,3.0,16.6); longtable(R,9.6,17.0,5.2,8)
def library(R,x0,x1):
    """법령집 서가: 같은 장정의 책이 권마다 가지런하다"""
    b=NB(); g=R.mb(); r=R_(11); y=YW-.02; d=.34; nx=int(round((x1-x0)/1.36)); q=(x1-x0)/nx; H=.44; nz=6; b.box(x0-.05,x1+.05,y-.02,y,.02,2.98,'klri_wal')
    for i in range(nx+1): b.box(x0+i*q-.014,x0+i*q+.014,y-d,y,.02,2.98,'klri_wal')
    for k in range(nz+1): b.box(x0,x1,y-d,y,.10+k*H-.014,.10+k*H+.014,'klri_wal')
    for i in range(nx):
        for k in range(nz):
            z=.10+k*H+.015; a,e=x0+i*q+.03,x0+(i+1)*q-.03; g.b(a,e,y-.045,y-.03,z+H-.055,z+H-.04,M['klri_led']); x=a; u=r.random()
            if u<.10: place(r.choice(['ceramic_vase_01','ceramic_vase_03']),R.F,(a+e)/2,y-d*.5,z,r.random()*6,.85); continue
            c=r.choice([0,0,1,2,2,3,4,5,6]); w=r.choice([.042,.05,.058]); h=r.uniform(.27,.34); lim=e if u<.72 else a+(e-a)*r.uniform(.45,.8)
            while x+w<lim:
                if r.random()<.09: c=r.choice([0,1,2,3,4,5,6]); w=r.choice([.036,.045,.055,.062]); h=r.uniform(.25,.35)
                f=y-d+r.uniform(.045,.055); b.box(x+.001,x+w-.001,f,y-.06,z,z+h,f'klri_b{c}'); x+=w
    b.out(R,'lib',smooth=False); R.out(g,'klri_libl',0,glow=True)
    for x in np.arange(x0+1.2,x1,2.4): R.spot((x,17.7,3.15),(x,YW-.2,1.3),60,80,WM)
def tub(b):
    """회의 의자: 몸을 감싸는 등받이와 네 갈래 강철 다리. 정면 +y"""
    S=M['klri_steel']; b.cyl((0,0,.08),.024,.3,S,20); n=30; v=[]; k=9
    for i in range(4): a=i*PI/2+PI/4; b.rod((0,0,.1),(.29*math.cos(a),.29*math.sin(a),.045),.014,S,10); b.cyl((.29*math.cos(a),.29*math.sin(a),.02),.018,.03,M['klri_blk'],12)
    for i in range(n+1):
        a=math.radians(-128+256*i/n); h=.60+.25*max(0,math.cos(a*.66))**1.4; c,s=math.sin(a),-math.cos(a)
        for r,z in((.262,.40),(.272,.52),(.285,h-.02),(.30,h+.006),(.318,h+.006),(.334,h-.02),(.328,.55),(.315,.43),(.29,.375)): v.append((c*r*1.02,s*r,z))
    b.add(v,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n) for j in range(k)]+[tuple(range(k)),tuple(range(n*k,n*k+k))[::-1]],M['klri_fab']); b.lathe((0,.015,.375),[(.001,0),(.27,0),(.285,.02),(.285,.07),(.265,.1),(.2,.112),(.001,.115)],M['klri_fab'],40)
def seat(R,x,y,rot): inst(R,'klri_tub',tub,x,y,.0,rot,bevel=0)
def clauses(R,x0,x1,z0=.62,z1=2.72,seed=3):
    """글자 없는 법조문: 흰 석벽에 돋을새김한 줄. 조, 항, 호의 들여쓰기만 남긴다. 위에서 훑는 빛이 그림자를 만든다"""
    b=NB(); r=R_(seed); w=2.05; gp=.62; n=int((x1-x0+gp)//(w+gp)); x=x0+((x1-x0)-(n*(w+gp)-gp))/2
    for i in range(n):
        z=z1; a=x+i*(w+gp)
        while z>z0:
            b.box(a,a+r.uniform(.34,.52),YW-.020,YW+.004,z-.05,z,'klri_sw'); z-=.115
            for q in range(r.randrange(2,4)):
                ind=.0 if q==0 else .14
                for k in range(r.randrange(1,4)):
                    if z<z0: break
                    e=w if k%3!=2 else w*r.uniform(.4,.8); b.box(a+ind,a+max(ind+.3,e),YW-.018,YW+.004,z-.032,z,'klri_sw'); z-=.082
                z-=.02
            z-=.10
    b.out(R,'clause',bevel=.002,smooth=False)
    R.glow((x0+x1)/2,YW-.26,3.17,x1-x0+1.6,.05,38,WM); R.light((x0+x1)/2,YW-.26,3.17,x1-x0+1.6,.05,110,WM)
def volumes(R,x,y,z):
    b=NB(); r=R_(int(x*10)); h=0
    for w,d,t,c in((.21,.30,.045,0),(.20,.285,.032,2),(.19,.27,.038,4)): b.L=T4((x,y,z+h))@R4(r.uniform(-.25,.25),4,'Z'); b.box(-w/2,w/2,-d/2,d/2,.0,t,f'klri_b{c}'); b.box(-w/2+.004,w/2+.002,-d/2-.001,d/2+.001,.003,t-.003,'klri_fpage'); h+=t+.0005
    b.L=None; b.out(R,'vol',bevel=.0015,smooth=False)
def longtable(R,x,y,w,n,z=.74):
    b=R.mb(); b.b(x-w/2,x+w/2,y-.52,y+.52,z-.045,z,M['klri_sw']); [b.b(x+s*w*.32-.24,x+s*w*.32+.24,y-.3,y+.3,.02,z-.045,M['klri_si']) for s in(-1,1)]; R.out(b,'klri_tab',.006)
    for i in range(n//2): u=x-w/2+(i+.5)*w/(n//2); seat(R,u,y-.80,0); seat(R,u,y+.80,PI)
    volumes(R,x-w*.22,y+.05,z); volumes(R,x+w*.19,y-.12,z)
    b=NB(); b.tube([(x-w*.36,y,2.10),(x+w*.36,y,2.10)],.016,'klri_blk',12); [b.tube([(x+s*w*.28,y,2.11),(x+s*w*.28,y,3.2)],.003,'klri_blk',6) for s in(-1,1)]; b.out(R,'pendl'); b=NB(); b.box(x-w*.355,x+w*.355,y-.007,y+.007,2.080,2.088,'klri_led2'); b.out(R,'pendll',glow=True); R.glow(x,y,2.07,w*.7,.05,16,WM)
# ================= 2. 규제혁신법제팀: 열리는 미로와 전동 킥보드 =================
AN=math.radians(-24.); DV=Vector((math.cos(AN),math.sin(AN))); NV=Vector((-DV.y,DV.x)); M0=Vector((22.5,9.6)); LW=.70; GC=1.1; S0_=1.30; NJ=10; HW=.92; XP=34.35
W1=lambda s,w:(M0.x+DV.x*s+NV.x*w,M0.y+DV.y*s+NV.y*w)                    # 길을 따라 s, 왼쪽으로 w
GATE=(0,2,3,5,7,9)                                                       # 길을 막았다가 내려가는 벽(가로줄 번호)
def maze():
    """길 양쪽 칸을 깊이 우선으로 파낸 미로. 벽 조각 (방향, 자리, 시작, 끝) 목록"""
    ok=lambda j,k:all(1.05<y<10.95 and 21.95<x<XP-.12 for s in(S0_+j*GC,S0_+(j+1)*GC) for x,y in[W1(s,math.copysign(LW+GC*(abs(k)-1),k)),W1(s,math.copysign(LW+GC*abs(k),k))]); r=R_(29); C={(j,k) for j in range(NJ) for k in range(-6,7) if k and ok(j,k)}; E=set()
    ed=lambda c,d:(('s',c[0]+(d[0]>0),c[1]) if d[0] else ('w',c[0],c[1]+(d[1] if (c[1]>0)==(d[1]>0) else 0)) )
    def edge(c,d):
        j,k=c
        if d[0]: return ('s',j+(1 if d[0]>0 else 0),k)
        a=abs(k)+(1 if d[1]*k>0 else 0); return ('w',j,int(math.copysign(a,k)))              # w 줄 번호 1 = 길 옆(±LW)
    D=((1,0),(-1,0),(0,1),(0,-1)); open_=set(); seen=set()
    for c0 in sorted(C):
        if c0 in seen: continue
        st=[c0]; seen.add(c0)
        while st:
            c=st[-1]; Q=[d for d in D if (c[0]+d[0],c[1]+d[1]) in C and (c[0]+d[0],c[1]+d[1]) not in seen and (c[1]+d[1])*c[1]>0]
            if not Q: st.pop(); continue
            d=r.choice(Q); n=(c[0]+d[0],c[1]+d[1]); open_.add(edge(c,d)); seen.add(n); st.append(n)
    for c in C:
        for d in D:
            e=edge(c,d)
            if e in open_ or(e[0]=='w' and abs(e[2])==1): continue
            E.add(e)
    for e in sorted(E):
        if r.random()<.10 and not(e[0]=='s' and abs(e[2])==1): E.discard(e)
    S=[]
    for a in('s','w'):                                                    # 이어진 조각을 한 장으로
        for u in sorted({(e[1] if a=='s' else e[2]) for e in E if e[0]==a}):
            v=sorted((e[2] if a=='s' else e[1]) for e in E if e[0]==a and (e[1] if a=='s' else e[2])==u); run=[]
            for q in v+[99]:
                if run and q!=run[-1]+1: S.append((a,u,run[0],run[-1])); run=[]
                run.append(q)
    return S,C
def drop(i,t):
    """길을 막은 벽 i 가 내려간 정도 0..1. 지나간 뒤 먼 쪽부터 다시 올라오고, 가까운 쪽부터 하나씩 내려간다"""
    x=I.lt(t,12); n=len(GATE)-1; a=4.65+.18*(n-i); b=9.70+.24*i; return 1-I.smooth((x-a)/1.15)+I.smooth((x-b)/1.05)
def ride(t):
    """킥보드의 (x, y, 방향, 달린 거리). 0초 길 어귀에서 떠나 문을 지나 벽 뒤로 사라지고, 화면 오른쪽 밖에서 다시 돌아 들어와 선다"""
    x=I.lt(t,12); Sx=(XP+.35-M0.x)/DV.x; P=Vector(W1(Sx,0)); rr=.75; La=rr*(PI/2+AN); L=Sx+La+2.05; ra=1.85; th=PI/2-AN; Lr=ra*th; c0=M0-NV*ra; nv=lambda h:Vector((-math.sin(h),math.cos(h)))
    d=L*trip(x) if x<TB else come((x-TB)/(TE-TB))
    if d<-Lr: h=PI/2; p=c0+nv(h)*ra+Vector((0,d+Lr))
    elif d<0: h=AN-d/ra; p=c0+nv(h)*ra
    elif d<=Sx: h=AN; p=M0+DV*d
    elif d<Sx+La: h=AN-(d-Sx)/rr; p=P-NV*rr+nv(h)*rr
    else: h=-PI/2; p=P-NV*rr+Vector((rr,-(d-Sx-La)))
    return p[0],p[1],h,d
TB,TE,SB=4.95,10.5,3.72                                             # 다시 나타나는 때, 멈추는 때, 들어오는 거리
_tv=np.linspace(0,TB,240); _sp=np.interp(_tv,[0,.25,.9,1.7,2.55,3.3,3.9,4.5,4.88,TB],[0,0,1.45,2.7,4.6,5.2,4.3,2.6,.0,.0]); _sp=np.convolve(np.pad(_sp,12,mode='edge'),np.hanning(25)/np.hanning(25).sum(),'valid'); _ds=np.concatenate([[0],np.cumsum((_sp[1:]+_sp[:-1])/2)]); _ds/=_ds[-1]
def trip(x): return float(np.interp(x,_tv,_ds))                      # 천천히 떠나 멀어질수록 빨라졌다가 문 앞에서 줄인다
def _come():
    """돌아 들어오는 거리표: 화면에서 고른 빠르기로 보이게, 1 m 가 크게 보이는 자리(카메라 앞)에서는 천천히. 끝은 부드럽게 선다"""
    d=np.linspace(-SB,0,600); g=np.interp(d,np.linspace(-SB,0,16),[560,560,560,600,700,800,811,800,810,817,775,700,600,500,410,360]); q=np.sqrt(np.maximum(1-np.clip(1+d/1.2,0,1)**3,4e-4)); w=g/q; t=np.concatenate([[0],np.cumsum((w[1:]+w[:-1])/2)]); t/=t[-1]; u=np.linspace(0,1,241); y=np.interp(u,t,d); k=np.hanning(23)[1:-1]; k/=k.sum(); return u,np.convolve(np.concatenate([2*y[0]-y[10:0:-1],y,np.zeros(10)]),k,'valid')
_cu,_cd=_come(); _cd[-1]=0.
def come(u): return float(np.interp(u,_cu,_cd))
def scooter(R):
    """실물 크기 전동 킥보드. 앞이 +x, 바퀴가 땅에 닿는 가운데가 원점"""
    G,K,B,Rb,S=M['klri_goldb'],M['klri_blk'],M['klri_body'],M['klri_rub'],M['klri_steel']; Y=Vector((0,1,0)); b=MB(); rw=.127; xf,xr=.44,-.43; A,H=Vector((.385,0,.275)),Vector((.262,0,1.125)); ax=(H-A).normalized(); at=lambda q:A+ax*q
    # 발판(배터리 함), 고무 깔판, 옆 띠
    P=[(-.335,-.060),(-.30,-.083),(.225,-.083),(.275,-.050),(.275,.050),(.225,.083),(-.30,.083),(-.335,.060)]; b.prism(P,.088,.142,B,B); b.prism([(x*.985-.0,y*.90) for x,y in P],.142,.1465,Rb,Rb); [b.b(-.30+i*.034,-.288+i*.034,-.062,.062,.1465,.1485,Rb) for i in range(16)]; [b.b(-.29,.215,s*.0835-.0015,s*.0835+.0015,.108,.122,G) for s in(-1,1)]; b.b(-.31,.24,-.055,.055,.078,.088,K)
    # 뒤 팔과 흙받이, 미등
    [b.box((-.375,s*.049,.128),(.15,.012,.046),B) for s in(-1,1)]; b.cyl((xr,-.062,rw),.010,.124,S,16,axis=Y); [b.cyl((xr,s*.057-.006,rw),.019,.012,K,20,axis=Y) for s in(-1,1)]
    def fender(xc,a0,a1,r=.143,wd=.036):
        n=18; v=[]
        for i in range(n+1):
            a=math.radians(a0+(a1-a0)*i/n)
            for q,y in((r,-wd),(r+.006,-wd*.72),(r+.008,0),(r+.006,wd*.72),(r,wd),(r-.004,wd),(r+.003,0),(r-.004,-wd)): v.append((xc+q*math.cos(a),y,rw+q*math.sin(a)))
        k=8; b.add(v,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n) for j in range(k)]+[tuple(range(k))[::-1],tuple(range(n*k,n*k+k))],B)
    fender(xr,38,172); fender(xf,28,150); b.box((xr-.150,0,.175),(.012,.046,.020),M['klri_red'],0,(math.radians(-18),'Y')); b.box((-.37,0,.205),(.02,.05,.10),B,0,(math.radians(-52),'Y'))
    # 목, 조향축, 접는 이음쇠
    b.rod((.235,0,.118),A-ax*.01,.030,B,20); b.rod((.20,0,.125),(.33,0,.205),.024,B,16); b.cyl(at(-.045),.034,.115,B,28,axis=ax); [b.cyl(at(q),.037,.010,G,28,axis=ax) for q in(-.05,.066)]; b.cyl(at(.09),.031,.060,K,24,axis=ax); b.box(at(.12)+Vector((-.036,0,0)),(.018,.030,.085),K,0,(-.14,'Y')); b.rod(at(.085)+Vector((-.03,.0,0)),at(.175)+Vector((-.052,0,0)),.006,S,10)
    b.cyl(at(.10),.0225,(H-A).length-.10,G,28,axis=ax)
    # 앞 갈래와 완충 스프링
    b.box((.398,0,.252),(.052,.118,.026),B,0,(.14,'Y')); [b.rod((.402,s*.050,.255),(xf,s*.050,rw),.0125,G,16) for s in(-1,1)]; b.cyl((xf,-.066,rw),.009,.132,S,16,axis=Y); [b.cyl((xf,s*.063-.006,rw),.018,.012,K,20,axis=Y) for s in(-1,1)]
    # 손잡이, 화면, 제동 손잡이, 앞등, 종, 선
    b.cyl(H-Vector((0,.245,0)),.0125,.49,K,20,axis=Y); [b.cyl(H+Vector((0,min(s*.130,s*.248),0)),.0175,.118,Rb,24,axis=Y) for s in(-1,1)]; [b.cyl(H+Vector((0,s*.250-.004,0)),.0195,.008,G,24,axis=Y) for s in(-1,1)]; b.box(H+Vector((-.004,0,.018)),(.062,.082,.022),K,0,(-.5,'Y')); b.box(H+Vector((-.0095,0,.0295)),(.046,.062,.002),M['klri_ledj'],0,(-.5,'Y')); b.cyl(H-ax*.05,.029,.06,K,24,axis=ax)
    b.rod(H+Vector((.008,.115,-.004)),H+Vector((.045,.150,-.012)),.006,S,10); b.rod(H+Vector((.045,.150,-.012)),H+Vector((.052,.235,-.016)),.0055,S,10); b.cyl(H+Vector((.0,-.095,.012)),.016,.012,S,20)
    q=at(.72); b.cyl(q+Vector((.012,0,0)),.029,.040,K,28,axis=Vector((1,0,-.10))); b.cyl(q+Vector((.050,0,-.004)),.0245,.004,M['klri_lens'],28,axis=Vector((1,0,-.10)))
    for s,y0 in((1,.10),(-1,-.06)): P_=spl([(H.x+.01,y0,H.z-.005),(H.x+.075,y0*.7,H.z-.06),(at(.66).x+.062,s*.022,at(.66).z),(at(.40).x+.034,s*.018,at(.40).z),(at(.16).x+.045,s*.022,at(.16).z),(.415,s*.03,.30)],6); [b.rod(P_[i],P_[i+1],.0032,Rb,6) for i in range(len(P_)-1)]
    body=b.obj('klri_scooter',.0025,True); W=[]
    for xc in(xf,xr):                                                    # 바퀴: 홈이 파인 타이어와 막힌 원판. 어느 각도에서나 같은 모양이라 구름은 따로 돌리지 않는다
        g=MB(R4(-PI/2,4,'X')); T=[(.088,-.020),(.092,-.027),(.104,-.0315),(.116,-.027),(.1235,-.0165),(.1265,-.0085),(.1235,-.0078),(.1235,-.0062),(.127,-.0055),(.1272,0)]; g.lathe((0,0,0),T+[(r,-z) for r,z in T[-2::-1]]+[(.088,-.020)],Rb,72); g.lathe((0,0,0),[(.080,-.018),(.0895,-.020),(.0895,.020),(.080,.018),(.080,-.018)],G if xc==xf else K,64);
        for z in(-1,1): g.lathe((0,0,0),[(.082,z*.0135),(.060,z*.0165),(.040,z*.0215),(.028,z*.024),(1e-4,z*.024)][::z],K,64); g.lathe((0,0,0),[(.0625,z*.0168),(.0605,z*.0185),(.0565,z*.0190),(.0545,z*.0176)][::z],S,64)
        g.cyl((0,0,-.0255),.018,.051,S,28); W.append((g.obj('klri_wheel',0,True),xc))
    for o in[body]+[w for w,_ in W]: o.matrix_world=R.F; o['lg']='glow'
    L=lambda t:(lambda p:T4((p[0],p[1],.0215))@R4(p[2],4,'Z'))(ride(t)); I.anim(body,'fn',L)
    for w,xc in W: I.anim(w,'fn',lambda t,xc=xc:L(t)@T4((xc,0,rw)))
def room2(R):
    flatceil(R,18.1,35.9,.3,YA-.16,HC,'klri_ceil'); battens(R,18.1,35.9)
    # 통로에서 갈라져 나온 흰 길: 문까지 곧다
    f=NB(); g=NB(); a=[W1(-9,s*(LW-.03)) for s in(-1,1)]; e=[W1(13.6,s*(LW-.03)) for s in(1,-1)]; P=[Vector(p) for p in(a[0],e[1],e[0],a[1])]; P=clip(clip(P,1,YA-.02,-1),0,35.8,-1); f.prism(P,.012,.0212,'klri_lane'); f.out(R,'lane',smooth=False)
    S,C=maze(); th=.13; b=R.mb(); y=lambda k:math.copysign(LW+GC*(abs(k)-1),k)
    def wall(q,s0,s1,w0,w1,z0,z1,m): c=W1((s0+s1)/2,(w0+w1)/2); q.box((*c,(z0+z1)/2),(abs(s1-s0),abs(w1-w0),z1-z0),M[m],AN)
    for a_,u,p,q in S:
        if a_=='s': s=S0_+u*GC; w0=y(p) if p>0 else y(p-1); w1=y(q+1) if p>0 else y(q); wall(b,s-th/2,s+th/2,w0+(0 if p==1 else -th/2),w1+(0 if q==-1 else th/2),.0,.02+HW,'klri_sw')
        else: w=y(u); wall(b,S0_+p*GC-th/2,S0_+(q+1)*GC+th/2,w-th/2,w+th/2,.0,.017+HW,'klri_sw')
    R.out(b,'klri_maze',.007)
    for i,j in enumerate(GATE):                                          # 내려가는 벽
        q=R.mb(); s=S0_+j*GC; wall(q,s-th/2,s+th/2,-LW+.035,LW-.035,.0215,.0205+HW,'klri_sw'); o=R.out(q,f'klri_gate{i}',.006); I.anim(o,'fn',lambda t,i=i:T4((0,0,-(HW-.0015)*drop(i,t))))
    b=R.mb(); l=R.mb()                                                   # 남는 낮은 유리벽
    for s in(-1,1):
        u=S0_-th/2
        while u<S0_+NJ*GC-.2: v=min(u+2*GC,S0_+NJ*GC+th/2); wall(b,u+.012,v-.012,s*LW-.022,s*LW+.022,.02,.33,'klri_jwall'); wall(l,u+.012,v-.012,s*LW-.026,s*LW+.026,.02,.032,'klri_blk'); u=v
    R.out(b,'klri_low',.006,glow=True); R.out(l,'klri_lowb',.001)
    # 길 끝: 먹빛 벽에 뚫린 문, 그 뒤 옥색 유리의 빛
    b=R.mb(); y0,y1,h=3.42,5.36,2.42; x0,x1=XP,XP+.2; w=lambda a,c,z0,z1:(b.b(x0+.03,x1,a,c,z0,z1,M['klri_inkp']),panels(b,'x',x0+.03,a,c,max(z0,.08),min(z1,HC-.09),1.5,'klri_si',-1,.03))
    w(.36,y0,0,HC); w(y1,YA-.17,0,HC); w(y0,y1,h,HC); b.b(XP,35.9,YA-.19,YA-.16,0,HC,M['klri_inkp']); [b.b(x0-.012,x1+.02,q-.02,q+.02,.02,h,M['klri_sw']) for q in(y0,y1)]; b.b(x0-.012,x1+.02,y0-.02,y1+.02,h-.02,h+.02,M['klri_sw']); R.out(b,'klri_port',.004)
    b=R.mb(); b.b(35.83,35.86,1.7,5.6,.03,2.9,M['klri_jport']); R.out(b,'klri_portg',.004,glow=True); R.glow(35.80,3.9,1.4,2.4,2.2,16,(.62,1,.86)).matrix_world=R.F@T4((35.78,3.9,1.4))@R4(PI/2,4,'Y')
    # 천장의 곧은 빛: 길 바로 위
    b=R.mb(); l=R.mb(); s0,s1=-1.0,12.9; c=W1((s0+s1)/2,0); Lc=s1-s0; b.box((*c,HC-.055),(Lc+.05,.142,.11),M['klri_blk'],AN)
    for q in(-1,1): e=W1((s0+s1)/2,q*.068); b.box((*e,HC-.08),(Lc+.05,.006,.16),M['klri_blk'],AN)          # 옆 가림판: 길과 그 둘레만 밝고 바깥은 그늘로 남는다
    l.box((*c,HC-.114),(Lc,.09,.006),M['klri_led2'],AN); R.out(b,'klri_lch',0); R.out(l,'klri_lcl',0,glow=True); R.glow(*c,HC-.119,Lc,.09,420,WM,rot=AN); R.light(*c,HC-.119,Lc,.09,95,WM,rot=AN)
    for s,w_,e in((2.5,-3.2,130),(5.5,-3.4,130),(8.5,-3.4,130),(9.5,3.0,110),(5.0,2.6,90),(11.2,-1.5,110)):
        x,yy=W1(s-2.2,w_+.9); R.spot((min(max(x,18.6),33.8),min(max(yy,.8),10.7),3.22),(*W1(s,w_),.4),e*.42,64,WM)
    R.glow(XP-.24,5.8,3.22,.05,10.4,75,WM)
    scooter(R); lounge2(R)
def sofa(w=2.5):
    def g(b):
        F=M['klri_fabw']; b.b(-w/2+.05,w/2-.05,-.40,.40,.10,.20,M['klri_wal']); [b.b(x-.02,x+.02,y-.02,y+.02,0,.10,M['klri_blk']) for x in(-w/2+.15,w/2-.15) for y in(-.32,.32)]; b.b(-w/2,w/2,-.44,-.24,.2,.74,F); [b.b(s*(w/2-.09)-.09,s*(w/2-.09)+.09,-.42,.42,.2,.56,F) for s in(-1,1)]
        n=3; q=(w-.38)/n
        for i in range(n): x=-w/2+.19+i*q; b.b(x+.006,x+q-.006,-.24,.43,.205,.42,F); b.box((x+q/2,-.17,.58),(q-.02,.17,.40),F,0,(.16,'X'))
    return g
def lounge2(R):
    clauses(R,21.6,33.0); b=R.mb(); b.b(24.8,31.2,15.7,18.7,.02,.036,M['klri_rug']); R.out(b,'klri_rug2',.008); inst(R,'klri_sofa',sofa(),28,18.0,.034,PI,bevel=.035); seat(R,26.6,16.35,-.35); seat(R,29.4,16.35,.35)
    b=NB(); b.lathe((28,17.0,.036),[(1e-3,0),(.17,0),(.17,.30),(.52,.33),(.52,.375),(1e-3,.375)],'klri_sw',72); b.out(R,'ltable',bevel=.004); volumes(R,28.12,17.02,.413); trees(R,((20.2,18.4),(34.0,18.4)))
def trees(R,P):
    for i,(x,y) in enumerate(P): b=NB(); b.lathe((x,y,.02),[(1e-3,0),(.23,0),(.25,.02),(.27,.50),(.262,.51),(.245,.50),(.24,.44),(1e-3,.44)],'klri_sw',56); b.out(R,'pot'); b=R.mb(); b.cyl((x,y,.43),.235,.03,M['trunk'],24); R.out(b,'klri_soil',0); one('pachira_aquatica_01',R.F,x,y,.46,i*2.1+x,1.25,int(x))
# ================= 3. 지속가능·기후변화법제팀: 접히는 굴뚝과 펼쳐지는 태양광 =================
C2=(41.7,8.0); ZS=.32; NS=4; HB=.98; HS=.60; TP=.060; RT,DRS=.166,.026; WT=.011; STG=.052; ZF=ZS+HB+(NS-1)*STG+.095; NF=19; LF=1.50; RA=.40; STP=math.radians(9.2); TILT=math.radians(20); PZ=.0088
def tele(t):
    """이음마다 접힌 정도 [j=1..4]. 1.. 은 아래 이음. 접힐 때는 위에서부터 하나씩, 펴질 때는 한 번에 부드럽게"""
    x=I.lt(t,12); o=[]
    for j in range(1,NS): k=NS-1-j; o.append(1-I.smooth((x-3.05-.10*k)/2.05)+I.smooth((x-5.55-.80*k)/1.45))
    return o
def fan(t): x=I.lt(t,12); return 1-I.smooth((x-1.1)/2.1)+I.smooth((x-8.55)/2.55)
def tiltf(t): x=I.lt(t,12); return 1-I.smooth((x-.8)/1.0)+I.smooth((x-9.9)/1.2)
def on(i,n,t):
    """집 i 에 (선이 닿은 정도, 창의 불)"""
    x=I.lt(t,12); a=10.15+1.25*i/n; off=1-I.smooth((x-.55-.30*i/n)/.6); return max(off,I.smooth((x-a)/.5)),max(off,I.smooth((x-a-.1)/.5))
def rmats():
    """마을과 발전소 터의 재질: 회벽, 벽돌, 기와, 노출 콘크리트, 골함석, 풀, 아스팔트"""
    def base(name,col,rough=.6,metal=0,coat=0): m=mat(name,col,rough,metal,coat=coat); N,p=nt(m); return m,N,p,N.n('ShaderNodeTexCoord').outputs['Object']
    for name,a,b_ in(('klri_st0','#e2dccf','#a89d8c'),('klri_st1','#c2ae92','#8a775f'),('klri_st2','#9aa09c','#6d726f')):       # 회벽: 아래쪽 빗물 때와 얼룩
        m,N,p,o=base(name,a,.85); z=N.n('ShaderNodeSeparateXYZ',i0=o).outputs[2]; q=N.math('ADD',N.math('MULTIPLY',N.noise(N.n('ShaderNodeMapping',Vector=o,Scale=(1,1,.25)).outputs[0],38,5,.65),.75),N.math('MULTIPLY',N.math('EXPONENT',N.math('MULTIPLY',z,-70.)),.35)); f=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=q,**{'From Min':.40,'From Max':.85}).outputs[0]; N.t.links.new(N.mix(f,hexc(a),hexc(b_)),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=.25,Distance=.001,Height=N.noise(o,420,3,.7)).outputs[0],p.inputs['Normal'])
    m,N,p,o=base('klri_brk','#7a3a2a',.8); q=N.n('ShaderNodeSeparateXYZ',i0=o); v=N.n('ShaderNodeCombineXYZ',i0=N.math('ADD',q.outputs[0],q.outputs[1]),i1=q.outputs[2]).outputs[0]; k=N.n('ShaderNodeTexBrick',{'offset':.5},Vector=v,Color1=hexc('#74402f'),Color2=hexc('#4c271e'),Mortar=hexc('#8d8377'),Scale=1.,**{'Mortar Size':.00055,'Brick Width':.0125,'Row Height':.0050,'Mortar Smooth':.2,'Bias':-.1}); N.t.links.new(k.outputs[0],p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=.5,Distance=.001,Height=N.math('SUBTRACT',1,k.outputs[1])).outputs[0],p.inputs['Normal'])
    for name,a,b_,ro in(('klri_rf0','#1b1f24','#343a41',.42),('klri_rf1','#3f1f18','#5e3426',.62)): m,N,p,o=base(name,a,ro,coat=.15); N.t.links.new(N.mix(N.noise(o,30,5,.7),hexc(a),hexc(b_)),p.inputs['Base Color']); N.t.links.new(N.math('ADD',ro-.12,N.math('MULTIPLY',N.noise(o,75,4,.6),.3)),p.inputs['Roughness'])
    mat('klri_door','#3d2516',.5,coat=.2); mat('klri_frw','#ddd9d0',.45); mat('klri_frd','#1d2023',.4,.3); mat('klri_eave','#c9c3b6',.7); mat('klri_tank','#b9bfc2',.25,1)
    # 굴뚝 밑동과 바닥: 거푸집 널 자국이 가로로 남은 콘크리트
    m,N,p,o=base('klri_conc','#8d8a84',.7); q=N.n('ShaderNodeSeparateXYZ',i0=o); z=q.outputs[2]; ring=N.math('GREATER_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',N.math('DIVIDE',z,.082)),.5)),.476); an=N.math('ARCTAN2',q.outputs[1],q.outputs[0]); bd=N.math('FLOOR',N.math('MULTIPLY',an,7.0)); rw=N.math('FLOOR',N.math('DIVIDE',z,.082)); wn=N.n('ShaderNodeTexWhiteNoise',{'noise_dimensions':'2D'},Vector=N.n('ShaderNodeCombineXYZ',i0=bd,i1=rw).outputs[0]).outputs['Value']; vj=N.math('GREATER_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',N.math('MULTIPLY',an,7.0)),.5)),.487)
    a=N.noise(N.n('ShaderNodeMapping',Vector=o,Scale=(8,8,.7)).outputs[0],2.4,6,.62); c=N.noise(o,16,6,.62); J=N.math('MAXIMUM',ring,vj); T_=N.math('ADD',N.math('ADD',N.math('MULTIPLY',a,.55),N.math('MULTIPLY',c,.40)),N.math('MULTIPLY',wn,.16)); col=N.ramp(T_,[(.30,'#55524d'),(.50,'#85817a'),(.72,'#a8a398')]); N.t.links.new(N.mix(N.math('MULTIPLY',J,.6),col,hexc('#35322e')),p.inputs['Base Color']); N.t.links.new(N.math('ADD',.45,N.math('MULTIPLY',c,.4)),p.inputs['Roughness']); N.t.links.new(N.n('ShaderNodeBump',Strength=.6,Distance=.003,Height=N.math('SUBTRACT',N.math('ADD',N.math('MULTIPLY',N.noise(o,130,4,.7),.5),N.math('MULTIPLY',wn,.4)),N.math('MULTIPLY',J,1.4))).outputs[0],p.inputs['Normal'])
    m,N,p,o=base('klri_pad','#77746d',.75); a=N.noise(o,3.2,7,.66); c=N.noise(o,24,6,.7); q=N.n('ShaderNodeSeparateXYZ',i0=o); J=N.math('MAXIMUM',*[N.math('GREATER_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',N.math('DIVIDE',q.outputs[i],.21)),.5)),.4915) for i in(0,1)]); N.t.links.new(N.mix(N.math('MULTIPLY',J,.7),N.ramp(N.math('ADD',N.math('MULTIPLY',a,.6),N.math('MULTIPLY',c,.4)),[(.33,'#3f3d39'),(.52,'#69665f'),(.70,'#86827a')]),hexc('#26241f')),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=.3,Distance=.001,Height=N.noise(o,260,3,.7)).outputs[0],p.inputs['Normal'])
    m,N,p,o=base('klri_turf','#3a4526',.95); a=N.noise(o,3.6,6,.62); c=N.noise(o,60,5,.72); N.t.links.new(N.ramp(N.math('ADD',N.math('MULTIPLY',a,.62),N.math('MULTIPLY',c,.38)),[(.36,'#1a2113'),(.48,'#2e371f'),(.58,'#4b4f30'),(.70,'#726a48')]),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=1.,Distance=.006,Height=N.noise(o,340,3,.8)).outputs[0],p.inputs['Normal'])
    m,N,p,o=base('klri_asph','#2b2c2e',.8); N.t.links.new(N.mix(N.noise(o,9,6,.7),hexc('#1b1c1e'),hexc('#434446')),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=.35,Distance=.001,Height=N.noise(o,520,2,.7)).outputs[0],p.inputs['Normal'])
    for name,a,b_ in(('klri_clad','#8e969a','#5f666a'),('klri_cladd','#414a50','#2a3136'),('klri_roofm','#6f777b','#474e52')): m,N,p,o=base(name,a,.42,.55); q=N.noise(N.n('ShaderNodeMapping',Vector=o,Scale=(1,1,.22)).outputs[0],22,6,.68); N.t.links.new(N.mix(N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=q,**{'From Min':.38,'From Max':.68}).outputs[0],hexc(a),hexc(b_)),p.inputs['Base Color']); N.t.links.new(N.math('ADD',.26,N.math('MULTIPLY',q,.4)),p.inputs['Roughness'])
    mat('klri_wgl','#0c1418',.06,.0,coat=1.); mat('klri_coal','#0b0b0c',.6); m,N,p,o=base('klri_frame','#3a4247',.5,.6)
    m,N,p,o=base('klri_leaf','#33451d',.6); u=N.n('ShaderNodeNewGeometry').outputs['Random Per Island']; N.t.links.new(N.ramp(u,[(0,'#1a2612'),(.5,'#324322'),(1,'#5c6640')]),p.inputs['Base Color']); p.inputs['Subsurface Weight'].default_value=.25; p.inputs['Subsurface Radius'].default_value=(.004,.006,.002); mat('klri_bark','#3b2d22',.85)
    m,N,p,o=base('klri_win3','#0d1013',.14,coat=.5); v=N.n('ShaderNodeSeparateColor',i0=N.n('ShaderNodeObjectInfo').outputs['Color']).outputs[0]; r=N.n('ShaderNodeNewGeometry').outputs['Random Per Island']; e=N.math('MULTIPLY',N.math('ADD',.42,N.math('MULTIPLY',r,.75)),N.math('ADD',.72,N.math('MULTIPLY',N.noise(o,42,3,.6),.55))); N.t.links.new(N.mix(r,hexc('#ff9c3c'),hexc('#ffc777')),p.inputs['Emission Color']); N.t.links.new(N.math('MULTIPLY',N.math('MULTIPLY',v,e),4.2),p.inputs['Emission Strength'])            # 방마다 밝기와 색이 조금씩 다른 창
def wall(b,g,L,W,H,holes,m,fr='klri_frw',q=.0065):
    """구멍 난 벽. L: 왼쪽 아래 모서리(밖에서 볼 때 x=오른쪽 반대), 바깥이 +y. holes: (x,z,폭,높이,종류) 종류 w=창 d=문"""
    old=b.L; b.L=g.L=L; X=sorted({0,W,*[h[0] for h in holes],*[h[0]+h[2] for h in holes]}); Z=sorted({0,H,*[h[1] for h in holes],*[h[1]+h[3] for h in holes]})
    for x0,x1 in zip(X,X[1:]):
        for z0,z1 in zip(Z,Z[1:]):
            c,e=(x0+x1)/2,(z0+z1)/2
            if x1-x0<1e-6 or z1-z0<1e-6 or any(h[0]<c<h[0]+h[2] and h[1]<e<h[1]+h[3] for h in holes): continue
            b.add([(x0,0,z0),(x0,0,z1),(x1,0,z1),(x1,0,z0)],[(0,1,2,3)],m)
    for x,z,w,h,k in holes:
        b.add([(x,0,z),(x+w,0,z),(x+w,0,z+h),(x,0,z+h),(x,-q,z),(x+w,-q,z),(x+w,-q,z+h),(x,-q,z+h)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m); f=.0021
        if k=='d': b.box(x,x+w,-q,-q+.0012,z,z+h,'klri_door'); g.add([(x+w*.22,-q+.0016,z+h*.62),(x+w*.78,-q+.0016,z+h*.62),(x+w*.78,-q+.0016,z+h*.88),(x+w*.22,-q+.0016,z+h*.88)],[(3,2,1,0)],'klri_win3'); b.box(x-.006,x+w+.006,0,.016,z+h+.004,z+h+.0065,'klri_frd'); b.box(x-.004,x+w+.004,-.002,.014,-.004,.004,'klri_conc'); continue
        g.add([(x,-q,z),(x+w,-q,z),(x+w,-q,z+h),(x,-q,z+h)],[(3,2,1,0)],'klri_win3')
        for a,c,s,e in((x,x+f,z,z+h),(x+w-f,x+w,z,z+h),(x,x+w,z,z+f),(x,x+w,z+h-f,z+h),(x+w/2-f*.4,x+w/2+f*.4,z,z+h)): b.box(a,c,-q+.0004,-q+.0026,s,e,fr)
        b.box(x-.003,x+w+.003,-.001,.0042,z-.0032,z,'klri_eave')
    b.L=g.L=old
def slope(b,P,ux,run,rise,cols,m,th=.0062,rib=.0023):
    """기와 한 면. P: 처마의 시작점, ux: 처마를 따라가는 방향, cols: [(처마 위 자리, 위로 올라가는 몫 0..1)]"""
    ux=np.array(ux,'f8'); P=np.array(P,'f8'); sl=np.array([run[0],run[1],rise]); n=np.cross(ux,sl); n/=np.linalg.norm(n); n=n if n[2]>0 else -n
    A=np.array([P+ux*u for u,_ in cols]); B=np.array([P+ux*u+sl*k for u,k in cols]); V=np.vstack([A,B,A+n*th,B+n*th]); K=len(cols); i=np.arange(K-1); b.add(V,np.stack([i+2*K,i+1+2*K,i+1+3*K,i+3*K],1),m); b.add(V,np.stack([i,i+K,i+1+K,i+1],1),'klri_eave'); b.add(V,np.stack([i,i+1,i+1+2*K,i+2*K],1),m)
    for e in(0,K-1): b.add([V[e],V[e+K],V[e+3*K],V[e+2*K]],[(0,1,2,3)],m)
    for a,c in zip(A,B):
        if np.linalg.norm(c-a)>.012: b.tube([a+n*th-sl*.02,c+n*th],rib,m,6)
def pvarray(b,L,nx,nz,w=.026,h=.034):
    """지붕 위 태양광 판: 은빛 테와 짙은 셀. L 의 xy 면 위에 놓인다"""
    old=b.L; b.L=L
    for i in range(nx):
        for j in range(nz): x,y=(i-(nx-1)/2)*(w+.002),(j-(nz-1)/2)*(h+.002); b.box(x-w/2,x+w/2,y-h/2,y+h/2,0,.0022,'klri_bus'); [b.add([(x+a*w/4-w/4+.0012,y+c*h/3-h/3+.0010,.0024),(x+a*w/4+w/4-.0012,y+c*h/3-h/3+.0010,.0024),(x+a*w/4+w/4-.0012,y+c*h/3+h/3-.0010,.0024),(x+a*w/4-w/4+.0012,y+c*h/3+h/3-.0010,.0024)],[(0,1,2,3)],'klri_cell') for a in(-1,1) for c in(-.5,.5)]
    b.L=old
def house(kind,seed,k=1.):
    """마을의 집(1:43 쯤). 앞이 +y. 0 박공, 1 박공과 달개, 2 평지붕 양옥(옥상 태양광과 물탱크), 3 모임지붕. (몸, 창)"""
    r=R_(seed); b=NB(); g=NB(); w,d=.088*k*r.uniform(.95,1.08),.112*k*r.uniform(.94,1.1); two=kind==2 and r.random()<.6; h=(.082 if not two else .136)*k; wm=['klri_st0','klri_brk','klri_st1','klri_st0','klri_brk','klri_st2'][seed%6]; rm='klri_rf1' if seed%4==1 else 'klri_rf0'; e=.062*k; ov=.013
    b.box(-w-.004,w+.004,-d-.004,d+.004,-.012,.006,'klri_conc')
    fl=[.026*k]+([.026*k+.066*k] if two else [])
    def H(W,n,door=False):
        o=[]
        for q,z in enumerate(fl):
            for i in range(n):
                x=W*(i+.5)/n; ww=min(.034*k,W/n*.62); o.append((x-.012*k,.006,.024*k,.052*k,'d') if door and q==0 and i==n//2 else (x-ww/2,z,ww,.034*k,'w'))
        return o
    # wall() 의 밖은 +y 이므로 각 면마다 x 축이 벽을 따라가고 +y 가 밖을 보게 돌린다
    for (cx_,cy_,a),W,n,dr in(((-w,d,0.),2*w,2,True),((w,-d,PI),2*w,2,False),((w,d,-PI/2),2*d,3,False),((-w,-d,PI/2),2*d,3,False)): wall(b,g,T4((cx_,cy_,0))@R4(a,4,'Z'),W,h,H(W,n,dr),wm)
    if kind in(0,1):
        for s in(-1,1): b.add([(-w,s*d,h),(w,s*d,h),(0,s*d,h+e)],[(0,1,2)[::-s]],wm)
        wo=w+ov; eo=e*wo/w
        for s in(-1,1):
            y=np.linspace(-d-ov,d+ov,int((2*d+2*ov)/.0125)+1); slope(b,(s*wo,0,h+e-eo+.001),(0,1,0),(-s*wo,0),eo,[(q,1.) for q in y],rm)
        b.tube([(0,-d-ov-.002,h+e+.0075),(0,d+ov+.002,h+e+.0075)],.0052,rm,10); b.box(-w*.52-.011,-w*.52+.011,-d*.42-.011,-d*.42+.011,h+e*.3,h+e+.030,'klri_brk'); b.box(-w*.52-.013,-w*.52+.013,-d*.42-.013,-d*.42+.013,h+e+.028,h+e+.032,'klri_conc')
        if seed%3!=1: s=1 if r.random()<.5 else -1; a=math.atan2(eo,wo); pvarray(b,T4((s*w*.50,.012,h+e*.5+.0115))@R4(s*a,4,'Y'),2,4,.028,.036)
        if kind==1:                                      # 옆에 붙은 달개
            w2=.05*k; wall(b,g,T4((-w-w2*1.4,d*.62,0)),w2*1.4,h*.72,[(w2*.35,.022*k,w2*.7,.030*k,'w')],wm); wall(b,g,T4((-w-w2*1.4,-d*.5,0))@R4(PI/2,4,'Z'),d*1.12,h*.72,[(d*.4,.022*k,.032*k,.030*k,'w')],wm); b.add([(-w-w2*1.4,-d*.5,0),(-w-w2*1.4,-d*.5,h*.72),(-w,-d*.5,h*.72),(-w,-d*.5,0)],[(3,2,1,0)],wm); y=np.linspace(-d*.5-ov*.7,d*.62+ov*.7,int(d*1.2/.0125)+1); slope(b,(-w-w2*1.4-ov*.8,0,h*.70),(0,1,0),(w2*1.4+ov*.8,0),h*.24,[(q,1.) for q in y],rm)
    elif kind==3:
        W,D=w+ov,d+ov; e*=.9; n=int(2*D/.0125)+1
        for s in(-1,1): slope(b,(s*W,0,h),(0,1,0),(-s*W,0),e,[(y,min(1.,(D-abs(y))/W)) for y in np.linspace(-D,D,n)],rm); slope(b,(0,s*D,h),(1,0,0),(0,-s*W),e,[(x,max(0.,1-abs(x)/W)) for x in np.linspace(-W,W,int(2*W/.0125)+1)],rm)
        b.tube([(0,-(D-W),h+e+.007),(0,D-W,h+e+.007)],.005,rm,10); [b.tube([(sx*W,sy*D,h+.007),(0,sy*(D-W),h+e+.007)],.0042,rm,8) for sx in(-1,1) for sy in(-1,1)]
    else:
        b.box(-w-.006,w+.006,-d-.006,d+.006,h,h+.007,'klri_eave'); b.box(-w+.002,w-.002,-d+.002,d-.002,h+.007,h+.0085,'klri_conc')
        for x0,x1,y0,y1 in((-w-.002,w+.002,-d-.002,-d+.006),(-w-.002,w+.002,d-.006,d+.002),(-w-.002,-w+.006,-d,d),(w-.006,w+.002,-d,d)): b.box(x0,x1,y0,y1,h+.007,h+.022,wm)
        for j in(-1,1): pvarray(b,T4((.012,j*.036-.012,h+.024))@R4(.42,4,'X'),4,1,.028,.046); [b.tube([(.012+q*.05,j*.036+.008,h+.008),(.012+q*.05,j*.036+.008,h+.032)],.0012,'klri_steel2',6) for q in(-1,1)]
        b.lathe((-w*.62,-d*.66,h+.0085),[(1e-3,.012),(.014,.012),(.015,.014),(.015,.036),(.010,.041),(1e-3,.042)],'klri_tank',20); [b.tube([(-w*.62+q*.010,-d*.66+z*.010,h+.008),(-w*.62+q*.010,-d*.66+z*.010,h+.021)],.0010,'klri_steel2',6) for q in(-1,1) for z in(-1,1)]
        b.box(-w*.9,-w*.9+.010,d*.5,d*.5+.02,0.02,h*.55,'klri_steel2') if two else None
    return b,g
_TR={}
def mtree(s):
    """축소 나무: 가지와 잎 뭉치. 높이 1"""
    if s in _TR: return _TR[s]
    r=np.random.RandomState(s); b=NB(); rr=R_(s); C=[]
    b.tube(spl([(0,0,0),(.01,.0,.2),(-.01,.01,.42),(.0,.0,.66)],5),np.linspace(.030,.014,16),'klri_bark',7)
    for i in range(9): a=i*2.4+rr.random(); z=.30+.055*i; q=(.30-.018*i)*rr.uniform(.8,1.15); p=(q*math.cos(a),q*math.sin(a),z+.20+rr.uniform(0,.05)); b.tube(spl([(0,0,z),(p[0]*.5,p[1]*.5,z+.07),p],4),np.linspace(.012,.004,9),'klri_bark',5); C.append((*p,rr.uniform(.13,.19)))
    C+=[(0,0,.84,.17),(.05,-.04,.70,.20)]; n=2600; k=r.randint(0,len(C),n); C=np.array(C); d=r.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); P=C[k,:3]+d*(C[k,3]*r.uniform(.55,1.05,n)**.6)[:,None]*np.array((1,1,.82)); u=r.normal(size=(n,3)); u-=d*(u*d).sum(1,keepdims=True)*.6; u/=np.linalg.norm(u,axis=1,keepdims=True); v=np.cross(d,u); v/=np.linalg.norm(v,axis=1,keepdims=True)+1e-9; s_=r.uniform(.018,.032,n)[:,None]
    V=np.stack([P-u*s_,P-v*s_*.6,P+u*s_,P+v*s_*.6],1); b.add(V,np.arange(4*n).reshape(-1,4),'klri_leaf'); _TR[s]=b.mesh(f'tree{s}'); return _TR[s]
def shore(a):
    """땅의 가장자리: 가운데 둘레의 반지름. a 는 +x 에서 잰 각(+y 가 카메라 쪽)"""
    s=np.sin(a); c=np.cos(a); return 1/np.sqrt((c/2.14)**2+(s/np.where(s>0,1.80,1.30))**2)*(1+.035*np.sin(3*a+.6)+.022*np.sin(5*a+2.)+.012*np.sin(9*a))
OL=(0,.20); LH=.030
def land(R,F2):
    b=NB(); n=360; a=np.linspace(0,TAU,n,endpoint=False); q=shore(a); rs=np.linspace(0.02,1,26); h=lambda x,y,k:LH+.010*(1-k)*0+.006*np.sin(x*3.1+1)*np.cos(y*2.7)*np.clip((1-k)*4,0,1)
    P=np.array([[(OL[0]+q[i]*k*math.cos(a[i]),OL[1]+q[i]*k*math.sin(a[i]),0) for k in rs] for i in range(n)]); K=np.broadcast_to(rs,(n,26)); P[...,2]=h(P[...,0],P[...,1],K); b.grid(P,'klri_turf',wu=True)
    e=P[:,-1]; c=np.array((*OL,0)); u=(e-c)*(1,1,0); u/=np.linalg.norm(u,axis=1,keepdims=True); f=lambda o,z:np.c_[(e+u*o)[:,:2],np.full(n,z)]           # 물가의 돌 축대
    b.grid(np.stack([f(-.030,LH),f(-.030,LH+.010),f(.006,LH+.010),f(.010,LH+.006),f(.016,-.002)],1),'klri_conc',wu=True); return b.out(R,'land',F2@T4((0,0,ZS)),sharp=30)
def ribbon(b,P,w,z,m):
    P=np.asarray(P,'f8')[:,:2]; D=np.gradient(P,axis=0); D/=np.linalg.norm(D,axis=1,keepdims=True); S=np.stack([-D[:,1],D[:,0]],1)*w/2; f=lambda s:np.c_[P+S*s,np.full(len(P),z)]; b.grid(np.stack([f(-1),f(1)],1),m,uv=np.stack([np.repeat(np.linspace(0,1,len(P)),2),np.zeros(2*len(P))],1),flip=True)
LANES=[[(-.05,.44),(.0,.72),(.03,1.02),(.02,1.40),(.05,1.72)],[(1.62,.52),(1.10,.74),(.55,.92),(.02,.98),(-.55,.93),(-1.10,.76),(-1.60,.52)],[(1.42,1.10),(.95,1.30),(.45,1.40),(.02,1.42),(-.45,1.40),(-.95,1.29),(-1.42,1.06)]]
HS_=[ # 집: 자리(u 는 왼쪽, v 는 카메라 쪽), 도는 각, 종류
 (.27,1.66,.12,0),(.70,1.60,-.28,2),(1.12,1.42,-.42,3),(-.24,1.68,-.1,3),(-.68,1.61,.30,1),(-1.10,1.45,.45,0),(-1.44,1.22,.62,2),(1.48,1.24,-.60,1),
 (.30,1.17,.05,1),(.72,1.09,-.18,0),(1.16,.97,-.35,2),(-.30,1.18,.0,2),(-.74,1.10,.22,3),(-1.18,.98,.40,1),
 (.42,.69,.1,3),(.84,.58,-.15,1),(1.30,.52,-.3,0),(-.44,.70,-.05,0),(-.88,.60,.2,2),(-1.34,.52,.35,3)]
def plantsite(R,F2):
    """발전소였던 자리: 터빈 건물, 보일러 건물, 석탄 컨베이어, 저탄장 지붕, 배관과 송전탑"""
    b=NB(); L=F2@T4((0,0,ZS)); z0=LH+.008
    a=np.linspace(0,TAU,120,endpoint=False); s=np.sin(a); c=np.cos(a); sq=lambda v,p:np.sign(v)*np.abs(v)**p; b.prism([(1.78*x,-.30+.62*y) for x,y in zip(sq(c,.45),sq(s,.45))],LH-.02,z0,'klri_pad')
    def ribbed(x0,x1,y0,y1,za,zb,m,p=.013,t=.0035):
        b.box(x0,x1,y0,y1,za,zb,m); [b.box(x-.0032,x+.0032,y0-t,y1+t,za,zb,m) for x in np.arange(x0+p/2,x1,p)]; [b.box(x0-t,x1+t,y-.0032,y+.0032,za,zb,m) for y in np.arange(y0+p/2,y1,p)]
    # 터빈 건물(왼쪽): 콘크리트 하부, 골함석 상부, 띠창, 용마루 환기창
    x0,x1,y0,y1=.80,1.70,-.62,-.24; b.box(x0-.006,x1+.006,y0-.006,y1+.006,z0,z0+.055,'klri_conc'); ribbed(x0,x1,y0,y1,z0+.055,z0+.225,'klri_clad'); 
    for za,zb in((.085,.115),(.170,.192)):
        b.box(x0+.03,x1-.03,y1+.002,y1+.0046,z0+za,z0+zb,'klri_wgl'); [b.box(x-.0016,x+.0016,y1+.003,y1+.0062,z0+za,z0+zb,'klri_frame') for x in np.arange(x0+.03,x1-.02,.030)]; [b.box(x0+.03,x1-.03,y1+.003,y1+.0066,z0+q-.0014,z0+q+.0014,'klri_frame') for q in(za,zb)]
    for x in(x0+.12,x0+.34,x1-.16): b.box(x-.032,x+.032,y1+.002,y1+.010,z0,z0+.072,'klri_cladd'); [b.box(x-.031,x+.031,y1+.010,y1+.0112,z0+q,z0+q+.0015,'klri_frame') for q in np.arange(.008,.07,.009)]
    ym=(y0+y1)/2; e=.055; zt=z0+.225
    for s_ in(-1,1):
        Y=ym+s_*(.19+.016); b.add([(x0-.014,Y,zt-.004),(x1+.014,Y,zt-.004),(x1+.014,ym,zt+e),(x0-.014,ym,zt+e)],[(0,1,2,3)[::s_]],'klri_roofm'); [b.tube([(x,Y,zt-.002),(x,ym,zt+e+.002)],.0022,'klri_roofm',5) for x in np.arange(x0-.010,x1+.012,.0165)]
    for x in(x0,x1): b.add([(x,y0,zt),(x,y1,zt),(x,ym,zt+e)],[(0,1,2)],'klri_clad')
    for x in np.arange(x0+.09,x1-.05,.145): b.box(x-.045,x+.045,ym-.030,ym+.030,zt+e-.012,zt+e+.026,'klri_cladd'); b.box(x-.050,x+.050,ym-.038,ym+.038,zt+e+.026,zt+e+.031,'klri_roofm')
    # 보일러 건물: 드러난 철골과 층마다 발판
    X0,X1,Y0,Y1,HZ=.40,.72,-.66,-.32,.66; b.box(X0+.03,X1-.03,Y0+.03,Y1-.03,z0,z0+HZ-.05,'klri_cladd'); xs=np.linspace(X0,X1,5); ys=np.linspace(Y0,Y1,5); lv=np.linspace(z0+.10,z0+HZ,6)
    for x in xs:
        for y in(Y0,Y1): b.box(x-.006,x+.006,y-.006,y+.006,z0,z0+HZ+.02,'klri_frame')
    for y in ys:
        for x in(X0,X1): b.box(x-.006,x+.006,y-.006,y+.006,z0,z0+HZ+.02,'klri_frame')
    for q in lv:
        b.box(X0-.012,X1+.012,Y0-.012,Y1+.012,q-.004,q+.004,'klri_steel2')
        for y in(Y0-.012,Y1+.012): b.tube([(X0-.012,y,q+.030),(X1+.012,y,q+.030)],.0011,'klri_steel2',5); [b.tube([(x,y,q),(x,y,q+.030)],.0009,'klri_steel2',5) for x in np.arange(X0,X1+.01,.026)]
        for x in(X0-.012,X1+.012): b.tube([(x,Y0-.012,q+.030),(x,Y1+.012,q+.030)],.0011,'klri_steel2',5); [b.tube([(x,y,q),(x,y,q+.030)],.0009,'klri_steel2',5) for y in np.arange(Y0,Y1+.01,.026)]
    for i,(za,zb) in enumerate(zip([z0,*lv[:-1]],lv)): x=xs[(i*2+1)%4]; [b.tube([(x+d_*.0,Y1,za),(x+.08,Y1,zb)],.0026,'klri_frame',5) for d_ in(0,)]; b.tube([(x+.08,Y1,za),(x,Y1,zb)],.0026,'klri_frame',5); y=ys[(i*2)%4]; b.tube([(X0,y,za),(X0,y+.085,zb)],.0026,'klri_frame',5)
    ribbed(X0+.05,X1-.05,Y0+.05,Y1-.05,z0+HZ,z0+HZ+.10,'klri_clad'); b.box(X0+.04,X1-.04,Y0+.04,Y1-.04,z0+HZ+.10,z0+HZ+.108,'klri_roofm'); [b.tube([(X0+.09+q*.07,Y1-.09,z0+HZ+.10),(X0+.09+q*.07,Y1-.09,z0+HZ+.17)],.008,'klri_steel2',12) for q in range(3)]
    # 굴뚝으로 가는 연도와 집진기
    b.box(.18,.42,-.40,-.28,z0+.18,z0+.27,'klri_clad'); [b.box(x-.004,x+.004,-.405,-.275,z0+.175,z0+.275,'klri_frame') for x in np.arange(.20,.42,.04)]; b.L=T4((.12,-.24,z0+.225))@R4(-.75,4,'Z'); b.box(-.09,.09,-.055,.055,-.045,.045,'klri_clad'); b.L=None; [b.box(x-.005,x+.005,-.35,-.34,z0,z0+.18,'klri_frame') for x in(.24,.36)]
    # 저탄장(오른쪽): 골함석 둥근 지붕
    u0,u1,yc,rd=-1.70,-.86,-.36,.225; b.box(u0-.008,u1+.008,yc-rd-.010,yc+rd+.010,z0,z0+.060,'klri_conc'); th=np.linspace(0,PI,33); f=lambda x,r_:np.stack([np.full(33,x),yc+r_*np.cos(th),z0+.058+r_*.86*np.sin(th)],1); b.grid(np.stack([f(u0,rd),f(u1,rd)],0),'klri_clad',flip=True); [b.tube(f(x,rd+.001),.0032,'klri_clad',5) for x in np.arange(u0+.008,u1,.0175)]; [b.tube(f(x,rd+.002),.0062,'klri_frame',6) for x in np.linspace(u0,u1,8)]
    for x,fl in((u0,1),(u1,-1)): b.add(f(x,rd-.003),[np.arange(33)[::fl]],'klri_cladd')
    [b.box(x-.034,x+.034,yc+rd+.008,yc+rd+.013,z0,z0+.052,'klri_cladd') for x in np.linspace(u0+.12,u1-.12,4)]
    # 컨베이어: 저탄장에서 보일러 건물 꼭대기로 오르는 트러스 통로
    A,B=np.array((-1.02,-.47,z0+.235)),np.array((.42,-.49,z0+.60)); D=B-A; L_=np.linalg.norm(D); an=math.atan2(D[2],D[0]); old=b.L; b.L=T4(tuple(A))@R4(math.atan2(D[1],D[0]),4,'Z')@R4(-an,4,'Y'); b.box(-.03,L_,-.026,.026,.0,.052,'klri_clad'); [b.box(x-.0022,x+.0022,-.029,.029,-.001,.054,'klri_clad') for x in np.arange(-.02,L_,.014)]; b.box(-.03,L_,-.031,.031,.052,.058,'klri_roofm'); b.box(-.03,L_,.0262,.0296,.026,.040,'klri_wgl')
    for y in(-.028,.028):
        b.tube([(-.03,y,-.040),(L_,y,-.040)],.0030,'klri_frame',6); b.tube([(-.03,y,-.002),(L_,y,-.002)],.0030,'klri_frame',6); n=int(L_/.055); [b.tube([(i*.055,y,-.040),(i*.055+.0275,y,-.002)],.0017,'klri_frame',5) for i in range(n)]; [b.tube([(i*.055+.0275,y,-.002),((i+1)*.055,y,-.040)],.0017,'klri_frame',5) for i in range(n)]
    b.L=old
    for k in(.22,.46,.70):
        p=A+D*k
        for sx in(-1,1): [b.tube([(p[0]+sx*.050,p[1]+sy*.045,z0),(p[0]+sx*.008,p[1]+sy*.024,p[2]-.04)],.0042,'klri_frame',6) for sy in(-1,1)]
        for q in(.35,.7): zz=z0+(p[2]-.04-z0)*q; w_=.05-.042*q; [b.tube([(p[0]-w_,p[1]+sy*(.045-.021*q),zz),(p[0]+w_,p[1]+sy*(.045-.021*q),zz)],.0022,'klri_frame',5) for sy in(-1,1)]
    b.box(-1.10,-.98,-.55,-.39,z0+.17,z0+.325,'klri_cladd'); b.box(-1.108,-.972,-.558,-.382,z0+.325,z0+.332,'klri_roofm')
    # 물탱크 둘과 배관
    for x,rr_,h_ in((1.62,.075,.115),(1.45,.055,.090)): b.lathe((x,-.04,z0),[(rr_,0),(rr_,h_),(rr_*.96,h_+.004),(1e-3,h_+.020)],'klri_steel2',48); [b.lathe((x,-.04,z0),[(rr_,q),(rr_+.0022,q),(rr_+.0022,q+.003),(rr_,q+.003)],'klri_steel2',48) for q in np.arange(.02,h_,.022)]
    [b.tube(spl([(1.38,-.02+q*.016,z0+.03),(1.0,-.02+q*.016,z0+.03),(.80,-.03+q*.016,z0+.03),(.56,-.10+q*.016,z0+.03),(.40,-.20+q*.016,z0+.03)],8),.0052,'klri_steel2',8) for q in range(3)]
    # 송전탑과 처진 전선
    def pyl(u,v,H):
        w0,w1=.045,.010; z=np.linspace(0,H,9); w=lambda q:w1+(w0-w1)*(1-q/H)**1.3
        for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1)): b.tube([(u+sx*w(q),v+sy*w(q),z0-.01+q) for q in z],.0024,'klri_steel2',5)
        for q0,q1 in zip(z,z[1:]):
            c0=[(u+sx*w(q0),v+sy*w(q0),z0-.01+q0) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]; c1=[(u+sx*w(q1),v+sy*w(q1),z0-.01+q1) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]; [(b.tube([c0[i],c1[(i+1)%4]],.0012,'klri_steel2',4),b.tube([c0[(i+1)%4],c1[i]],.0012,'klri_steel2',4)) for i in range(4)]
        o=[]
        for q in(.70,.83,.95): Z=z0-.01+H*q; [b.tube([(u+s_*w(H*q),v,Z+.012),(u+s_*.085*(1.15-q*.35),v,Z)],.0020,'klri_steel2',5) for s_ in(-1,1)]; [b.tube([(u+s_*w(H*q),v,Z-.006),(u+s_*.085*(1.15-q*.35),v,Z)],.0014,'klri_steel2',5) for s_ in(-1,1)]; o+=[(u+s_*.085*(1.15-q*.35),v,Z-.012) for s_ in(-1,1)]
        return o
    P1,P2,P3=pyl(-1.86,.18,.62),pyl(-.86,-.98,.60),pyl(-1.60,-.80,.62)
    for A_,B_ in((P1,P3),(P3,P2)):
        for p,q in zip(A_,B_): u=np.linspace(0,1,17)[:,None]; W=np.array(p)*(1-u)+np.array(q)*u; W[:,2]-=.05*4*(u*(1-u))[:,0]; b.tube(W,.0009,'klri_blk',4)
    b.out(R,'site',L,sharp=30)
def room3(R):
    rmats(); lamp_mat('klri_line3','#ffb65a',2.3,'#c89a55',True); _TR.clear(); cx,cy=C2; flatceil(R,36.1,53.9,.3,YA-.16,HC,'klri_ceil'); battens(R,36.1,53.9)
    cam=Vector(LABS[2][1]); vd=Vector((cx-cam.x,cy-cam.y)).normalized(); rz=math.atan2(-vd.y,-vd.x)-PI/2       # 보는 쪽을 향한 틀: 로컬 +y 가 카메라, +x 가 화면 왼쪽
    F2=T4((cx,cy,0))@R4(rz,4,'Z')
    # 무대: 먹빛 돌 원판. 윤이 나는 윗면이 밤바다가 된다
    b=NB(); b.lathe((cx,cy,0),[(1e-3,.02),(2.45,.02),(2.45,.10),(2.78,.10),(2.80,.12),(2.80,ZS-.012),(2.788,ZS),(1e-3,ZS)],'klri_stage',200); b.out(R,'stage',sharp=30); b=NB(); band(b,cx,cy,2.46,2.48,.04,.075,'klri_led',160); b.out(R,'stagel',glow=True)
    # 뒤 벽: 비스듬히 선 먹빛 석벽
    Lw=F2@T4((.25,-3.45,0)); b=NB(); W_=4.1; b.box(-W_,W_,-.16,-.03,0,HC-.09,'klri_inkp'); n=6
    for i in range(n): b.box(-W_+i*2*W_/n+.003,-W_+(i+1)*2*W_/n-.003,-.03,0,.08,HC-.09,'klri_si')
    b.out(R,'screen',Lw,bevel=.004); mr=1.46; L_=F2@T4((0,-1.30,ZS+1.36))@R4(-PI/2,4,'X')          # 부채와 굴뚝 바로 뒤에 선 해. 아래는 무대에 잠겨 있다
    az=np.linspace(0,TAU,241); ed=lambda r,z:np.stack([r*np.cos(az),np.minimum(r*np.sin(az),1.365),np.full(241,z)],1)
    b=NB(); rs=[1e-3,mr*.35,mr*.7,mr-.014,mr]; b.grid(np.stack([ed(r,.034 if r<mr else .020) for r in rs],1),'klri_sun'); b.out(R,'sun',L_,glow=True,sharp=30); b=NB(); b.grid(np.stack([ed(mr+.002,-.02),ed(mr+.020,-.02),ed(mr+.020,.045),ed(mr+.002,.045)],1),'klri_goldb',wv=True); b.grid(np.stack([ed(1e-3,-.018),ed(mr+.01,-.018)],1),'klri_blk',flip=True); b.out(R,'sunr',L_); b=NB(); b.box(-W_,W_,.0,.012,.02,.045,'klri_ledj'); b.out(R,'horizon',Lw,glow=True)
    # 땅, 발전소 터, 마을 길
    land(R,F2); plantsite(R,F2); b=NB(); LZ=F2@T4((0,0,ZS)); P_=[spl(q,16) for q in LANES]; [(ribbon(b,p,w_+.022,LH+.0072,'klri_conc'),ribbon(b,p,w_,LH+.0082+.0003*i,'klri_asph')) for i,(p,w_) in enumerate(zip(P_,(.105,.092,.080)))]; b.out(R,'lanes',LZ,smooth=False)
    # 굴뚝: 거푸집 자국이 남은 콘크리트 밑동과 접히는 세 단. 붉은 띠는 위쪽 단에만 있다
    ZP_=LH+.008; q=RT+DRS*(NS-1); er=lambda z:q+TP*max(0.,1-z/HB)**1.5; b=NB(); b.lathe((0,0,0),[(er(z),z) for z in np.linspace(0,HB-.004,24)]+[(q-.004,HB),(q-WT+.003,HB),(q-WT,HB-.003)],'klri_conc',128); b.lathe((0,0,0),[(q-WT,HB-.003),(q-WT,0)],'klri_gun',96)
    b.lathe((0,0,0),[(er(0)+.055,ZP_-.01),(er(0)+.055,ZP_+.020),(er(0)+.048,ZP_+.026),(er(0)-.01,ZP_+.026)],'klri_conc',96)
    for z in(.46,HB-.075):                                               # 점검 발판과 난간
        e=er(z); b.lathe((0,0,0),[(e-.002,z),(e+.048,z),(e+.048,z+.006),(e-.002,z+.006)],'klri_gun',96); [b.tube(arc(0,0,e+.045,z+h_,72)[:-1],.0015,'klri_steel2',6) for h_ in(.022,.042)]
        for a in np.arange(0,TAU,TAU/30): c_,s_=math.cos(a),math.sin(a); b.tube([((e+.045)*c_,(e+.045)*s_,z),((e+.045)*c_,(e+.045)*s_,z+.042)],.0013,'klri_steel2',5); a%(TAU/10)<1e-6 or b.tube([(e*c_,e*s_,z-.035),((e+.042)*c_,(e+.042)*s_,z)],.0020,'klri_gun',5)
    b.L=F2.to_3x3().to_4x4()@R4(math.radians(118),4,'Z'); gx=lambda z:er(z)+.020
    for s_ in(-1,1): b.tube([(gx(z),s_*.022,z) for z in np.linspace(ZP_,HB+.01,24)],.0030,'klri_steel2',6)
    [b.tube([(gx(z),-.022,z),(gx(z),.022,z)],.0020,'klri_steel2',5) for z in np.arange(ZP_+.03,HB,.030)]; [b.tube([(gx(z)+.034*math.sin(a),.030*math.cos(a),z) for a in np.linspace(0,PI,9)],.0015,'klri_steel2',5) for z in np.arange(.20,HB,.052)]; b.L=None
    b.L=F2.to_3x3().to_4x4()@R4(math.radians(66),4,'Z'); b.box(er(.05)-.012,er(.05)+.006,-.040,.040,ZP_+.02,ZP_+.125,'klri_gun'); b.box(er(.05)+.004,er(.05)+.012,-.034,.034,ZP_+.022,ZP_+.118,'klri_cladd'); b.L=None
    b.out(R,'stack0',T4((cx,cy,ZS)),sharp=40)
    BN=[None,('klri_conc','klri_cwht'),('klri_cwht','klri_cred'),('klri_cred','klri_cwht')]          # 단마다 (아래, 위 띠)
    for k in range(1,NS):
        q=RT+DRS*(NS-1-k); b=NB(); lo,hi=BN[k]; z0=-.03; top=HS-(.030 if k==NS-1 else 0); cut=HS*(.62 if k==1 else .5); b.lathe((0,0,0),[(q-WT,z0),(q,z0),(q,cut)],lo,112); b.lathe((0,0,0),[(q,cut),(q,top-(0 if k==NS-1 else .003))]+([] if k==NS-1 else [(q-.003,HS),(q-WT+.002,HS),(q-WT,HS-.002)]),hi,112); k==NS-1 and b.lathe((0,0,0),[(q,top),(q+.004,top),(q+.004,HS-.003),(q+.001,HS),(q-WT+.002,HS),(q-WT,HS-.002)],'klri_blk',112); b.lathe((0,0,0),[(q-WT,HS-.002),(q-WT,z0)],'klri_gun',96)
        for z in(.012,HS-.050): b.lathe((0,0,0),[(q-.001,z),(q+.0045,z),(q+.0045,z+.006),(q-.001,z+.006)],'klri_gun',112)
        o=b.out(R,f'stack{k}',T4((cx,cy,ZS+HB+(k-1)*HS)),sharp=40); I.anim(o,'fn',lambda t,k=k:T4((0,0,-(HS-STG)*sum(tele(t)[:k]))))
    # 태양광 부채: 굴뚝 안에 접혀 서 있다가 펼쳐진다
    b=NB(); b.lathe((0,0,0),[(.052,ZS+.05),(.052,ZF-.14),(.044,ZF-.13),(.044,ZF-.075),(.030,ZF-.070),(.030,ZF)],'klri_steel',40); b.out(R,'mast',T4((cx,cy,0)))
    hub=F2@T4((0,0,ZF)); me=blade()
    for i in range(NF):
        o=ob(R,me,f'pv{i:02d}',hub,glow=True); u=i-(NF-1)/2; I.anim(o,'fn',lambda t,u=u:R4(TILT*tiltf(t),4,'X')@T4((0,u*PZ,0))@R4(u*STP*fan(t),4,'Y'))
    b=NB(); b.L=R4(PI/2,4,'X'); q=NF*PZ/2+.008; b.lathe((0,0,0),[(1e-3,-q),(.050,-q),(.054,-q+.004),(.054,q-.004),(.050,q),(.034,q),(.032,q+.004),(.020,q+.004),(.018,q+.010),(1e-3,q+.010)],'klri_goldb',64); [b.tube([(.042*math.cos(a),.042*math.sin(a),q-.001),(.042*math.cos(a),.042*math.sin(a),q+.0035)],.0038,'klri_steel2',6) for a in np.arange(0,TAU,TAU/8)]; o=b.out(R,'hub',hub,sharp=30); I.anim(o,'fn',lambda t:R4(TILT*tiltf(t),4,'X'))
    # 마을: 굴뚝에서 가까운 집부터 불이 켜진다. 가로등은 옆집과 함께 켜진다
    H_=sorted(HS_,key=lambda h:math.hypot(h[0],h[1])); lamps=[(.075,1.24),(-.055,.84),(.50,1.46),(-.50,1.46),(.95,.83),(-.95,.84),(1.02,1.21),(-1.0,1.215),(.09,1.62),(-1.46,.62)]
    lh=[min(range(len(H_)),key=lambda i:math.hypot(H_[i][0]-p[0],H_[i][1]-p[1])) for p in lamps]; pl=NB()
    for i,(u,v,a,kd) in enumerate(H_):
        L=F2@T4((u,v,ZS+LH+.006))@R4(-a,4,'Z'); b,g=house(kd,i*7+3,1.12); b.out(R,f'house{i}',L,bevel=.0008,sharp=30)
        for (lu,lv),j in zip(lamps,lh):
            if j!=i: continue
            Li=L.inverted()@F2@T4((lu,lv,ZS+LH+.006)); g.L=Li; g.lathe((.026,0,.1195),[(1e-3,0),(.0075,.0),(.0060,.003),(1e-3,.0032)],'klri_win3',14); g.L=None; pl.L=T4((lu,lv,ZS+LH+.006)); pl.lathe((0,0,0),[(.0062,0),(.0062,.010),(.0028,.014),(.0022,.118)],'klri_gun',12); pl.tube(spl([(0,0,.116),(.006,0,.1255),(.018,0,.127),(.034,0,.1255)],5),.0018,'klri_gun',8); pl.lathe((.026,0,.1225),[(.0092,0),(.0080,.004),(1e-3,.006)],'klri_gun',16); pl.L=None
        o=g.out(R,f'win{i}',L,glow=True,smooth=False)
        def fn(t,o=o,i=i):
            e=on(i,len(H_),t)[1]
            if abs(o.color[0]-e)>1e-4: o.color=(e,e,e,1)
            return I4
        o.color=(1,1,1,1); I.anim(o,'fn',fn)
    pl.out(R,'poles',F2)
    for i,(p,w_) in enumerate(((P_[0],.105),(P_[1][:49][::-1],.092),(P_[1][48:],.092),(P_[2][:49][::-1],.080),(P_[2][48:],.080))):          # 길섶을 따라 흐르는 가는 빛줄
        n=NB(); D=np.gradient(p[:,:2],axis=0); D/=np.linalg.norm(D,axis=1,keepdims=True); s_=1 if i in(0,2,4) else -1; Q=p[:,:2]+np.stack([-D[:,1],D[:,0]],1)*s_*(w_/2+.005); ribbon(n,np.c_[Q,0*Q[:,0]],.0048,LH+.0096,'klri_line3'); ln=n.out(R,f'line{i}',LZ,glow=True,smooth=False); t0=(9.75,10.15,10.15,10.55,10.55)[i]
        def fl(t,o=ln,t0=t0,i=i):
            x=I.lt(t,12); e=max(1-I.smooth((x-.5-.12*i)/.9),I.smooth((x-t0)/1.05))
            if abs(o.color[0]-e)>1e-4: o.color=(e,e,e,1)
            return I4
        ln.color=(1,1,1,1); I.anim(ln,'fn',fl)
    # 나무
    r=R_(12); T_=[]
    for _ in range(4000):
        if len(T_)>=62: break
        a=r.random()*TAU; k=r.uniform(.2,.965); u,v=OL[0]+float(shore(np.array(a)))*k*math.cos(a),OL[1]+float(shore(np.array(a)))*k*math.sin(a)
        if v<.36 and abs(u)<1.86 and v>-.96: continue
        if v<-.2 and abs(u)<1.2: continue
        if any(math.hypot(u-h[0],v-h[1])<.165 for h in HS_) or any(np.hypot(p[:,0]-u,p[:,1]-v).min()<.085 for p in P_) or any(math.hypot(u-q[0],v-q[1])<.075 for q in T_) or math.hypot(u,v)<.45: continue
        T_.append((u,v))
    for i,(u,v) in enumerate(T_): s=r.uniform(.085,.150)*(1.15 if v<.4 else .92); ob(R,mtree(i%4),f'mt{i}',F2@T4((u,v,ZS+LH-.002))@R4(r.random()*TAU,4,'Z')@Matrix.Diagonal((s*.95,s*.95,s,1)))
    # 빛: 왼쪽 위에서 드는 해 같은 빛 하나
    for v,z,e,an_,co in(((-1.95,2.45,3.18),1.05,400,58,(1,.94,.84)),((1.7,1.8,3.18),.9,190,64,WM)): R.spot(tuple(F2@Vector(v)),(cx,cy,z),e,an_,co).visible_glossy=False      # 판 유리에 전구 모양이 비치지 않게
    p=F2@Vector((.25,-3.45+.08+.24,3.22)); R.glow(*p,7.9,.05,60,WM,rot=rz)
    R.light(cx,cy,3.22,5,5,30,WM); p=F2@Vector((-.5,1.25,3.20)); R.glow(*p,3.6,1.1,70,(1,.97,.92),rot=rz); b=NB(); b.grid(np.array([[(x,y,0) for y in(-1.5,1.5)] for x in(-3.2,3.2)]),'klri_sheen',uv=[(0,0),(0,1),(1,0),(1,1)]); o=b.out(R,'sheen',F2@T4((-.9,1.35,3.235)),glow=True); o.visible_camera=o.visible_diffuse=o.visible_shadow=False      # 판 유리에만 비치는 넓고 옅은 하늘빛
    clauses(R,39.4,51.0,seed=8); longtable(R,45.2,16.9,4.4,6); trees(R,((38.2,18.4),(52.0,18.4)))
def blade():
    """태양광 꽃잎 한 장: 축에서 뻗은 가는 강철 팔 위에 은빛 테를 두른 판. 축은 원점, 위로 뻗는다. 앞면 +y"""
    b=NB(); tn=math.tan(STP/2); hw=lambda r:r*tn-.0022; r0,r1=RA,LF; y0,y1=-.0026,.0028; q=.0052
    b.box(-.0105,.0105,-.0024,.0012,.030,r0+.05,'klri_steel2'); b.box(-.0040,.0040,.0012,.0034,.050,r0+.02,'klri_steel2'); b.lathe((0,0,0),[(1e-3,0)]*2,'klri_steel2',4) if 0 else None
    P=[(-hw(r0),r0),(hw(r0),r0),(hw(r1),r1-.004),(hw(r1)-.004,r1),(-hw(r1)+.004,r1),(-hw(r1),r1-.004)]; m=len(P); b.add([(x,y0,z) for x,z in P]+[(x,y1,z) for x,z in P],[(i,(i+1)%m,(i+1)%m+m,i+m) for i in range(m)],'klri_bus'); b.add([(x,y0,z) for x,z in P],[tuple(range(m))[::-1]],'klri_jpv'); b.add([(x,y1,z) for x,z in P],[tuple(range(m))],'klri_bus')
    I_=[(-hw(r0)+q*.7,r0+q),(hw(r0)-q*.7,r0+q),(hw(r1)-q,r1-q),(-hw(r1)+q,r1-q)]; b.add([(x,y1+.0002,z) for x,z in I_],[(0,1,2,3)[::-1]],'klri_jpv')
    N=11; ra=np.linspace(r0+q+.001,r1-q-.001,N+1); g=.0011
    for i in range(N):
        a,c=ra[i]+g,ra[i+1]-g; C=2
        for j in range(C):
            f=lambda r,u:(-(hw(r)-q*1.05)+2*(hw(r)-q*1.05)*u); q0,q1=j/C,(j+1)/C; Q=[(f(a,q0)+g,a),(f(a,q1)-g,a),(f(c,q1)-g,c),(f(c,q0)+g,c)]; b.add([(x,y1+.0005,z) for x,z in Q],[(3,2,1,0)],'klri_cell')
            for u in(.2,.4,.6,.8): X_=[f(a,q0)+g+u*(f(a,q1)-f(a,q0)-2*g),f(c,q0)+g+u*(f(c,q1)-f(c,q0)-2*g)]; b.add([(X_[0]-.00028,y1+.0007,a),(X_[0]+.00028,y1+.0007,a),(X_[1]+.00028,y1+.0007,c),(X_[1]-.00028,y1+.0007,c)],[(3,2,1,0)],'klri_bus')
    return b.mesh('blade',False)
# ================= 조립 =================
def hold(R,k,old):
    """방 k 의 동작은 카메라가 그 방에 있을 때만 움직인다(문 너머로 보이는 방은 정지 화면의 자세)"""
    Fi=R.F.inverted(); cam=lambda:bpy.context.scene.camera; here=lambda:cam() is not None and sum((Fi@cam().location).x>x for x in R.PX)==k
    for q in set(I.ANIM)-old:
        kind,B,a=I.ANIM[q]
        if kind=='fn': I.ANIM[q]=(kind,B,(lambda t,g=a[0]:g(t if here() else I.T0),))
def build(R):
    kmats(); shellK(R)
    for k,f in enumerate((room1,room2,room3)): n=set(I.ANIM); f(R); hold(R,k,n)
