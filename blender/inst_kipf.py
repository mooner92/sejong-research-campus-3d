"""한국조세재정연구원(KIPF): 나라 살림을 보여 주는 진열장. 배치와 사물은 창작
  세제연구센터 · 음료병과 각설탕: 병마다 든 당류만큼 각설탕이 기둥으로 쌓이고, 빛줄(기준선)이 한 칸 내려오면 천장의 집게가 병에서 각설탕을 꺼낸다(세법연구 25-06: 영국 청량음료 부담금의 당류 기준 강화와 배합 변경).
                뒤 벽은 품목 분류장이고, 불 켜진 네 칸에 폐배터리의 네 단계(팩 → 셀 → 검은 가루 → 결정)가 놓인다(관세연구 26-03)
  재정지출분석센터 · 예산 서랍장: 열두 분야의 2026년 예산(2025 하반기 재정동향 표 1-Ⅰ-3, 조원)과 똑같은 비율로 서랍이 밀려 나온다
  국가회계재정통계센터 · 높이가 같은 두 유리 탑: 왼쪽은 자산(댐·항만·철도·도로·건물), 오른쪽은 부채 2,772.0 과 순자산 821.5(조원). 양쪽에 같은 두께의 블록이 함께 얹힌다(알기 쉬운 국가회계 2026)
공통 언어: 각설탕의 흰색, 유리, 호두나무, 따뜻한 회색 금속. 와인빛은 기준선과 부채, 서랍 안감에만 쓴다"""
from real import *
from mathutils import noise as mnoise
TAU=2*math.pi; PI=math.pi; T4=Matrix.Translation; R4=Matrix.Rotation; WM=(1,.93,.85); OFF=Matrix.Scale(1e-4,4)
ACT={0:12,1:10,2:10}                                     # 동작 한 바퀴(초)
LABS=[('tax',(2.15,12.58,1.55),(7.342,8.74,1.188),21.6),('budget',(22.35,12.75,1.68),(26.304,7.247,1.123),23.3),('account',(38.3,12.38,1.6),(43.952,7.393,1.363),24)]
YA,YB=11.2,14.8                                          # 통로 양옆
# ================= 메시 =================
class G:
    """넘파이 메시 빌더. fr(4x4)을 바꾸면 그 자리에 놓인다"""
    def __init__(s): s.V=[]; s.F=[]; s.MI=[]; s.ms=[]; s.n=0; s.fr=None
    def add(s,V,F,m):
        V=np.asarray(V,'f8').reshape(-1,3); F=np.asarray(F,'i8'); F=F[None] if F.ndim==1 else F
        if s.fr is not None: V=V@s.fr[:3,:3].T+s.fr[:3,3]
        if m not in s.ms: s.ms.append(m)
        s.V.append(V); s.F.append(F+s.n); s.MI.append(np.full(len(F),s.ms.index(m),'i4')); s.n+=len(V)
    def at(s,L=None): s.fr=None if L is None else np.array(L,'f8'); return s
    def stamp(s,g,L):
        """다른 메시를 L 자리에 찍는다"""
        L=np.array(L,'f8'); k=[s.ms.index(m) if m in s.ms else (s.ms.append(m),len(s.ms)-1)[1] for m in g.ms]
        for V,F,I_ in zip(g.V,g.F,g.MI): s.V.append(V@L[:3,:3].T+L[:3,3]); s.F.append(F+s.n); s.MI.append(np.array(k,'i4')[I_])
        s.n+=g.n
    def grid(s,P,m,wu=False,wv=False,flip=False):
        a,b,_=P.shape; i,j=np.meshgrid(np.arange(a if wu else a-1),np.arange(b if wv else b-1),indexing='ij'); i,j=i.ravel(),j.ravel(); q=lambda i,j:(i%a)*b+j%b
        F=np.stack([q(i,j),q(i+1,j),q(i+1,j+1),q(i,j+1)],1); s.add(P,F[:,::-1] if flip else F,m)
    def box(s,c,d,m,rz=0.):
        x,y,z=[a/2 for a in d]; P=np.array([(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],'f8')
        if rz: k,q=math.cos(rz),math.sin(rz); P=np.stack([P[:,0]*k-P[:,1]*q,P[:,0]*q+P[:,1]*k,P[:,2]],1)
        s.add(P+np.array(c),[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    def b(s,x0,x1,y0,y1,z0,z1,m): s.box(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(abs(x1-x0),abs(y1-y0),abs(z1-z0)),m)
    def lathe(s,c,prof,m,n=48,rf=None):
        a=np.arange(n)*TAU/n; k=np.ones(n) if rf is None else rf(a); s.grid(np.stack([np.stack([c[0]+r*k*np.cos(a),c[1]+r*k*np.sin(a),np.full(n,c[2]+z)],-1) for r,z in prof],1),m,wu=True)
    def cyl(s,c,r,h,m,n=24,r2=None): r2=r if r2 is None else r2; s.lathe(c,[(1e-5,0),(r,0),(r2,h),(1e-5,h)],m,n)
    def tube(s,P,r,m,n=8,cap=True):
        P=np.asarray(P,'f8'); K=len(P); r=np.broadcast_to(np.asarray(r,'f8'),(K,)); d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-12; u=np.cross(d[0],(0,0,1.)); u=u if np.linalg.norm(u)>1e-3 else np.array([1.,0,0]); a=np.arange(n)*TAU/n; O=np.empty((K,n,3))
        for i in range(K): u=u-d[i]*(u@d[i]); u/=np.linalg.norm(u)+1e-12; w=np.cross(d[i],u); O[i]=P[i]+r[i]*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*w)
        s.grid(O,m,wv=True)
        if cap: s.add(O[0],np.arange(n)[::-1],m); s.add(O[-1],np.arange(n),m)
    def rod(s,a,b,r,m,n=10): s.tube([a,b],r,m,n)
    def prism(s,P,z0,z1,m):
        P=np.asarray(P,'f8'); n=len(P); x,y=P[:,0],P[:,1]; P=P[::-1] if (x*np.roll(y,-1)-np.roll(x,-1)*y).sum()<0 else P; V=np.vstack([np.c_[P,np.full(n,z0)],np.c_[P,np.full(n,z1)]]); i=np.arange(n); s.add(V,np.stack([i,(i+1)%n,(i+1)%n+n,i+n],1),m); s.add(V,i+n,m); s.add(V,i[::-1],m)
    def side(s,P,y0,y1,m):
        """x-z 단면을 y 로 민 기둥"""
        P=np.asarray(P,'f8'); n=len(P); x,y=P[:,0],P[:,1]; P=P[::-1] if (x*np.roll(y,-1)-np.roll(x,-1)*y).sum()>0 else P; V=np.vstack([np.c_[P[:,0],np.full(n,y0),P[:,1]],np.c_[P[:,0],np.full(n,y1),P[:,1]]]); i=np.arange(n); s.add(V,np.stack([i,(i+1)%n,(i+1)%n+n,i+n],1),m); s.add(V,i+n,m); s.add(V,i[::-1],m)
    def ball(s,c,r,m,n=14,k=1.): s.lathe(c,[(r*math.sin(PI*j/n)+1e-5,-r*k*math.cos(PI*j/n)) for j in range(n+1)],m,n*2)
    def mesh(s,name,smooth=True,sharp=38,solid=False):
        V=np.concatenate(s.V); me=bpy.data.meshes.new('kipf_'+name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype('f4').ravel()); L=np.concatenate([f.ravel() for f in s.F]); T=np.concatenate([np.full(len(f),f.shape[1]) for f in s.F]); me.loops.add(len(L)); me.loops.foreach_set('vertex_index',L.astype('i4')); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start',np.concatenate([[0],np.cumsum(T)[:-1]]).astype('i4')); me.polygons.foreach_set('material_index',np.concatenate(s.MI))
        for m in s.ms: me.materials.append(M[m])
        me.update(calc_edges=True); me.validate()
        if solid:                                        # 굴절하는 유리: 안팎이 맞물린 닫힌 면이어야 한다
            import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b,verts=b.verts,dist=2e-5); bmesh.ops.dissolve_degenerate(b,edges=b.edges,dist=1e-6); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free()
        if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(sharp))
        return me
    def out(s,R,name,L=None,glow=False,bevel=0,smooth=True,sharp=38,solid=False,seg=2): return put(R,s.mesh(name,smooth,sharp,solid),name,L,glow,bevel,seg) if s.V else None
def put(R,me,name,L=None,glow=False,bevel=0,seg=2):
    o=bpy.data.objects.new('kipf_'+name,me); bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@(L or Matrix())
    if glow: o['lg']='glow'
    if bevel: q=o.modifiers.new('b','BEVEL'); q.width=bevel; q.segments=seg; q.limit_method='ANGLE'
    return o
def move(o,R,fn): o.matrix_world=R.F; I.anim(o,'fn',fn); return o
def arc(c,r,a0,a1,n=64,z=0.): a=np.linspace(a0,a1,n+1); return np.stack([c[0]+r*np.cos(a),c[1]+r*np.sin(a),np.full(n+1,z)],1)
def arcbox(g,c,r0,r1,a0,a1,z0,z1,m,n=64):
    """호를 따라 휜 각재"""
    P=np.stack([arc(c,r,a0,a1,n,z) for r,z in((r0,z0),(r1,z0),(r1,z1),(r0,z1))],1); g.grid(P,m,wv=True,flip=a1>a0); g.add(P[0],[0,1,2,3],m); g.add(P[-1],[3,2,1,0],m)
# ================= 재질 =================
def wood(name,tex,scale=1.6,rough=.8,val=1.,sat=1.,vary=.16,coat=.12,tint=None):
    """판마다 결의 자리와 밝기가 다른 호두나무"""
    m=mat(name,'#6a4129',.45,coat=coat); N,p=nt(m); r=N.n('ShaderNodeTexWhiteNoise',{'noise_dimensions':'1D'},W=N.math('MULTIPLY',N.math('ADD',N.n('ShaderNodeNewGeometry').outputs['Random Per Island'],N.n('ShaderNodeObjectInfo').outputs['Random']),93.7)); v=N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=N.n('ShaderNodeTexCoord').outputs['Object'],i1=N.n('ShaderNodeVectorMath',{'operation':'SCALE'},i0=r.outputs['Color'],Scale=17.).outputs[0]).outputs[0]; mp=N.n('ShaderNodeMapping',Vector=v,Scale=(1/scale,)*3).outputs[0]
    def im(s,cs): x=N.n('ShaderNodeTexImage',{'projection':'BOX','projection_blend':.12},Vector=mp); x.image=bpy.data.images.load(f'{I.TX}{tex}_{s}.jpg',check_existing=True); x.image.colorspace_settings.name=cs; return x.outputs[0]
    c=N.n('ShaderNodeHueSaturation',Saturation=sat,Value=N.math('MULTIPLY',val,N.math('ADD',1-vary/2,N.math('MULTIPLY',r.outputs['Value'],vary))),Color=im('c','sRGB')).outputs[0]
    if tint: c=N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=1,i6=c,i7=hexc(tint)).outputs[2]
    q=im('r','Non-Color'); N.t.links.new(c,p.inputs['Base Color']); N.t.links.new(N.math('MULTIPLY',q,rough),p.inputs['Roughness']); N.t.links.new(N.n('ShaderNodeBump',Strength=.12,Distance=.0012,Height=q).outputs[0],p.inputs['Normal']); p.inputs['Coat Roughness'].default_value=.18; return m
def metal(name,col,rough=.3,var=.12,sc=7,stretch=(1,1,1),met=1.):
    m=mat(name,col,rough,met); N,p=nt(m); v=N.n('ShaderNodeMapping',Vector=N.n('ShaderNodeTexCoord').outputs['Object'],Scale=stretch).outputs[0]; a=N.noise(v,sc,5,.62); N.t.links.new(N.math('ADD',rough-var/2,N.math('MULTIPLY',a,var)),p.inputs['Roughness']); return m
def crystal(name,tint='#f4fbf8',ior=1.5,rough=0.,shade=None,white=False):
    """굴절하는 유리. 그림자와 확산광 광선은 그대로 지나가게 해 안에 든 것이 어두워지지 않는다"""
    m=bpy.data.materials.new(name); M[name]=m; m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); l=N.n('ShaderNodeLightPath'); k=N.math('MAXIMUM',l.outputs['Is Shadow Ray'],l.outputs['Is Diffuse Ray']); g=N.n('ShaderNodeBsdfGlass',Color=hexc(tint),IOR=ior,Roughness=rough) if not white else N.n('ShaderNodeMixShader',i0=N.n('ShaderNodeFresnel',IOR=ior).outputs[0],i1=N.n('ShaderNodeBsdfRefraction',Color=hexc(tint),IOR=ior,Roughness=rough).outputs[0],i2=N.n('ShaderNodeBsdfGlossy',Color=(1,1,1,1),Roughness=rough).outputs[0]); t=N.n('ShaderNodeBsdfTransparent',Color=hexc(shade or tint)); N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeMixShader',i0=k,i1=g.outputs[0],i2=t.outputs[0]).outputs[0]); return m
def back():
    """와인빛 탑 뒤의 빛판: 가운데 아래가 밝고 가장자리로 갈수록 사라진다"""
    m=mat('kipf_back','#0a0606',.8); N,p=nt(m); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']); x=N.math('SUBTRACT',1,N.math('POWER',N.math('ABSOLUTE',N.math('DIVIDE',q.outputs[0],.62)),2.)); z=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=q.outputs[2],**{'From Min':2.05,'From Max':.35,'To Min':.10,'To Max':1.}).outputs[0]; p.inputs['Emission Color'].default_value=hexc('#ffeee6'); N.t.links.new(N.math('MULTIPLY',N.math('MULTIPLY',N.math('MAXIMUM',x,0),z),1.1),p.inputs['Emission Strength'])
def kmats():
    wood('kipf_figh','kipf_figh',1.9,.85,1.0); wood('kipf_figv','kipf_figv',1.9,.85); wood('kipf_wah','kipf_wah',1.5,.9,.92,vary=.34); wood('kipf_wahd','kipf_wah',1.5,.9,.52,vary=.30); wood('kipf_wav','kipf_wav',1.5,.9,.92,vary=.24); wood('kipf_wad','kipf_wav',1.5,1.0,.55,vary=.1,coat=0)
    metal('kipf_met','#a3978a',.30,.05,3); metal('kipf_metl','#c9beb1',.24,.10); metal('kipf_metd','#4a423b',.38,.12); metal('kipf_pull','#c4b7a6',.42,.10,7,(1,1,1),.65); metal('kipf_coin','#d2b48a',.24,.10,30); metal('kipf_alu','#b9b2a8',.30,.12,4,(1,60,1)); mat('kipf_blk','#14110f',.6); mat('kipf_rub','#3a1218',.6); mat('kipf_dark','#1b1714',.85); mat('kipf_hole','#060504',.9)
    m=mat('kipf_floor','#7d7268',.3,coat=.0); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; q=N.n('ShaderNodeSeparateXYZ',i0=o); f=[N.math('ADD',N.math('DIVIDE',q.outputs[i],1.8),.31*i) for i in(0,1)]; j=N.math('MAXIMUM',*[N.math('GREATER_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',v),.5)),.4991) for v in f]); w=N.n('ShaderNodeTexWhiteNoise',{'noise_dimensions':'2D'},Vector=N.n('ShaderNodeCombineXYZ',i0=N.math('FLOOR',f[0]),i1=N.math('FLOOR',f[1])).outputs[0]).outputs['Value']
    a=N.noise(o,1.7,7,.66); s=N.noise(o,70,3,.7); k=N.math('ADD',N.math('ADD',N.math('MULTIPLY',a,.22),N.math('MULTIPLY',s,.55)),N.math('MULTIPLY',w,.06)); c=N.ramp(k,[(.25,'#83786b'),(.42,'#978b7d'),(.60,'#aa9e8f')]); N.t.links.new(N.mix(j,c,hexc('#5a5046')),p.inputs['Base Color']); N.t.links.new(N.math('ADD',.14,N.math('MULTIPLY',N.noise(o,3.1,5,.6),.16)),p.inputs['Roughness'])
    pbr('kipf_plas','white_plaster_02',2.4,tint='#a89b8e',bump=.25,val=1.25,sat=.2); pbr('kipf_plasd','white_plaster_02',2.4,tint='#5d5249',bump=.25,val=1.2,sat=.2); pbr('kipf_felt','velour_velvet',.7,val=.15,sat=1.0,bump=.8); M['kipf_felt'].node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value=.12; pbr('kipf_wool','wool_boucle',.5,tint='#e5dccf',bump=2,val=1.3)
    # 각설탕: 낟알마다 거칠기와 기울기가 달라 반짝인다
    m=mat('kipf_sugar','#f7f3ea',.55,spec=.6); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; v=N.n('ShaderNodeTexVoronoi',Vector=o,Scale=210.); u=N.n('ShaderNodeSeparateColor',i0=v.outputs['Color']); N.t.links.new(N.mix(N.math('MULTIPLY',u.outputs[0],.55),hexc('#fbf8f1'),hexc('#e6ded0')),p.inputs['Base Color']); N.t.links.new(N.math('ADD',.16,N.math('MULTIPLY',u.outputs[1],.6)),p.inputs['Roughness']); N.t.links.new(N.n('ShaderNodeBump',Strength=.55,Distance=.0022,Height=N.math('ADD',N.math('MULTIPLY',v.outputs['Distance'],-1.),N.math('MULTIPLY',u.outputs[2],.35))).outputs[0],p.inputs['Normal']); p.inputs['Subsurface Weight'].default_value=.22; p.inputs['Subsurface Radius'].default_value=(.02,.016,.012); p.inputs['Subsurface Scale'].default_value=1.
    mat('kipf_model','#f1ece3',.62); mat('kipf_blan','#7a2236',.85); mat('kipf_model2','#cfc6ba',.6); mat('kipf_white','#efe9df',.5)
    crystal('kipf_glass','#fafefc'); crystal('kipf_block','#f4fcf9'); crystal('kipf_wine','#9c3a66',shade='#d87a90',white=True); glass('kipf_pane','#f2f7f5',.03,.004,.01); glass('kipf_win','#eef4f4',.03,.004,.0); glass('kipf_dish','#eef6f4',.05,.01,.0)
    m=mat('kipf_opal','#f6f0e6',.16,trans=.35,coat=.3); p=nt(m)[1]; p.inputs['Subsurface Weight'].default_value=.5; p.inputs['Subsurface Radius'].default_value=(.12,.11,.10); p.inputs['Subsurface Scale'].default_value=1.; p.inputs['Emission Color'].default_value=hexc('#fff3e2'); p.inputs['Emission Strength'].default_value=.16
    m=mat('kipf_mass','#141210',.75); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; N.t.links.new(N.n('ShaderNodeBump',Strength=.9,Distance=.004,Height=N.noise(o,170,3,.8)).outputs[0],p.inputs['Normal'])
    m=mat('kipf_ruby','#8c1030',.06,trans=.7,coat=.4); nt(m)[1].inputs['Emission Color'].default_value=hexc('#a01038'); nt(m)[1].inputs['Emission Strength'].default_value=.25
    mat('kipf_led','#ffe4c4',.5,emit=6); mat('kipf_leds','#ffe6c8',.5,emit=2.6); mat('kipf_line','#ff2444',.4,emit=3.4); mat('kipf_base','#fff1de',.5,emit=1.5); back()
# ================= 빛 =================
def day(R,x,y,w,h,e,z=3.1):
    """낮에만 켜지는 보조광(창에서 들어온 하늘빛의 반사)"""
    for g,k,c in(('env_day',1,(.97,.98,1)),('env_dawn',.5,(1,.95,.9))): o=R.light(x,y,z,w,h,e*k,c); o['lg']=g
def card(R,c,t,w,h,e,col='#fff0dc'):
    """유리와 금속에만 비치는 빛판(사진 촬영의 반사판). 카메라와 벽에는 보이지 않는다"""
    k=f'kipf_card{e:g}'; mat(k,col,.5,emit=e); g=G(); g.add([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[0,1,2,3],k); o=g.out(R,'card',T4(c)@(Vector(t)-Vector(c)).to_track_quat('Z','Y').to_matrix().to_4x4(),glow=True); o.visible_camera=o.visible_diffuse=o.visible_shadow=o.visible_transmission=False; return o
def wash(R,x,y,z,w,h,e,rz=0.,tilt=0.,col=WM,up=False):
    """면광원. tilt: 수평축으로 기울기"""
    o=R.glow(x,y,z,w,h,e,col); o.matrix_world=R.F@T4((x,y,z))@R4(rz,4,'Z')@R4(tilt+(PI if up else 0),4,'X'); return o
# ================= 층의 뼈대 =================
def shellK(R):
    E=R.END; g=G(); xs=[0]+R.PX+[E]; c=G(); w=G(); d=G(); l=G(); n=G()
    g.b(0,E,.12,YW,0,.02,'kipf_floor'); c.b(0,E,.1,YW,3.58,3.62,'kipf_dark'); w.b(0,E,YW,YW+.45,0,3.6,'kipf_plas')
    for x in np.arange(1.5,E,3.): c.b(x-.05,x+.05,.1,YA,3.44,3.58,'kipf_dark')
    if R.ends[1]: w.b(E-.12,E+.12,.35,YW,0,3.6,'kipf_plasd')
    for x in R.PX:
        w.b(x-.09,x+.09,.35,DOOR[0],0,3.6,'kipf_plas'); w.b(x-.09,x+.09,DOOR[0],YW,2.72,3.6,'kipf_plas'); w.b(x-.09,x+.09,DOOR[1],YW,0,2.72,'kipf_plas')
        for y0,y1 in((DOOR[0],DOOR[0]+.05),(DOOR[1]-.05,DOOR[1])): d.b(x-.24,x+.24,y0,y1,.02,2.72,'kipf_met')
        d.b(x-.24,x+.24,DOOR[0],DOOR[1],2.67,2.72,'kipf_met')
    # 창가: 낮은 턱과 짙은 롤스크린
    w.b(0,E,.1,.44,0,.36,'kipf_plas'); w.b(0,E,.06,.48,.36,.39,'kipf_wah'); w.b(0,E,.1,.3,3.2,3.58,'kipf_dark')
    # 통로: 호두나무 판 지붕과 두 줄 빛
    for x0,x1 in zip(xs,xs[1:]):
        x0+=.26 if x0 else .1; x1-=.26
        for x in np.arange(x0,x1-.05,(x1-x0)/round((x1-x0)/.62)): q=(x1-x0)/round((x1-x0)/.62); n.b(x+.004,x+q-.004,YA+.12,YB-.12,2.93,2.96,'kipf_figh')
        for y,a in((YA,1),(YB,-1)): n.b(x0,x1,y-.012,y+.012,2.84,3.12,'kipf_met'); l.b(x0+.05,x1-.05,min(y+a*.03,y+a*.06),max(y+a*.03,y+a*.06),2.935,2.945,'kipf_led')
        n.b(x0,x1,YA,YB,3.1,3.12,'kipf_dark')
        for x in np.arange(x0+1.5,x1-.6,3.): R.light(x,13,2.92,2.4,.5,34,WM); R.glow(x,YA+.1,2.9,2.6,.05,7,WM); R.glow(x,YB-.1,2.9,2.6,.05,7,WM)
        d.b(x0,x1,YA+.13,YA+.145,.02,.0225,'kipf_metl'); d.b(x0,x1,YB-.145,YB-.13,.02,.0225,'kipf_metl')
    g.out(R,'floor'); c.out(R,'ceil'); w.out(R,'wall',bevel=.004); d.out(R,'portal',bevel=.003); n.out(R,'canopy',bevel=.002); l.out(R,'canled',glow=True)
def windows(R):
    """바깥 창: 촘촘하고 가는 회색 금속 세로 살과 맑은 유리"""
    E=R.END; w=G(); f=G(); g=G(); w.b(-.4,E+.4,-.6,.1,-.5,.30,'kipf_plasd'); w.b(-.4,E+.4,-.6,.1,3.22,4.0,'kipf_plasd'); w.b(-.4,E+.4,0,19.6,-.45,-.02,'kipf_dark'); n=round(E/1.8)
    for i in range(n+1): x=i*E/n; f.b(x-.028,x+.028,-.34,.06,.30,3.22,'kipf_metd')
    for z in(.32,.98,3.20): f.b(0,E,-.09,.03,z-.022,z+.022,'kipf_metd')
    g.add([(0,-.03,.3),(E,-.03,.3),(E,-.03,3.22),(0,-.03,3.22)],[0,1,2,3],'kipf_win'); w.out(R,'nbw'); f.out(R,'nbf',bevel=.003); g.out(R,'nbg')
def fins(R,x0,x1):
    """창 앞의 비스듬한 호두나무 세로 살: 정면에서는 닫혀 보이고 비껴 볼수록 낮빛이 틈으로 든다. 밤에는 아래에서 올라온 빛이 살을 드러낸다"""
    f=G(); fa=math.atan2(-.907,-.42)
    for x in np.linspace(x0,x1,round((x1-x0)/.2)+1): f.box((x,.80,1.74),(.27,.030,3.36),'kipf_wav',fa)
    for z0,z1 in((3.42,3.50),(.02,.06)): f.b(x0-.15,x1+.12,.62,.98,z0,z1,'kipf_metd')
    f.out(R,'fins',bevel=.004)
    for x in np.arange(x0+.55,x1,1.2): o=wash(R,x,1.16,.06,1.1,.05,9,up=True); o.matrix_world=R.F@T4((x,1.16,.06))@R4(PI-.12,4,'X')
def ledgers(R,x0,x1,seed):
    """왼쪽 벽: 장부 서가와 낮은 서랍장"""
    r=R_(seed); g=G(); k=G(); l=G(); y=YW-.02; n=round((x1-x0)/1.2); q=(x1-x0)/n
    g.b(x0,x1,y-.62,y,.06,.86,'kipf_wah'); g.b(x0,x1,y-.60,y,.02,.06,'kipf_blk'); g.b(x0-.02,x1+.02,y-.64,y,.86,.885,'kipf_metl'); g.b(x0,x1,y-.02,y,.885,3.0,'kipf_wad')
    for i in range(n):
        a=x0+i*q
        for j in range(3): g.b(a+.004,a+q-.004,y-.642,y-.62,.09+j*.255,.335+j*.255,'kipf_figh'); g.b(a+q/2-.09,a+q/2+.09,y-.655,y-.642,.27+j*.255,.282+j*.255,'kipf_metl')
        for z in(1.02,1.50,1.98,2.46,2.94): g.b(a,a+q,y-.34,y-.02,z-.012,z+.012,'kipf_wah')
        g.b(a-.01,a+.01,y-.34,y-.02,1.0,2.95,'kipf_wav')
        for z in(1.032,1.512,1.992,2.472):
            l.b(a+.03,a+q-.03,y-.05,y-.04,z+.43,z+.44,'kipf_leds')
            if r.random()<.24: k.stamp(ITEMS()[r.choice(['tree','vase','hall','flask'])],T4((a+q/2,y-.18,z))@Matrix.Scale(1.7,4)@R4(PI,4,'Z')); continue
            x=a+.03; e=a+q*r.choice([.97,.97,.7]); m=r.choice(['kipf_white','kipf_white','kipf_model2','kipf_felt','kipf_model2'])
            while x<e-.05:
                h=.33
                if r.random()<.1: m=r.choice(['kipf_white','kipf_model2','kipf_felt'])
                k.b(x,x+.042,y-.29,y-.04,z,z+h,m); k.b(x+.012,x+.03,y-.2915,y-.29,z+.22,z+.29,'kipf_metl'); x+=.0445
    k.at(); g.out(R,'led_w',bevel=.002); k.out(R,'led_b',bevel=.0015); l.out(R,'led_l',glow=True)
    for x in np.arange(x0+1.2,x1,2.6): R.spot((x,YW-2.2,3.3),(x,YW,1.5),34,80,WM); R.light(x,17,3.3,2.2,1.6,46)
# ================= 설탕빛 작은 모형 =================
_IT={}
def ITEMS():
    if _IT: return _IT
    W,W2='kipf_model','kipf_model2'
    def new(k): _IT[k]=G(); return _IT[k]
    g=new('bed'); g.b(-.17,.17,-.085,.085,.05,.062,W2); g.b(-.162,.165,-.08,.08,.062,.092,W); g.b(-.06,.166,-.084,.084,.075,.0985,'kipf_blan'); g.b(-.085,-.055,-.0845,.0845,.075,.100,W); g.b(-.155,-.095,-.055,.055,.092,.108,W); g.b(-.178,-.170,-.088,.088,.03,.15,W); g.b(.170,.178,-.088,.088,.03,.118,W)
    for x in(-.15,.15):
        for y in(-.075,.075): g.cyl((x,y,0),.006,.05,W2,8)
    for y in(-.092,.092): g.b(-.09,.05,y-.002,y+.002,.118,.122,W2); [g.b(x-.002,x+.002,y-.002,y+.002,.06,.12,W2) for x in(-.09,-.02,.05)]
    g.rod((-.15,.115,0),(-.15,.115,.185),.0028,W2,6); g.rod((-.165,.115,.183),(-.135,.115,.183),.002,W2,6); g.b(-.17,-.156,.111,.119,.145,.178,W); g.cyl((-.15,.115,0),.022,.005,W2,12)
    g=new('hall'); [g.b(-.24+i*.012,.24-i*.012,-.15+i*.014,.15,i*.009,i*.009+.009,W) for i in range(3)]; g.b(-.19,.19,-.05,.14,.027,.125,W); [g.cyl((x,-.085,.027),.0115,.098,W,14,.0095) for x in np.linspace(-.165,.165,6)]; g.b(-.2,.2,-.105,.145,.125,.142,W)
    g.add([(-.205,-.11,.142),(.205,-.11,.142),(0,-.11,.188),(-.205,.145,.142),(.205,.145,.142),(0,.145,.188)],[(0,1,4,3),(1,2,5,4),(2,0,3,5)],W); g.add([(-.205,-.11,.142),(.205,-.11,.142),(0,-.11,.188)],[0,1,2],W); g.add([(-.205,.145,.142),(.205,.145,.142),(0,.145,.188)],[2,1,0],W); [g.b(x-.012,x+.012,-.052,-.049,.04,.10,W2) for x in np.linspace(-.13,.13,5)]
    g=new('desk'); g.b(-.06,.06,-.04,.04,.083,.089,W); g.b(-.054,.054,-.034,.036,.066,.07,W2); [g.b(x-.003,x+.003,y-.003,y+.003,0,.083,W2) for x in(-.054,.054) for y in(-.034,.034)]; g.b(-.028,.028,.05,.10,.048,.053,W); g.b(-.028,.028,.098,.102,.07,.112,W); [g.b(x-.0025,x+.0025,y-.0025,y+.0025,0,.05 if y<.09 else .09,W2) for x in(-.025,.025) for y in(.053,.099)]
    g=new('ship'); n=26; u=np.linspace(0,1,n); hw=.043*np.clip(1-(np.clip((u-.45)/.55,0,1))**2.2,0,1)**.8*np.clip(.86+u*2,0,1); X=-.21+.42*u; dk=.05+.016*np.clip((u-.4)/.6,0,1)**2; P=np.stack([np.stack([X-(1-np.clip(u*9,0,1))*0,s*hw*f+0,z*dk],1) for s,f,z in((-1,1,1),(-1,.82,.35),(-1,.30,0),(1,.30,0),(1,.82,.35),(1,1,1))],1); g.grid(P,W,flip=True); D=np.stack([P[:,0],P[:,5]],1); D[...,2]-=.004; g.grid(D,W2); g.add(P[0],np.arange(6),W); g.b(-.10,.03,-.026,.026,.045,.082,W); g.b(-.075,.0,-.021,.021,.082,.104,W); g.b(-.04,-.005,-.017,.017,.104,.118,W); g.b(-.175,-.115,-.03,.03,.045,.056,W); g.rod((-.045,0,.1),(-.045,0,.185),.003,W2,8); [g.rod((-.045,-.016,z),(-.045,.016,z),.0016,W2,6) for z in(.145,.165)]; g.cyl((-.085,0,.08),.012,.03,W,16); g.ball((-.022,0,.128),.011,W,8); g.cyl((.085,0,.055),.012,.014,W,16); g.b(.03,.032,-.02,.02,.05,.07,W)
    g=new('flask'); g.lathe((0,0,0),[(1e-5,0),(.047,0),(.05,.004),(.049,.012),(.018,.088),(.0155,.10),(.0155,.128),(.019,.131),(.019,.135),(.0125,.135),(.0125,.10),(1e-5,.10)],W,28)
    g=new('rack'); g.b(-.09,.09,-.02,.02,0,.008,W); g.b(-.09,.09,-.02,.02,.07,.076,W); [g.b(x-.003,x+.003,-.02,.02,0,.076,W) for x in(-.088,.088)]; [g.cyl((x,0,.012),.0095,.115,W2,14) for x in np.linspace(-.068,.068,5)]
    g=new('mill')
    for i in range(3): x=-.12+i*.08; g.side([(x,0),(x+.08,0),(x+.08,.062),(x,.1)],-.09,.09,W); g.b(x-.001,x+.002,-.075,.075,.068,.094,W2)
    g.lathe((-.155,.05,0),[(1e-5,0),(.021,0),(.013,.15),(.015,.152),(.015,.17),(1e-5,.17)],W,20); g.lathe((-.155,-.03,0),[(1e-5,0),(.021,0),(.013,.13),(.015,.132),(.015,.15),(1e-5,.15)],W,20); g.cyl((.155,-.045,0),.026,.075,W,20); g.cyl((.155,.03,0),.026,.075,W,20)
    g=new('farm'); a=np.linspace(0,PI,17)
    for y in(-.065,.065): P=np.stack([np.stack([np.full(17,x),y+.05*np.cos(a),.004+.066*np.sin(a)],1) for x in np.linspace(-.13,.13,14)],0); g.grid(P,W); [g.tube(P[i]+(0,0,.0012),.0022,W2,6) for i in range(0,14,2)]; g.add(P[0],np.arange(17)[::-1],W); g.add(P[-1],np.arange(17),W)
    [g.ball((x,y,.01),.0135,W,6,.8) for x in np.arange(-.12,.13,.032) for y in(-.14,.0,.14)]
    g=new('van'); g.b(-.105,.105,-.042,.042,.016,.03,W2); g.b(-.105,.045,-.042,.042,.03,.098,W); g.side([(.045,.03),(.105,.03),(.105,.052),(.082,.086),(.045,.086)],-.04,.04,W); g.b(-.01,.03,-.028,.028,.098,.108,W2); [g.b(x-.02,x+.02,s*.0425-.001,s*.0425+.001,.06,.082,W2) for x in(-.07,-.02) for s in(-1,1)]
    for x in(-.068,.068):
        for s in(-1,1): g.rod((x,s*.03,.018),(x,s*.046,.018),.018,W2,18)
    g=new('span'); u=np.linspace(-1,1,33); g.b(-.19,.19,-.034,.034,.062,.070,W)
    for y in(-.034,.034):
        z=.066+.098*(1-u**2); g.tube(np.stack([u*.165,np.full(33,y),z],1),.0052,W,8); [g.rod((q*.165,y,.066),(q*.165,y,.066+.098*(1-q*q)),.0018,W2,6) for q in np.linspace(-.85,.85,11)]; g.b(-.19,.19,y-.0015,y+.0015,.07,.082,W2)
    [g.rod((q*.165,-.034,.066+.098*(1-q*q)),(q*.165,.034,.066+.098*(1-q*q)),.0022,W2,6) for q in(-.5,-.25,0,.25,.5)]; [g.b(x-.012,x+.012,-.036,.036,0,.062,W) for x in(-.165,.165)]
    g=new('tree'); r=R_(4); g.tube([(0,0,0),(.002,0,.05),(0,.001,.09)],[.007,.005,.004],W2,8)
    for x,y,z,s in((0,0,.115,.043),(.026,.010,.095,.030),(-.024,-.012,.098,.031),(.004,-.024,.10,.028),(-.004,.024,.128,.028)):
        k=14; th=np.linspace(0,PI,k+1); ph=np.arange(2*k)*TAU/(2*k); P=np.stack([np.sin(th)[None]*np.cos(ph)[:,None],np.sin(th)[None]*np.sin(ph)[:,None],np.broadcast_to(-np.cos(th),(2*k,k+1))],-1); q=np.array([[1+.22*mnoise.noise(Vector(v*3.1+x*90)) for v in row] for row in P]); g.grid(P*q[...,None]*s+np.array((x,y,z)),W,wu=True)
    g=new('vase'); u=np.linspace(0,1,22); g.lathe((0,0,0),[(1e-5,0),(.024,0),(.024,.006)]+[(.026+.030*math.sin(PI*q)**.75,.008+.098*q) for q in u]+[(.024,.112),(.026,.120),(.020,.120),(1e-5,.10)],W,36)
    g=new('globe'); g.ball((0,0,.075),.036,W,16); g.cyl((0,0,0),.022,.006,W,24); g.rod((0,0,.005),(0,0,.04),.0035,W2,8); a=np.linspace(-1.35,1.35,24); g.tube(np.stack([.044*np.cos(a),0*a,.075+.044*np.sin(a)],1),.0022,W2,6)
    return _IT
# ================= 1. 세제연구센터: 음료병과 각설탕 =================
A0=math.radians(-42.); CC=(1.8-math.cos(A0),12.9-math.sin(A0)); RB,RW=7.55,9.5; ZP=.34; H_=.17; ZF=ZP+.012; DT=math.radians(5.62); TH0=math.radians(-46.6)
KIND=('cola','wide','tall','wide','stub','wide','cola'); CUBE=(9,7,10,7,4,7,9); CUT=(1,3,5); LINE=ZF+7.42*H_
angle=lambda i:TH0+(3-i)*DT
def polar(r,a,z=0.):
    """병 자리의 좌표: x=오른쪽, y=뒤, z=위"""
    c,s=math.cos(a),math.sin(a); return Matrix(((s,c,0,CC[0]+r*c),(-c,s,0,CC[1]+r*s),(0,0,1,z),(0,0,0,1)))
def profile(kind):
    """병의 바깥 윤곽(반지름, 높이)과 전체 높이"""
    Hh,cz,cr={'cola':(2.16,(0,.28,.62,.98,1.36,1.60,1.80,1.96,2.16),(.268,.275,.252,.276,.268,.208,.140,.108,.100)),'tall':(2.30,(0,1.52,1.74,1.92,2.06,2.30),(.262,.262,.212,.142,.108,.099)),'wide':(2.10,(0,1.28,1.48,1.62,1.76,2.10),(.276,.276,.238,.186,.164,.161)),'stub':(1.70,(0,.86,1.08,1.24,1.38,1.70),(.276,.276,.226,.146,.108,.099))}[kind]
    z=np.linspace(0,Hh,130); r=np.interp(z,cz,cr); k=np.exp(-(np.arange(-20,21)*(z[1]-z[0])/.045)**2); k/=k.sum(); r=np.convolve(np.pad(r,20,mode='edge'),k,'valid'); return z,r,Hh
def bottle(kind,hole=None):
    """두께 있는 유리병(닫힌 면). hole: 바닥 구멍(설탕 승강구)의 반지름"""
    z,r,Hh=profile(kind); t=.013; e=.035; lip=.012 if kind!='wide' else .014; bead=lambda q:lip*math.exp(-((q-(Hh-.035))/.020)**4)+(.007*math.exp(-((q-(Hh-.12))/.016)**4) if kind!='wide' else 0)
    a=np.linspace(0,PI/2,8); P=[(hole or 1e-5,0.)]+[(r[0]-e+e*math.sin(q),e-e*math.cos(q)) for q in a]+[(b+bead(q),q) for q,b in zip(z,r) if q>e]
    rl=P[-1][0]; ri=r[-1]-t; P+=[((rl+ri)/2+(rl-ri)/2*math.cos(q),Hh+.008*math.sin(q)) for q in np.linspace(.3,PI-.3,7)]
    P+=[(b-t,q) for q,b in zip(z[::-1],r[::-1]) if q>.075]+[(r[0]-t-.03+.03*math.cos(q),.075-.03*math.sin(q)) for q in np.linspace(.2,PI/2,6)]+[(hole or 1e-5,.012 if hole else .045)]
    if hole: P=P[:-1]+[(hole+.004,.045),(hole,.041),(hole,.004)]
    g=G(); g.lathe((0,0,0),P,'kipf_glass',112); return g,Hh
def cube(seed,s=H_,n=27):
    """각설탕: 모서리가 조금 부스러진 네모"""
    h=s/2*.985; r=.011; g=np.linspace(-1,1,n); g=np.sign(g)*(1-(1-np.abs(g))**1.0)*h; U,V=np.meshgrid(g,g,indexing='ij'); P=[]; F=[]; k=0
    for ax in range(3):
        for sg in(-1,1): Q=np.zeros((n,n,3)); Q[...,ax]=sg*h; Q[...,(ax+1)%3]=U; Q[...,(ax+2)%3]=V; i,j=np.meshgrid(np.arange(n-1),np.arange(n-1),indexing='ij'); q=k+(i*n+j).ravel(); f=np.stack([q,q+n,q+n+1,q+1],1); F.append(f if sg>0 else f[:,::-1]); P.append(Q.reshape(-1,3)); k+=n*n
    P=np.concatenate(P); F=np.concatenate(F); _,ix,inv=np.unique(np.round(P,6),axis=0,return_index=True,return_inverse=True); P=P[ix]; F=inv.reshape(-1)[F]; q=np.clip(P,-(h-r),h-r); d=P-q; L=np.linalg.norm(d,axis=1,keepdims=True); d=d/np.maximum(L,1e-9); e=np.sort(h-np.abs(P),1)[:,1]; o=Vector((seed*7.3,seed*3.1,0)); N1=np.array([mnoise.noise(Vector(p)*46+o) for p in P]); N2=np.array([mnoise.noise(Vector(p)*170+o) for p in P])
    P=q+d*(r+(N2*.0010-np.exp(-e/.007)*np.clip(N1+.12,0,1)*.0085)[:,None]); m=G(); m.add(P,F,'kipf_sugar'); return m.mesh(f'cube{seed}',True,180)
def tongs():
    """각설탕 집게: 머리와 휜 두 팔. 원점은 물건의 가운데"""
    h=G(); h.cyl((0,0,.315),.013,.05,'kipf_metl',20); h.b(-.026,.026,-.020,.020,.288,.316,'kipf_met'); h.rod((0,-.026,.302),(0,.026,.302),.009,'kipf_metl',16); arms=[]
    for s in(-1,1):
        P=np.array([(.004,.302),(.030,.296),(.066,.262),(.092,.205),(.100,.140),(.097,.080),(.0925,.035),(.0915,-.030)]); q=np.linspace(0,1,40); k=np.linspace(0,1,len(P)); X=np.interp(q,k,P[:,0]); Z=np.interp(q,k,P[:,1]); w=np.ones(9)/9; X=np.r_[X[:4],np.convolve(X,w,'valid'),X[-4:]]; Z=np.r_[Z[:4],np.convolve(Z,w,'valid'),Z[-4:]]; t=.0036; g=G(); yw=.019
        O=np.stack([np.stack([s*(X+a*t),np.full(40,b*yw),Z],1) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],1); g.grid(O,'kipf_metl',wv=True,flip=s<0); g.add(O[0],[0,1,2,3],'kipf_metl'); g.add(O[-1],[3,2,1,0],'kipf_metl'); g.box((s*.0885,0,-.004),(.005,.050,.056),'kipf_rub'); arms.append((s,g))
    return h,arms
def dline(t):
    """기준선이 내려온 정도(m)"""
    return I.keys(t,[(0,0.),(.5,0.),(2.0,-H_),(9.9,-H_),(11.5,0.)],ACT[0])
UP=3.115; PARK=2.72
def grip(i,t):
    """i 번째 집게: (물건 가운데 높이, 벌림 0..1)"""
    a=2.0+1.5*i; C=ZF+6.5*H_; Z=I.keys(t,[(0,PARK),(a,PARK),(a+1.35,C),(a+1.75,C),(a+3.3,UP),(10.3,UP),(11.5,PARK)],ACT[0]); return Z,I.keys(t,[(0,1.),(a+1.38,1.),(a+1.70,0.),(9.6,0.),(10.0,1.)],ACT[0])
def room1(R):
    r=R_(11); wal=G(); fr=G(); met=G(); led=G(); L0=T4((CC[0],CC[1],0))@R4(A0,4,'Z'); O=(0,0)          # 호 모양 가구는 가운데 방향이 x 인 틀에서 만든다
    ang=lambda d:math.radians(d)-A0
    # ---- 받침: 낮고 긴 호. 윗판은 따뜻한 회색 금속, 앞은 세로 결 호두나무
    a0,a1=ang(-69.),ang(-24.6); base=G(); arcbox(base,O,6.92,8.12,a0,a1,.10,ZP-.03,'kipf_wav'); arcbox(base,O,6.88,8.14,a0-.003,a1+.003,ZP-.03,ZP,'kipf_met'); arcbox(base,O,7.00,8.04,a0+.01,a1-.01,.02,.10,'kipf_blk'); base.out(R,'plinth',L0,bevel=.004); arcbox(led,O,6.97,6.995,a0+.012,a1-.012,.035,.055,'kipf_led')
    # ---- 병과 각설탕
    cubes=[cube(k) for k in range(4)]; shapes={}; yaw=[math.radians(q) for q in(9,-12,6,-15,11,-8,0,13,-10,7,-14)]; rg=0; T=ACT[0]
    for i in range(7):
        a=angle(i); k=KIND[i]; cut=i in CUT; key=(k,cut)
        if key not in shapes: g,Hh=bottle(k,.126 if cut else None); shapes[key]=(g.mesh(f'bot_{k}{int(cut)}',True,60,True),Hh)
        me,Hh=shapes[key]; B=polar(RB,a,ZP+.004); put(R,me,'bottle',B)
        # 병 아래에서 올라오는 빛과 금속 테
        d=G(); d.lathe((0,0,ZP+.001),[(.135,0),(.262,0)],'kipf_base',64); d.out(R,'disc',polar(RB,a),glow=True); q=G(); q.lathe((0,0,ZP),[(.292,0),(.292,.008),(.306,.008),(.306,0)],'kipf_metl',72); q.lathe((0,0,ZP),[(1e-5,.0015),(.128,.0015)],'kipf_hole' if cut else 'kipf_base',40); q.out(R,'ring',polar(RB,a))
        if k!='wide':                                    # 왕관 병뚜껑
            c=G(); c.lathe((0,0,Hh-.028),[(.122,0),(.126,.004),(.121,.030),(.108,.044),(.09,.049),(1e-5,.050)],'kipf_met',168,rf=lambda q:1+.022*np.cos(21*q)); c.lathe((0,0,Hh-.028),[(1e-5,.0505),(.088,.0505)],'kipf_met',48); c.out(R,'cap',B)
        zf=ZF if cut else ZP+.05
        for j in range(CUBE[i]):
            ya=yaw[(j+i*3)%11]*1.0 if not(cut) else yaw[j]; L=polar(RB,a,zf+(j+.5)*H_)@T4((0,0,0) if cut else (.006*math.sin(j*2.7+i),.006*math.cos(j*3.9+i),0))@R4(ya+(0 if cut else .05*i),4,'Z')
            if not cut: put(R,cubes[(i+j)%4],'cube',L); continue
            o=put(R,cubes[0],f'cube_s{i}{j}')           # 쉬는 동안의 각설탕(맨 위 것은 집게가 들고 나간다)
            if j<6: move(o,R,lambda t,L=L:L if I.lt(t,T)<9.9 else OFF)
            else:
                def top(t,L=L,n=CUT.index(i),z0=zf+6.5*H_):
                    x=I.lt(t,T); z,_=grip(n,t); return L if x<2.0+1.5*n+1.72 else T4((0,0,z-z0))@L if x<9.5 else OFF
                move(o,R,top)
        if cut:
            for j in range(-1,6):                        # 새 묶음: 받침 속 승강기가 한 칸 밀어 올린다
                o=put(R,cubes[0],f'cube_a{i}{j}')
                def rise(t,j=j,a=a,zf=zf):
                    x=I.lt(t,T); u=I.smooth((x-9.95)/1.5); y0=yaw[j] if j>=0 else yaw[-1]; return polar(RB,a,zf+(j+.5+u)*H_)@R4(y0*(1-u)+yaw[j+1]*u,4,'Z') if x>=9.9 else OFF
                move(o,R,rise)
        # 동전: 기준선을 넘은 병 앞에만 쌓인다
        q=G(); q.lathe((0,0,ZP),[(1e-5,.002),(.136,.002),(.140,.012),(.146,.012),(.148,0)],'kipf_metl',64)
        for c in range(5*max(0,CUBE[i]-7)): x,y=r.uniform(-.004,.004),r.uniform(-.004,.004); q.lathe((x,y,ZP+.004+c*.0275),[(1e-5,.003),(.104,.003),(.109,.001),(.118,.001),(.121,.004),(.121,.022),(.118,.026),(.109,.026),(.104,.024),(1e-5,.024)],'kipf_coin',120,rf=lambda q:1+.004*np.cos(60*q))
        q.out(R,'coins',polar(7.048,a+.010))
    # ---- 기준선: 양 끝 기둥을 타고 오르내리는 가는 빛줄
    b0,b1=ang(-67.6),ang(-26.0); RL=7.225; ln=G(); ln.tube(arc(O,RL,b0,b1,120,0),.0055,'kipf_line',10); o=ln.out(R,'line',glow=True); B=T4((0,0,LINE))@L0; move(o,R,lambda t:T4((0,0,dline(t)))@B); sl=G()
    for b in(b0,b1):
        x,y=RL*math.cos(b),RL*math.sin(b); met.at(L0); met.box((x,y,(ZP+3.0)/2),(.022,.030,3.0-ZP),'kipf_metl',b); sl.box((x,y,0),(.040,.052,.060),'kipf_metd',b)
        for j in range(4,12): met.box((x-.012*math.cos(b),y-.012*math.sin(b),ZF+j*H_+.42*H_),(.004,.030,.003),'kipf_blk',b)
    o=sl.out(R,'slider',bevel=.003); move(o,R,lambda t:T4((0,0,dline(t)))@B)
    # ---- 천장 보: 병 위로 휜 금속 상자. 구멍에서 집게가 내려온다
    bm=G(); arcbox(bm,O,7.25,7.86,ang(-69.4),ang(-24.2),3.00,3.44,'kipf_metd'); bm.out(R,'beam',L0,bevel=.006); met.at(L0)
    for b in np.linspace(ang(-66),ang(-27),5): [met.rod((q*math.cos(b),q*math.sin(b),3.44),(q*math.cos(b),q*math.sin(b),3.58),.012,'kipf_metd') for q in(7.4,7.7)]
    arcbox(led,O,7.262,7.274,ang(-69.),ang(-24.6),2.992,2.999,'kipf_led')
    for i in range(7):
        a=angle(i); q=G(); q.lathe((0,0,2.996),[(.150,.006),(.150,-.010),(.166,-.010),(.166,.006)],'kipf_metl',56); q.lathe((0,0,2.995),[(1e-5,0),(.150,0)],'kipf_hole' if i in CUT else 'kipf_leds',40); q.out(R,'port',polar(RB,a),glow=i not in CUT)
        p=polar(RB,a); R.spot(p@Vector((0,-.02,2.97)),p@Vector((0,0,0)),46 if i not in CUT else 30,30,WM)
    h,arms=tongs(); hm=h.mesh('tong_h',True,30); am=[(s,g.mesh(f'tong{s}',True,30)) for s,g in arms]; cb=G(); cb.cyl((0,0,0),.0042,1.,'kipf_metl',10); cb=cb.mesh('cable')
    for n,i in enumerate(CUT):
        a=angle(i); W=lambda t,n=n,a=a:polar(RB,a,grip(n,t)[0]); move(put(R,hm,f'tong{n}',bevel=.002),R,W); o=put(R,cb,f'cable{n}')
        move(o,R,lambda t,n=n,a=a:polar(RB,a,grip(n,t)[0]+.36)@Matrix.Diagonal((1,1,max(3.03-grip(n,t)[0]-.36,.001),1)))
        for s,me in am: move(put(R,me,f'tongarm{n}{s}'),R,lambda t,n=n,a=a,s=s:polar(RB,a,grip(n,t)[0])@T4((0,0,.302))@R4(-s*.085*grip(n,t)[1],4,'Y')@T4((0,0,-.302)))
    # ---- 품목 분류장: 닫힌 칸들과 불 켜진 네 칸
    nb0,nb1=-25.6,-14.6; wal.at(L0); fr.at(L0); led.at(L0)
    def seg(g,r0,r1,d0,d1,z0,z1,m,n=8): f=g.fr; g.at(L0); arcbox(g,O,r0,r1,ang(d0),ang(d1),z0,z1,m,n); g.at(f)
    seg(fr,RW+.02,RW+.62,-71,-14.2,.02,3.36,'kipf_wad',60); seg(fr,RW-.004,RW+.02,-71,-14.2,.02,.10,'kipf_blk',60); seg(fr,RW-.02,RW+.03,-71,-14.2,3.14,3.22,'kipf_met',60); nc=19; q=(71.0+nb0)/nc; rows=9; hz=3.02/rows
    for i in range(nc):
        d=-71+(i+.5)*q; b=ang(d); w=2*RW*math.tan(math.radians(q)/2)-.007
        for j in range(rows): z=.11+(j+.5)*hz; wal.box((RW*math.cos(b),RW*math.sin(b),z),(.030,w,hz-.007),'kipf_wahd',b); met.box(((RW-.022)*math.cos(b),(RW-.022)*math.sin(b),z+.10),(.014,.066,.014),'kipf_pull',b)
    nz=((.50,1.06),(1.12,1.68),(1.74,2.30),(2.36,2.92)); seg(wal,RW-.012,RW+.02,nb0,nb1,.11,.44,'kipf_wah'); seg(wal,RW-.012,RW+.02,nb0,nb1,2.98,3.13,'kipf_wah')
    for d in(nb0,nb1): seg(wal,RW-.03,RW+.02,d-.17,d+.17,.11,3.13,'kipf_wav',2)
    for z in(.47,1.09,1.71,2.33,2.95): seg(wal,RW-.03,RW+.02,nb0,nb1,z-.03,z+.03,'kipf_wah')
    fr2=[(z0,z1) for z0,z1 in nz]
    for z0,z1 in fr2: seg(fr,RW-.42,RW-.415,nb0,nb1,z0,z0+.001,'kipf_blk') if 0 else None
    # 칸 안쪽(깊이 45 cm): 앞판 앞으로 나온 상자로 만든다
    for z0,z1 in nz: seg(fr,RW+.012,RW+.021,nb0+.17,nb1-.17,z0,z1,'kipf_plas'); seg(led,RW-.026,RW-.014,nb0+.4,nb1-.4,z1-.016,z1-.006,'kipf_led')
    battery(R,L0,ang((nb0+nb1)/2),nz)
    wal.at(); wal.out(R,'cab',bevel=.003); fr.at(); fr.out(R,'cabin'); met.at(); met.out(R,'r1m',bevel=.0015); led.at(); led.out(R,'r1l',glow=True)
    # ---- 빛: 앞쪽 레일 조명, 분류장 아래에서 올라오는 빛, 유리에 비치는 빛판
    P=lambda r_,d,z:tuple(L0@Vector((r_*math.cos(ang(d)),r_*math.sin(ang(d)),z)))
    for d in(-62,-53,-44,-35,-27): R.spot(P(4.6,d+3,3.45),P(RB,d,.95),170,26,(1,.95,.9))
    for d in(-63,-52,-41,-30): o=wash(R,*P(8.75,d,.12),1.5,.12,26,up=True); o.matrix_world=R.F@T4(P(8.75,d,.12))@R4(math.radians(d)+PI/2,4,'Z')@R4(PI-.30,4,'X')
    card(R,P(5.9,-84,1.75),P(RB,-50,1.35),.20,2.5,9.); card(R,P(6.1,-11,1.75),P(RB,-40,1.35),.16,2.5,9.)
    for x,y in((5,8),(9,6)): R.light(x,y,3.4,3.,3.,60,WM)
    day(R,4.5,9.5,5,4,170); ledgers(R,1.0,17.0,3)
    # 뒤쪽 자료 탁자(지나갈 때 보인다)
    t=G(); t.b(12.4,15.6,6.6,7.8,.72,.75,'kipf_figh'); [t.b(x-.03,x+.03,y-.03,y+.03,.02,.72,'kipf_metd') for x in(12.6,15.4) for y in(6.8,7.6)]; t.out(R,'tbl',bevel=.003); [ochair(R,x,y,a) for x in(13.2,14.8) for y,a in((6.2,0),(8.2,PI))]; R.glow(14,7.2,3.3,2.6,.3,60,WM)
def battery(R,L0,b,nz):
    """폐배터리의 네 단계: 팩 → 뜯어낸 셀 → 검은 가루 → 결정. 위 칸부터 차례로"""
    g=G(); cr=G(); base=lambda z:L0@R4(b,4,'Z')@T4((RW-.21,0,z))@R4(-PI/2,4,'Z')           # x=오른쪽, y=뒤
    sh=G()
    for z0,z1 in nz: sh.at(base(z0)); sh.b(-.86,.86,-.20,.20,-.045,-.004,'kipf_wah'); sh.b(-.86,.86,-.205,-.195,-.045,-.002,'kipf_metl')
    sh.out(R,'bshelf',bevel=.002)
    g.at(base(nz[3][0])); g.b(-.62,.62,-.17,.17,0,.05,'kipf_metd'); g.b(-.66,.66,-.185,.185,.05,.062,'kipf_alu')
    for i in range(6): x=-.5+i*.2; g.b(x-.092,x+.092,-.155,.155,.062,.15,'kipf_alu'); [g.b(x-.08,x+.08,y-.004,y+.004,.15,.156,'kipf_metd') for y in np.linspace(-.12,.12,7)]
    g.b(-.61,.61,-.012,.012,.156,.172,'kipf_felt'); g.b(.61,.69,-.06,.06,.07,.14,'kipf_felt'); [g.rod((.69,y,.105),(.72,y,.105),.02,'kipf_metl',16) for y in(-.03,.03)]
    g.at(base(nz[2][0]))
    for i in range(9): x=-.66+i*.165; h=.26; g.box((x,.0,h/2),(.042,.24,h),'kipf_alu',.10*math.sin(i*2.1)); [g.cyl((x,y,h),.014,.014,'kipf_metl',14) for y in(-.07,.07)]; g.box((x,0,h*.45),(.0435,.242,.09),'kipf_felt' if i%3==1 else 'kipf_white',.10*math.sin(i*2.1))
    for i in range(3):                                   # 검은 가루 더미
        x=-.5+i*.5; g.at(base(nz[1][0])@T4((x,0,0))); g.lathe((0,0,0),[(1e-5,.004),(.165,.004),(.185,.03),(.19,.03),(.17,0),(1e-5,0)],'kipf_model',56); n=40; rr=np.linspace(0,1,18); a=np.arange(n)*TAU/n; Z=np.array([[max(0,(.215-.03*i)*(1-q**1.1)*(1+.25*mnoise.noise(Vector((3*q*math.cos(k),3*q*math.sin(k),i*5.)))))+.004*mnoise.noise(Vector((q*math.cos(k)*22,q*math.sin(k)*22,i))) for q in rr] for k in a]); g.grid(np.stack([np.cos(a)[:,None]*rr[None]*.16,np.sin(a)[:,None]*rr[None]*.16,Z+.006],-1),'kipf_mass',wu=True)
    r=R_(5)
    for i in range(3):                                   # 결정 무더기
        x=-.5+i*.5; g.at(base(nz[0][0])@T4((x,0,0))); g.lathe((0,0,0),[(1e-5,.004),(.165,.004),(.185,.03),(.19,.03),(.17,0),(1e-5,0)],'kipf_metl',56)
        for j in range(17):
            q=r.random()**.6*.10; a=r.random()*TAU; h=r.uniform(.09,.26)*(1.25-q*6); w=r.uniform(.014,.030); L=base(nz[0][0])@T4((x+q*math.cos(a),q*math.sin(a),.0))@R4(q*5.5,4,Vector((-math.sin(a),math.cos(a),0)))@R4(r.random()*3,4,'Z'); cr.at(L); cr.lathe((0,0,0),[(1e-5,0),(w,0),(w,h*.8),(1e-5,h)],'kipf_ruby' if i!=2 else 'kipf_white',6)
    g.at(); cr.at(); g.out(R,'batt',bevel=.002); cr.out(R,'cryst',sharp=5); P=base(1.6)
    for z in(3.3,): R.spot(P@Vector((0,-1.5,1.85)),P@Vector((0,.2,-.1)),60,60,WM)
# ================= 2. 재정지출분석센터: 예산 비율대로 나오는 서랍 =================
BUDGET=(('bed',269.1),('hall',121.4),('desk',99.9),('ship',65.9),('flask',35.5),('mill',31.8),('farm',28.0),('span',27.7),('van',27.3),('tree',13.9),('vase',9.6),('globe',7.0))   # 보건·복지·고용, 일반·지방행정, 교육, 국방, R&D, 산업·중소기업·에너지, 농림·수산·식품, SOC, 공공질서·안전, 환경, 문화·체육·관광, 외교·통일(조원)
SC=.0156; XF=27.6; YC,DW=7.05,2.5; RH=.262; Z0=.10; SEG=.7; LEN=[v*SC for _,v in BUDGET]
def reachX(t): return I.keys(t,[(0,LEN[0]),(.6,LEN[0]),(4.0,0.),(4.8,0.),(9.1,LEN[0])],ACT[1])
def pull(k,t):
    """서랍 k 가 나온 길이: 열두 개가 한 면으로 함께 나오다가 저마다의 길이에서 멈춘다"""
    X=reachX(t); L=LEN[k]
    if k==0: return X
    s=min(.05,L*.22); f=lambda q:L-s*math.log1p(math.exp(min((L-q)/s,60.))); return max(0.,(f(X)-f(0))/(f(LEN[0])-f(0))*L)
FILL={'bed':(.43,.285,0),'hall':(.40,.62,PI/2),'desk':(.225,.185,PI/2),'ship':(.50,.235,0),'flask':(.135,.15,0),'mill':(.36,.33,0),'farm':(.31,.36,0),'span':(.50,.26,0),'van':(.27,.19,0),'tree':(.125,.15,0),'vase':(.13,.19,0),'globe':(.12,.16,0)}
def room2(R):
    w=G(); m=G(); l=G(); y0,y1=YC-DW/2,YC+DW/2; ZT=Z0+12*RH; ya,yb=.46,10.55
    # ---- 벽 전체: 닫힌 작은 서랍들
    for a,b in((ya,y0),(y1,yb)):
        n=round((b-a)/.42); q=(b-a)/n
        for i in range(n):
            for k in range(12): z=Z0+k*RH; w.b(XF,XF+.028,a+i*q+.0035,a+(i+1)*q-.0035,z+.0035,z+RH-.0035,'kipf_wah'); m.b(XF-.018,XF,a+(i+.5)*q-.036,a+(i+.5)*q+.036,z+RH-.052,z+RH-.044,'kipf_pull'); m.b(XF-.018,XF-.013,a+(i+.5)*q-.036,a+(i+.5)*q+.036,z+RH-.070,z+RH-.044,'kipf_pull')
    d=G(); d.b(XF+.03,XF+.05,ya,y0,0,ZT+.05,'kipf_dark'); d.b(XF+.03,XF+.05,y1,yb,0,ZT+.05,'kipf_dark'); d.b(XF+4.3,XF+4.35,ya,yb,0,ZT,'kipf_hole'); d.b(XF+.03,XF+4.3,y0-.02,y0-.005,0,ZT,'kipf_dark'); d.b(XF+.03,XF+4.3,y1+.005,y1+.02,0,ZT,'kipf_dark'); [d.b(XF+.002,XF+4.3,y0-.01,y1+.01,Z0+k*RH-.004,Z0+k*RH+.004,'kipf_wad') for k in range(13)]
    w.b(XF-.03,R.PX[1]-.09,yb,yb+.05,.02,3.34,'kipf_figv'); w.b(XF-.03,XF+.02,ya-.05,yb+.05,ZT+.002,ZT+.075,'kipf_figh'); m.b(XF-.012,XF+.02,ya,yb,.02,Z0-.004,'kipf_metd'); w.b(XF-.03,XF+.03,ya-.05,ya,.02,ZT,'kipf_figv'); d.b(XF-.02,R.PX[1]-.1,ya,yb,ZT+.08,3.4,'kipf_dark')
    for y in(y0-.012,y1+.012): m.b(XF-.02,XF+.01,y-.009,y+.009,Z0,ZT,'kipf_metl')
    # ---- 열두 서랍
    IT=ITEMS(); r=R_(2)
    for k,(nm,v) in enumerate(BUDGET):
        L=LEN[k]; g=G(); e=G(); zb=.004; h=RH-.008; X1=L+.16; yy=DW/2-.006; B=T4((XF-.001,YC,Z0+k*RH)); fn=lambda t,k=k,B=B:B@T4((-pull(k,t),0,0))
        g.b(0,.030,-yy,yy,zb,zb+h,'kipf_figh'); g.b(-.020,.004,-yy+.02,yy-.02,zb+h-.012,zb+h-.004,'kipf_metl'); g.b(-.020,-.015,-yy+.02,yy-.02,zb+h-.030,zb+h-.004,'kipf_metl'); e.b(.032,.040,-yy+.05,yy-.05,zb+h-.034,zb+h-.022,'kipf_leds')
        if k==0: [g.b(.05,.10,y-.02,y+.02,-Z0+.023,zb,'kipf_metd') for y in(-yy+.32,yy-.32)]
        move(g.out(R,f'dr{k}',bevel=.0025),R,fn); move(e.out(R,f'dr{k}l',glow=True),R,fn)
        px,py,rot=FILL[nm]; nx=max(1,int((L-.06)/px)); ny=int((2*yy-.10)/py); x0=.045+(L-.05-(nx-1)*px)/2; ns=math.ceil((X1-.03)/SEG)
        for i in range(ns):
            a,b=.03+i*SEG,min(X1,.03+(i+1)*SEG); g=G(); e=G(); g.b(a,b,-yy+.012,yy-.012,zb+.010,zb+.026,'kipf_wad'); g.b(a,b,-yy+.03,yy-.03,zb+.026,zb+.029,'kipf_felt')
            for o in(-1,1): g.b(a,b,o*(yy-.02)-.012,o*(yy-.02)+.012,zb+.008,zb+.046,'kipf_met'); g.b(a,b,o*(yy-.02)-.008,o*(yy-.02)+.008,zb+.215,zb+.227,'kipf_metl'); g.b(a,b,o*(yy-.02)-.003,o*(yy-.02)+.003,zb+.044,zb+.216,'kipf_pane'); e.b(a,min(b,X1-.02),o*(yy-.034)-.003,o*(yy-.034)+.003,zb+.206,zb+.214,'kipf_leds')
            for u in range(nx):
                if a<=x0+u*px<b:
                    for j in range(ny): g.stamp(IT[nm],T4((x0+u*px,(j-(ny-1)/2)*py,zb+.029))@R4(rot+(r.uniform(-.25,.25) if nm in('ship','van') else r.random()*6 if nm=='tree' else 0),4,'Z'))
            f=lambda t,k=k,B=B,a=a:B@T4((-pull(k,t),0,0)) if a-pull(k,t)<.25 else OFF
            move(g.out(R,f'dr{k}s{i}'),R,f); move(e.out(R,f'dr{k}e{i}',glow=True),R,f)
    # ---- 바닥 레일, 천장의 긴 빛홈
    for y in(y0+.32,y1-.32): m.b(XF-LEN[0]+.04,XF,y-.02,y+.02,.02,.023,'kipf_metl')
    yr=y1+.34; m.b(XF-4.72,XF,yr-.005,yr+.005,.02,.0225,'kipf_metl')
    for i in range(1,31): x=XF-i*10*SC; q=.05 if i%5 else .11 if i%10 else 0; m.b(x-.0035,x+.0035,yr,yr+q,.02,.0225,'kipf_metl') if q else m.b(x-.005,x+.005,yr,YA+.12,.02,.0225,'kipf_metl')
    XL=XF-1.15; c=G(); c.b(XL-.10,XL+.10,ya+.2,yb-.1,3.40,3.50,'kipf_met'); c.out(R,'trough',bevel=.004); l.b(XL-.07,XL+.07,ya+.3,yb-.2,3.394,3.40,'kipf_led'); [m.rod((XL,y,3.5),(XL,y,3.58),.01,'kipf_metd') for y in np.arange(1.2,yb,2.2)]
    for y in np.arange(1.4,yb,1.55): wash(R,XL,y,3.38,.12,1.4,15); R.spot((XL-.4,y,3.38),(XF,y,.9),22,64,WM)
    for x,y,z,e,p in((23.2,10.9,3.4,130,(24.4,7.6,.5)),(25.6,11.0,3.4,120,(26.6,8.2,1.7)),(22.0,5.0,3.4,70,(24.4,7.0,.4)),(21.4,9.2,3.4,60,(25.8,7.2,1.1))): R.spot((x,y,z),p,e,46,(1,.95,.9))
    w.out(R,'r2w',bevel=.0025); m.out(R,'r2m',bevel=.001); d.out(R,'r2d'); l.out(R,'r2l',glow=True)
    # ---- 창가: 비스듬한 호두나무 세로 살. 서랍벽 쪽은 닫혀 보이고 멀어질수록 낮빛이 틈으로 든다
    fins(R,18.45,XF-.12)
    # ---- 독일, 영국, 프랑스의 서랍장: 수치를 넣지 않으므로 모두 닫아 둔다. 서랍 짜임은 본 서랍장과 같다
    for i in range(3):
        c=G(); e=G(); x=25.05-i*1.32; w2=.46; zt=Z0+9*RH; c.b(x-w2,x+w2,1.45,2.02,Z0,zt,'kipf_wad'); c.b(x-w2-.012,x+w2+.012,1.44,2.05,zt,zt+.022,'kipf_metl'); c.b(x-w2+.05,x+w2-.05,1.5,1.97,.02,Z0,'kipf_blk'); e.b(x-w2+.03,x+w2-.03,1.985,2.0,.035,.055,'kipf_led')
        for s_ in(-1,1): c.b(x+s_*(w2+.006)-.006,x+s_*(w2+.006)+.006,1.45,2.045,Z0,zt,'kipf_wav')
        for k in range(9): c.b(x-w2+.004,x+w2-.004,2.02,2.045,Z0+k*RH+.006,Z0+(k+1)*RH-.006,'kipf_figh'); c.b(x-w2+.02,x+w2-.02,2.045,2.060,Z0+(k+1)*RH-.016,Z0+(k+1)*RH-.008,'kipf_metl')
        c.out(R,'chest',bevel=.0025); e.out(R,'chestl',glow=True); R.spot((x-.3,4.6,3.4),(x,2.0,1.35),70,40,WM)
    card(R,(21.0,9.5,2.2),(25.,6.5,1.2),.4,2.4,4.)
    for x,y in((21,7),(24,3)): R.light(x,y,3.4,3.,3.,55,WM)
    day(R,22.5,8,6,5,320); ledgers(R,19.0,35.0,8)
# ================= 3. 국가회계재정통계센터: 높이가 같은 두 유리 탑 =================
A2=math.radians(-47.4); S3=(38.0+6.75*math.cos(A2),12.7+6.75*math.sin(A2)); GAP=1.02; BW=1.12; ZB=.26; HT=2.20; HN=.22; HOV=.40; TY=math.radians(27.); TRY=.008
def stage(x,y,z=0.): return T4((S3[0],S3[1],0))@R4(A2-PI/2,4,'Z')@T4((x,y,z))                # x=오른쪽, y=뒤(카메라에서 멀어지는 쪽)
DEBT=2772.0/3593.4                                       # 부채 / 자산. 나머지가 순자산
def drop(t): return I.keys(t,[(0,HOV),(.45,HOV),(2.55,0.),(7.25,0.),(9.55,HOV)],ACT[2])       # 새 블록이 탑 위로 떠 있는 높이
def beamz(t): return I.keys(t,[(0,HOV),(.45,HOV),(2.55,0.),(3.15,0.),(4.5,HOV),(5.4,HOV),(6.7,0.),(7.25,0.),(9.55,HOV)],ACT[2])
def level(t): return I.keys(t,[(0,0.),(2.75,0.),(4.05,1.),(5.7,1.),(6.85,0.)],ACT[2])*(HN+TRY)     # 두 탑의 윗모서리를 두른 기준선
def grip3(t): return I.keys(t,[(0,0.),(2.6,0.),(3.1,1.),(6.7,1.),(7.2,0.)],ACT[2])                   # 집게가 벌어진 정도
def block(z0,z1,m,w=BW):
    g=G(); g.b(-w/2,w/2,-w/2,w/2,z0,z1,m); return g
def cmats():
    """모형의 실제 재질: 아스팔트, 콘크리트, 물, 풀, 유리창, 도장한 강철"""
    def base(name,col,rough=.6,metal=0,coat=0): m=mat(name,col,rough,metal,coat=coat); N,p=nt(m); return N,p,N.n('ShaderNodeTexCoord').outputs['Object']
    for name,stops,sc,ro,bp in(('kipf_grass',[(.34,'#24331a'),(.5,'#40552a'),(.64,'#66743c'),(.78,'#8a8152')],7,.95,.9),('kipf_asph',[(.3,'#26272a'),(.7,'#45464a')],9,.8,.3),('kipf_conc',[(.32,'#7d7a73'),(.52,'#a7a39a'),(.72,'#c3beb3')],8,.72,.35),('kipf_quay',[(.32,'#6e6a62'),(.55,'#8f8b82'),(.75,'#aaa59a')],6,.8,.35),('kipf_rock',[(.35,'#4a443b'),(.6,'#7c7467'),(.8,'#9d9485')],14,.9,1.)):
        N,p,o=base(name,stops[1][1],ro); a=N.math('ADD',N.math('MULTIPLY',N.noise(o,sc,6,.66),.6),N.math('MULTIPLY',N.noise(o,sc*11,4,.7),.4)); N.t.links.new(N.ramp(a,stops),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=bp,Distance=.003,Height=N.noise(o,sc*28,3,.75)).outputs[0],p.inputs['Normal'])
    N,p,o=base('kipf_dam','#b0aba0',.75); q=N.n('ShaderNodeSeparateXYZ',i0=o); v=N.noise(N.n('ShaderNodeMapping',Vector=o,Scale=(1,1,.12)).outputs[0],26,6,.65); J=N.math('MAXIMUM',N.math('GREATER_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',N.math('DIVIDE',q.outputs[2],.038)),.5)),.47),N.math('GREATER_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',N.math('DIVIDE',q.outputs[0],.062)),.5)),.478)); N.t.links.new(N.mix(N.math('MULTIPLY',J,.45),N.ramp(v,[(.32,'#6b675f'),(.5,'#a39e93'),(.7,'#c6c1b5')]),hexc('#4b4741')),p.inputs['Base Color'])
    N,p,o=base('kipf_sea','#0c3d52',.06,coat=1.); N.t.links.new(N.mix(N.noise(o,5,4,.6),hexc('#0a3247'),hexc('#1d6a7d')),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=.35,Distance=.004,Height=N.noise(N.n('ShaderNodeMapping',Vector=o,Scale=(1,2.2,1)).outputs[0],46,3,.6)).outputs[0],p.inputs['Normal'])
    N,p,o=base('kipf_leaf','#33451d',.65); N.t.links.new(N.ramp(N.n('ShaderNodeNewGeometry').outputs['Random Per Island'],[(0,'#22350f'),(.5,'#456026'),(1,'#7a8a44')]),p.inputs['Base Color']); mat('kipf_bark','#46352a',.85)
    N,p,o=base('kipf_gl','#0b151b',.10,0,.6); N.t.links.new(N.mix(N.noise(o,9,3,.6),hexc('#070d11'),hexc('#1c3542')),p.inputs['Base Color']); mat('kipf_lit','#ffc67c',.5,emit=2.2); M['kipf_lit'].cycles.emission_sampling='NONE'
    for i,c in enumerate(('#e4ded1','#bca88b','#7d3a34','#5a6066')): N,p,o=base(f'kipf_fa{i}',c,.6); a=N.noise(o,30,5,.65); N.t.links.new(N.mix(a,tuple(x*.72 for x in hexc(c)[:3])+(1,),hexc(c)),p.inputs['Base Color'])
    for i,c in enumerate(('#6f2235','#b1803a','#24384a','#3f6562','#d2cabb','#8f4c31','#5b636a')): N,p,o=base(f'kipf_k{i}',c,.42,.1,.25); a=N.noise(N.n('ShaderNodeMapping',Vector=o,Scale=(1,1,.3)).outputs[0],60,5,.7); N.t.links.new(N.mix(N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=a,**{'From Min':.5,'From Max':.8}).outputs[0],hexc(c),tuple(x*.45 for x in hexc(c)[:3])+(1,)),p.inputs['Base Color'])
    metal('kipf_sil','#cfd3d6',.20,.08,20); mat('kipf_mark','#efece4',.6); mat('kipf_marky','#d9a42c',.6); mat('kipf_foam','#dfe9ea',.7); mat('kipf_wd','#0f161b',.08,coat=1.); mat('kipf_red','#8c1a2e',.35,coat=.5)
    metal('kipf_brass','#dfb56a',.34,.12,9); metal('kipf_brassd','#a67c3e',.34,.12,9)
    crystal('kipf_amber','#fde4ae',shade='#ffeecb',white=True); mat('kipf_lid','#ffe8cb',.5,emit=2.); mat('kipf_lidp','#5a4426',.4,emit=.42); M['kipf_lidp'].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=hexc('#ffdca6'); mat('kipf_line2','#f01c36',.4,emit=1.7)
    m=mat('kipf_backa','#0a0705',.8); N,p=nt(m); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']); ss=lambda v,a,b:N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=v,**{'From Min':a,'From Max':b}).outputs[0]; x=ss(N.math('ABSOLUTE',q.outputs[0]),.80,.10); z=N.math('MULTIPLY',ss(q.outputs[2],ZB+HT*DEBT-.26,ZB+HT*DEBT+.10),ss(q.outputs[2],ZB+HT+.12,ZB+HT*DEBT+.14)); p.inputs['Emission Color'].default_value=hexc('#fff0dc'); N.t.links.new(N.math('MULTIPLY',N.math('MULTIPLY',x,z),1.05),p.inputs['Emission Strength'])
_LT={}
def ltree(s):
    """작은 나무: 줄기와 잎 뭉치. 높이 1"""
    if s in _LT: return _LT[s]
    r=np.random.RandomState(s); g=G(); g.tube([(0,0,0),(.02,0,.3),(0,.01,.6)],[.035,.026,.014],'kipf_bark',6); C=[(q*math.cos(a),q*math.sin(a),z,rr) for a,q,z,rr in [(i*2.4+r.rand(),.20*r.uniform(.6,1.2),.42+.05*i,r.uniform(.17,.23)) for i in range(7)]]+[(0,0,.80,.19)]; C=np.array(C); n=520; k=r.randint(0,len(C),n); d=r.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); P=C[k,:3]+d*(C[k,3]*r.uniform(.5,1.05,n)**.6)[:,None]; u=r.normal(size=(n,3)); u-=d*(u*d).sum(1,keepdims=True)*.6; u/=np.linalg.norm(u,axis=1,keepdims=True); v=np.cross(d,u); v/=np.linalg.norm(v,axis=1,keepdims=True)+1e-9; q=r.uniform(.040,.066,n)[:,None]
    g.add(np.stack([P-u*q,P-v*q*.65,P+u*q,P+v*q*.65],1),np.arange(4*n).reshape(-1,4),'kipf_leaf'); _LT[s]=g; return g
RW3=(.395,.335); RH3=.168; RC=(.0,.0)                     # 철길 고리의 반지름과 높이
def track(u):
    """고리 철길 위의 자리와 방향. u: 0..1 한 바퀴(길이로 잰 값)"""
    if 'tr' not in _LT: a=np.linspace(0,TAU,1441); e=.72; X=RW3[0]*np.sign(np.cos(a))*np.abs(np.cos(a))**e; Y=RW3[1]*np.sign(np.sin(a))*np.abs(np.sin(a))**e; s=np.r_[0,np.cumsum(np.hypot(np.diff(X),np.diff(Y)))]; _LT['tr']=(s/s[-1],X,Y,s[-1])
    s,X,Y,L=_LT['tr']; u=u%1.; return float(np.interp(u,s,X)),float(np.interp(u,s,Y)),L
def car(kind):
    """열차 한 칸(길이 .118). kind 0 가운데, 1 앞머리(+x), -1 꼬리"""
    g=G(); L_=.118; sg=np.linspace(0,1,24); e=np.ones(24)
    if kind: k=sg if kind>0 else 1-sg; e=np.sqrt(np.clip(1-np.clip((k-.42)/.58,0,1)**2.4,.0,1))
    xs=(sg-.5)*L_; q=.0205; O=np.stack([np.stack([xs,a_*q*(.35+.65*e),.006+b_*(.010+.037*e)],1) for a_,b_ in((-.8,0),(-1.,.12),(-1.02,.45),(-.93,.80),(-.62,1.),(.62,1.),(.93,.80),(1.02,.45),(1.,.12),(.8,0))],1); g.grid(O,'kipf_sil',flip=True); g.add(O[0],np.arange(10),'kipf_sil'); g.add(O[-1],np.arange(10)[::-1],'kipf_sil')
    for s_ in(-1,1):
        for z0,z1,m,i0,i1 in((.52,.74,'kipf_wd',2,-2),(.24,.33,'kipf_red',0,None)):
            w=lambda zz:np.stack([xs,s_*(q*1.03*(.35+.65*e)+.0004),.006+zz*(.010+.037*e)],1)[i0:i1]; g.grid(np.stack([w(z0),w(z1)],1),m,flip=s_>0)
    if not kind: g.b(-.03,.03,-.010,.010,.052,.056,'kipf_metd')
    [g.b(x-.016,x+.016,-.015,.015,.0,.010,'kipf_metd') for x in(-.036,.036)]; return g
def city3(k):
    """유리 블록 안의 모형(1.0 x 1.0, 높이 .36 안쪽). -y 가 앞"""
    g=G(); r=R_(ord(k[0])+3); s=.52; n=64; u=np.linspace(-s,s,n+1); C='kipf_conc'
    def land(f,m): X,Y=np.meshgrid(u,u,indexing='ij'); Z=np.vectorize(f)(X,Y); P=np.stack([X,Y,Z],-1); g.grid(P,m); [g.grid(np.stack([e,e*np.array((1,1,0))],1),'kipf_rock',flip=fl) for e,fl in((P[:,0],True),(P[:,-1],False),(P[0],False),(P[-1],True))]; return f
    def tree(x,y,z,h): g.stamp(ltree(r.randrange(4)),T4((x,y,z-.003))@R4(r.random()*6,4,'Z')@Matrix.Scale(h,4))
    if k=='dam':
        f=lambda x,y:.02+max(0,abs(x+.05*math.sin(y*5))-.15)**1.2*1.0*(1+.35*mnoise.noise(Vector((x*5,y*5,1.))))*(.10+.90*I.smooth((y+.50)/.44))+.014*mnoise.noise(Vector((x*16,y*16,3.))); hf=land(lambda x,y:min(.325,max(.004 if abs(x+.05*math.sin(y*5))<.12 else .018,f(x,y))),'kipf_grass'); a=np.linspace(-1,1,49); R0=.62; th=a*.60; c=np.array((0,-.56)); arcp=lambda q:np.stack([q*np.sin(th),c[1]+q*np.cos(th)],1); lo0,lo1,up0,up1=arcp(R0-.085),arcp(R0+.055),arcp(R0-.0),arcp(R0+.045); z=lambda P,h:np.c_[P,np.full(49,h)]
        g.grid(np.stack([z(lo0,.006),z(up0,.262),z(up1,.262),z(lo1,.006)],1),'kipf_dam',wv=True); g.grid(np.stack([z(arcp(R0-.012),.262),z(arcp(R0-.012),.276),z(arcp(R0+.055),.276),z(arcp(R0+.055),.262)],1),C,wv=True); g.grid(np.stack([z(arcp(R0+.004),.2765),z(arcp(R0+.040),.2765)],1),'kipf_asph',flip=True); [g.tube(z(arcp(R0+q),.290),.0018,'kipf_sil',5) for q in(-.010,.053)]
        g.b(-.52,.52,.07,.52,.0,.236,'kipf_sea'); g.b(-.16,.16,-.52,.02,.0,.0155,'kipf_sea')
        for q in np.linspace(-.19,.19,6): p=np.array((R0*math.sin(q),c[1]+R0*math.cos(q))); g.box((p[0],p[1]-.020,.300),(.017,.092,.066),C,-q); g.box((p[0],p[1]-.02,.336),(.026,.10,.008),'kipf_k6',-q)
        for q in np.linspace(-.152,.152,5):               # 여수로: 문마다 흰 물줄기가 콘크리트 면을 타고 내려온다
            w=np.linspace(0,1,14); rr=R0-.004-.083*w; zz=.246-.235*w; g.grid(np.stack([np.stack([(rr-.003)*np.sin(q+d),c[1]+(rr-.003)*np.cos(q+d),zz],1) for d in(-.026,.026)],1),'kipf_foam'); g.box((R0*math.sin(q),c[1]+(R0-.006)*math.cos(q),.256),(.050,.012,.034),'kipf_red',-q)
        g.b(-.40,-.24,-.40,-.27,.0,.085,C); g.b(-.41,-.23,-.41,-.26,.085,.093,'kipf_k6'); [g.b(x-.010,x+.010,-.402,-.400,.03,.07,'kipf_wd') for x in np.linspace(-.38,-.26,5)]
        for _ in range(900):
            x,y=r.uniform(-.48,.48),r.uniform(-.48,.48)
            if abs(x+.05*math.sin(y*5))>.20 and not(-.45<x<-.2 and y<-.22) and hf(x,y)<.30 and not(abs(x)<.44 and -.05<y<.12): tree(x,y,hf(x,y),r.uniform(.050,.085))
            if len(g.V)>560: break
    elif k=='port':
        g.b(-.52,.52,-.08,.52,0,.050,'kipf_quay'); g.b(-.52,.52,-.52,-.08,0,.010,'kipf_sea'); g.b(-.52,.52,-.086,-.074,.030,.054,'kipf_marky'); [g.b(x-.012,x+.012,-.096,-.084,.012,.040,'kipf_wd') for x in np.linspace(-.48,.48,17)]; [g.b(-.5,.5,y-.0025,y+.0025,.050,.0508,'kipf_mark') for y in(-.058,.112,.185)]
        for i,m in enumerate(('kipf_k1','kipf_red','kipf_k1')):            # 갠트리 크레인
            x=-.31+i*.31
            for dx in(-.05,.05):
                for y in(-.05,.10): g.b(x+dx-.0065,x+dx+.0065,y-.0065,y+.0065,.050,.235,m); g.b(x+dx-.010,x+dx+.010,y-.014,y+.014,.050,.060,'kipf_metd')
                g.b(x+dx-.004,x+dx+.004,-.34,.20,.225,.243,m); g.rod((x+dx,-.05,.06),(x+dx,.10,.22),.0028,m,5)
            [g.b(x-.056,x+.056,y-.006,y+.006,.12,.131,m) for y in(-.05,.10)]; [g.rod((x+q,-.05,.24),(x,-.04,.318),.0052,m,6) for q in(-.05,.05)]; g.rod((x,-.04,.316),(x,-.33,.246),.0026,'kipf_sil',6); g.rod((x,-.04,.316),(x,.19,.246),.0026,'kipf_sil',6); g.b(x-.032,x+.032,-.01,.06,.243,.276,'kipf_k4'); y=-.20-.045*i; g.b(x-.022,x+.022,y-.014,y+.014,.207,.224,'kipf_k6'); g.b(x+.020,x+.040,y-.012,y+.010,.186,.207,'kipf_wd'); [g.rod((x+a,y+b,.205),(x+a,y+b,.158),.0012,'kipf_metd',4) for a in(-.018,.018) for b in(-.006,.006)]; g.b(x-.037,x+.037,y-.017,y+.017,.128,.158,f'kipf_k{(0,2,3)[i]}')
        def box_(x,y,z,c):
            g.b(x,x+.078,y,y+.034,z,z+.033,c); [g.b(x+q,x+q+.003,y-.0011,y+.0351,z+.003,z+.030,c) for q in np.arange(.006,.074,.0085)]
        for i in range(12):
            for j in range(6):
                if i in(4,8): continue
                for h in range(r.choice([1,2,3,3,4])): box_(-.505+i*.084,.225+j*.046,.050+h*.034,f'kipf_k{r.choice([0,0,1,2,2,3,4,5,6])}')
        x=np.linspace(0,1,40); hw=.080*np.clip(1-np.clip((x-.74)/.26,0,1)**2.1,0,1)**.75; X=-.45+.90*x; P=np.stack([np.stack([X-.0*b,-.275+a*hw*b,np.full(40,z)+.018*np.clip((x-.8)/.2,0,1)**2*(z>.05)],1) for a,b,z in((-1,1,.092),(-1,.97,.040),(-1,.90,.008),(1,.90,.008),(1,.97,.040),(1,1,.092))],1); g.grid(P[:,1:5],'kipf_red',flip=True); g.grid(P[:,[0,1]],'kipf_k2',flip=True); g.grid(P[:,[4,5]],'kipf_k2',flip=True); g.grid(P[:,[0,5]],'kipf_k6'); g.add(P[0],[0,1,2,3,4,5],'kipf_k2')
        g.b(-.435,-.365,-.345,-.205,.088,.178,'kipf_fa0'); [g.b(-.3652,-.3642,-.338,-.212,z,z+.010,'kipf_wd') for z in(.120,.142,.162)]; [g.b(-.43,-.37,-.3462,-.345,z,z+.010,'kipf_wd') for z in(.120,.142,.162)]; g.b(-.43,-.40,-.295,-.255,.178,.205,'kipf_red')
        for i in range(8):
            for j in range(4): [box_(-.345+i*.082,-.347+j*.0365,.093+h*.034,f'kipf_k{r.choice([0,1,2,2,3,4,5,6])}') for h in range(r.choice([1,2,2,3] if i<6 else [1,1,2]))]
    elif k=='rail':
        lf=land(lambda x,y:max(.006,.014+.05*mnoise.noise(Vector((x*2.6,y*2.6,7.)))+.05*math.exp(-((x+.02)**2+(y-.02)**2)/.035)),'kipf_grass'); U=np.linspace(0,1,181)[:-1]; P=np.array([track(q)[:2] for q in U]); D=np.roll(P,-1,0)-np.roll(P,1,0); D/=np.linalg.norm(D,axis=1,keepdims=True); Nn=np.stack([-D[:,1],D[:,0]],1); f=lambda o,z:np.c_[P+Nn*o,np.full(len(P),z)]; h=RH3
        g.grid(np.stack([f(-.046,h),f(-.030,h-.024),f(.030,h-.024),f(.046,h)],1),C,wu=True); g.grid(np.stack([f(-.046,h),f(.046,h)],1),'kipf_quay',wu=True,flip=True); [g.grid(np.stack([f(o-.002,h),f(o-.002,h+.013),f(o+.002,h+.013),f(o+.002,h)],1),C,wu=True,wv=True) for o in(-.046,.046)]; [g.grid(np.stack([f(o-.0013,h),f(o-.0013,h+.0045),f(o+.0013,h+.0045),f(o+.0013,h)],1),'kipf_sil',wu=True,wv=True) for o in(-.012,.012)]
        for i in range(0,180,2): g.box((*P[i],h+.0012),(.0045,.040,.0024),'kipf_metd',math.atan2(D[i,1],D[i,0]))
        for i in range(0,180,12): q=math.atan2(D[i,1],D[i,0]); g.box((*P[i],h/2-.01),(.022,.040,h-.03),C,q); g.box((*P[i],h-.030),(.028,.070,.014),C,q); j=(i+6)%180; q=P[j]+Nn[j]*-.043; g.rod((*q,h),(*q,h+.092),.0026,'kipf_metd',6); e=P[j]+Nn[j]*.004; g.rod((*q,h+.080),(*e,h+.080),.0018,'kipf_metd',5)
        g.grid(np.stack([f(-.0007,h+.074),f(.0007,h+.074)],1),'kipf_metd',wu=True)
        g.b(-.17,.17,-.06,.10,.02,.090,'kipf_wd'); [g.b(x-.004,x+.004,-.064,.104,.02,.094,'kipf_fa0') for x in np.linspace(-.17,.17,11)]; xx=np.linspace(-.21,.21,30); g.grid(np.stack([np.stack([xx,np.full(30,y),.100+.040*np.cos(xx/.21*PI/2)],1) for y in(-.10,.14)],1),'kipf_sil'); g.grid(np.stack([np.stack([xx,np.full(30,y),.095+.040*np.cos(xx/.21*PI/2)],1) for y in(-.10,.14)],1),'kipf_fa0',flip=True)          # 고리 안의 역사
        for _ in range(500):
            x,y=r.uniform(-.48,.48),r.uniform(-.48,.48)
            if np.hypot(*(P-np.array((x,y))).T).min()>.075 and not(abs(x)<.23 and -.13<y<.17): tree(x,y,lf(x,y),r.uniform(.055,.095))
            if len(g.V)>620: break
    elif k=='road':
        lf=land(lambda x,y:max(.004,.012+.03*mnoise.noise(Vector((x*2.4,y*2.4,2.)))),'kipf_grass'); W_=[]
        def way(P,h,w=.066,pier=True):
            P=np.asarray(P); W_.append(P); d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); nrm=np.stack([-d[:,1],d[:,0]],1); K=len(P); h=np.broadcast_to(h,(K,)); f=lambda o,z:np.c_[P+nrm*o,h+z]
            g.grid(np.stack([f(-w,0),f(-w*.7,-.020),f(w*.7,-.020),f(w,0)],1),C); g.grid(np.stack([f(-w,.0),f(w,.0)],1),'kipf_asph',flip=True); [g.grid(np.stack([f(o-.0022,0),f(o-.0022,.013),f(o+.0022,.013),f(o+.0022,0)],1),C,wv=True) for o in(-w,w)]; [g.grid(np.stack([f(o-.0013,.0006),f(o+.0013,.0006)],1),m,flip=True) for o,m in((-w*.86,'kipf_mark'),(w*.86,'kipf_mark'),(-.0035,'kipf_marky'),(.0035,'kipf_marky'))]
            for i in range(0,K-1,2): [g.grid(np.stack([f(o-.0013,.0006)[i:i+2],f(o+.0013,.0006)[i:i+2]],1),'kipf_mark',flip=True) for o in((-w*.45,w*.45) if w>.05 else ())]
            for i in range(3,K-2,7):
                if pier and h[i]>.06: g.cyl((*P[i],0),.013,h[i]-.018,C,16); g.box((*P[i],h[i]-.026),(.018,w*1.5,.014),C,math.atan2(d[i,1],d[i,0]))
            for i in range(2,K-2,4):
                o=w*(.66 if (i//4)%3 else .24)*(1 if (i//4)%2 else -1); p=P[i]+nrm[i]*o; q=math.atan2(d[i,1],d[i,0]); c=f'kipf_k{r.choice([4,4,6,0,2,4])}'; g.at(np.array(T4((*p,h[i]))@R4(q,4,'Z'))); g.side([(-.024,.004),(.024,.004),(.024,.011),(.012,.0125),(.006,.0205),(-.014,.0205),(-.021,.0130),(-.024,.012)],-.0098,.0098,c); g.side([(-.0125,.0135),(.0095,.0135),(.0055,.0195),(-.0125,.0195)],-.0101,.0101,'kipf_wd'); [g.rod((x,s_*.0085,.0045),(x,s_*.0104,.0045),.0045,'kipf_wd',10) for x in(-.0145,.0145) for s_ in(-1,1)]; g.at()
            return P,h
        q=np.linspace(-.52,.52,46); way(np.stack([q,.06*np.sin(q*3)-.05],1),.10); way(np.stack([.05*np.sin(q*4)+.03,q],1),.205); a=np.linspace(PI,PI*2.5,46); way(np.stack([-.22+.17*np.cos(a),-.27+.17*np.sin(a)],1)[4:],np.linspace(.205,.11,42),.036); a=np.linspace(0,PI*1.5,46); way(np.stack([.26+.16*np.cos(a),.25+.16*np.sin(a)],1)[4:],np.linspace(.11,.205,42),.036)
        AL=np.vstack(W_)
        for _ in range(600):
            x,y=r.uniform(-.48,.48),r.uniform(-.48,.48)
            if np.hypot(*(AL-np.array((x,y))).T).min()>.085: tree(x,y,lf(x,y),r.uniform(.050,.090))
            if len(g.V)>1500: break
    elif k=='town':
        g.b(-.52,.52,-.52,.52,0,.012,'kipf_quay'); [(g.b(-.52,.52,y-.034,y+.034,.012,.0135,'kipf_asph'),[g.b(x,x+.03,y-.0014,y+.0014,.0135,.0140,'kipf_mark') for x in np.arange(-.5,.5,.055)]) for y in(-.17,.19)]; g.b(-.034,.034,-.52,.52,.012,.0138,'kipf_asph')
        def tower(x,y,w,d,h,fa,fl=.0365,ribs=True):
            m=f'kipf_fa{fa}'; g.b(x-w/2+.007,x+w/2-.007,y-d/2+.007,y+d/2-.007,.012,h,'kipf_gl'); fl=(h-.034)/max(2,round((h-.034)/fl)); Z=np.arange(.034,h-.004,fl); rh=.0125 if ribs else .0055; bx=lambda *a:g.b(*a,m); nx=max(3,round(w/.036)+1); ny=max(3,round(d/.036)+1); X_=np.linspace(x-w/2+.004,x+w/2-.004,nx); Y_=np.linspace(y-d/2+.004,y+d/2-.004,ny); t=.0050 if ribs else .0018
            [(bx(x-w/2,x+w/2,y+s_*d/2-(.008 if s_>0 else 0),y+s_*d/2+(.008 if s_<0 else 0),z,z+rh),bx(x+s_*w/2-(.008 if s_>0 else 0),x+s_*w/2+(.008 if s_<0 else 0),y-d/2+.008,y+d/2-.008,z,z+rh)) for z in Z for s_ in(-1,1)]; [bx(q-t,q+t,y+s_*(d/2+.0014)-(.0094 if s_>0 else 0),y+s_*(d/2+.0014)+(.0094 if s_<0 else 0),.012,h) for q in X_ for s_ in(-1,1)]; [bx(x+s_*(w/2+.0014)-(.0094 if s_>0 else 0),x+s_*(w/2+.0014)+(.0094 if s_<0 else 0),q-t,q+t,.012,h) for q in Y_ for s_ in(-1,1)]; g.b(x-w/2-.002,x+w/2+.002,y-d/2-.002,y+d/2+.002,h,h+.012,m); g.b(x-w*.2,x+w*.22,y-d*.2,y+d*.2,h+.012,h+.028,'kipf_k6'); g.b(x-w/2-.003,x+w/2+.003,y-d/2-.003,y+d/2+.003,.012,.034,m)
            for z in Z:
                for a0,a1 in zip(X_,X_[1:]):
                    if r.random()<.24: g.add([(a0,y-d/2+.0064,z+rh),(a1,y-d/2+.0064,z+rh),(a1,y-d/2+.0064,z+fl),(a0,y-d/2+.0064,z+fl)],[0,1,2,3],'kipf_lit')
                for a0,a1 in zip(Y_,Y_[1:]):
                    if r.random()<.24: [g.add([(X0,a0,z+rh),(X0,a1,z+rh),(X0,a1,z+fl),(X0,a0,z+fl)],[0,1,2,3],'kipf_lit') for X0 in(x-w/2+.0064,x+w/2-.0064)]
        for x,y,w,d,h,fa,rb in((-.35,-.35,.20,.17,.17,1,1),(-.14,-.35,.13,.16,.11,2,1),(.16,-.35,.16,.16,.235,0,0),(.38,-.35,.17,.18,.14,3,1),(-.36,.01,.18,.19,.27,0,1),(-.14,.01,.14,.17,.325,3,0),(.36,.02,.20,.17,.19,2,1),(-.33,.37,.22,.18,.20,1,1),(-.12,.37,.12,.17,.30,0,1),(.18,.37,.2,.17,.335,3,0),(.40,.37,.13,.17,.24,1,1)): tower(x,y,w,d,h,fa,ribs=bool(rb))
        hl=G(); src=ITEMS()['hall']; hl.V,hl.F,hl.MI,hl.n=src.V,src.F,src.MI,src.n; hl.ms=['kipf_fa0' if m=='kipf_model' else 'kipf_k6' for m in src.ms]; g.stamp(hl,T4((.15,.02,.012))@Matrix.Scale(.46,4)); [tree(x,y,.013,r.uniform(.045,.065)) for x in np.linspace(-.47,.47,17) for y in(-.222,-.118,.140,.242) if abs(x)>.05]
    else:                                                # 새로 얹히는 블록: 사장교
        g.b(-.52,.52,-.52,.52,0,.008,'kipf_sea'); [g.b(s_*.52-(.09 if s_>0 else 0),s_*.52+(.09 if s_<0 else 0),-.52,.52,0,.026,'kipf_grass') for s_ in(-1,1)]; g.b(-.52,.52,-.062,.062,.056,.068,C); g.b(-.52,.52,-.055,.055,.068,.0695,'kipf_asph'); [g.b(-.52,.52,y-.002,y+.002,.068,.080,C) for y in(-.060,.060)]; [g.b(x,x+.03,y-.0013,y+.0013,.0695,.0700,'kipf_mark') for x in np.arange(-.5,.5,.06) for y in(-.028,.028)]; g.b(-.5,.5,-.0013,.0013,.0695,.0700,'kipf_marky')
        for x in(-.25,.25):
            for s_ in(-1,1): g.tube([(x,s_*.082,.0),(x,s_*.068,.07),(x,s_*.012,.188)],[.012,.010,.0068],'kipf_fa0',10)
            g.b(x-.008,x+.008,-.066,.066,.050,.058,'kipf_fa0'); g.b(x-.030,x+.030,-.10,.10,.0,.018,C)
            for s_ in(-1,1): [g.rod((x,s_*.014,.183-.005*i),(x+d*(.030+.027*i),s_*.058,.072),.0013,'kipf_sil',4) for i in range(8) for d in(-1,1)]
        for i in range(9): x=-.44+i*.11; y=.028*(-1)**i+.012*(-1)**(i//2); g.at(np.array(T4((x,y,.0695))@R4(0 if y<0 else PI,4,'Z'))); g.side([(-.024,.004),(.024,.004),(.024,.011),(.012,.0125),(.006,.0205),(-.014,.0205),(-.021,.0130),(-.024,.012)],-.0098,.0098,f'kipf_k{(4,0,2,4,6,1,4,3,4)[i]}'); g.side([(-.0125,.0135),(.0095,.0135),(.0055,.0195),(-.0125,.0195)],-.0101,.0101,'kipf_wd'); g.at()
        [tree(s_*r.uniform(.45,.50),y,.026,r.uniform(.045,.07)) for s_ in(-1,1) for y in np.arange(-.46,.47,.075) if abs(y)>.09]
    return g
def tray(tab=.036):
    """층 사이의 얇은 놋쇠 테와 네 모서리의 걸이쇠"""
    g=G(); w=BW/2+.002; q=.012; z0,z1=.0005,TRY-.0005
    for s_ in(-1,1): g.b(-w,w,s_*w-(q if s_>0 else 0),s_*w+(q if s_<0 else 0),z0,z1,'kipf_brass'); g.b(s_*w-(q if s_>0 else 0),s_*w+(q if s_<0 else 0),-w+q,w-q,z0,z1,'kipf_brass')
    for i in range(4): g.at(np.array(R4(PI/4+i*PI/2,4,'Z'))); d=w*math.sqrt(2); g.b(d-.022,d+tab,-.017,.017,z0,z1,'kipf_brass')
    return g.at()
def room3(R):
    cmats(); _LT.clear(); w=G(); m=G(); l=G(); cx,cy=S3; T=ACT[2]; XL_,XR=-GAP,GAP; ys=lambda x:stage(x,0)@R4(TY,4,'Z')
    # ---- 두 탑의 받침(불 켜진 윗면)
    for x in(XL_,XR):
        L=ys(x); g=G(); g.b(-.74,.74,-.74,.74,.09,ZB-.03,'kipf_figh'); g.b(-.755,.755,-.755,.755,ZB-.03,ZB-.006,'kipf_met'); g.b(-.66,.66,-.66,.66,.02,.09,'kipf_blk'); g.out(R,'base',L,bevel=.004); e=G(); e.b(-BW/2+.012,BW/2-.012,-BW/2+.012,BW/2-.012,ZB-.006,ZB-.002,'kipf_base'); [e.b(*q,.035,.055,'kipf_led') for q in((-.665,.665,-.668,-.661),(-.665,.665,.661,.668),(-.668,-.661,-.665,.665),(.661,.668,-.665,.665))]; e.out(R,'baseg',L,glow=True)
    # ---- 왼쪽: 자산 다섯 덩이. 오른쪽: 부채(짙은 와인빛) 네 덩이와 순자산(호박빛) 한 덩이. 두 탑의 높이는 같다
    h=HT/5; j=.004+TRY; tr=tray(0.).mesh('tray')
    for i,k in enumerate(('dam','road','port','rail','town')):
        z=ZB+i*h; block(0,h-j,'kipf_block').out(R,'glassL',ys(XL_)@T4((0,0,z)),bevel=.008,solid=True,seg=3); city3(k).out(R,'in_'+k,ys(XL_)@T4((0,0,z+.012))); o=R.glow(0,0,0,.92,.92,5.5,(1,.96,.90)); o.matrix_world=R.F@ys(XL_)@T4((0,0,z+h-j-.006)); o.visible_transmission=False
        if i: put(R,tr,'trayL',ys(XL_)@T4((0,0,z-TRY-.002)),bevel=.001)
    hd=HT*DEBT
    for i in range(4):
        block(0,hd/4-j,'kipf_wine').out(R,'glassR',ys(XR)@T4((0,0,ZB+i*hd/4)),bevel=.008,solid=True,seg=3)
        put(R,tr,'trayR',ys(XR)@T4((0,0,ZB+(i+1)*hd/4-TRY-.002)),bevel=.001)
    block(0,HT-hd-.004,'kipf_amber').out(R,'glassO',ys(XR)@T4((0,0,ZB+hd)),bevel=.008,solid=True,seg=3)
    bq=G(); bq.b(-.60,.60,.0,.04,ZB-.02,ZB+HT-.03,'kipf_dark'); bq.out(R,'backp',stage(XL_,.84))
    bp=G(); bp.b(-.56,.56,.0,.012,ZB+.03,ZB+hd-.06,'kipf_back'); bp.out(R,'back',stage(XR,.84),glow=True); bp=G(); bp.b(-.80,.80,.0,.012,ZB+hd-.03,ZB+HT-.02,'kipf_backa'); bp.out(R,'backa',stage(XR+.15,.80),glow=True); bq=G(); bq.b(-.58,.58,.013,.05,ZB-.02,ZB+HT-.03,'kipf_metd'); bq.out(R,'backp',stage(XR,.84))
    # ---- 고리 철길을 도는 열차: 되풀이 한 번에 한 바퀴
    TL=ys(XL_)@T4((0,0,ZB+3*h+.012)); LEN_=track(0)[2]; P0=.0; me={k:car(k).mesh(f'car{k}') for k in(-1,0,1)}
    def cfn(c):
        def f(t):
            u=I.lt(t,T)/T+.86-c*(.124/LEN_); e=.040/LEN_; x0,y0,_=track(u-e); x1,y1,_=track(u+e); return TL@T4(((x0+x1)/2,(y0+y1)/2,RH3+.0045))@R4(math.atan2(y1-y0,x1-x0),4,'Z')
        return f
    for c in range(6): move(put(R,me[1 if c==0 else -1 if c==5 else 0],f'car{c}'),R,cfn(c))
    # ---- 새로 얹히는 한 쌍: 놋쇠 받침테 위에 앉아 들려 온다
    zt=ZB+HT-.004; nb=block(0,HN-.004,'kipf_block').out(R,'newL',bevel=.008,solid=True,seg=3); nm=city3('new').out(R,'newLm'); no=block(0,HN-.004,'kipf_amber').out(R,'newR',bevel=.008,solid=True,seg=3); tn=tray().mesh('trayn')
    for x,O in((XL_,((nb,TRY),(nm,TRY+.010),(put(R,tn,'newLt',bevel=.001),0.))),(XR,((no,TRY),(put(R,tn,'newRt',bevel=.001),0.)))):
        for o,dz in O: move(o,R,lambda t,x=x,dz=dz:ys(x)@T4((0,0,zt+dz+drop(t))))
    # ---- 하나의 들보에 달린 두 들개: 네 모서리의 놋쇠 집게가 받침테 밑까지 내려와 받쳐 든다
    g=G(); e=G(); zt2=TRY+HN; dg=(BW/2+.002)*math.sqrt(2)
    for x in(XL_,XR):
        for i in range(4):
            g.at(T4((x,0,0))@R4(TY+PI/4+i*PI/2,4,'Z')); g.b(.02,dg+.060,-.014,.014,zt2+.074,zt2+.092,'kipf_brassd')
        g.at(T4((x,0,0))@R4(TY,4,'Z')); g.b(-.50,.50,-.50,.50,zt2+.052,zt2+.074,'kipf_brassd'); e.at(T4((x,0,0))@R4(TY,4,'Z')); [e.b(*q,zt2+.0500,zt2+.0525,'kipf_lid') for q in((-.480,.480,-.480,-.462),(-.480,.480,.462,.480),(-.480,-.462,-.462,.462),(.462,.480,-.462,.462))]; e.b(-.455,.455,-.455,.455,zt2+.0510,zt2+.0525,'kipf_lidp'); e.at(); g.at(T4((x,0,0))); g.lathe((0,0,zt2+.074),[(1e-5,0),(.066,0),(.070,.004),(.070,.044),(.066,.048),(1e-5,.048)],'kipf_brass',48); g.cyl((0,0,zt2+.09),.026,.06,'kipf_metl',28); g.at()
    g.b(-1.72,1.72,-.050,.050,zt2+.145,zt2+.245,'kipf_met'); [g.b(x-1.72*0-.004,x+.004,-.052,.052,zt2+.142,zt2+.248,'kipf_brassd') for x in(-1.72,-GAP-.12,-GAP+.12,GAP-.12,GAP+.12,1.72)]; [g.b(x-.040,x+.040,-.032,.032,zt2+.245,zt2+1.45,'kipf_metd') for x in(-.42,.42)]; e.b(-1.66,1.66,-.018,.018,zt2+.139,zt2+.145,'kipf_leds'); fn=lambda t:stage(0,0,zt+beamz(t)); move(g.out(R,'lift',bevel=.002),R,fn); move(e.out(R,'liftl',glow=True),R,fn)
    c=G(); d0=dg+.036; c.b(d0-.038,d0+.015,-.018,.018,-.0122,-.0012,'kipf_brass'); c.b(d0+.003,d0+.015,-.018,.018,-.0122,zt2+.060,'kipf_brass'); c.b(d0-.012,d0+.028,-.025,.025,zt2+.054,zt2+.092,'kipf_brass'); c.b(d0-.034,d0-.028,-.013,.013,-.0012,.0004,'kipf_rub'); [c.rod((d0+.012,0,z),(d0+.0165,0,z),.0052,'kipf_metl',12) for z in(zt2+.03,.03)]; cm=c.mesh('claw')
    for x in(XL_,XR):
        for i in range(4): move(put(R,cm,f'claw{x>0:d}{i}',bevel=.0012),R,lambda t,x=x,i=i:stage(x,0,zt+beamz(t))@R4(TY+PI/4+i*PI/2,4,'Z')@T4((.052*grip3(t),0,0)))
    # ---- 수평 기준선: 두 탑의 윗모서리를 두르고 서로를 잇는 붉은 빛줄. 새 층이 얹히면 두 탑에서 똑같이 올라간다
    e=G(); s=G(); rr=BW/2+.026; k45=lambda a,b:(a*math.cos(TY)-b*math.sin(TY),a*math.sin(TY)+b*math.cos(TY)); rl=.0036
    for x in(XL_,XR):
        P=[k45(a*rr,b*rr) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]; [e.rod((x+P[i][0],P[i][1],0),(x+P[(i+1)%4][0],P[(i+1)%4][1],0),rl,'kipf_line2',10) for i in range(4)]; [e.ball((x+p[0],p[1],0),rl,'kipf_line2',8) for p in P]
    pr=k45(rr,-rr); pl=k45(-rr,rr); [e.rod(a,b,rl,'kipf_line2',10) for a,b in(((-2.30,pl[1],0),(XL_+pl[0],pl[1],0)),((XL_+pr[0],pr[1],0),(XR+pl[0],pl[1],0)),((XR+pr[0],pr[1],0),(2.30,pr[1],0)))]
    for x,y in((-2.30,pl[1]),(2.30,pr[1])): L=stage(x,y); q=G(); q.b(-.010,.010,-.010,.010,.02,3.58,'kipf_metl'); q.cyl((0,0,.02),.085,.012,'kipf_metd',40); q.out(R,'post',L,bevel=.001); s.b(x-.019,x+.019,y-.022,y+.022,-.028,.028,'kipf_brassd')
    fn=lambda t:stage(0,0,zt-.020+level(t)); move(e.out(R,'level',glow=True),R,fn); move(s.out(R,'levels',bevel=.002),R,fn)
    # ---- 뒤: 골이 진 호두나무 벽. 아래에서 빛이 올라온다
    f=G(); C0=stage(0,-1.3); rw=4.15; aw=math.radians(62); n=int(2*aw*rw/.058); L=C0
    for i in range(n): a=PI/2+aw-2*aw*(i+.5)/n; f.box((rw*math.cos(a),rw*math.sin(a),1.72),(.050,.052,3.24),'kipf_wav',a)
    f.out(R,'tamb',L,bevel=.014,seg=3); q=G(); arcbox(q,(0,0),rw+.02,rw+.12,PI/2-aw,PI/2+aw,.02,3.5,'kipf_wad',60); arcbox(q,(0,0),rw-.05,rw+.02,PI/2-aw,PI/2+aw,.02,.10,'kipf_metd',60); arcbox(q,(0,0),rw-.05,rw+.03,PI/2-aw,PI/2+aw,3.34,3.42,'kipf_met',60); q.out(R,'tambk',L); q=G(); arcbox(q,(0,0),rw-.30,rw-.285,PI/2-aw+.03,PI/2+aw-.03,.022,.030,'kipf_led',60); q.out(R,'tambl',L,glow=True)
    for a in np.linspace(-aw+.12,aw-.12,8): b=PI/2+a; p=C0@Vector(((rw-.28)*math.cos(b),(rw-.28)*math.sin(b),.05)); o=wash(R,*p,.95,.05,20,up=True); o.matrix_world=R.F@C0@T4(((rw-.28)*math.cos(b),(rw-.28)*math.sin(b),.05))@R4(b-PI/2,4,'Z')@R4(PI-.10,4,'X')
    # ---- 빛
    for x in(XL_,XR): R.spot(stage(x-.9,-2.6,3.4)@Vector((0,0,0)),stage(x,0,1.3)@Vector((0,0,0)),110,42,(1,.95,.9)); R.spot(stage(x+1.0,-2.4,3.4)@Vector((0,0,0)),stage(x,0,1.5)@Vector((0,0,0)),60,42,(1,.95,.9)); R.spot(stage(x,.9,3.45)@Vector((0,0,0)),stage(x,0,.6)@Vector((0,0,0)),70,60,WM)
    for x,y in((40,9),(46,4),(50,8)): R.light(x,y,3.4,3.,3.,55,WM)
    fins(R,37.0,53.2); day(R,40,9,5,5,300); ledgers(R,37.0,53.0,5); w.out(R,'r3w',bevel=.003); m.out(R,'r3m',bevel=.002); l.out(R,'r3l',glow=True)
    # ---- 통로 끝: 받침 위의 큰 각설탕 하나
    E=R.END-.12; g=G(); g.b(E-.03,E,11.25,14.75,.02,3.4,'kipf_figh'); g.b(E-1.15,E-.55,12.7,13.3,.02,.95,'kipf_figv'); g.b(E-1.17,E-.53,12.68,13.32,.95,.965,'kipf_metl'); g.out(R,'end',bevel=.004); me=cube(9,.42,40); put(R,me,'bigcube',T4((E-.85,13,.965+.21))@R4(.5,4,'Z')); R.spot((E-2.2,13,3.3),(E-.85,13,1.1),60,30,WM)
def hold(R,k,old):
    """방 k 의 동작은 카메라가 그 방에 있을 때만 움직인다(문 너머로 보이는 방은 쉬는 자세)"""
    Fi=R.F.inverted(); cam=lambda:bpy.context.scene.camera; here=lambda:cam() is not None and sum((Fi@cam().location).x>x for x in R.PX)==k
    for q in set(I.ANIM)-old: kind,B,a=I.ANIM[q]; I.ANIM[q]=(kind,B,(lambda t,g=a[0]:g(t if here() else I.T0),))
def build(R):
    _IT.clear(); kmats(); shellK(R)
    for k,f in enumerate((room1,room2,room3)): n=set(I.ANIM); f(R); hold(R,k,n)
    for o in bpy.data.objects:                                                  # 굴절한 광선에 조명판이 비쳐 병목이 뿌옇게 되는 것을 막는다
        if o.type=='LIGHT' and o.name.startswith('rl'): o.visible_transmission=False
