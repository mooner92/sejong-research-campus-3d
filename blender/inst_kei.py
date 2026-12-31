"""한국환경연구원(KEI) 9층: 살아 있는 지구 — 기후·대기·물·순환경제·환경평가. 배치와 사물은 창작.
지형(금강 유역·세종)과 물길, 도시 모형은 공개 지형·지도 자료에서 만든다(tex_kei.py)"""
from real import *
from PIL import Image
V3=Vector; T4=Matrix.Translation; RZ=lambda a:Matrix.Rotation(a,4,'Z')
def new(name,me,F,glow=False): o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.matrix_world=F; (glow and o.__setitem__('lg','glow')); return o
def img(n,cs='sRGB'):
    i=bpy.data.images.load(n if n[0]=='/' else I.TX+n,check_existing=True); i.colorspace_settings.name=cs; return i
# ---- 동작: 방마다 한 이야기. 카메라가 있는 방만 움직이고 나머지 방은 첫 장에 멈춰 있는다
ACT={0:10,1:10,2:10,3:12,4:12}                       # 동작 한 바퀴(초)
EDGE=(-99,18,35,52,69,999); FI=[None]; KN={}; sm=I.smooth; fr=lambda a,b,k:sm((k-a)/(b-a))
def sec(t,i):
    """방 i 의 동작 시각 0..T"""
    c=bpy.context.scene.camera; x=(FI[0]@c.location).x if c else None; return I.lt(t,ACT[i]) if x is None or EDGE[i]<=x<EDGE[i+1] else 0.
def ani(o,i,fn): o.name='0'+o.name; I.anim(o,'fn',lambda t:fn(sec(t,i))); return o      # 이름 앞의 0: 물체 목록 맨 앞에 놓여 빨리 찾힌다(물체가 수천 개)
def kf(k,K,i): return I.keys(k+I.T0,K,ACT[i])         # 자세 표(초, 값). 마지막 뒤에는 처음 값으로 돌아간다
def knob(N,k,v=0.):
    """동작이 돌리는 재질 값. 같은 이름은 함께 움직인다"""
    n=N.n('ShaderNodeValue'); n.outputs[0].default_value=v; KN.setdefault(k,[]).append(n); return n.outputs[0]
def turn(**q):
    for k,v in q.items():
        for n in KN.get(k,()): n.outputs[0].default_value=v
def cue(R,i,fn):
    """재질 값을 움직이는 보이지 않는 물체"""
    b=R.mb(); b.b(-.01,.01,-.01,.01,-1.3,-1.29,M['r_blk']); o=R.out(b,f'kei_cue{i}',0)
    def f(k): fn(k); return Matrix.Identity(4)
    ani(o,i,f)
def glide(u,r=.25):
    """0→1: 천천히 떠나 고른 빠르기로 가다가 천천히 멈춘다(r: 빨라지고 느려지는 구간의 몫)"""
    u=min(max(u,0.),1.); f=lambda v:r*(v**3-v**4/2); return (f(u/r) if u<r else r/2+u-r if u<1-r else 1-r-f((1-u)/r))/(1-r)
ss=lambda N,v,a,b:N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=v,i1=a,i2=b).outputs[0]
OFF=Matrix.Scale(1e-4,4)
def calm(m):
    """움직이는 발광체를 조명 목록에서 뺀다. 넣어 두면 장마다 빛을 뽑는 순서가 달라져 가만히 있는 벽과 잎까지 자글거린다"""
    m.cycles.emission_sampling='NONE'; return m
def emat(name,file,e,base='#050708',rough=.25,alb=None,coat=0,alpha=False):
    """그림이 빛나는 재질(UV). alb: 밑칠 그림"""
    if name in M: return M[name]
    m=mat(name,base,rough,coat=coat); N,p=nt(m); uv=N.n('ShaderNodeUVMap').outputs[0]; t=N.n('ShaderNodeTexImage',{'extension':'EXTEND'},Vector=uv); t.image=img(file); N.t.links.new(t.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=e
    if alpha: N.t.links.new(N.math('MULTIPLY',t.outputs[1],e),p.inputs['Emission Strength'])
    if alpha: N.t.links.new(N.math('ADD',N.math('MULTIPLY',t.outputs[1],.86),.14),p.inputs['Alpha'])
    if alb: a=N.n('ShaderNodeTexImage',{'extension':'EXTEND'},Vector=uv); a.image=img(alb); N.t.links.new(a.outputs[0],p.inputs['Base Color'])
    return m
def chip(name,cols,scale=60,rough=.35,coat=.2,base='#f0efe8',cov=.72):
    """재생 플라스틱 판: 색 조각이 섞인 테라초 무늬"""
    if name in M: return M[name]
    m=mat(name,base,rough,coat=coat); N,p=nt(m); c=N.n('ShaderNodeTexCoord').outputs['Object']; w=N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=c,i1=N.n('ShaderNodeVectorMath',{'operation':'SCALE'},i0=N.n('ShaderNodeTexNoise',Vector=c,Scale=scale*.7).outputs[1]).outputs[0]); w.inputs[1].links[0].from_node.inputs['Scale'].default_value=.6/scale
    v=N.n('ShaderNodeTexVoronoi',Vector=w.outputs[0],Scale=scale); s=N.n('ShaderNodeSeparateColor',i0=v.outputs['Color']); r=N.n('ShaderNodeValToRGB',i0=s.outputs[0]); r.color_ramp.interpolation='CONSTANT'; e=r.color_ramp.elements
    while len(e)<len(cols): e.new(.5)
    for i,(q,k) in enumerate(zip(e,cols)): q.position=i/len(cols); q.color=hexc(k)
    f=N.math('LESS_THAN',s.outputs[1],cov); N.t.links.new(N.mix(f,hexc(base),r.outputs[0]),p.inputs['Base Color']); return m
def shard(name,cols,s=16,base='#f0efe8',cov=(.62,.55,.40),rough=.34,coat=.25,heap=False):
    """재생 플라스틱 판: 크고 작은 조각이 세 켜로 박힌 압착판. 조각마다 색과 윤이 다르고 사이는 바탕이 메운다. heap: 통에 쌓인 플레이크(조각마다 기울기가 다르다)"""
    if name in M: return M[name]
    m=mat(name,base,rough,coat=coat); N,p=nt(m); c=N.n('ShaderNodeTexCoord').outputs['Object']; q=N.n('ShaderNodeVectorMath',{'operation':'SCALE'},i0=N.n('ShaderNodeTexNoise',Vector=c,Scale=s*.8,Detail=2).outputs[1]); q.inputs['Scale'].default_value=.55/s; c=N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=c,i1=q.outputs[0]).outputs[0]
    col=N.mix(N.noise(c,s*.35,3),tuple(v*.90 for v in hexc(base)[:3])+(1,),hexc(base)); hi=0.; ro=rough
    for i,(k,cv,ed) in enumerate(((6.2,cov[2],.10),(2.6,cov[1],.07),(1.,cov[0],.055))):
        off=N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=c,i1=(i*3.7,i*1.9,i*5.3)).outputs[0]; v=N.n('ShaderNodeTexVoronoi',Vector=off,Scale=s*k); e=N.n('ShaderNodeTexVoronoi',{'feature':'DISTANCE_TO_EDGE'},Vector=off,Scale=s*k).outputs['Distance']; h=N.n('ShaderNodeSeparateColor',i0=v.outputs['Color']); r=N.n('ShaderNodeValToRGB',i0=h.outputs[0]); r.color_ramp.interpolation='CONSTANT'; el=r.color_ramp.elements
        while len(el)<len(cols): el.new(.5)
        for j,(z,kc) in enumerate(zip(el,cols)): z.position=j/len(cols); z.color=hexc(kc)
        a=N.math('MULTIPLY',N.math('LESS_THAN',h.outputs[1],cv),N.n('ShaderNodeMapRange',i0=N.math('SUBTRACT',e,N.math('MULTIPLY',h.outputs[2],.16 if not heap else .02)),i1=ed*.6 if not heap else .0,i2=ed if not heap else .03).outputs[0]); cc=N.n('ShaderNodeHueSaturation',Value=N.math('ADD',.78,N.math('MULTIPLY',h.outputs[2],.44)),Color=r.outputs[0]).outputs[0]; col=N.mix(a,col,cc); hi=N.math('ADD',N.math('MULTIPLY',hi,N.math('SUBTRACT',1,a)),N.math('MULTIPLY',a,N.math('ADD',.3,h.outputs[2]))); ro=N.math('ADD',N.math('MULTIPLY',ro,N.math('SUBTRACT',1,a)),N.math('MULTIPLY',a,N.math('ADD',.10,N.math('MULTIPLY',h.outputs[0],.34))))
    N.t.links.new(col,p.inputs['Base Color']); N.t.links.new(ro,p.inputs['Roughness']); N.t.links.new(N.n('ShaderNodeBump',Strength=.9 if heap else .16,Distance=.006 if heap else .0012,Height=hi).outputs[0],p.inputs['Normal']); return m
def mats_kei():
    pbr('kei_slate','granite_tile',2.4,rough=.32,bump=.12,val=.5,sat=.25); pbr('kei_pale','brushed_concrete',3.0,rough=.5,bump=.15,val=1.15,sat=.15); pbr('kei_basalt','concrete_wall_008',2.0,bump=1.2,val=.32,sat=.3); pbr('kei_felt','poly_wool_herringbone',.4,tint='#cfe0ac',bump=1.5); mat('kei_white','#f8f7f3',.85); pbr('kei_walk','brushed_concrete',2.6,rough=.24,bump=.10,val=2.3,sat=.10); pbr('kei_ply','oak_veneer_01',1.1,rough=.85,bump=.4,val=1.15); pbr('kei_soil','forest_ground_06',.7,bump=2,val=.8)
    mat('kei_lac','#f4f5f2',.18,coat=.6); mat('kei_gun','#23282a',.32,.85); mat('kei_steel','#d5dbdd',.16,1); mat('kei_brass','#b89a5e',.24,1); mat('kei_void','#07090a',.6)
    mat('kei_lw','#eafff8',.5,emit=7); mat('kei_lwf','#e2fff6',.4,emit=2.6); mat('kei_lwarm','#fff0d8',.5,emit=7); mat('kei_lt','#52e6dc',.5,emit=5); mat('kei_lg','#a5f08a',.5,emit=4); mat('kei_lgf','#a5f08a',.5,emit=1.8); mat('kei_la','#ffbe62',.5,emit=4); mat('kei_soft','#e6fff8',.6,emit=1.3); mat('kei_wsoft','#fff3e2',.6,emit=1.7); mat('kei_model','#f3f2ec',.55); mat('kei_bldm','#fffdf6',.45,emit=.22); mat('kei_mbase','#3d4a48',.5); mat('kei_rim','#c9f7a6',.4,emit=2.4); mat('kei_drop','#c9fbff',.1,emit=3.2)
    # 지구: 발광 패널 구체
    m=mat('kei_globe','#ffffff',.3,coat=.35); N,p=nt(m); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']); t=N.n('ShaderNodeTexEnvironment',Vector=N.n('ShaderNodeCombineXYZ',i0=q.outputs[0],i1=N.math('MULTIPLY',q.outputs[1],-1),i2=q.outputs[2]).outputs[0]); t.image=img('kei_globe.jpg'); N.t.links.new(N.n('ShaderNodeHueSaturation',Saturation=1.1,Value=.42,Color=t.outputs[0]).outputs[0],p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeHueSaturation',Saturation=1.18,Value=1.,Color=t.outputs[0]).outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=.85
    # 못: 검은 바닥 위 얕은 물. 잔물결은 멈춰 있고, 강물이 떨어지는 하구에서만 둥근 물결이 퍼진다
    m=mat('kei_pool','#03191c',.015,coat=0); N,p=nt(m); p.inputs['IOR'].default_value=1.33; c=N.n('ShaderNodeTexCoord').outputs['Object']; off=lambda a,b:N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=c,i1=(a*2.75,b*2.75,0)).outputs[0]
    n=N.math('ADD',N.noise(off(.16,.05),3.2,2,.5),N.noise(off(-.07,.19),7.5,2,.5)); q=N.n('ShaderNodeVectorMath',{'operation':'DISTANCE'},i0=c,i1=(*MOUTH,.11)).outputs['Value']; MOUTHN.append(q.node)
    n=N.math('ADD',n,N.math('MULTIPLY',N.math('MULTIPLY',N.math('SINE',N.math('MULTIPLY',N.math('SUBTRACT',N.math('DIVIDE',q,.20),knob(N,'ripp')),2*math.pi)),N.math('EXPONENT',N.math('MULTIPLY',q,-1.5))),knob(N,'ripa',.5))); N.t.links.new(N.n('ShaderNodeBump',Strength=.055,Distance=.05,Height=n).outputs[0],p.inputs['Normal'])
    # 물벽: 돌 위로 흘러내리는 얇은 물
    m=mat('kei_fall','#1c2b2d',.12,coat=1); N,p=nt(m); c=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']); n=N.noise(roll(N,N.math('MULTIPLY',c.outputs[1],26),c.outputs[2],4.,.7,knob(N,'fallw')),1.,3,.6); N.t.links.new(N.n('ShaderNodeBump',Strength=.9,Distance=.02,Height=n).outputs[0],p.inputs['Normal']); k=N.math('POWER',N.math('MAXIMUM',N.math('SUBTRACT',n,.42),0),1.6); N.t.links.new(N.math('MULTIPLY',k,9),p.inputs['Emission Strength']); p.inputs['Emission Color'].default_value=hexc('#8ff1f2')
    # 빙하 코어
    m=mat('kei_ice','#cfeef5',.18,coat=.6); N,p=nt(m); c=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']); n=N.n('ShaderNodeTexNoise',{'noise_dimensions':'1D'},W=N.math('MULTIPLY',c.outputs[0],9),Detail=6,Roughness=.7).outputs[0]; k=N.ramp(n,[(.3,'#2f8fae'),(.45,'#8fd8e6'),(.55,'#e9fbff'),(.7,'#6fc3d8')]); N.t.links.new(k,p.inputs['Base Color']); N.t.links.new(k,p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=1.5
    G=['#5fb98a','#2f8f86','#e8c25a','#d9724f','#f1efe6','#3c5f73']
    chip('kei_c0',G,30); chip('kei_c1',['#2f8f86','#8fd0c4','#d8efe6','#1f5f63'],24,base='#e8f2ee'); chip('kei_c2',['#e8a24a','#f3d27a','#d9724f','#fff2d8'],26,base='#f6ead0'); chip('kei_c3',['#7fb56a','#3f7d4a','#c9dd9a','#eef3dc'],22,base='#eef0e2'); chip('kei_c4',['#26343a','#51686e','#a7b6b6','#e6eae8'],30,base='#1a2224'); chip('kei_c5',['#d9724f','#f0b7a0','#fff3ee','#a9462f'],24,base='#f8e7e0'); chip('kei_c6',['#ffffff','#d5dcd8','#9fb0aa'],34,base='#f7f7f3',cov=.5)
    chip('kei_c3f',['#7fb56a','#3f7d4a','#c9dd9a','#eef3dc','#d9a441'],70,base='#e8ebda'); chip('kei_flake',G,26,rough=.25,coat=.5,cov=1.); chip('kei_glassy',['#2e8f5f','#5fc48c','#1c6a4a','#a9e4c4'],30,rough=.08,coat=1,cov=1.)
    glass('kei_acr','#f2fffb',.05,.01,.03); mat('kei_pet','#d9f1f2',.04,trans=.95); mat('kei_petg','#3fae74',.05,trans=.9); mat('kei_petb','#7a4a22',.05,trans=.85); mat('kei_leafy','#5f9a46',.8); mat('kei_leafd','#3c7035',.85); mat('kei_leafl','#8fbf5f',.8)
    for i,c in enumerate(['#0f8f80','#4f9f55','#d9a441','#c9623f','#cfe3da','#23738f','#8fb552']):     # 반투명 재생 플라스틱
        m=mat(f'kei_p{i}',c,.28,trans=.35,coat=.3); p=nt(m)[1]; p.inputs['Emission Color'].default_value=hexc(c); p.inputs['Emission Strength'].default_value=.16
    # 바람 줄기: 맑은 흰빛 → 청록 → 잎빛 → 도시를 지나며 옅은 호박빛
    for nm,mv in(('kei_flow',1),('kei_flowb',0)):
        m=mat(nm,'#06181a',.4); N,p=nt(m); ph=knob(N,'wind') if mv else 0.; am=N.math('ADD',.34,N.math('MULTIPLY',knob(N,'windv',1.),.66)) if mv else 1.; u=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); f=N.math('FRACT',N.math('SUBTRACT',N.math('ADD',N.math('MULTIPLY',u.outputs[0],2.0),N.math('MULTIPLY',u.outputs[1],7.31)),N.math('ADD',ph,.2))); fd=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=u.outputs[0],i1=.84,i2=1.,i3=1.,i4=.0).outputs[0]
        col=N.ramp(u.outputs[0],[(0,'#eafff9'),(.10,'#8df3ea'),(.36,'#20c3cf'),(.62,'#2bd3b4'),(.82,'#7fe6c0'),(1,'#e6f7cf')]); hv=N.math('FRACT',N.math('MULTIPLY',u.outputs[1],23.71)); ac=N.math('MULTIPLY',N.math('LESS_THAN',hv,.12),N.n('ShaderNodeMapRange',Value=u.outputs[0],i1=.25,i2=.55).outputs[0]); N.t.links.new(N.mix(ac,col,hexc('#ffb347')),p.inputs['Emission Color']); e0=N.math('ADD',.4,N.math('MULTIPLY',u.outputs[0],.35)); e1=N.math('MULTIPLY',N.math('ADD',e0,N.math('MULTIPLY',N.math('POWER',f,2.4),4.8)),am)
        if mv: lp=N.n('ShaderNodeLightPath').outputs['Is Camera Ray']; e1=N.math('ADD',N.math('MULTIPLY',e1,lp),N.math('MULTIPLY',N.math('ADD',e0,1.41),N.math('SUBTRACT',1,lp)))       # 방을 비추는 빛은 늘 같게: 줄기만 흐르고 방 전체가 어두워졌다 밝아지지 않는다
        al=N.math('MULTIPLY',fd,N.math('SUBTRACT',1,N.math('MULTIPLY',N.math('SUBTRACT',1,am),N.math('MULTIPLY',lp,1.15)))) if mv else fd; N.t.links.new(N.math('MULTIPLY',e1,fd),p.inputs['Emission Strength']); N.t.links.new(al,p.inputs['Alpha'])
    # 잔물결 스테인리스 천장
    m=mat('kei_ripple','#dfe9ea',.05,1)
def roll(N,x,z,L,r,ph):
    """아래로 흐르며 되풀이되는 무늬 좌표: 높이 z 를 둘레 L 의 원에 감는다. ph 가 1 늘면 제자리"""
    a=N.math('MULTIPLY',N.math('ADD',N.math('DIVIDE',z,L),ph),2*math.pi); return N.n('ShaderNodeCombineXYZ',i0=x,i1=N.math('MULTIPLY',N.math('SINE',a),r),i2=N.math('MULTIPLY',N.math('COSINE',a),r)).outputs[0]
MOUTH=[44.,8.6]; MOUTHN=[]
VEG={}
def veg(R,name,suf,x,y,z=0,rot=0,s=1.,tilt=None,F=None):
    """여러 그루가 한 파일에 떨어져 놓인 식물 모델에서 한 그루만 골라 제자리에 심는다"""
    k=name+suf
    if k not in VEG:
        a=asset(name); O=[o for o in a.objects if o.name.split('.')[0].endswith('_'+suf)]; c=bpy.data.collections.new('A_'+k); [c.objects.link(o) for o in O]; c.instance_offset=O[0].location; VEG[k]=c
    o=bpy.data.objects.new('i_'+k,None); o.instance_type='COLLECTION'; o.instance_collection=VEG[k]; bpy.context.scene.collection.objects.link(o); m=(F or R.F)@T4((x,y,z))@RZ(rot); o.matrix_world=(m@tilt if tilt else m)@Matrix.Scale(s,4); return o
def tree(R,x,y,s=1.3,rot=0,v='d'):
    b=R.mb(); b.lathe((x,y,.02),[(.001,0),(.25,0),(.29,.03),(.33,.5),(.31,.52),(.28,.46),(.001,.45)],M['r_wht'],48); b.cyl((x,y,.42),.285,.03,M['kei_soil'],32); R.out(b,'pot',0,True); veg(R,'pachira_aquatica_01',v,x,y,.44,rot,s)
def greens(R,pts,seed=0,s=(.7,1.15)):
    r=R_(seed)
    for x,y,z in pts:
        n,v=r.choice([('fern_02','b'),('fern_02','c'),('fern_02','c'),('calathea_orbifolia_01','a'),('calathea_orbifolia_01','c'),('anthurium_botany_01','b')]); veg(R,n,v,x,y,z,r.random()*6.28,r.uniform(*s))
def bed(R,x0,x1,y0,y1,seed=0,h=.3,m='kei_basalt',n=None,led=True):
    """낮은 화단"""
    b=R.mb(); b.b(x0,x1,y0,y1,.05,h,M[m]); b.b(x0+.04,x1-.04,y0+.04,y1-.04,h-.02,h+.004,M['kei_soil']); b.b(x0+.04,x1-.04,y0+.04,y1-.04,.02,.05,M['kei_void']); R.out(b,'bed',.008)
    if led: q=R.mb(); [q.b(*k,.028,.04,M['kei_lg']) for k in((x0+.03,x1-.03,y1-.045,y1-.03),(x0+.03,x0+.045,y0+.03,y1-.03))]; R.out(q,'bedl',0,glow=True)
    r=R_(seed+90); n=n or int((x1-x0)*(y1-y0)*9); greens(R,[(r.uniform(x0+.12,x1-.12),r.uniform(y0+.1,y1-.1),h-.01) for _ in range(n)],seed)
def surf(R,name,X,Y,Z,m,UV_=True,glow=False,smooth=True,tilt=None):
    """높이 격자 → 면. X,Y,Z: (k,n)"""
    k,n=Z.shape; me=bpy.data.meshes.new(name); me.vertices.add(k*n); me.vertices.foreach_set('co',np.stack([X,Y,Z],-1).astype('f4').ravel()); i=np.arange(k*n).reshape(k,n); f=np.stack([i[1:,:-1],i[1:,1:],i[:-1,1:],i[:-1,:-1]],-1).reshape(-1,4)
    a=np.array([X[1,0]-X[0,0],Y[1,0]-Y[0,0]]); c=np.array([X[0,1]-X[0,0],Y[0,1]-Y[0,0]])
    if c[0]*-a[1]+c[1]*a[0]<0: f=f[:,::-1]
    me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,4)); me.polygons.foreach_set('use_smooth',np.full(len(f),smooth)); me.update(calc_edges=True)
    if UV_: u=np.stack(np.meshgrid(np.linspace(0,1,n),np.linspace(1,0,k)),-1).reshape(-1,2); me.uv_layers.new(name='UVMap').data.foreach_set('uv',u[f.ravel()].astype('f4').ravel())
    me.materials.append(m); return new(name,me,R.F,glow)
def skirt(b,X,Y,Z,z0,m):
    """지형 모형 옆면"""
    for L in((np.s_[0,:]),(np.s_[-1,:]),(np.s_[:,0]),(np.s_[:,-1])):
        x,y,z=X[L],Y[L],Z[L]; n=len(x); v=[(x[i],y[i],z0) for i in range(n)]+[(x[i],y[i],z[i]) for i in range(n)]; b.add(v,[(i,i+1,n+i+1,n+i) for i in range(n-1)],m)
def disc(R,name,cx,cy,z,r,m,n=128,r0=0,glow=False,down=False):
    """그림을 얹는 원판. 그림의 위쪽이 창 쪽(-y)을 향함"""
    a=np.linspace(0,2*math.pi,n,endpoint=False); v=[(cx-r*math.cos(t),cy-r*math.sin(t),z) for t in a]; me=bpy.data.meshes.new(name); me.from_pydata(v,[],[tuple(range(n))]); me.uv_layers.new(name='UVMap').data.foreach_set('uv',[q for t in a for q in(.5+.5*math.cos(t),.5+.5*math.sin(t))]); me.materials.append(m); return new(name,me,R.F,glow)
def hoop(b,c,r,w,h,m,n=128): b.lathe(c,[(r,0),(r+w,0),(r+w,h),(r,h),(r,0)],m,n)
def ringpath(F,name,rad,tilt,rot,r,m,sp=0,glow=False,seg=160,flat=None):
    """기울어진 고리"""
    b=MB()
    if flat: b.lathe((0,0,0),[(rad,-flat/2),(rad+r,-flat/2),(rad+r,flat/2),(rad,flat/2),(rad,-flat/2)],m,seg)
    else: b.lathe((0,0,0),[(rad+r*math.cos(t),r*math.sin(t)) for t in np.linspace(0,2*math.pi,9)],m,seg)
    o=b.obj(name,0,True); o.matrix_world=F@RZ(rot)@Matrix.Rotation(tilt,4,'X'); (glow and o.__setitem__('lg','glow')); (sp and I.anim(o,'rotz',sp,0)); return o
def ceil_flat(R,x0,x1,y0,y1,led=()):
    """흰 평천장 띠 + 선조명"""
    c=R.mb(); c.b(x0,x1,y0,y1,CEIL,CEIL+.05,M['r_ceil'])
    for y in led: c.b(x0+.5,x1-.5,y-.025,y+.025,CEIL-.012,CEIL+.002,M['r_led']); [R.light(x,y,CEIL-.02,3.6,.07,60) for x in np.arange(x0+2.2,x1-1,4.2)]
    R.out(c,'cf',0)
def contour(Z,t):
    """격자 Z 에서 값 t 의 등고선(닫힌 고리들). 좌표는 (열,행)"""
    k,n=Z.shape; S={}; e=lambda a,b,p,q:(p[0]+(q[0]-p[0])*(t-a)/(b-a),p[1]+(q[1]-p[1])*(t-a)/(b-a))
    for j in range(k-1):
        r0,r1=Z[j],Z[j+1]
        for i in range(n-1):
            v=(r0[i],r0[i+1],r1[i+1],r1[i]); c=sum((v[q]>t)<<q for q in range(4))
            if c in(0,15): continue
            P=((i,j),(i+1,j),(i+1,j+1),(i,j+1)); K=(('h',i,j),('v',i+1,j),('h',i,j+1),('v',i,j)); X=[]
            for q in range(4):
                a,b=v[q],v[(q+1)%4]
                if (a>t)!=(b>t): X.append((K[q],e(a,b,P[q],P[(q+1)%4]),a>t))
            for u in range(0,len(X),2): A,B=X[u],X[u+1]; S.setdefault(A[0],[A[1],[]])[1].append(B[0]); S.setdefault(B[0],[B[1],[]])[1].append(A[0])
    L=[]
    while S:
        k0=next(iter(S)); c=k0; pv=None; p=[]
        while c in S:
            q,nb=S.pop(c); p.append(q); d=[m for m in nb if m in S]; pv=c; c=d[0] if d else None
        if len(p)>8: L.append(p)
    return L
def curve(R,name,loops,z,ext,m,bev=0,fill=True,glow=False):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='2D' if fill else '3D'; c.fill_mode='BOTH' if fill else 'FULL'; c.extrude=ext if fill else 0; c.bevel_depth=bev; c.bevel_resolution=1
    for p in loops: s=c.splines.new('POLY'); s.points.add(len(p)-1); s.points.foreach_set('co',[q for x,y in p for q in(x,y,0,1)]); s.use_cyclic_u=True
    c.materials.append(m); o=bpy.data.objects.new(name,c); bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@T4((0,0,z)); (glow and o.__setitem__('lg','glow')); return o
def orbit(o,F,c,w):
    """기둥 c 둘레를 도는 물체"""
    B=o.matrix_world.copy(); C=F@T4(c); L=C.inverted()@B; Bi=B.inverted(); I.anim(o,'fn',lambda t:Bi@C@RZ(w*t)@L)
def walk(R,x0,x1):
    """동선 바닥: 밝은 연마 콘크리트 + 양옆 매립 선조명"""
    b=R.mb(); b.b(x0,x1,11.45,14.55,.02,.0235,M['kei_walk']); [b.b(x0,x1,y-.03,y+.03,.02,.0245,M['kei_brass']) for y in(11.45,14.55)]; R.out(b,'kei_path',0); g=R.mb(); [g.b(x0,x1,y-.009,y+.009,.02,.0255,M['kei_lwf']) for y in(11.45,14.55)]; R.out(g,'kei_pathl',0,glow=True)
def kiosk(R,x,y,rot,file,w=.92,h=.56):
    """얇은 안내 화면대"""
    L=T4((x,y,0))@RZ(rot); b=MB(R.F@L); b.b(-.3,.3,-.2,.2,.02,.035,M['kei_gun']); b.box((0,0,.5),(.42,.05,.95),M['r_oak']); b.box((0,-.02,1.02),(w+.05,h+.05,.022),M['kei_gun'],0,(math.radians(24),'X')); b.obj('kio',.004)
    m=emat('kei_k_'+file.split('.')[0],file,1.5); a=math.radians(24); c,s=math.cos(a),math.sin(a); me=bpy.data.meshes.new('kios'); me.from_pydata([(q*w/2,-.02+p*h/2*c-.013*s,1.02+p*h/2*s+.013*c) for q,p in((-1,-1),(1,-1),(1,1),(-1,1))],[],[(0,1,2,3)]); me.uv_layers.new(name='UVMap').data.foreach_set('uv',[0,.05,1,.05,1,.95,0,.95]); me.materials.append(m); new('kios',me,R.F@L,True)

# ================= 1 기후: 천장에 매달린 지구, 태풍처럼 감기는 참나무 살, 바닥 기온 고리
def room1(R):
    F=R.F; b=R.mb(); s=R.mb(); g=R.mb(); cx,cy,cz,r=9.7,6.9,1.93,1.42
    o=MB(); o.sph((0,0,0),r,M['kei_globe'],72); o=o.obj('kei_globe',smooth=True); o['lg']='glow'; o.matrix_world=F@T4((cx,cy,cz))@Matrix.Rotation(-.41,4,'Y')@RZ(.6)
    s.cyl((cx,cy,cz+r-.02),.07,.28,M['kei_gun'],32); [s.rod((cx+.9*math.cos(a),cy+.9*math.sin(a),cz+r*.80),(cx+.5*math.cos(a),cy+.5*math.sin(a),3.52),.005,M['kei_steel'],8) for a in(.5,2.6,4.7)]
    L=F@T4((cx,cy,cz)); ringpath(L,'kei_or1',r+.34,.40,.9,.016,M['kei_lw'],glow=True); ringpath(L,'kei_or1b',r+.362,.40,.9,.03,M['kei_steel'],flat=.075); ringpath(L,'kei_or2',r+.60,-.24,2.2,.035,M['kei_brass'],flat=.05)
    orbit_act(R,cx,cy,cz,r+.38,.40,.9)
    # 바닥: 해마다의 기온 고리
    disc(R,'kei_ring',cx,cy,.026,3.62,emat('kei_ringm','kei_ring.jpg',2.1,'#050809',.10,coat=.5),180,glow=True); hoop(s,(cx,cy,.02),3.62,.05,.012,M['kei_brass'],160); s.lathe((cx,cy,.026),[(.001,.10),(.98,.10),(1.02,.08),(1.02,0)],M['kei_gun'],96); hoop(g,(cx,cy,.05),1.022,.012,.02,M['kei_lw'],96)
    # 천장: 둥근 구멍 + 뒤에서 빛나는 나선 살
    R0=4.25; x0,x1,y0,y1=.05,17.88,.12,11.25; A=sorted([i*2*math.pi/160 for i in range(160)]+[math.atan2(v-cy,u-cx)%(2*math.pi) for u in(x0,x1) for v in(y0,y1)]); hit=lambda a:min(((x1 if math.cos(a)>0 else x0)-cx)/math.cos(a) if abs(math.cos(a))>1e-6 else 1e9,((y1 if math.sin(a)>0 else y0)-cy)/math.sin(a) if abs(math.sin(a))>1e-6 else 1e9); n=len(A)
    v=[(cx+R0*math.cos(a),cy+R0*math.sin(a),CEIL) for a in A]+[(cx+hit(a)*math.cos(a),cy+hit(a)*math.sin(a),CEIL) for a in A]; c=MB(); c.add(v,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],M['kei_white']); R.out(c,'kei_c1',0)
    s.lathe((cx,cy,CEIL-.03),[(R0,.36),(R0,0),(R0+.06,0),(R0+.06,.04)],M['kei_white'],160); hoop(g,(cx,cy,CEIL-.034),R0+.015,.028,.006,M['kei_lw'],160); s.lathe((cx,cy,3.262),[(.001,0),(R0,0)],M['kei_white'],128); hoop(g,(cx,cy,3.225),R0-.05,.03,.03,M['kei_lwarm'],160); hoop(g,(cx,cy,3.225),1.86,.03,.03,M['kei_lw'],128); hoop(s,(cx,cy,3.10),1.90,.035,.30,M['r_oak'],128)
    q=R.mb(); N_=132
    for i in range(N_):
        a0=i*2*math.pi/N_; P=[]
        for j in range(15): u=j/14; rr=1.94+(R0-.12-1.94)*u; a=a0+.62*u**1.25; d=.35-.17*u+.03*math.sin(a*6); P.append((cx+rr*math.cos(a),cy+rr*math.sin(a),d,a+math.atan2(.62*1.25*u**.25*rr,(R0-2.06))))
        for j in range(14):
            (xa,ya,da,ta),(xb,yb,db,tb)=P[j],P[j+1]; na,nb=(-math.sin(ta)*.014,math.cos(ta)*.014),(-math.sin(tb)*.014,math.cos(tb)*.014); zt=3.36
            V=[(xa+na[0],ya+na[1],zt-da),(xb+nb[0],yb+nb[1],zt-db),(xb+nb[0],yb+nb[1],zt),(xa+na[0],ya+na[1],zt),(xa-na[0],ya-na[1],zt-da),(xb-nb[0],yb-nb[1],zt-db),(xb-nb[0],yb-nb[1],zt),(xa-na[0],ya-na[1],zt)]; q.add(V,[(0,1,2,3),(7,6,5,4),(4,5,1,0)],M['r_oak'])
    R.out(q,'kei_swirl',0); R.glow(cx,cy,3.25,5.2,5.2,110,(.90,1,.96))
    # 벽: 바람 지도
    b.b(17.86,17.91,.9,10.9,.12,3.08,M['r_blk']); me=quad(R,'kei_w1',17.84,10.8,1.0,.2,3.0,emat('kei_climm','kei_climate.jpg',2.7)); bed(R,17.05,17.7,1.0,10.7,3,.26)
    # 안쪽 둥근 참나무 의자
    for a0,a1 in((-1.75,-.78),(-.62,.35)):
        for i in range(40):
            a=a0+(a1-a0)*i/40; da=(a1-a0)/40; P=[(cx+q*math.cos(t),cy+q*math.sin(t)) for q,t in((4.15,a),(4.62,a),(4.62,a+da),(4.15,a+da))]; b.prism(P,.40,.46,M['r_oak']); P=[(cx+q*math.cos(t),cy+q*math.sin(t)) for q,t in((4.24,a),(4.54,a),(4.54,a+da),(4.24,a+da))]; b.prism(P,.02,.40,M['kei_basalt'])
    # 창가: 빙하 코어 전시
    b.b(4.4,10.0,1.75,2.45,.72,.78,M['r_oak']); [b.b(x,x+.05,1.8,2.4,.02,.72,M['r_blk']) for x in(4.7,7.17,9.65)]
    for k in range(3): x=4.62+k*1.82; y=2.1; s.cyl((x,y,1.0),.105,1.52,M['kei_ice'],48,axis=V3((1,0,0))); s.cyl((x-.05,y,1.0),.135,1.62,M['kei_acr'],48,axis=V3((1,0,0)),cap=False); [s.cyl((x+u,y,1.0),.14,.035,M['kei_steel'],48,axis=V3((1,0,0))) for u in(-.06,1.55)]; [b.b(x+u-.025,x+u+.025,y-.09,y+.09,.78,.88,M['kei_gun']) for u in(.2,1.3)]
    kiosk(R,13.4,10.2,2.6,'kei_ring.jpg')
    for i in range(2): desk(R,12.4+i*2.3,1.9,math.pi,60+i)
    tree(R,3.4,1.3,1.35,1); tree(R,16.3,1.2,1.3,4)
    # 왼쪽 라운지
    ceil_flat(R,.05,17.88,14.95,YW,(17.2,)); slats(b,1.5,17.6,YW-.02,.1,CEIL); lounge(R,6.2,17.2); lounge(R,12.6,17.2,1,'sofa_02','modern_arm_chair_01','modern_coffee_table_01'); tree(R,9.4,18.7,1.3); tree(R,16.8,18.6,1.25,2)
    b.b(-1.6,1.4,16.6,17.4,.02,1.08,M['r_oak']); b.b(-1.7,1.5,16.5,17.5,1.08,1.12,M['r_marb']); place('potted_plant_02',F,-1.1,17,1.13,0,.9); [place('modern_ceiling_lamp_01',F,-1+i*1.0,17,CEIL-1.17,0) for i in range(3)]
    for i in range(4): a=i*1.57+.4; R.spot((cx+3.6*math.cos(a),cy+3.6*math.sin(a),CEIL-.12),(cx+1.0*math.cos(a),cy+1.0*math.sin(a),1.9),7,34,(1,.97,.92))
    R.out(b,'r1',.004); R.out(s,'r1s',0,True); R.out(g,'r1g',0,glow=True)
def orbit_act(R,cx,cy,cz,rd,tl,ro):
    """기온 막대가 모두 가라앉으면, 쉬던 위성이 레일을 따라 지구를 한 바퀴 돈다. 지나간 자리마다 1880년부터의 막대가 하나씩 서고, 마지막에 붉은 최근 해가 가장 높이 선다"""
    F=R.F; L=F@T4((cx,cy,cz)); T=ACT[0]; mat('kei_pv','#1a3768',.16,.2,coat=1); mat('kei_foil','#d9b25c',.22,1); calm(mat('kei_lens','#bff7ff',.3,emit=2.4))
    q=MB(); q.b(-.035,.03,-.03,.03,-.055,.055,M['kei_gun']); q.b(.03,.055,-.012,.012,-.012,.012,M['kei_steel']); q.b(.055,.145,-.05,.05,-.065,.065,M['kei_lac']); q.b(.06,.14,-.052,.052,-.048,.048,M['kei_foil']); q.cyl((.057,0,-.03),.022,.026,M['kei_gun'],20,axis=V3((-1,0,0))); q.cyl((.032,0,-.03),.017,.003,M['kei_lens'],20,axis=V3((-1,0,0)))
    for u in(-1,1):
        q.rod((.10,0,u*.065),(.10,0,u*.10),.006,M['kei_steel'],8); z0,z1=sorted((u*.095,u*.265)); q.b(.097,.103,-.085,.085,z0,z1,M['kei_steel'])
        for i in range(2):
            for j in range(3): za=z0+.005+j*.0545; q.b(.0955,.1045,-.081+i*.083,-.002+i*.083,za,za+.051,M['kei_pv'])
    q.lathe((.10,.062,0),[(.002,-.012),(.02,-.008),(.034,.004),(.032,.004),(.018,-.005),(.002,-.009)],M['kei_lac'],20)
    w=q.obj('kei_sat',.002,True); base=L@RZ(ro)@Matrix.Rotation(tl,4,'X'); w.matrix_world=base; go=lambda k:glide((k-2.3)/6.9); yr=lambda k:.75+2*math.pi*go(k)       # 위성 아래의 해(그림 각도)
    def phi(k): d=-math.pi/2-yr(k)-ro; return math.atan2(math.sin(d)/math.cos(tl),math.cos(d))
    ani(w,0,lambda k:RZ(phi(k))@T4((rd,0,0))@Matrix.Scale(1.6,4))
    # 막대: 바닥 그림의 길이가 그해의 기온 편차(NASA GISTEMP). 그림에서 그대로 읽는다
    G=np.asarray(Image.open(I.TX+'kei_ring.jpg').convert('RGB'),'f4'); c=G.shape[0]/2; n=147; gap=math.radians(14); st=(2*math.pi-gap)/n; RR=np.linspace(.525,.955,700); S=3.62; px=lambda q,a:G[(c-q*c*np.cos(a)).astype(int).clip(0,len(G)-1),(c+q*c*np.sin(a)).astype(int).clip(0,len(G)-1)]
    env=lambda k,a:1-fr(1.0,2.5,k) if k<2.5 else sm((go(k)*(2*math.pi+.8)-a)/.8)     # 그해 막대가 선 정도
    for i in range(n):
        a=gap/2+(i+.5)*st; v=px(RR,np.full(700,a)); k=int(np.argmax(v.sum(-1)<150)); r1=RR[k if k else -1]; t=min(max((r1-.62)/.32,0),1); cl=np.median(px(np.linspace(.54,r1-.02,40),np.full(40,a)),0); key=f'kei_t{int(t*14)}'; h=.05+.37*t**1.25
        if key not in M:
            m=mat(key,'#%02x%02x%02x'%tuple(int(q) for q in cl.clip(0,255)),.22,coat=.6); N,p=nt(m); z=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']).outputs[2]; p.inputs['Emission Color'].default_value=hexc('#%02x%02x%02x'%tuple(int(q) for q in cl.clip(0,255))); N.t.links.new(N.math('ADD',.30,N.math('MULTIPLY',N.math('POWER',N.math('MAXIMUM',z,0),2.2),.72)),p.inputs['Emission Strength']); calm(m)
        q=MB(); pt=lambda r_,e:(-r_*S*math.sin(e),-r_*S*math.cos(e)); q.prism([pt(.52,a-st*.31),pt(r1,a-st*.31),pt(r1,a+st*.31),pt(.52,a+st*.31)],0,1,M[key]); o=q.obj(f'kei_yr{i}'); o['lg']='glow'; o.matrix_world=F@T4((cx,cy,.0262))
        ani(o,0,lambda k,a=a,h=h:Matrix.Diagonal((1,1,max(h*env(k,a),.0006),1)))
def quad(R,name,x,y1,y0,z0,z1,m,glow=True,uv=(0,0,1,1)):
    """x면(법선 -x) 화면. 보는 사람 왼쪽=+y"""
    me=bpy.data.meshes.new(name); me.from_pydata([(x,y1,z0),(x,y0,z0),(x,y0,z1),(x,y1,z1)],[],[(0,1,2,3)]); u0,v0,u1,v1=uv; me.uv_layers.new(name='UVMap').data.foreach_set('uv',[u0,v0,u1,v0,u1,v1,u0,v1]); me.materials.append(m); return new(name,me,R.F,glow)

# ================= 2 대기: 벽의 바람 입구에서 나온 빛줄기가 도시 모형을 지나 천장으로 솟는다
LL=lambda q:((q['lon']-LON0)*111320*math.cos(math.radians(LAT0)),(q['lat']-LAT0)*110950)
def osm(f): return json.load(open(ROOT+'/data/'+f))['elements']
def bh(e,P):
    """건물 높이(m): 층수가 있으면 층수, 없으면 용도로 추정"""
    t=e.get('tags',{}); l=t.get('building:levels'); a=abs(sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P)))/2); r=R_(e['id'])
    if l:
        try: return max(1,float(l))*3.3
        except ValueError: pass
    k=t.get('building'); return r.uniform(38,72) if k=='apartments' and a>250 else r.uniform(5,8) if a<200 or k in('detached','house','greenhouse') else r.uniform(9,17) if a>3000 else r.uniform(14,30)
def lathex(R,c,prof,m,n=96,glow=False,name='kei_lx',flip=1):
    """-x 를 바라보는 회전체. prof: (반지름, 앞으로 나온 거리)"""
    b=MB(); b.lathe((0,0,0),prof[::flip],m,n); o=b.obj(name,0,True); o.matrix_world=R.F@T4(c)@Matrix.Rotation(-math.pi/2,4,'Y'); (glow and o.__setitem__('lg','glow')); return o
ST2=((24.3,4.7),(25.6,7.1),(27.2,5.0),(28.7,6.9),(30.2,4.9))
def blow(k):
    """바람(팬)의 세기: (돌아간 비율 0..1, 지금 세기 0..1). 돌다가 멈추고, 먼지가 끼면 다시 돈다"""
    s3=lambda u:u*u*u-u*u*u*u/2                             # 부드러운 계단(3u²-2u³)의 적분
    u,v=min(k/2.2,1),min(max((k-3.7)/1.9,0),1); a=min(k,2.2)-2.2*s3(u)+1.9*s3(v)+max(k-5.6,0); w=(1-u*u*(3-2*u) if k<2.2 else 0)+v*v*(3-2*v); return a/(1.1+.95+4.4),w
def haze_act(R,X0,X1,Y0,Y1):
    """도시 위에 낮게 깔린 먼지. 바람이 멎으면 끼고, 팬이 돌면 벽 쪽부터 걷힌다"""
    m=mat('kei_haze','#c9b08c',1); N,p=nt(m); N.t.nodes.remove(p); c=N.n('ShaderNodeTexCoord').outputs['Object']; q=N.n('ShaderNodeSeparateXYZ',i0=c); x,y,z=q.outputs; dr=knob(N,'hzx'); fx=knob(N,'hzf',X0-3); am=knob(N,'hza')
    v=N.n('ShaderNodeCombineXYZ',i0=N.math('ADD',x,dr),i1=y,i2=N.math('MULTIPLY',z,1.7)).outputs[0]; n=N.noise(v,1.15,3,.55); n=ss(N,n,.30,.72); e=N.math('MULTIPLY',N.math('MULTIPLY',ss(N,x,X0-.45,X0+.45),ss(N,x,X1+.05,X1-.5)),N.math('MULTIPLY',ss(N,y,Y0-.12,Y0+.35),ss(N,y,Y1+.13,Y1-.12)))
    f=N.math('SUBTRACT',fx,x); f=N.math('ADD',f,N.math('MULTIPLY',N.math('SUBTRACT',N.noise(v,.9,2,.5),.5),2.2)); f=ss(N,f,-.75,.75); h=ss(N,N.math('ADD',z,N.math('MULTIPLY',N.math('SUBTRACT',n,.5),-.16)),1.38,.98); d=N.math('MULTIPLY',N.math('MULTIPLY',N.math('MULTIPLY',e,h),N.math('MULTIPLY',f,N.math('ADD',.35,N.math('MULTIPLY',n,1.)))),N.math('MULTIPLY',am,HZ))
    w=N.n('ShaderNodeVolumePrincipled',Color=hexc('#f1dcc0'),Density=d,Anisotropy=.25); w.inputs['Emission Color'].default_value=hexc('#ccb483'); N.t.links.new(N.math('MULTIPLY',d,.08),w.inputs['Emission Strength']); o=[i for i in N.t.nodes if i.type=='OUTPUT_MATERIAL'][0]; N.t.links.new(w.outputs[0],o.inputs['Volume'])
    b=MB(); b.b(X0-.95,X1+.06,Y0-.13,Y1+.13,.803,1.43,m); o=b.obj('kei_hazeb'); o.matrix_world=R.F; ani(o,1,lambda k:Matrix.Identity(4) if 1.5<k<9 else OFF)
    def front(k): u=min(max((k-4.5)/4.3,0),1); return X1+2.1-(X1-X0+4.8)*u*u*(3-2*u)
    def f(k):
        a,w=blow(k); turn(wind=2*a,windv=w,hza=fr(1.5,4.0,k)*(1-fr(8.4,9.0,k)),hzf=front(k) if k>1.4 else X0-3,hzx=.10*max(k-1.4,0)+2.6*max(a-blow(3.7)[0],0)*(k>3.7))
        turn(**{f'st{i}':fr(2.2,3.6,k)*sm((front(k)-q[0]+.7)/1.4) for i,q in enumerate(ST2)})
    cue(R,1,f)
HZ=2.6
def room2(R):
    F=R.F; b=R.mb(); s=R.mb(); g=R.mb(); r=R_(8); cy,cz=5.9,1.6; X0,X1,Y0,Y1=23.4,31.2,4.1,7.7; cx=(X0+X1)/2
    # 벽: 흐름 화면 + 바람 입구
    b.b(34.86,34.91,1.0,10.8,.1,3.1,M['r_blk']); quad(R,'kei_w2',34.84,10.7,1.1,.18,3.02,emat('kei_airm','kei_air.jpg',2.5))
    lathex(R,(34.83,cy,cz),[(1.42,0),(1.46,.10),(1.46,.34),(1.42,.46),(1.33,.53),(1.22,.53),(1.13,.46),(1.07,.32),(1.05,.0)],M['kei_lac'],128,flip=-1); lathex(R,(34.83,cy,cz),[(1.045,.10),(1.045,.13),(1.02,.13),(1.02,.10),(1.045,.10)],M['kei_lw'],128,True); lathex(R,(34.83,cy,cz),[(.001,.012),(1.05,.012)],M['kei_soft'],96,True,flip=-1)
    q=MB(); q.lathe((0,0,0),[(.001,.34),(.07,.33),(.14,.27),(.19,.16),(.20,.02)],M['kei_lac'],48)                      # 바람개비(날개 9장)
    for i in range(9):
        a=i*2*math.pi/9; V=[]
        for j in range(9):
            u=j/8; rr=.18+.82*u; tw=.95-.62*u; ch=.17+.10*math.sin(u*2.4); sw=.24*u*u
            for e in(-1,1): d=e*ch*math.cos(tw)+sw; V.append((rr*math.cos(a+d/rr*.55),rr*math.sin(a+d/rr*.55),.13+e*ch*math.sin(tw)*.5))
        q.add(V,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(8)],M['kei_gun'])
    o=q.obj('kei_fan',0,True); o.matrix_world=F@T4((34.80,cy,cz))@Matrix.Rotation(-math.pi/2,4,'Y')@RZ(7.2); ani(o,1,lambda k:RZ(8*math.pi*blow(k)[0]))
    q=MB()
    for a in np.arange(0,math.pi,math.pi/4): d=V3((0,math.cos(a),math.sin(a))); q.rod(V3((34.42,cy,cz))-d*1.2,V3((34.42,cy,cz))+d*1.2,.008,M['kei_steel'],8)
    for rr in(.3,.6,.9): q.lathe((0,0,0),[(0,0)],M['kei_steel'],3) if 0 else None
    R.out(q,'kei_guard',0)
    # 도시 모형(세종 도심, 실제 건물 배치)
    b.b(X0,X1,Y0,Y1,.62,.78,M['r_oak']); b.b(X0-.02,X1+.02,Y0-.02,Y1+.02,.78,.80,M['kei_mbase']); b.b(X0+.45,X1-.45,Y0+.45,Y1-.45,.02,.62,M['kei_basalt']); [g.b(*k,.60,.615,M['kei_lw']) for k in((X0+.06,X1-.06,Y1-.08,Y1-.06),(X0+.06,X1-.06,Y0+.06,Y0+.08),(X0+.06,X0+.08,Y0+.06,Y1-.06),(X1-.08,X1-.06,Y0+.06,Y1-.06))]
    ex,ny=-600.,-1290.; sc=(X1-X0)/1900.; P=lambda p:(cx-(p[0]-ex)*sc,cy-(p[1]-ny)*sc*1.0); tw=[]; ok=lambda p:X0+.06<p[0]<X1-.06 and Y0+.06<p[1]<Y1-.06
    for e in osm('wide_buildings.json'):
        if not e.get('geometry'): continue
        W=[LL(q) for q in e['geometry']][:-1]; Q=[P(p) for p in W]
        if len(Q)>2 and all(map(ok,Q)): h=bh(e,W)*sc*1.55; b.prism(Q,.79,.80+h,M['kei_model']); tw.append((sum(q[0] for q in Q)/len(Q),sum(q[1] for q in Q)/len(Q),h))
    MA=('motorway','trunk','primary','secondary')
    for e in osm('wide_ways.json'):
        k=e.get('tags',{}).get('highway','')
        if k in('footway','path','steps','cycleway','','service') or not e.get('geometry'): continue
        Q=[P(LL(q)) for q in e['geometry']]; w=.026 if k in MA else .010
        for a,c in zip(Q,Q[1:]):
            if ok(a) and ok(c): d=V3((c[0]-a[0],c[1]-a[1],0)); L=d.length; d=d/(L or 1); n=V3((-d.y,d.x,0))*w; (g if k in MA else s).add([(a[0]-n.x,a[1]-n.y,.8025),(c[0]-n.x,c[1]-n.y,.8025),(c[0]+n.x,c[1]+n.y,.8025),(a[0]+n.x,a[1]+n.y,.8025)],[(0,1,2,3)],M['kei_wsoft' if k in MA else 'kei_steel'])
    for i,(x,y) in enumerate(ST2):                              # 측정소: 먼지가 끼면 호박빛, 걷히면 맑은 초록빛
        s.cyl((x,y,.80),.007,.62,M['kei_steel'],10); s.lathe((x,y,1.32),[(.028,0),(.034,.01),(.034,.07),(.028,.08),(.001,.08)],M['kei_lac'],20); m=mat(f'kei_st{i}','#101312',.4); N,p=nt(m); N.t.links.new(N.mix(knob(N,f'st{i}'),hexc('#7ff0c0'),hexc('#ff9a3c')),p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=4.5; calm(m); g.sph((x,y,1.435),.032,m,12)
    haze_act(R,X0,X1,Y0,Y1)
    # 빛줄기
    G=np.zeros((120,400),'f4'); gx=np.linspace(X0-1.2,X1+1.2,400); gy=np.linspace(Y0-.5,Y1+.5,120)
    for x,y,h in tw: G=np.maximum(G,(np.exp(-((gx-x)/.16)**2)[None]*np.exp(-((gy-y)/.13)**2)[:,None]*h).astype('f4'))
    paths=[]
    for k in range(190):
        a=k*2.39996; q=math.sqrt((k+.5)/190)*.98; y0,z0=q*math.cos(a),q*math.sin(a); ph=y0*1.4+z0*.8; p=[]; ln=12.4+.9*math.sin(a*2)+r.uniform(-.6,.6)
        for i in range(150):
            u=i/149; x=34.55-ln*u; e=min(max((34.4-x)/3.6,0),1); e=e*e*(3-2*e); w=min(max((27.2-x)/5.4,0),1); w=w*w*(3-2*w); t=1.7*w; yy=y0*(1+.78*e)*(1+.75*w)+.05*math.sin(x*1.5+ph)*e; zz=z0*(1-.28*e)*(1-.42*w)+.03*math.sin(x*1.9+ph*2)*e; y=cy+yy*math.cos(t)-zz*math.sin(t)+2.9*w*w; z=cz+.02*e+(yy*math.sin(t)*.42+zz*math.cos(t))+.72*w
            if X0-1.1<x<X1+1.1: j=int(np.clip((y-gy[0])/(gy[-1]-gy[0])*119,0,119)); i_=int((x-gx[0])/(gx[-1]-gx[0])*399); z=max(z,.86+float(G[j,min(max(i_,0),399)])*1.05)
            p.append([x,min(y,10.6),min(max(z,.84),2.9)])
        A_=np.array(p)
        for _ in range(12): A_[1:-1]=(A_[:-2]+2*A_[1:-1]+A_[2:])/4
        paths.append(A_.tolist())
    q=I.tubes(F,[p for i,p in enumerate(paths) if i%5],.0046,M['kei_flow'],'kei_flow'); q['lg']='glow'; q=I.tubes(F,paths[::5],.0105,M['kei_flow'],'kei_flow2'); q['lg']='glow'
    fl=[]                                                      # 바닥에 박힌 흐름선: 모형을 감싸고 지나간다
    for d in(2.35,2.8,3.25,3.7,4.15,4.6,-2.35,-2.8,-3.25,-3.7): fl.append([[x,cy+d*(.30+.70*math.exp(-abs((x-27.4)/5.4)**3.2)),.0215] for x in np.linspace(34.7,18.5,90)])
    q=I.tubes(F,fl,.0085,M['kei_flowb'],'kei_flowf'); q['lg']='glow'
    # 천장: 물결치는 흰 살
    w=R.mb(); xs=np.arange(18.35,34.7,.2); ys=np.linspace(.45,11.15,46); f=lambda x,y:3.0+.15*math.sin(x*.62+.35*math.sin(y*.5)+y*.22)+.07*math.sin(x*1.3-y*.55)
    for x in xs:
        z=[f(x,y) for y in ys]
        for d,sg in((-.012,1),(.012,-1)): V=[(x+d,y,q) for y,q in zip(ys,z)]+[(x+d,y,3.36) for y in ys]; n=len(ys); w.add(V,[((i,i+1,n+i+1,n+i) if sg<0 else (n+i,n+i+1,i+1,i)) for i in range(n-1)],M['kei_white'])
        V=[(x+d,y,q) for d in(-.012,.012) for y,q in zip(ys,z)]; n=len(ys); w.add(V,[(i,i+1,n+i+1,n+i) for i in range(n-1)],M['kei_white'])
    R.out(w,'kei_wave',0); w=R.mb(); w.b(18.12,34.88,.3,11.25,3.262,3.275,M['kei_white']); R.out(w,'kei_wavetop',0)
    for x in np.arange(19.6,34.6,2.9): g.b(x-.02,x+.02,.6,11.0,3.235,3.255,M['kei_lw']); R.glow(x,5.8,3.23,.3,10,40,(.88,1,.98))
    # 창가 분석대, 왼쪽 장비·회의
    b.b(19.5,33.4,.75,1.45,.88,.92,M['r_wht']); [b.b(x,x+1.3,.8,1.4,.1,.88,M['r_wht']) for x in np.arange(19.6,33,2.8)]; [b.b(x+.63,x+.67,1.4,1.415,.2,.8,M['r_alu']) for x in np.arange(19.6,33,2.8)]
    for i,x in enumerate(np.arange(20.4,33,1.55)): place(['industrial_microscope','classic_laptop','clipboard'][i%3],F,x,1.1,.93,[3.1,3.14,.4][i%3],[1,.55,1][i%3])
    for i in range(5): place('bar_chair_round_01',F,21.4+i*2.7,1.95,.02,i)
    for i in range(6):
        x=19.2+i*1.02; b.b(x,x+.96,YW-.85,YW-.1,.02,2.1,M['r_wht'] if i%3 else M['r_dark']); b.b(x+.08,x+.88,YW-.87,YW-.84,1.2,1.95,M['r_blk']); b.b(x+.1,x+.86,YW-.88,YW-.865,.2,1.1,M['r_alu']); [b.b(x+.14,x+.82,YW-.885,YW-.875,z,z+.012,M['r_blk']) for z in np.arange(.26,1.06,.05)]; g.b(x+.16,x+.5,YW-.885,YW-.87,1.85,1.865,M['kei_lt' if i%2 else 'kei_lg'])
    ceil_flat(R,18.12,34.88,14.95,YW,(17.2,)); slats(b,25.6,34.6,YW-.02,.1,CEIL,'r_wht'); s.cyl((30.2,16.9,.71),1.05,.035,M['r_wal'],64); s.cyl((30.2,16.9,.03),.05,.68,M['r_blk'],20); s.cyl((30.2,16.9,.02),.42,.02,M['r_blk'],40)
    for i in range(5): a=i*1.2566+.3; place('dining_chair_02',F,30.2+1.35*math.cos(a),16.9+1.35*math.sin(a),.02,a-math.pi/2)
    place('hanging_industrial_lamp',F,30.2,16.9,CEIL); place('potted_plant_04',F,30.1,16.8,.75,0,1.2); place('classic_laptop',F,30.6,17.3,.75,2.4,.5); tree(R,33.8,18.6,1.3,3); place('korean_fire_extinguisher_01',F,34.6,15.0,.02,-1.57)
    kiosk(R,29.6,9.5,2.9,'kei_air.jpg'); bed(R,31.9,34.3,9.9,10.6,5,.34)
    for i in range(4): R.spot((X0+.8+i*2.1,cy+3.0,2.92),(X0+1+i*2.0,cy,.9),26,42,(1,.95,.88))
    R.out(b,'r2',.002); R.out(s,'r2s',0,True); R.out(g,'r2g',0,glow=True)

# ================= 3 물: 금강 유역 지형이 못 위에 떠 있고, 물비가 내리고, 천장은 잔물결 거울
RSP=.42; RV=17                                          # 빗방울 간격(m), 한 바퀴 동안 내려오는 칸 수
def storm(N):
    """비구름의 자리: 북서(왼쪽)에서 남동(오른쪽 산지)으로 지나간다. 0..1"""
    c=N.n('ShaderNodeVectorMath',{'operation':'DOT_PRODUCT'},i0=N.n('ShaderNodeTexCoord').outputs['Object'],i1=(-.64,-.77,0)).outputs['Value']; return N.math('MULTIPLY',ss(N,N.math('SUBTRACT',knob(N,'rnl',-24.),c),0,1.6),ss(N,N.math('SUBTRACT',c,knob(N,'rnt',-24.)),0,2.2))
def dry(o): o.visible_shadow=o.visible_diffuse=o.visible_glossy=False      # 비는 눈에만 보인다: 천장 거울과 못까지 출렁이면 어수선하고, 다시 그릴 자리도 넓어진다
def rainmat(name,ln):
    """줄을 타고 내려오는 빗방울: 가는 기둥에서 방울 자리만 보인다. 비구름이 지나는 곳에만 맺힌다"""
    m=mat(name,'#d6fbff',.1,emit=2.0); N,p=nt(m); z=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']).outputs[2]; h=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]).outputs[1]; a=N.math('ADD',N.math('ADD',N.math('DIVIDE',z,RSP),N.math('MULTIPLY',N.n('ShaderNodeTexWhiteNoise',{'noise_dimensions':'1D'},W=N.math('MULTIPLY',h,613.)).outputs[0],RV)),knob(N,'rain')); d=N.math('MODULO',N.math('FLOOR',a),RV)
    w=N.n('ShaderNodeTexWhiteNoise',{'noise_dimensions':'2D'},Vector=N.n('ShaderNodeCombineXYZ',i0=d,i1=N.math('MULTIPLY',h,971.)).outputs[0]).outputs[0]; N.t.links.new(N.math('MULTIPLY',N.math('MAXIMUM',N.math('SUBTRACT',1,N.math('MULTIPLY',N.math('FRACT',a),RSP/ln)),0),ss(N,N.math('SUBTRACT',N.math('MULTIPLY',storm(N),1.3),w),0,.3)),p.inputs['Alpha']); return m
def river(m):
    """강줄기의 빛: 상류에서 켜져 하구로 흘러 내려가고, 비가 그치면 상류부터 잦아든다. kei_flow.png: 하구까지의 물길 거리(R), 강 자리(G)"""
    N,p=nt(m); t=N.n('ShaderNodeTexImage',{'extension':'EXTEND'},Vector=N.n('ShaderNodeUVMap').outputs[0]); t.image=img('kei_flow.png','Non-Color'); q=N.n('ShaderNodeSeparateColor',i0=t.outputs[0]); d,g=q.outputs[0],q.outputs[1]
    lit=N.math('ADD',N.math('MULTIPLY',ss(N,N.math('SUBTRACT',d,knob(N,'rvf',-.2)),-.06,.06),ss(N,N.math('SUBTRACT',knob(N,'rvd',1.2),d),-.09,.09)),0); c=N.math('DIVIDE',N.math('SUBTRACT',N.math('SUBTRACT',d,knob(N,'rvf',-.2)),.05),.055); c=N.math('MULTIPLY',N.math('EXPONENT',N.math('MULTIPLY',N.math('MULTIPLY',c,c),-1)),knob(N,'rvc')); b=N.math('ADD',N.math('ADD',.13,N.math('MULTIPLY',lit,.87)),c); N.t.links.new(N.math('MULTIPLY',N.math('ADD',N.math('SUBTRACT',1,g),N.math('MULTIPLY',g,b)),2.6),p.inputs['Emission Strength'])
def water_act(R,P,nn,zt,mouth,ground):
    F=R.F; r=R_(41); i=int(np.argmin(np.hypot(P[:,0]-mouth[0],P[:,1]-mouth[1]))); n=np.mean([nn[(i+j)%len(P)] for j in range(-6,7)],0); n/=np.hypot(*n); e=np.array([-n[1],n[0]]); p0=P[i]; z0=float(zt[i])+.012
    # 섬 위의 비: 지형에 닿는 가는 물줄기
    C=[]
    while len(C)<150:
        x,y=r.uniform(40.9,50.2),r.uniform(1.3,9.3); z,k=ground(x,y)
        if k>.6: C.append([(x,y,3.06),(x,y,z+.01)])
    q=I.tubes(F,C,.0034,rainmat('kei_raini',.17),'kei_rain2'); q['lg']='glow'; dry(q)
    # 하구: 섬 끝에서 못(바다)으로 떨어지는 물
    m=mat('kei_mouth','#bff6fb',.08,coat=1); N,p=nt(m); u=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); w=N.noise(roll(N,N.math('MULTIPLY',u.outputs[1],40),N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']).outputs[2],1.2,1.1,knob(N,'mflow')),1.,2,.5); N.t.links.new(N.math('ADD',.12,N.math('MULTIPLY',N.math('POWER',w,3.),4.)),p.inputs['Emission Strength']); p.inputs['Emission Color'].default_value=hexc('#a8f1f6'); N.t.links.new(N.math('MULTIPLY',N.math('MULTIPLY',ss(N,N.math('SUBTRACT',knob(N,'mhead',1.2),u.outputs[0]),0,.1),ss(N,N.math('SUBTRACT',u.outputs[0],knob(N,'mtail',-.2)),0,.1)),N.math('ADD',-.25,N.math('MULTIPLY',w,1.25))),p.inputs['Alpha'])
    tm_=math.sqrt(2*(z0-.11)/9.8); S=[]
    for j in range(15):
        o=(j-7)*.0135; v=.34+.05*math.sin(j*1.7); L=[(*(p0-n*(.07-.01*a)+e*o*.9),z0+.004-.0004*a) for a in range(5)]; L+=[(*(p0+n*(-.02+v*tm_*u)+e*o*(1-.25*u)),z0-(z0-.10)*u*u) for u in np.linspace(.0,1,16)]; S.append(L)
    q=I.tubes(F,S,.0062,m,'kei_mouthf'); q['lg']='glow'; hit=p0+n*(-.02+.34*tm_); MOUTH[:]=[float(hit[0]),float(hit[1])]
    for a in MOUTHN: a.inputs[1].default_value=(*MOUTH,.11)
    def run(a,b,k): u=min(max((k-a)/(b-a),0),1); return .55*u+.45*u*u*(3-2*u)      # 물은 거의 고른 빠르기로 흐른다
    def f(k):
        if k<3.4: lead,trail=-24.,kf(k,[(0,-32.6),(.8,-32.6),(3.3,-24)],2)
        else: lead,trail=-40.5+16.5*fr(4.0,7.7,k),-41.+8.4*fr(5.3,9.0,k)
        fill=k>5.5; turn(rnl=lead,rnt=trail,rain=RV*k/10,fallw=2*k/10,mflow=5*k/10,ripp=9*k/10,rvf=1.12-1.3*run(5.55,9.5,k) if fill else -.2,rvd=1.2 if fill else 1.15-1.35*run(1.9,5.4,k),rvc=.55*fr(5.7,6.3,k)*(1-fr(9.1,9.6,k)) if fill else 0.)
        turn(mhead=-.1+1.3*fr(9.1,9.8,k) if fill else 1.2,mtail=-.2 if fill else -.2+1.35*fr(4.9,5.5,k),ripa=1.1*(fr(9.5,10,k) if fill else 1-fr(5.0,5.5,k)))
    cue(R,2,f)
def room3(R):
    F=R.F; b=R.mb(); s=R.mb(); g=R.mb(); r=R_(6)
    # 못
    X0,X1,Y0,Y1=39.0,51.55,.95,10.55; w=R.mb(); w.add([(X0,Y0,.11),(X1,Y0,.11),(X1,Y1,.11),(X0,Y1,.11)],[(0,1,2,3)],M['kei_pool']); R.out(w,'kei_water',0)
    for q in((X0-.2,X0,Y0-.2,Y1+.2),(X0-.2,X1+.1,Y1,Y1+.2),(X0-.2,X1+.1,Y0-.2,Y0)): b.b(*q,.06,.16,M['kei_basalt'])
    for q in((X0-.19,X0-.175,Y0-.15,Y1+.17),(X0-.17,X1,Y1+.175,Y1+.19)): g.b(*q,.03,.055,M['kei_lt'])
    # 금강 유역 섬: 분수령을 따라 잘라 낸 지형이 물 위에 떠 있다 (1:21,000 안팎, 높이 과장)
    H=np.asarray(Image.open(I.TX+'kei_dem.png'),'f4')/65535*2000; K=np.asarray(Image.open(I.TX+'kei_mask.png'),'f4')/255; k,n=H.shape; H,K=H[:k//2*2:2,:n//2*2:2],K[:k//2*2:2,:n//2*2:2]; k,n=H.shape; LX=9.2; LY=LX*n/k; cx,cy=45.55,5.3; fx=lambda j:cx+LX/2-LX*j/(k-1); fy=lambda i:cy+LY/2-LY*i/(n-1); Y,X=np.meshgrid(fy(np.arange(n)),fx(np.arange(k))); TL=.080; x0=cx-LX/2; Z=.60+H/1000*.38+(X-x0)*TL
    m=emat('kei_basinm','kei_model_em.jpg',2.6,'#ffffff',.55,'kei_model.jpg'); river(m); u=np.stack(np.meshgrid(np.linspace(0,1,n),np.linspace(1,0,k)),-1); i=np.arange(k*n).reshape(k,n); f=np.stack([i[1:,:-1],i[1:,1:],i[:-1,1:],i[:-1,:-1]],-1).reshape(-1,4); f=f[(K.ravel()[f]>.42).all(1)]; me=bpy.data.meshes.new('kei_isl'); me.from_pydata(np.stack([X,Y,Z],-1).reshape(-1,3).tolist(),[],f.tolist()); me.polygons.foreach_set('use_smooth',[True]*len(f)); me.uv_layers.new(name='UVMap').data.foreach_set('uv',u.reshape(-1,2)[f.ravel()].astype('f4').ravel()); me.materials.append(m); new('kei_isl',me,F,True); lake=lambda x,y:(float(Z[int(np.clip(round((cx+LX/2-x)/LX*(k-1)),0,k-1)),int(np.clip(round((cy+LY/2-y)/LY*(n-1)),0,n-1))]),float(K[int(np.clip(round((cx+LX/2-x)/LX*(k-1)),0,k-1)),int(np.clip(round((cy+LY/2-y)/LY*(n-1)),0,n-1))]))
    def box3(a,w): return np.stack([np.convolve(np.pad(a[:,q],w,'wrap'),np.ones(2*w+1)/(2*w+1),'valid') for q in range(a.shape[1])],-1)
    L=np.array(max(contour(np.pad(K,1),.5),key=len))-1; L=box3(box3(L,3),2)[::2]; ii=np.clip(np.round(L[:,0]).astype(int),0,n-1); jj=np.clip(np.round(L[:,1]).astype(int),0,k-1); zt=box3(np.stack([Z[jj,ii]]*2,-1),2)[:,0]+.012; P=np.stack([fx(L[:,1]),fy(L[:,0])],-1); T_=np.roll(P,-1,0)-np.roll(P,1,0); T_/=np.linalg.norm(T_,axis=1)[:,None]+1e-9; nn=np.stack([T_[:,1],-T_[:,0]],-1); sg=1 if np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1])>0 else -1; nn*=sg; N_=len(P); q=R.mb(); g2=R.mb()
    ring=lambda d,z:[(P[a,0]+nn[a,0]*d,P[a,1]+nn[a,1]*d,z if np.isscalar(z) else z[a]) for a in range(N_)]; strip=lambda b_,A,B,m:b_.add(A+B,[(a,(a+1)%N_,N_+(a+1)%N_,N_+a)[::sg] for a in range(N_)],m)
    zb=.43+(P[:,0]-x0)*TL; strip(q,ring(.03,zb),ring(.03,zt),M['kei_ply']); strip(g2,ring(.03,zt),ring(-.012,zt+.004),M['kei_rim']); strip(q,ring(-.012,zt+.004),ring(-.03,zt-.04),M['kei_ply']); R.out(q,'kei_iskirt',0,True); R.out(g2,'kei_irim',0,True,glow=True); water_act(R,P,nn,zt,(cx+LX/2-LX*.6622,cy+LY/2-LY*.0883),lake)
    tl=lambda o:setattr(o,'matrix_world',F@T4((x0,0,0))@Matrix.Rotation(-math.atan(TL),4,'Y')@T4((-x0,0,0))@F.inverted()@o.matrix_world); tl(curve(R,'kei_ibase',[[p[:2] for p in ring(.03,0)]],.425,.008,M['kei_ply'])); tl(curve(R,'kei_iled',[[p[:2] for p in ring(-.05,0)][::3]],.40,0,M['kei_lt'],.012,False,True))
    Kb=np.pad(K,8); w_=9; Kb=np.apply_along_axis(lambda v:np.convolve(v,np.ones(2*w_+1)/(2*w_+1),'same'),0,Kb); Kb=np.apply_along_axis(lambda v:np.convolve(v,np.ones(2*w_+1)/(2*w_+1),'same'),1,Kb); curve(R,'kei_ifoot',[[(float(fx(v-8)),float(fy(u-8))) for u,v in p] for p in contour(Kb,.97)],.40,.33,M['kei_void'])
    # 벽: 유역 지도 + 물벽
    b.b(51.86,51.91,.4,10.95,.1,3.1,M['r_blk']); quad(R,'kei_w3',51.84,10.8,4.55,.2,3.0,emat('kei_basinw','kei_basin.jpg',2.4)); q=R.mb(); q.b(51.74,51.86,.75,4.3,.05,3.05,M['kei_fall']); R.out(q,'kei_fallw',0,glow=True); g.b(51.66,51.72,.8,4.25,3.0,3.03,M['kei_lw']); R.glow(51.55,2.5,2.98,.12,3.4,22,(.75,1,1))
    # 물비: 줄을 타고 내려오는 물방울
    st=R.mb(); dr=[]; sp=RSP
    for i in range(150):
        u=i/149; x=40.0+10.4*u; y=1.75+.55*math.sin(u*math.pi)*-1+.12*math.sin(i*2.4)+(.22 if i%2 else 0); st.cyl((x,y,.11),.0012,3.0,M['kei_steel'],4,cap=False); ph=r.random()*sp; q=.0085+.004*(i%3)
        dr.append([(x,y,3.05),(x,y,.115)])
    R.out(st,'kei_strings',0); o=I.tubes(F,dr,.0052,rainmat('kei_rainb',.16),'kei_rain'); o['lg']='glow'; dry(o); b.b(39.8,50.6,.98,2.2,3.04,3.09,M['kei_gun'])
    # 물가 바위와 고사리
    for i,(x,y,v,z,sc) in enumerate(((39.55,10.0,'rock05',0,.30),(40.35,10.2,'rock02',1,.21),(39.4,9.1,'rock06',2,.20),(50.7,1.5,'rock01',3,.30),(39.5,1.6,'rock04',4,.34),(50.9,9.9,'rock03',5,.26))): veg(R,'rock_moss_set_01',v,x,y,.05,z*1.7,sc)
    greens(R,[(39.3+r.uniform(-.1,1.5),10.05+r.uniform(-.28,.3),.10) for _ in range(9)]+[(39.35+r.uniform(-.1,.3),r.uniform(1.2,2.4),.1) for _ in range(5)]+[(50.8+r.uniform(-.3,.4),9.9+r.uniform(-.4,.3),.1) for _ in range(5)],4,(.55,.95))
    # 잔물결 거울 천장(1.2 x 2.4 m 판)
    x=np.arange(36.4,51.76,.04); y=np.arange(.36,11.24,.04); Xc,Yc=np.meshgrid(x,y); rn=np.random.RandomState(4); Zc=np.zeros_like(Xc)
    for _ in range(26): a=rn.rand()*2*math.pi; wl=rn.uniform(.34,1.1); Zc+=wl*.0062*np.sin((Xc*math.cos(a)+Yc*math.sin(a))*2*math.pi/wl+rn.rand()*6.3)*rn.uniform(.4,1)
    Zc=3.12-np.abs(Zc)*1.15-Zc*.35; surf(R,'kei_rip',Xc,Yc,Zc,M['kei_ripple'],False)
    [b.b(q-.006,q+.006,.36,11.22,3.09,3.13,M['kei_gun']) for q in np.arange(38.9,51.6,2.52)]; [b.b(36.4,51.76,q-.006,q+.006,3.09,3.13,M['kei_gun']) for q in np.arange(2.5,11,2.16)]
    b.b(36.3,51.85,11.22,11.3,3.0,3.3,M['kei_gun']); g.b(36.4,51.7,11.195,11.215,3.05,3.065,M['kei_lw'])
    for x in(cx-2,cx+.4,cx+2.6): R.spot((x,cy+3.9,2.98),(x+.2,cy,.7),30,50,(.95,1,.96))
    R.spot((40.6,10.9,3.0),(39.9,9.9,.2),16,46,(1,.98,.9)); R.spot((50.0,2.6,3.0),(50.7,1.5,.2),10,40,(1,.98,.9))
    R.glow(42,6,2.95,5,8,34,(.6,.95,1)); R.glow(48,6,2.95,5,8,34,(.6,.95,1)); R.light(44.5,6,2.9,13,9,260,(.9,1,1))
    # 왼쪽 살아 있는 벽
    b.b(37,50,YW-.12,YW-.02,.45,2.95,M['r_dark']); b.b(36.9,50.1,YW-.2,YW-.02,.38,.46,M['r_blk']); b.b(36.9,50.1,YW-.2,YW-.02,2.94,3.0,M['r_blk'])
    for x in np.arange(37.15,49.95,.25):
        for z in np.arange(.55,2.92,.23): n,v=r.choice([('fern_02','b'),('fern_02','c'),('fern_02','a'),('calathea_orbifolia_01','a'),('calathea_orbifolia_01','b'),('anthurium_botany_01','b'),('anthurium_botany_01','c')]); veg(R,n,v,x+r.uniform(-.08,.08),YW-.12,z+r.uniform(-.05,.05),0,r.uniform(.55,.95),Matrix.Rotation(1.15,4,'X')@RZ(r.random()*6))
    for x in(39.5,43.5,47.5): b.b(x-1.3,x+1.3,17.2,17.75,.36,.44,M['r_oak']); [b.b(x+a-.03,x+a+.03,17.25,17.7,.02,.36,M['r_blk']) for a in(-1.1,1.1)]
    for x in(38,40.5,43,45.5,48): R.spot((x,17.2,CEIL-.05),(x,YW,1.5),46,62,(1,.97,.9))
    ceil_flat(R,35.12,51.88,14.95,YW,(16.2,)); ceil_flat(R,35.12,36.38,.12,11.28)
    R.out(b,'r3',.003); R.out(s,'r3s',0,True); R.out(g,'r3g',0,glow=True)

# ================= 4 순환경제: 멈추지 않는 원형 컨베이어, 로봇팔, 재생 소재 고리와 벽
RL1,RL2,RG=.72,.66,.315                                # 로봇 마디 길이, 손목에서 손끝까지
RM={}
def robot(R,name,x,y,z,pose,s=1.,col='kei_lac'):
    """관절 로봇팔. pose(k)=(손끝 자리(층 좌표), 집게 벌림(m)). 집게는 늘 아래를 본다"""
    w,g,X=M[col],M['kei_gun'],V3((1,0,0)); up=V3((0,0,1)); b=R.mb(); b.lathe((x,y,z),[(.001,0),(.24,0),(.24,.03),(.19,.05),(.17,.12),(.17,.16),(.001,.16)],g,48); R.out(b,name+'b',0,True)
    def joint(b,h,r,l): b.cyl((-l/2,0,h),r,l,w,36,axis=X); [b.cyl((u*l/2-(0 if u>0 else .018),0,h),r*.78,.018,g,36,axis=X) for u in(-1,1)]
    def cable(b,L,x0,x1): P=[V3((x0+(x1-x0)*v+.035*math.sin(v*math.pi),.085*math.sin(v*math.pi),L*v)) for v in np.linspace(0,1,13)]; [b.rod(p,q,.014,g,8) for p,q in zip(P,P[1:])]
    def l0(b): b.lathe((0,0,0),[(.15,.0),(.16,.02),(.155,.2),(.12,.34),(.11,.42),(.001,.43)],w,48); b.box((0,.02,.42),(.24,.2,.2),w); b.lathe((0,0,.165),[(.158,0),(.162,.004),(.162,.018),(.158,.022)],M['kei_lt'],48)
    def l1(b): joint(b,0,.125,.30); b.cyl((0,0,0),.095,RL1,w,28,.078); joint(b,RL1,.098,.25); cable(b,RL1,.168,.143)
    def l2(b): b.cyl((0,0,0),.082,RL2,w,28,.052); joint(b,RL2,.062,.15); cable(b,RL2,.143,.09)
    def l3(b): b.cyl((0,0,0),.046,.15,g,24); b.cyl((0,0,.15),.058,.03,M['kei_steel'],28); b.box((0,0,.195),(.20,.05,.03),g)
    def l4(b): b.cyl((0,0,.20),.013,.10,g,12); b.sph((0,0,.305),.017,M['kei_felt'],10)
    def link(k,fn):
        if k not in RM: q=MB(); fn(q); o=q.obj('p_kei_'+k,.003,True); RM[k]=o.data; bpy.data.objects.remove(o)
        o=bpy.data.objects.new(f'{name}_{k}',RM[k]); bpy.context.scene.collection.objects.link(o); d=o.modifiers.new('b','BEVEL'); d.width=.003; d.segments=2; d.limit_method='ANGLE'; o.matrix_world=R.F; return o
    RX=lambda a:Matrix.Rotation(-a,4,'X')
    def fk(i,k):
        p,op=pose(k); dx,dy=p[0]-x,p[1]-y; G=T4((x,y,z))@RZ(math.atan2(dy,dx)-math.pi/2)@Matrix.Scale(s,4)
        if i==0: return G
        fy,fz=math.hypot(dx,dy)/s-.06,(p[2]-z)/s+RG-.52; D=min(math.hypot(fy,fz),RL1+RL2-.002); q1=math.atan2(fy,fz)-math.acos(max(-1,min(1,(RL1**2+D*D-RL2**2)/(2*RL1*D)))); ey,ez=RL1*math.sin(q1),RL1*math.cos(q1); q2=math.atan2(fy-ey,fz-ez); A=G@T4((0,.06,.52))
        if i==1: return A@RX(q1)
        if i==2: return A@T4((0,ey,ez))@RX(q2)
        W=A@T4((0,ey+RL2*math.sin(q2),ez+RL2*math.cos(q2)))@RX(math.pi); return W if i==3 else W@T4(((1 if i==4 else -1)*op/s,0,0))
    for i,(k,fn) in enumerate((('l0',l0),('l1',l1),('l2',l2),('l3',l3),('l4',l4),('l4',l4))): o=link(k,fn); i==5 and setattr(o,'name',name+'_l5'); ani(o,3,lambda k,i=i:fk(i,k))
SLOT=2*math.pi/30; MA=2.10; BP,BQ=MA-2*SLOT,MA+2*SLOT; BR=2.68; BZ=.880; BS=1.75   # 띠의 칸, 재생기 자리, 집는 칸, 놓는 칸
FLOW='kei_flow_plastic.jpg' if os.path.exists(I.TX+'kei_flow_plastic.jpg') else '/srv/render/fx/k3_flow.jpg'      # 플라스틱의 한살이 흐름도(tex_kei_flow.py)
def circ_act(R,cx,cy):
    """병 하나가 로봇 손에 들려 재생기로 들어가고, 알갱이가 되었다가 화분이 되어 나와 다시 띠에 오른다. 그러고 나면 띠가 한 칸 돈다"""
    F=R.F; O=lambda a,r,z=0.:V3((cx+r*math.cos(a),cy+r*math.sin(a),z)); at=O(MA,1.80); tg=V3((-math.sin(MA),math.cos(MA),0)); rd=V3((math.cos(MA),math.sin(MA),0)); ML=Matrix(((tg.x,-rd.x,0,at.x),(tg.y,-rd.y,0,at.y),(0,0,1,0),(0,0,0,1)))      # 재생기 좌표: x=띠가 도는 쪽, y=고리 안쪽
    ix=lambda k:fr(10.75,12.,k)                             # 띠가 한 칸 돈다
    pet=mat('kei_petr','#46b57c',.05,trans=.86); potm=shard('kei_potm',['#2f9a5f','#63c285','#23784c','#a7dcb0','#1d5f43'],24,'#f6f5ec',(.40,.55,.45),.30)
    # 띠: 칸마다 받침
    q=MB()
    for i in range(30): a=BP+i*SLOT; q.lathe((BR*math.cos(a),BR*math.sin(a),.8665),[(.001,.0135),(.150,.0135),(.160,.008),(.160,0)],M['kei_lac'],40)
    pm=q.obj('kei_pm',0,True).data; bpy.data.objects.remove(bpy.data.objects['kei_pm'])
    def twin(name,me,fn,B=F):
        """띠 위의 물건: 한 바퀴의 앞쪽과 뒤쪽을 두 벌이 나눠 맡는다(한 칸 옮긴 물건이 제자리로 되돌아가는 순간이 없도록)"""
        for u in(0,1): o=new(f'{name}{"ab"[u]}',me,B); ani(o,3,lambda k,u=u:fn(k) if (k>=6)==bool(u) else OFF)
    twin('kei_pucks',pm,lambda k:RZ(SLOT*ix(k)),F@T4((cx,cy,0)))
    def many(name,build,m):
        q=MB(); build(q,m); o=q.obj(name,0,True); me=o.data; bpy.data.objects.remove(o); return me
    def pot(b,m): b.lathe((0,0,0),[(.001,.0),(.094,.0),(.100,.006),(.126,.150),(.140,.152),(.145,.158),(.145,.192),(.140,.197),(.128,.197),(.124,.190),(.118,.150),(.092,.018),(.001,.018)],m,56)
    ME=dict(b=many('kei_mb',lambda b,m:bottle(b,0,0,0,m,BS),pet),p=many('kei_mp',pot,potm))
    def item(name,kind,fn): o=new(name,ME[kind],F); return ani(o,3,fn)
    on=lambda a,s=1.:T4(O(a,BR,BZ))@RZ(a)@Matrix.Scale(max(s,1e-4),4)
    for j in range(1,15): twin(f'kei_bt{j}',ME['b'],lambda k,j=j:on(BP+(ix(k)-j)*SLOT))
    twin('kei_bt15',ME['b'],lambda k:on(BP+(ix(k)-15)*SLOT,sm(ix(k)*2-1)))       # 뒤쪽 선별 문 안에서 다 쓴 화분이 거두어지고 새 병이 들어온다
    for j in range(1,12): twin(f'kei_pt{j}',ME['p'],lambda k,j=j:on(BQ+(ix(k)+j)*SLOT,1-sm(ix(k)*2) if j==11 else 1.))
    # 재생기: 투입구 + 알갱이가 보이는 투명 통 + 성형틀 + 서랍
    b=MB(F@ML); b.b(-.13,.13,-.13,.13,.02,.80,M['kei_gun']); b.b(-.19,.19,-.18,.18,.80,1.10,M['kei_lac']); b.b(.188,.1905,-.160,.160,.832,1.085,M['kei_void']); b.lathe((0,0,1.10),[(.150,0),(.150,.018),(.136,.022),(.126,.022)],M['kei_steel'],56); b.lathe((0,0,1.335),[(.126,0),(.138,0),(.150,.012),(.176,.115),(.172,.120),(.160,.118),(.128,.02),(.02,.012)],M['kei_lac'],56); b.lathe((0,0,1.352),[(.02,0),(.129,.006),(.150,.080)],M['kei_gun'],56); [b.rod((.143*math.cos(a),.143*math.sin(a),1.115),(.143*math.cos(a),.143*math.sin(a),1.345),.006,M['kei_steel'],10) for a in np.arange(.4,6.5,1.5708)]; b.obj('kei_mach',.004,True)
    b=MB(F@ML); b.lathe((0,0,1.12),[(.128,0),(.128,.217)],M['kei_acr'],56); b.obj('kei_machg',0,True); b=MB(F@ML); b.b(-.17,.17,-.1835,-.180,.812,.820,M['kei_lg']); b.obj('kei_machl')['lg']='glow'
    b=MB(); b.lathe((0,0,-.236),[(.001,0),(.120,0),(.120,.205),(.10,.216),(.05,.232),(.001,.236)],M['kei_glassy'],48); o=b.obj('kei_flk',0,True); o.matrix_world=F@ML@T4((0,0,1.122)); ani(o,3,lambda k:T4((0,0,kf(k,[(0,.075),(5.1,.075),(6.5,.205),(6.7,.205),(7.7,.075)],3))))      # 알갱이 높이
    dr=lambda k:.40*fr(7.5,8.5,k)*(1-fr(9.7,10.6,k)); b=MB(); b.b(-.15,.186,-.135,.135,.846,.860,M['kei_steel']); b.b(.1905,.206,-.165,.165,.826,1.090,M['kei_lac']); b.b(.206,.214,-.05,.05,1.03,1.042,M['kei_gun']); o=b.obj('kei_tray',.002); o.matrix_world=F@ML; ani(o,3,lambda k:T4((dr(k),0,0)))
    # 손의 길
    A0,B0=O(1.45,1.18),O(2.75,1.18); cap=.200*BS; pk=O(BP,BR,BZ+cap); dm=ML@V3((0,0,1.362+cap)); hz=V3((0,0,.30)); tr=ML@V3((.40,0,.862+.165)); pl=O(BQ,BR,BZ+.165)
    def way(p0,p1,c,u): """기둥 c 둘레로 팔을 돌리며 옮긴다""" ; a0,a1=math.atan2(p0.y-c.y,p0.x-c.x),math.atan2(p1.y-c.y,p1.x-c.x); d=(a1-a0+math.pi)%(2*math.pi)-math.pi; r0,r1=math.hypot(p0.x-c.x,p0.y-c.y),math.hypot(p1.x-c.x,p1.y-c.y); a=a0+d*u; r_=r0+(r1-r0)*u; return V3((c.x+r_*math.cos(a),c.y+r_*math.sin(a),p0.z+(p1.z-p0.z)*u))
    def arm(c,p,q,h,k,t0):
        """p 위에서 쉬다가 → 내려가 집고 → 들어 → 옮겨 → q 에 놓고 → 돌아온다. t0: 단계별 시각"""
        ru=fr(t0[4],t0[5],k)-fr(t0[9],t0[10],k); hi=way(p+h[0],q+h[1],c,ru); dn=(fr(t0[0],t0[1],k)-fr(t0[2],t0[3],k))*h[0].z+(fr(t0[6],t0[7],k)-fr(t0[8],t0[9],k))*h[1].z; return hi-V3((0,0,dn))
    TA=(.35,1.25,1.55,2.35,2.25,3.75,3.6,4.35,4.65,5.35,6.8)
    pA=lambda k:arm(A0,pk,dm,(hz,V3((0,0,.13))),k,TA); gA=lambda k:kf(k,[(0,.062),(1.2,.062),(1.5,.0445),(4.38,.0445),(4.62,.062)],3)
    # B: 화분 칸 위에서 쉬다가 서랍으로 → 집어 → 다시 화분 칸에
    TH=V3((0,0,.26))
    def pB(k):
        u=fr(6.4,8.0,k)-fr(9.1,10.0,k); dn=(fr(7.9,8.5,k)-fr(8.8,9.3,k))+(fr(9.85,10.3,k)-fr(10.5,11.0,k)); return way(pl+TH,tr+TH,B0,u)-V3((0,0,.26*dn))
    gB=lambda k:kf(k,[(0,.060),(8.45,.060),(8.75,.0985),(10.32,.0985),(10.5,.060)],3)
    for i,(c,p,g) in enumerate(((A0,pA,gA),(B0,pB,gB))): b_=R.mb(); b_.cyl((c.x,c.y,.02),.36,.30,M['kei_gun'],64); R.out(b_,'kei_ped',.01,True); robot(R,f'kei_rob{i}',c.x,c.y,.32,lambda k,p=p,g=g:(p(k),g(k)),1.32)
    c=O(4.35,1.18); b_=R.mb(); b_.cyl((c.x,c.y,.02),.36,.30,M['kei_gun'],64); R.out(b_,'kei_ped',.01,True); rest=O(4.42,2.45,1.42); robot(R,'kei_rob2',c.x,c.y,.32,lambda k:(rest,.05),1.32)
    # 주인공 병과 화분
    def hero(k):
        if k<1.5: return T4(O(BP,BR,BZ))@RZ(BP)
        if k<4.5: a=pA(k); return T4(a-V3((0,0,cap)))@RZ(BP+math.atan2(a.y-A0.y,a.x-A0.x)-math.atan2(pk.y-A0.y,pk.x-A0.x))
        u=fr(4.7,6.1,k); return T4(dm-V3((0,0,cap)))@RZ(BP)@Matrix.Diagonal((1,1,1-u,1)) if u<.985 else T4(dm-V3((0,0,cap)))@OFF       # 투입구에서 잘게 갈려 내려간다
    def heropot(k):
        if k<6.9: return T4(ML@V3((0,0,.862)))@OFF
        if k<8.75: return T4(ML@V3((dr(k),0,.862)))@RZ(BQ)
        if k<10.35: return T4(pB(k)-V3((0,0,.165)))@RZ(BQ)
        return on(BQ+ix(k)*SLOT)
    item('kei_hero','b',hero); item('kei_heropot','p',heropot)
def bottle(b,x,y,z,m,s=1.,lay=None):
    p=[(.001,0),(.030,0),(.034,.008),(.034,.05),(.031,.06),(.034,.07),(.034,.125),(.028,.155),(.014,.185),(.013,.205)]
    if lay is None: b.lathe((x,y,z),[(u*s,v*s) for u,v in p],m,24); b.cyl((x,y,z+.205*s),.0155*s,.018*s,M['kei_lac'],20)
    else: A=V3((math.cos(lay),math.sin(lay),0)); c=V3((x,y,z+.034*s)); [b.cyl(c+A*(v0*s),u0*s,(v1-v0)*s,m,20,u1*s,axis=A,cap=False) for (u0,v0),(u1,v1) in zip(p[1:],p[2:])]; b.cyl(c+A*.205*s,.0155*s,.018*s,M['kei_lac'],16,axis=A)
def room4(R):
    F=R.F; b=R.mb(); s=R.mb(); g=R.mb(); r=R_(9); cx,cy=60.6,6.0; C=(cx,cy,0); RI,RO=2.35,3.0
    # 원형 컨베이어
    s.lathe(C,[(RI,.86),(RO,.86)],M['kei_void'],192); [hoop(s,(cx,cy,.78),q,.05,.14,M['kei_steel'],192) for q in(RI-.05,RO)]; s.lathe((cx,cy,0),[(RO-.07,.78),(RO-.10,.10)],M['kei_gun'],192); [b.box((cx+(RO-.035)*math.cos(q),cy+(RO-.035)*math.sin(q),.44),(.075,.032,.62),M['r_oak'],q) for q in np.linspace(0,2*math.pi,220,endpoint=False)]; s.lathe((cx,cy,0),[(RI-.02,.78),(RI+.05,.30),(RI+.12,.10)][::-1],M['kei_lac'],192); [hoop(g,(cx,cy,.735),q,.014,.022,M['kei_lg'],192) for q in(RO+.012,RI-.026)]; hoop(s,(cx,cy,.02),RI+.14,RO-RI-.28,.09,M['kei_void'],128); hoop(g,(cx,cy,.032),RO-.135,.012,.012,M['kei_lg'],192)
    for i in range(72): a=i*math.pi/36; s.rod((cx+(RI+.01)*math.cos(a),cy+(RI+.01)*math.sin(a),.862),(cx+(RO-.01)*math.cos(a),cy+(RO-.01)*math.sin(a),.862),.006,M['kei_gun'],6)
    G=['#5fb98a','#2f8f86','#e8c25a','#d9724f','#f1efe6','#3c5f73']      # 재생 소재: 조각의 크기와 윤이 제각각인 압착판
    shard('k3_c0',G,15); shard('k3_c1',['#2f8f86','#8fd0c4','#d8efe6','#1f5f63'],13,'#e8f2ee'); shard('k3_c2',['#e8a24a','#f3d27a','#d9724f','#fff2d8'],14,'#f6ead0'); shard('k3_c3',['#7fb56a','#3f7d4a','#c9dd9a','#eef3dc'],12,'#eef0e2'); shard('k3_c4',['#26343a','#51686e','#a7b6b6','#e6eae8'],16,'#1a2224'); shard('k3_c5',['#d9724f','#f0b7a0','#fff3ee','#a9462f'],13,'#f8e7e0'); shard('k3_c6',['#ffffff','#d5dcd8','#9fb0aa'],18,'#f7f7f3',(.42,.45,.35)); shard('k3_glassy',['#2e8f5f','#5fc48c','#1c6a4a','#a9e4c4'],16,'#cfe9d9',(.8,.7,.5),.10,.8); shard('k3_flake',G,17,rough=.25,coat=.5)
    for i_,q_ in enumerate((['#2f8f86','#8fd0c4','#d8efe6','#1f5f63'],['#2e8f5f','#5fc48c','#1c6a4a','#a9e4c4'],['#7fb56a','#3f7d4a','#c9dd9a','#eef3dc'],['#e8a24a','#f3d27a','#d9724f','#fff2d8'],G,['#d9724f','#f0b7a0','#fff3ee','#a9462f'],['#ffffff','#d5dcd8','#9fb0aa','#e9ece8'])): shard(f'k3_h{i_}',q_,30,q_[1],(1.,1.,1.),.22,.35,True)      # 통에 쌓인 플레이크
    pbr('kei_card','oak_veneer_01',.8,tint='#d9b98a',rough=1.2,sat=.6); circ_act(R,cx,cy)
    for k,a in enumerate((.75,3.62,5.0)):                     # 빛으로 훑는 선별 문
        L=T4(C)@RZ(a)@T4(((RI+RO)/2,0,0)); q=MB(F@L); [q.b(u-.05,u+.05,-.22,.22,.02,1.62,M['kei_lac']) for u in(-.46,.46)]; q.b(-.51,.51,-.22,.22,1.46,1.62,M['kei_lac']); q.b(-.36,.36,.222,.226,1.50,1.58,M['kei_gun']); q.obj('kei_gate',.014); q=MB(F@L); [q.b(-.41,.41,u-.008,u+.008,1.445,1.458,M['kei_lt' if k else 'kei_lw']) for u in(-.14,0,.14)]; [q.b(u-.004,u+.004,-.16,.16,.95,1.42,M['kei_lt' if k else 'kei_lw']) for u in(-.405,.405)]; q.b(-.30,.1,.227,.229,1.535,1.545,M['kei_lg']); o=q.obj('kei_gatel'); o['lg']='glow'
        p=(cx+(RI+.32)*math.cos(a),cy+(RI+.32)*math.sin(a)); R.glow(*p,1.43,.5,.3,5,(.7,1,.95))
    s.lathe((cx,cy,.0),[(.001,.34),(.42,.34),(.45,.32),(.45,.02)],M['kei_basalt'],64); greens(R,[(cx+r.uniform(-.25,.25),cy+r.uniform(-.25,.25),.33) for _ in range(6)],8,(.7,1.0))
    # 천장에 뜬 재생 소재 고리(한 번 꼬인 띠)
    for i_,(b_,q_) in enumerate((('#1f7f4a',['#4fa86f','#155c37','#8fd0a0','#2f9158']),('#6ea23c',['#95c263','#3f7a2c','#c6dd8a','#7fb24c']),('#8fbfae',['#cfe4da','#5fa391','#3f8474','#a9cfc0']),('#dcd9c4',['#f2f0e4','#b4c4ae','#8fb39a','#e0b84c']),('#d8962e',['#ecc06a','#b86f22','#f4d9a0','#e2a748']),('#cb6530',['#e2935f','#954020','#f0c19c','#d67845']),('#b94e40',['#dc8374','#7d3027','#efbcb0','#cb6759']))): m_=shard(f'k3_p{i_}',q_,26,b_,(.42,.46,.36),.24,.4); p_=nt(m_)[1]; p_.inputs['Transmission Weight'].default_value=.22; p_.inputs['Emission Color'].default_value=hexc(b_); p_.inputs['Emission Strength'].default_value=.03
    mb=R.mb(); n=150; U=4; rr=2.72; cm=[f'k3_p{i_}' for i_ in(3,2,0,1,4,5,6)]
    def mob(a,w,h=0): t=a/2+.9; d=V3((math.cos(a),math.sin(a),0)); q=d*(rr+w*math.cos(t))+V3((0,0,w*math.sin(t))); nn=(d*-math.sin(t)+V3((0,0,math.cos(t))))*h; return V3((cx,cy,2.63))+q+nn
    for i in range(n):
        for j in range(U*2):
            w0=-.36+.72*j/(U*2)+.006; w1=-.36+.72*(j+1)/(U*2)-.006; a0=i*2*math.pi/n+.0022; a1=(i+1)*2*math.pi/n-.0022; m=M[r.choice(['k3_c0','k3_c3','k3_c1']) if r.random()<.10 else cm[int(i*7/n+r.random()*1.3+j*.08)%7]]; V=[mob(a,w,h) for h in(-.009,.009) for a,w in((a0,w0),(a1,w0),(a1,w1),(a0,w1))]; mb.add(V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    R.out(mb,'kei_mobius',0); P=[[tuple(mob(i*2*math.pi/160,e*.385)) for i in range(161)] for e in(-1,1)]; q=I.tubes(F,P,.011,M['kei_lwarm'],'kei_mobl'); q['lg']='glow'; [s.rod(mob(a,.0),(cx+rr*math.cos(a),cy+rr*math.sin(a),3.56),.004,M['kei_steel'],6) for a in np.arange(.3,6.2,1.047)]
    # 천장: 동심원 양모 흡음 고리
    for i,q in enumerate((3.55,3.85,4.15,4.45,4.75)): hoop(s,(cx,cy,2.90+.03*i),q,.035,.30,M['kei_felt'],160)
    s.lathe((cx,cy,3.25),[(.001,0),(5.05,0)],M['kei_white'],128); [hoop(g,(cx,cy,3.226),q,.022,.012,M['kei_lwarm'],160) for q in(3.70,4.0,4.3,4.6)]; hoop(s,(cx,cy,CEIL-.02),5.02,.05,.36,M['kei_white'],160); hoop(g,(cx,cy,CEIL-.026),5.03,.03,.006,M['kei_lw'],160); hoop(g,(cx,cy,3.215),3.38,.03,.02,M['kei_lwarm'],160); hoop(g,(cx,cy,3.215),4.90,.03,.02,M['kei_lwarm'],160); c=MB()
    R0=5.05; x0,x1,y0,y1=52.12,68.88,.12,11.3; A=sorted([i*2*math.pi/160 for i in range(160)]+[math.atan2(v-cy,u-cx)%(2*math.pi) for u in(x0,x1) for v in(y0,y1)]); hit=lambda a:max(R0,min(((x1 if math.cos(a)>0 else x0)-cx)/math.cos(a) if abs(math.cos(a))>1e-6 else 1e9,((y1 if math.sin(a)>0 else y0)-cy)/math.sin(a) if abs(math.sin(a))>1e-6 else 1e9)); n=len(A)
    c.add([(cx+R0*math.cos(a),cy+R0*math.sin(a),CEIL) for a in A]+[(cx+hit(a)*math.cos(a),cy+hit(a)*math.sin(a),CEIL) for a in A],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],M['kei_white']); R.out(c,'kei_c4',0); R.glow(cx,cy,3.235,6,6,85,(1,.985,.95)); [s.lathe((cx,cy,.0205),[(q,0),(q,.003),(q+w_,.003),(q+w_,0)],M[m_],192) for q,w_,m_ in((3.52,.02,'kei_brass'),(3.56,.42,'kei_c3f'),(4.0,.02,'kei_brass'),(4.62,.02,'kei_brass'))]; hoop(g,(cx,cy,.0205),4.30,.018,.004,M['kei_lg'],192)
    # 벽: 재생 소재 타일 + 둥근 순환 화면
    wy,wz=5.9,1.6; b.b(68.84,68.91,.8,11.0,.08,3.12,M['kei_void']); g.b(68.82,68.835,.85,10.95,.12,3.08,M['kei_wsoft']); mm=[['k3_glassy','k3_c1','k3_c4','k3_c4','kei_steel','k3_c1','r_felt'],['k3_c1','k3_glassy','k3_c6','k3_c6','kei_felt'],['kei_felt','k3_c3','k3_c3','k3_flake','r_oak'],['k3_c0','k3_c6','k3_c3','kei_p4','kei_card'],['k3_c2','r_oak','k3_c6','k3_c0','kei_card'],['k3_c5','k3_c2','r_wal','k3_c5','k3_c2','k3_c0']]; [R.spot((66.9,u,3.1),(68.8,u,1.5),26,70,(1,.97,.92)) for u in(1.8,3.8,8.0,10.0)]; ty,tz=.505,.49
    for i in range(20):
        for j in range(6):
            y,z=.9+i*ty,.13+j*tz; q=math.hypot(y+ty/2-wy,z+tz/2-wz)
            if q<1.28: continue
            d=r.uniform(.05,.20)+(.10 if q<1.75 else 0); b.b(68.80-d,68.80,y+.012,y+ty-.012,z+.012,z+tz-.012,M[r.choice(mm[int(np.clip((ty*20-(y-.9))/(ty*20)*8.6+r.uniform(-.7,.7)+.35*(j-2.5)/2.5,0,5))])])
    lathex(R,(68.80,wy,wz),[(1.24,0),(1.24,.30),(1.20,.34),(1.14,.34),(1.14,.28)],M['kei_steel'],128,flip=-1); lathex(R,(68.80,wy,wz),[(1.27,.02),(1.30,.02),(1.30,.05),(1.27,.05),(1.27,.02)],M['kei_lg'],128,True)
    a=np.linspace(0,2*math.pi,128,endpoint=False); me=bpy.data.meshes.new('kei_circd'); me.from_pydata([(68.51,wy-1.14*math.cos(t),wz+1.14*math.sin(t)) for t in a],[],[tuple(range(128))[::1]]); me.uv_layers.new(name='UVMap').data.foreach_set('uv',[q for t in a for q in(.5+.44*math.cos(t),.5+.44*math.sin(t))]); me.materials.append(emat('k3_flowm',FLOW,1.9)); new('kei_circd',me,F,True)
    # 창가: 색으로 나눈 재생 원료 기둥
    for i,(x,h) in enumerate(zip(np.arange(54.2,67.6,1.46),(1.5,1.9,1.2,1.75,2.05,1.35,1.8,1.1,1.6,1.95))): k=f'k3_h{(0,1,2,3,4,5,6,4,1,0)[i]}'; s.cyl((x,1.45,.02),.27,.22,M['kei_gun'],48); hoop(g,(x,1.45,.242),.215,.012,.012,M['kei_lwarm'],48); s.lathe((x,1.45,.25),[(.001,0),(.20,0),(.20,h-.06),(.17,h-.015),(.10,h+.025),(.001,h+.045)],M[k],48); s.cyl((x,1.45,.24),.215,2.25,M['kei_acr'],48,cap=False); s.cyl((x,1.45,2.49),.225,.05,M['kei_steel'],48); R.spot((x,1.95,3.12),(x,1.4,1.2),9,34)
    # 순환 소재 도서관(왼쪽)
    cs=['#c9d6d2','#7fb0a2','#e3c98f','#c7826b','#8aa2b8','#e9e7e0']; [mat(f'flk{i}',c,.4,trans=.0) for i,c in enumerate(cs)]
    b.b(53,68.4,YW-.42,YW-.02,.02,.1,M['r_blk'])
    for z in(.1,.62,1.14,1.66,2.18,2.7): b.b(53,68.4,YW-.42,YW-.02,z,z+.03,M['r_oak']); g.b(53.05,68.35,YW-.06,YW-.045,z-.02,z-.005,M['kei_wsoft'])
    for x in np.arange(53,68.6,1.1): b.b(x-.015,x+.015,YW-.42,YW-.02,.1,2.73,M['r_oak'])
    for i,x in enumerate(np.arange(53.1,68.2,1.1)):
        for j,z in enumerate((.13,.65,1.17,1.69,2.21)):
            q=r.random()
            if q<.34:
                for a in range(4): X=x+.17+a*.21; s.cyl((X,YW-.2,z),.07,.24,M['r_glass'],24,cap=False); s.cyl((X,YW-.2,z),.064,r.uniform(.08,.2),M[r.choice(['k3_flake','k3_c1','k3_c2','k3_c3','k3_c5','k3_glassy'])],24); s.cyl((X,YW-.2,z+.24),.072,.02,M['r_oak'],24)
            elif q<.62: [b.box((x+.1+a*.09,YW-.22,z+.16),(.05,.26,.3),M[r.choice(['r_wal','r_felt','kei_felt','r_ply1','k3_c0','k3_c1','k3_c3','k3_c5','r_marb','k3_c6'])]) for a in range(r.randrange(5,10))]
            elif q<.74: place(r.choice(['ceramic_vase_01','ceramic_vase_03']),F,x+.35,YW-.2,z,0,.85); place('potted_plant_04',F,x+.72,YW-.2,z,r.random()*6,1.3)
            elif q<.88: b.box((x+.5,YW-.22,z+.12),(.7,.28,.24),M['r_ply1' if j%2 else 'r_felt'])
    b.b(56.6,63.4,16.3,17.4,.86,.92,M['r_wal']); [b.b(x,x+.06,16.4,17.3,.02,.86,M['r_blk']) for x in(56.8,59.97,63.14)]; [place('bar_chair_round_01',F,57.4+i*1.3,15.9,.02,i) for i in range(5)]
    for i,(n,x) in enumerate((('clipboard',57.2),('classic_laptop',58.6),('potted_plant_02',60.2),('binder_notebook',61.4),('office_notepads',62.6))): place(n,F,x,16.85,.925,[.3,0,0,.2,.5][i],[1,.5,.8,1,1][i])
    [place('modern_ceiling_lamp_01',F,x,16.85,CEIL-1.17) for x in(57.6,60,62.4)]; ceil_flat(R,52.12,68.88,14.95,YW,(18.0,))
    tree(R,67.6,17.4,1.3,4); kiosk(R,65.4,9.4,2.6,FLOW,.6,.6)
    for a in(.6,2.1,3.6,5.1): R.spot((cx+4.6*math.cos(a),cy+4.4*math.sin(a),2.86),(cx+2.4*math.cos(a),cy+2.4*math.sin(a),.9),30,46,(1,.95,.88))
    R.out(b,'r4',.003); R.out(s,'r4s',0,True); R.out(g,'r4g',0,glow=True)

# ================= 5 환경평가: 세종의 실제 지형 위로 켜지는 빛 지도, 겹쳐 보는 유리 지도, 등고선 천장
NR=52                                                  # 길 조각 수
EM4='kei_site_em4.jpg' if os.path.exists(I.TX+'kei_site_em4.jpg') else '/srv/render/fx/site/kei_site_em4.jpg'      # 모형 땅의 빛 그림(tex_kei.py site)
def leafmat(name,cols,tv=None,tr=.30):
    """잎 덩어리: 그루마다 색이 조금씩 다르고, 아래와 속은 어둡고, 빛이 잎을 조금 지난다. tv: 한 덩어리로 합친 나무의 정해진 색 자리"""
    if name in M: return M[name]
    m=mat(name,cols[0],.62,spec=.35); N,p=nt(m); r=tv if tv is not None else N.n('ShaderNodeObjectInfo').outputs['Random']; a=N.n('ShaderNodeVertexColor',{'layer_name':'ao'}).outputs[0]
    c=N.ramp(r if tv is None else N.math('ADD',tv,0.),[(i/(len(cols)-1),q) for i,q in enumerate(cols)]); c=N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=1.,i6=c,i7=a).outputs[2]
    if name.endswith('_w'): c=N.mix(ss(N,N.n('ShaderNodeSeparateColor',i0=a).outputs[0],.70,.86),hexc('#86a35e'),c); tr=.18; p.inputs['Emission Color'].default_value=(1,.97,.93,1); N.t.links.new(N.math('MULTIPLY',ss(N,N.n('ShaderNodeSeparateColor',i0=a).outputs[0],.70,.86),.16),p.inputs['Emission Strength'])        # 흰 꽃이 핀 나무: 속은 풀빛, 바깥은 흰 꽃
    N.t.links.new(c,p.inputs['Base Color'])
    o=next(n for n in N.t.nodes if n.type=='OUTPUT_MATERIAL'); N.t.links.new(N.n('ShaderNodeMixShader',i0=tr,i1=p.outputs[0],i2=N.n('ShaderNodeBsdfTranslucent',Color=c).outputs[0]).outputs[0],o.inputs[0]); return m
LF=dict(b=['#5f7d3c','#7c9a4a','#93ab55','#6c8d45','#a9b765','#7fa050','#9fae5c'],c=['#35563c','#44694a','#527a56','#3c6046','#64875f'],w=['#ffffff','#fffaf0','#fdf3ec'])
def treemesh(kind,seed):
    """높이 1 인 나무 한 그루의 (꼭짓점, 면, 면마다 재질 0 줄기 1 잎, 꼭짓점 밝기). b 둥근 활엽수, t 키 큰 활엽수, c 침엽수, s 떨기나무"""
    r=R_(seed); V,F_,G,A=[],[],[],[]
    def tri(P,m,a): n=len(V); V.extend(tuple(q) for q in P); F_.append(tuple(range(n,n+len(P)))); G.append(m); A.extend([a]*len(P) if not isinstance(a,(list,tuple)) else a)
    th=.30 if kind!='s' else .12; rt=.030 if kind!='s' else .02; R0=[(math.cos(q)*rt,math.sin(q)*rt) for q in np.arange(5)*1.2566]
    for i in range(5): (x0,y0),(x1,y1)=R0[i],R0[(i+1)%5]; tri([(x0,y0,-.10),(x1,y1,-.10),(x1*.6,y1*.6,th+.15),(x0*.6,y0*.6,th+.15)],0,.8)
    if kind=='c':
        n=8; w=r.uniform(.17,.23)
        for i in range(n):
            u=i/(n-1); z=.12+.80*u; rad=w*(1-u)**.8+.018; k=9 if i<5 else 6; a0=r.random()*6.28
            for j in range(k):
                a=a0+j*6.2832/k+r.uniform(-.12,.12); q=rad*r.uniform(.78,1.15); da=2.6/k; tip=(q*math.cos(a),q*math.sin(a),z-.055*(1-u)-.01); top=(0,0,z+.13*(1-.5*u)); l=(q*.62*math.cos(a-da),q*.62*math.sin(a-da),z+.012); e=(q*.62*math.cos(a+da),q*.62*math.sin(a+da),z+.012); s_=.78+.40*u; tri([top,l,tip],1,[s_*.6,s_*.85,s_*1.25]); tri([top,tip,e],1,[s_*.6,s_*1.25,s_*.85])
        return V,F_,G,A
    # 활엽수: 크기가 다른 잎 뭉치 여러 개, 뭉치마다 바깥을 보는 작은 잎판
    lob=[]; c0,sx,sz=(.62,.30,.34) if kind=='b' else (.62,.19,.36) if kind=='t' else (.45,.38,.42); m_=dict(b=9,t=8,s=6)[kind]
    for i in range(m_): a=i*2.4+r.random(); u=(i+.5)/m_; z=c0+sz*(u*2-1)*.80; q=sx*math.sqrt(max(1-(u*2-1)**2,.05))*r.uniform(.45,.85); lob.append((V3((q*math.cos(a),q*math.sin(a),z)),r.uniform(.125,.18)*(1.2 if kind=='s' else 1.)))
    for c,q in lob:
        for j in range(15):
            u=2*(j+.5)/15-1; a=j*2.39996+r.random()*.6; d=V3((math.cos(a)*math.sqrt(1-u*u),math.sin(a)*math.sqrt(1-u*u),u)); p=c+d*q*r.uniform(.80,1.14); nn=(d+V3((r.uniform(-.7,.7),r.uniform(-.7,.7),r.uniform(-.3,.9)))).normalized(); x=nn.orthogonal().normalized(); x=Matrix.Rotation(r.random()*6.28,3,nn)@x; y=nn.cross(x); h=q*r.uniform(.42,.66); sh=(.62+.55*min(max((p.z-(c0-sz))/(2*sz),0),1))*(.72+.42*max(d.z*.6+.4,0)); tri([p-x*h-y*h*.55,p+x*h*.2-y*h*.8,p+x*h+y*h*.1,p+y*h*.85-x*h*.15],1,[sh*r.uniform(.82,1.15) for _ in range(4)])
    return V,F_,G,A
TK=[('b',1),('b',2),('b',3),('b',4),('t',5),('t',6),('t',7),('c',8),('c',9),('c',10),('c',11),('s',12),('s',13),('w',14),('w',15)]; TM={}
def treeproto(k):
    if k not in TM: TM[k]=treemesh('b' if TK[k][0]=='w' else TK[k][0],TK[k][1])
    return TM[k]
def tmesh(name,V,F_,G,A,mats):
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F_); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index',G); at=me.color_attributes.new('ao','FLOAT_COLOR','POINT'); q=np.repeat(np.clip(np.array(A,'f4'),0,1.6)[:,None],4,1); q[:,3]=1; at.data.foreach_set('color',q.ravel()); me.update(); return me
def lkind(k): t=TK[k][0]; return 'c' if t=='c' else 'w' if t=='w' else 'b'
def grove(R,name,T):
    """T: (x,y,z,높이,회전,나무 번호) → 한 물체로 심는다(원본만 메모리에 둔다)"""
    bark=mat('k4_bark','#4a3b2d',.9)
    if 'k4_trees' not in bpy.data.collections:
        co=bpy.data.collections.new('k4_trees')
        for k in range(len(TK)): V,F_,G,A=treeproto(k); co.objects.link(bpy.data.objects.new(f'k4_t{k:02d}',tmesh(f'k4_t{k:02d}',V,F_,G,A,[bark,leafmat('k4_leaf_'+lkind(k),LF[lkind(k)])])))
    co=bpy.data.collections['k4_trees']; T=np.array(T,'f8'); me=bpy.data.meshes.new(name); me.from_pydata(T[:,:3].tolist(),[],[])
    for n,ty,v in(('s','FLOAT',T[:,3]),('a','FLOAT',T[:,4]),('idx','INT',T[:,5].astype(int))): me.attributes.new(n,ty,'POINT').data.foreach_set('value',v)
    o=new(name,me,R.F); g=bpy.data.node_groups.new('GN_'+name,'GeometryNodeTree'); [g.interface.new_socket('Geometry',in_out=q,socket_type='NodeSocketGeometry') for q in('INPUT','OUTPUT')]; N=NT(g); gi,go=g.nodes.new('NodeGroupInput'),g.nodes.new('NodeGroupOutput'); at=lambda n,ty:N.n('GeometryNodeInputNamedAttribute',{'data_type':ty},Name=n).outputs['Attribute']
    ci=N.n('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value=co; ci.inputs['Separate Children'].default_value=True; ci.inputs['Reset Children'].default_value=True
    ip=N.n('GeometryNodeInstanceOnPoints',Points=gi.outputs[0],Instance=ci.outputs[0],Pick_Instance=True,Instance_Index=at('idx','INT'),Rotation=N.n('ShaderNodeCombineXYZ',i2=at('a','FLOAT')).outputs[0],Scale=N.n('ShaderNodeCombineXYZ',i0=at('s','FLOAT'),i1=at('s','FLOAT'),i2=at('s','FLOAT')).outputs[0]); g.links.new(ip.outputs[0],go.inputs[0]); o.modifiers.new('g','NODES').node_group=g; return o
def mbtree(P,k,p,h,a,tv):
    """움직이는 토막에 붙는 나무: 한 덩어리 메시로 합친다. P=(V,F,G,A)"""
    V,F_,G,A=treeproto(k); n=len(P[0]); c,s=math.cos(a)*h,math.sin(a)*h; P[0].extend((p[0]+x*c-y*s,p[1]+x*s+y*c,p[2]+z*h) for x,y,z in V); P[1].extend(tuple(i+n for i in f) for f in F_); P[2].extend(0 if g==0 else 1+tv+(3 if lkind(k)=='c' else 0) for g in G); P[3].extend(A)
def site_mats():
    """층층이 켜 쌓은 나무 지형, 수지로 부은 강, 층 줄눈이 있는 건물 모형"""
    m=pbr('k4_land','oak_veneer_01',1.6,rough=.62,bump=.25,val=1.15,sat=.20); N,p=nt(m); wood=p.inputs['Base Color'].links[0].from_socket; ro=p.inputs['Roughness'].links[0].from_socket if p.inputs['Roughness'].links else p.inputs['Roughness'].default_value; uv=N.n('ShaderNodeUVMap').outputs[0]
    def tx(f,cs='sRGB'): t=N.n('ShaderNodeTexImage',{'extension':'EXTEND'},Vector=uv); t.image=img(f,cs); return t.outputs[0]
    al,em=tx('kei_site.jpg'),tx(EM4); q=N.n('ShaderNodeSeparateColor',i0=al); wa=ss(N,q.outputs[0],.05,.018); gr=ss(N,N.math('SUBTRACT',q.outputs[1],N.math('MULTIPLY',N.math('ADD',q.outputs[0],q.outputs[2]),.5)),.035,.12)
    c=N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=.70,i6=wood,i7=N.n('ShaderNodeHueSaturation',Saturation=.75,Value=2.7,Color=al).outputs[0]).outputs[2]; c=N.mix(gr,c,hexc('#4a5a30')); c=N.mix(wa,c,hexc('#0c4a58')); N.t.links.new(c,p.inputs['Base Color']); N.t.links.new(N.math('ADD',N.math('MULTIPLY',N.math('SUBTRACT',1,wa),ro),N.math('MULTIPLY',wa,.05)),p.inputs['Roughness']); N.t.links.new(wa,p.inputs['Coat Weight'])
    e=N.n('ShaderNodeHueSaturation',Saturation=.72,Value=1.,Color=em).outputs[0]; N.t.links.new(e,p.inputs['Emission Color']); N.t.links.new(N.math('SUBTRACT',1.45,N.math('MULTIPLY',wa,1.05)),p.inputs['Emission Strength'])
    for nm,col,win in(('k4_bld','#d9cdb8','#77736a'),('k4_bld2','#e6e2d8','#7f8583'),('k4_bld3','#bda27e','#5c5040'),('k4_bldk','#e0a54e','#ffe3b0')):       # 단풍나무, 밝은 물푸레나무, 호두나무, 단지(밝은 놋쇠빛)
        m=mat(nm,col,.55); N,p=nt(m); c=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']); n=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeNewGeometry').outputs['Normal']); side=N.math('LESS_THAN',N.math('ABSOLUTE',n.outputs[2]),.5); fz=N.math('FRACT',N.math('DIVIDE',c.outputs[2],.025)); band=N.math('MULTIPLY',N.math('LESS_THAN',fz,.44),side); fx_=N.math('FRACT',N.math('DIVIDE',N.math('ADD',c.outputs[0],c.outputs[1]),.019)); band=N.math('MULTIPLY',band,N.math('GREATER_THAN',fx_,.24)); cell=N.n('ShaderNodeTexWhiteNoise',{'noise_dimensions':'2D'},Vector=N.n('ShaderNodeCombineXYZ',i0=N.math('FLOOR',N.math('DIVIDE',N.math('ADD',c.outputs[0],c.outputs[1]),.019)),i1=N.math('FLOOR',N.math('DIVIDE',c.outputs[2],.025))).outputs[0]).outputs['Value']
        N.t.links.new(N.mix(band,hexc(col),hexc(win if nm!='k4_bldk' else '#7a5a36')),p.inputs['Base Color']); N.t.links.new(N.math('SUBTRACT',.58,N.math('MULTIPLY',band,.40)),p.inputs['Roughness']); lit=N.math('MULTIPLY',band,N.math('GREATER_THAN',cell,.91 if nm!='k4_bldk' else .30)); N.t.links.new(N.mix(lit,hexc('#fff8ea' if nm!='k4_bldk' else col),hexc('#ffe2b8')),p.inputs['Emission Color']); N.t.links.new(N.math('MULTIPLY',lit,.75 if nm!='k4_bldk' else 1.8),p.inputs['Emission Strength']); m.cycles.emission_sampling='NONE'
def roadline():
    """(계획선: 곧장 숲을 가로지름, 비켜 가는 길). 모형의 실제 좌표(m)"""
    A=np.array([2255.,-1622.]); S=A+(np.array([4292.,-640.])-A)*np.linspace(0,1,NR+1)[:,None]; K=np.array([(2255,-1622),(2560,-1560),(2900,-1505),(3200,-1490),(3450,-1545),(3720,-1668),(3990,-1752),(4292,-1772)],float)
    for _ in range(4): K=np.concatenate([K[:1],np.stack([K[:-1]*.75+K[1:]*.25,K[:-1]*.25+K[1:]*.75],1).reshape(-1,2),K[-1:]])
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(K,axis=0).T))]; q=np.linspace(0,d[-1],NR+1); return S,np.stack([np.interp(q,d,K[:,i]) for i in(0,1)],-1)
HC5,HA5=(3800.,-1010.),(255.,170.)                    # 보호 식물 군락 자리와 반지름(모형의 실제 m)
def HAB(a,k=1.): q=k*(1+.10*math.sin(3*a+.6)+.06*math.sin(5*a)); return HC5[0]+HA5[0]*q*math.cos(a),HC5[1]+HA5[1]*q*math.sin(a)
def road_act(R,wood,P,Z,r):
    """계획선이 숲을 가로질러 그어진다 → 숲을 비켜 휜다 → 그 선 위에 길이 놓인다 → 숲과 숲을 잇는 생태 통로가 양쪽에서 자라 만난다"""
    F=R.F; S,D=roadline(); al='rdal'; ECM=[mat('k4_bark','#4a3b2d',.9)]+[leafmat(f'k4_lb{i}',LF['b'],(.12,.45,.80)[i]) for i in range(3)]+[leafmat(f'k4_lc{i}',LF['c'],(.15,.5,.85)[i]) for i in range(3)]
    def fade(name,col,rough,e=0,ec=None):
        if name in M: return M[name]
        m=mat(name,col,rough); N,p=nt(m); N.t.links.new(knob(N,al,1.),p.inputs['Alpha'])
        if e: p.inputs['Emission Color'].default_value=hexc(ec or col); p.inputs['Emission Strength'].default_value=e; calm(m)
        return m
    deck,edge,mid,fas,grass=fade('kei_rdd','#8b8f8e',.7,.05),fade('kei_rde','#f7f5ee',.5,.25),fade('kei_rdm','#ffbe62',.5,2.2),fade('kei_ecow','#f6f4ec',.5,.12),fade('kei_ecog','#4f6a38',.95); line=calm(mat('kei_plan','#ffa63c',.5,emit=4.2))
    zz=lambda Q:np.maximum(np.asarray(Z(Q[:,0],Q[:,1])),np.asarray(Z.s(Q[:,0],Q[:,1]))); xy=lambda Q:np.stack(P(Q[:,0],Q[:,1]),-1)
    # 길: 땅을 조금 고른 높이
    zr=np.asarray(Z(D[:,0],D[:,1])); zr=np.array([zr[max(i-2,0):i+3].max() for i in range(len(zr))]); kz=np.array([1,2,3,4,5,4,3,2,1])/25.; zr=np.convolve(np.pad(zr,4,'edge'),kz,'valid'); zr=np.maximum(zr,np.asarray(Z(D[:,0],D[:,1])))+.006; V=np.column_stack([xy(D),zr]); W_=.036
    T_=np.gradient(V[:,:2],axis=0); T_/=np.hypot(*T_.T)[:,None]; Nn=np.stack([-T_[:,1],T_[:,0]],-1); head=lambda k:NR*fr(6.4,8.9,k) if k>=2.6 else NR
    for i in range(NR):
        c=V3(V[i]); q=MB(); L=lambda o,z:[tuple(V3((*(V[j,:2]+Nn[j]*o),V[j,2]+z))-c) for j in(i,i+1)]
        def strip(o0,o1,z,m): a,b_=L(o0,z),L(o1,z); q.add(a+b_,[(0,2,3,1)],m)
        def wall(o,m,f): a,b_=L(o,-.03),L(o,.010); q.add(a+b_,[(0,2,3,1) if f else (1,3,2,0)],m)
        strip(-W_,W_,.010,deck); strip(-W_,-W_+.006,.0108,edge); strip(W_-.006,W_,.0108,edge); wall(-W_,edge,0); wall(W_,edge,1); q.add([L(o,z)[1] for o,z in((-W_,-.03),(W_,-.03),(W_,.010),(-W_,.010))],[(0,1,2,3)],edge)
        if i%2==0: strip(-.0022,.0022,.0110,mid)
        o=q.obj(f'kei_road{i}'); d=V3(V[i+1])-c; x=V3((T_[i][0],T_[i][1],0)); B=Matrix(((x.x,-x.y,0,0),(x.y,x.x,0,0),(0,0,1,0),(0,0,0,1))); G=F@T4(c)@B; o.data.transform(B.inverted()); o.matrix_world=G
        ani(o,4,lambda k,i=i:Matrix.Diagonal((min(max(head(k)-i,1e-4),1),1,1,1)) if head(k)>i and not 2.35<k<2.6 else OFF)
    # 계획선: 토막마다 양 끝을 이어 붙인다
    cache={}; lz=lambda Q:(lambda v:np.convolve(np.pad(v,2,'edge'),[.1,.2,.4,.2,.1],'valid'))(np.asarray(Z.s(Q[:,0],Q[:,1])))
    def pts(k):
        if k not in cache: u=fr(4.7,6.2,k); Q=S+(D-S)*u; cache.clear(); cache[k]=np.column_stack([xy(Q),lz(Q)+.078*(1-u)+.024*u])
        return cache[k]
    def seg(k,i):
        g=NR*fr(2.7,4.3,k); e=min(g-i,1.)
        if k<2.65 or e<=1e-3 or k>=9.0 or (k>6.4 and head(k)>i+1): return OFF
        q=pts(k); a,b_=V3(q[i]),V3(q[i+1]); v=(b_-a)*e; return T4(a)@v.to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Diagonal((1,1,v.length*1.02,1))
    for i in range(NR): q=MB(); q.cyl((0,0,0),.0074,1.,line,12); o=q.obj(f'kei_plan{i}',0,True); o['lg']='glow'; dry(o); o.matrix_world=F; ani(o,4,lambda k,i=i:seg(k,i))
    # 보호 식물 군락: 계획선이 닿으면 둘레가 밝아지고, 선은 그 자리를 비켜 간다. 평소에는 가는 놋쇠 울타리로 남는다
    hm=calm(mat('k4_hab','#b8925a',.3,.9)); N,p=nt(hm); p.inputs['Emission Color'].default_value=hexc('#fff0cf'); N.t.links.new(knob(N,'hab',.12),p.inputs['Emission Strength']); L=[(lambda x,y:(*P(x,y),float(Z.s(np.array(x),np.array(y)))))(*HAB(a)) for a in np.linspace(0,2*math.pi,72,endpoint=False)]; h_=np.array([q[2] for q in L]); h_=np.maximum(sum(np.roll(h_,j) for j in range(-5,6))/11,h_-.004)+.052; L=[(x,y,float(v)) for (x,y,_),v in zip(L,h_)]; L.append(L[0]); q=I.tubes(F,[L],.0042,hm,'k4_habl'); q['lg']='glow'; dry(q); q=R.mb(); [q.rod((x,y,z-.06),(x,y,z),.0022,hm,6) for x,y,z in L[:-1:6]]; R.out(q,'k4_habp',0)
    # 생태 통로: 산자락 숲(뒤)과 길 앞 작은 숲을 잇는 다리
    a,b_=np.array([[3300.,-1300.]]),np.array([[3262.,-1692.]]); pa,pb=V3((*xy(a)[0],float(zz(a)[0]))),V3((*xy(b_)[0],float(zz(b_)[0]))); ns=16; u_=V3((pb.x-pa.x,pb.y-pa.y,0)); LL_=u_.length; u_/=LL_; v_=V3((-u_.y,u_.x,0)); hw=.112
    top=lambda t:pa.z+(pb.z-pa.z)*t+.004+.088*math.sin(math.pi*t)**.8; flare=lambda t:hw*(1+.45*abs(2*t-1)**2.5)
    def pos(t,o=0.,z=0.): p_=pa+u_*(LL_*t)+v_*o; return V3((p_.x,p_.y,top(t)+z))
    ee=lambda k,j:fr(9.0+.11*j,9.45+.11*j,k) if k>=2.6 else 1.     # j: 끝에서 센 순서
    for i in range(ns):
        t0,t1=i/ns,(i+1)/ns; left=i<ns/2; j=i if left else ns-1-i; s0,s1=(t0,t1) if left else (t1,t0); c=pos(s0); q=MB(); Y=lambda t,o,z:tuple(pos(t,o,z)-c); f0,f1=flare(t0),flare(t1)
        def box(o0,o1,z0,z1,m): V_=[Y(t,o*f,z) for t,f in((t0,f0),(t1,f1)) for o,z in((o0,z0),(o1,z0),(o1,z1),(o0,z1))]; q.add(V_,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(3,2,1,0),(4,5,6,7)],m)
        box(-1,1,-.013,.0,fas); box(-.90,.90,.0,.004,grass); box(-1.03,-.92,-.018,.012,fas); box(.92,1.03,-.018,.012,fas)
        o=q.obj(f'kei_eco{i}'); x=u_*(1 if left else -1); B=Matrix(((x.x,-x.y,0,0),(x.y,x.x,0,0),(0,0,1,0),(0,0,0,1))); o.data.transform(B.inverted()); o.matrix_world=F@T4(c)@B; ani(o,4,lambda k,j=j:(lambda e:Matrix.Diagonal((max(e,1e-4),1,1,1)) if e>.004 and not 2.35<k<2.6 else OFF)(ee(k,j)))
        w=([],[],[],[]); nt_=11 if 0<i<ns-1 else 9
        for _ in range(nt_): t=t0+(t1-t0)*r.random(); h=r.uniform(.020,.050); p_=pos(t,r.uniform(-.80,.80)*flare(t),.002)-c; mbtree(w,r.choice((0,1,2,3,4,5,8,9,11,12)),p_,h,r.random()*6.28,r.randrange(3))
        o=new(f'kei_ecot{i}',tmesh(f'kei_ecot{i}',*w,ECM),F@T4(c)); ani(o,4,lambda k,j=j:(lambda e:Matrix.Scale(max(e,1e-4),4))(1-fr(1.5,2.2,k) if k<2.6 else fr(10.0+.09*j,10.6+.09*j,k)))
    # 길 앞 작은 숲
    for _ in range(230):
        a_=r.random()*6.283; d=math.sqrt(r.random()); x,y=3262+250*d*math.cos(a_),-1752+92*d*math.sin(a_); X_,Y_=P(x,y); k=r.choice((0,1,2,3,4,5,6,8,9,11,12)); wood.append((X_,Y_,float(Z(np.array(x),np.array(y))),r.uniform(.030,.055)*(.6 if k>10 else 1),r.random()*6.28,k))
    cue(R,4,lambda k:turn(rdal=1-fr(1.6,2.4,k) if k<2.5 else 1.,hab=.12+2.6*(fr(3.5,4.3,k)-fr(7.0,8.6,k))))
def room5(R):
    F=R.F; b=R.mb(); s=R.mb(); g=R.mb(); r=R_(12); cx,cy=77.4,6.6; LX,LY=8.4,4.532; SX=(-3300.,4300.); SY=(-1900.,2200.); sc=LX/(SX[1]-SX[0]); ex=2.1
    z=np.load(ROOT+'/data/dem.npz'); a=z['ax']; H=np.clip(z['H'],8,400).astype('f8'); import area; S=area.blur(H,7); k=np.clip((S-58)/25,0,1); H=S*(1-k)+area.blur(H,1.2)*k
    def hh(x,y): fx=np.clip((x-a[0])/20,0,len(a)-1.001); fy=np.clip((y-a[0])/20,0,len(a)-1.001); i=fx.astype(int); j=fy.astype(int); u=fx-i; v=fy-j; return H[j,i]*(1-u)*(1-v)+H[j,i+1]*u*(1-v)+H[j+1,i]*(1-u)*v+H[j+1,i+1]*u*v
    site_mats(); ZB=.74; ed=lambda x,y:np.clip(np.minimum(np.minimum(x-SX[0],SX[1]-x),np.minimum(y-SY[0],SY[1]-y))/650,0,1); Zs=lambda x,y:ZB+(hh(x,y)-14)*sc*ex*(.22+.78*ed(x,y)**2*(3-2*ed(x,y))); TS=.0215       # 한 층 두께(m): 켜 쌓은 나무판
    def Z(x,y): q=(Zs(x,y)-ZB)/TS; f=np.floor(q); u=np.clip((q-f-.72)/.28,0,1); return ZB+TS*(f+u*u*(3-2*u))
    Z.s=Zs; P=lambda x,y:(cx-(x-(SX[0]+SX[1])/2)*sc,cy+((y-(SY[0]+SY[1])/2)*-sc)); n,k=1120,604; mx,my=np.meshgrid(np.linspace(*SX,n),np.linspace(SY[1],SY[0],k)); X,Y=P(mx,my); ZZ=Z(mx,my)
    surf(R,'kei_land',X,Y,ZZ,M['k4_land'],glow=True); q=R.mb(); skirt(q,X,Y,ZZ,.60,M['kei_ply']); R.out(q,'kei_lskirt',0)
    b.b(cx-LX/2-.06,cx+LX/2+.06,cy-LY/2-.06,cy+LY/2+.06,.50,.60,M['r_oak']); b.b(cx-LX/2+.4,cx+LX/2-.4,cy-LY/2+.4,cy+LY/2-.4,.02,.50,M['kei_basalt']); [g.b(*q,.478,.492,M['kei_lwarm']) for q in((cx-LX/2+.04,cx+LX/2-.04,cy+LY/2-.05,cy+LY/2-.02),(cx-LX/2+.02,cx-LX/2+.05,cy-LY/2+.04,cy+LY/2-.04))]
    # 건물과 숲
    import inst as Q_; CMP=[tuple(np.mean(Q_.foot(q),0)) for q in 'ABCD']
    w=R.mb()
    for e in osm('wide_buildings.json'):
        if not e.get('geometry'): continue
        W=[LL(q) for q in e['geometry']][:-1]
        if len(W)<3 or not all(SX[0]+60<x<SX[1]-60 and SY[0]+60<y<SY[1]-60 for x,y in W): continue
        c=np.mean(W,0); zb=float(Z(np.array(c[0]),np.array(c[1]))); zt=zb+bh(e,W)*sc*2.5; own=min(math.dist(c,q) for q in CMP)<34; W=[P(*p) for p in W]; w.prism(W,zb-.02,zt,M['k4_bldk' if own else ('k4_bld','k4_bld2','k4_bld','k4_bld2','k4_bld','k4_bld3','k4_bld2')[int(abs(c[0])*7+abs(c[1])*3)%7]]); (zt-zb>.03) and w.prism([tuple(V3((*p,0)).lerp(V3((sum(q[0] for q in W)/len(W),sum(q[1] for q in W)/len(W),0)),.42)[:2]) for p in W],zt,zt+.006,M['k4_bld2'])
    R.out(w,'kei_bld',0); t=Image.open(I.TX+'kei_site.jpg').resize((910,455)); t=np.asarray(t,'f4'); gr=(t[...,1]-t[...,0]*.5-t[...,2]*.5); q=R.mb(); c=0; RD=np.array([P(*p) for p in roadline()[1]])
    q=[]; cell={}; wn=lambda x,y:noise.noise(V3((x/420.,y/420.,3.1)))
    for _ in range(150000):
        i,j=r.randrange(910),r.randrange(455)
        if gr[j,i]<24+r.random()*14: continue
        x,y=SX[0]+(i+r.random())/910*(SX[1]-SX[0]),SY[1]-(j+r.random())/455*(SY[1]-SY[0]); X_,Y_=P(x,y); hq=math.hypot((x-HC5[0])/HA5[0],(y-HC5[1])/HA5[1]); t=wn(x,y)+r.uniform(-.28,.28)
        if hq<1.02: k=r.choice((13,14,13,14,13,2,11)); h=r.uniform(.036,.056)*(.5 if k==11 else 1.); gap=.018                   # 군락: 꽃이 하얀 나무
        elif t>.16: k=r.choice((7,8,9,10)); h=r.uniform(.052,.088); gap=.021
        elif r.random()<.13: k=r.choice((11,12)); h=r.uniform(.016,.026); gap=.012
        else: k=r.choice((0,1,2,3,4,5,6)); h=r.uniform(.038,.068); gap=.0165
        if 1.02<=hq<1.24: continue                                         # 울타리 둘레는 틔워 둔다
        if np.min((RD[:,0]-X_)**2+(RD[:,1]-Y_)**2)<.0072: continue                      # 새 길 자리는 비워 둔다
        u_,v_=int(X_/.024),int(Y_/.024)
        if any((X_-a_)**2+(Y_-b_)**2<gap*gap for du in(-1,0,1) for dv in(-1,0,1) for a_,b_ in cell.get((u_+du,v_+dv),())): continue
        cell.setdefault((u_,v_),[]).append((X_,Y_)); q.append((X_,Y_,float(Z(np.array(x),np.array(y)))-.001,h,r.random()*6.28,k))
        if len(q)>=15000: break
    road_act(R,q,P,Z,r); grove(R,'kei_wood',q); print('나무',len(q),flush=True)
    # 바람개비 발전기(능선)
    for i,(x,y) in enumerate(((3350,-900),(3700,-600),(2700,-1300),(-2900,1700),(-1500,1500),(3100,1250))):
        X_,Y_=P(x,y); z=float(Z(np.array(float(x)),np.array(float(y)))); s.cyl((X_,Y_,z-.02),.010,.46,M['kei_lac'],14,.005); s.rod((X_,Y_-.02,z+.44),(X_,Y_+.03,z+.44),.011,M['kei_lac'],12); q=MB()
        for u in range(3): a_=u*2.0944; d=V3((math.cos(a_),0,math.sin(a_))); e=V3((-math.sin(a_),0,math.cos(a_))); q.add([d*.006-e*.006,d*.05+e*.013,d*.23,d*.05-e*.006],[(0,1,2,3),(3,2,1,0)],M['kei_lac'])
        o=q.obj(f'kei_blade{i}'); o.matrix_world=F@T4((X_,Y_+.035,z+.44)); ani(o,4,lambda k,i=i:Matrix.Rotation(i+4*math.pi*k/ACT[4],4,'Y'))
    # 겹쳐 보는 유리 지도 네 장
    for i in range(4):
        x=83.1+i*.85; y0,y1=5.4,8.7; quad(R,f'kei_pane{i}',x,y1,y0,.34,2.84,emat(f'kei_laym{i}',f'kei_lay{i}.png',[1.6,2.0,1.8,2.2][i],'#0c1413',.08,alpha=True),uv=(.0,.02,1,.80)); s.b(x-.004,x+.004,y0,y1,.32,2.86,M['kei_acr']); b.b(x-.05,x+.05,y0-.03,y1+.03,.02,.32,M['kei_basalt']); g.b(x-.012,x+.012,y0,y1,.315,.323,M[['kei_lw','kei_lt','kei_lg','kei_la'][i]]); [s.b(x-.008,x+.008,u-.008,u+.008,.32,2.86,M['kei_steel']) for u in(y0,y1)]
    # 등고선 천장: 겹겹이 매달린 참나무 판 사이로 새는 빛
    x0,x1,y0,y1=69.5,86.3,.4,11.2; st=.12; nx,ny=int((x1-x0)/st)+1,int((y1-y0)/st)+1; gx,gy=np.meshgrid(np.linspace(0,1,nx),np.linspace(0,1,ny)); B=lambda u,v,p,q:np.exp(-((gx-u)/p)**2-((gy-v)/q)**2); f=.95*B(.44,.50,.22,.30)+.8*B(.78,.66,.14,.26)+.62*B(.14,.72,.12,.22)+.5*B(.70,.12,.13,.16)+.35*B(.2,.15,.12,.14)+.05*np.sin(gx*17+gy*5)+.05*np.cos(gy*13-gx*8); f[0]=f[-1]=-1; f[:,0]=f[:,-1]=-1; xy=lambda L:[[(x0+u*st,y0+v*st) for u,v in p] for p in L]
    for i,t in enumerate((.10,.27,.44,.61,.78)):
        z=3.195-i*.105; L=xy(contour(f,t)); curve(R,f'kei_top{i}',L,z,.021,M['kei_ply'],.002); L=xy(contour(f,t+.035)); curve(R,f'kei_topl{i}',L,z+.031,0,M['kei_lwarm'],.0085,False,True)
    c=R.mb(); c.b(69.12,86.95,.12,11.3,3.240,3.262,M['kei_white']); R.out(c,'kei_c5',0)
    for x in(72,75.5,79,82.5): R.glow(x,5.8,3.236,2.6,9,20,(1,.93,.82))
    ff=np.zeros((90,150)); gx,gy=np.meshgrid(np.linspace(69.2,86.0,150),np.linspace(1.5,11.4,90)); q_=np.maximum(np.abs(gx-cx)/(LX/2+.1),np.abs(gy-cy)/(LY/2+.1)); ff=np.hypot(np.maximum(np.abs(gx-cx)-LX/2+.3,0),np.maximum(np.abs(gy-cy)-LY/2+.3,0))+.28*np.sin(gx*.9+gy*.5)+.20*np.sin(gy*1.7-gx*.6)      # 모형에서 바닥으로 번지는 등고선 상감
    for i,t in enumerate((.75,1.15,1.55,1.95,2.35,2.75)): L=[[(69.2+u*16.8/149,1.5+v*9.9/89,.021) for u,v in p] for p in contour(np.pad(ff,1,constant_values=9)*-1,-t)]; L=[[(min(max(x,69.25),86),min(max(y,1.55),11.35),z_) for x,y,z_ in p] for p in L]; q=I.tubes(F,[p+[p[0]] for p in L],.007 if i%2 else .009,mat('k4_floorl','#a5f08a',.5,emit=1.1) if i==1 else M['kei_brass'],'kei_floorc'); q['lg']='glow' if i==1 else 'int'
    # 왼쪽 회의 자리, 창가
    ceil_flat(R,69.12,86.95,14.95,YW,(18.3,)); slats(b,69.4,86.6,YW-.02,.1,CEIL,'r_wal'); b.b(72.2,78.8,16.0,17.4,.7,.745,M['r_wal']); [b.b(x,x+.08,16.2,17.2,.02,.7,M['r_blk']) for x in(72.9,78.0)]
    for i in range(6): place('dining_chair_02',F,72.9+i*1.05,15.75,.02,math.pi+r.uniform(-.15,.15)); place('dining_chair_02',F,72.9+i*1.05,17.65,.02,r.uniform(-.15,.15))
    for i in range(3): place('hanging_industrial_lamp',F,73.6+i*1.9,16.7,CEIL); place('classic_laptop',F,73.4+i*2.1,16.4,.75,math.pi,.5); place('office_notepads',F,74.3+i*2,17.0,.75,.4)
    place('potted_plant_02',F,75.6,16.7,.75,0,.8); tree(R,82.6,17.6,1.35,5); tree(R,70.6,18.4,1.25); tree(R,81,18.5,1.25,2); bed(R,71.0,84.6,.75,1.45,11,.40); [tree(R,x,y,s_,q) for x,y,s_,q in((85.9,2.0,1.4,1),)]
    xw=lambda y:85.74-(y-9.3)*.078 if y<13.3 else 86.45                       # 복도 끝: 살아 있는 벽(건물 끝면이 비스듬해서 따라감)
    for y0,y1 in((8.95,13.28),(13.34,19.4)):
        A=lambda d,e=0:[(xw(y0)+d,y0-e),(xw(y1)+d,y1+e),(xw(y1)+.09,y1+e),(xw(y0)+.09,y0-e)]; b.prism(A(0),.12,3.12,M['r_dark']); [b.prism(A(-.12,.02),*q,M['kei_gun']) for q in((.05,.13),(3.1,3.16))]; [g.prism([(xw(y0)-.135,y0),(xw(y1)-.135,y1),(xw(y1)-.12,y1),(xw(y0)-.12,y0)],q,q+.012,M['kei_lg']) for q in(.135,3.085)]
    for y in np.arange(9.05,19.35,.24):
        for z in np.arange(.25,3.05,.22): n_,v=r.choice([('fern_02','b'),('fern_02','c'),('fern_02','a'),('calathea_orbifolia_01','a'),('calathea_orbifolia_01','b'),('anthurium_botany_01','b'),('anthurium_botany_01','c')]); veg(R,n_,v,xw(y),y+r.uniform(-.08,.08),z+r.uniform(-.05,.05),0,r.uniform(.55,.95),Matrix.Rotation(-1.15,4,'Y')@RZ(r.random()*6))
    for y,l_ in((11.1,4.4),(16.6,5.4)): R.light(84.55,y,3.0,.35,l_,95,(1,.98,.92)).rotation_euler=(F@Matrix.Rotation(-.98,4,'Y')).to_euler()
    for y in(9.8,12.2,14.6,17,18.8): R.spot((83.6,y,3.1),(85.8,y,1.5),260,78,(1,.97,.9))
    b.b(82.6,85.9,2.6,4.6,.02,.034,M['r_rug']); place('modern_arm_chair_01',F,83.2,3.6,.03,1.3); place('modern_arm_chair_01',F,85.2,3.9,.03,-1.2); place('modern_coffee_table_02',F,84.2,3.5,.03,0,.8)
    kiosk(R,82.3,9.7,2.5,'kei_site_em.jpg')
    for x in(cx-3,cx-1,cx+1,cx+3): R.spot((x,cy+3.6,2.70),(x,cy,.8),80,50,(1,.97,.92)); R.spot((x+1.6,cy-3.3,2.62),(x-.3,cy+.2,.8),290,50,(1,.955,.88))       # 창 쪽 뒤에서 비스듬히 들어와 능선과 건물에 그림자를 만든다
    R.out(b,'r5',.003); R.out(s,'r5s',0,True); R.out(g,'r5g',0,glow=True)

def dress(R):
    """동선 마감: 루버 천장, 안내 띠, 화단, 간접광"""
    r=R_(33); xs=[-1.5]+R.PX+[R.END-1.5]
    for i in range(5): x0,x1=xs[i],xs[i+1]; walk(R,x0+.12,x1-.12); baffles(R,x0+.5,x1-.5,11.45,14.7,m='r_oak'); q=R.mb(); [q.b(x0+.6,x1-.6,y-.018,y+.018,3.13,3.145,M['r_led']) for y in(12.1,14.0)]; R.out(q,'dl',0); [R.light(x,13,3.2,3.4,2.6,95) for x in np.arange(x0+2.4,x1-1.5,4.2)]
    bed(R,14.2,16.7,14.95,15.4,21,.42,'r_wht',led=False); bed(R,20.4,23.0,15.0,15.45,22,.42,'r_wht',led=False); bed(R,66.0,68.4,10.75,11.2,24,.36); tree(R,34.2,15.9,1.25,2); tree(R,51.1,16.6,1.25,1); tree(R,53.4,15.9,1.25,4)
    for i in range(3): desk(R,20.4+i*2.5,16.6,0,40+i)
    for i in range(3): desk(R,20.4+i*2.5,17.5,math.pi,43+i)
    for x0,e in((1,330),(19.5,330),(36.5,90),(54,330),(70.5,215)):       # 벽·천장을 채우는 간접광
        R.light(x0+7.5,6.5,2.2,12,8,e,(1,.96,.9)).rotation_euler=(R.F@Matrix.Rotation(math.pi,4,'X')).to_euler(); R.light(x0+7.5,17.2,2.2,12,3,130,(1,.94,.86)).rotation_euler=(R.F@Matrix.Rotation(math.pi,4,'X')).to_euler(); R.light(x0+7.5,6.0,2.95,12,8,e*.8,(1,.98,.95))

LABS=[ # 연구실 멈춤: 이름, 카메라, 시선, 렌즈
 ('climate',(2.9,13.2,1.62),(9.9,7.0,1.72),20),('air',(20.6,12.8,1.62),(28.9,6.3,1.55),20),('water',(37.3,12.9,2.05),(45.6,6.0,1.1),20),('circular',(54.4,12.9,1.85),(61.8,6.5,1.35),20),('assess',(71.6,12.7,2.05),(78.9,6.9,1.28),20)]
def build(R):
    FI[0]=R.F.inverted(); KN.clear(); MOUTHN.clear()
    mats_kei(); shell(R,fl=('kei_slate','kei_pale','kei_slate','r_terr','r_floor'),ceil=('open',)*5)
    for f in(room1,room2,room3,room4,room5,dress): f(R)
