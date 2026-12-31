"""국토연구원(KRIHS): 땅과 집. 흙다짐벽·돌, 붉은 벽돌, 자작나무, 흰 콘크리트 네 가지 재료에 연두 한 줄. 배치와 사물은 창작
연두 한 줄 = 수평선. 눈높이(DAT=1.62)로 온 층의 벽을 한 줄로 두른다. 0, 1 번 방은 카메라도 같은 높이라 화면에서 곧은 수평선이 된다(2 번은 눌린 자리가 보이게 2.6 m)
  0 국토·지역정책연구센터 · 균형 모빌: 돌 추 여덟(큰 돌 5, 작은 돌 3 = 5극3특)이 막대를 따라 자리를 옮기면 막대가 위에서부터 수평을 찾고, 돌이 모두 연두 수평선에 선다. 기울기는 무게중심으로 계산한다(solve)
  1 도시재생·정비연구센터 · 실물 크기의 낡은 벽돌 건물 모퉁이: 벽돌공의 수평실이 한 켜씩 오르며 새 벽돌 116장이 끼워지고, 아래층부터 불이 켜지고 문이 열린다(도시재생사업 준공사업지 116곳)
  2 부동산시장정책연구센터 · 자작나무 집 378채의 판: 연두 누름틀(규제지역) 하나가 한 구역을 누르면 둘레가 부풀고(풍선효과), 셋이 함께 누르면 판 전체가 고르게 가라앉는다
전시 구역(y 0..11.4)은 두 층 높이(6.3 m), 통로(y 11.4..19.6)는 자작 반자(3.2 m)"""
from real import *
TAU=2*math.pi; DAT=1.62; H=6.30; YC=11.35                       # 수평선 높이, 전시 구역 천장, 통로 경계
T_=Matrix.Translation; RZ=lambda a:Matrix.Rotation(a,4,'Z'); RX=lambda a:Matrix.Rotation(a,4,'X'); RY=lambda a:Matrix.Rotation(a,4,'Y'); OFF=Matrix.Scale(1e-4,4); ID=Matrix.Identity(4)
ACT={0:10,1:12,2:12}
LABS=[('region',(2.2,12.6,DAT),(10.0,6.2,1.72),20),('renewal',(19.6,12.9,DAT),(27.4,6.6,2.3),21.5),('housing',(38.0,12.6,2.60),(46.1,7.0,1.36),19.7)]
WARM=(1,.93,.84); NEUT=(1,.965,.92)
# ================= 재질 =================
def obj(N): return N.n('ShaderNodeTexCoord').outputs['Object']
def link(N,a,b): N.t.links.new(a,b)
def bump(N,p,h,s=.3,d=.004): link(N,N.n('ShaderNodeBump',Strength=s,Distance=d,Height=h).outputs[0],p.inputs['Normal'])
def rnd(N): return N.n('ShaderNodeObjectInfo').outputs['Random']
def stone(name,cols,seed,pores=0.,sc=1.):
    """강돌: 입자가 보이는 화강암(pores=0) 또는 구멍 난 현무암"""
    m=mat(name,cols[0],.6); N,p=nt(m); v=N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=obj(N),i1=(seed*3.1,seed*1.7,seed)).outputs[0]
    g=N.noise(v,150*sc,3,.7); b=N.noise(v,5*sc,5,.6); c=N.ramp(b,[(.3,cols[0]),(.5,cols[1]),(.7,cols[2])]); c=N.mix(N.ramp(g,[(.36,.55),(.48,0.)]),c,hexc(cols[3])); c=N.mix(N.ramp(g,[(.58,0.),(.70,.55)]),c,hexc(cols[4]))
    h=N.math('ADD',N.math('MULTIPLY',g,.35),N.math('MULTIPLY',N.noise(v,38*sc,4,.6),.8))
    if pores: w=N.n('ShaderNodeTexVoronoi',Vector=v,Scale=46*sc).outputs[0]; k=N.ramp(w,[(.14,1.),(.34,0.)]); c=N.mix(N.math('MULTIPLY',k,.9),c,hexc('#0b0b0c')); h=N.math('SUBTRACT',h,N.math('MULTIPLY',k,3.))
    link(N,c,p.inputs['Base Color']); link(N,N.ramp(b,[(.3,.48),(.7,.72)]),p.inputs['Roughness']); bump(N,p,h,.45,.006); return m
def rammed(name,cols,lay=.125):
    """흙다짐벽: 켜마다 흙빛과 굵기가 다르다"""
    m=mat(name,cols[0],.92); N,p=nt(m); v=obj(N); q=N.n('ShaderNodeSeparateXYZ',i0=v); f=N.n('ShaderNodeMapping',Vector=v,Scale=(1,1,.25)).outputs[0]
    w=N.math('ADD',q.outputs[2],N.math('ADD',N.math('MULTIPLY',N.math('SUBTRACT',N.noise(f,.55,3,.5),.5),.30),N.math('MULTIPLY',N.math('SUBTRACT',N.noise(f,5,4,.6),.5),.05))); u=N.math('DIVIDE',w,lay); k=N.math('FLOOR',u); t=N.math('FRACT',u)
    a=N.n('ShaderNodeTexWhiteNoise',{'noise_dimensions':'1D'},W=k).outputs[0]; c=N.ramp(a,[(i/(len(cols)-1),x) for i,x in enumerate(cols)])
    g=N.noise(v,95,4,.72); big=N.noise(v,2.2,5,.6); peb=N.n('ShaderNodeTexVoronoi',Vector=v,Scale=34).outputs[0]; low=N.ramp(t,[(0,1.),(.34,0.)]); pk=N.math('MULTIPLY',N.ramp(peb,[(.10,1.),(.20,0.)]),N.math('ADD',.15,N.math('MULTIPLY',low,.85)))      # 켜 아래쪽에 굵은 자갈이 모인다
    c=N.mix(N.ramp(g,[(.35,.45),(.55,0.)]),c,hexc('#4a3423')); c=N.mix(N.ramp(g,[(.55,0.),(.75,.4)]),c,hexc('#dcc19c')); c=N.mix(N.math('MULTIPLY',pk,.7),c,hexc('#a08d78')); c=N.mix(N.ramp(t,[(0,.55),(.055,0.),(1,0.)]),c,hexc('#2f2118')); c=N.n('ShaderNodeHueSaturation',Value=N.math('ADD',.72,N.math('MULTIPLY',big,.56)),Color=c).outputs[0]
    link(N,c,p.inputs['Base Color']); h=N.math('ADD',N.math('ADD',N.math('MULTIPLY',g,.7),N.math('MULTIPLY',pk,.9)),N.math('MULTIPLY',N.ramp(t,[(0,0.),(.07,1.),(1,.8)]),1.6)); bump(N,p,h,.8,.012); return m
def brick(name,cols,isl=True,old=True):
    """벽돌: 한 장마다 색이 다르다(isl: 메시 섬마다, 아니면 물체마다). old: 그을음과 백화"""
    m=mat(name,cols[0],.85); N,p=nt(m); u=N.n('ShaderNodeNewGeometry').outputs['Random Per Island'] if isl else rnd(N); v=N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=obj(N),i1=N.n('ShaderNodeCombineXYZ',i0=N.math('MULTIPLY',u,17.),i1=N.math('MULTIPLY',u,7.)).outputs[0]).outputs[0]
    c=N.ramp(u,[(i/(len(cols)-1),x) for i,x in enumerate(cols)]); g=N.noise(v,70,5,.72); s=N.noise(v,14,4,.65)
    c=N.mix(N.ramp(g,[(.34,.6),(.50,0.)]),c,hexc('#35170f' if old else '#8a573a')); c=N.mix(N.ramp(s,[(.55,0.),(.75,.35 if old else .28)]),c,hexc('#c99a80' if old else '#ecc9a4'))
    if old:
        o=obj(N); z=N.n('ShaderNodeSeparateXYZ',i0=o).outputs[2]; L=N.noise(N.n('ShaderNodeMapping',Vector=o,Scale=(1,1,.35)).outputs[0],1.1,6,.68); c=N.mix(N.ramp(L,[(.42,0.),(.66,.80)]),c,hexc('#1d1411')); e=N.noise(N.n('ShaderNodeMapping',Vector=o,Scale=(1,1,.5)).outputs[0],1.9,7,.72); c=N.mix(N.math('MULTIPLY',N.ramp(e,[(.54,0.),(.70,.62)]),N.ramp(g,[(.3,.4),(.6,1.)])),c,hexc('#c3b3a4'))
    if old and isl: d=N.math('SUBTRACT',z,N.math('MULTIPLY',L,.9)); c=N.mix(N.ramp(d,[(.0,.62),(.55,0.)]),c,hexc('#241b16')); d=N.math('ADD',N.math('SUBTRACT',5.55,z),N.math('MULTIPLY',N.noise(N.n('ShaderNodeMapping',Vector=o,Scale=(4,4,.25)).outputs[0],1.6,4,.6),-1.3)); c=N.mix(N.ramp(d,[(.0,.7),(.35,0.)]),c,hexc('#1f1916'))
    link(N,c,p.inputs['Base Color']); link(N,N.math('ADD',.72,N.math('MULTIPLY',s,.22)),p.inputs['Roughness']); bump(N,p,N.math('ADD',g,N.math('MULTIPLY',s,1.3)),.7 if old else .45,.005); return m
def level(name,e):
    """수평기의 연두"""
    m=mat(name,'#a8d62a',.35); _,p=nt(m); p.inputs['Emission Color'].default_value=hexc('#a6e61e'); p.inputs['Emission Strength'].default_value=e*.62; return m
def birch(name,rot=(0,0,0),tone='#fbf4e8',val=1.0,sc=1.5,per=False,end=None):
    """자작나무 무늬목: 밝은 결에 짧은 갈색 점. per: 물체마다 결과 색이 조금씩 다르다"""
    m=mat(name,'#e8d3b0',.5); N,p=nt(m); v=obj(N); u=rnd(N) if per else None
    if per: v=N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=v,i1=N.n('ShaderNodeCombineXYZ',i0=N.math('MULTIPLY',u,31.),i1=N.math('MULTIPLY',u,57.),i2=N.math('MULTIPLY',u,83.)).outputs[0]).outputs[0]
    mp=N.n('ShaderNodeMapping',Vector=v,Scale=(1/sc,)*3,Rotation=rot).outputs[0]; T=PH+'tex/white_maple_veneer'
    def im(suf,cs): x=N.n('ShaderNodeTexImage',{'projection':'BOX','projection_blend':.1},Vector=mp); x.image=bpy.data.images.load(f'{T}_{suf}.jpg',check_existing=True); x.image.colorspace_settings.name=cs; return x.outputs[0]
    c=N.n('ShaderNodeHueSaturation',Saturation=.82,Value=val if not per else N.math('ADD',val-.20,N.math('MULTIPLY',N.math('FRACT',N.math('MULTIPLY',u,7.7)),.28)),Color=im('diff','sRGB')).outputs[0]; c=N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=1,i6=c,i7=hexc(tone)).outputs[2]
    fl=N.noise(N.n('ShaderNodeMapping',Vector=mp,Scale=(16,130,130)).outputs[0],1.,2,.5); c=N.mix(N.ramp(fl,[(.70,0.),(.78,.45)]),c,hexc('#8d5f38'))
    link(N,c,p.inputs['Base Color']); link(N,N.math('MULTIPLY',im('rough','Non-Color'),.8),p.inputs['Roughness']); bump(N,p,N.math('ADD',N.math('MULTIPLY',fl,.3),im('rough','Non-Color')),.15,.002); return m
def soften(n,col,f,ro,g):
    """사진 결의 대비를 낮춘다: 색은 col, 거칠기는 ro 쪽으로"""
    N,p=nt(M[n]); l=p.inputs['Base Color'].links[0].from_socket; link(N,N.mix(f,l,hexc(col)),p.inputs['Base Color']); l=p.inputs['Roughness'].links[0].from_socket; link(N,N.math('ADD',N.math('MULTIPLY',l,1-g),ro*g),p.inputs['Roughness'])
def kmats():
    pbr('krihs_conc','concrete_wall_008',2.7,tint='#fbf6ee',rough=1.,bump=.5,sat=.10,val=1.75); pbr('krihs_soft','brushed_concrete',2.4,tint='#fdf8f0',rough=1.05,bump=.25,sat=.08,val=2.35); pbr('krihs_floor','brushed_concrete',3.2,tint='#f5efe6',rough=.36,bump=.06,sat=.12,val=1.65); pbr('krihs_floor0','brushed_concrete',3.2,tint='#f5efe6',rough=.6,bump=.06,sat=.12,val=1.65); pbr('krihs_floor1','brushed_concrete',3.2,tint='#efe8de',rough=.46,bump=.10,sat=.12,val=1.35); pbr('krihs_pave','concrete_pavers',1.5,tint='#e6ddd2',rough=1.,bump=1.6,sat=.25,val=1.25); pbr('krihs_curb','brushed_concrete',1.4,tint='#e8e4dc',rough=1.3,bump=.8,sat=.1,val=1.7); pbr('krihs_char','brushed_concrete',2.6,tint='#b8a99b',rough=1.15,bump=.35,sat=.4,val=.42); pbr('krihs_old','concrete_floor_02',1.7,tint='#d8cfc3',rough=1.1,bump=1.4,sat=.35,val=1.25)
    soften('krihs_floor','#8f8a82',.62,.30,.6); soften('krihs_floor0','#8f8a82',.62,.40,.7); soften('krihs_floor1','#746f68',.6,.30,.6)
    birch('krihs_birch'); birch('krihs_bx',(0,0,TAU/4)); birch('krihs_house',(0,0,TAU/4),val=1.0,sc=.9,per=True); birch('krihs_roof',(0,0,TAU/4),'#e2bd8b',.98,.9,per=True); birch('krihs_gab',(0,0,TAU/4),'#6e543d',.52); birch('krihs_rod',(0,0,0),'#fff6e6',1.12,.8); birch('krihs_deck',(0,0,0),'#f6ecdc',.95,1.8)
    rammed('krihs_earth',['#86603f','#a27c56','#6b4a33','#b39470','#7a6a57','#8c6243','#bfa584'])
    m=mat('krihs_sand','#cdb797',.95); N,p=nt(m); v=obj(N); g=N.noise(v,170,3,.75); b=N.noise(v,1.1,5,.6); c=N.mix(b,hexc('#8c7456'),hexc('#b0997a')); c=N.mix(N.ramp(g,[(.36,.7),(.50,0.)]),c,hexc('#6f5740')); c=N.mix(N.ramp(g,[(.56,0.),(.72,.8)]),c,hexc('#f3e8d6')); link(N,c,p.inputs['Base Color']); bump(N,p,g,.5,.004)      # 마사토
    G=['#6d6964','#8d877f','#a59e93','#262322','#e4ddd0']; [stone(f'krihs_gr{i}',G if i%2 else ['#605b57','#7f7871','#988f84','#221f1d','#d9d0c2'],i+1) for i in range(5)]; [stone(f'krihs_ba{i}',['#3a3b3e','#4a4b4e','#5a5a5b','#202022','#77777a'],i+11,1.,1.) for i in range(3)]
    brick('krihs_brk',['#63382b','#7d4838','#8f5b48','#6f4133','#9c6b55','#54302a','#86503f']); brick('krihs_brkm',['#63382b','#7d4838','#8f5b48','#9c6b55'],False); brick('krihs_new',['#c99368','#d9ab82','#d09d73','#e0b78f','#c58d62'],False,False)
    m=mat('krihs_mort','#7d7064',.95); N,p=nt(m); v=obj(N); g=N.noise(v,60,5,.7); link(N,N.mix(g,hexc('#5b5148'),hexc('#a59a8b')),p.inputs['Base Color']); bump(N,p,g,.8,.006); mat('krihs_mortn','#d8cdbd',.95); mat('krihs_void','#0a0706',1.); mat('krihs_plaster','#20190f',1.)
    for n,c,r,q in(('stl','#c9cbcc',.26,1),('blk','#141414',.42,.5),('iron','#2a2826',.5,.6),('brs','#b99355',.28,1),('zinc','#8d9092',.42,.9)): mat('krihs_'+n,c,r,q)
    m=mat('krihs_bar','#b9bbbc',.24,1); N,p=nt(m); f=N.noise(N.n('ShaderNodeMapping',Vector=obj(N),Scale=(3,160,160)).outputs[0],1.,3); link(N,N.math('ADD',.18,N.math('MULTIPLY',f,.2)),p.inputs['Roughness'])
    level('krihs_line',2.6); level('krihs_line2',3.2); level('krihs_frame',.95); mat('krihs_lamp','#ffe9cf',.5,emit=6); mat('krihs_slot','#fff0dd',.5,emit=3.2); mat('krihs_down','#fff0dc',.5,emit=9); mat('krihs_ceil','#efe9df',.9); mat('krihs_cdk','#1a1815',.9); mat('krihs_paper','#efe8da',.8)
    m=mat('krihs_vial','#b6e02a',.06,trans=.55,coat=1); _,p=nt(m); p.inputs['Emission Color'].default_value=hexc('#a6e61e'); p.inputs['Emission Strength'].default_value=.9; mat('krihs_bub','#f6ffd8',.1,emit=1.6)
    m=mat('krihs_linen','#efe4d2',.95); N,p=nt(m); o_=[n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL'][0]; tl=N.n('ShaderNodeBsdfTranslucent',Color=hexc('#f2dfc2')); link(N,N.n('ShaderNodeMixShader',i0=.5,i1=p.outputs[0],i2=tl.outputs[0]).outputs[0],o_.inputs[0]); pbr('krihs_white','brushed_concrete',2.4,tint='#fdf9f2',rough=1.0,bump=.2,sat=.06,val=3.1); mat('krihs_terra','#b0714f',.85)
    glass('krihs_glass','#eef4ee',.03,.006,.02); [setattr(n.inputs[1],'default_value',.40) for n in M['krihs_glass'].node_tree.nodes if n.type=='MATH' and n.operation=='MULTIPLY' and abs(n.inputs[1].default_value-.85)<.01]
# ================= 형태 도구 =================
class NM:
    """넘파이로 모으는 메시(벽돌 수천 장, 집 수백 채)"""
    def __init__(s): s.V=[];s.F=[];s.M=[];s.ms=[];s.n=0
    def add(s,V,F,m):
        V=np.asarray(V,'f8').reshape(-1,3)
        if m not in s.ms: s.ms.append(m)
        s.V.append(V); s.F+=[tuple(int(i)+s.n for i in f) for f in F]; s.M+=[s.ms.index(m)]*len(F); s.n+=len(V)
    def many(s,V,F,m,P,A=None,S=None):
        """같은 틀을 여러 자리 P 에(각 A, 크기 S)"""
        V=np.asarray(V,'f8'); F=[tuple(f) for f in F]; k=len(V); P=np.asarray(P,'f8'); n=len(P); A=np.zeros(n) if A is None else np.asarray(A); S=np.ones((n,3)) if S is None else np.asarray(S); c,q=np.cos(A)[:,None],np.sin(A)[:,None]; W=V[None]*S[:,None]; X_=W[...,0]*c-W[...,1]*q; Y_=W[...,0]*q+W[...,1]*c; s.V.append((np.stack([X_,Y_,W[...,2]],-1)+P[:,None]).reshape(-1,3))
        if m not in s.ms: s.ms.append(m)
        for i in range(n): b=s.n+i*k; s.F+=[tuple(j+b for j in f) for f in F]
        s.M+=[s.ms.index(m)]*(n*len(F)); s.n+=n*k
    def obj(s,name,Fm,smooth=False,glow=False):
        me=bpy.data.meshes.new(name); me.from_pydata(np.concatenate(s.V).tolist(),[],s.F); [me.materials.append(M[m]) for m in s.ms]; me.polygons.foreach_set('material_index',s.M)
        if smooth: me.polygons.foreach_set('use_smooth',[True]*len(s.F)); me.set_sharp_from_angle(angle=math.radians(40))
        me.update(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.matrix_world=Fm
        if glow: o['lg']='glow'
        return o
def cham(d,c=.003):
    """모서리를 깎은 상자(꼭짓점 24, 면 26). 가운데가 원점"""
    h=np.array(d)/2; V=[];I_={}
    for x in(-1,1):
        for y in(-1,1):
            for z in(-1,1):
                for a in range(3): p=np.array([x,y,z])*(h-c); p[a]=(x,y,z)[a]*h[a]; I_[x,y,z,a]=len(V); V.append(p)
    F=[]
    for a in range(3):
        b,e=(a+1)%3,(a+2)%3
        for s in(-1,1):
            q=[]
            for u,w in((-1,-1),(1,-1),(1,1),(-1,1)): k=[0,0,0]; k[a]=s; k[b]=u; k[e]=w; q.append(I_[(*k,a)])
            F.append(q if s>0 else q[::-1])
        for u in(-1,1):
            for w in(-1,1):                                           # a 축을 따라가는 모서리
                k0=[0,0,0]; k0[a]=-1; k0[b]=u; k0[e]=w; k1=list(k0); k1[a]=1; f=[I_[(*k0,b)],I_[(*k1,b)],I_[(*k1,e)],I_[(*k0,e)]]; F.append(f if u*w>0 else f[::-1])
    for x in(-1,1):
        for y in(-1,1):
            for z in(-1,1): f=[I_[x,y,z,a] for a in range(3)]; F.append(f if x*y*z>0 else f[::-1])
    return np.array(V),F
def rounded(b,x0,x1,y0,y1,r,z0,z1,m,n=10):
    P=[(cx+r*math.cos(a+i*TAU/4/n),cy+r*math.sin(a+i*TAU/4/n)) for cx,cy,a in((x1-r,y1-r,0),(x0+r,y1-r,TAU/4),(x0+r,y0+r,TAU/2),(x1-r,y0+r,TAU*.75)) for i in range(n+1)]; b.prism(P,z0,z1,M[m])
def put(b,name,L=ID,bevel=0,smooth=True,glow=False):
    o=b.obj('krihs_'+name,bevel,smooth); o.matrix_world=CUR.F@L
    if glow: o['lg']='glow'
    return o
def mov(b,name,fn,bevel=0,smooth=True,glow=False): o=put(b,name,ID,bevel,smooth,glow); I.anim(o,'fn',fn); return o
def drive(name,f):
    o=bpy.data.objects.new('krihs_'+name,None); bpy.context.scene.collection.objects.link(o); I.anim(o,'fn',lambda t:(f(t),ID)[1])
CUR=None
def day(R,x,y,z,w,h,e,rot=None):
    """창에서 들어온 하늘빛(낮·새벽에만). rot: 방향 행렬"""
    for g,k,c in(('env_day',1,(.93,.97,1)),('env_dawn',.5,(1,.95,.9))):
        o=R.light(x,y,z,w,h,e*k,c); o['lg']=g
        if rot: o.matrix_world=R.F@T_((x,y,z))@rot
def wash(R,x,y,z,w,h,e,d,col=WARM):
    """방향 d 를 보는 전시용 면광원"""
    o=R.glow(x,y,z,w,h,e,col); o.matrix_world=R.F@T_((x,y,z))@Vector(d).to_track_quat('-Z','Y').to_matrix().to_4x4(); return o
def matte(o): o.visible_glossy=False; return o                       # 바닥과 유리에 등이 비치지 않게(움직임에 가려 깜빡이는 반사를 없앤다)
# ================= 몸체 =================
def shell_(R):
    b=R.mb(); w=R.mb(); g=R.mb(); c=R.mb(); E=R.END; X_=[0]+R.PX+[E]
    [b.b(x0,x1,0,YW,-.02,.02,M[("krihs_floor0","krihs_floor1","krihs_floor")[i]]) for i,(x0,x1) in enumerate(zip(X_,X_[1:]))]
    [b.b(x-.0025,x+.0025,0,YW,.0195,.0206,M['krihs_blk']) for x in np.arange(3,E,3.)]; [b.b(0,E,y-.0025,y+.0025,.0195,.0206,M['krihs_blk']) for y in(YC,YC-3,YC-6,YC-9,15.5)]      # 줄눈
    # 벽: 칸막이(두께 .4, 통로 문 11.7..14.9 x 3.0), 내벽, 끝벽. 전시 구역 쪽 앞면은 방마다 따로
    for i,x in enumerate(R.PX): w.b(x-.2,x+.2,0,DOOR[0],.0,H+.2,M['krihs_char' if i else 'krihs_soft']); w.b(x-.2,x+.2,DOOR[1],YW,0,3.3,M['krihs_soft']); w.b(x-.2,x+.2,DOOR[0],DOOR[1],2.86,3.3,M['krihs_soft'])
    w.b(0,E,YW,YW+.4,0,3.4,M['krihs_soft']); w.b(E,E+.3,0,YW,0,H+.2,M['krihs_char']); w.b(-.2,.02,0,YW,3.0,H+.2,M['krihs_soft']); w.b(-.2,.02,0,DOOR[0]-.05,0,3.0,M['krihs_soft']); [g.b(-.11,-.10,y0,y1,.05,3.0,M['krihs_glass']) for y0,y1 in((14.6,17.1),(17.1,YW))]; [w.b(-.14,-.06,y-.025,y+.025,0,3.0,M['krihs_iron']) for y in(11.4,14.6,17.1,YW-.03)]
    for x in R.PX:                                                     # 문틀: 자작 집성판
        for y in(DOOR[0],DOOR[1]-.05): b.b(x-.24,x+.24,y,y+.05,.02,2.86,M['krihs_birch'])
        b.b(x-.24,x+.24,DOOR[0],DOOR[1],2.81,2.87,M['krihs_birch'])
    # 지붕과 통로 위 막
    b.b(-.2,E+.3,-.6,YC+.1,H+.12,H+.3,M['krihs_cdk']); b.b(-.2,E+.3,YC+.02,YW+.4,3.42,3.5,M['krihs_cdk']); b.b(0,E,YC+.02,YC+.12,3.25,H+.2,M['krihs_soft'])
    # 통로 천장: 자작 널. 앞머리는 얇은 띠
    for x0,x1 in zip(X_,X_[1:]):
        x0+=.2 if x0 else 0; x1-=.2 if x1<E else 0; n=round((x1-x0)/2.4); d=(x1-x0)/n
        for i in range(n):
            for k in range(13): b.b(x0+i*d+.0025,x0+(i+1)*d-.0025,YC+k*(YW-YC)/13+(.0035 if k else 0),YC+(k+1)*(YW-YC)/13-.0035,3.2,3.23,M['krihs_birch'])
            x=x0+(i+.5)*d
            for y in(12.30,14.84,17.38): c.cyl((x,y,3.196),.042,.01,M['krihs_blk'],24); c.cyl((x,y,3.194),.030,.004,M['krihs_down'],20); R.light(x,y,3.17,.3,.3,17,WARM)
        b.b(x0,x1,YC-.02,YC+.02,3.17,3.44,M['krihs_birch'])
    for x in np.arange(3,E,6.): u=R.light(x,14.6,2.2,5.6,3.4,46,NEUT); u.matrix_world=R.F@T_((x,14.6,1.6))@RX(math.pi)
    R.out(b,'krihs_shell',.004); R.out(w,'krihs_wall',.004); R.out(c,'krihs_dl',0); R.out(g,'krihs_egl',0)
def windows(R):
    """국토연 외벽의 세로 날개를 안쪽까지 들인 깊은 창. SOLID 구간은 막힌 벽"""
    b=R.mb(); g=R.mb(); E=R.END; b.b(-.6,E+.6,-1.0,.0,-.45,.06,M['krihs_soft']); b.b(-.6,E+.6,-1.0,.05,H-.05,H+.5,M['krihs_soft']); b.b(-.4,E+.4,0,YW,-.45,-.02,M['r_dark'])
    for x0,x1 in WIN:
        n=round((x1-x0)/1.2); d=(x1-x0)/n
        for i in range(n+1): x=x0+i*d; b.b(x-.09,x+.09,-.9,FIN,.02,H,M['krihs_soft'])
        g.b(x0,x1,-.32,-.30,.06,H,M['krihs_glass']); [b.b(x0,x1,-.36,-.26,z-.03,z+.03,M['krihs_iron']) for z in(.09,3.2,H-.06)]
    xs=[-.4]+[q for w in WIN for q in w]+[E+.4]
    for x0,x1 in zip(xs[::2],xs[1::2]):
        if x1-x0>.1: b.b(x0,x1,-.9,.02,.0,H,M['krihs_soft'])
    R.out(b,'krihs_win',.006); R.out(g,'krihs_wgl',0)
WIN=[(.0,10.8),(18.6,26.4),(36.6,45.0)]; FIN=.75
def datum(R,seg,z=DAT):
    """연두 수평선. seg: (x0,y0,x1,y1) 벽 앞면을 따라가는 토막"""
    g=R.mb(); b=R.mb()
    for x0,y0,x1,y1 in seg:
        if abs(x1-x0)<1e-6: g.b(x0-.012,x0,y0,y1,z-.009,z+.009,M['krihs_line'])
        else: g.b(x0,x1,y0,y0+.012,z-.009,z+.009,M['krihs_line'])
    R.out(g,'krihs_datum',0,glow=True)
# ================= 0. 국토·지역정책: 균형 모빌 =================
C0=(10.3,6.0); ZB=dict(A=4.62,B=3.78,C=3.78,D=3.10,E=3.10,F=3.10,G=3.10); L5,S3=3.5,1.             # 큰 돌과 작은 돌의 무게 비
YAW=dict(A=1.011,B=.797,C=4.649,D=3.29,E=-.089,F=.411,G=4.81); HB=dict(A=1.0,B=.70,C=.70,D=.54,E=.54,F=.54,G=.54)       # 막대 방향, 걸이점이 막대보다 높은 정도
LOAD=dict(A=[(9.,-2.45,-2.45,'B'),(11.5,1.917,2.30,'C')],B=[(4.5,-1.45,-1.45,'D'),(4.5,1.45,1.80,'E')],C=[(4.5,-1.75,-1.75,'F'),(7.,1.125,1.36,'G')],D=[(L5,-.42,-.42,0),(S3,1.47,1.95,5)],E=[(L5,.40,.40,1),(S3,-1.40,-.85,6)],F=[(L5,-.42,-.42,2),(S3,1.47,1.95,7)],G=[(L5,-.80,-.80,3),(L5,.80,1.04,4)])      # (무게, 균형 자리, 처음 자리, 매달린 것)
SEQ0=dict(A=(.7,2.7),B=(2.0,3.9),C=(2.3,4.2),D=(3.4,5.0),E=(3.6,5.2),F=(3.8,5.4),G=(4.0,5.6))
def slide(k,t):
    """막대 k 의 추가 처음 자리(0)에서 균형 자리(1)로 옮겨 간 정도. 위 막대부터 차례로, 돌아올 때는 함께"""
    x=I.lt(t,ACT[0]); a,b=SEQ0[k]; return I.smooth((x-a)/(b-a))-I.smooth((x-7.5)/2.4)
_MC={}
def solve(t):
    """무게중심이 걸이점 바로 아래에 오는 기울기로 온 모빌의 자세를 푼다. beam → (걸이점, 기울기, [추 자리], [걸린 점]), stone → 중심"""
    x_=round(I.lt(t,ACT[0]),5)
    if _MC.get('t')==x_: return _MC['v']
    B={};S={}
    def go(k,ap):
        s=slide(k,t); x=[l[2]+(l[1]-l[2])*s for l in LOAD[k]]; X_=sum(l[0]*q for l,q in zip(LOAD[k],x))/sum(l[0] for l in LOAD[k]); f=math.atan(X_/HB[k]); m=T_(ap)@RZ(YAW[k])@RY(f)@T_((0,0,-HB[k])); P=[m@Vector((q,0,0)) for q in x]; B[k]=(m,f,x,P)
        for l,p in zip(LOAD[k],P):
            if isinstance(l[3],str): go(l[3],p-Vector((0,0,ZB[k]-ZB[l[3]]-HB[l[3]])))
            else: S[l[3]]=p-Vector((0,0,ZB[k]-DAT))
    go('A',Vector((*C0,ZB['A']+HB['A']))); _MC.update(t=x_,v=(B,S)); return B,S
def pebble(r,flat,seed,m,n=26):
    """강돌: 정육면체를 부풀린 공에 낮은 주파수로 굴곡을 준다"""
    b=NM(); V=[];F=[]; s=Vector((seed*7.3,seed*2.9,seed*5.1))
    for a in range(3):
        for q in(-1,1):
            k=len(V)
            for i in range(n+1):
                for j in range(n+1):
                    p=[0,0,0]; p[a]=q; p[(a+1)%3]=math.tan((i/n*2-1)*TAU/8); p[(a+2)%3]=math.tan((j/n*2-1)*TAU/8); v=Vector(p).normalized(); h=1+.23*noise.noise(v*.85+s)+.028*noise.noise(v*1.9+s)+.006*noise.noise(v*5+s); v=v*h; V.append((v.x*r*1.12,v.y*r*.92,v.z*r*flat))
            F+=[(k+i*(n+1)+j,k+(i+1)*(n+1)+j,k+(i+1)*(n+1)+j+1,k+i*(n+1)+j+1)[::q] for i in range(n) for j in range(n)]
    b.add(V,F,m); o=b.obj('krihs_peb',CUR.F,True); me=o.data
    import bmesh; q=bmesh.new(); q.from_mesh(me); bmesh.ops.remove_doubles(q,verts=q.verts,dist=1e-4); q.to_mesh(me); q.free(); [setattr(p,'use_smooth',True) for p in me.polygons]; return o,max(v[2] for v in V)
def mobile(R):
    r_=[.50,.46,.49,.50,.465,.325,.305,.33]
    for i in range(8):                                                 # 돌 + 돌에 박은 봉과 줄
        o,_=pebble(r_[i],.74 if i<5 else .76,i+3,f'krihs_gr{i}' if i<5 else f'krihs_ba{i-5}'); rot=RZ(i*1.3); o.data.transform(rot); o.name=f'krihs_stone{i}'; I.anim(o,'fn',lambda t,i=i:T_(solve(t)[1][i]))
        top=max(v.co.z for v in o.data.vertices if abs(v.co.x)<.03 and abs(v.co.y)<.03); k=next(k for k in LOAD for l in LOAD[k] if l[3]==i); L=ZB[k]-DAT; b=MB(); b.cyl((0,0,top-.03),.017,.16,M['krihs_stl'],14); b.cyl((0,0,top-.008),.05,.016,M['krihs_stl'],24); b.cyl((0,0,top+.12),.0055,L-top-.12-.06,M['krihs_blk'],8); mov(b,f'cord{i}',lambda t,i=i:T_(solve(t)[1][i]))
    for k in LOAD:
        x=[q for l in LOAD[k] for q in l[1:3]]; a,e=min(x)-.17,max(x)+.17; w=dict(A=.052,B=.041,C=.041).get(k,.033); v=min(HB[k]*1.0,e*.72,-a*.72) if k in 'ABC' else .34; b=MB(); n=14
        b.lathe((0,0,0),[(0,a),(w*.55,a),(w*.62,a+.01)]+[(w*(1-.36*abs(u)**2.2),(a+e)/2+(e-a)/2*u*.985) for u in np.linspace(-1,1,n)]+[(w*.62,e-.01),(w*.55,e),(0,e)],M['krihs_rod'],24); b.v=[(z,y,-x_) for x_,y,z in b.v]
        for s in(-1,1): b.rod((s*v,0,w*.4),(0,0,HB[k]),.0050 if k!='A' else .0065,M['krihs_blk'],8); b.cyl((s*v-.02,0,0),w*1.35,.04,M['krihs_blk'],20,axis=Vector((1,0,0)))
        b.cyl((0,0,HB[k]-.02),.012,.05,M['krihs_stl'],14)
        l=dict(A=.20,B=.155,C=.155).get(k,.125); g=l*.21; z=w+g+.006; b.cyl((-l,0,z),g,2*l,M['krihs_vial'],24,axis=Vector((1,0,0))); [b.cyl((s*l-.012*(s<0),0,z),g*1.22,.012,M['krihs_stl'],24,axis=Vector((1,0,0))) for s in(-1,1)]; [b.cyl((s*l*.36-.002,0,z),g*1.03,.004,M['krihs_blk'],24,axis=Vector((1,0,0))) for s in(-1,1)]; [b.b(s*l-.01,s*l+.01,-g*.5,g*.5,0,z-g*.6,M['krihs_stl']) for s in(-1,1)]
        mov(b,'beam'+k,lambda t,k=k:solve(t)[0][k][0])
        b=MB(); b.sph((0,0,0),g*.62,M['krihs_bub'],10); b.v=[(p[0]*1.9,p[1],p[2]) for p in b.v]; mov(b,'bub'+k,lambda t,k=k,l=l,z=z,g=g:(lambda q:q[0]@T_((-l*.62*math.sin(min(max(q[1]/.24,-1),1)*TAU/4),0,z+g*.40)))(solve(t)[0][k]),glow=True)       # 기울면 공기 방울이 높은 쪽으로 간다
        for i,l_ in enumerate(LOAD[k]):
            b=MB(); b.cyl((-.034,0,0),w*2.1,.068,M['krihs_blk'],28,axis=Vector((1,0,0))); [b.cyl((s*.036-.004,0,0),w*2.25,.008,M['krihs_stl'],28,axis=Vector((1,0,0))) for s in(-1,1)]; b.cyl((0,0,-w*2.1-.018),.009,.03,M['krihs_stl'],12)
            mov(b,f'run{k}{i}',lambda t,k=k,i=i:(lambda q:q[0]@T_((q[2][i],0,0)))(solve(t)[0][k]))
            if isinstance(l_[3],str): d=ZB[k]-ZB[l_[3]]-HB[l_[3]]; b=MB(); b.cyl((0,0,-d),.0060,d-.05,M['krihs_blk'],8); mov(b,f'link{l_[3]}',lambda t,k=k,i=i:T_(solve(t)[0][k][3][i]))
def bed(R,sun):
    """마사토 마당: 균형을 찾았을 때 돌 그림자가 떨어지는 자리마다 갈퀴 물결을 둘렀다"""
    cx,cy,RX,RY_=C0[0]-.15,C0[1]+.05,5.15,4.75; z0=.13; S=[Vector(p) for p in REST[1].values()]; P=[(sun+(s-sun)*((sun.z-z0)/(sun.z-s.z))) for s in(REST[1][i] for i in range(8))]; r0=[.57]*5+[.39]*3; Rm=[1.17]*5+[.84]*3; st=.017
    x=np.arange(cx-RX,cx+RX+st,st); y=np.arange(cy-RY_,cy+RY_+st,st); X_,Y_=np.meshgrid(x,y,indexing='ij'); e=((np.abs(X_-cx)/RX)**2.5+(np.abs(Y_-cy)/RY_)**2.5)**.4
    n=np.array((.80,.60)); u=X_*n[0]+Y_*n[1]; pit=.125; h=np.cos(u/pit*TAU); W=np.zeros_like(h); D=np.full_like(h,9.); K=np.zeros_like(h)
    for p,a,b in zip(P,r0,Rm): d=np.hypot(X_-p.x,Y_-p.y); q=(d-a)/(b-a); k=q<np.where(D<9,D,9); D=np.where(k,q,D); K=np.where(k,np.cos((d-b)/pit*TAU+np.pi),K)
    m=np.clip((1.03-D)/.03,0,1); h=h*(1-m)+K*m; h=np.where(D<0,h*np.clip(1+D*6,0,1),h); Z=z0+.023*(np.abs((h+1)/2)**.8*2-1)*np.clip((1-e)/.02,0,1); rng=np.random.default_rng(4); Z+=rng.normal(0,.0009,Z.shape); Z-=np.clip((e-.99)/.01,0,1)*.03
    b=NM(); a_,b_=X_.shape; idx=np.arange(a_*b_).reshape(a_,b_); ok=(e[:-1,:-1]<1)&(e[1:,1:]<1)&(e[1:,:-1]<1)&(e[:-1,1:]<1); F=np.stack([idx[:-1,:-1][ok],idx[1:,:-1][ok],idx[1:,1:][ok],idx[:-1,1:][ok]],1); used=np.unique(F); mp=np.zeros(a_*b_,'i8'); mp[used]=np.arange(len(used))
    me=bpy.data.meshes.new('krihs_bed'); V=np.stack([X_,Y_,Z],-1).reshape(-1,3)[used]; F=mp[F]; me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(len(F))*4); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me.update(calc_edges=True); me.materials.append(M['krihs_sand']); o=bpy.data.objects.new('krihs_bed',me); bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F
    b=MB(); E=lambda s,k=140:[(cx+(RX+s)*math.copysign(abs(math.cos(a))**.8,math.cos(a)),cy+(RY_+s)*math.copysign(abs(math.sin(a))**.8,math.sin(a))) for a in(TAU*i/k for i in range(k))]
    A,B=E(-.02),E(.11); k=len(A); vs=[(x,y,z) for Q,z in((A,.02),(A,.165),(B,.165),(B,.05),(E(.06),.02)) for x,y in Q]; b.add(vs,[(q*k+i,q*k+(i+1)%k,(q+1)*k+(i+1)%k,(q+1)*k+i)[::-1] for q in range(4) for i in range(k)],M['krihs_soft']); put(b,'bedrim',ID,.006)
def waffle(R,x0,x1,y0,y1,p,z0,z1,org):
    """흰 콘크리트 격자 천장. org: 격자 교차점이 지나는 자리"""
    b=R.mb(); g=R.mb(); w,t=.13,.10; xs=[x for x in np.arange(org[0]-p*20,org[0]+p*20,p) if x0-p<x<x1]; ys=[y for y in np.arange(org[1]-p*20,org[1]+p*20,p) if y0-p<y<y1]
    for i,x in enumerate(xs):
        for j,y in enumerate(ys):
            a,c,d,e=max(x,x0),min(x+p,x1),max(y,y0),min(y+p,y1); o=[(a,d),(c,d),(c,e),(a,e)]; q=[(a+w,d+w),(c-w,d+w),(c-w,e-w),(a+w,e-w)]
            if c-a<.45 or e-d<.45: b.add([(*v,z0) for v in o],[(3,2,1,0)],M['krihs_soft']); continue
            s=[(a+w+t,d+w+t),(c-w-t,d+w+t),(c-w-t,e-w-t),(a+w+t,e-w-t)]; b.add([(*v,z0) for v in o]+[(*v,z0) for v in q]+[(*v,z1) for v in s],[(k,4+k,4+(k+1)%4,(k+1)%4) for k in range(4)]+[(4+k,8+k,8+(k+1)%4,4+(k+1)%4) for k in range(4)]+[(8,11,10,9)],M['krihs_soft'])
            if (i+j)%2==0: m=((a+c)/2,(d+e)/2); g.cyl((*m,z1-.035),.075,.03,M['krihs_blk'],24); g.cyl((*m,z1-.04),.055,.006,M['krihs_down'],20)
    R.out(b,'krihs_waffle',.012); R.out(g,'krihs_wdl',0)
REST=None
def room1(R):
    global REST; F=R.F; REST=solve(I.T0+6.5); b=R.mb(); g=R.mb(); EX,EY=17.28,.72
    # 흙다짐벽 두 장이 모서리에서 만난다. 위는 천장과 떨어져 빛이 타고 내려온다
    b.b(EX,17.82,EY-.5,11.0,.02,5.25,M['krihs_earth']); b.b(10.86,EX,.2,EY,.02,5.25,M['krihs_earth']); b.b(17.6,17.82,11.0,DOOR[0],.02,H,M['krihs_soft']); b.b(10.8,17.8,-.1,.2,0,H+.1,M['krihs_soft'])
    datum(R,[(EX,EY,EX,11.0),(10.86,EY,EX,EY),(0.,FIN,10.86,FIN)]); waffle(R,0,16.7,-.0,YC,2.0,5.80,H+.04,C0); mobile(R)
    b.cyl((*C0,ZB['A']+HB['A']+.02),.006,5.81-ZB['A']-HB['A'],M['krihs_blk'],10); b.cyl((*C0,5.755),.08,.05,M['krihs_stl'],32)
    sun=Vector((C0[0]-.35,C0[1]+.3,5.66)); bed(R,sun)
    # 긴 걸상: 흰 콘크리트 받침에 자작 판
    for x in(2.6,4.6,6.6): b.b(x-.14,x+.14,1.55,1.95,.02,.38,M['krihs_soft'])
    b.b(2.0,7.2,1.48,2.02,.38,.44,M['krihs_birch'])
    R.out(b,'krihs_r1',.012)
    for q,e in(((C0[0]-.35,C0[1]+.3),900),): l=matte(R.spot((*q,5.66),(*q,.1),e*1.75,90,WARM)); l.data.spot_blend=.25
    for i in range(3): wash(R,EX-.42,2.3+i*3.3,6.0,.10,3.2,150,(.16,0,-1)); 
    for i in range(2): o=wash(R,12.5+i*3.2,EY+.42,6.0,3.1,.10,130,(0,-.16,-1))
    for y,k in((10.7,-1),(1.3,1)):                                     # 천장을 은은하게. 막대 그림자가 지지 않게 모빌보다 위에서 비춘다
        for lg,e in(('glow',34),('int',44)): u=wash(R,8.3,y,4.75,15.,.5,e,(0,k*1.0,.55),NEUT); u['lg']=lg
    R.spot((4.6,10.6,5.7),(9.8,6.2,2.2),110,40,WARM); R.spot((13.9,2.0,5.7),(9.8,6.2,2.6),260,42,NEUT)
    for x in(3.5,8.5): day(R,x,.9,3.2,4.4,5.4,330,RX(-TAU/4))
    day(R,8,6,5.75,12,9,40)
# ================= 1. 도시재생·정비: 고쳐지는 모퉁이 =================
BX,BY=26.0,7.05; BL,BW,BH_,JT=.240,.110,.076,.012; PU,CO=BL+JT,BH_+JT; ZG,ZU=.42,3.17; NG,NU=29,27; NX,NY=23,34      # 건물 모서리, 벽돌, 켜, 층
n_=lambda k:k*PU-JT; m_=lambda k:k*PU
OPEN={'Y':[(3,8,-9,23,0),(11,19,6,23,0),(23,29,6,23,0),(3,8,7,21,1),(12,18,7,21,1),(23,28,7,21,1)],'X':[(4,11,6,23,0),(15,20,6,23,0),(4,10,7,21,1),(15,20,7,21,1)]}      # (왼 켜 수, 오른 켜 수, 아래 켜, 위 켜, 층)
HURT=[('Y',2.38,1.55,17,1),('Y',5.28,1.95,16,2),('Y',2.55,4.35,19,3),('Y',5.15,3.95,15,4),('Y',.52,3.95,8,5),('X',.52,1.75,8,6),('X',3.25,1.35,14,7),('X',3.2,4.55,12,8),('X',.55,4.7,7,9)]      # 깨진 자리(면, 가로, 높이, 장 수). 모두 116장
SEQ1=dict(off1=(.6,1.3),off0=(.9,1.7),shut=(.6,2.0),down=(1.6,4.1),up=(4.3,9.1),on0=(9.1,10.0),on1=(9.7,10.6),open=(9.9,11.5))
def on(k,t): a,b=SEQ1[k]; return I.smooth((I.lt(t,ACT[1])-a)/(b-a))
ZT0,ZT1=.36,5.50
def string_z(t): return ZT1-(ZT1-ZT0)*(on('down',t)-on('up',t))
def when(k,z):
    """수평실이 높이 z 를 지나는 때"""
    a,b=SEQ1[k]; v=(z-ZT0)/(ZT1-ZT0); v=v if k=='up' else 1-v; lo,hi=0.,1.
    for _ in range(30): c=(lo+hi)/2; lo,hi=(c,hi) if I.smooth(c)<v else (lo,c)
    return a+(b-a)*lo
def zc(fl,k): return (ZU if fl else ZG)+k*CO
def at(f,u,d,z): return (BX+d,BY-u,z) if f=='X' else (BX+u,BY-d,z)       # 면 위 자리: 가로 u, 깊이 d(안쪽 +)
def slots():
    """벽돌 자리 전부: (면, 시작, 끝, 켜, 층). 문과 창, 인방 자리는 비운다"""
    o=[]
    for f,n in(('X',NX),('Y',NY)):
        for fl,N_ in((0,NG),(1,NU)):
            for k in range(N_):
                p=(k+fl)%2; first=(p==1) if f=='X' else (p==0); u=0. if first else BW+JT; cut=[]
                for a,b,k0,k1,l in OPEN[f]:
                    if l!=fl: continue
                    if k0<=k<k1: cut.append((n_(a),m_(b)))
                    elif k in(k1,k1+1): cut.append((n_(a)-.130,m_(b)+BW+JT))
                    elif k==k0-1: cut.append((n_(a),m_(b)))
                while u<n_(n)-.04:
                    S=[(u,min(u+BL,n_(n)))]; u+=PU
                    for a,b in cut: S=[q for s,e in S for q in((s,min(e,a)),(max(s,b),e)) if q[1]-q[0]>.045]
                    o+=[(f,s,e,k,fl) for s,e in S]
    return o
def hurt(S):
    """깨진 자리 116곳 고르기: 가운데에서 가까운 온장부터, 가장자리는 들쭉날쭉"""
    bad=[]; full=[s for s in S if s[2]-s[1]>BL-.002 and s[1]>.2]
    for f,u,z,n,sd in HURT:
        r=R_(sd); c=[(math.hypot(((s[1]+s[2])/2-u)/1.15,(zc(s[4],s[3])+BH_/2-z)/1.0)+r.uniform(-.09,.09),s) for s in full if s[0]==f and s not in bad and not any(l==s[4] and s[1]<m_(b)+.10 and s[2]>n_(a)-.10 for a,b,k0,k1,l in OPEN[f])]; c.sort(key=lambda q:q[0]); bad+=[s for _,s in c[:n]]
    return bad
def shard(seed,m='krihs_brkm'):
    """깨진 벽돌 조각"""
    r=R_(seed); import bmesh; b=bmesh.new(); L=BL*r.uniform(.42,.92); s=r.choice((-1,1)); bmesh.ops.create_cube(b,size=1.); bmesh.ops.subdivide_edges(b,edges=b.edges[:],cuts=7,use_grid_fill=True)
    for v in b.verts:
        x,y,z=v.co; q=(x*s+.5); e=1.-.16*(noise.noise(Vector((y*2.2,z*2.2,seed*3.7)))+.55*noise.noise(Vector((y*6,z*6,seed))))-.10; x_=min(q*1.,e) if q>.6 else q; n=.0045*noise.noise(Vector((x*9+seed,y*5,z*5))); chip=max(0,(abs(y)+abs(z)-.82))*.16*(.5+noise.noise(Vector((x*5+seed,2,1)))); v.co=((x_*L-BL/2)*s,y*(BW-.004)*(1-chip)+n,z*(BH_-.003)*(1-chip)+n)
    me=bpy.data.meshes.new('krihs_shard'); b.to_mesh(me); b.free(); me.materials.append(M[m]); [setattr(p,'use_smooth',False) for p in me.polygons]; return me
def building(R):
    F=R.F; S=slots(); bad=hurt(S); keep=set(bad); good=[s for s in S if s not in keep]; r=np.random.default_rng(5); assert len(bad)==116,len(bad)
    V,Fc=cham((1,1,1),.0); CV=np.sign(V); n=NM(); mo=NM()
    P=[];A=[];Z=[]
    for f,s,e,k,fl in good: j=r.normal(0,1,3); P.append(at(f,(s+e)/2,BW/2+.0016*j[0],zc(fl,k)+BH_/2)); A.append((TAU/4 if f=='X' else 0)+.0035*j[1]); Z.append((e-s,BW,BH_))
    P,A,Z=map(np.array,(P,A,Z)); C=.0035; n0=NM(); lens=np.round(Z[:,0],3)
    for l in np.unique(lens): q=lens==l; v,fc=cham((l,BW,BH_),C); n0.many(v,fc,'krihs_brk',P[q],A[q])
    n0.obj('krihs_wall0',F)
    Q=[(0,1,2,3)]                                                      # 줄눈: 성한 자리마다 한 칸(9 mm 들어감)
    vs=[];fs=[]
    for f,s,e,k,fl in good:
        z=zc(fl,k); q=[at(f,u,.009,w) for u,w in((s-JT,z-JT),(e+JT,z-JT),(e+JT,z+BH_+JT),(s-JT,z+BH_+JT))]; i=len(vs); vs+=q; fs.append((i,i+1,i+2,i+3) if f=='X' else (i+3,i+2,i+1,i))
    mo.add(vs,fs,'krihs_mort'); mo.obj('krihs_mortar',F)
    b=R.mb(); g=R.mb(); d=R.mb(); X1,Y1=BX+n_(NY),BY-n_(NX)
    def band(z0,z1,o,m='krihs_old',i=.12): b.b(BX-o,BX+i,Y1,BY+o,z0,z1,M[m]); b.b(BX+i,X1,BY-i,BY+o,z0,z1,M[m])
    door=OPEN['Y'][0]; a0,a1=n_(door[0]),m_(door[1])
    b.b(BX-.035,BX+.12,Y1,BY+.035,.10,ZG-JT,M['krihs_old']); b.b(BX+.12,BX+a0,BY-.12,BY+.035,.10,ZG-JT,M['krihs_old']); b.b(BX+a1,X1,BY-.12,BY+.035,.10,ZG-JT,M['krihs_old'])       # 밑돌
    band(zc(0,NG)-JT*.5,ZU-JT*.6,.045); band(zc(1,NU)-JT*.5,zc(1,NU)+.11,.07); band(zc(1,NU)+.11,zc(1,NU)+.125,.085,'krihs_zinc')
    d.b(BX+1.4,X1,Y1,BY-1.4,.02,ZU-.1,M['krihs_void']); d.b(BX+1.4,X1,Y1,BY-1.4,ZU+.02,5.5,M['krihs_void']); d.b(BX+.1,X1,Y1,BY-.1,5.52,5.6,M['krihs_void']); d.b(BX+.1,X1,Y1,BY-.1,ZU-.16,ZU-.02,M['krihs_void'])
    INR=[]
    for f in 'XY':
        for i,(a,c,k0,k1,fl) in enumerate(OPEN[f]):
            u0,u1=n_(a),m_(c); isd=k0<0; z0=.30 if isd else zc(fl,k0)-JT; z1=zc(fl,k1)-JT; q=lambda b_,U0,U1,D0,D1,Z0,Z1,m:(lambda p,s:b_.b(p[0],s[0],p[1],s[1],Z0,Z1,M[m]))(at(f,U0,D0,0),at(f,U1,D1,0))
            q(b,u0-.118,u1+.110,-.006,BW,z1+.004,z1+2*CO-.006,'krihs_old')                                  # 콘크리트 인방
            if not isd: q(b,u0+.002,u1-.002,-.055,BW+.02,z0-CO+.014,z0,'krihs_old')
            for s,e,p,w in((u0,u0+.045,z0,z1),(u1-.045,u1,z0,z1),(u0,u1,z1-.045,z1),(u0,u1,z0,z0+.045)): isd and w-p<.05 and p<.4 or q(b,s,e,.050,.105,p,w,'krihs_iron')      # 새 창틀
            D=1.25 if isd else .85; q(d,u0-.06,u1+.06,BW+.015,D,z0-.04,z0-.01,'krihs_deck'); q(d,u0-.06,u1+.06,D,D+.04,z0-.04,z1+.12,'krihs_room'); q(d,u0-.075,u0-.045,BW+.015,D,z0-.04,z1+.12,'krihs_room'); q(d,u1+.045,u1+.075,BW+.015,D,z0-.04,z1+.12,'krihs_room'); q(d,u0-.06,u1+.06,BW+.015,D,z1+.09,z1+.12,'krihs_room')      # 안쪽 방
            um=(u0+u1)/2; INR.append((f,um,u0,u1,z0,z1,fl,isd))
            if not isd:
                for t in range(1,3 if u1-u0>1.6 else 2): w=u0+(u1-u0)*t/(3 if u1-u0>1.6 else 2); q(b,w-.018,w+.018,.055,.10,z0,z1,'krihs_iron')
                if fl==0: q(b,u0,u1,.055,.10,z1-.44,z1-.41,'krihs_iron')
                q(g,u0+.03,u1-.03,.074,.080,z0+.03,z1-.03,'krihs_glass')
    # 보도와 디딤돌
    rounded(b,BX-1.55,X1+.0,Y1,BY+1.75,.9,.02,.125,'krihs_pave'); rounded(b,BX-1.70,X1+.0,Y1,BY+1.90,1.05,.02,.118,'krihs_curb'); b.b(BX+a0-.1,BX+a1+.1,BY-.1,BY+.42,.125,.285,M['krihs_curb'])
    R.out(b,'krihs_bld',.006); R.out(g,'krihs_bgl',0); R.out(d,'krihs_inn',0); return bad,INR,(a0,a1)
def lights1(R,INR):
    """창 안: 방마다 갓등과 선반. 층마다 불이 켜진다"""
    LT=[]; b=[R.mb(),R.mb()]; d=R.mb(); s=R.mb(); r=R_(3)
    for f,um,u0,u1,z0,z1,fl,isd in INR:
        w=u1-u0; q=lambda b_,U0,U1,D0,D1,Z0,Z1,m:(lambda p,e:b_.b(p[0],e[0],p[1],e[1],Z0,Z1,M[m]))(at(f,U0,D0,0),at(f,U1,D1,0)); D=1.25 if isd else .85
        p=at(f,um,D*.55,z1-.05); LT.append((fl,R.glow(*p,w*.55,.35,11 if isd else 13*w,(1,.74,.47),TAU/4 if f=='X' else 0)))
        for u in([um] if w<1.4 else [um-w*.26,um+w*.26]): c=at(f,u,.42,z1-.42); s.cyl((c[0],c[1],c[2]+.1),.004,.42,M['krihs_blk'],6); b[fl].sph(c,.085,M[f'krihs_bulb{fl}'],14)
        if not isd:
            for z in((z0+.35,z0+.78) if fl==0 else (z0+.32,)):
                q(d,u0-.04,u1+.04,D-.26,D-.01,z,z+.025,'krihs_birch'); u=u0+.08
                while u<u1-.1:
                    k=r.random(); h=r.uniform(.16,.27)
                    if k<.72: e=r.uniform(.022,.05); q(d,u,u+e,D-.22,D-.03,z+.025,z+.025+h,r.choice(['krihs_paper','krihs_new','krihs_paper','krihs_paper','krihs_iron'])); u+=e+.002
                    else: u+=r.uniform(.12,.3)
    cu=NM(); L_=[(q[0],q[2]+.03,q[2]+(q[3]-q[2])*.34,q[4]+.05,q[5]-.03) for q in INR if q[6]==1 and q[3]-q[2]>1.2]+[(q[0],q[3]-(q[3]-q[2])*.34,q[3]-.03,q[4]+.05,q[5]-.03) for q in INR if q[6]==1]
    for f_,s0,s1,za,zb in L_:
        n=40; U=np.linspace(s0,s1,n); dd=.17+.022*np.sin(np.arange(n)*1.25)+.008*np.sin(np.arange(n)*.53); P=np.array([at(f_,u,q,z) for z in(za,zb) for u,q in zip(U,dd)]); cu.add(P,[(i,i+1,n+i+1,n+i) for i in range(n-1)],'krihs_linen')
    cu.obj('krihs_curtain',R.F,True); hx,hy=at('Y',(n_(3)+m_(8))/2,0,0)[:2]
    q=lambda U0,U1,D0,D1,Z0,Z1,m:(lambda p,e:d.b(p[0],e[0],p[1],e[1],Z0,Z1,M[m]))(at('Y',U0,D0,0),at('Y',U1,D1,0)); a,c=n_(3),m_(8); q(a+.02,c-.02,1.21,1.245,.29,1.25,'krihs_birch'); q(a+.02,c-.02,1.17,1.245,1.25,1.29,'krihs_birch'); [q(a+.16+k*.2,a+.18+k*.2,1.13,1.21,1.72,1.74,'krihs_brs') for k in range(5)]; q(a+.06,c-.06,1.20,1.235,1.69,1.77,'krihs_deck'); q(a+.1,a+.52,1.02,1.20,.29,.62,'krihs_new')
    one('calathea_orbifolia_01',R.F,a+BX+.31,BY-1.08,.60,1.2,.9,1)
    for i in(0,1): o=R.out(b[i],f'krihs_bulbs{i}',0,True,glow=True)
    R.out(d,'krihs_shelf',.002); R.out(s,'krihs_flex',0); E=[l.data.energy for _,l in LT]; P=[nt(M[f'krihs_bulb{i}'])[1] for i in(0,1)]
    def f(t):
        v=(1-on('off0',t)+on('on0',t),1-on('off1',t)+on('on1',t))
        for (fl,l),e in zip(LT,E): l.data.energy=max(e*v[fl],1e-4)
        for p,x in zip(P,v): p.inputs['Emission Strength'].default_value=7.*x
    drive('lamps',f)
def bricks(R,bad):
    """새 벽돌 116장과 깨진 벽돌. 벽 두께 방향으로만 드나든다(제자리 구멍을 따라)"""
    v,fc=cham((BL,BW,BH_),.0025); n=NM(); n.add(v,fc,'krihs_new'); j=JT; q=[(-BL/2-j/2,BL/2+j/2,BH_/2,BH_/2+j/2),(-BL/2-j/2,BL/2+j/2,-BH_/2-j/2,-BH_/2),(-BL/2-j/2,-BL/2,-BH_/2,BH_/2),(BL/2,BL/2+j/2,-BH_/2,BH_/2)]
    for x0,x1,z0,z1 in q: w,c=cham((x1-x0,BW-.012,z1-z0),0.0008); n.add(w+np.array(((x0+x1)/2,.000,(z0+z1)/2)),c,'krihs_mortn')
    o0=n.obj('krihs_nb',ID); me=o0.data; bpy.data.objects.remove(o0); sh=[shard(i) for i in range(9)]; r=R_(12); order=sorted(range(116),key=lambda i:(bad[i][4],bad[i][3],bad[i][0],bad[i][1])); DEEP=.40; frag=set(r.sample(range(116),40)); cnt={}
    for i in order:
        f,s,e,k,fl=bad[i]; z=zc(fl,k)+BH_/2; c=(f,round(s/1.6),k,fl); m=cnt[c]=cnt.get(c,-1)+1; tu=when('up',z)+.02+.10*m; td=when('down',z)+.03*m; rot=RZ(TAU/4 if f=='X' else 0); G=T_(at(f,(s+e)/2,BW/2,z)); inn=Vector((1,0,0)) if f=='X' else Vector((0,-1,0))
        def new(t,G=G,rot=rot,inn=inn,tu=tu,td=td):
            x=I.lt(t,ACT[1]); q=I.smooth((x-td)/.55) if x<4.45 else 1-I.smooth((x-tu+.45)/.85); return OFF if q>.995 else T_(inn*DEEP*q)@G@rot
        o=bpy.data.objects.new(f'krihs_new{i}',me); bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F; I.anim(o,'fn',new)
        if i in frag:
            tilt=RZ(r.uniform(-.09,.09))@RX(r.uniform(-.05,.05))@RY(r.uniform(-.06,.06)); dy=Vector((0,0,-.003))+inn*r.uniform(-.012,.030)
            def old(t,G=G,rot=rot,inn=inn,tu=tu,td=td,tilt=tilt,dy=dy):
                x=I.lt(t,ACT[1]); q=1-I.smooth((x-td-.45)/.6) if x<4.45 else I.smooth((x-tu+1.15)/.6); return OFF if q>.995 else T_(inn*DEEP*q+dy)@G@rot@tilt
            o=bpy.data.objects.new(f'krihs_old{i}',r.choice(sh)); bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F; I.anim(o,'fn',old)
def room2(R):
    F=R.F; bad,INR,(a0,a1)=building(R); lights1(R,INR); bricks(R,bad); b=R.mb(); s=R.mb(); X1,Y1=BX+n_(NY),BY-n_(NX)
    # 기준대와 수평실
    PO=[(BX-.075,Y1+.10),(BX-.075,BY+.075),(X1-.10,BY+.075)]
    for x,y in PO: b.b(x-.014,x+.014,y-.014,y+.014,.125,5.86,M['krihs_stl']); b.b(x-.05,x+.05,y-.05,y+.05,.125,.135,M['krihs_blk'])
    q=MB(); [q.rod((*p,0),(*e,0),.0055,M['krihs_line2'],8) for p,e in zip(PO,PO[1:])]; mov(q,'string',lambda t:T_((0,0,string_z(t))),glow=True); q=MB(); [q.box((*p,0),(.046,.046,.05),M['krihs_blk']) for p in PO]; mov(q,'clamp',lambda t:T_((0,0,string_z(t))),.003)
    # 문: 자작 문짝, 먼 쪽에 경첩
    w=a1-a0-.10; h=2.444-.012-.045-.30; q=MB(); q.b(-w,0,-.022,.022,.012,h-.006,M['krihs_birch']); q.b(-w+.16,-.16,-.026,.026,.95,h-.17,M['krihs_iron']); q.b(-w+.18,-.18,-.0275,.0275,.97,h-.19,M['krihs_glass']); [q.rod((-w+.075,y,.80),(-w+.075,y,1.15),.011,M['krihs_brs'],12) for y in(-.06,.06)]; [q.rod((-w+.075,-.06,z),(-w+.075,.06,z),.007,M['krihs_brs'],8) for z in(.83,1.12)]
    mov(q,'door',lambda t:T_((BX+a1-.05,BY-.075,.30))@RZ(-1.42*(1-on('shut',t)+on('open',t))),.003)
    for x,h,k,v in((BX+5.15,.36,'anthurium_botany_01',1),(BX+5.62,.26,'calathea_orbifolia_01',3)): y=BY+.42; s.lathe((x,y,.125),[(.001,0),(h*.40,0),(h*.56,h*.98),(h*.60,h*.98),(h*.60,h*1.08),(h*.52,h*1.08),(h*.50,h*.92),(.001,h*.92)],M['krihs_terra'],40); s.cyl((x,y,.125+h*.90),h*.5,.01,M['trunk'],24); one(k,F,x,y,.125+h*.9,v,1.15,v)
    # 선홈통, 문패등, 걸상과 화분
    x=X1-.42; s.cyl((x,BY+.075,.18),.045,5.2,M['krihs_zinc'],24); [s.cyl((x,BY+.075,z),.052,.03,M['krihs_zinc'],24) for z in(.6,2.2,3.9,5.1)]; s.rod((x,BY+.075,.18),(x,BY+.22,.14),.045,M['krihs_zinc'],20)
    b.b(BX+2.9,BX+4.65,BY+.22,BY+.60,.53,.57,M['krihs_birch']); [b.b(BX+u-.03,BX+u+.03,BY+.24,BY+.58,.125,.53,M['krihs_iron']) for u in(3.15,4.4)]
    datum(R,[(35.8,.4,35.8,DOOR[0]),(18.2,FIN,26.4,FIN)]); b.b(26.4,35.8,-.1,.02,0,H,M['krihs_char']); b.b(18.2,35.8,0,YC,H-.02,H+.1,M['krihs_cdk'])
    # 천장 트랙과 조명
    for y in(2.6,9.4): b.b(18.6,35.4,y-.02,y+.02,5.96,6.0,M['krihs_blk'])
    TR=[((21.6,9.4),(25.98,5.4,3.6),1500,42),((23.8,10.6),(28.0,7.05,3.7),1900,44),((27.6,10.9),(31.6,7.05,3.4),1300,44),((21.2,4.0),(26,3.2,2.6),1000,46)]
    for (x,y),t,e,a in TR: p=Vector((x,y,5.8)); v=(Vector(t)-p).normalized(); s.cyl(tuple(p-v*.12),.055,.2,M['krihs_blk'],24,axis=v); s.cyl((x,y,5.8),.01,.18,M['krihs_blk'],8); R.spot(tuple(p+v*.1),t,e,a,WARM)
    R.spot((21.6,7.6,5.9),(22.2,8.6,0),330,96,WARM); R.spot((23.6,10.4,5.9),(25.4,10.4,0),240,84,WARM); wash(R,22.2,2.6,5.9,7.4,.3,130,(0,-.55,-1),NEUT); wash(R,30.5,9.9,5.9,8.,.2,60,(0,-.5,-1),WARM)
    R.out(b,'krihs_r2',.004); R.out(s,'krihs_r2s',0,True)
    wash(R,35.2,9.2,5.9,.12,4.0,70,(.2,0,-1)); R.light(26,8,5.8,10,5,190,NEUT); R.light(22,11,3.1,5,.6,40,WARM); day(R,22,.9,3.2,7.0,5.4,900,RX(-TAU/4)); day(R,24,9,5.8,9,5,240)
def mats2():
    for i in(0,1): m=mat(f'krihs_bulb{i}','#ffe2b8',.4); _,p=nt(m); p.inputs['Emission Color'].default_value=hexc('#ffd6a0'); p.inputs['Emission Strength'].default_value=7.
    mat('krihs_room','#e6d2b4',.9); mat('krihs_bk','#7d8a4a',.8); m=mat('krihs_hw','#ffdcae',.5); _,p=nt(m); p.inputs['Emission Color'].default_value=hexc('#ffc98a'); p.inputs['Emission Strength'].default_value=2.2
# ================= 2. 부동산시장정책: 집의 물결 =================
GX,GY=21,18; QX,QY=.45,.46; FX0,FY0=41.6,1.75; SL=np.array((.190,-.205)); Z0=.60                       # 집 수, 간격, 첫 자리, 판의 기울기, 앞 모서리 높이(지붕 밑)
PL=[(2,10),(5,2),(13,10)]; PN=6                                       # 누름틀: 덮는 집의 첫 줄(x, y). 하나가 여섯 줄씩. 0 번이 규제지역
def pbox(k): i,j=PL[k]; return FX0+(i-.5)*QX,FX0+(i+PN-.5)*QX,FY0+(j-.5)*QY,FY0+(j+PN-.5)*QY
def pmid(k): a,b,c,d=pbox(k); return (a+b)/2,(c+d)/2
def plane(x,y): return Z0+SL[0]*(x-FX0)+SL[1]*(y-(FY0+QY*(GY-1)))
def phase(t):
    """(한 구역을 누른 정도, 판 전체가 가라앉은 정도, 나머지 두 누름틀의 높이)"""
    k=I.lt(t,ACT[2]); S=I.smooth; return 1-S((k-1.6)/2.6)+S((k-8.9)/2.2),S((k-1.6)/2.6)-S((k-6.9)/1.9),.61-.89*(S((k-.7)/3.5)-S((k-6.7)/2.3))
def heave(x,y,t):
    """판에서 벗어난 높이(m): 눌린 구역은 내려가고 둘레는 가까울수록 부푼다(풍선효과). 셋이 함께 누르면 고르게 가라앉는다"""
    p,e,h=phase(t); a,b,c,d=pbox(0)
    if a<x<b and c<y<d: return -.52*p-.28*e
    q=math.hypot(max(a-x,0,x-b),max(c-y,0,y-d)); u,v=x-(a+b)/2,y-(c+d)/2; w=.5+.5*(u*.77-v*.64)/(math.hypot(u,v)+1e-6); z=.66*w*math.exp(-(max(q-.2,0)/1.35)**2)*p-.28*e          # 뒤쪽(보는 사람에게서 먼 쪽)이 더 부푼다
    return min([z]+[h for k in(1,2) for a,b,c,d in[pbox(k)] if a<x<b and c<y<d])
def press(k,t): p,e,h=phase(t); return h if k else -.52*p-.28*e
def room3(R):
    F=R.F; b=R.mb(); s=R.mb(); g=R.mb(); X1,Y1=FX0+QX*(GX-1),FY0+QY*(GY-1)
    # 집 한 쌍(깊이 방향으로 나란한 두 채) + 봉
    W,D,E,RZ_=.150,.180,.20,.175; h=MB(); win=MB(); BD=.0022
    for y in(-QY/2,QY/2): c=[(-W,0),(W,0),(W,E),(0,E+RZ_),(-W,E)]; h.add([(x,y+q*D,z) for q in(-1,1) for x,z in c],[(0,1,2,3,4),(9,8,7,6,5)]+[(i,5+i,5+(i+1)%5,(i+1)%5) for i in range(5)],M['krihs_house'])
    for y in(-QY/2,QY/2):
        n_=math.hypot(W,RZ_); ox,oz=RZ_/n_*.009,W/n_*.009
        for s_ in(-1,1): A_=(0,E+RZ_+.0005); B_=(s_*(W+.016),E-.016*RZ_/W+.0005); P_=[A_,B_,(B_[0]+s_*ox,B_[1]+oz),(0,A_[1]+.009*n_/W)]; h.add([(x,y+q*(D+.014),z) for q in(-1,1) for x,z in P_],[f[::s_] for f in((0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0))],M['krihs_roof'])
    o=h.obj('krihs_h',BD); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
    RM={}
    def rod(L):
        if L not in RM:
            r=MB(); [r.cyl((0,y,-L),.0048,L,M['krihs_stl'],10) for y in(-QY/2,QY/2)]; ro=r.obj('krihs_rod',0,True); RM[L]=ro.data; bpy.data.objects.remove(ro)
        return RM[L]
    def kid(o,name,me_):
        """봉과 줄: 따라 움직여도 눈에는 그대로라 움직이는 영역 계산(I.ANIM)에서 뺀다"""
        c=bpy.data.objects.new(name,me_); bpy.context.scene.collection.objects.link(c); c.parent=o; return c
    r=MB()
    for y in(-QY/2,QY/2): r.cyl((0,y,-.012),.022,.012,M['krihs_blk'],18); r.b(-.030,.030,y+D-.004,y+D+.0008,.062,.138,M['krihs_hw']); r.b(-W-.0008,-W+.004,y-.028,y+.028,.062,.138,M['krihs_hw'])
    [r.add([v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons if p.material_index==mi],M[mn_]) for mi,mn_ in enumerate(('krihs_house','krihs_roof'))]; ro=r.obj('krihs_pair',0,True); PAIR=ro.data; bpy.data.objects.remove(ro)
    TT=[I.T0+ACT[2]*k/48 for k in range(48)]
    for k in range(3):                                                 # 누름틀: 연두 테와 집 줄마다 지붕마루를 누르는 가는 봉, 천장에서 내려온 줄 넷
        a,c,d,e=pbox(k); u,v=pmid(k); CL=6.2-plane(u,v)+(.84 if not k else .28)-E-RZ_; f=lambda x,y:SL[0]*(x-u)+SL[1]*(y-v); q=NM(); zb=E+RZ_+.018; w=.024; h_=MB()
        def slab(n,x0,x1,y0,y1,z0,z1,m): n.add([(x-u,y-v,f(x,y)+z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
        [slab(q,a+w,c-w,y-.0045,y+.0045,zb-.004,zb+.005,'krihs_stl') for y in np.arange(d+QY/2,e,QY)]; [slab(q,*z,zb,zb+.026,'krihs_frame') for z in((a,c,d,d+w),(a,c,e-w,e),(a,a+w,d+w,e-w),(c-w,c,d+w,e-w))]
        for x,y in((a+.3,d+.3),(c-.3,d+.3),(a+.3,e-.3),(c-.3,e-.3)): h_.cyl((x-u,y-v,f(x,y)+zb+.018),.0042,CL,M['krihs_stl'],8); h_.cyl((x-u,y-v,f(x,y)+zb+.018),.030,.022,M['krihs_stl'],24)
        fn=lambda t,k=k,u=u,v=v:T_((u,v,plane(u,v)+press(k,t)))
        o=q.obj(f'krihs_plate{k}',F); o['lg']='glow'; I.anim(o,'fn',fn); w_=h_.obj('krihs_wire',0,True); wm=w_.data; bpy.data.objects.remove(w_); kid(o,f'krihs_wire{k}',wm)
    for i in range(GX):
        for j in range(0,GY,2):
            x,y=FX0+i*QX,FY0+j*QY+QY/2; hi=plane(x,y)+max(heave(x,y,t) for t in TT); o=bpy.data.objects.new(f'krihs_house{i}_{j}',PAIR); kid(o,f'krihs_leg{i}_{j}',rod(round(math.ceil((hi-.18)/.15)*.15,3))); bpy.context.scene.collection.objects.link(o); o.matrix_world=F; o['lg']='glow'; I.anim(o,'fn',lambda t,x=x,y=y:T_((x,y,plane(x,y)+heave(x,y,t))))
    # 받침: 흰 콘크리트 판, 봉이 지나는 구멍마다 검은 고리
    a,c,d,e=FX0-.55,X1+.55,FY0-.55,FY0+QY*(GY-1)+.55; b.b(a+.08,c-.08,d+.08,e-.08,.02,.07,M['krihs_blk']); b.b(a,c,d,e,.07,.24,M['krihs_white'])
    for i in range(GX):
        for j in range(GY): s.cyl((FX0+i*QX,FY0+j*QY,.238),.013,.005,M['krihs_blk'],14)
    # 박공 천장
    YR,ZR,ZE=5.7,6.15,3.75; n=round((53.9-36.2)/1.2)
    for i in range(n):
        x0,x1=36.2+i*17.7/n+.006,36.2+(i+1)*17.7/n-.006
        for (y0,z0),(y1,z1) in(((.02,ZE),(YR,ZR)),((YR,ZR),(YC,ZE))): b.add([(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1),(x0,y0,z0+.04),(x1,y0,z0+.04),(x1,y1,z1+.04),(x0,y1,z1+.04)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],M['krihs_gab'])
    b.b(36.2,53.9,.0,YC,ZR+.02,ZR+.1,M['krihs_cdk']); b.b(36.2,54,YC-.02,YC+.03,3.2,ZE+.06,M['krihs_birch']); b.b(45.0,54,-.1,.02,0,H,M['krihs_soft'])
    datum(R,[(54.,.02,54.,YW),(36.2,FIN,45.0,FIN),(45.0,.02,54,.02)])
    R.out(b,'krihs_r3',.005); R.out(s,'krihs_r3s',0)
    matte(R.spot((39.4,1.3,3.7),(45.6,5.6,1.5),1500,70,NEUT)); matte(R.spot((52.8,1.2,5.0),(46.0,5.8,1.6),2300,66,NEUT)); R.spot((41.0,10.8,3.6),(44.6,6.6,1.6),420,70,WARM)
    R.spot((38.8,9.6,4.1),(43.2,7.6,1.0),620,58,NEUT); R.light(47,5.7,5.6,9,3,40,NEUT); [setattr(R.light(x,5.7,3.4,4,5,60,NEUT),'matrix_world',F@T_((x,5.7,3.6))@RX(math.pi)) for x in(40,46,51)]
    day(R,40.6,.9,2.2,7.0,3.6,520,RX(-TAU/4)); wash(R,45,1.0,3.2,16.,.15,90,(0,.6,1),NEUT); day(R,46,6,5.5,10,4,60); wash(R,53.4,5.6,3.7,.12,8,60,(.25,0,-1))
# ================= 통로 왼쪽 =================
def side(R):
    """통로 안쪽 벽: 낮은 자작 수납장과 걸상"""
    b=R.mb(); X_=[.4,17.6,18.4,35.6,36.4,53.6]
    for x0,x1 in zip(X_[::2],X_[1::2]):
        b.b(x0+.6,x1-.6,YW-.46,YW-.02,.10,.72,M['krihs_birch']); b.b(x0+.7,x1-.7,YW-.42,YW-.02,.02,.10,M['krihs_blk'])
        for x in np.arange(x0+1.8,x1-.7,1.2): b.b(x-.003,x+.003,YW-.463,YW-.45,.12,.70,M['krihs_blk'])
    r=R_(6); q=R.mb()
    for i in range(9): x=3.2+i*1.42; h=r.uniform(.22,.42); q.cyl((x,YW-.24,.72),.085,h,M['krihs_earth'],40)                       # 흙다짐 시료
    for i in range(7):
        x=21.2+i*1.9
        for k in range(1+i%4): b.box((x+r.uniform(-.01,.01),YW-.24,.72+.039+k*.079),(BL,BW,BH_),M[['krihs_brkm','krihs_new'][(i+k)%2]],r.uniform(-.12,.12))
    for i in range(11): x=39.2+i*1.22; b.add([(x+a,YW-.24+c*.15,z) for c in(-1,1) for a,z in((-.12,.72),(.12,.72),(.12,.90),(0,1.04),(-.12,.90))],[(0,1,2,3,4),(9,8,7,6,5)]+[(k,5+k,5+(k+1)%5,(k+1)%5) for k in range(5)],M['krihs_birch'])
    R.out(q,'krihs_core',.002,True); datum(R,[(0.,YW-.012,54.,YW-.012)]); R.out(b,'krihs_side',.004)
def hold(R,k,old):
    """방 k 의 동작은 카메라가 그 방에 있을 때만(문 너머로 보이는 방은 쉬는 자세)"""
    Fi=R.F.inverted(); cam=lambda:bpy.context.scene.camera; here=lambda:cam() is not None and sum((Fi@cam().location).x>x for x in R.PX)==k
    for q in set(I.ANIM)-old: kind,B,a=I.ANIM[q]; I.ANIM[q]=(kind,B,(lambda t,g=a[0]:g(t if here() else I.T0),))
def build(R):
    global CUR; CUR=R; kmats(); mats2(); shell_(R); side(R)
    for k,f in enumerate((room1,room2,room3)): n=set(I.ANIM); f(R); hold(R,k,n)
