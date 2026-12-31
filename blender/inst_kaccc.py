"""국가기후위기적응센터(한국환경연구원 별관, 5층). 기후적응정책실: 막아 선 바다 / 기후적응협력실: 그늘 아래. 배치와 사물은 창작.
색과 길이에 쓴 실제 자료(data/annex/kaccc_climate.json): 전지구 기온 편차 NASA GISTEMP v4, 해수면 PSMSL, 폭염일수 기상청 기상자료개방포털.
소파블록이 쌓인 자리(data/annex/kaccc_tetra.json)는 강체 계산 결과다. 층 좌표: x=0 들어오는 유리, y=0 창, y=19.6 내벽. 그림은 tex_kaccc.py
낮에만 드는 자연광은 daylight() 로 놓는다(조명 그룹 env_day). R.light 는 새벽·낮의 실내등, R.glow 는 밤에도 남는 전시 조명"""
from real import *
import json
from mathutils import Quaternion
TAU=2*math.pi; T4=Matrix.Translation; RZ=lambda a:Matrix.Rotation(a,4,'Z'); rad=math.radians
ACT={0:8,1:8}              # 둘 다 8초에 꼭 맞아 이을 것이 없다(cross.py 를 쓰지 않는다)
LABS=[('policy',(3.7,12.3,1.55),(9.9,6.5,1.62),23),('coop',(20.3,12.9,1.62),(28.6,5.9,1.62),20)]
DATA=json.load(open(ROOT+'/data/annex/kaccc_climate.json'))
# ================================================================== 재질
PER8,PER1=[],[]                # 매 장 값을 넣어 줄 재질의 값: 방 2, 방 1
def per(N,f,L=None):
    """재질을 움직이는 값 f(t). 재질을 따라가는 드라이버는 렌더할 때 갱신되지 않아 멈춰 있으므로, 보이지 않는 물체의 동작(clock)이 직접 넣는다. f(5)는 정지 화면의 값"""
    v=N.n('ShaderNodeValue'); v.outputs[0].default_value=f(5.); (PER8 if L is None else L).append((N.t,v.name,f)); return v.outputs[0]
def orb(N,v,w,sp):
    """방 1 의 물결 무늬를 8초에 꼭 맞춘다: 잡음 속을 (W, z) 로 원을 그리며 지나가 제자리로 돌아온다. w=정지 화면의 W, sp=무늬가 바뀌는 빠르기 → (좌표, W)"""
    q=sp*8/TAU; W8=TAU/8; z=per(N,lambda t:.45*q*(1-math.cos(W8*(t-5))),PER1); return N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=v,i1=N.n('ShaderNodeCombineXYZ',i2=z).outputs[0]).outputs[0],per(N,lambda t:w+q*math.sin(W8*(t-5)),PER1)
def metal(name,col,rough=.3,var=.14,sc=9,met=1.,coat=0,stretch=(1,1,1)):
    """거칠기와 색이 얼룩진 금속·도장면(고르게 매끈하면 점토처럼 보인다)"""
    if name in M: return M[name]
    m=mat(name,col,rough,met,coat=coat); N,p=nt(m); v=N.n('ShaderNodeMapping',Vector=N.n('ShaderNodeTexCoord').outputs['Object'],Scale=stretch).outputs[0]; a=N.noise(v,sc,6,.62); b=N.noise(v,sc*7,4,.6); q=N.math('ADD',N.math('MULTIPLY',a,.7),N.math('MULTIPLY',b,.3))
    N.t.links.new(N.math('ADD',rough-var/2,N.math('MULTIPLY',q,var)),p.inputs['Roughness']); c=hexc(col); N.t.links.new(N.mix(a,tuple(x*.78 for x in c[:3])+(1,),tuple(min(1,x*1.15) for x in c[:3])+(1,)),p.inputs['Base Color']); return m
def clear(name,tint,refl,k):
    """저반사 전시 유리. refl=k=0 이면 반사가 없다(밝은 창이 몇 화소에만 튀어 흰 점으로 남는 것을 막는다)"""
    m=bpy.data.materials.new(name); M[name]=m; m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T)
    if not refl and not k: N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeBsdfTransparent',Color=hexc(tint)).outputs[0]); return m
    f=N.math('ADD',N.math('MULTIPLY',N.math('POWER',N.n('ShaderNodeLayerWeight',Blend=.2).outputs['Facing'],4),k),refl)
    N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeMixShader',i0=f,i1=N.n('ShaderNodeBsdfTransparent',Color=hexc(tint)).outputs[0],i2=N.n('ShaderNodeBsdfGlossy',Color=(.92,.97,1,1),Roughness=.0).outputs[0]).outputs[0]); return m
def vcol(name,e,base=.12,rough=.3,coat=0,sweep=None):
    """정점 색으로 빛나는 재질. sweep=(세기, 값): UV x 를 따라 밝은 물결이 훑는다"""
    m=mat(name,'#000000',rough,coat=coat); N,p=nt(m); c=N.n('ShaderNodeVertexColor',{'layer_name':'Col'}).outputs[0]; N.t.links.new(c,p.inputs['Emission Color']); N.t.links.new(N.n('ShaderNodeHueSaturation',Value=base,Color=c).outputs[0],p.inputs['Base Color']); p.inputs['Emission Strength'].default_value=e
    if sweep:
        u=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]).outputs[0]; f=N.math('FRACT',N.math('SUBTRACT',N.math('ADD',N.math('MULTIPLY',u,.8),.35),sweep[1](N))); q=N.math('POWER',f,9); N.t.links.new(N.math('MULTIPLY',e,N.math('ADD',.92,N.math('MULTIPLY',q,sweep[0]))),p.inputs['Emission Strength'])
    return m
def near_dim(name,dist,k):
    """가까운 물 표면에 비친 모습만 어둡게(잔물결에 점점이 부서져 보이는 것을 막는다). 바닥 반사는 그대로"""
    N,p=nt(M[name]); lp=N.n('ShaderNodeLightPath'); e=p.inputs['Emission Strength']; v=e.links[0].from_socket if e.links else e.default_value; g=N.math('MULTIPLY',N.math('MAXIMUM',lp.outputs['Is Glossy Ray'],lp.outputs['Is Transmission Ray']),N.math('LESS_THAN',lp.outputs['Ray Length'],dist)); N.t.links.new(N.math('MULTIPLY',v,N.math('SUBTRACT',1,N.math('MULTIPLY',g,1-k))),e)
def web(N,v,t,s,w):
    """물결 그물 빛(움직이는 보로노이 두 겹). 0..1"""
    n=N.n('ShaderNodeTexNoise',{'noise_dimensions':'4D'},Vector=v,W=t,Scale=s*.35,Detail=2.).outputs[1]; d=N.n('ShaderNodeVectorMath',{'operation':'MULTIPLY'},i0=n,i1=(1.6/s,)*3).outputs[0]; d=N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=v,i1=d).outputs[0]; o=None
    for k,h in((1.,0.),(1.37,3.1)):
        x=N.n('ShaderNodeTexVoronoi',{'voronoi_dimensions':'4D','feature':'DISTANCE_TO_EDGE'},Vector=d,W=N.math('ADD',N.math('MULTIPLY',t,.45*k),h),Scale=s*k).outputs[0]; y=N.math('POWER',N.math('SUBTRACT',1,N.math('MINIMUM',N.math('DIVIDE',x,w),1)),2.6); o=y if o is None else N.math('MAXIMUM',o,N.math('MULTIPLY',y,.75))
    return o
def under(m,e=.5,col='#9ffff0',s=3.4):
    """물속 물체에 물결 그물 빛을 더한다(굴절 광선을 쫓지 않는 대신)"""
    N,p=nt(m); g=N.n('ShaderNodeTexCoord').outputs['Object']; q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeNewGeometry').outputs['Normal'])
    w=web(N,*orb(N,g,2.75,.5),s,.10); N.t.links.new(N.math('MULTIPLY',N.math('MULTIPLY',w,N.math('MAXIMUM',N.math('SUBTRACT',N.math('MULTIPLY',q.outputs[2],1.1),.1),0)),e),p.inputs['Emission Strength']); p.inputs['Emission Color'].default_value=hexc(col); return m
def water(name,bump=0,foam=False,vol=True):
    """물: 눈에는 진짜 굴절, 그림자·간접광에는 투명(물속이 어둡게 죽지 않게). 부피는 흡수+옅은 자체광(산란 흉내)"""
    m=bpy.data.materials.new(name); M[name]=m; m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); lp=N.n('ShaderNodeLightPath'); f=N.math('MAXIMUM',lp.outputs['Is Shadow Ray'],lp.outputs['Is Diffuse Ray']); kw={}
    if bump:
        v,t=orb(N,N.n('ShaderNodeTexCoord').outputs['Object'],2.5,.15); h=N.math('ADD',N.n('ShaderNodeTexNoise',{'noise_dimensions':'4D'},Vector=v,W=t,Scale=7.,Detail=4.,Roughness=.55).outputs[0],N.math('MULTIPLY',N.n('ShaderNodeTexNoise',{'noise_dimensions':'4D'},Vector=v,W=N.math('MULTIPLY',t,1.7),Scale=15.,Detail=2.).outputs[0],.30)); kw=dict(Normal=N.n('ShaderNodeBump',Strength=bump,Distance=.045,Height=h).outputs[0])
    g=N.n('ShaderNodeBsdfGlass',Color=(1,1,1,1),Roughness=0.,IOR=1.33,**kw).outputs[0]
    if not bump: q=N.n('ShaderNodeNewGeometry'); d=N.math('ABSOLUTE',N.n('ShaderNodeVectorMath',{'operation':'DOT_PRODUCT'},i0=q.outputs['Normal'],i1=q.outputs['Incoming']).outputs['Value']); g=N.n('ShaderNodeMixShader',i0=N.math('MULTIPLY',q.outputs['Backfacing'],N.math('LESS_THAN',d,.69)),i1=N.n('ShaderNodeBsdfRefraction',Color=(1,1,1,1),Roughness=0.,IOR=1.33).outputs[0],i2=g).outputs[0]      # 유리에 닿은 물 옆면: 방의 선조명이 2% 쯤 비쳐 점선으로 남지 않게 굴절만 하고, 안에서 비스듬히 닿을 때만 전반사한다
    s=N.n('ShaderNodeMixShader',i0=f,i1=g,i2=N.n('ShaderNodeBsdfTransparent',Color=(.95,1,1,1)).outputs[0]).outputs[0]
    if foam:
        a=N.n('ShaderNodeVertexColor',{'layer_name':'Col'}).outputs[0]; a=N.n('ShaderNodeSeparateColor',i0=a).outputs[0]; n=N.n('ShaderNodeTexNoise',{'noise_dimensions':'4D'},Vector=v,W=N.math('MULTIPLY',t,.6),Scale=6.5,Detail=6.,Roughness=.55).outputs[0]
        c=N.n('ShaderNodeTexVoronoi',{'voronoi_dimensions':'4D','feature':'DISTANCE_TO_EDGE'},Vector=N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=v,i1=N.n('ShaderNodeVectorMath',{'operation':'MULTIPLY'},i0=N.n('ShaderNodeTexNoise',Vector=v,Scale=9.,Detail=3.).outputs[1],i1=(.12,.12,.12)).outputs[0]).outputs[0],W=t,Scale=16.).outputs[0]; lace=N.math('SUBTRACT',1,N.math('MINIMUM',N.math('DIVIDE',c,.35),1))
        q=N.math('ADD',N.math('ADD',N.math('MULTIPLY',a,1.25),N.math('MULTIPLY',N.math('SUBTRACT',n,.5),2.1)),N.math('MULTIPLY',N.math('SUBTRACT',lace,.55),.5)); q=N.math('MULTIPLY',N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},i0=q,i1=.50,i2=1.32).outputs[0],.96)
        w=N.n('ShaderNodeBsdfPrincipled',Base_Color=(.93,.98,1,1),Roughness=.55,Emission_Color=hexc('#bff4f2'),Emission_Strength=.10); w.inputs['Subsurface Weight'].default_value=.0; tl=N.n('ShaderNodeBsdfTranslucent',Color=(.8,.97,1,1)); wx=N.n('ShaderNodeMixShader',i0=.35,i1=w.outputs[0],i2=tl.outputs[0]).outputs[0]; s=N.n('ShaderNodeMixShader',i0=q,i1=s,i2=wx).outputs[0]
    o=N.n('ShaderNodeOutputMaterial',Surface=s)
    if vol: ab=N.n('ShaderNodeVolumeAbsorption',Color=hexc('#58d6cf'),Density=.62); em=N.n('ShaderNodeEmission',Color=hexc('#0fa6a8'),Strength=.085); T.links.new(N.n('ShaderNodeAddShader',i0=ab.outputs[0],i1=em.outputs[0]).outputs[0],o.inputs['Volume'])
    return m
def paint(name,col,dirt='#5a2a08',rough=.36):
    """도장 강판: 모서리 닳음, 흘러내린 물때, 미세 요철"""
    m=mat(name,col,rough,coat=.35); N,p=nt(m); v=N.n('ShaderNodeTexCoord').outputs['Object']; st=N.noise(N.n('ShaderNodeMapping',Vector=v,Scale=(9,9,.9)).outputs[0],3.2,6,.66); a=N.noise(v,5,8,.7); e=N.n('ShaderNodeBevel',{'samples':4},Radius=.012); g=N.n('ShaderNodeNewGeometry'); ed=N.math('SUBTRACT',1,N.n('ShaderNodeVectorMath',{'operation':'DOT_PRODUCT'},i0=e.outputs[0],i1=g.outputs['Normal']).outputs['Value'])
    w=N.math('MINIMUM',N.math('MAXIMUM',N.math('MULTIPLY',N.math('SUBTRACT',N.math('ADD',N.math('MULTIPLY',ed,2.2),N.math('MULTIPLY',a,.8)),.62),6),0),1); s=N.math('MINIMUM',N.math('MAXIMUM',N.math('MULTIPLY',N.math('SUBTRACT',st,.52),2.2),0),.55)
    c=N.mix(s,N.mix(a,tuple(x*.86 for x in hexc(col)[:3])+(1,),hexc(col)),hexc(dirt)); N.t.links.new(N.mix(w,c,hexc('#8d8f8e')),p.inputs['Base Color']); N.t.links.new(N.math('MULTIPLY',w,.8),p.inputs['Metallic']); N.t.links.new(N.math('ADD',rough-.06,N.math('MULTIPLY',a,.2)),p.inputs['Roughness']); N.t.links.new(N.n('ShaderNodeBump',Strength=.12,Distance=.004,Height=a).outputs[0],p.inputs['Normal']); return m
def windows(name,lit=.45,e=2.6,fl=0,fh=.028):
    """작은 창 한 장마다 켜짐·색온도가 다르다(섬별 난수 + 건물별 난수)"""
    m=mat(name,'#0b1720',.07,coat=.6); N,p=nt(m); r=N.math('FRACT',N.math('ADD',N.math('MULTIPLY',N.n('ShaderNodeNewGeometry').outputs['Random Per Island'],37.7),N.math('MULTIPLY',N.n('ShaderNodeObjectInfo').outputs['Random'],7.3))); k=N.math('FRACT',N.math('MULTIPLY',r,91.7))
    if fl: z=N.math('FLOOR',N.math('DIVIDE',N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']).outputs[2],fh)); r=N.math('ADD',N.math('MULTIPLY',r,1-fl),N.math('MULTIPLY',N.n('ShaderNodeTexWhiteNoise',{'noise_dimensions':'2D'},Vector=N.n('ShaderNodeCombineXYZ',i0=z,i1=N.math('MULTIPLY',N.n('ShaderNodeObjectInfo').outputs['Random'],50)).outputs[0]).outputs[0],fl))
    on=N.math('LESS_THAN',r,lit)
    N.t.links.new(N.ramp(k,[(0,'#ff8a2a'),(.5,'#ffb45e'),(.86,'#ffd9a2'),(1,'#cfe4ff')]),p.inputs['Emission Color']); N.t.links.new(N.math('MULTIPLY',on,N.math('ADD',e*.30,N.math('MULTIPLY',N.math('POWER',k,2),e*.9))),p.inputs['Emission Strength']); return m
def mats1():
    pbr('kaccc_floor','granite_tile',2.4,rough=.34,bump=.10,val=.36,sat=.25,coat=.25); pbr('kaccc_walk','brushed_concrete',2.8,rough=.34,bump=.12,val=.50,sat=.15,coat=.3); pbr('kaccc_wall','brushed_concrete',3.0,rough=.8,bump=.6,val=.66,sat=.12,tint='#d2dce0'); pbr('kaccc_conc','concrete_wall_008',1.1,bump=.8,val=1.15,sat=.25); pbr('kaccc_apron','concrete_floor_02',1.0,bump=.7,val=1.1,sat=.3); pbr('kaccc_oak','white_oak_veneer',1.1,rough=.75,bump=.4,val=.95)
    metal('kaccc_gun','#39434a',.32,.22,3.5,.9); metal('kaccc_blk','#0f1214',.42,.2,6,.3); metal('kaccc_steel','#c3ccd1',.22,.16,12); metal('kaccc_chrome','#e4ebee',.07,.05,5); metal('kaccc_pump','#1c6a86',.32,.14,8,.2,coat=.5); metal('kaccc_pipe','#8fa2a8',.3,.2,10,.9)
    paint('kaccc_gate','#ff9a0a'); paint('kaccc_gate2','#b52c10','#30100a'); paint('kaccc_yel','#ffb400'); mat('kaccc_rub','#0c0d0e',.6)
    clear('kaccc_glass','#f6fcfb',0,0); glass('kaccc_tube','#effcff',.06,.01,.03); clear('kaccc_glass2','#eefaf8',0,0); clear('kaccc_edge','#a8efe6',.10,.5)
    water('kaccc_water',.07,True); water('kaccc_wside'); m=mat('kaccc_drop','#ecfbff',.08,spec=.8); p=m.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value=hexc('#bff2f4'); p.inputs['Emission Strength'].default_value=.22
    # 해저 모래(물결 자국 + 그물 빛), 테트라포드, 젖은 돌
    m=mat('kaccc_sand','#8d8267',.85); N,p=nt(m); v=N.n('ShaderNodeTexCoord').outputs['Object']; a=N.noise(v,2.2,8,.65); r=N.n('ShaderNodeTexWave',{'bands_direction':'DIAGONAL'},Vector=v,Scale=3.4,Distortion=7.,Detail=3.).outputs[0]; nz=N.math('MAXIMUM',N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeNewGeometry').outputs['Normal']).outputs[2],0); zz=N.n('ShaderNodeSeparateXYZ',i0=v).outputs[2]; lz=N.math('ADD',zz,N.math('MULTIPLY',N.noise(N.n('ShaderNodeMapping',Vector=v,Scale=(1,1,.2)).outputs[0],1.1,4,.6),.22)); pv=N.n('ShaderNodeTexVoronoi',Vector=v,Scale=52.); pb=N.math('LESS_THAN',pv.outputs[0],.26); lay=N.ramp(N.math('FRACT',N.math('MULTIPLY',lz,3.1)),[(0,'#6e6552'),(.42,'#7c725d'),(.46,'#565044'),(.60,'#5e5748'),(.64,'#857b66'),(1,'#6e6552')]); cut=N.mix(N.math('MULTIPLY',N.noise(v,38,5,.75),.8),lay,hexc('#453f35')); cut=N.mix(N.math('MULTIPLY',pb,.5),cut,N.mix(N.n('ShaderNodeSeparateColor',i0=pv.outputs[1]).outputs[0],hexc('#4d4a45'),hexc('#b0a68f'))); N.t.links.new(N.mix(N.math('MINIMUM',N.math('MULTIPLY',nz,1.6),1),cut,N.mix(a,hexc('#4a463c'),hexc('#a89c80'))),p.inputs['Base Color'])      # 유리에 닿은 단면은 쌓인 모래층
    N.t.links.new(N.n('ShaderNodeBump',Strength=N.math('MULTIPLY',N.math('MAXIMUM',N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeNewGeometry').outputs['Normal']).outputs[2],0),.55),Distance=.03,Height=N.math('ADD',r,N.math('MULTIPLY',N.noise(v,60,3),.4))).outputs[0],p.inputs['Normal']); under(m,.16)
    # 소파블록: 젖은 콘크리트. 기포 구멍, 얼룩, 아래로 갈수록 짙은 이끼와 물때, 블록마다 다른 밝기
    m=pbr('kaccc_tetra','concrete_wall_008',.42,bump=1.6,val=.62,sat=.4); N,p=nt(m); v=N.n('ShaderNodeTexCoord').outputs['Object']; rd=N.n('ShaderNodeObjectInfo').outputs['Random']; g=N.n('ShaderNodeNewGeometry'); nz=N.n('ShaderNodeSeparateXYZ',i0=g.outputs['Normal']).outputs[2]
    v2=N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=v,i1=N.n('ShaderNodeCombineXYZ',i0=N.math('MULTIPLY',rd,37),i1=N.math('MULTIPLY',rd,11)).outputs[0]).outputs[0]; pv=N.n('ShaderNodeTexVoronoi',Vector=v2,Scale=74.); pk=N.math('LESS_THAN',N.n('ShaderNodeSeparateColor',i0=pv.outputs[1]).outputs[0],.34); pit=N.math('MULTIPLY',N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},i0=pv.outputs[0],i1=.30,i2=.14).outputs[0],pk)
    st=N.noise(v2,9,6,.65); al=N.math('MULTIPLY',N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},i0=N.math('ADD',N.math('MULTIPLY',N.noise(v2,13,6,.72),1.),N.math('MULTIPLY',nz,.16)),i1=.44,i2=.72).outputs[0],.85); c0=p.inputs['Base Color'].links[0].from_socket
    c=N.n('ShaderNodeHueSaturation',Value=N.math('ADD',.62,N.math('ADD',N.math('MULTIPLY',rd,.5),N.math('MULTIPLY',st,.5))),Color=c0).outputs[0]; c=N.mix(al,c,N.mix(N.noise(v2,60,4),hexc('#1d2a18'),hexc('#5b6638'))); c=N.mix(N.math('MULTIPLY',pit,.85),c,hexc('#15171a')); N.t.links.new(c,p.inputs['Base Color']); b0=p.inputs['Normal'].links[0].from_node; N.t.links.new(N.n('ShaderNodeBump',Strength=.9,Distance=.004,Height=N.math('SUBTRACT',N.math('MULTIPLY',st,.7),pit),Normal=b0.outputs[0]).outputs[0],p.inputs['Normal']); under(m,.08)
    # 뒤판 그림: 물속 부분에는 움직이는 그물 빛을 더한다
    m=mat('kaccc_sky','#000000',.7); N,p=nt(m); uv=N.n('ShaderNodeUVMap').outputs[0]; t=N.n('ShaderNodeTexImage',{'extension':'EXTEND'},Vector=uv); t.image=bpy.data.images.load(I.TX+'kaccc_sky.jpg',check_existing=True); q=N.n('ShaderNodeSeparateXYZ',i0=uv); sv=N.n('ShaderNodeCombineXYZ',i0=N.math('MULTIPLY',q.outputs[0],14.3),i1=N.math('MULTIPLY',q.outputs[1],4.6)).outputs[0]
    ms=N.math('MULTIPLY',N.math('MINIMUM',N.math('MAXIMUM',N.math('MULTIPLY',N.math('SUBTRACT',q.outputs[0],.50),16),0),1),N.math('MINIMUM',N.math('MAXIMUM',N.math('MULTIPLY',N.math('SUBTRACT',.60,q.outputs[1]),30),0),1)); w=N.math('MULTIPLY',N.math('MULTIPLY',web(N,*orb(N,sv,2.5,.5),2.6,.09),ms),N.math('POWER',N.math('MAXIMUM',N.math('MULTIPLY',q.outputs[1],1.65),0),2.2)); N.t.links.new(t.outputs[0],p.inputs['Emission Color']); N.t.links.new(N.math('MULTIPLY',.82,N.math('ADD',1.,N.math('MULTIPLY',w,.7))),p.inputs['Emission Strength'])
    for k,c,e in(('cy','#46e6ee',5.),('cy2','#19b9c8',1.6),('wa','#ffc27a',4.5),('wh','#fff0dc',6),('or','#ff7a1c',5),('red','#ff3a1c',7),('strip','#d8fbff',7)): mat('kaccc_l'+k,c,.5,emit=e)
    mat('kaccc_lgate','#ff8a2c',.5,emit=1.7); metal('kaccc_ram','#39576a',.3,.14,10,.6,coat=.4)
    vcol('kaccc_temp',1.15,.2,.35,sweep=(.55,lambda N:per(N,lambda t:t/8,PER1))); near_dim('kaccc_temp',2.4,.05); near_dim('kaccc_lstrip',1.6,.15); m=mat('kaccc_col','#042a30',.06,coat=.6); N,p=nt(m); z=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]).outputs[1]; N.t.links.new(N.ramp(z,[(0,'#024a5e'),(.6,'#0f9fb4'),(.93,'#3fe0e2'),(1,'#d8fffb')]),p.inputs['Emission Color']); o_=N.n('ShaderNodeMapping',Vector=N.n('ShaderNodeTexCoord').outputs['Object'],Scale=(9,9,2.2)); N.t.links.new(N.math('ADD',.50,N.math('MULTIPLY',N.n('ShaderNodeTexNoise',{'noise_dimensions':'4D'},**dict(zip(('Vector','W'),orb(N,o_.outputs[0],1.25,.25))),Scale=1.,Detail=4.).outputs[0],1.0)),p.inputs['Emission Strength'])
    # 도시
    windows('kaccc_win',.32,2.5); windows('kaccc_win2',.50,1.5,.62); windows('kaccc_shop',.9,3.6); pbr('kaccc_b1','concrete_wall_008',.5,bump=.6,val=.95,sat=.2); pbr('kaccc_b2','brushed_concrete',.6,bump=.4,val=.78,sat=.3,tint='#d8c9b4'); mat('kaccc_bw','#827d74',.55); mat('kaccc_bs','#4d5960',.45); mat('kaccc_bt','#b98a63',.6)
    m=mat('kaccc_brick','#8c4630',.8); N,p=nt(m); v=N.n('ShaderNodeTexCoord').outputs['Object']; N.t.links.new(N.mix(N.noise(v,55,4,.7),hexc('#6e3022'),hexc('#a9593c')),p.inputs['Base Color'])
    mat('kaccc_grn','#2f6d43',.75); mat('kaccc_cool','#f2f4f1',.4); m=mat('kaccc_moss','#3f6b2c',.95); N,p=nt(m); v=N.n('ShaderNodeTexCoord').outputs['Object']; n=N.noise(v,70,5,.7); N.t.links.new(N.mix(n,hexc('#1a2712'),hexc('#4d6430')),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=1.,Distance=.008,Height=n).outputs[0],p.inputs['Normal'])
    mat('kaccc_pv','#0c1838',.12,.3,coat=1); mat('kaccc_road','#1d2124',.7); mat('kaccc_curb','#8c8f8d',.7); mat('kaccc_mark','#d8d8d0',.6); pbr('kaccc_plaza','rectangular_paving',.45,bump=.6,val=1.0,sat=.4); m=mat('kaccc_pond','#0a3a40',.02,coat=1); p=m.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value=hexc('#0f7f88'); p.inputs['Emission Strength'].default_value=.12
    pbr('kaccc_soil','forest_ground_06',.7,bump=1.2,val=.85,sat=.8);
    m=pbr('kaccc_cisw','concrete_wall_008',.9,bump=1.,val=.40,sat=.3,tint='#a9c4c4'); N,p=nt(m); v=N.n('ShaderNodeTexCoord').outputs['Object']; z=N.math('SUBTRACT',N.n('ShaderNodeSeparateXYZ',i0=v).outputs[2],.69); w=web(N,*orb(N,v,2.5,.25),7.,.12); N.t.links.new(N.math('MULTIPLY',N.math('EXPONENT',N.math('DIVIDE',z,-.065)),N.math('ADD',.16,N.math('MULTIPLY',w,.55))),p.inputs['Emission Strength']); p.inputs['Emission Color'].default_value=hexc('#2fc4bd')      # 수면에서 번진 빛이 벽을 타고 오른다
    m=mat('kaccc_bank','#3a4a24',.95); N,p=nt(m); v=N.n('ShaderNodeTexCoord').outputs['Object']; n=N.noise(v,95,6,.75); k=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},i0=N.math('ADD',N.noise(v,6.5,4,.6),N.math('MULTIPLY',N.math('SUBTRACT',n,.5),.35)),i1=.50,i2=.62).outputs[0]; N.t.links.new(N.mix(k,N.mix(N.noise(v,14,4),N.mix(n,hexc('#161f10'),hexc('#46562c')),N.mix(n,hexc('#2a2a14'),hexc('#6e6a3c'))),N.mix(n,hexc('#1e1812'),hexc('#55483a'))),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=1.,Distance=.010,Height=n).outputs[0],p.inputs['Normal'])
    for k,a,c in(('reed','#4c5a2a','#9a8a4e'),('reed2','#6f6233','#c2ac74'),('peb','#4b4944','#a59c8c')): m=mat('kaccc_'+k,a,.8); N,p=nt(m); N.t.links.new(N.mix(N.n('ShaderNodeNewGeometry').outputs['Random Per Island'],hexc(a),hexc(c)),p.inputs['Base Color'])
    for i,c in enumerate(['#e9ecee','#20262c','#9c2b22','#2d5a8c','#c9a227','#8d9499']): mat(f'kaccc_car{i}',c,.25,.3,coat=1)
    # 얼음: 뿌연 부분과 맑은 부분이 섞인 굴절체
    m=bpy.data.materials.new('kaccc_ice'); M['kaccc_ice']=m; m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); v=N.n('ShaderNodeTexCoord').outputs['Object']; a=N.noise(v,3.2,7,.68); lp=N.n('ShaderNodeLightPath'); f=N.math('MAXIMUM',lp.outputs['Is Shadow Ray'],lp.outputs['Is Diffuse Ray']); ro=N.math('MAXIMUM',N.math('MULTIPLY',N.math('SUBTRACT',a,.42),1.5),.015); bp=N.n('ShaderNodeBump',Strength=.35,Distance=.03,Height=N.math('ADD',N.noise(v,5,4),N.math('MULTIPLY',N.noise(v,30,3),.12))).outputs[0]
    g=N.n('ShaderNodeBsdfGlass',Color=(.97,1,1,1),IOR=1.31,Roughness=ro,Normal=bp).outputs[0]; w=N.n('ShaderNodeBsdfPrincipled',Base_Color=hexc('#dff6fa'),Roughness=.5,Normal=bp).outputs[0]; fz=N.math('MINIMUM',N.math('MAXIMUM',N.math('MULTIPLY',N.math('SUBTRACT',a,.56),3.2),0),.6); s=N.n('ShaderNodeMixShader',i0=fz,i1=g,i2=w).outputs[0]; s=N.n('ShaderNodeMixShader',i0=f,i1=s,i2=N.n('ShaderNodeBsdfTransparent',Color=(.85,.97,1,1)).outputs[0]).outputs[0]
    vo=N.n('ShaderNodeAddShader',i0=N.n('ShaderNodeVolumeAbsorption',Color=hexc('#86dcea'),Density=1.5).outputs[0],i1=N.n('ShaderNodeEmission',Color=hexc('#5fd6ea'),Strength=.34).outputs[0]).outputs[0]; N.n('ShaderNodeOutputMaterial',Surface=s,Volume=vo)
    clear('kaccc_melt','#f4fbff',.05,.75)
    pbr('kaccc_oakl','white_oak_veneer',1.1,rough=.75,bump=.5,val=1.55); mat('kaccc_lline','#ffc27a',.5,emit=2.4); m=mat('kaccc_card','#000000',1.); N,p=nt(m); v=N.n('ShaderNodeTexCoord').outputs['Object']; N.t.links.new(N.ramp(N.noise(v,1.3,4,.6),[(.3,'#16242f'),(.5,'#2b4551'),(.72,'#5f8790')]),p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=.82; pbr('kaccc_nich','poly_wool_herringbone',.35,tint='#3b4146',bump=1.2)
    # 나이테 원판: 중심에서 바깥으로 일그러진 고리, 방사 균열, 나무껍질
    m=mat('kaccc_ring','#c79a63',.6); N,p=nt(m); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); x_,y_=q.outputs[0],q.outputs[1]; an=N.math('ARCTAN2',y_,x_); d0=N.math('SQRT',N.math('ADD',N.math('MULTIPLY',x_,x_),N.math('MULTIPLY',y_,y_))); cc=N.n('ShaderNodeCombineXYZ',i0=x_,i1=y_).outputs[0]; d=N.math('ADD',d0,N.math('MULTIPLY',N.math('SUBTRACT',N.noise(cc,2.1,3),.5),.10)); w1=N.n('ShaderNodeTexNoise',{'noise_dimensions':'1D'},W=N.math('MULTIPLY',d,9.),Scale=1.,Detail=2.).outputs[0]; ph_=N.math('ADD',N.math('MULTIPLY',d,46.),N.math('MULTIPLY',w1,7.)); fr_=N.math('FRACT',ph_); lt=N.math('POWER',fr_,3.2); ry=N.n('ShaderNodeTexNoise',Vector=N.n('ShaderNodeCombineXYZ',i0=N.math('MULTIPLY',N.math('COSINE',an),26.),i1=N.math('MULTIPLY',N.math('SINE',an),26.),i2=N.math('MULTIPLY',d,1.5)).outputs[0],Scale=1.,Detail=3.).outputs[0]
    c=N.mix(N.math('MULTIPLY',lt,.72),N.mix(N.n('ShaderNodeMapRange',i0=d,i1=.50,i2=.62).outputs[0],hexc('#a8703c'),hexc('#d9b27c')),hexc('#5f3517')); c=N.mix(N.math('MULTIPLY',N.math('SUBTRACT',ry,.35),.5),c,hexc('#7c4a22')); ck=N.math('MULTIPLY',N.math('LESS_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',an,N.math('ADD',.55,N.math('MULTIPLY',N.math('SUBTRACT',N.noise(cc,4,4),.5),.5)))),N.math('MULTIPLY',.030,d0)),N.math('GREATER_THAN',d0,.06)); c=N.mix(ck,c,hexc('#1c0f07')); c=N.mix(N.math('GREATER_THAN',d0,N.math('SUBTRACT',.965,N.math('MULTIPLY',N.noise(cc,9,4),.03))),c,hexc('#3a2616')); N.t.links.new(c,p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=.5,Distance=.002,Height=N.math('SUBTRACT',N.math('MULTIPLY',lt,.6),ck)).outputs[0],p.inputs['Normal'])
# ================================================================== 도형
def mesh(R,name,V,Fc,m,col=None,uv=None,smooth=False,glow=False,mi=None,F=None):
    """정점·면 배열로 바로 만든다. col/uv 는 정점마다"""
    V=np.asarray(V,'f4'); me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],[tuple(int(i) for i in f) for f in Fc]); [me.materials.append(M[k]) for k in(m if isinstance(m,(list,tuple)) else[m])]; li=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',li)
    if mi is not None: me.polygons.foreach_set('material_index',np.asarray(mi,'i4'))
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.asarray(uv,'f4')[li].ravel())
    if col is not None: me.color_attributes.new('Col','FLOAT_COLOR','POINT').data.foreach_set('color',np.asarray(col,'f4').ravel())
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); (smooth is not True) and me.set_sharp_from_angle(angle=rad(smooth))
    me.update(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.matrix_world=(F or R.F)
    if glow: o['lg']='glow'
    return o
def gridf(n,m,o=0,flip=False):
    """n x m 격자 정점의 사각면"""
    i,j=np.meshgrid(np.arange(n-1),np.arange(m-1),indexing='ij'); a=(o+i*m+j).ravel(); q=np.stack([a,a+m,a+m+1,a+1],-1); return q[:,::-1] if flip else q
def srgb(c): c=np.asarray(c,'f8'); return np.where(c>.04045,((c+.055)/1.055)**2.4,c/12.92)
def ramp(st,t):
    t=np.clip(np.asarray(t,'f8'),0,1); c=np.stack([np.interp(t,[s[0] for s in st],[int(s[1][k:k+2],16)/255 for s in st]) for k in(1,3,5)],-1); return np.concatenate([srgb(c),np.ones(t.shape+(1,))],-1)
ANO=[(0,'#0a2882'),(.3,'#3c8cdc'),(.45,'#c8e4f0'),(.58,'#ffd696'),(.75,'#fa6e32'),(1,'#aa0614')]
HOT=[(0,'#10223a'),(.18,'#1e5c78'),(.36,'#e2be78'),(.6,'#f07828'),(.82,'#d62816'),(1,'#780814')]
def tube(b,p,r,m,n=8):
    p=[Vector(q) for q in p]; L=len(p); u=None; vs=[]
    for i,c in enumerate(p):
        d=(p[min(i+1,L-1)]-p[max(i-1,0)]).normalized(); u=d.orthogonal().normalized() if u is None else (u-d*u.dot(d)).normalized(); w=d.cross(u); vs+=[c+(u*math.cos(q*TAU/n)+w*math.sin(q*TAU/n))*r for q in range(n)]
    b.add(vs,[(i*n+q,i*n+(q+1)%n,(i+1)*n+(q+1)%n,(i+1)*n+q) for i in range(L-1) for q in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range((L-1)*n,L*n))],m)
def ico(sub=1):
    import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1.); V=np.array([v.co[:] for v in bm.verts],'f4'); Q=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); return V,Q
# ================================================================== 방 1: 막아 선 바다
C=(6.6,12.9); RI,RO,RM=7.2,9.2,8.2; A0,A1=-104.,-15.; G=rad(-58)
def A(r,a,z=0): return (C[0]+r*math.cos(rad(a)),C[1]+r*math.sin(rad(a)),z)
def fr(s,r=RM,z=0): a=G+s/RM; return T4((C[0]+r*math.cos(a),C[1]+r*math.sin(a),z))@RZ(a)      # 수문에서 s 미터(도시 쪽 +) 떨어진 자리: x=바깥(관람객 반대), y=도시 쪽
S0,S1=(rad(A0)-G)*RM,(rad(A1)-G)*RM
def Pn(s,z,r): a=G+s/RM; return np.stack([C[0]+r*np.cos(a),C[1]+r*np.sin(a),z],-1)
def arc(b,r0,r1,a0,a1,z0,z1,m,n=0,caps=True):
    f=z0 if callable(z0) else lambda a:z0; g=z1 if callable(z1) else lambda a:z1; n=n or max(2,int(abs(a1-a0)/1.4)); V=[]; Q=[]
    for i in range(n+1): a=a0+(a1-a0)*i/n; V+=[A(r0,a,f(a)),A(r1,a,f(a)),A(r1,a,g(a)),A(r0,a,g(a))]
    for i in range(n): k=4*i; Q+=[(k+j,k+(j+1)%4,k+4+(j+1)%4,k+4+j) for j in range(4)]
    b.add(V,Q+([(3,2,1,0),(4*n,4*n+1,4*n+2,4*n+3)] if caps else []),M[m])
sa=lambda s:math.degrees(G+s/RM)                         # s(미터) → 각도
# --- 파도: 수문이 뒤로 물러났다가 물을 밀어 올린다. 4초마다 한 번(t=5 가 꼭대기), 두 번에 한 번은 조금 약하게 해서 8초에 한 바퀴
PER=4.; AMP=(1.,.86); BACK=(rad(9.8),rad(11.6)); HG=(.02,.915); HZ,RG=.95,1.12; F0,F1=rad(-50),rad(38); SC=-RG*math.cos(F0); ZC=HZ-RG*math.sin(F0); ZW=2.03      # BACK: 약한 파도 앞, 센 파도 앞에서 물러나는 각. HG: 수문 밑 축의 (s,z)
_f=np.radians(np.linspace(-50,175,500)); _r=np.interp(np.degrees(_f),[-50,38,62,100,175],[RG,RG,.62,.42,.30]); _os=np.cumsum(np.concatenate([[0],-(_r*np.sin(_f))[1:]*np.diff(_f)])); _oz=HZ+np.cumsum(np.concatenate([[0],(_r*np.cos(_f))[1:]*np.diff(_f)]))
def OF(f): return np.interp(f,_f,_os),np.interp(f,_f,_oz)
SS=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((np.asarray(x,'f8')-a)/(b-a),0,1))
def beat(t): x=(np.asarray(t,'f8')-5)/PER; j=np.floor(x+.5); return (x-j)*PER,np.where(j%2==0,AMP[0],AMP[1])      # 가까운 꼭대기에서 잰 초(-2..2), 그 파도의 세기
def swing(t):
    """수문이 도시 쪽으로 물러난 각. 묵직하게 당겨 잠깐 버티다 밀고, 꼭대기를 조금 지나쳐 멎는다. t=5 에서 0"""
    x=(t-5)%(2*PER); m=int(x//PER); x-=m*PER; T0_,D=2.80,1.45; q0=float(SS(0,1,(PER-T0_)/D)); a,b=BACK[m],BACK[1-m]
    if x<T0_+D-PER: return b-b/q0*float(SS(0,1,(x+PER-T0_)/D))
    u=min(max((x-.30)/2.18,0),1); o=b*(1/q0-1); y=-o+(a+o)*u**3*(u*(6*u-15)+10); return y-a/q0*float(SS(0,1,(x-T0_)/D)) if x>T0_ else y
def rig(t): p=Vector(tuple(float(v) for v in Pn(HG[0],HG[1],RM))); return T4(p)@Matrix.Rotation(-swing(t),4,Vector((math.cos(G),math.sin(G),0)))@T4(-p)
def lift(s,r,t):
    """수문이 만든 물 높이의 변화: 밀 때 선 물마루가 바다 쪽으로 달려가며 낮아지고, 당길 때 수문 앞이 꺼진다. t=5 에서 0"""
    d=np.maximum(-np.asarray(s,'f8'),0); x=(t-5)%PER; g=AMP[int(((t-5)%(2*PER))//PER)]; y=d-(.72+1.72*x+.36*float(SS(.3,1.2,x))*(8.35-np.asarray(r)))+.10*np.sin(np.asarray(r)*2.4+x); A=.54*g*float(SS(.04,.62,x)*(1-SS(3.1,3.95,x)))*math.exp(-x/3.); c=lambda v:1/np.cosh(np.clip(v,-30,30))**2
    return A*(c(y/np.where(y>0,.34,.50))-.46*c((y+1.02)/.56)),-.17*swing(t)/BACK[1]*np.exp(-d/1.2)
def surge(t): q,g=beat(t); return np.where(q<0,np.exp(-(q/.62)**2),np.exp(-(np.abs(q)/.90)**2.3))*g
def ang(a,r,f0=rad(12),fine=1.): n=.7*np.sin(r*3.1+.4)+.42*np.sin(r*7.7+2.)+fine*(.20*np.sin(r*19.+1.)+.07*np.sin(r*41.)); return f0+a**1.25*rad(112)+a*rad(15)*n
def plunge(f,x):
    """꼭대기를 지난 물마루가 앞으로 넘어가 떨어진 만큼 (ds,dz). x=지난 초"""
    x=np.maximum(x,0); g=SS(rad(30),rad(102),f); return -(.55*x+.75*x*x)*g,-2.2*x*x*g
W_=[(.085,2.86,1,0,.0),(.040,3.9,.93,.35,1.7),(.030,5.2,.8,-.6,.6),(.018,7.4,.7,.75,2.2),(.013,10.5,.9,-.4,4.),(.010,14.,.5,.85,1.),(.0075,19.,.8,.6,3.),(.0055,26.,.6,-.8,5.),(.004,34.,.75,.66,.2)]
def zw(s,r,t):
    """잔잔할 때의 물결. t=5 의 모습은 그대로 두고, 모두 8초에 맞춰 수문에서 바다 쪽으로 달린다"""
    z=ZW
    for a,k,cx,cy,p in W_: w=2*TAU/4.4 if k<3 else math.sqrt(6.*k)*.8; z=z+a*np.sin(k*(cx*s+cy*(r-RI))-w*5+max(1,round(w*8/TAU))*TAU/8*(t-5)+p)
    return z
def level(s,r,t):
    """부표가 타는 물 높이. 눈에 보이는 것은 앞 유리에 닿은 물이라, 화면에서 부표 앞에 겹치는 자리(s-.48, r=RI)의 잔물결을 탄다. t=5 에서는 제자리의 높이 그대로"""
    x=(t-5)%8; w=1-float(SS(0,.7,min(x,8-x))); return zw(s,r,t)*w+zw(s-.48,RI+r-8.35,t)*(1-w)+sum(lift(s,r,t))
bed=lambda s:np.interp(s,[S0,-4.4,-3.0,-1.7,-.75,0,.6],[.60,.63,.72,.86,.94,.95,.95])
NU1,NU2,NR=170,120,60
def wave(t,rr):
    """(F: 물 표면, O: 바닥·수문 면·물마루 바깥면) 각 [nu,nr,3]. 수문에 닿은 물은 수문과 똑같이 돈다"""
    a=float(surge(t)); r=rr[None]; q=np.linspace(0,1,NU2)[:,None]**.9; X=np.array(rig(t)); rot=lambda P:P@X[:3,:3].T+X[:3,3]; L=np.broadcast_to; n1,n2=(NU1,NR),(NU2,NR); E=lambda s:sum(lift(s,r,t)); W3=lambda s,z:Pn(L(s,n2),L(z,n2),L(r,n2)); th=swing(t); x=float(beat(t)[0])
    tz=HG[1]-(_os-HG[0])*math.sin(th)+(_oz-HG[1])*math.cos(th); m=_f<=F1; f0=rad(12)+float(np.interp(np.interp(rad(12),_f,_oz)+float(np.mean(E(-.0))),tz[m],_f[m])-np.interp(np.interp(rad(12),_f,_oz),_oz[m],_f[m]))      # 물이 수문에 닿는 자리
    fe=ang(a,r,f0,float(SS(-.60,-.08,x)));      # 솟는 동안은 끝이 매끈하고 꼭대기에서 부서진다
    f=F0+q*(fe-F0); Os,Oz=OF(f); nx,nz=-np.cos(f),-np.sin(f); d=np.degrees(f); ds,dz=plunge(f,x)
    h=np.interp(d,[-50,-38,-24,-8,8,22,38,60,140],[1.12,.92,.66,.44,.29,.20,.14,.085,.05])*np.clip((1-q)/.10,0,1)**.6+.004; ss=Os+nx*h+ds; sz=Oz+nz*h+dz
    k=np.clip(a*1.15,0,1); k=k*k*(3-2*k); rip=(.010*np.sin(r*23+f*2+10+TAU*3/8*(t-5))+.007*np.sin(r*41-f*4-15-TAU*4/8*(t-5)))*np.clip(q*5,0,1)*np.clip((1-q)*6,0,1)
    Fq=rot(W3(ss+nx*rip*k,sz+nz*rip*k)); Oe=[v+w for v,w in zip(OF(fe),plunge(fe,x))]; G3=rot(Pn(*(L(v,(1,NR)) for v in(Oe[0],Oe[1],r)))); es=((np.arctan2(G3[...,1]-C[1],G3[...,0]-C[0])-G)*RM); ez=G3[...,2]; cs=-.92+q*(es+.92); c0=2.0+E(cs); cz=c0+(ez-c0)*q**2
    Cq=W3(cs+nx*rip*(1-k),cz+nz*rip*(1-k)); Cq=Cq+(L(G3,Cq.shape)-Pn(L(es,n2),L(ez,n2),L(r,n2)))*SS(.7,1,q)[...,None]; F2=Cq+(Fq-Cq)*k; on=np.where(d<38,-.012,0); O2=rot(W3(Os+nx*on+ds,Oz+nz*on+dz))
    e=((np.arctan2(F2[:1,:,1]-C[1],F2[:1,:,0]-C[0])-G)*RM); ze=F2[:1,:,2]-(1-k)*E(e); u=np.linspace(0,1,NU1,endpoint=False)[:,None]; s=S0+.025+(e-S0-.025)*u; b=np.clip((s+2.7)/(e+2.7),0,1); b=b*b*(3-2*b); z=zw(s,r,t)*(1-b)+ze*b+E(s)*(1-b*k)+.03*np.sin(s*9+r*4-15+TAU*4/8*(t-5))*b*(1-b)*2; os_=s+np.clip((s+2.6)/(e+2.6),0,1)**2*(0-e); oz=bed(os_)-.02
    return np.concatenate([Pn(L(s,n1),L(z,n1),L(r,n1)),F2]),np.concatenate([Pn(L(os_,n1),L(oz,n1),L(r,n1)),O2]),s
def sea(R):
    rr=np.linspace(RI+.012,RO-.02,NR); nu=NU1+NU2; N_=nu*NR
    def verts(t):
        Fv,Ov,_=wave(t,rr); sd=[np.stack([Fv[:,j],Ov[:,j]],1).reshape(-1,3) for j in(0,NR-1)]; e=[np.stack([Fv[i],Ov[i]],1).reshape(-1,3) for i in(0,nu-1)]; return np.concatenate([Fv.reshape(-1,3),Ov.reshape(-1,3),*sd,*e]).astype('f4')
    o=2*N_; fc=[gridf(nu,NR),gridf(nu,NR,N_,True),gridf(nu,2,o),gridf(nu,2,o+2*nu,True),gridf(NR,2,o+4*nu,True),gridf(NR,2,o+4*nu+2*NR)]; mi=np.concatenate([np.zeros(len(fc[0])),np.zeros(len(fc[1]))]+[np.ones(len(q)) for q in fc[2:]])
    d=np.linspace(0,1,NU2); foam=np.concatenate([np.interp(np.linspace(S0,-.9,NU1),[-6,-4.2,-2.6,-1.4,-.9],[-.35,-.25,.02,.22,.36]),np.interp(d,[0,.4,.68,.84,1],[.40,.44,.62,.95,1.3])]); fo=np.repeat(foam[:,None],NR,1); fo2=np.concatenate([np.zeros(NU1),np.interp(d,[0,.62,.72,1],[0,0,.75,1.2])])[:,None].repeat(NR,1); col=np.zeros((len(verts(5)),4),'f4'); col[:N_,0]=fo.ravel(); col[N_:2*N_,0]=fo2.ravel(); col[:,3]=1
    w=mesh(R,'kaccc_sea',verts(5),np.concatenate(fc),['kaccc_water','kaccc_wside'],col=col,smooth=True,glow=True,mi=mi)
    # 물보라: 물마루 끝에서 떨어져 나온 방울(탄도 운동)
    def late(p0,v0,fe,tb):
        """꼭대기 전에 튄 방울은 그때 뒤로 물러나 있던 수문에서 떠나 t=5 에 같은 자리에 오고, 뒤에 튀는 방울은 넘어가는 물마루 끝과 물에 떨어지는 자리에서 튄다"""
        p,v=p0.copy(),v0.copy(); u=np.random.RandomState(11)
        for i in np.where(tb<-.04)[0]: y=swing(5+tb[i]); q=p0[i]-HG; g_=np.array([HG[0]+q[0]*math.cos(y)+q[1]*math.sin(y),HG[1]-q[0]*math.sin(y)+q[1]*math.cos(y)]); v[i]+=(p0[i]-g_)/-tb[i]; p[i]=g_
        m=tb>0; x=tb[m]; ds,dz=plunge(fe[m],x); p[m]+=np.stack([ds,dz],-1); v[m]=v0[m]*.55+np.stack([-(.55+1.5*x),-1.6*x],-1); w=m&(p[:,1]<2.32)|m&(tb>.42); k=w.sum(); p[w]=np.stack([u.normal(-.72,.22,k),np.full(k,2.03)],-1); v[w]=np.stack([u.normal(-.75,.45,k),np.abs(u.normal(1.15,.45,k))],-1); return p,v
    rn=np.random.RandomState(7); n=7600; g=4.6; tb=np.where(rn.rand(n)<.7,rn.normal(-.02,.20,n),rn.uniform(-.35,.75,n)); r0=rn.uniform(RI+.05,RO-.07,n); life=rn.uniform(.22,.85,n); a=surge(5+tb); fe=ang(a,r0)-rn.gamma(1.4,.10,n); p0=np.stack(OF(fe),-1); fi=fe+rn.normal(0,.30,n); sp=rn.gamma(2.2,.36,n)*np.clip(a+.15,0,1); v0=np.stack([-np.sin(fi),np.cos(fi)],-1)*sp[:,None]+rn.normal(0,.10,(n,2)); D0=late(p0,v0,fe,tb); vr=rn.normal(0,.12,n); sz=np.exp(rn.normal(math.log(.0031),.55,n)).clip(.0012,.013); V0,Q0=ico(1); k=len(V0); Qd=(Q0[None]+np.arange(n)[:,None,None]*k).reshape(-1,3); big=sz>.0065
    def drops(t):
        age=(t-5-tb)%PER; w=np.floor((t-5-tb+.5)/PER)%2; am=np.where(w==1,.86,1.); ok=age<life*am; P0,V0_=D0; s=P0[:,0]+V0_[:,0]*am*age; z=np.where(P0[:,1]>2.1,2.03+(P0[:,1]-2.03)*(.35+.65*am),P0[:,1])+V0_[:,1]*am*age-.5*g*age*age; r=np.clip(np.where(w==1,RI+RO-r0,r0)+vr*age,RI+.02,RO-.03); ok&=(z<2.97)&(z>2.0-.0*s); vz=V0_[:,1]-g*age; q=sz*np.clip((life-age)/life*2.2,0,1)*ok; c=Pn(s,np.where(ok,z,.3),r); st=1+np.clip(np.abs(vz)*.35,0,1.2)*(~big); X=V0[None]*q[:,None,None]; X=X*np.stack([np.ones(n),np.ones(n),st],-1)[:,None]; return (c[:,None]+X).reshape(-1,3).astype('f4')
    dr=mesh(R,'kaccc_drops',drops(5),Qd,'kaccc_drop',smooth=True,glow=True)
    last=[5.]
    def upd(t):
        if abs(t-last[0])>1e-6:
            last[0]=t
            y=float(beat(t)[0]); q=min(max((y+.45)/.45,0),1); q=max(q*q*(3-2*q),.62*float(SS(-1.05,-.50,y)))*(1-float(SS(.55,1.75,y))); c=col.copy(); c[:,0]=np.where(c[:,0]>.3,.3+(c[:,0]-.3)*(.25+.75*q),c[:,0]); x=(t-5)%PER; H=lift(wave(t,rr)[2],rr[None],t)[0]; k=NU1*NR; c[:k,0]=np.maximum(c[:k,0],(-.36+3.7*np.clip(H,0,.36)*(1-float(SS(.9,2.6,x)))).ravel()); w.data.color_attributes['Col'].data.foreach_set('color',c.ravel())      # 거품은 부딪히고 나서 짙어져 물마루와 함께 달려가며 옅어진다
            for ob,fn in((w,verts),(dr,drops)): ob.data.vertices.foreach_set('co',fn(t).ravel()); ob.data.update()
        return Matrix()
    I.anim(w,'fn',upd)
    # 뱃길을 알리는 등부표: 원통 몸체, 네 다리 탑, 꼭대기 등
    b=MB(); Y,K=M['kaccc_yel'],M['kaccc_blk']; b.lathe((0,0,0),[(.001,-.105),(.13,-.10),(.158,-.07),(.162,.0),(.162,.045),(.150,.066),(.09,.074),(.001,.076)],Y,56); b.lathe((0,0,0),[(.162,.000),(.171,.004),(.171,.026),(.162,.030)],K,56); b.cyl((0,0,-.19),.05,.09,K,18)
    for i in range(10): a=i*TAU/10; b.cyl((.125*math.cos(a),.125*math.sin(a),.066),.006,.007,M['kaccc_steel'],8)
    for i in range(4): a=i*TAU/4+.4; b.rod((.105*math.cos(a),.105*math.sin(a),.065),(.040*math.cos(a),.040*math.sin(a),.33),.0075,Y,10)
    for z,r in((.15,.088),(.24,.064)): b.lathe((0,0,z),[(r-.005,0),(r+.005,0),(r+.005,.009),(r-.005,.009),(r-.005,0)],Y,32)
    b.cyl((0,0,.325),.055,.012,Y,32); b.cyl((0,0,.337),.024,.022,K,20); b.sph((0,0,.374),.021,M['kaccc_lred'],10)
    o=b.obj('kaccc_buoy',.002,True); o['lg']='glow'; o.matrix_world=R.F
    def fl(t,s=-3.75,r=8.35): e=.2; z=float(level(s,r,t)); dx=float(level(s+e,r,t)-level(s-e,r,t))/(2*e); dy=float(level(s,r+e,t)-level(s,r-e,t))/(2*e); return fr(s,r,z-.012)@Matrix.Rotation(-dx*.55,4,'X')@Matrix.Rotation(dy*.5+.05*math.sin(6.5+TAU*2/8*(t-5)),4,'Y')@Matrix.Scale(.82,4)
    I.anim(o,'fn',fl); o.matrix_world=R.F@fl(5)      # 기준 행렬은 층 원점, 처음 자리는 물 위(빗면 정리에서 지워지지 않게)
TA,TB,TL=.074,.052,.190; TD=((0,0,1),(.943,0,-.333),(-.471,.816,-.333),(-.471,-.816,-.333))      # 소파블록 다리: 뿌리·끝 반지름, 길이
def tetra(b):
    m=M['kaccc_tetra']; f0=b.fr
    for d in TD:
        b.fr=f0@Vector(d).to_track_quat('Z','Y').to_matrix().to_4x4(); b.lathe((0,0,0),[(TA,0),(TB+.0022,TL-.018),(TB-.0012,TL-.0105),(TB-.0075,TL-.0035),(TB-.0140,TL-.0006),(TB-.020,TL),(.0005,TL)],m,40)
        for k in range(3): c,s=math.cos(k*TAU/3+.52),math.sin(k*TAU/3+.52); w=.0016; q=[(TA+.0014,.02),(TB+.0034,TL-.020),(TB-.004,TL-.020),(TA-.008,.02)]; b.add([(r*c-e*s,r*s+e*c,z) for e in(-w,w) for r,z in q],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(3,2,6,7),(0,3,7,4)],m)
    b.fr=f0; b.sph((0,0,0),TA*1.005,m,14)
def seabed(R):
    n,m=130,26; s=np.linspace(S0+.03,.30,n)[:,None]; r=np.linspace(RI+.006,RO-.006,m)[None]; q=R_(3); z=bed(np.broadcast_to(s,(n,m)))+.035*np.sin(s*2.3+r*3)*np.clip(-s-.8,0,1)+.02*np.sin(s*5.1-r*6)*np.clip(-s-.8,0,1); P=Pn(np.broadcast_to(s,(n,m)),z,np.broadcast_to(r,(n,m))); base=P.copy(); base[...,2]=.5
    V=np.concatenate([P.reshape(-1,3),np.stack([P[:,0],base[:,0]],1).reshape(-1,3),np.stack([P[0],base[0]],1).reshape(-1,3)]); mesh(R,'kaccc_bed',V,np.concatenate([gridf(n,m,0,False),gridf(n,2,n*m,False),gridf(m,2,n*m+2*n,True)]),'kaccc_sand',smooth=35)
    rs=[(-6.1,8.5,.30),(-5.7,7.7,.20),(-5.2,8.8,.26),(-4.9,8.1,.15),(-4.3,8.6,.28),(-4.0,7.55,.13),(-3.3,8.7,.22),(-3.0,8.0,.12),(-2.6,8.8,.2),(-6.3,7.6,.16),(-2.35,7.5,.10),(-4.65,7.45,.09),(-5.55,7.42,.08)]
    for i,(s_,r_,k) in enumerate(rs): x,y,_=fr(s_,r_).translation; one('rock_moss_set_01' if i%2 else 'rock_moss_set_02',R.F,x,y,float(bed(s_))+.02*k,q.random()*6,k,i)
    for t in json.load(open(ROOT+'/data/annex/kaccc_tetra.json')): o=inst(R,'kaccc_tet',tetra,0,0,bevel=0); o.matrix_world=R.F@T4(t[:3])@Quaternion(t[3:7]).to_matrix().to_4x4()@Matrix.Scale(t[7],4)
def gate(R):
    """되파(返波) 단면의 수문 세 폭: 속이 보이는 강구조, 뒤에서 유압 기둥이 받친다"""
    b=MB(); bs=MB(); jk=[]; PT=lambda f,d:(SC+(RG+d)*math.cos(f),ZC+(RG+d)*math.sin(f)); th=lambda f:.10+.13*max(0,math.cos((math.degrees(f)+12)/62*math.pi/2))**.8; O,B2,ST,CH=M['kaccc_gate'],M['kaccc_gate2'],M['kaccc_steel'],M['kaccc_chrome']; F_=[F0+rad(3)+(F1-F0-rad(3))*i/36 for i in range(37)]
    def W(s,z,r): a=G+s/RM; return (C[0]+r*math.cos(a),C[1]+r*math.sin(a),z)
    def shell_(r0,r1,d0,d1,m,fs=F_):
        g=lambda d,f:d(f) if callable(d) else d; V=[]; Q=[]; n=len(fs)
        for f in fs: V+=[W(*PT(f,g(d0,f)),r0),W(*PT(f,g(d1,f)),r0),W(*PT(f,g(d1,f)),r1),W(*PT(f,g(d0,f)),r1)]
        for i in range(n-1): Q+=[(4*i+j,4*i+4+j,4*i+4+(j+1)%4,4*i+(j+1)%4) for j in range(4)]
        b.add(V,Q+[(0,1,2,3),(4*n-1,4*n-2,4*n-3,4*n-4)],m)
    for k in range(3):
        r0=RI+.035+k*.655; r1=r0+.62; shell_(r0,r1,0,.022,O); shell_(r0,r1,lambda f:th(f)-.018,th,O)
        for i in(0,-1): f=F_[i]; shell_(r0,r1,.0,th,O,[f-rad(.8),f+rad(.8)] if i==0 else [f-rad(1.6),f+rad(.4)])
        for f in F_[4:-2:4]: shell_(r0+.012,r1-.012,.02,lambda q:th(q)-.016,O,[f-rad(.35),f+rad(.35)])
        for i in range(4,33,4):                                 # 대각 부재
            a,c=F_[i],F_[min(i+4,35)]; p,q=PT(a,.03),PT(c,th(c)-.03); [b.rod(W(*p,r),W(*q,r),.011,O,8) for r in(r0+.03,r1-.03)]
        for f in F_[1:-1:2]: [b.cyl(W(*PT(f,th(f)-.004),r),.007,.012,ST,8,axis=Vector(W(*PT(f,1),r))-Vector(W(*PT(f,0),r))) for r in(r0+.04,r0+.31,r1-.04)]
        for i in range(2,34,4): shell_(r0-.002,r0+.05,-.003,.0245,B2,F_[i:i+3]); shell_(r1-.05,r1+.002,-.003,.0245,B2,F_[i:i+3])      # 테두리 표식
        for i in range(0,6): u=r0+.02+i*.1; shell_(u,u+.05,-.003,lambda q:th(q)+.003,B2,[F_[-1]-rad(3.2),F_[-1]+rad(.5)])
        b.rod(W(.02,HZ-.035,r0+.02),W(.02,HZ-.035,r1-.02),.058,ST,28); [b.box(W(.02,HZ-.07,r),(.05,.20,.16),M['kaccc_blk'],G) for r in(r0+.06,r1-.06)]; shell_(r0+.01,r1-.01,-.012,.004,M['kaccc_rub'],[F0+rad(.6),F0+rad(2.6)])
        shell_(r0+.10,r1-.10,lambda q:th(q)*.5-.004,lambda q:th(q)*.5+.004,M['kaccc_lgate'],F_[3:-3])      # 속 조명
        for r in(r0+.15,r1-.15):                                # 유압 기둥
            f=rad(6); p=Vector(W(*PT(f,th(f)+.05),r)); e=Vector(W(1.42,1.13,r)); d=(p-e).normalized(); b.box(W(*PT(f,th(f)+.02),r),(.07,.10,.12),O,G); b.rod(p-d*.02,p+d*.02,.04,ST,16); bs.box(tuple(e-Vector((0,0,.05))),(.13,.20,.12),M['kaccc_ram'],G)
            cy=MB(); cy.rod(e+d*.02,e+d*.62,.047,M['kaccc_ram'],24); cy.rod(e+d*.60,e+d*.66,.054,ST,24); cy.rod(e+d*.10,e+d*.13,.052,ST,24); cy.rod(e+Vector((0,0,.055)),e+d*.55+Vector((0,0,.062)),.007,M['kaccc_rub'],8); pr=MB(); pr.rod(e+d*.36,p,.024,CH,20); jk.append((e,p,d,cy,pr))
    o=R.out(b,'kaccc_gate',.003,True,glow=True); R.out(bs,'kaccc_ramb',.003,True,glow=True); I.anim(o,'fn',rig)
    def turn(d,q): return d.rotation_difference(q).to_matrix().to_4x4()
    for i,(e,p,d,cy,pr) in enumerate(jk):      # 통은 밑동에서 돌고, 막대는 통 속으로 드나든다
        q=lambda t,p=p,e=e:((rig(t)@p)-e).normalized(); o=R.out(cy,f'kaccc_ramc{i}',.003,True,glow=True); I.anim(o,'fn',lambda t,e=e,d=d,q=q:T4(e)@turn(d,q(t))@T4(-e)); o=R.out(pr,f'kaccc_ramr{i}',.003,True,glow=True); I.anim(o,'fn',lambda t,p=p,d=d,q=q:T4(rig(t)@p)@turn(d,q(t))@T4(-p))
    b=MB(); arc(b,RI,RO,sa(-.02),sa(1.62),.90,.935,'kaccc_apron'); arc(b,RI,RO,sa(.10),sa(1.62),.935,1.02,'kaccc_apron'); R.out(b,'kaccc_apron',.004)
def city_protos(R):
    """축척 약 1/120 건물 여덟 종. 창은 한 장씩 따로 켜진다"""
    W_,W2,SH=M['kaccc_win'],M['kaccc_win2'],M['kaccc_shop']
    def fac(b,w,d,z0,z1,fh,ww,m,gap=.35,sides=(0,1,2,3),o=.0012,hh=.62,cx=0,cy=0):
        for s in sides:
            L,D=(w,d) if s%2==0 else(d,w); a=s*math.pi/2; c,q=math.cos(a),math.sin(a); n=max(1,int((L-.01)/ww)); p=(L-.01)/n
            for z in np.arange(z0,z1-fh*.6,fh):
                for i in range(n):
                    x=-L/2+.005+p*(i+.5); hw=p*(1-gap)/2; y=-D/2-o; P=[(x-hw,y,z+fh*(1-hh)*.45),(x+hw,y,z+fh*(1-hh)*.45),(x+hw,y,z+fh*(1-hh)*.45+fh*hh),(x-hw,y,z+fh*(1-hh)*.45+fh*hh)]; b.add([(cx+u*c-v*q,cy+u*q+v*c,k) for u,v,k in P],[(0,1,2,3)],m)
    def bands(b,w,d,z0,z1,fh,m,t=.0035,e=.004): [b.b(-w/2-e,w/2+e,-d/2-e,d/2+e,z-t/2,z+t/2,m) for z in np.arange(z0,z1+.001,fh)]
    def roof(b,w,d,h,m,kit='ac',seed=0,cx=0,cy=0):
        r=R_(seed); t=.005; P=M['kaccc_bw']; b.b(cx-w/2+t,cx+w/2-t,cy-d/2+t,cy+d/2-t,h,h+.002,M[m]); [b.b(cx-w/2,cx+w/2,cy+s*(d/2-t/2)-t/2,cy+s*(d/2-t/2)+t/2,h,h+.012,P) for s in(-1,1)]; [b.b(cx+s*(w/2-t/2)-t/2,cx+s*(w/2-t/2)+t/2,cy-d/2,cy+d/2,h,h+.012,P) for s in(-1,1)]
        if 'ph' in kit: b.b(cx-.025,cx+.03,cy-.02,cy+.02,h,h+.035,P); b.b(cx-.03,cx+.035,cy-.025,cy+.025,h+.035,h+.038,M['kaccc_bs'])
        if 'ac' in kit:
            for i in range(5): x,y=cx+r.uniform(-w/2+.025,w/2-.025),cy+r.uniform(-d/2+.02,d/2-.02); b.b(x-.009,x+.009,y-.006,y+.006,h,h+.014,M['kaccc_curb']); b.cyl((x,y,h+.014),.0045,.0012,M['kaccc_blk'],10)
        if 'tank' in kit: x,y=cx+w*.28,cy+d*.22; b.cyl((x,y,h+.006),.012,.022,M['kaccc_car3'],14); [b.rod((x+a*.008,y+c*.008,h),(x+a*.008,y+c*.008,h+.007),.0012,P,5) for a in(-1,1) for c in(-1,1)]
        if 'pv' in kit:
            for y in np.arange(cy-d/2+.025,cy+d/2-.02,.026): b.box((cx,y,h+.012),(w*.78,.018,.0015),M['kaccc_pv'],0,(.35,'X'))
        if 'gd' in kit:
            for i in range(26): x,y=cx+r.uniform(-w/2+.02,w/2-.02),cy+r.uniform(-d/2+.015,d/2-.015); s=r.uniform(.006,.013); b.sph((x,y,h+s*.5),s,M['kaccc_moss'],5)
    def office(b):
        w,d,h=.25,.23,.80; b.b(-w/2,w/2,-d/2,d/2,0,h,M['kaccc_bs']); fac(b,w,d,.05,h-.02,.028,.021,W2,.10,hh=.86); bands(b,w,d,.05,h,.028,M['kaccc_steel'],.0022,.003); [b.b(x-.0014,x+.0014,-d/2-.004,d/2+.004,.045,h,M['kaccc_steel']) for x in np.linspace(-w/2,w/2,7)[1:-1]]; [b.b(-w/2-.004,w/2+.004,y-.0014,y+.0014,.045,h,M['kaccc_steel']) for y in np.linspace(-d/2,d/2,7)[1:-1]]; [b.b(sx*w/2-.004,sx*w/2+.004,sy*d/2-.004,sy*d/2+.004,.045,h+.004,M['kaccc_steel']) for sx in(-1,1) for sy in(-1,1)]
        b.b(-w/2-.02,w/2+.02,-d/2-.02,d/2+.02,0,.045,M['kaccc_b1']); fac(b,w+.04,d+.04,.004,.045,.038,.032,SH,.12,hh=.9); roof(b,w,d,h,'kaccc_cool','ac pv',1); w2=.16; b.b(-w2/2,w2/2,-.07,.07,h,h+.07,M['kaccc_bs']); fac(b,w2,.14,h+.01,h+.07,.027,.02,W2,.1,hh=.85); roof(b,w2,.14,h+.07,'kaccc_moss','gd',2); b.rod((.05,.04,h+.07),(.05,.04,h+.17),.0015,M['kaccc_steel'],6); b.sph((.05,.04,h+.172),.004,M['kaccc_lred'],6)
    def fins(b):
        w,d,h=.21,.20,.60; b.b(-w/2,w/2,-d/2,d/2,0,h,M['kaccc_b2']); fac(b,w,d,.045,h-.02,.027,.0175,W_,.3,hh=.8)
        for s in(-1,1): [b.b(x-.002,x+.002,s*(d/2+.005)-.006,s*(d/2+.005)+.006,.04,h+.01,M['kaccc_bw']) for x in np.linspace(-w/2,w/2,13)]; [b.b(s*(w/2+.005)-.006,s*(w/2+.005)+.006,y-.002,y+.002,.04,h+.01,M['kaccc_bw']) for y in np.linspace(-d/2,d/2,13)]
        fac(b,w+.004,d+.004,.003,.04,.036,.03,SH,.15,hh=.85); roof(b,w,d,h,'kaccc_moss','gd ph ac',5)
    def slab(b,h=.56,w=.40):
        d=.095; b.b(-w/2,w/2,-d/2,d/2,0,h,M['kaccc_bw']); b.b(-w/2-.002,-w/2+.05,-d/2-.002,d/2+.002,h*.55,h+.012,M['kaccc_bt']); n=8; p=(w-.02)/n
        fac(b,w,d,.03,h-.01,.0255,.0245,W_,.30,(0,2),hh=.66); fac(b,w,d,.03,h-.01,.0255,.045,W_,.7,(1,3),hh=.5)
        for z in np.arange(.03,h-.01,.0255):
            for i in range(n): x=-w/2+.01+p*(i+.5); b.b(x-p*.40,x+p*.40,-d/2-.012,-d/2,z-.0015,z+.0005,M['kaccc_bw']); b.b(x-p*.40,x+p*.40,-d/2-.012,-d/2-.0108,z,z+.0085,M['kaccc_tube'])
        for i in range(n+1): x=-w/2+.01+p*i; b.b(x-.0015,x+.0015,-d/2-.012,-d/2,.02,h,M['kaccc_bw'])
        for x in(-w*.25,w*.25): b.b(x-.022,x+.022,-.03,.03,h,h+.045,M['kaccc_bw'])
        roof(b,w,d,h,'kaccc_cool','pv',7)
    def tower(b):
        h=.88
        for a in range(3):
            c,q=math.cos(a*TAU/3),math.sin(a*TAU/3); L=T4((c*.07,q*.07,0))@RZ(a*TAU/3+math.pi/2); f0=b.fr; b.fr=f0@L; b.b(-.045,.045,-.065,.065,0,h-a*.05,M['kaccc_bw']); b.b(-.047,-.032,-.067,.067,.03,h-a*.05+.01,M['kaccc_bs']); fac(b,.09,.13,.03,h-.01-a*.05,.0255,.021,W_,.28,hh=.68); bands(b,.09,.13,.03,h-a*.05,.0255,M['kaccc_curb'],.0018,.0035); roof(b,.09,.13,h-a*.05,'kaccc_moss' if a else 'kaccc_cool','gd' if a else 'ac',a+3); b.fr=f0
        b.cyl((0,0,0),.05,h+.03,M['kaccc_bs'],20)
    def villa(b,h=.125,col='kaccc_brick',rf='kaccc_grn',seed=0):
        w,d=.135,.115; b.b(-w/2,w/2,-d/2,d/2,.024,h,M[col]); [b.b(x-.004,x+.004,y-.004,y+.004,0,.024,M['kaccc_bw']) for x in(-w/2+.006,0,w/2-.006) for y in(-d/2+.006,d/2-.006)]; b.b(-.02,.02,0,d/2-.002,0,.024,M[col]); fac(b,w,d,.03,h-.005,.0245,.032,W_,.45,hh=.55); bands(b,w,d,.026,h,.0245,M['kaccc_bw'],.003,.003); b.b(-.012,.012,-d/2-.0016,-d/2,.03,h,M['kaccc_win2']); roof(b,w,d,h,rf,'ph tank ac',seed)
    def shop(b):
        w,d,h=.30,.15,.115; b.b(-w/2,w/2,-d/2,d/2,0,h,M['kaccc_b1']); fac(b,w,d,.004,.04,.036,.045,SH,.10,hh=.92); fac(b,w,d,.045,h,.03,.03,W2,.2,hh=.7)
        for i,x in enumerate(np.linspace(-w/2+.03,w/2-.03,6)): b.box((x,-d/2-.012,.041),(.042,.026,.002),M[['kaccc_car2','kaccc_yel','kaccc_grn','kaccc_car3','kaccc_gate','kaccc_bw'][i]],0,(.35,'X'))
        roof(b,w,d,h,'kaccc_moss','gd ac',9)
    def civic(b):
        w,d,h=.42,.17,.10; b.b(-w/2,w/2,-d/2,d/2,0,h,M['kaccc_b2']); fac(b,w,d,.012,h,.03,.022,W2,.15,hh=.8); bands(b,w,d,.012,h,.03,M['kaccc_bw'],.004,.006); [b.b(x-.003,x+.003,-d/2-.022,-d/2-.016,0,h+.004,M['kaccc_bw']) for x in np.linspace(-w/2,w/2,15)]; b.b(-w/2-.01,w/2+.01,-d/2-.026,d/2+.01,h,h+.006,M['kaccc_cool']); [b.box((x,y,h+.018),(.055,.034,.0018),M['kaccc_pv'],0,(.32,'X')) for x in np.arange(-w/2+.05,w/2-.03,.062) for y in(-.045,0,.045)]
    def green(b):                                          # 온실 지붕이 얹힌 도서관
        w,d,h=.24,.20,.13; b.b(-w/2,w/2,-d/2,d/2,0,h,M['kaccc_bt']); fac(b,w,d,.006,h,.04,.028,W2,.12,hh=.85); roof(b,w,d,h,'kaccc_moss','gd',12); n=12
        P=[(-.08+.16*i/n,.055*math.sin(math.pi*i/n)) for i in range(n+1)]
        for y in np.linspace(-.075,.075,6): [b.rod((a[0],y,h+a[1]),(c[0],y,h+c[1]),.0013,M['kaccc_bw'],5) for a,c in zip(P,P[1:])]
        b.add([(x,y,h+z) for x,z in P for y in(-.075,.075)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)],M['kaccc_tube']); [b.sph((x,y,h+.012),.012,M['kaccc_moss'],5) for x in(-.05,-.02,.02,.05) for y in(-.05,-.015,.02,.055)]; b.b(-.002,.002,-.07,.07,h+.048,h+.05,M['kaccc_lwh'])
    return dict(office=office,fins=fins,slab=slab,slab2=lambda b:slab(b,.40,.33),tower=tower,villa=villa,villa2=lambda b:villa(b,.15,'kaccc_b2','kaccc_cool',3),villa3=lambda b:villa(b,.10,'kaccc_brick','kaccc_moss',6),shop=shop,civic=civic,green=green)
def tree(R,x,y,z,s,rot,k=0):
    import assets as A_; n=['shrub_04_b_LOD2','shrub_04_c_LOD2','shrub_04_d_LOD2'][k%3]; c=A_.asset('shrub_04',n); c.instance_offset=c.objects[0].location; return place('shrub_04',R.F,x,y,z,rot,s,only=n)
def city(R):
    P=city_protos(R); q=R_(12); GZ=1.02; mk=lambda k,s,r,rot=0,sc=1.,z=GZ:(lambda p:inst(R,'kaccc_'+k,P[k],p.x,p.y,z,G+s/RM+math.pi/2+rot,sc,False,0))(fr(s,r).translation)
    # 땅: 물가 공원, 길, 보도
    b=MB(); e=S1-.05; arc(b,RI+.004,RO-.004,sa(1.62),sa(e),.955,1.0,'kaccc_soil'); arc(b,RI+.004,RI+.46,sa(1.62),sa(e),.995,1.003,'kaccc_bank'); arc(b,RI+.46,RO-.004,sa(1.62),sa(e),1.0,1.014,'kaccc_plaza')
    for r0,r1 in((7.70,7.86),(8.42,8.53)): arc(b,r0,r1,sa(1.70),sa(e),1.0,1.0158,'kaccc_road'); arc(b,r0-.006,r0,sa(1.7),sa(e),1.0,1.0185,'kaccc_curb'); arc(b,r1,r1+.006,sa(1.7),sa(e),1.0,1.0185,'kaccc_curb'); [arc(b,(r0+r1)/2-.0015,(r0+r1)/2+.0015,sa(s),sa(s+.045),1.0158,1.0163,'kaccc_mark',2) for s in np.arange(1.8,e,.09)]
    X=[2.62,3.60,4.62,5.49]
    for s in X: arc(b,7.86,RO-.01,sa(s-.055),sa(s+.055),1.0,1.0156,'kaccc_road',2); [arc(b,7.705+i*.022,7.716+i*.022,sa(s-.04),sa(s+.04),1.0158,1.0164,'kaccc_mark',2) for i in range(7)]
    ns,nr=420,40; u=np.linspace(1.62,e,ns)[:,None]; v=np.linspace(RI+.004,RI+.46,nr)[None]; hz=sum(a*np.sin(k*(u*c+v*d)+p) for a,k,c,d,p in((.0016,9,1,.6,0),(.0013,21,.8,-1,1.),(.0011,43,1,.7,2.),(.0009,88,.5,1,.4),(.0007,150,1,-.4,3.)))+np.random.RandomState(5).uniform(-.0006,.0006,(ns,nr)); z=1.0082+hz*np.clip((v-RI-.004)/.03,.25,1)-.006*np.clip(1-(v-RI-.004)/.035,0,1)**2; P0=Pn(np.broadcast_to(u,(ns,nr)),np.minimum(z,1.0122),np.broadcast_to(v,(ns,nr))); lo=P0[:,0].copy(); lo[:,2]=.992; mesh(R,'kaccc_bankm',np.concatenate([P0.reshape(-1,3),np.stack([P0[:,0],lo],1).reshape(-1,3)]),np.concatenate([gridf(ns,nr),gridf(ns,2,ns*nr)]),'kaccc_bank',smooth=50,glow=True)
    pond=((1.95,2.75),(3.35,4.35),(4.85,5.55)); g_=np.random.RandomState(9); cl=[]      # 갈대 포기: 물가와 연못 둘레에 무리 지어
    while len(cl)<430:
        s=g_.uniform(1.68,e-.05); r=RI+g_.choice([g_.uniform(.012,.05),g_.uniform(.05,.29),g_.uniform(.36,.45)],p=[.42,.40,.18])
        if math.sin(s*5.1+1)+.7*math.sin(s*13.7)+g_.uniform(-.9,.9)<-.1: continue
        if any(abs((s-(a+c)/2)/((c-a)/2*1.06))**2+abs((r-RI-.17)/.105)**2<1 for a,c in pond): continue
        cl.append((s,r))
    V=[];Q=[];mi=[]
    for s,r in cl:
        k=g_.randint(9,17); h=g_.uniform(.010,.026)*(1.25 if r<RI+.06 else 1)
        for _ in range(k):
            a=g_.uniform(0,TAU); l_=h*g_.uniform(.6,1.15); bd=g_.uniform(.10,.75)*l_; w=g_.uniform(.0005,.0009); x0,y0=g_.normal(0,.0035,2); d=np.array([math.cos(a),math.sin(a)]); n_=np.array([-d[1],d[0]]); m0=np.array([x0,y0]); i0=len(V); F_=fr(s,r,1.007)
            for t_,ww in((0,1.),(.5,.8),(1.,.12)): p=m0+d*bd*t_*t_; [V.append(tuple(F_@Vector((*(p+n_*w*ww*sg),l_*t_*(1-.12*t_))))) for sg in(-1,1)]
            Q+=[(i0,i0+1,i0+3,i0+2),(i0+2,i0+3,i0+5,i0+4)]; mi+=[int(g_.rand()<.42)]*2
    mesh(R,'kaccc_reeds',V,Q,['kaccc_reed','kaccc_reed2'],mi=mi,glow=True)
    V0,Q0=ico(1); V0=V0*np.array([1,.8,.55]); n=1500; ps=g_.uniform(1.64,e-.02,n); pr=RI+np.where(g_.rand(n)<.62,.006+np.abs(g_.normal(0,.016,n)),g_.uniform(.05,.29,n)); th_=[abs((s-(a+c)/2)/((c-a)/2*1.10))**2+abs((r-RI-.17)/.112)**2 for s,r in zip(ps,pr) for a,c in pond]; th_=np.array(th_).reshape(n,3).min(1); ok=(pr<RI+.05)|((th_>.92)&(th_<1.35)); ps,pr=ps[ok],pr[ok]; n=len(ps); sz=np.exp(g_.normal(math.log(.0030),.40,n)).clip(.0012,.0075); an=g_.uniform(0,TAU,n); PB=V0[None]*sz[:,None,None]; c_,s_=np.cos(an)[:,None],np.sin(an)[:,None]; PB=np.stack([PB[...,0]*c_-PB[...,1]*s_,PB[...,0]*s_+PB[...,1]*c_,PB[...,2]],-1)+Pn(ps,np.full(n,1.0085),pr)[:,None]; PB=PB[(np.hypot(PB[...,0]-C[0],PB[...,1]-C[1])>RI+.003).all(1)]; n=len(PB); mesh(R,'kaccc_pebs',PB.reshape(-1,3),(Q0[None]+np.arange(n)[:,None,None]*len(V0)).reshape(-1,3),'kaccc_peb',smooth=True,glow=True)
    # 빗물 연못(천변 저류지)과 산책 데크
    for s0,s1 in((1.95,2.75),(3.35,4.35),(4.85,5.55)):
        n=40; u=[(s0+(s1-s0)*(.5-.5*math.cos(TAU*i/n)),RI+.17+.085*math.sin(TAU*i/n)*(1+.35*math.sin(TAU*i/n*2+s0))) for i in range(n)]; p=[fr(s,r).translation for s,r in u]; b.prism([(v.x,v.y) for v in p],1.006,1.0135,M['kaccc_pond']); p=[fr((s-(s0+s1)/2)*1.05+(s0+s1)/2,(r-RI-.17)*1.12+RI+.17).translation for s,r in u]; b.prism([(v.x,v.y) for v in p],1.004,1.0125,M['kaccc_plaza'])
    arc(b,RI+.30,RI+.335,sa(1.75),sa(e),1.012,1.018,'kaccc_oak'); [b.rod(tuple(fr(s,RI+.342,1.012).translation),tuple(fr(s,RI+.342,1.040).translation),.0014,M['kaccc_steel'],5) for s in np.arange(1.8,e,.06)]; arc(b,RI+.3405,RI+.3435,sa(1.78),sa(e),1.039,1.042,'kaccc_steel'); arc(b,RI+.336,RI+.338,sa(1.78),sa(e),1.0175,1.0192,'kaccc_lwa')
    # 가로등, 그늘막, 신호 불빛
    for r in(7.675,7.885,8.40):
        for s in np.arange(1.85,e,.21): p=fr(s,r,1.014); b.rod(tuple(p.translation),tuple((p@T4((0,0,.066))).translation),.0014,M['kaccc_blk'],5); d=.018 if r<7.8 else -.018; b.rod(tuple((p@T4((0,0,.066))).translation),tuple((p@T4((d,0,.069))).translation),.0011,M['kaccc_blk'],5); b.box(tuple((p@T4((d,0,.067))).translation),(.010,.005,.0025),M['kaccc_lwa'],G+s/RM)
    for s in(2.2,3.05,4.55,5.2): p=fr(s,RI+.40,1.012); b.rod(tuple(p.translation),tuple((p@T4((0,0,.055))).translation),.0016,M['kaccc_bw'],6); b.cyl(tuple((p@T4((0,0,.05))).translation),.045,.012,M['kaccc_cool'],8,r2=.004)
    R.out(b,'kaccc_land',.0012,glow=True)
    # 건물 배치: 앞줄 낮고 뒷줄 높게
    row1=[(1.88,8.14,'shop',0),(2.28,8.10,'villa',.05),(2.45,8.28,'villa3',-.04),(2.28,8.29,'villa2',0),(2.83,8.12,'green',0),(3.12,8.10,'villa',.03),(3.12,8.28,'villa2',-.03),(3.34,8.12,'villa3',0),(3.35,8.29,'villa',0),(3.86,8.14,'civic',0),(4.22,8.10,'villa2',.04),(4.42,8.13,'villa',0),(4.24,8.29,'villa3',0),(4.43,8.30,'villa2',.05),(4.90,8.13,'shop',0),(5.24,8.10,'villa',-.04),(5.24,8.28,'villa3',.04),(5.68,8.10,'villa2',0),(5.70,8.28,'villa',0)]
    row2=[(1.95,8.72,'fins',0,.92),(1.86,9.02,'slab2',.0,1.),(2.34,8.78,'office',.0,1.),(2.92,8.72,'fins',0,1.05),(2.86,9.04,'slab',0,1.05),(3.27,8.78,'tower',.4,1.),(3.98,8.76,'office',0,.88),(3.86,9.05,'slab',0,1.12),(4.33,8.80,'tower',0,.86),(4.93,8.74,'fins',0,.92),(4.97,9.05,'slab',0,.92),(5.26,8.82,'office',0,.70),(5.72,8.80,'slab2',.0,1.),(5.70,9.03,'slab2',0,1.1),(2.30,9.08,'slab2',0,1.25),(3.34,9.07,'slab',0,1.22),(4.42,9.07,'slab2',0,1.45),(5.33,9.08,'slab',0,1.16),(2.62,8.86,'slab2',1.57,1.05),(3.62,8.90,'slab2',1.57,1.2),(4.62,8.90,'slab2',1.57,1.0),(5.49,8.92,'slab2',1.57,.95),(1.72,8.86,'tower',.2,.62)]
    for s,r,k,ro in row1: mk(k,s,r,ro)
    for s,r,k,ro,sc in row2: mk(k,s,r,ro,sc*1.13)
    for k in P: 
        if 'kaccc_'+k in COL: [o.__setitem__('lg','glow') for o in COL['kaccc_'+k].objects]
    # 나무
    T=[(s+q.uniform(-.02,.02),7.665,.44) for s in np.arange(1.8,e-.1,.105)]+[(s+q.uniform(-.02,.02),7.90,.42) for s in np.arange(1.8,e-.1,.125)]+[(q.uniform(1.75,e-.12),RI+q.choice([.05,.075,.40,.43])+q.uniform(-.015,.015),q.uniform(.26,.58)) for _ in range(90)]+[(s,8.55,.42) for s in np.arange(1.8,e-.1,.17)]
    for s,r,sc in T:
        if any(abs(s-x)<.07 for x in X) and r>7.6: continue
        p=fr(s,r).translation; tree(R,p.x,p.y,1.012,sc*q.uniform(.85,1.2),q.random()*6,q.randrange(3))
    # 자동차: 호를 따라 천천히
    def car(b,c):
        b.b(-.019,.019,-.008,.008,.003,.0105,M[c]); b.b(-.011,.010,-.007,.007,.0105,.0165,M['kaccc_blk']); b.b(-.009,.008,-.0066,.0066,.0165,.0172,M[c]); [b.cyl((x,y,.0035),.0035,.002,M['kaccc_rub'],8,axis=Vector((0,1,0))) for x in(-.012,.012) for y in(-.0088,.0068)]
        for y in(-.0055,.0055): b.b(.019,.0196,y-.0018,y+.0018,.006,.0088,M['kaccc_lwh']); b.b(-.0196,-.019,y-.0018,y+.0018,.006,.0088,M['kaccc_lred'])
    for i in range(6): inst(R,f'kaccc_car{i}',lambda b,i=i:car(b,f'kaccc_car{i}'),0,0,-50,0,1,False,.0012); [o.__setitem__('lg','glow') for o in COL[f'kaccc_car{i}'].objects]
    LN=[(7.745,1,.10),(7.815,-1,.085),(8.455,1,.06),(8.50,-1,.07)]; span=e-1.78
    for i in range(34):
        r,d,v=LN[i%4]; s0=(i*.61803)%1*span; o=inst(R,f'kaccc_car{q.randrange(6)}',None,0,0,0); o.matrix_world=R.F
        o.name=f'kaccc_drive{i}'; I.anim(o,'fn',lambda t,r=r,d=d,v=v,s0=s0,h=.6+6.8*((i*.7548)%1):(lambda x:fr(1.74+(s0+d*v*(x-8*(x>h)))%span,r,1.0158-.06*math.exp(-((x-h)/.13)**2)))((t-5)%8)@RZ(math.pi/2 if d>0 else -math.pi/2)); o.matrix_world=R.F@fr(1.74+s0%span,r,1.0158)@RZ(math.pi/2 if d>0 else -math.pi/2)
def underground(R):
    """땅속: 줄기둥 빗물 저장고 → 펌프장 → 수문 밑을 지나 바다로 나가는 배수관"""
    b=MB(); g=MB(); e=S1-.05; K=M['kaccc_conc']; f=RI+.02; bk=RI+1.02
    arc(b,f,RO-.05,sa(.42),sa(e),.50,.545,'kaccc_conc'); arc(b,f,RO-.05,sa(.42),sa(e),.905,.957,'kaccc_conc'); arc(b,bk,bk+.03,sa(.42),sa(e),.54,.91,'kaccc_conc'); arc(b,f,RO-.05,sa(.0),sa(.42),.50,.90,'kaccc_conc'); arc(b,f,bk,sa(e-.03),sa(e),.5,.95,'kaccc_conc'); arc(b,f,bk,sa(2.70),sa(2.76),.5,.95,'kaccc_conc')
    for s in np.arange(2.98,e-.1,.27):
        for i,r in enumerate((RI+.13,RI+.42,RI+.71)): p=fr(s,r,.545).translation; b.cyl(tuple(p),.021,.36,K,18); b.cyl(tuple(p+Vector((0,0,.325))),.021,.036,K,18,r2=.052); b.cyl(tuple(p),.034,.02,K,18)
    for r in(RI+.13,RI+.42,RI+.71): arc(b,r-.018,r+.018,sa(2.76),sa(e),.885,.908,'kaccc_conc')
    arc(g,f+.004,bk-.005,sa(2.765),sa(e-.035),.535,.690,'kaccc_wside'); arc(g,bk-.004,bk,sa(2.78),sa(e-.04),.55,.90,'kaccc_cisw')
    for s in np.arange(3.115,e-.1,.54): arc(g,RI+.27,RI+.285,sa(s-.08),sa(s+.08),.893,.899,'kaccc_lcy',2); arc(g,RI+.80,RI+.815,sa(s-.08),sa(s+.08),.893,.899,'kaccc_lcy',2)
    # 펌프장
    for i,s in enumerate((.86,1.36,1.86,2.36)):
        p=fr(s,RI+.26,.545); b.fr=p; b.cyl((0,0,0),.085,.018,K,24); b.cyl((0,0,.018),.062,.075,M['kaccc_pump'],28); b.lathe((0,0,.093),[(.062,0),(.066,.004),(.066,.014),(.04,.03),(.036,.05)],M['kaccc_pump'],28); b.cyl((0,0,.14),.043,.12,M['kaccc_gun'],24); [b.cyl((0,0,.15+j*.014),.047,.005,M['kaccc_gun'],24) for j in range(8)]; b.cyl((0,0,.26),.03,.02,M['kaccc_yel'],20); [b.cyl((.055*math.cos(a),.055*math.sin(a),.018),.005,.01,M['kaccc_steel'],8) for a in np.arange(0,6.2,.785)]
        tube(b,[(.05,0,.055),(.16,0,.055),(.20,0,.07),(.215,0,.11),(.215,0,.20)],.024,M['kaccc_pipe'],14); b.cyl((.12,0,.055),.034,.01,M['kaccc_steel'],18,axis=Vector((1,0,0))); b.cyl((.215,0,.14),.034,.01,M['kaccc_steel'],18); b.cyl((.175,-.03,.155),.026,.006,M['kaccc_gate2'],20,axis=Vector((-1,0,0))); b.fr=Matrix()
    tube(b,[fr(s,RI+.475,.775).translation for s in np.linspace(-.25,2.62,30)],.047,M['kaccc_pipe'],20); [b.cyl(tuple(fr(s,RI+.475,.775).translation),.06,.012,M['kaccc_steel'],24,axis=fr(s).to_3x3()@Vector((0,1,0))) for s in(.55,1.1,1.62,2.12)]
    
    for s in(.86,1.36,1.86,2.36): arc(g,RI+.06,RI+.11,sa(s-.16),sa(s+.16),.893,.899,'kaccc_lwa',2); arc(g,RI+.62,RI+.68,sa(s-.16),sa(s+.16),.893,.899,'kaccc_lwa',2)
    arc(g,bk-.004,bk,sa(.5),sa(2.66),.80,.806,'kaccc_lor'); R.out(b,'kaccc_ug',.002,True); R.out(g,'kaccc_ugl',0,glow=True)
def tank(R):
    b=MB(); a0,a1=A0,A1
    n=14; da=(a1-a0+1.2)/n
    for i in range(n): arc(b,RI-.18,RI-.12,a0-.6+i*da+.035,a0-.6+(i+1)*da-.035,.105,.455,'kaccc_gun')      # 앞판: 1 m 마다 줄눈
    arc(b,RI-.125,RO+.12,a0-.55,a1+.55,.10,.50,'kaccc_blk'); arc(b,RI-.185,RI+.0,a0-.6,a1+.6,.474,.50,'kaccc_gun'); arc(b,RI-.08,RO,a0+.3,a1-.3,.02,.10,'kaccc_blk'); arc(b,RO+.0,RO+.06,a0-.3,a1+.3,.5,3.0,'kaccc_blk')
    # 위 테: 조명 상자
    arc(b,RI-.05,RI+.05,a0-.3,a1+.3,3.0,3.085,'kaccc_gun'); arc(b,RO-.07,RO+.07,a0-.3,a1+.3,3.0,3.085,'kaccc_gun')
    for a in np.linspace(a0+.4,a1-.4,12): b.fr=T4(A(RM,a,3.045))@RZ(rad(a)); b.b(-1.0,1.0,-.022,.022,-.03,.03,M['kaccc_gun']); b.fr=Matrix()
    for a,q in((a0-.22,1),(a1+.22,-1)): arc(b,RI-.035,RI+.035,a-.25,a+.25,.5,3.0,'kaccc_steel',2); arc(b,RO-.085,RO+.07,*sorted((a-.25*q,a+.72*q)),.5,3.0,'kaccc_steel',2)
    R.out(b,'kaccc_tank',.003,True)
    g=MB(); k=5; d=(a1-a0)/k
    for i in range(k): arc(g,RI-.026,RI,a0+i*d+.03,a0+(i+1)*d-.03,.5,3.0,'kaccc_glass')
    for a in(a0,a1): g.add([A(RI,a,.5),A(RO,a,.5),A(RO,a,3.0),A(RI,a,3.0)],[(0,1,2,3)],M['kaccc_glass2'])
    R.out(g,'kaccc_tankg',0,True); g=MB(); [arc(g,RI-.027,RI+.001,a0+i*d-.035,a0+i*d+.035,.5,3.0,'kaccc_edge',2) for i in range(1,k)]; R.out(g,'kaccc_joint')
    l=MB(); arc(l,RI-.19,RI-.183,a0-.6,a1+.6,.460,.470,'kaccc_lcy'); arc(l,RI-.10,RI-.085,a0+.3,a1-.3,.03,.045,'kaccc_lcy'); arc(l,RI+.07,RI+.10,a0+.5,sa(-.3),3.0,3.012,'kaccc_lstrip'); arc(l,RO-.14,RO-.11,a0+.5,sa(-.3),3.0,3.012,'kaccc_lstrip'); arc(l,RI+.07,RI+.10,sa(.6),a1-.5,3.0,3.012,'kaccc_lwa'); arc(l,RM-.012,RM+.012,a0+1,sa(-.6),3.005,3.014,'kaccc_lstrip'); R.out(l,'kaccc_tankl',0,glow=True)
    l=MB(); arc(l,RI+.03,RO-.03,a0+.2,sa(-.25),2.990,2.992,'kaccc_card',60); o=R.out(l,'kaccc_card',0,glow=True); o.visible_camera=o.visible_diffuse=o.visible_shadow=o.visible_volume_scatter=False      # 물결에 천장과 선조명 대신 비구름이 비치게(눈에는 안 보인다)
    # 뒤판
    n,mv=120,3; u=np.linspace(0,1,n+1); V=[A(RO-.002,a1+(a0-a1)*i,z) for i in u for z in np.linspace(.5,3.0,mv+1)]; UV=[(i,j) for i in u for j in np.linspace(0,1,mv+1)]; mesh(R,'kaccc_back',V,gridf(n+1,mv+1),'kaccc_sky',uv=UV,smooth=True,glow=True)
def temp_ceiling(R):
    """1880~2026년 전지구 기온 편차 147줄: 색=편차, 더운 해일수록 관람객 머리 위까지 길다"""
    Y=DATA['temp']; n=len(Y); V=[];F_=[];K=[];U=[]; b=MB()
    for i,(y,v) in enumerate(Y):
        a=A1+6-(A1+6-A0+8)*i/(n-1); c=ramp(ANO,(v+.45)/1.75); r0,r1=5.9-2.1*max(0,v),9.3; z0,z1=3.20-.07*max(0,v),3.215; p0,p1=Vector(A(r0,a,z0)),Vector(A(r1,a,z1)); d=(p1-p0).normalized(); s=Vector((-d.y,d.x,0)); up=s.cross(d)*-1; k=len(V); m=10
        for p in(p0+d*.03,p1-d*.03): V+=[p+(s*math.cos(q*TAU/m)+up*math.sin(q*TAU/m))*.0135 for q in range(m)]
        F_+=[(k+q,k+(q+1)%m,k+m+(q+1)%m,k+m+q) for q in range(m)]; K+=[c]*(2*m); U+=[(i/n,0)]*(2*m)
        for p,e in((p0,1),(p1,-1)): b.cyl(tuple(p),.0165,.035,M['kaccc_steel'],10,axis=d*e)
        for r in(r0+.35,8.9): b.rod(A(r,a,z0+.01),A(r,a,3.5),.0016,M['kaccc_steel'],4)
    o=mesh(R,'kaccc_temp',V,F_,'kaccc_temp',col=np.array(K),uv=U,smooth=True,glow=True); o.visible_transmission=False; R.out(b,'kaccc_tempcap',0,True)
def ice(R):
    """녹는 얼음 덩이 의자와 고인 물"""
    import bmesh; r=R_(21); g=MB()
    for i,(a,rd,sx,sy,h,ro) in enumerate([(-46,4.7,.92,.62,.50,.3),(-57,4.25,.60,.50,.40,1.2),(-65.5,4.95,.72,.66,.68,2.1),(-77,4.35,.66,.52,.43,.4)]):
        x,y,_=A(rd,a); bm=bmesh.new(); P=[]
        tl=r.uniform(-.22,.22); ta=r.uniform(0,TAU)
        for k in range(34): t=r.uniform(0,TAU); z=r.choice([0,0,h,h*.96,r.uniform(.1,h)]); z=z*(1+tl*math.cos(t-ta)); q=(1-.24*(z/h)**2)*r.uniform(.78,1.); P.append(bm.verts.new((math.copysign(abs(math.cos(t))**.7,math.cos(t))*sx/2*q,math.copysign(abs(math.sin(t))**.7,math.sin(t))*sy/2*q,z)))
        h_=bmesh.ops.convex_hull(bm,input=P); [bm.verts.remove(v) for v in [v for v in bm.verts if not v.link_faces]]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('ice'); bm.to_mesh(me); bm.free(); me.materials.append(M['kaccc_ice']); o=bpy.data.objects.new(f'kaccc_ice{i}',me); bpy.context.scene.collection.objects.link(o); o['lg']='glow'
        q=o.modifiers.new('b','BEVEL'); q.width=.022; q.segments=3; q.limit_method='ANGLE'; q.angle_limit=rad(12); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o.matrix_world=R.F@T4((x,y,.026))@RZ(ro)
        n=60; pr=[(x+(sx*.5+.16+.07*math.sin(3*t+i)+.05*math.sin(5*t+2*i))*math.cos(t+ro),y+(sy*.5+.16+.07*math.sin(3*t+i)+.05*math.sin(5*t+2*i))*math.sin(t+ro)) for t in(TAU*k/n for k in range(n))]; g.prism(pr,.02,.0235,M['kaccc_melt']); R.glow(x,y,1.9,.5,.4,16,(.75,.95,1))
    R.out(g,'kaccc_melt',.0015,True)
def tide(R):
    """검조소 13곳의 해수면 오름폭(1989~93 → 2020~24): 낮은 것부터. 높이는 과장한 표현이라 눈금을 붙이지 않는다"""
    b=MB(); g=MB(); V=[];F_=[];U=[]; n=28
    for i,mm in enumerate(DATA['tide']):
        x,y=4.6+i*1.0,15.35; h=.55+mm/180*1.75; k=len(V); V+=[(x+.061*math.cos(q*TAU/n),y+.061*math.sin(q*TAU/n),z) for z in(.34,.34+h) for q in range(n)]; U+=[(0,0)]*n+[(0,1)]*n; F_+=[(k+q,k+(q+1)%n,k+n+(q+1)%n,k+n+q) for q in range(n)]+[tuple(range(k+n,k+2*n))]
        g.cyl((x,y,.32),.076,2.74,M['kaccc_tube'],n,cap=False); b.lathe((x,y,.02),[(.001,0),(.15,0),(.15,.03),(.115,.045),(.105,.28),(.09,.31),(.078,.31),(.078,.33),(.001,.33)],M['kaccc_gun'],32); b.lathe((x,y,3.06),[(.001,0),(.088,0),(.088,.06),(.03,.08),(.001,.08)],M['kaccc_steel'],32); b.rod((x,y,3.12),(x,y,3.58),.008,M['kaccc_blk'],8); b.rod((x,y,.34+h),(x,y,3.06),.0022,M['kaccc_steel'],6); b.lathe((x,y,.34+h),[(.001,-.012),(.030,-.010),(.036,.0),(.030,.018),(.010,.024),(.001,.024)],M['kaccc_gate'],24)
    mesh(R,'kaccc_tide',V,F_,'kaccc_col',uv=U,smooth=40,glow=True); R.out(b,'kaccc_tideb',.001,True); R.out(g,'kaccc_tideg',0,True); l=MB(); l.b(4.2,17.0,15.60,15.615,.02,.027,M['kaccc_lcy2']); l.b(4.2,17.0,15.085,15.10,.02,.027,M['kaccc_lcy2']); R.out(l,'kaccc_tidel',0,glow=True)
    for x in(6.5,10.5,14.5): R.glow(x,15.35,3.0,3.2,.3,14,(.55,.95,1))
def track(R):
    """천장 궤도와 조준 조명: 얼음과 수문을 비춘다"""
    b=MB(); l=MB(); arc(b,5.18,5.215,-88,-30,3.235,3.262,'kaccc_blk',40); [b.rod(A(5.2,a,3.26),A(5.2,a,3.58),.004,M['kaccc_blk'],6) for a in range(-86,-30,11)]
    for i,(a,t) in enumerate(((-84,(7.6,8.6,.3)),(-76,(8.65,8.4,.5)),(-68,(8.9,9.35,.3)),(-60,A(7.5,-57,1.7)),(-52,A(7.6,-55,1.9)),(-44,(9.87,9.5,.3)),(-36,A(7.7,-36,1.2)))):
        p=Vector(A(5.2,a,3.13)); d=(Vector(t)-p).normalized(); b.rod(A(5.2,a,3.24),tuple(p),.007,M['kaccc_blk'],8); b.rod(p-d*.06,p+d*.075,.036,M['kaccc_blk'],20); b.rod(p+d*.075,p+d*.082,.039,M['kaccc_steel'],20); l.cyl(tuple(p+d*.0825),.029,.002,M['kaccc_lwh'],18,axis=d); R.spot(tuple(p+d*.10),t,26 if i in(3,4) else 15,26,(1,.95,.88) if i<6 else (1,.82,.6))
    R.out(b,'kaccc_track',.001,True); R.out(l,'kaccc_trackl',0,glow=True)
def fins1(R):
    """검은 천장에 깊이를 주는 흡음 날: 기온 빛줄기 색을 옅게 받는다"""
    b=R.mb(); mat('kaccc_fin','#64717c',.8)
    for y in np.arange(.9,11.3,.42):
        if min(abs(y-4.2),abs(y-9.4))<.17: continue
        b.b(.3,17.7,y-.016,y+.016,3.335,3.565,M['kaccc_fin'])
    R.out(b,'kaccc_fins',.002)
def floorlines(R):
    """수조에서 번져 나오는 물결처럼 바닥에 박은 강철 줄"""
    b=MB(); l=MB(); [arc(b,r,r+.012,A0+2+i*2,A1-2-i*7,.02,.0222,'kaccc_steel',80) for i,r in enumerate((6.55,6.12,5.60))]; arc(l,3.40,3.412,-84,-30,.02,.0222,'kaccc_lcy2',70); arc(b,2.7,2.712,-80,-36,.02,.0222,'kaccc_steel',60); R.out(b,'kaccc_fline'); R.out(l,'kaccc_flinel',0,glow=True)
def corridor(R,x0,x1):
    """동선: 어두운 연마 콘크리트 띠, 매립 선조명, 참나무 루버"""
    b=R.mb(); b.b(x0,x1,11.45,14.55,.02,.0245,M['kaccc_walk']); [b.b(x0,x1,y-.028,y+.028,.02,.0262,M['kaccc_steel']) for y in(11.45,14.55)]; R.out(b,'kaccc_path'); l=R.mb(); [l.b(x0,x1,y-.009,y+.009,.0262,.0275,M['kaccc_lwa']) for y in(11.45,14.55)]; ys=np.arange(11.7,14.45,.17)
    b=R.mb(); 
    for i,y in enumerate(ys):
        if i in(5,11): l.b(x0+.12,x1-.12,y-.012,y+.012,3.03,3.045,M['kaccc_lwa']); b.b(x0+.1,x1-.1,y-.018,y+.018,3.045,3.08,M['kaccc_blk'])
        else: b.b(x0+.1,x1-.1,y-.019,y+.019,3.0,3.15,M['kaccc_oak'])
    for x in np.arange(x0+.9,x1,2.4): b.b(x-.015,x+.015,11.65,14.5,3.15,3.19,M['kaccc_blk']); [b.rod((x,y,3.19),(x,y,3.58),.005,M['kaccc_blk'],6) for y in(11.9,14.25)]
    R.out(b,'kaccc_louv',.002); R.out(l,'kaccc_louvl',0,glow=True)
    for x in np.arange(x0+2.2,x1-1,4.4): R.light(x,13,2.98,3.6,.5,95,(1,.90,.78)); R.glow(x,13,2.98,3.4,.3,17,(1,.80,.56)); R.glow(x,13,2.25,3.8,1.2,16,(1,.78,.52),up=True); o=R.light(x,13,2.25,3.8,1.2,50,(1,.86,.68)); o.matrix_world=o.matrix_world@Matrix.Rotation(math.pi,4,'X')
def study1(R):
    """안쪽 벽: 책장과 연구 책상(어둡게)"""
    b=R.mb(); l=R.mb(); O=M['kaccc_oak']; r=R_(8)
    for x0 in np.arange(5.4,16.4,2.2):
        b.b(x0,x0+2.16,19.22,19.58,.02,.10,M['kaccc_blk']); [b.b(x-.015,x+.015,19.22,19.58,.1,2.62,O) for x in(x0+.015,x0+.72,x0+1.44,x0+2.145)]; b.b(x0,x0+2.16,19.56,19.585,.1,2.62,M['kaccc_blk'])
        for z in(.1,.52,.94,1.36,1.78,2.2,2.6): b.b(x0,x0+2.16,19.22,19.58,z,z+.028,O); l.b(x0+.03,x0+2.13,19.54,19.552,z-.012,z-.004,M['kaccc_lwa']) if z>.2 else None
        for z in(.128,.548,.968,1.388,1.808,2.228):
            for c in range(3):
                x=x0+.05+c*.72; k=r.random()
                if k<.62:
                    while x<x0+.05+c*.72+.52*min(1,k+.55): w=r.uniform(.022,.05); h=r.uniform(.22,.32); b.b(x,x+w-.002,19.27,19.27+r.uniform(.18,.23),z,z+h,M[r.choice(['kaccc_bw','kaccc_car3','kaccc_bs','kaccc_brick','kaccc_grn','kaccc_bt','kaccc_curb'])]); x+=w
                elif k<.74: one('rock_moss_set_01',R.F,x+.3,19.4,z+.05,r.random()*6,.085,r.randrange(6))
                elif k<.86: place(r.choice(['brass_vase_01','ceramic_vase_02','ceramic_vase_03','wooden_bowl_01','seadogs_compass']),R.F,x+.3,19.4,z,r.random()*6,.8)
    R.out(b,'kaccc_shelf',.002); R.out(l,'kaccc_shelfl',0,glow=True)
    for i,x in enumerate((7.2,10.6,14.0)): desk(R,x,17.4,math.pi,i+3)
    for x in(7.2,10.6,14.0): R.glow(x,17.3,2.5,1.4,.12,13,(1,.86,.68))
    b=R.mb(); l=R.mb()
    for x in(7.2,10.6,14.0): b.b(x-.72,x+.72,17.27,17.33,2.50,2.545,M['kaccc_blk']); l.b(x-.70,x+.70,17.28,17.32,2.496,2.50,M['kaccc_lwh']); [b.rod((x+q*.6,17.3,2.545),(x+q*.6,17.3,3.58),.0025,M['kaccc_blk'],5) for q in(-1,1)]
    R.out(b,'kaccc_pend',.002); R.out(l,'kaccc_pendl',0,glow=True)
def endwall(R,b,l):
    """방 사이 벽: 위에서 훑는 빛을 받는 참나무 살, 가는 빛줄, 가운데 벽감에 나이테 원판(나무가 적어 온 기후의 기록)"""
    Y,Z,W2,H2=9.66,1.60,.62,.60; f=17.60; O=M['kaccc_oakl']; n=0
    for i,y in enumerate(np.arange(8.0,11.3,.09)):
        for z0,z1 in((.12,Z-H2-.03),(Z+H2+.03,3.42)) if Y-W2-.05<y+.022<Y+W2+.05 else((.12,3.42),): b.b(17.835,17.905,y,y+.045,z0,z1,O)
        if i in(2,5,31,34): l.b(17.872,17.880,y+.0635,y+.0715,.14,3.40,M['kaccc_lline'])
    b.b(17.895,17.912,8.0,11.3,.12,3.55,M['kaccc_blk']); b.b(17.60,17.91,8.0,11.3,3.42,3.47,M['kaccc_blk']); b.b(17.60,17.62,8.0,11.3,3.34,3.47,O); l.b(17.70,17.74,8.05,11.25,3.412,3.42,M['kaccc_lwa'])
    t=.035; b.b(f,17.90,Y-W2,Y+W2,Z+H2-t,Z+H2,O); b.b(f,17.90,Y-W2,Y+W2,Z-H2,Z-H2+t,O); [b.b(f,17.90,y0,y0+t,Z-H2+t,Z+H2-t,O) for y0 in(Y-W2,Y+W2-t)]; b.b(17.875,17.895,Y-W2+t,Y+W2-t,Z-H2+t,Z+H2-t,M['kaccc_nich'])
    for z in(Z+H2-t-.006,Z-H2+t): l.b(17.845,17.855,Y-W2+.06,Y+W2-.06,z,z+.006,M['kaccc_lwh'])
    for y in(Y-W2+t,Y+W2-t-.006): l.b(17.845,17.855,y,y+.006,Z-H2+.06,Z+H2-.06,M['kaccc_lwh'])
    g=120; q=R_(4); rr=[.405*(1+.030*math.sin(2*a+.6)+.022*math.sin(3*a+2.)+.010*math.sin(7*a)+.006*math.sin(17*a+1)+q.uniform(-.004,.004)) for a in(TAU*k/g for k in range(g))]; V=[];U=[]
    for x,k in((17.735,.985),(17.742,1.),(17.815,1.),(17.822,.985)): V+=[(x,Y+r*k*math.cos(TAU*i/g),Z+r*k*math.sin(TAU*i/g)) for i,r in enumerate(rr)]; U+=[(k*math.cos(TAU*i/g),k*math.sin(TAU*i/g)) for i in range(g)]
    V.append((17.735,Y,Z)); U.append((0,0)); mesh(R,'kaccc_rings',V,[(480,i,(i+1)%g) for i in range(g)]+[(k*g+i,(k+1)*g+i,(k+1)*g+(i+1)%g,k*g+(i+1)%g) for k in range(3) for i in range(g)],'kaccc_ring',uv=U,smooth=40)
    for dy in(-.22,.22): b.cyl((17.72,Y+dy,Z-.352),.007,.17,M['kaccc_steel'],12,axis=Vector((1,0,0)))
    R.glow(17.69,9.65,3.36,.05,3.1,30,(1,.84,.62)); R.glow(17.66,Y,Z+H2-.045,.05,1.0,3.2,(1,.90,.76)); o=R.glow(17.70,9.65,.10,.05,3.1,9,(1,.80,.55),up=True)
def daylight(R,x,y,z,w,h,e,col=(.93,.97,1),up=False):
    """낮에만 켜지는 넓은 자연광(창과 천창에서 번져 든 빛). 낮 하늘과 같은 조명 그룹이라 새벽·노을·밤 그림에는 섞이지 않는다"""
    o=R.light(x,y,z,w,h,e,col); o['lg']='env_day'
    if up: o.matrix_world=o.matrix_world@Matrix.Rotation(math.pi,4,'X')
    return o
def clock(R,name,x,y,L):
    """재질 값(물결 무늬, 온도 바닥, 해마다를 훑는 밝은 줄)을 시각에 맞춘다"""
    o=bpy.data.objects.new(name,None); bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@T4((x,y,1.))
    def f(t):
        for T,n,q in L: T.nodes[n].outputs[0].default_value=q(t)
        return Matrix.Identity(4)
    I.anim(o,'fn',f)
def room1(R):
    clock(R,'kaccc_clock1',*C,PER1)
    sea(R); seabed(R); gate(R); city(R); underground(R); tank(R); temp_ceiling(R); ice(R); floorlines(R); track(R); fins1(R); tide(R); corridor(R,0,18); study1(R)
    b=R.mb(); l=R.mb()                                         # 끝벽 앞면: 참나무 살과 아래 선조명, 창가 벤치
    b.b(17.82,17.91,.45,11.3,0,.12,M['kaccc_blk']); b.b(17.885,17.912,.45,8.0,.12,3.55,M['kaccc_blk']); l.b(17.80,17.812,8.0,11.3,.03,.045,M['kaccc_lwa']); endwall(R,b,l); [b.b(x,x+2.6,.95,1.4,.38,.44,M['kaccc_oak']) for x in(6.2,10.2,14.0)]; [b.b(x+q,x+q+.05,1.0,1.35,.02,.38,M['kaccc_blk']) for x in(6.2,10.2,14.0) for q in(.2,2.35)]
    R.out(b,'kaccc_end1',.003); R.out(l,'kaccc_end1l',0,glow=True)
    P=lambda r,a,z:A(r,a,z)
    def key(p,t,w,h,e,c): l=bpy.data.lights.new('kl','AREA'); l.shape='RECTANGLE'; l.size=w; l.size_y=h; l.energy=e; l.color=c; o=bpy.data.objects.new('kl',l); bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@(T4(p)@(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()); o.visible_camera=False; o.visible_glossy=False; o['lg']='glow'; return o
    key(P(6.2,-50,2.92),P(RI+.5,-57,1.7),.7,.5,60,(1,.90,.72)); key(P(6.1,-36,3.1),P(8.2,-32,1.2),2.4,.5,58,(1,.80,.56)); key(P(6.0,-83,3.05),P(8.2,-80,1.2),2.6,.5,46,(.62,.94,1))
    for a,w,e,c in((-94,1.9,30,(.66,.95,1)),(-80,1.9,34,(.66,.95,1)),(-66,1.7,44,(.78,.97,1)),(-44,1.4,20,(1,.86,.66)),(-32,1.9,30,(1,.80,.55)),(-21,1.3,20,(1,.78,.52))): p=P(RM,a,2.985); o=R.glow(*p,1.5,w,e,c,rad(a))
    R.glow(6.6,9.6,3.3,5,1.2,20,(.75,.88,1)); R.light(8,9,3.3,8,3,430,(.93,.97,1)); R.light(3,5,3.3,4,4,240,(.93,.97,1)); R.light(10,17,3.4,12,1.5,280,(.95,.97,1))
    daylight(R,8.5,9.2,3.28,11,3.4,900); daylight(R,3,5.5,3.28,4.5,6,420); daylight(R,9.5,17,3.3,13,2.2,620); daylight(R,7.5,8.2,2.95,13,5.5,520,up=True)
# ================================================================== 방 2: 그늘 아래
TC=(27.9,5.9); NP=13; TR=4.75; NQ=.55      # 갈비 13쌍: 16갈래 방사 무늬가 붉은 바닥에 비치면 욱일 문양으로 읽힐 수 있어 피한다
def mats2():
    pbr('kaccc_floor2','brushed_concrete',2.8,rough=.45,bump=.15,val=.55,sat=.15,tint='#e8d8cc',coat=.15); metal('kaccc_iron','#24211f',.4,.2,8,.8); metal('kaccc_refl','#d9d4cc',.16,.12,10); pbr('kaccc_oak2','oak_veneer_01',1.0,rough=.8,bump=.45,val=1.05); pbr('kaccc_deck','white_oak_veneer',.9,rough=.7,bump=.5,val=.9); pbr('kaccc_cush','rough_linen',.9,tint='#2b9d8d',bump=1.4,val=1.35); pbr('kaccc_felt2','poly_wool_herringbone',.4,tint='#6d5a4c',bump=1.5); pbr('kaccc_pa','rough_linen',.5,tint='#e9dfc8',bump=1.6,val=1.5); pbr('kaccc_pb','rough_linen',.5,tint='#d9793a',bump=1.6,val=1.4); pbr('kaccc_pc','rough_linen',.5,tint='#2f8f8c',bump=1.6,val=1.4); pbr('kaccc_soil2','forest_ground_06',.6,bump=1.6,val=.6)
    for k,c,e in(('mint','#a8f7e2',3.6),('mint2','#8df0da',1.5),('heat','#ff4e14',7.),('ember','#ff5a24',2.2),('blue','#57c6ff',2.4)): mat('kaccc_l'+k,c,.5,emit=e)
    # 집성목: 길이 방향 결 + 30 mm 층
    m=mat('kaccc_glulam','#ffffff',.5); N,p=nt(m); uv=N.n('ShaderNodeUVMap').outputs[0]; q=N.n('ShaderNodeSeparateXYZ',i0=uv); T_=PH+'tex/white_oak_veneer'; ly=N.math('FLOOR',N.math('DIVIDE',q.outputs[1],.030)); rn=N.n('ShaderNodeTexWhiteNoise',{'noise_dimensions':'1D'},W=ly).outputs[0]
    def im(suf,cs): x=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeCombineXYZ',i0=N.math('MULTIPLY',q.outputs[1],1.6),i1=N.math('ADD',N.math('MULTIPLY',q.outputs[0],.72),N.math('MULTIPLY',rn,5))).outputs[0]); x.image=bpy.data.images.load(f'{T_}_{suf}.jpg',check_existing=True); x.image.colorspace_settings.name=cs; return x.outputs[0]
    ln=N.math('LESS_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',N.math('DIVIDE',q.outputs[1],.030)),.5)),.462); c=N.n('ShaderNodeHueSaturation',Saturation=1.12,Value=N.math('ADD',.86,N.math('MULTIPLY',rn,.42)),Color=im('diff','sRGB')).outputs[0]; c=N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=1.,i6=c,i7=hexc('#ffe4c0')).outputs[2]; N.t.links.new(N.mix(N.math('ADD',.45,N.math('MULTIPLY',ln,.55)),hexc('#5a3518'),c),p.inputs['Base Color']); N.t.links.new(N.math('MULTIPLY',im('rough','Non-Color'),.8),p.inputs['Roughness']); g=N.n('ShaderNodeSeparateColor',i0=im('nor','Non-Color')).outputs[1]; N.t.links.new(N.n('ShaderNodeBump',Strength=.35,Distance=.006,Height=N.math('ADD',N.math('MULTIPLY',g,.6),N.math('MULTIPLY',ln,.7))).outputs[0],p.inputs['Normal'])
    # 그늘 천: 빛이 스미는 직물
    m=mat('kaccc_cloth','#f1ead8',.85); N,p=nt(m); uv=N.n('ShaderNodeUVMap').outputs[0]; q=N.n('ShaderNodeSeparateXYZ',i0=uv); wv=lambda k,s_:N.math('SINE',N.math('MULTIPLY',k,s_)); h=N.math('MULTIPLY',wv(q.outputs[0],900),wv(q.outputs[1],900)); sl=N.noise(N.n('ShaderNodeMapping',Vector=uv,Scale=(3,60,1)).outputs[0],1,4,.6); c=N.mix(sl,hexc('#dcd0b6'),hexc('#f6f0e0')); N.t.links.new(c,p.inputs['Base Color']); p.inputs['Sheen Weight'].default_value=.25; bp=N.n('ShaderNodeBump',Strength=.25,Distance=.003,Height=N.math('ADD',N.math('MULTIPLY',h,.4),sl)).outputs[0]; N.t.links.new(bp,p.inputs['Normal'])
    tr=N.n('ShaderNodeBsdfTranslucent',Color=c,Normal=bp); x=N.n('ShaderNodeMixShader',i0=.58,i1=p.outputs[0],i2=tr.outputs[0]); N.t.links.new(x.outputs[0],[n for n in N.t.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0])
    # 열화상 바닥: 그늘 밑만 식어 있다. 등온선, 발자국의 온기, 유리 바닥판 줄눈
    m=mat('kaccc_thermo','#060606',.17,coat=.5); N,p=nt(m); cc=N.n('ShaderNodeTexCoord').outputs['Object']; q=N.n('ShaderNodeSeparateXYZ',i0=cc); dx=N.math('SUBTRACT',q.outputs[0],TC[0]+.25); dy=N.math('SUBTRACT',q.outputs[1],TC[1]+.15); d=N.math('SQRT',N.math('ADD',N.math('MULTIPLY',dx,dx),N.math('MULTIPLY',dy,dy))); an=N.math('ARCTAN2',dy,dx); g=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},i0=d,i1=4.7,i2=6.1,i3=1.,i4=0.).outputs[0]; W8=TAU/8; cn=N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=cc,i1=N.n('ShaderNodeCombineXYZ',i2=N.math('MULTIPLY',g,per(N,lambda t:NQ*(1-math.cos(W8*(t-5)))))).outputs[0]).outputs[0]      # 그늘 둘레의 온도만 8초에 한 바퀴 숨 쉰다: 잡음 속을 원을 그리며 지나가 되돌아가는 티가 나지 않는다
    ns=N.n('ShaderNodeTexNoise',{'noise_dimensions':'4D'},Vector=cn,W=N.math('ADD',.35,N.math('MULTIPLY',g,per(N,lambda t:NQ*math.sin(W8*(t-5))))),Scale=.5,Detail=2.,Roughness=.45).outputs[0]; pt=N.math('MULTIPLY',N.math('COSINE',N.math('MULTIPLY',an,NP)),N.math('MULTIPLY',N.math('MINIMUM',N.math('DIVIDE',d,4.6),1),.24)); br=N.math('ADD',.16*math.sin(7.15),N.math('MULTIPLY',g,per(N,lambda t:.16*(math.sin(7.15+2*W8*(t-5))-math.sin(7.15)))))
    k=N.math('DIVIDE',N.math('ADD',N.math('ADD',N.math('ADD',d,pt),br),N.math('MULTIPLY',N.math('SUBTRACT',ns,.5),2.2)),10.6); im=N.n('ShaderNodeTexImage',{'extension':'CLIP'},Vector=N.n('ShaderNodeCombineXYZ',i0=N.math('DIVIDE',N.math('SUBTRACT',q.outputs[0],18.4),17.3),i1=N.math('DIVIDE',N.math('SUBTRACT',q.outputs[1],.6),10.76)).outputs[0]); im.image=bpy.data.images.load(I.TX+'kaccc_heat.png',check_existing=True); im.image.colorspace_settings.name='Non-Color'; k=N.math('MAXIMUM',k,N.math('MULTIPLY',im.outputs[0],.60))
    c=N.ramp(k,[(0,'#04263f'),(.20,'#06506f'),(.37,'#0f8590'),(.455,'#3fb7a0'),(.492,'#cfd79a'),(.518,'#f6c468'),(.565,'#ee7f26'),(.68,'#d33f14'),(.82,'#96180e'),(1,'#380712')]); iso=N.math('LESS_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',N.math('MULTIPLY',k,13)),.5)),.012); jt=lambda v,w_:N.math('GREATER_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',N.math('DIVIDE',v,w_)),.5)),.4965); j=N.math('MAXIMUM',jt(N.math('SUBTRACT',q.outputs[0],18.4),1.2),jt(N.math('SUBTRACT',q.outputs[1],.6),1.2))
    N.t.links.new(c,p.inputs['Emission Color']); N.t.links.new(N.math('MULTIPLY',N.math('SUBTRACT',1,N.math('MULTIPLY',j,.85)),N.math('ADD',.46,N.math('MULTIPLY',iso,.20))),p.inputs['Emission Strength']); N.t.links.new(N.n('ShaderNodeHueSaturation',Value=.16,Color=c).outputs[0],p.inputs['Base Color']); hot=N.math('MINIMUM',N.math('MAXIMUM',N.math('MULTIPLY',N.math('SUBTRACT',k,.47),11),0),1); N.t.links.new(N.math('ADD',N.math('ADD',.08,N.math('MULTIPLY',hot,.28)),N.math('MULTIPLY',N.noise(cc,3,5,.65),.12)),p.inputs['Roughness']); N.t.links.new(N.math('MULTIPLY',.5,N.math('SUBTRACT',1,hot)),p.inputs['Coat Weight'])      # 그늘은 물처럼 맑고 뜨거운 곳은 무광
    m=mat('kaccc_hwin','#0a1418',.12,coat=.5); N,p=nt(m); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']); N.t.links.new(N.ramp(N.math('FRACT',N.math('DIVIDE',N.math('SUBTRACT',q.outputs[2],.647),.37)),[(0,'#6f8f86'),(.42,'#8fb3b8'),(.55,'#c3dbe2'),(1,'#7fb0d2')]),p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=.55      # 모형 집의 작은 창: 옅은 바깥 하늘
    hall(); m=mat('kaccc_screen','#b7a487',.9); N,p=nt(m); v=N.n('ShaderNodeTexCoord').outputs['Object']; q=N.n('ShaderNodeSeparateXYZ',i0=v); wv=N.noise(N.n('ShaderNodeMapping',Vector=v,Scale=(40,1,2.2)).outputs[0],3.,3,.6); N.t.links.new(N.mix(wv,hexc('#a08c6e'),hexc('#c4b294')),p.inputs['Base Color']); bp=N.n('ShaderNodeBump',Strength=.12,Distance=.002,Height=wv).outputs[0]; N.t.links.new(bp,p.inputs['Normal']); tl=N.n('ShaderNodeBsdfTranslucent',Color=hexc('#d9c4a0'),Normal=bp); x=N.n('ShaderNodeMixShader',i0=.40,i1=p.outputs[0],i2=tl.outputs[0]); N.t.links.new(x.outputs[0],[n for n in N.t.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0])      # 빛이 스미는 롤스크린
    # 구운 흙(테라코타) 골판: 장마다 구운 빛깔이 조금씩 다르고, 표면에 모래알과 얼룩이 있다
    m=mat('kaccc_terra','#c39a7c',.72); N,p=nt(m); a=N.math; v=N.n('ShaderNodeTexCoord').outputs['Object']; rn=N.n('ShaderNodeVertexColor',{'layer_name':'Col'}).outputs[0]; rn=N.n('ShaderNodeSeparateColor',i0=rn).outputs[0]; g1=N.noise(v,7,6,.65); g2=N.noise(v,150,4,.7); c=N.ramp(rn,[(0,'#8b5c42'),(.35,'#986a4f'),(.7,'#a2765a'),(1,'#906247')]); c=N.mix(a('MULTIPLY',a('SUBTRACT',g1,.35),.55),c,hexc('#7a4e38')); c=N.mix(a('MULTIPLY',a('GREATER_THAN',g2,.62),.30),c,hexc('#6e4a38')); N.t.links.new(c,p.inputs['Base Color']); N.t.links.new(a('ADD',.58,a('MULTIPLY',g1,.28)),p.inputs['Roughness']); N.t.links.new(N.n('ShaderNodeBump',Strength=.55,Distance=.0025,Height=a('ADD',g2,a('MULTIPLY',g1,.8))).outputs[0],p.inputs['Normal']); mat('kaccc_grout','#4a3a30',.9)
    vcol('kaccc_tile',1.05,.35,.10,.8,sweep=(.7,lambda N:per(N,lambda t:.5+(t-5)/8))); pbr('kaccc_brickw','concrete_wall_008',.5,bump=.5,val=1.3,sat=.2); mat('kaccc_asph','#121315',.85); mat('kaccc_insul','#e6b84a',.8)
def hall():
    """문 유리 너머의 복도: 보는 방향으로 깊이 7 m 상자를 따라가 벽·바닥·천장 선조명을 그린다(실제 공간은 없다)"""
    m=mat('kaccc_hall','#050607',.04,coat=.6); N,p=nt(m); a=N.math; P=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']); D=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeVectorTransform',{'vector_type':'VECTOR','convert_from':'WORLD','convert_to':'OBJECT'},Vector=N.n('ShaderNodeNewGeometry').outputs['Incoming']).outputs[0]); dx,dy,dz=(a('MULTIPLY',D.outputs[i],-1) for i in range(3)); py,pz=P.outputs[1],P.outputs[2]
    def hit(o,d,lo,hi): s=a('GREATER_THAN',d,0); lim=a('ADD',a('MULTIPLY',s,hi),a('MULTIPLY',a('SUBTRACT',1,s),lo)); return a('MAXIMUM',a('DIVIDE',a('SUBTRACT',lim,o),a('ADD',d,a('MULTIPLY',a('SUBTRACT',a('MULTIPLY',s,2),1),1e-4))),0),s
    ty,_=hit(py,dy,11.75,14.25); tz,up=hit(pz,dz,.02,2.62); tx=a('DIVIDE',7.,a('MAXIMUM',dx,1e-3)); t=a('MINIMUM',a('MINIMUM',tx,ty),tz); qx,qy,qz=a('MULTIPLY',dx,t),a('ADD',py,a('MULTIPLY',dy,t)),a('ADD',pz,a('MULTIPLY',dz,t)); iz=a('LESS_THAN',a('ABSOLUTE',a('SUBTRACT',tz,t)),1e-4); ce=a('MULTIPLY',iz,up); fl=a('MULTIPLY',iz,a('SUBTRACT',1,up)); wa=a('SUBTRACT',1,iz); off=a('ABSOLUTE',a('SUBTRACT',qy,13.))
    ln=a('MULTIPLY',a('LESS_THAN',off,.045),a('LESS_THAN',a('FRACT',a('DIVIDE',qx,1.75)),.72)); v=a('MULTIPLY',ce,a('ADD',a('MULTIPLY',ln,2.6),.05)); v=a('ADD',v,a('MULTIPLY',fl,a('ADD',.045,a('MULTIPLY',a('EXPONENT',a('MULTIPLY',off,-5.)),.22)))); v=a('ADD',v,a('MULTIPLY',wa,a('ADD',.05,a('MULTIPLY',a('EXPONENT',a('MULTIPLY',a('SUBTRACT',2.62,qz),-1.5)),.16)))); v=a('MULTIPLY',v,a('EXPONENT',a('MULTIPLY',qx,-.10)))
    N.t.links.new(v,p.inputs['Emission Strength']); p.inputs['Emission Color'].default_value=hexc('#ffd2a0')
def bez5(t):
    P=[(.30,.05),(.16,1.9),(.55,3.20),(2.2,3.165),(TR,2.72)]; r=z=0
    for i,(a,c) in enumerate(P): w=math.comb(4,i)*t**i*(1-t)**(4-i); r+=w*a; z+=w*c
    return r,z
def tree_shade(R):
    """참나무 갈비 13쌍과 합죽선처럼 주름진 천의 정자나무"""
    n=60; V=[];F_=[];U=[]; b=MB(); lv=MB(); ST,IR=M['kaccc_steel'],M['kaccc_iron']; ch=.007; tips=[]
    LS=lambda i:1+.13*math.cos(TAU*i/NP-2.35)+.05*math.sin(i*2.4)
    def P(i,t,off=0,dz=0): a=TAU*i/NP; r,z=bez5(min(t,1)); r*=1+(LS(i)-1)*min(t,1); return Vector((TC[0]+r*math.cos(a)-off*math.sin(a),TC[1]+r*math.sin(a)+off*math.cos(a),z+dz))
    for i in range(NP):
        a=TAU*i/NP; X_=Vector((-math.sin(a),math.cos(a),0))
        for sd in(-1,1):
            k0=len(V); L=0; pr=None
            for j in range(n+1):
                t=j/n; gap=.018+.030*(1-t)**1.5; w=.0245-.008*t; h=.118-.066*t; c=P(i,t,sd*(gap+w)); T=(P(i,min(t+.008,1))-P(i,max(t-.008,0))).normalized(); N_=X_.cross(T).normalized(); L+=(c-pr).length if pr else 0; pr=c
                for x,y in((-w,-h+ch),(-w+ch,-h),(w-ch,-h),(w,-h+ch),(w,h-ch),(w-ch,h),(-w+ch,h),(-w,h-ch)): V.append(tuple(c+X_*x+N_*y)); U.append((L,y+i*.37+sd*.11+.5))
            F_+=[(k0+8*j+q,k0+8*j+(q+1)%8,k0+8*j+8+(q+1)%8,k0+8*j+8+q) for j in range(n) for q in range(8)]+[tuple(k0+7-q for q in range(8)),tuple(k0+8*n+q for q in range(8))]
        # 두 갈비 사이: 철물과 선조명
        for t0,t1,m,w,dz,bb in((.03,.96,'kaccc_lmint',.005,-.0,lv),):
            pts=[]
            for j in range(41): t=t0+(t1-t0)*j/40; T=(P(i,min(t+.008,1))-P(i,max(t-.008,0))).normalized(); N_=X_.cross(T).normalized(); h=.118-.066*t; pts.append((P(i,t)-N_*(h*.55),N_))
            vs=[tuple(p+X_*x+N_*y) for p,N_ in pts for x,y in((-w,-.004),(w,-.004),(w,.004),(-w,.004))]; bb.add(vs,[(4*j+q,4*j+(q+1)%4,4*j+4+(q+1)%4,4*j+4+q) for j in range(40) for q in range(4)],M[m])
        for t in(.30,.42,.56,.70,.84):
            p=P(i,t); T=(P(i,t+.008)-P(i,t-.008)).normalized(); N_=X_.cross(T).normalized(); w=.018+.030*(1-t)**1.5+.043-.014*t; h=.118-.066*t; 
            for q in(-.45,.45): b.rod(p+N_*h*q-X_*(w+.004),p+N_*h*q+X_*(w+.004),.0085,ST,10)
        p=P(i,1.); T=(P(i,1.)-P(i,.99)).normalized(); N_=X_.cross(T).normalized(); b.fr=T4(p)@Matrix([[X_[r],T[r],N_[r],0] for r in range(3)]+[[0,0,0,1]]); b.b(-.045,.045,-.07,.012,-.058,-.050,IR); b.b(-.045,.045,-.07,.012,.050,.058,IR); b.b(-.006,.006,-.09,.05,-.055,.055,IR); b.cyl((0,.035,-.085),.012,.03,IR,14); lv.fr=b.fr; lv.sph((0,.035,-.094),.013,M['kaccc_lmint'],8); b.fr=Matrix(); lv.fr=Matrix(); tips.append(p+T*.035+N_*-.05)
        P0=P(i,.02); b.box((P0.x,P0.y,.12),(.13,.15,.20),IR,a)
    o=mesh(R,'kaccc_ribs',V,F_,'kaccc_glulam',uv=U,smooth=30)
    for i in range(NP): b.rod(tips[i],tips[(i+1)%NP],.0035,ST,6)
    for z,r in((.42,.345),(1.36,.285)): b.lathe((TC[0],TC[1],z),[(r,-.03),(r+.012,-.03),(r+.012,.03),(r,.03),(r,-.03)],IR,64)
    R.out(b,'kaccc_ribst',.0015,True); R.out(lv,'kaccc_ribl',0,glow=True)
    # 천: 주름 28번
    g=112; nn=70
    for i in range(NP):
        a=TAU*i/NP; V=[];U=[]; hem=[[],[]]; tipl=[]
        for j in range(nn+1):
            u=j/nn; t=.40+.66*u; r,z=bez5(min(t,1)); 
            if t>1: r=TR+(t-1)*2.2; z=2.72-(t-1)*1.5
            r*=1+(LS(i)-1)*min(t,1); wd=.292*math.sin(math.pi*min(1,(u*.93+.07))**.60)**.72; am=.030*min(1,wd*r*1.4)
            for q in range(g+1):
                s=2*q/g-1; f=abs(((q/4)%2)-1)*2-1 if g%8==0 else 0; aa=a+s*wd; e=min(1,(1-abs(s))*9); V.append((TC[0]+r*math.cos(aa),TC[1]+r*math.sin(aa),z+.135+.10*s+.05*(1-s*s)+f*am*e)); U.append((u*4.6,s*wd*r))
            hem[0].append(V[-1]); hem[1].append(V[-g-1])
        fo=T4((TC[0],TC[1],0)); o=mesh(R,f'kaccc_leaf{i}',[(x-TC[0],y-TC[1],z) for x,y,z in V],gridf(nn+1,g+1),'kaccc_cloth',uv=U,smooth=60,F=R.F@fo); h=MB(); [tube(h,[(x-TC[0],y-TC[1],z) for x,y,z in e],.006,M['kaccc_oak2'],6) for e in hem]; [tube(h,[(V[j*(g+1)+q][0]-TC[0],V[j*(g+1)+q][1]-TC[1],V[j*(g+1)+q][2]-.0125) for j in range(2,nn+1)],.0048,M['kaccc_oak2'],5) for q in range(8,g,8)]; tube(h,[(V[nn*(g+1)+q][0]-TC[0],V[nn*(g+1)+q][1]-TC[1],V[nn*(g+1)+q][2]) for q in range(0,g+1,2)],.005,M['kaccc_deck'],6); oh=h.obj(f'kaccc_hem{i}',0,True); oh.matrix_world=o.matrix_world
        ax=Vector((-math.sin(a),math.cos(a),0)); pv=Vector((1.1*math.cos(a),1.1*math.sin(a),3.1)); fn=lambda t,ax=ax,pv=pv,i=i:T4(pv)@Matrix.Rotation(rad(.55)*math.sin(4.75+i*1.7+TAU/8*(t-5))+rad(.25)*math.sin(11.5+i*.9+TAU*3/8*(t-5)),4,ax)@T4(-pv); I.anim(o,'fn',fn); I.anim(oh,'fn',fn)
def ring(b,r0,r1,z0,z1,a0,a1,m,n=0,c=TC):
    n=n or max(3,int(abs(a1-a0)*22)); full=abs(abs(a1-a0)-TAU)<1e-6; V=[];Q=[]
    for i in range(n+1): a=a0+(a1-a0)*i/n; V+=[(c[0]+r*math.cos(a),c[1]+r*math.sin(a),z) for r,z in((r0,z0),(r1,z0),(r1,z1),(r0,z1))]
    for i in range(n): Q+=[(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j) for j in range(4)]
    b.add(V,Q+([] if full else [(3,2,1,0),(4*n,4*n+1,4*n+2,4*n+3)]),M[m])
WCH=0
def seat(R):
    b=MB(); l=MB(); r=R_(5); a0,a1=rad(182),rad(182+260); at=lambda q,a,z:(TC[0]+q*math.cos(a),TC[1]+q*math.sin(a),z)
    ring(b,2.20,2.70,.02,.10,a0+.02,a1-.02,'kaccc_iron'); ring(b,2.17,2.73,.10,.385,a0,a1,'kaccc_iron'); ring(b,2.13,2.77,.385,.425,a0-.005,a1+.005,'kaccc_oak2'); [ring(b,2.15,2.75,.06,.385,q-.006,q+.006,'kaccc_oak2',1) for q in(a0,a1)]; [ring(b,2.96,3.73,.03,.135,q-.004,q+.004,'kaccc_oak2',1) for q in(a0,a1)]
    for q,sg in((2.765,1),(2.135,-1)):                          # 옆면 참나무 살
        for a in np.arange(a0+.01,a1,.044/2.7*(2.7/q)): b.box(at(q-.012*sg,a,.2425),(.022,.030,.275),M['kaccc_oak2'],a)
    k=11; d=(a1-a0)/k
    for i in range(k): ring(b,2.17,2.73,.425,.485,a0+i*d+.006,a0+(i+1)*d-.006,'kaccc_cush')
    # 바깥 단: 부채꼴 마루널
    ring(b,2.98,3.70,.02,.135,a0,a1,'kaccc_iron'); w=.034
    for a in np.arange(a0+w/2,a1-w/2+.001,w): ring(b,2.96,3.73,.135,.165,a-w/2+.0012,a+w/2-.0012,'kaccc_deck',1)
    ring(l,2.735,2.75,.055,.075,a0,a1,'kaccc_lmint'); ring(l,2.15,2.165,.055,.075,a0,a1,'kaccc_lmint'); ring(l,3.705,3.72,.05,.07,a0,a1,'kaccc_lmint'); ring(l,1.275,1.29,.05,.075,0,TAU,'kaccc_lmint')
    for i in range(190): a=a0+(a1-a0)*(i+.5)/190; l.cyl(at(3.62,a,.165),.010,.0025,M['kaccc_lmint'],10)
    # 화단
    ring(b,.60,1.27,.10,.40,0,TAU,'kaccc_iron',160); ring(b,.64,1.20,.02,.10,0,TAU,'kaccc_iron',120); ring(b,.62,1.25,.392,.404,0,TAU,'kaccc_soil2',120); ring(b,1.235,1.285,.395,.425,0,TAU,'kaccc_oak2',160)
    for a in np.arange(0,TAU,.05): b.box(at(1.272,a,.25),(.012,.018,.28),M['kaccc_gun'],a)
    R.out(b,'kaccc_seat',.0035,True); R.out(l,'kaccc_seatl',0,glow=True)
    for i in range(54): a=i*2.399963; q=.70+.46*((i*.618)%1); one('fern_02',R.F,*at(q,a,.40),r.random()*6,r.uniform(.38,.72),r.randrange(4))
    for i in range(26): a=r.random()*TAU; one(r.choice(['calathea_orbifolia_01','anthurium_botany_01']),R.F,*at(r.uniform(.78,1.10),a,.40),r.random()*6,r.uniform(.6,.95),r.randrange(6))
    for i in range(7): a=i*.9+.4; one('rock_moss_set_01',R.F,*at(r.uniform(.85,1.12),a,.41),r.random()*6,r.uniform(.05,.09),i)
    # 사람이 막 다녀간 자리
    P=lambda q,d,z:at(q,rad(d),z)
    def pil(mt):
        def f(b):
            g=22; u=np.linspace(-1,1,g); X_,Y_=np.meshgrid(u,u,indexing='ij'); e=(1-np.abs(X_)**4)*(1-np.abs(Y_)**4); h=.075*np.clip(e,0,1)**.42*(1-.12*np.cos(X_*5)*np.cos(Y_*4)); k=1-.07*(1-np.abs(X_*Y_)); V=[(.23*x*c,.23*y*c,z*sg) for sg in(1,-1) for x,y,z,c in zip(X_.ravel(),Y_.ravel(),h.ravel(),k.ravel())]; b.add(V,[tuple(q) for q in gridf(g,g)]+[tuple(q) for q in gridf(g,g,g*g,True)],M[mt]); per=[(i,0) for i in range(g)]+[(g-1,j) for j in range(1,g)]+[(i,g-1) for i in range(g-2,-1,-1)]+[(0,j) for j in range(g-2,-1,-1)]; tube(b,[(*V[i*g+j][:2],0) for i,j in per],.005,M['kaccc_deck'],6)
        return f
    for i,(q,d,ro,mt) in enumerate(((2.58,204,0,'pa'),(2.52,213,.5,'pb'),(2.60,336,.2,'pb'),(2.58,424,0,'pa'),(2.50,417,-.4,'pc'),(2.58,290,.3,'pc'))): a=rad(d); o=inst(R,'kaccc_pil'+mt,pil('kaccc_'+mt),0,0,bevel=0); o.matrix_world=R.F@T4(P(q,d,.69))@RZ(a+ro)@Matrix.Rotation(rad(-66),4,'Y')
    place('clipboard',R.F,*P(2.44,232,.486),1.2); place('office_notepads',R.F,*P(2.42,240,.486),2.); place('clipboard',R.F,*P(2.40,402,.486),.3); place('wicker_basket_01',R.F,*P(3.35,262,.166),.6,1.2); place('jug_01',R.F,*P(2.42,300,.486),1.,.9)
    b=MB(); g=MB()
    for q,d,h in((2.50,226,.21),(2.36,352,.21),(3.30,398,.23)):   # 물병
        x,y,z=P(q,d,.486 if q<3 else .166); g.lathe((x,y,z),[(.001,.002),(.031,.002),(.034,.012),(.034,h*.70),(.026,h*.82),(.013,h*.90),(.013,h*.95)],M['kaccc_tube'],28); b.lathe((x,y,z),[(.001,.006),(.031,.006),(.0325,.012),(.0325,h*.52),(.001,h*.52)],M['kaccc_blue'] if 'kaccc_blue' in M else mat('kaccc_blue','#1f9fb8',.05,coat=1),28); b.cyl((x,y,z+h*.93),.016,.022,M['kaccc_oak2'],20)
    # 펼친 부채 두 자루
    for q,d,ro in((2.46,216,2.0),(2.44,384,4.2)):
        o=T4(P(q,d,.490))@RZ(ro); b.fr=o; nf=26
        for i in range(nf+1): a=rad(-68+136*i/nf); b.box((.075*math.sin(a),.075*math.cos(a),.004+.0006*i),(.006,.15,.0014),M['kaccc_oak2'],-a)
        V=[(q_*math.sin(rad(-68+136*i/52)),q_*math.cos(rad(-68+136*i/52)),.006+.0003*i+(.005 if i%2 else 0)*(q_/.24)) for i in range(53) for q_ in(.095,.24)]; b.add(V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(52)],M['kaccc_cloth']); b.cyl((0,.004,0),.006,.02,M['kaccc_steel'],12); b.fr=Matrix()
    R.out(b,'kaccc_props',.0008,True); R.out(g,'kaccc_propg',0,True); place('wheelchair_01',R.F,27.62,8.42,.03,rad(WCH))
def heatceil(R):
    b=MB(); l=MB()
    for iy,y in enumerate(np.arange(1.0,11.3,.62)):
        for x in np.arange(18.75+(iy%2)*.9,34.7,1.8):
            if math.hypot(x+.6-TC[0],y-TC[1])<TR+.62: continue
            l.rod((x+.05,y,3.215),(x+1.15,y,3.215),.0125,M['kaccc_lheat'],12); [b.cyl((q,y,3.215),.019,.05,M['kaccc_iron'],14,axis=Vector((1,0,0))) for q in(x-.0,x+1.15)]
            V=[(q,y+.075*math.sin(a),3.262-.052*math.cos(a)+.02) for q in(x-.02,x+1.22) for a in np.linspace(-1.35,1.35,11)]; V=[(p,q,3.285-(z-3.23)) for p,q,z in V]; b.add([(p,q,z) for p,q,z in V],[(i,i+1,i+12,i+11) for i in range(10)],M['kaccc_refl']); b.b(x-.02,x+1.22,y-.02,y+.02,3.292,3.315,M['kaccc_iron']); [b.rod((q,y,3.31),(q,y,3.58),.004,M['kaccc_iron'],6) for q in(x+.2,x+1.0)]
    R.out(b,'kaccc_heatb',.0015,True); R.out(l,'kaccc_heatl',0,True,glow=True)
def heatwall(R):
    """기상청 62개 지점의 폭염일수 54년(왼쪽 1973 → 오른쪽 2026). 아래일수록 최근 10년이 덜 더운 지점. 자료 없는 해는 빈칸"""
    H=DATA['heat']; nx,nz=54,len(H); x=35.700; Y0,Y1,Z0,Z1=.95,10.95,.42,3.16; V=[];F_=[];K=[];U=[]; c=.003
    for j,row in enumerate(H):
        for i,v in enumerate(row['days']):
            if v is None: continue
            y1=Y1-i*(Y1-Y0)/nx-.006; y0=y1-(Y1-Y0)/nx+.012; z0=Z0+j*(Z1-Z0)/nz+.002; z1=z0+(Z1-Z0)/nz-.005; dx=.012+.075*v/62; k=len(V); V+=[(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1),(x-dx+c,y0,z0),(x-dx+c,y1,z0),(x-dx+c,y1,z1),(x-dx+c,y0,z1),(x-dx,y0+c,z0+c),(x-dx,y1-c,z0+c),(x-dx,y1-c,z1-c),(x-dx,y0+c,z1-c)]
            F_+=[tuple(k+w for w in q) for q in((8,11,10,9),(4,8,9,5),(5,9,10,6),(6,10,11,7),(7,11,8,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0))]; K+=[ramp(HOT,v/45)]*12; U+=[(i/nx,0)]*12
    mesh(R,'kaccc_tiles',V,F_,'kaccc_tile',col=np.array(K),uv=U,glow=True); b=R.mb(); l=R.mb(); G_=M['kaccc_blk']; b.b(35.700,35.840,.36,11.40,0,3.6,M['kaccc_iron']); b.b(35.640,35.710,Y0-.07,Y1+.07,Z1+.012,Z1+.05,G_); b.b(35.640,35.710,Y0-.07,Y1+.07,Z0-.05,Z0-.012,G_); [b.b(35.640,35.710,y-.02,y+.02,Z0-.05,Z1+.05,G_) for y in(Y0-.05,Y1+.05)]
    b.b(35.390,35.700,Y0-.05,Y1+.05,.02,.24,M['kaccc_oak2']); l.b(35.670,35.690,Y0,Y1,.27,.285,M['kaccc_lember']); l.b(35.375,35.390,Y0-.05,Y1+.05,.03,.045,M['kaccc_lember'])
    # 문과 왼쪽 벽
    b.b(35.740,35.840,11.40,14.6,2.72,3.6,M['kaccc_wall']); [b.b(35.700,35.840,y0,y1,0,2.74,M['kaccc_oak2']) for y0,y1 in((11.40,11.47),(14.53,14.60))]; b.b(35.700,35.840,11.40,14.60,2.68,2.74,M['kaccc_oak2']); [b.b(35.770,35.820,y0,y1,.03,2.67,M['kaccc_oak2']) for y0,y1 in((11.48,12.985),(13.015,14.52))]; [l.b(35.7655,35.772,y-.085,y+.085,.505,2.295,M['kaccc_hall']) for y in(12.55,13.45)]; [b.b(35.762,35.774,y+q-.006,y+q+.006,.49,2.31,M['kaccc_iron']) for y in(12.55,13.45) for q in(-.091,.091)]; [b.b(35.762,35.774,y-.097,y+.097,z-.006,z+.006,M['kaccc_iron']) for y in(12.55,13.45) for z in(.496,2.304)]; [b.rod((35.730,y,.85),(35.730,y,1.45),.011,M['kaccc_steel'],12) for y in(12.86,13.14)]; [b.rod((35.730,y,z),(35.780,y,z),.008,M['kaccc_steel'],8) for y in(12.86,13.14) for z in(.95,1.35)]
    b.b(35.780,35.840,14.6,19.6,0,3.6,M['kaccc_blk']); [b.b(35.730,35.790,y,y+.04,.12,3.4,M['kaccc_oak2']) for y in np.arange(14.68,19.5,.085)]; l.b(35.700,35.712,14.7,19.5,.05,.065,M['kaccc_lwa']); R.out(b,'kaccc_end2',.003); R.out(l,'kaccc_end2l',0,glow=True)
def houses(R):
    """같은 집 두 채의 단면: 달궈진 검은 지붕 / 흰 차열 지붕·단열·벽면 녹화"""
    b=MB(); l=MB(); W_,D,H,RH=1.06,.92,.74,.46
    for k,(x,hot) in enumerate(((22.25,1),(24.15,0))):
        L=T4((x,2.0,0))@RZ(rad(20 if k==0 else 10)); b.fr=L; l.fr=L; wall=M['kaccc_brickw' if hot else 'kaccc_cool']; T=.05; EM=M['kaccc_lember' if hot else 'kaccc_lblue']
        b.b(-.80,.80,-.62,.62,.02,.44,M['kaccc_iron']); b.b(-.83,.83,-.65,.65,.44,.48,M['kaccc_oak2']); l.b(-.80,.80,.625,.632,.035,.05,M['kaccc_lember' if hot else 'kaccc_lmint2']); z=.48; b.b(-.79,.79,-.61,.61,z,z+.012,M['kaccc_plaza' if hot else 'kaccc_moss']); z+=.012; b.b(-W_/2-.02,W_/2+.02,-D/2-.02,D/2+.02,z,z+.035,M['kaccc_conc']); z+=.035; zt=z+H
        [b.b(sg*W_/2-(T if sg>0 else 0),sg*W_/2+(0 if sg>0 else T),-D/2,D/2,z,zt,wall) for sg in(-1,1)]; f0=b.fr; b.fr=f0@Matrix(((1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1)))      # x,z 단면을 y 로 밀어낸다
        b.prism([(-W_/2,z),(W_/2,z),(W_/2,zt),(0,zt+RH),(-W_/2,zt)],-D/2,-D/2+T,wall); nr=Vector((RH,W_/2)).normalized()
        for sg in(-1,1):
            lay=[(0,.022,'kaccc_deck',0),(.022,.034,'kaccc_iron',0),(.034,.056,'kaccc_asph',.05)] if hot else [(0,.022,'kaccc_deck',0),(.022,.094,'kaccc_insul',0),(.094,.118,'kaccc_cool',.05)]
            for d0,d1,m,o_ in lay:
                q=[(sg*(W_/2+.10+nr.x*0),zt-.10*RH/(W_/2)),(0,zt+RH)]; up=(1/nr.y); P0=[(q[0][0]+sg*nr.x*d,q[0][1]+nr.y*d) for d in(d0,d1)]; P1=[(0,q[1][1]+d*up) for d in(d0,d1)]; b.prism([P0[0],P1[0],P1[1],P0[1]],-D/2-.05,D/2+.012+o_,M[m])
            for yy in np.linspace(-D/2-.03,D/2+.04,18): d0,d1=(.056,.066) if hot else (.118,.128); q=(sg*(W_/2+.10),zt-.10*RH/(W_/2)); b.prism([(q[0]+sg*nr.x*d0,q[1]+nr.y*d0),(0,zt+RH+d0/nr.y),(0,zt+RH+d1/nr.y),(q[0]+sg*nr.x*d1,q[1]+nr.y*d1)],yy-.005,yy+.005,M['kaccc_asph' if hot else 'kaccc_cool'])
        b.fr=f0; F2=z+H/2; F3=zt; [b.b(-W_/2+T,W_/2-T,-D/2+T,D/2-.01,q-.024,q,M['kaccc_deck']) for q in(F2,F3)]; b.b(-.06,-.02,-D/2+T,D/2-.05,z,F2-.02,wall); b.b(.10,.14,-D/2+T,D/2-.05,F2,F3-.02,wall)
        if not hot: [b.b(sg*(W_/2+.02)-.02,sg*(W_/2+.02)+.02,-D/2,D/2-.004,z,zt-.02,M['kaccc_insul']) for sg in(-1,1)]; [b.b(sg*(W_/2+.047)-.007,sg*(W_/2+.047)+.007,-D/2,D/2,z,zt-.02,wall) for sg in(-1,1)]
        for x0,zz in((-.29,z),(.24,z),(-.20,F2),(.32,F2)): w=.095; b.b(x0-w,x0+w,-D/2+T-.002,-D/2+T+.004,zz+.12,zz+.30,M['kaccc_hwin']); [b.b(x0+q-.005,x0+q+.005,-D/2+T,-D/2+T+.014,zz+.11,zz+.31,M['kaccc_deck']) for q in(-w,0,w)]; [b.b(x0-w,x0+w,-D/2+T,-D/2+T+.014,zz+q-.005,zz+q+.005,M['kaccc_deck']) for q in(.115,.305)]
        # 살림
        c=M['kaccc_pc' if not hot else 'kaccc_pb']; dk=M['kaccc_deck']; b.b(-.44,-.14,-.18,.04,z,z+.07,c); b.b(-.44,-.14,-.22,-.17,z,z+.15,c); b.b(.08,.38,-.02,.20,z+.115,z+.127,dk); [b.rod((p,q,z),(p,q,z+.118),.006,M['kaccc_blk'],6) for p in(.10,.36) for q in(0,.18)]; [b.b(p-.035,p+.035,.24,.31,z+.06,z+.07,dk) for p in(.16,.30)]; [b.rod((p+u,q,z),(p+u,q,z+.062),.004,M['kaccc_blk'],6) for p in(.16,.30) for u in(-.028,.028) for q in(.25,.30)]
        b.b(-.44,-.04,-.12,.16,F2,F2+.05,dk); b.b(-.43,-.05,-.11,.15,F2+.05,F2+.082,c); b.b(-.43,-.34,-.08,.12,F2+.082,F2+.105,M['kaccc_pa']); b.b(.22,.44,-.36,-.28,F2,F2+.26,dk); b.cyl((.33,.05,F2),.045,.09,M['kaccc_bw'],20)
        for x0,x1,zz in((-.44,-.10,F2-.03),(.02,.44,F2-.03),(-.44,.06,F3-.03),(.18,.44,F3-.03)): l.b(x0,x1,-D/2+.075,-D/2+.09,zz-.008,zz,EM); l.b(x0,x1,D/2-.10,D/2-.09,zz-.008,zz,EM)
        if hot: l.b(-.34,.34,-D/2+.07,D/2-.05,F3+.002,F3+.006,EM); l.b(-.012,.012,-D/2+.07,D/2-.05,F3+RH-.09,F3+RH-.082,EM)
        else: l.b(-.25,.25,-D/2+.08,-D/2+.09,F3+.004,F3+.012,EM)
        b.fr=l.fr=Matrix(); q=L@Vector((0,.8,1.9)); R.glow(q.x,q.y,2.35,1.0,.3,9,(1,.62,.42) if hot else (.80,.94,1)); r=R_(k)
        if not hot:
            for i in range(34): p=L@Vector((W_/2+.075,r.uniform(-.42,.40),z+r.uniform(.02,.58))); one('anthurium_botany_01',R.F,p.x,p.y,p.z,r.random()*6,r.uniform(.13,.22),r.randrange(6))
            for p_,s_ in(((-.70,.48,z-.03),1.5),((-.70,.05,z-.03),1.9),((.72,.50,z-.03),1.2)): p=L@Vector(p_); tree(R,p.x,p.y,p.z,s_,r.random()*6,r.randrange(3))
            b.fr=L; [b.box((-(W_*.25+.085),yy,zt+RH*.5+.105),(.30,.20,.010),M['kaccc_pv'],0,(-math.atan2(RH,W_/2),'Y')) for yy in(-.24,.0,.24)]; b.fr=Matrix()
    R.out(b,'kaccc_house',.002); R.out(l,'kaccc_housel',0,glow=True)
WIN2=(19.75,22.40,25.05,28.15,30.80,33.45)      # 방 2 창 중심(실제 건물의 창 자리, 폭 1.85, 바닥에서 .70~2.60)
def windowwall(R):
    """창 쪽 벽: 세로로 골진 테라코타 판과 참나무 창틀, 창턱을 따라 벽을 훑는 빛, 빛이 스미는 롤스크린"""
    b=R.mb(); w=R.mb(); l=R.mb(); O=M['kaccc_oak2']; E_=M['kaccc_grout']; x0,x1=18.10,35.64; y0,y1=.106,.124; hw=.895; z0,z1=.73,2.57; xs=[x0]+[q for c in WIN2 for q in(c-hw,c+hw)]+[x1]; rc=[]
    for a,c in zip(xs[::2],xs[1::2]): w.b(a,c,y0,y1,.45,3.57,E_); rc.append((a+.03,c-.03,.462,3.56))
    rc+=[(c-hw-.03,c+hw+.03,z_,q) for c in WIN2 for z_,q in((.462,z0-.040),(z1+.040,3.56))]; V=[];Q=[];K_=[]; r=R_(31); m_=9
    for xa,xb,za,zb in rc:      # 골 하나 폭 약 9 cm, 한 장 높이 약 62 cm
        n=max(1,round((xb-xa)/.09)); p=(xb-xa)/n; k=max(1,round((zb-za)/.62)); h=(zb-za)/k
        for i in range(0,n,2):
            for j in range(k):
                t_=r.random()
                for u in(i,i+1):
                    if u>=n: continue
                    cx=xa+p*(u+.5); g=len(V); zs=(za+h*j+.0025,za+h*j+.0065,za+h*(j+1)-.0065,za+h*(j+1)-.0025)
                    for q,z in enumerate(zs): e=.94 if q in(0,3) else 1.; V+=[(cx-(p/2-.0022)*math.cos(math.pi*s/(m_-1))*(.985 if q in(0,3) else 1),y1+.034*e*math.sin(math.pi*s/(m_-1))**.8,z) for s in range(m_)]
                    Q+=[(g+q*m_+s,g+(q+1)*m_+s,g+(q+1)*m_+s+1,g+q*m_+s+1) for q in range(3) for s in range(m_-1)]+[tuple(g+s for s in range(m_)),tuple(g+3*m_+s for s in range(m_-1,-1,-1))]; K_+=[(t_,t_,t_,1)]*(4*m_)
    mesh(R,'kaccc_flute',V,Q,'kaccc_terra',col=np.array(K_),smooth=50)
    for c in WIN2: w.b(c-hw,c+hw,y0,y1,.45,z0,E_); w.b(c-hw,c+hw,y0,y1,z1,3.57,E_); t=.034; [b.b(q-t/2,q+t/2,.075,.196,z0-t,z1+t,O) for q in(c-hw+t/2-.004,c+hw-t/2+.004)]; b.b(c-hw,c+hw,.075,.196,z1,z1+t,O); b.b(c-hw-.02,c+hw+.02,.075,.225,z0-t,z0,O)
    R.out(w,'kaccc_ewall')
    # 롤스크린: 통로 쪽 두 창은 절반 넘게 내려 낮은 햇빛을 거른다
    for c,h in zip(WIN2,(1.25,1.12,.24,.24,.24,.24)): zt=z1-.03; b.cyl((c-hw+.03,.135,zt),.026,2*hw-.06,M['kaccc_iron'],20,axis=Vector((1,0,0))); w=R.mb(); w.b(c-hw+.036,c+hw-.036,.1595,.1605,zt-h,zt,M['kaccc_screen']); o=R.out(w,'kaccc_screen'); b.b(c-hw+.036,c+hw-.036,.153,.167,zt-h-.022,zt-h,O)
    b.b(18.12,35.62,.705,.735,2.84,3.10,O); b.b(18.12,35.62,.12,.735,3.10,3.125,M['kaccc_iron']); [b.rod((x,.72,3.12),(x,.72,3.58),.005,M['kaccc_iron'],6) for x in np.arange(18.8,35.6,2.4)]      # 창 위 갓: 안에 숨은 선조명은 벽만 비춘다
    l.b(18.2,35.5,.162,.172,.452,.459,M['kaccc_lwa']); R.out(b,'kaccc_wframe',.003,True); R.out(l,'kaccc_wallsl',0,glow=True)
    for x in(20.9,26.9,32.9): R.glow(x,.215,.475,5.6,.05,9,(1,.80,.55),up=True)
    for c in WIN2: o=daylight(R,c,.30,1.66,1.75,1.75,240); o.matrix_world=o.matrix_world@Matrix.Rotation(math.pi/2,4,'X')      # 창에서 드는 낮 빛(방 안쪽을 향한다)
def rest(R,x,y):
    """쉬는 자리: 소파와 의자 둘, 낮은 탁자 위에 눕혀 둔 책 세 권"""
    b=R.mb(); b.b(x-2.2,x+2.2,y-1.6,y+1.5,.02,.034,M['r_rug']); R.out(b,'kaccc_rug',.006); place('sofa_03',R.F,x,y+1.0,.03,0); place('coffee_table_round_01',R.F,x,y-.2,.034); [place('mid_century_lounge_chair',R.F,x+s*1.5,y-1.0,.034,-s*2.6) for s in(-1,1)]; place('ceramic_vase_01',R.F,x-.25,y-.05,TBL,0,.8)
    b=MB(); z=TBL+.001; pg=mat('kaccc_page','#e8e0cc',.9)
    for w,d,h,ro,c in((.21,.28,.026,.5,'kaccc_pc'),(.19,.255,.020,.72,'kaccc_pa'),(.15,.21,.017,.36,'kaccc_pb')): b.fr=T4((x+.12,y-.22,z))@RZ(ro); b.b(-w/2,w/2,-d/2,d/2,0,.0022,M[c]); b.b(-w/2,w/2,-d/2,d/2,h-.0022,h,M[c]); b.b(-w/2,-w/2+.0025,-d/2,d/2,0,h,M[c]); b.b(-w/2+.002,w/2-.004,-d/2+.004,d/2-.004,.002,h-.002,pg); z+=h+.0004
    b.fr=Matrix(); R.out(b,'kaccc_books',.0006)
TBL=.525
def study2(R):
    """안쪽: 함께 쓰는 긴 탁자, 견본 벽, 쉬는 자리"""
    b=R.mb(); l=R.mb(); O=M['kaccc_oak2']; r=R_(14); x0,x1,y=20.6,25.2,17.1; b.b(x0,x1,y-.55,y+.55,.70,.745,O); [b.b(x-.03,x+.03,y-.45,y+.45,.02,.70,M['kaccc_iron']) for x in(x0+.5,x1-.5)]; b.b(x0+.5,x1-.5,y-.02,y+.02,.35,.41,M['kaccc_iron'])
    for x in np.arange(x0+.55,x1-.2,.88): place('wooden_stool_01',R.F,x,y-.95+r.uniform(-.06,.06),.02,r.random()*6,1.05); place('wooden_stool_01',R.F,x+.1,y+.95+r.uniform(-.06,.06),.02,r.random()*6,1.05)
    for x,ob,s in((20.95,'clipboard',1),(21.6,'office_notepads',1),(22.2,'wooden_bowl_01',.9),(23.1,'clipboard',1),(23.7,'stationery_supplies',1),(24.4,'office_notepads',1),(24.8,'jug_01',.9)): place(ob,R.F,x,y+r.uniform(-.3,.3),.747+(.035 if ob=='stationery_supplies' else 0),r.random()*6,s)
    for x in(21.4,22.9,24.4): place('hanging_industrial_lamp',R.F,x,y,3.34,r.random(),.95); l.sph((x,y,2.10),.035,M['kaccc_lwh'],10); R.glow(x,y,2.0,.35,.35,16,(1,.80,.56))
    b.b(19.0,27.2,19.50,19.585,.55,2.75,M['kaccc_felt2']); b.b(18.9,27.3,19.47,19.59,2.75,2.80,O); b.b(18.9,27.3,19.40,19.59,.50,.55,O); l.b(19.0,27.2,19.44,19.455,2.735,2.748,M['kaccc_lwa'])
    sw=['kaccc_bw','kaccc_plaza','kaccc_cush','kaccc_brick','kaccc_conc','kaccc_deck','kaccc_deck','kaccc_oak2','kaccc_pa','kaccc_pb','kaccc_steel','kaccc_insul','kaccc_pv','kaccc_bs','kaccc_cloth']
    for i in range(12):
        for j in range(4):
            if r.random()<.18: continue
            x=19.35+i*.66; z=.78+j*.48; b.b(x,x+.52,19.475,19.50,z,z+.38,M[r.choice(sw)])
    R.out(b,'kaccc_study',.003); R.out(l,'kaccc_studyl',0,glow=True); rest(R,31.6,17.2); plant(R,34.9,15.6,'pachira_aquatica_01',1.05,1.); plant(R,28.5,18.8,'pachira_aquatica_01',1.1,2.); plant(R,34.9,18.7,'pachira_aquatica_01',1.0,4.)
    for x in(20.5,23.,25.6): R.glow(x,19.0,2.6,2.2,.2,10,(1,.84,.62))
    R.glow(31.6,17.2,3.2,2.4,1.6,34,(1,.80,.58)); R.light(27,17.3,3.3,14,1.6,360,(.98,.96,.93))
def room2(R):
    clock(R,'kaccc_clock',*TC,PER8)
    b=R.mb(); b.b(18.4,35.40,.6,11.36,.02,.028,M['kaccc_thermo']); o=R.out(b,'kaccc_heatfloor',0,glow=True); b=R.mb(); [b.b(18.36,35.40,y-.02,y+.02,.02,.031,M['kaccc_steel']) for y in(.58,11.38)]; b.b(18.36,18.40,.58,11.38,.02,.031,M['kaccc_steel']); R.out(b,'kaccc_trim',.001)
    tree_shade(R); seat(R); heatceil(R); heatwall(R); houses(R); windowwall(R); study2(R); corridor(R,18,36)
    for x,y in((20.4,3),(20.6,9.2),(34.2,2.4),(34.2,9.4)): R.glow(x,y,3.17,2.4,2.2,95,(1,.33,.10))
    R.glow(*TC,3.52,7.8,7.8,430,(1,.47,.20)); R.glow(*TC,2.42,4.2,4.2,34,(.84,1,.95))
    for q in np.arange(0,TAU-.01,TAU/9): R.glow(TC[0]+3.2*math.cos(q),TC[1]+3.2*math.sin(q),.42,.5,.5,34,(1,.94,.82),up=True)
    for q in np.arange(.3,TAU,TAU/6): R.glow(TC[0]+1.0*math.cos(q),TC[1]+1.0*math.sin(q),.62,.25,.25,5.5,(1,.93,.80),up=True)
    R.light(27,6,3.3,12,8,520,(.94,.97,1)); daylight(R,27,6,3.30,14,9.5,2050); daylight(R,27,17.3,3.3,15,3,1100); daylight(R,27,6,3.34,15,10,1500,up=True); daylight(R,27,16,2.9,15,5,420,up=True)
def build(R):
    import os; which=os.environ.get('KACCC_ROOM','12'); mats1(); mats2(); shell(R,fl=('kaccc_floor','kaccc_floor2'),ceil=('open','open'),wall='kaccc_wall',door='kaccc_oak')
    if '1' in which: room1(R)
    if '2' in which: room2(R)
