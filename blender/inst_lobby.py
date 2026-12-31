"""A동(연구지원동) 공용부: 1층 로비와 대강당. 분위기는 실제 로비(톱니 천창, 층층 발코니, 은빛 둥근 기둥)를 따르고 배치·사물·조형물은 창작
  층 좌표: x=0 정면 유리(링 캐노피 쪽), +x 안쪽, y=0 오른쪽(발코니와 엘리베이터), y=17 왼쪽 유리벽(광장). 로비 x 0~28, 대강당 x 30~58
  FRAME() 층 좌표계(파빌리온 실측 자리)   scene() 내부 전용 장면   build(R) 껍데기까지 모두   LEG[0] 고리를 통과해 2층 문으로 들어가는 길"""
from real import *
from lib import st
W,H=17.,11.; Z2,Z3=4.2,7.9; ZC=10.35          # 폭, 높이, 2층·3층 바닥, 흰 천장
RC=Vector((12.6,9.6,6.05)); RA,RB=4.15,2.95   # 매달린 고리: 중심, 가로·세로 반지름
ACT={0:12,1:12}                               # 동작 한 바퀴(초). 로비: 고리의 쪽이 넘어가고 빛이 한 바퀴 흐른다. 대강당: 무대 화면 속 단지에 창이 하나씩 켜지고 건물 뒤로 해가 뜬다
LABS=[('lobby',(.7,9.9,1.7),(12.6,8.8,4.3),19.5),('hall',(32.4,6.5,6.2),(50.,8.65,3.95),21.5)]
LEG={0:[((7.6,10.2,4.0),(15.,9.2,6.4),18),((13.2,9.45,5.8),(26.5,8.6,5.85),20),((25.2,8.5,5.95),(41.,8.5,5.4),20),((29.9,8.35,6.0),(47.,8.6,4.4),19)]}
SUN={'dawn':(17,70),'day':(57,8),'dusk':(11,18),'night':(38,140)}
GATE,DIR=(-.9,8.6),(1,0)                      # 들어오는 문 가운데(층 좌표)와 방향
APP=[((-34.,24.,9.),(-8.,10.,3.2),25),((-22.6,10.9,1.9),(-2.,9.2,3.0),21),((-10.2,10.4,1.75),(4.,8.8,2.6),19)]      # 건물 앞 → 링 캐노피 아래 → 문(층 좌표, 외부 모델에 맞춰 조정할 것)
def FRAME(z=.03):                              # bld_a.lobby_frame() 과 같은 자리
    a,u,v=st(41.05,12.95),(.7715,-.6362),(.6362,.7715); return I.frame(a,u,v,z)
def room(): return Room(FRAME(),[30.],58.,None,(0,1),'LOBBY')
def scene():
    """내부 전용: 창밖은 파노라마(PANO/LOBBY_*.hdr)가 있으면 그것, 없으면 하늘"""
    import world4 as W4; bpy.ops.wm.read_factory_settings(use_empty=True); W4.setup('LOBBY' if os.path.exists(f'{W4.PANO}/LOBBY_dawn.hdr') else None,SUN); X.materials(); I.mats(); import real; real.mats(); R=room(); build(R); W4.assign(); return R
# ---------- 시간대별 빛 ----------
LK=('dawn','day','dusk','night')
def wenv(k):
    import world4 as W4; return [float(v) for v in W4.LOOKS['in'][k]['w']['env_'+k]]
def per(o,lv,col=None):
    """등 하나를 시간대별 밝기로 나눈다. lv=(새벽,낮,노을,밤). 그 시간대에만 쓰이는 조명 그룹(env_*)에 담아 네 장면이 서로 다른 상태가 되게 한다"""
    out=[]
    for i,(k,l) in enumerate(zip(LK,lv)):
        if l<=0: continue
        c=col[i] if col and isinstance(col[0],(tuple,list)) else (col or tuple(o.data.color)); c=[a/b for a,b in zip(c,wenv(k))]; m=max(c); q=o.copy(); q.data=o.data.copy(); q.data.color=[v/m for v in c]; q.data.energy=o.data.energy*l*m; q['lg']='env_'+k; bpy.context.scene.collection.objects.link(q); q.matrix_world=o.matrix_world.copy(); out.append(q)
    bpy.data.objects.remove(o); return out
def nite(o,col=(1,.86,.70)):
    """밤에 가장 밝고 낮에는 거의 꺼지는 등(city 그룹)"""
    c=[a/b for a,b in zip(col,(1,.76,.46))]; m=max(c); o.data.color=[v/m for v in c]; o.data.energy*=m; o['lg']='city'; return o
def addm(name,k,e,col):
    """겹쳐도 되는 발광 재질: 뒤가 비치고 빛만 더한다"""
    n=f'{name}_{k}'
    if n in M: return M[n]
    m=bpy.data.materials.new(n); M[n]=m; m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); c=[a/b for a,b in zip(col,wenv(k))]; N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeAddShader',i0=N.n('ShaderNodeBsdfTransparent').outputs[0],i1=N.n('ShaderNodeEmission',Color=(*c,1),Strength=e).outputs[0]).outputs[0]); m.cycles.emission_sampling='NONE'; return m
def shine(R,name,lv,e,col,fn):
    """시간대별로 밝기가 다른 발광체. fn(b,재질,i): i 번째 겹의 모양을 조금씩 어긋나게 만든다"""
    for i,(k,l) in enumerate(zip(LK,lv)):
        if l>0: b=R.mb(); fn(b,addm(name,k,e*l,col),i); o=R.out(b,f'{name}_{k}',0); o['lg']='env_'+k; o.visible_shadow=False
def clock(R,name,T,fn):
    """재질 속 시계: 보이지 않는 점 하나가 움직일 때마다 fn(동작 안 시각)을 부른다"""
    o=bpy.data.objects.new(name,None); bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F
    def f(t): fn(I.lt(t,T)); return Matrix()
    I.anim(o,'fn',f)
def val(N,name,v=0.): x=N.n('ShaderNodeValue'); x.name=name; x.outputs[0].default_value=v; return x.outputs[0]
def crest(N,u,t,p): return N.math('POWER',N.math('ADD',.5,N.math('MULTIPLY',N.math('COSINE',N.math('MULTIPLY',N.math('SUBTRACT',u,t),2*math.pi)),.5)),p)
# ---------- 재질 ----------
def tiled(name,img,tile,S,rough,joint=.004,jc=.35,tv=.10,val=1.,sat=1.,bump=.12,coat=0,brick=0.,rv=.25,tex=None,off=(0,0),book=False,swap=False,cyl=None):
    """면 방향에 맞춰 석판을 붙인 재질. 판마다 무늬 자리와 밝기가 다르고 줄눈이 파인다
    book: 두 장씩 무늬가 거울처럼 맞는다. swap: 결을 90도 돌린다. cyl=(x,y,r): 둥근 테두리를 따라 감는다"""
    if name in M: return M[name]
    m=mat(name,'#ffffff',rough,coat=coat); N,p=nt(m); tc=N.n('ShaderNodeTexCoord'); c=N.n('ShaderNodeSeparateXYZ',i0=tc.outputs['Object']); n=N.n('ShaderNodeSeparateXYZ',i0=tc.outputs['Normal']); g=N.math
    iz=g('GREATER_THAN',g('ABSOLUTE',n.outputs[2]),.6); iy=g('GREATER_THAN',g('ABSOLUTE',n.outputs[1]),.62); a=g('MAXIMUM',iz,iy); lerp=lambda t,x,y:g('ADD',g('MULTIPLY',t,x),g('MULTIPLY',g('SUBTRACT',1,t),y))
    u=g('ADD',lerp(a,c.outputs[0],c.outputs[1]),off[0]); v=g('ADD',lerp(iz,c.outputs[1],c.outputs[2]),off[1])
    if cyl: dx,dy=g('SUBTRACT',c.outputs[0],cyl[0]),g('SUBTRACT',c.outputs[1],cyl[1]); u=g('MULTIPLY',g('ARCTAN2',dy,dx),cyl[2]); v=lerp(iz,g('SQRT',g('ADD',g('MULTIPLY',dx,dx),g('MULTIPLY',dy,dy))),c.outputs[2])
    cv=g('FLOOR',g('DIVIDE',v,tile[1])); u=g('ADD',u,g('MULTIPLY',g('FLOORED_MODULO',cv,2),brick*tile[0])); cu=g('FLOOR',g('DIVIDE',u,tile[0])); us=u
    if book: cu0=cu; od=g('FLOORED_MODULO',cu,2); lo=g('SUBTRACT',u,g('MULTIPLY',cu,tile[0])); us=lerp(od,g('SUBTRACT',tile[0],lo),lo); cu=g('FLOOR',g('DIVIDE',cu,2))
    w=N.n('ShaderNodeTexWhiteNoise',{'noise_dimensions':'3D'},Vector=N.n('ShaderNodeCombineXYZ',i0=cu,i1=cv,i2=g('ADD',g('MULTIPLY',iz,7),g('MULTIPLY',iy,3))).outputs[0]).outputs['Color']; r=N.n('ShaderNodeSeparateColor',i0=w)
    q=[g('ADD',g('DIVIDE',us,S),g('MULTIPLY',r.outputs[0],9.7)),g('ADD',g('DIVIDE',v,S),g('MULTIPLY',r.outputs[1],7.3))]; q=q[::-1] if swap else q; q=N.n('ShaderNodeCombineXYZ',i0=q[0],i1=q[1]).outputs[0]
    if tex: col=tex(N,tc.outputs['Object'],r)
    else: t=N.n('ShaderNodeTexImage',Vector=q); t.image=bpy.data.images.load(I.TX+img+'.jpg',check_existing=True); col=t.outputs[0]
    fu=g('FRACT',g('DIVIDE',u,tile[0])); fv=g('FRACT',g('DIVIDE',v,tile[1])); du=g('MULTIPLY',g('MINIMUM',fu,g('SUBTRACT',1,fu)),tile[0]); dv=g('MULTIPLY',g('MINIMUM',fv,g('SUBTRACT',1,fv)),tile[1]); j=N.n('ShaderNodeMapRange',i0=g('MINIMUM',du,dv),i1=joint*.35,i2=joint*.65,i3=1.,i4=0.).outputs[0]
    bv=g('ADD',1-tv/2,g('MULTIPLY',r.outputs[2],tv)); col=N.n('ShaderNodeHueSaturation',Saturation=sat,Value=g('MULTIPLY',bv,val),Color=col).outputs[0]; col=N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=j,i6=col,i7=(jc,jc,jc*.96,1)).outputs[2]
    N.t.links.new(col,p.inputs['Base Color']); ro=N.noise(tc.outputs['Object'],1.7,5,.6); N.t.links.new(g('ADD',g('MULTIPLY',rough,g('ADD',1-rv*.5,g('MULTIPLY',ro,rv))),g('MULTIPLY',j,.45)),p.inputs['Roughness'])
    N.t.links.new(N.n('ShaderNodeBump',Strength=.6*bump/.12,Distance=.0015,Height=g('SUBTRACT',1,j)).outputs[0],p.inputs['Normal']); return m
def granite(N,co,r):
    """잔알갱이 화강석: 밝은 회색에 검정·분홍·흰 알갱이"""
    v=N.n('ShaderNodeTexVoronoi',{'feature':'F1'},Vector=co,Scale=210.); k=N.n('ShaderNodeSeparateColor',i0=v.outputs['Color']).outputs[0]; v2=N.n('ShaderNodeTexVoronoi',{'feature':'F1'},Vector=co,Scale=95.); k2=N.n('ShaderNodeSeparateColor',i0=v2.outputs['Color']).outputs[1]
    a=N.ramp(k,[(0,'#4a4744'),(.10,'#6f6b67'),(.13,'#a9a49e'),(.45,'#c0bbb4'),(.70,'#d4cfc8'),(.9,'#cdbcae'),(1,'#ebe7e1')]); b=N.ramp(k2,[(0,'#6b6763'),(.14,'#b9b4ad'),(.7,'#cac5be'),(1,'#d6d1ca')]); return N.mix(.38,a,b)
def mats_():
    tiled('lb_beigeL','lobby_beige',(1.35,1.25),2.6,.13,.005,.5,.08,1.0,1.0,off=(0,.2)); tiled('lb_beigeF','lobby_beige',(1.35,3.7),2.6,.13,.005,.5,.06,1.02,1.05,off=(0,.7)); tiled('lb_empe','lobby_empe',(1.45,2.8),4.1,.05,.003,.45,.05,1.,1.,coat=.35,off=(-.3,0),book=True,swap=True); tiled('lb_empeR','lobby_empe',(3.04*math.pi/8,9.),4.1,.05,.003,.45,.05,1.,1.,coat=.35,book=True,swap=True,cyl=(RC.x+.5,RC.y,3.04)); tiled('lb_empeF','lobby_empe',(1.2,1.2),2.6,.045,.002,.5,.08,1.05,1.,coat=.3); tiled('lb_path','lobby_beige',(1.5,.75),2.4,.05,.003,.55,.06,1.0,.9,coat=.25,brick=.5)
    tiled('lb_floor',None,(.9,.9),1,.042,.003,.62,.06,.80,.9,tex=granite,rv=.8,coat=.25); tiled('lb_step',None,(1.25,3.),1,.16,.003,.6,.04,1.08,.7,tex=granite)
    m=mat('lb_white','#f3f1ec',.62); N,p=nt(m); c=N.n('ShaderNodeTexCoord').outputs['Object']; N.t.links.new(N.n('ShaderNodeBump',Strength=.12,Distance=.002,Height=N.noise(c,160,3)).outputs[0],p.inputs['Normal']); N.t.links.new(N.mix(N.noise(c,.9,5),hexc('#efece6'),hexc('#f7f5f1')),p.inputs['Base Color'])
    m=pbr('lb_baf','rough_linen',.42,sat=.10,val=1.,rough=1.,bump=1.6); N,p=nt(m); l=p.inputs['Base Color'].links[0].from_socket; c=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']); k=N.n('ShaderNodeTexWhiteNoise',{'noise_dimensions':'2D'},Vector=N.n('ShaderNodeCombineXYZ',i0=N.math('FLOOR',N.math('DIVIDE',c.outputs[0],1.36)),i1=N.math('FLOOR',N.math('DIVIDE',N.math('SUBTRACT',c.outputs[1],YS+.1),(W-1.-YS)/7))).outputs[0]).outputs['Value']; e=N.n('ShaderNodeRGBToBW',i0=l).outputs[0]; N.t.links.new(N.n('ShaderNodeHueSaturation',Value=N.math('ADD',.95,N.math('MULTIPLY',k,.10)),Color=N.ramp(N.n('ShaderNodeMapRange',i0=e,i1=.05,i2=.42).outputs[0],[(0,'#a9a399'),(.5,'#c3beb4'),(1,'#d6d2c9')])).outputs[0],p.inputs['Base Color'])      # 날개벽: 흡음 천
    m=mat('lb_col','#b7b0a4',.3,1); N,p=nt(m); c=N.n('ShaderNodeTexCoord').outputs['Object']; q=N.n('ShaderNodeMapping',Vector=c,Scale=(160,160,.9)).outputs[0]; k=N.noise(q,1.,5,.7); N.t.links.new(N.ramp(k,[(.2,.27),(.8,.345)]),p.inputs['Roughness']); N.t.links.new(N.mix(N.noise(c,.7,4),hexc('#b4aea3'),hexc('#c2bcb1')),p.inputs['Base Color']); p.inputs['Anisotropic'].default_value=.35
    mat('lb_steel','#cfd1d2',.18,1); mat('lb_mull','#4b5054',.36,.75); mat('lb_brn','#4a3f38',.72); mat('lb_brz','#6e5238',.28,.95); mat('lb_blk','#101113',.42); mat('lb_gasket','#0c0d0e',.6); mat('lb_can','#e9e7e2',.35,.2); mat('lb_edge','#8fc2b3',.08,emit=.03)
    mat('lb_dl','#fff0da',.5,emit=22); mat('lb_line','#ffe9cc',.5,emit=7); mat('lb_line2','#ffe6c8',.5,emit=2.6); mat('lb_warm','#ffd6a0',.5,emit=9);  mat('lb_letter','#f4efe6',.3,emit=.35)
    glass('lb_glass','#eaf5f2',.05,.0,.015); glass('lb_cw','#edf5f6',.05,.0,.01); glass('lb_door','#dfeeee',.08,.0,.03)
    pbr('lb_oak','white_oak_veneer',1.6,rough=.8,bump=.5,val=1.6,sat=.82); pbr('lb_oakX','white_oak_veneer',1.6,rough=.75,bump=.4,val=1.35,sat=.88); pbr('lb_wal','black_walnut_veneer_01',1.6,rough=.7,bump=.4,val=.62,sat=1.1); pbr('lb_carp','wool_boucle',.55,tint='#6d5f5a',bump=1.6,val=.8); pbr('lb_rug','wool_boucle',.6,tint='#b9b1a4',bump=2)
    m=pbr('lb_velv','velour_velvet',.7,sat=0,val=1.15,tint='#650f24',rough=1.1,bump=1.); p=nt(m)[1]; p.inputs['Sheen Weight'].default_value=.55; p.inputs['Sheen Roughness'].default_value=.35; p.inputs['Sheen Tint'].default_value=hexc('#d9606c')
    m=pbr('lb_velvS','velour_velvet',.34,sat=0,val=1.25,tint='#6d1026',rough=1.0,bump=1.6); N,p=nt(m); mp=next(n for n in N.t.nodes if n.type=='MAPPING'); rn=N.n('ShaderNodeObjectInfo').outputs['Random']; sh=N.n('ShaderNodeCombineXYZ',i0=N.math('MULTIPLY',rn,7.3),i1=N.math('MULTIPLY',rn,3.1),i2=N.math('MULTIPLY',rn,5.7)).outputs[0]; N.t.links.new(sh,mp.inputs['Location'])
    c=N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=N.n('ShaderNodeTexCoord').outputs['Object'],i1=sh).outputs[0]; nap=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},i0=N.noise(N.n('ShaderNodeMapping',Vector=c,Scale=(1,1,.55)).outputs[0],7.,4,.62),i1=.40,i2=.66).outputs[0]; col=p.inputs['Base Color'].links[0].from_socket; col=N.n('ShaderNodeHueSaturation',Hue=N.math('ADD',.494,N.math('MULTIPLY',rn,.012)),Saturation=N.math('SUBTRACT',1.02,N.math('MULTIPLY',nap,.18)),Value=N.math('MULTIPLY',N.math('ADD',.78,N.math('MULTIPLY',rn,.40)),N.math('ADD',.80,N.math('MULTIPLY',nap,.62))),Color=col).outputs[0]; N.t.links.new(col,p.inputs['Base Color'])      # 손이 쓸고 간 자리는 결이 누워 밝다
    p.inputs['Sheen Weight'].default_value=.8; p.inputs['Sheen Roughness'].default_value=.30; p.inputs['Sheen Tint'].default_value=hexc('#e58a90'); N.t.links.new(N.math('ADD',.35,N.math('MULTIPLY',nap,.65)),p.inputs['Sheen Weight'])
    m=pbr('lb_oakS','white_oak_veneer',.9,rough=.72,bump=.5,val=1.22,sat=.95); N,p=nt(m); mp=next(n for n in N.t.nodes if n.type=='MAPPING'); rn=N.n('ShaderNodeObjectInfo').outputs['Random']; N.t.links.new(N.n('ShaderNodeCombineXYZ',i0=N.math('MULTIPLY',rn,11.3),i1=N.math('MULTIPLY',rn,4.7),i2=N.math('MULTIPLY',rn,8.9)).outputs[0],mp.inputs['Location']); c=N.n('ShaderNodeTexCoord').outputs['Object']; z=N.n('ShaderNodeSeparateXYZ',i0=c).outputs[2]; sc_=N.noise(N.n('ShaderNodeMapping',Vector=c,Scale=(3,60,5)).outputs[0],1.,3,.7); col=p.inputs['Base Color'].links[0].from_socket; N.t.links.new(N.n('ShaderNodeHueSaturation',Hue=.5,Saturation=1.,Value=N.math('MULTIPLY',N.math('ADD',.84,N.math('MULTIPLY',rn,.30)),N.n('ShaderNodeMapRange',i0=z,i1=.25,i2=.95,i3=.80,i4=1.08).outputs[0]),Color=col).outputs[0],p.inputs['Base Color']); N.t.links.new(N.math('ADD',.30,N.math('MULTIPLY',sc_,.34)),p.inputs['Roughness']); p.inputs['Coat Weight'].default_value=.18; p.inputs['Coat Roughness'].default_value=.25
    m=mat('lb_pool','#05070a',.02,coat=1); N,p=nt(m); c=N.n('ShaderNodeTexCoord').outputs['Object']; N.t.links.new(N.n('ShaderNodeBump',Strength=.10,Distance=.004,Height=N.noise(c,2.6,2,.4)).outputs[0],p.inputs['Normal'])
    mat('lb_cream','#efe6d8',.55); mat('lb_hdark','#1b1614',.8); mat('lb_dim','#ffd9ae',.5,emit=1.3)
    m=mat('lb_hanji','#ffe7c4',.8,emit=2.1); N,p=nt(m); c=N.n('ShaderNodeTexCoord').outputs['Object']; k=N.noise(N.n('ShaderNodeMapping',Vector=c,Scale=(1,26,9)).outputs[0],1.6,6,.7); k2=N.noise(c,.6,3); N.t.links.new(N.mix(N.math('MULTIPLY',k,k2),hexc('#ffcf94'),hexc('#fff3dc')),p.inputs['Emission Color']); N.t.links.new(N.math('ADD',.22,N.math('MULTIPLY',k2,1.0)),p.inputs['Emission Strength'])
    # 책장(쪽) 유리: 보는 각도에 따라 하늘빛 → 보라 → 살구빛. 뒷면에서 든 빛을 조금 머금는다
    m=bpy.data.materials.new('lb_page'); M['lb_page']=m; m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); rn=N.n('ShaderNodeObjectInfo').outputs['Random']; lw=N.n('ShaderNodeLayerWeight',Blend=.42); ur=N.n('ShaderNodeSeparateColor',i0=N.n('ShaderNodeObjectInfo').outputs['Color']).outputs[0]; f=N.math('ADD',lw.outputs['Facing'],N.math('ADD',N.math('MULTIPLY',N.math('SUBTRACT',rn,.5),.07),N.math('MULTIPLY',N.math('SINE',N.math('MULTIPLY',ur,2*math.pi)),.17)))
    tc=N.ramp(f,[(0,'#b4ecf6'),(.35,'#86c1fa'),(.60,'#c9b2f0'),(.80,'#ffb98a'),(1,'#ffd9a0')]); rc=N.ramp(f,[(0,'#ffdca4'),(.28,'#ffb691'),(.52,'#eab4ee'),(.78,'#96d3ff'),(1,'#e2fbff')])
    a=N.n('ShaderNodeMixShader',i0=.34,i1=N.n('ShaderNodeBsdfTransparent',Color=tc).outputs[0],i2=N.n('ShaderNodeBsdfTranslucent',Color=N.mix(.6,tc,(1,1,1,1))).outputs[0]); fr=N.math('ADD',.26,N.math('MULTIPLY',lw.outputs['Fresnel'],.55)); s=N.n('ShaderNodeMixShader',i0=N.math('MINIMUM',fr,.92),i1=a.outputs[0],i2=N.n('ShaderNodeBsdfGlossy',Color=rc,Roughness=.06).outputs[0]); gl=N.n('ShaderNodeLightPath').outputs['Is Glossy Ray']; e=N.math('ADD',N.math('ADD',.015,N.math('MULTIPLY',crest(N,ur,val(N,'FLOW'),7),.42)),N.math('MULTIPLY',gl,.10)); ec=N.n('ShaderNodeHueSaturation',Saturation=1.5,Color=tc).outputs[0]; deep=N.math('GREATER_THAN',N.n('ShaderNodeLightPath').outputs['Transparent Depth'],22)
    s=N.n('ShaderNodeMixShader',i0=deep,i1=s.outputs[0],i2=N.n('ShaderNodeEmission',Color=ec,Strength=.34).outputs[0])          # 쪽이 수십 장 겹쳐 보이는 자리가 까맣게 죽지 않게
    N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeAddShader',i0=s.outputs[0],i1=N.n('ShaderNodeEmission',Color=ec,Strength=e).outputs[0]).outputs[0]); m.cycles.emission_sampling='NONE'
    mat('lb_pedge','#dfe9ea',.12,emit=.02).cycles.emission_sampling='NONE'
    for n,e0,e1 in(('lb_core',9.,26.),('lb_corer',.6,1.6)):       # 빛나는 축(마루가 한 바퀴 흐른다)과, 반사에만 보이는 약한 축
        m=mat(n,'#ffe2b8',.5,emit=e0); N,p=nt(m); u=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]).outputs[0]; N.t.links.new(N.math('ADD',e0,N.math('MULTIPLY',crest(N,u,val(N,'FLOW'),7),e1)),p.inputs['Emission Strength'])
def beams(R):
    """천창에서 비껴 떨어지는 빛줄기: 잡음 없는 얇은 빛 면을 겹쳐 만든다. 시간대마다 해 방향이 다르고, 카메라 가까이에서는 사라진다"""
    F=R.F; X_,Y_=F.col[0].to_3d(),F.col[1].to_3d()
    for k,xs,e in(('day',(14.9,18.2,21.4,24.6,27.2),.085),('dusk',(9.,15.,21.,26.),.06),('dawn',(10.,17.,24.),.07)):
        el,az=map(math.radians,SUN[k]); v=Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el))); vy,vz=v.dot(Y_),v.z; L=math.hypot(vy,vz); vy,vz=vy/L,vz/L
        for i,x in enumerate(xs):
            n=f'lb_beam_{k}{i}'; m=bpy.data.materials.new(n); M[n]=m; m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); g=N.math; c=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']); y,z=c.outputs[1],c.outputs[2]
            w=g('ADD',g('MULTIPLY',y,vz),g('MULTIPLY',z,-vy)); q=N.n('ShaderNodeCombineXYZ',i0=w,i1=x*3.7).outputs[0]; s1=N.n('ShaderNodeTexNoise',{'noise_dimensions':'2D'},Vector=q,Scale=.85,Detail=1.5).outputs[0]; s1=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},i0=s1,i1=.44,i2=.66).outputs[0]
            fz=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},i0=z,i1=-.5,i2=ZC-1.).outputs[0]; fy=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},i0=y,i1=2.5,i2=8.).outputs[0]; ft=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},i0=z,i1=ZC-.1,i2=ZC-1.6).outputs[0]; fd=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},i0=N.n('ShaderNodeCameraData').outputs['View Distance'],i1=2.5,i2=7.).outputs[0]
            f=g('MULTIPLY',g('MULTIPLY',g('MULTIPLY',s1,fz),g('MULTIPLY',fy,fd)),g('MULTIPLY',ft,e)); N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeAddShader',i0=N.n('ShaderNodeBsdfTransparent').outputs[0],i1=N.n('ShaderNodeEmission',Color=(1,1,1,1),Strength=f).outputs[0]).outputs[0]); m.cycles.emission_sampling='NONE'
            b=R.mb(); b.add([(x,2.4,.1),(x,W-.2,.1),(x,W-.2,ZC-.1),(x,2.4,ZC-.1)],[(0,1,2,3)],m); o=R.out(b,n,0); o['lg']='sun_'+k; hide(o)
def daylight(R):
    """하늘빛 보탬: 유리 바로 안쪽의 보이지 않는 면광원. 시간대별 하늘 조명 그룹에 넣어 잡음 없이 방을 밝힌다"""
    def add(p,w,h,e,col,lg,rx=0.):
        o=R.light(*p,w,h,e,col); o['lg']=lg
        if rx: o.matrix_world=R.F@Matrix.Translation(p)@Matrix.Rotation(rx,4,'X')
    for x in BAY: add((x+1.0,(YS+W)/2,ZC+.62),1.5,W-YS-.9,55,(.90,.96,1.),'env_day'); add((x+1.0,(YS+W)/2,ZC+.62),1.5,W-YS-.9,70,(1,.84,.80),'env_dusk'); add((x+1.0,(YS+W)/2,ZC+.62),1.5,W-YS-.9,120,(1,.92,.88),'env_dawn')
    for z,h in((1.5,2.7),(5.9,2.2),(9.5,2.2)):       # 왼쪽 유리벽 세 단
        for lg,e,col in(('env_day',430,(.90,.96,1.)),('env_dusk',210,(1,.80,.72)),('env_dawn',300,(1,.90,.84))): add((14.2,W-.62,z),27.,h,e*h/2.4,col,lg,-math.pi/2)
def hide(o): o.visible_shadow=o.visible_diffuse=o.visible_glossy=o.visible_transmission=False; o['beam']=1
def cone_mesh(k,L,r0,r1,e,col):
    """무대 조명 빛줄기(국소 +z 방향): 가장자리와 먼 끝으로 갈수록 옅어지는 원뿔. 시간대별 재질"""
    n=f'lb_cone_{k}'
    if n not in M:
        m=bpy.data.materials.new(n); M[n]=m; m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); g=N.math; z=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]).outputs[1]; fc=N.n('ShaderNodeLayerWeight',Blend=.5).outputs['Facing']; f=g('MULTIPLY',g('POWER',g('SUBTRACT',1,fc),2.6),g('MULTIPLY',g('POWER',g('SUBTRACT',1,z),1.25),e)); c=[a/b for a,b in zip(col,wenv(k))]; N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeAddShader',i0=N.n('ShaderNodeBsdfTransparent').outputs[0],i1=N.n('ShaderNodeEmission',Color=(*c,1),Strength=f).outputs[0]).outputs[0]); m.cycles.emission_sampling='NONE'
    b=MB(); m_=40; b.add([(r*math.cos(2*math.pi*i/m_),r*math.sin(2*math.pi*i/m_),z) for r,z in((r0,0),(r1,L)) for i in range(m_)],[(i,(i+1)%m_,(i+1)%m_+m_,i+m_) for i in range(m_)],M[n]); o=b.obj('lb_cone_'+k,0,True); u=o.data.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',[v for f in o.data.polygons for i in f.vertices for v in(0.,float(i>=m_))]); me=o.data; bpy.data.objects.remove(o); return me
# ---------- 부품 ----------
def off(P,d):
    """꺾은선을 왼쪽으로 d 만큼 옮김(모서리는 맞춰 잇는다)"""
    P=[Vector(p) for p in P]; o=[]
    for i,p in enumerate(P):
        D=[(P[j+1]-P[j]).normalized() for j in(i-1,i) if 0<=j<len(P)-1]; n=[Vector((-e.y,e.x)) for e in D]
        if len(n)==1: q=n[0]
        else: q=(n[0]+n[1]).normalized(); q=q/max(q.dot(n[0]),.3)
        o.append(p+q*d)
    return o
def strip(b,P,d0,d1,z0,z1,m):
    A,B=off(P,d0),off(P,d1)
    for i in range(len(P)-1): b.prism([tuple(A[i]),tuple(A[i+1]),tuple(B[i+1]),tuple(B[i])],z0,z1,m)
def yprism(b,pts,y0,y1,m):
    """x-z 단면을 y 로 민 덩어리"""
    a=sum(pts[i][0]*pts[(i+1)%len(pts)][1]-pts[(i+1)%len(pts)][0]*pts[i][1] for i in range(len(pts))); p=pts if a>0 else pts[::-1]; n=len(p); vs=[(x,y0,z) for x,z in p]+[(x,y1,z) for x,z in p]
    b.add(vs,[(i+n,(i+1)%n+n,(i+1)%n,i) for i in range(n)]+[tuple(range(n)),tuple(range(2*n-1,n-1,-1))],m)
def along(P,step,mar=0.):
    """꺾은선 위 점들: (x,y,각도)"""
    o=[]
    for a,b in zip(P,P[1:]):
        a,b=Vector(a),Vector(b); L=(b-a).length; n=max(1,round((L-2*mar)/step)); e=(b-a)/L
        for i in range(n+1): p=a+e*(mar+(L-2*mar)*i/n); o.append((p.x,p.y,math.atan2(e.y,e.x)))
    return o
def rail(b,g,P,z,h=1.08,d=-.05,pane=1.25,side=-1):
    """유리 난간: 판유리, 초록빛 모서리, 스테인리스 손잡이와 받침"""
    Q=off(P,d)
    for a,c in zip(Q,Q[1:]):
        L=(c-a).length; n=max(1,round(L/pane)); e=(c-a)/L; an=math.atan2(e.y,e.x); w=L/n
        for i in range(n):
            m=a+e*(w*(i+.5)); g.box((m.x,m.y,z+h/2+.03),(w-.014,.016,h),M['lb_glass'],an)
            for s in(-1,1): q=m+e*(s*(w/2-.008)); b.box((q.x,q.y,z+h/2+.03),(.003,.0165,h),M['lb_edge'],an)
            b.box((m.x,m.y,z+h+.032),(w-.014,.017,.003),M['lb_edge'],an)
        k=off([a,c],side*.075); b.rod((*k[0],z+.95),(*k[1],z+.95),.021,M['lb_steel'],14)
        for i in range(n+1):
            q=a+e*min(max(w*i,.18),L-.18); u=Vector((-e.y,e.x))*side; b.rod((q.x,q.y,z+.86),(*(q+u*.075),z+.935),.008,M['lb_steel'],8); b.cyl((*(q+u*.006),z+.86),.022,.012,M['lb_steel'],12,axis=Vector((*(u),0)))
    strip(b,P,d-.03,d+.03,z-.02,z+.05,M['lb_steel'])
def can(b,x,y,z,r=.075,m='lb_dl'):
    """매입등: 테, 안쪽 반사갓, 빛나는 판"""
    b.lathe((x,y,z),[(r*.84,-.003),(r*.92,-.011),(r+.012,-.011),(r+.022,-.002),(r+.022,.004)],M['lb_can'],24); b.cyl((x,y,z-.005),r*.86,.004,M[m or 'lb_hdark'],20)
def supe(b,T,a,c,h,m,e1=.35,e2=.35,nu=20,nv=10):
    """둥근 방석꼴(초타원체)"""
    f=lambda t,e:math.copysign(abs(t)**e,t); vs=[]; 
    for j in range(nv+1):
        v=-math.pi/2+math.pi*j/nv; cv,sv=f(math.cos(v),e1) if 0<j<nv else 1e-4,f(math.sin(v),e1)
        for i in range(nu): u=2*math.pi*i/nu; vs.append(tuple(T@Vector((a*cv*f(math.cos(u),e2),c*cv*f(math.sin(u),e2),h*sv))))
    b.add(vs,[(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i) for j in range(nv) for i in range(nu)],m)
def text(R,s,p,size,rot,m,dep=.012,font='NanumSquareRoundB',al='CENTER',lg=None):
    cu=bpy.data.curves.new('lb_txt','FONT'); cu.body=s; cu.font=bpy.data.fonts.load(f'/usr/share/fonts/truetype/nanum/{font}.ttf',check_existing=True); cu.size=size; cu.extrude=dep; cu.bevel_depth=.0015; cu.align_x=al; cu.align_y='CENTER'; cu.materials.append(M[m]); o=bpy.data.objects.new('lb_txt',cu); bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@Matrix.Translation(p)@Matrix.Rotation(rot,4,'Z')@Matrix.Rotation(math.pi/2,4,'X')
    if lg: o['lg']=lg
    return o
def screen(R,c,w,h,img,rot=0,e=2.2,uv=(0,0,1,1)):
    """벽 화면. rot=0 이면 -y 를 바라보고 왼쪽=-x"""
    k='lbs_'+img
    if k not in M: m=mat(k,'#050505',.55); N,p=nt(m); t=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeUVMap').outputs[0]); t.image=bpy.data.images.load(I.TX+img+'.jpg',check_existing=True); N.t.links.new(t.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=e
    me=bpy.data.meshes.new(k); me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)]); a,b,c_,d=uv; me.uv_layers.new(name='UVMap').data.foreach_set('uv',[a,b,c_,b,c_,d,a,d]); me.materials.append(M[k]); o=bpy.data.objects.new(k,me); bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@Matrix.Translation(c)@Matrix.Rotation(rot,4,'Z'); o['lg']='glow'; return o
def big(R,name,only,x,y,z,rot,s):
    """키 큰 나무 한 그루: 밑동을 제자리에 맞춘다"""
    import assets as A_; k=name+only
    if k not in A_.COL:
        c=A_.asset(name,only); o=[q for q in c.objects if q.type=='MESH'][0]; n=len(o.data.vertices); a=np.empty(n*3,'f4'); o.data.vertices.foreach_get('co',a); a=a.reshape(-1,3); t=a[a[:,2]<a[:,2].min()+.25]; c.instance_offset=o.matrix_world@Vector((float(np.median(t[:,0])),float(np.median(t[:,1])),float(a[:,2].min())))
    place(name,R.F,x,y,z,rot,s,only)
# ---------- 로비 ----------
P2=[(0,3.5),(5.2,3.5),(6.3,4.9),(12.4,4.9),(13.5,3.7),(19.3,3.7),(20.4,5.0),(24.4,5.0),(24.4,13.3)]
P3=[(0,2.4),(9,2.4),(10.1,3.6),(16,3.6),(17.1,2.5),(28.6,2.5)]
BAY=[1.0+2.72*i for i in range(10)]; YS=6.3       # 천창 칸 시작 x, 흰 천장이 끝나는 y
def shell_(R):
    b,g=R.mb(),R.mb(); B=lambda *a:b.b(*a[:6],M[a[6]])
    B(-.4,30.6,-.3,W+.3,-.25,.02,'lb_floor'); B(-.1,31,-.35,0,0,ZC+2.4,'lb_beigeL'); B(28.6,31,W-.14,W+.1,0,ZC+2.4,'lb_white'); B(28.55,31,-.2,W+.1,11.5,11.7,'lb_brn')
    # 왼쪽 유리벽: 멀리언, 가로대, 흰 띠보
    for x in np.arange(0,28.7,1.5): B(x-.035,x+.035,W-.12,W+.06,0,ZC+.9,'lb_mull'); B(x-.045,x+.045,W+.06,W+.075,0,ZC+.9,'lb_mull')
    for z in(.06,1.15,2.95,4.75,6.1,8.2,9.6,ZC+.85): B(0,28.6,W-.10,W+.05,z-.03,z+.03,'lb_mull')
    for x in np.arange(0,28.4,1.5):
        for z0,z1 in((.09,1.12),(1.18,2.92),(4.78,6.07),(6.13,7.1),(8.23,9.57),(9.63,ZC+.82)): g.b(x+.035,x+1.465,W-.012,W+.012,z0,z1,M['lb_cw'])
    for z0,z1 in((2.98,4.72),(7.1,8.17)): B(0,28.6,W-.55,W-.13,z0,z1,'lb_white'); B(0,28.6,W-.13,W+.05,z0,z1,'lb_mull')
    # 정면 유리: 회전문 둘, 열린 가운데 문
    for y in np.arange(0,W+.1,1.55):
        z0=0 if not(2.9<y<14.2) else 3.05; B(-.06,.12,y-.035,y+.035,z0,ZC+.9,'lb_mull')
    for z in(3.0,4.75,6.1,8.2,9.6,ZC+.85): B(-.05,.1,0,W,z-.035,z+.035,'lb_mull')
    B(-.02,.4,0,W,3.03,4.4,'lb_white'); B(-.02,.4,0,W,7.1,8.17,'lb_white')
    for y in np.arange(0,W-.1,1.55):
        for z0,z1 in((4.78,6.07),(6.13,7.1),(8.23,9.57),(9.63,ZC+.82)): g.b(-.012,.012,y+.035,min(y+1.515,W),z0,z1,M['lb_cw'])
        if y<2.8 or y>14: g.b(-.012,.012,y+.035,min(y+1.515,W),.05,2.96,M['lb_cw'])
    for y in(4.7,12.5):
        for a0 in(0,math.pi):
            n=14; A=[(.05+1.42*math.cos(a0+math.radians(-52+104*i/n)),y+1.42*math.sin(a0+math.radians(-52+104*i/n))) for i in range(n+1)]
            for p,q in zip(A,A[1:]): c=((p[0]+q[0])/2,(p[1]+q[1])/2,1.28); g.box(c,(math.dist(p,q)+.004,.014,2.4),M['lb_cw'],math.atan2(q[1]-p[1],q[0]-p[0]))
            for p in(A[0],A[-1]): b.cyl((*p,.02),.035,2.6,M['lb_steel'],14)
        b.lathe((.05,y,2.5),[(1.30,0),(1.5,0),(1.5,.5),(1.3,.5)],M['lb_steel'],56); b.cyl((.05,y,2.52),1.45,.45,M['lb_col'],56); b.lathe((.05,y,.02),[(1.30,0),(1.47,0),(1.47,.012),(1.30,.012)],M['lb_steel'],56); b.cyl((.05,y,.02),.05,2.5,M['lb_steel'],16)
        for k in range(4): a=k*math.pi/2+.55+(y>9)*.4; c,s=math.cos(a),math.sin(a); g.box((.05+.68*c,y+.68*s,1.28),(1.24,.014,2.36),M['lb_door'],a); [b.box((.05+.68*c,y+.68*s,z),(1.26,.045,.07),M['lb_steel'],a) for z in(.09,2.46)]; b.box((.05+1.31*c,y+1.31*s,1.28),(.045,.045,2.4),M['lb_steel'],a); b.rod((.05+.35*c,y+.35*s,1.05),(.05+1.15*c,y+1.15*s,1.05),.014,M['lb_steel'],8)
    for y in(7.0,10.2): B(-.08,.16,y-.06,y+.06,0,3.0,'lb_steel')
    B(-.1,.18,7.0,10.2,2.55,3.02,'lb_steel'); [g.b(.10,.114,y0,y1,.05,2.55,M['lb_door']) for y0,y1 in((7.06,7.5),(9.7,10.14))]
    for y0,y1 in((2.95,3.1),(6.3,6.94),(10.26,10.95),(14.05,14.2)): g.b(-.01,.01,y0,y1,.05,2.96,M['lb_cw'])
    # 바닥: 유도 매트, 짙은 돌 띠
    B(.5,2.0,7.2,10.0,.018,.026,'lb_blk')
    R.out(b,'lb_shell',.004); R.out(g,'lb_shellg',0)
def ceiling(R):
    b,g,e=R.mb(),R.mb(),R.mb(); B=lambda *a:b.b(*a[:6],M[a[6]]); r=R_(4)
    # 오른쪽 흰 천장: 칸마다 끝이 물러나는 톱니 모서리, 줄 홈, 매입등
    for i,x in enumerate(BAY):
        x1=x+2.72; ye=YS-(.0 if i%2 else .55); B(x,x1,0,ye,ZC,ZC+.12,'lb_white'); B(x,x1,ye-.1,ye,ZC+.1,ZC+1.5,'lb_white')
        B(x+1.18,x+1.54,.9,ye-.6,ZC-.001,ZC+.002,'lb_gasket'); B(x+1.20,x+1.22,.9,ye-.6,ZC-.012,ZC+.0,'lb_white'); B(x+1.50,x+1.52,.9,ye-.6,ZC-.012,ZC,'lb_white')
        for y in(1.2,2.9,4.6): can(b,x+.45,y,ZC-.001); can(b,x+2.25,y+.75,ZC-.001,.06)
        for y in(2.1,3.8): b.cyl((x+.45,y,ZC-.03),.03,.03,M['lb_steel'],12); b.lathe((x+2.25,y-.35,ZC),[(.0,-.012),(.10,-.012),(.11,0)],M['lb_can'],20)
    B(-.05,1.0,0,YS,ZC,ZC+.12,'lb_white'); B(-.05,1.0,YS-.1,W,ZC,ZC+.12,'lb_brn'); B(28.2,28.6,0,W,ZC,ZC+.12,'lb_brn')
    # 천창: 짙은 갈색 보 사이로 기울어진 유리, 그 아래 흰 날개벽(톱니 윗선)
    z0,z1=ZC+.75,ZC+2.05
    for i,x in enumerate(BAY):
        a,c=x+.12,x+1.86        # 유리 구간
        B(c,x+2.72+.12,YS-.1,W-.2,ZC+.0,ZC+.10,'lb_brn'); B(c,c+.07,YS-.1,W-.2,ZC,z1,'lb_brn'); B(x+2.72+.05,x+2.72+.12,YS-.1,W-.2,ZC,z0+.04,'lb_brn')
        yprism(b,[(c,z1),(x+2.84,z0),(x+2.84,z0+.12),(c,z1+.12)],YS-.4,W+.1,M['lb_brn'])
        for y in np.linspace(YS,W-.35,8): L=math.hypot(c-a,z1-z0); b.box(((a+c)/2,y,(z0+z1)/2),(L,.07,.15),M['lb_mull'],0,(-math.atan2(z1-z0,c-a),'Y'))
        g.box(((a+c)/2,(YS+W)/2-.15,(z0+z1)/2+.05),(math.hypot(c-a,z1-z0),W-YS-.4,.02),M['lb_cw'],0,(-math.atan2(z1-z0,c-a),'Y'))
        for y in(YS+.05,W-.25): yprism(b,[(a-.1,ZC),(c,ZC),(c,z1),(a-.1,z0)],y-.05,y+.05,M['lb_brn'])
        # 날개벽: 흡음 천을 씌운 판 일곱 장, 판 사이 그늘 홈, 아래 모서리 금속 마감과 간접등
        xb=x+2.04; d=.16; n=7; ya,yb=YS+.1,W-.9; ys=np.linspace(ya,yb,n+1); za,zb=ZC-1.34,ZC+.02; B(xb+.035,xb+d-.035,ya+.02,yb-.02,za+.03,zb,'lb_gasket')
        for j in range(n): B(xb,xb+d,ys[j]+.005,ys[j+1]-.005,za+.048,zb,'lb_baf')
        B(xb-.003,xb+.028,ya,yb,za,za+.040,'lb_can'); B(xb+d-.028,xb+d+.003,ya,yb,za,za+.040,'lb_can'); B(xb+.028,xb+d-.028,ya,yb,za+.018,za+.040,'lb_can'); e.b(xb+.045,xb+d-.045,ya+.03,yb-.03,za+.010,za+.0175,M['lb_line2'])
        for j in range(4): can(b,x+2.42,YS+1.3+j*2.55,ZC-.001,.085)
    B(0,28.6,W-.35,W+.05,ZC,ZC+1.0,'lb_brn')
    R.out(b,'lb_ceil',.004); R.out(g,'lb_ceilg',0); R.out(e,'lb_ceile',0,glow=True)
    for i,x in enumerate(BAY): R.light(x+1.36,2.9,ZC-.05,1.6,3.6,80,(1,.92,.82)); R.light(x+2.42,YS+5.2,ZC-.05,.3,8.,60,(1,.9,.78))
def columns(R):
    b=R.mb()
    for x,y,z1 in((16.1,4.35,ZC),(22.9,5.7,ZC),(3.7,W-1.15,ZC),(11.2,W-1.15,ZC),(18.7,W-.95,ZC),(1.15,3.0,ZC),(1.15,14.6,ZC)):
        r=.44 if y<7 else .38; z=.02
        while z<z1-.05:
            h=min(2.6,z1-z); b.cyl((x,y,z+.006),r,h-.012,M['lb_col'],64); b.cyl((x,y,z-.006),r-.008,.014,M['lb_gasket'],48); z+=h
        b.cyl((x,y,.02),r+.02,.07,M['lb_steel'],64)
        for a in(.7,.7+math.pi): b.box((x+(r-.002)*math.cos(a),y+(r-.002)*math.sin(a),z1/2),(.006,.007,z1-.1),M['lb_gasket'],a)
    o=R.out(b,'lb_cols',0,True)
def balconies(R):
    b,g,e=R.mb(),R.mb(),R.mb(); c=R.mb()
    for P,z,cl in((P2,Z2,[(24.4,W),(29.6,W),(29.6,0),(0,0)]),(P3,Z3,[(28.6,0),(0,0)])):
        poly=[*off(P,-.05),*cl]; b.prism([tuple(p) for p in poly],z-.42,z,M['lb_white'],M['lb_floor']); S=off(P,-.02); strip(b,P,-.16,0,z-1.02,z+.14,M['lb_beigeF']); strip(b,P,-.18,.012,z+.14,z+.165,M['lb_steel']); strip(b,P,-.14,-.02,z-1.05,z-1.02,M['lb_gasket']); rail(c,g,P,z+.16,1.0,-.08,side=-1)
        # 흰 처마(난간 아래 안쪽)와 매입등, 발코니 안쪽 간접등
        q=[*off(P,-.05),*cl]; b.prism([tuple(p) for p in q],z-.98,z-.90,M['lb_white'])
        for x,y,a in along(off(P,-1.15),1.9,.5):
            if 0<x<28.3: can(b,x,y,z-.981,.07)
        for x,y,a in along(off(P,-2.3),2.4,.5):
            if 0<x<28.3 and y>.2: can(b,x,y,z-.981,.055)
        strip(e,off(P,-.42),-.03,.03,z-.985,z-.975,M['lb_line'])
    # 발코니 아래를 채우는 빛
    for x0,x1,y,z in((.3,5.2,1.8,Z2),(6.3,12.4,2.6,Z2),(13.5,19.3,1.9,Z2),(20.4,24.3,2.6,Z2),(.5,9,1.2,Z3),(10,16,1.8,Z3),(17.1,27,1.3,Z3)): R.light((x0+x1)/2,y,z-1.0,x1-x0,1.4,120,(1,.88,.74)); R.glow((x0+x1)/2,y,z-1.02,x1-x0,1.0,60,(1,.84,.66))
    R.light(26.2,8.8,Z2-1.0,2.2,8,90,(1,.88,.74)); R.glow(26,8.8,Z2-1.02,1.6,8,70,(1,.84,.66))
    for x0,x1,y in((1,9,1.2),(10,16,1.6),(17.5,27,1.3)): R.light((x0+x1)/2,y,ZC-.08,x1-x0,1.2,95,(1,.88,.74)); R.glow((x0+x1)/2,y,ZC-.1,x1-x0,.8,45,(1,.84,.66))
    R.out(b,'lb_balc',.005); R.out(g,'lb_balcg',0); R.out(c,'lb_rail',0,True); R.out(e,'lb_balce',0,glow=True)
def backwall(R):
    """오른쪽 벽(y=0): 층마다 엘리베이터, 어두운 안쪽 복도, 안내 화면"""
    b,g,e=R.mb(),R.mb(),R.mb(); B=lambda *a:b.b(*a[:6],M[a[6]])
    for z in(.02,Z2,Z3):
        zz=z+2.3
        for i in range(4):                       # 승강기 문
            x=17.7+i*1.55; 
            if z==Z3: x-=.0
            B(x-.62,x+.62,0,.07,z,z+2.42,'lb_brz'); B(x-.5,x-.004,.05,.085,z+.02,z+2.28,'lb_steel'); B(x+.004,x+.5,.05,.085,z+.02,z+2.28,'lb_steel'); B(x-.13,x+.13,.07,.09,z+2.5,z+2.58,'lb_blk'); e.b(x-.05,x+.05,.09,.094,z+2.52,z+2.56,M['lb_warm'])
        B(16.75,16.87,0,.06,z+1.0,z+1.2,'lb_steel')
        x0,x1=(1.2,3.6) if z<Z3 else (3.2,6.0)    # 안쪽 복도
        B(x0-.08,x1+.08,0,.12,z,z+2.55,'lb_brz'); B(x0,x1,.11,.125,z,z+2.45,'lb_hdark'); g.b(x0,x1,.13,.142,z+.02,z+2.45,M['lb_door']); [B(x-.02,x+.02,.12,.17,z,z+2.45,'lb_brz') for x in np.linspace(x0,x1,3)]; [b.rod((x,.22,z+.7),(x,.22,z+1.7),.014,M['lb_steel'],10) for x in((x0+x1)/2-.09,(x0+x1)/2+.09)]
        if z: B(6.6,15.9,0,.05,z+.02,z+.12,'lb_empe')
    for z,xs in((Z2,(8.0,10.6,13.2)),(Z3,(9.2,12.2))):
        for i,x in enumerate(xs): B(x-1.0,x+1.0,0,.07,z+1.0,z+2.2,'lb_blk'); screen(R,(x,.074,z+1.6),1.92,1.12,'lobby_media',math.pi,1.1,(.1+.25*i,.15,.1+.25*i+.21,.85))
    R.out(b,'lb_core1',.004); R.out(g,'lb_coreg',0); R.out(e,'lb_coree',0,glow=True)
def lattice(b,x,y0,y1,z0,z1):
    """세살 창호: 촘촘한 세로 살과 위·가운데·아래에 모인 가로 살, 네 짝"""
    n=4; w=(y1-y0)/n; m=M['lb_wal']
    for k in range(n):
        a,c=y0+k*w,y0+(k+1)*w; [b.b(x-.02,x+.035,u,v,z0,z1,m) for u,v in((a,a+.05),(c-.05,c))]; [b.b(x-.02,x+.035,a+.05,c-.05,u,v,m) for u,v in((z0,z0+.06),(z1-.06,z1))]
        for y in np.linspace(a+.05,c-.05,16)[1:-1]: b.b(x,x+.03,y-.007,y+.007,z0+.06,z1-.06,m)
        for zc,q in((z0+.24,4),((z0+z1)/2,5),(z1-.24,4)): [b.b(x-.002,x+.026,a+.05,c-.05,zc+(i-(q-1)/2)*.075-.007,zc+(i-(q-1)/2)*.075+.007,m) for i in range(q)]
def drum(R):
    """대강당 바깥 껍질: 로비로 배가 나온 참나무 살의 곡면. 2층 한가운데 구릿빛 문틀"""
    b,e,g=R.mb(),R.mb(),R.mb(); cx,cy,rr=46.,8.5,18.35
    X_=lambda y,d=0.:cx-math.sqrt((rr+d)**2-(y-cy)**2); n=112
    for k in range(48):
        y0,y1=k*W/48,(k+1)*W/48; ym=(y0+y1)/2
        if 6.7<ym<10.3: S=[(0,Z2),(7.35,11.6)]
        else: S=[(0,11.6)]
        for z0,z1 in S: b.prism([(X_(y0,-.25),y0),(X_(y1,-.25),y1),(X_(y1,-.05),y1),(X_(y0,-.05),y0)],z0,z1,M['lb_hdark'])
    for k in range(n):
        y=(k+.5)*W/n; a=math.asin((y-cy)/rr); d=.13+.09*math.sin(y*1.15+.6)*1.
        S=[(0,Z2-.45),(7.55,11.55)] if 6.6<y<10.4 else [(0,Z2-.45),(Z2+.02,11.55)]
        for z0,z1 in S:
            x=X_(y)-d/2+.05; b.box((x,y,(z0+z1)/2),(d+.12,.062,z1-z0),M['lb_oak'],-a)
    # 문틀: 앞으로 나온 청동 상자, 안쪽은 참나무와 빛선
    x0,x1=26.75,30.7
    for y0,y1 in((6.55,6.75),(10.25,10.45)): b.b(x0,x1,y0,y1,Z2,7.55,M['lb_brz'])
    b.b(x0,x1,6.55,10.45,7.35,7.55,M['lb_brz']); b.b(x0,x0+.5,6.55,10.45,7.55,8.32,M['lb_brz']); b.b(x0+.25,x1,6.75,6.80,Z2,7.35,M['lb_oakX']); b.b(x0+.25,x1,10.20,10.25,Z2,7.35,M['lb_oakX']); b.b(x0+.25,x1,6.75,10.25,7.28,7.35,M['lb_hdark'])
    for x in(27.5,28.6,29.7): e.b(x-.03,x+.03,6.82,10.18,7.268,7.279,M['lb_warm']); [e.b(x-.03,x+.03,y-.006,y+.006,Z2+.02,7.27,M['lb_warm']) for y in(6.806,10.194)]
    R.glow(28.6,8.5,7.2,2.6,2.8,60,(1,.82,.62)); b.b(26.75,31.,6.75,10.25,Z2-.02,Z2+.006,M['lb_carp'])
    for s,y in((1,6.95),(-1,10.05)):              # 안쪽으로 열어 둔 문 두 짝
        b.b(29.3,30.65,y-.035,y+.035,Z2+.02,7.2,M['lb_wal']); yy=y+s*.075; b.rod((29.5,yy,Z2+.75),(29.5,yy,Z2+2.0),.018,M['lb_brz'],12); [b.rod((29.5,y,z),(29.5,yy,z),.012,M['lb_brz'],8) for z in(Z2+.85,Z2+1.9)]
    text(R,'대강당',(26.735,8.5,7.93),.52,-math.pi/2,'lb_letter',.025)
    for y in np.arange(1.2,W,1.75):               # 살 사이로 벽을 훑는 빛
        if not 6.2<y<10.8: R.spot((X_(y)-1.05,y,Z2+.12),(X_(y)+.1,y,10.4),260,46,(1,.80,.58)); b.cyl((X_(y)-1.05,y,Z2),.07,.03,M['lb_steel'],16)
    for y in(5.6,7.4,9.6,11.4): R.spot((X_(y)-1.3,y,ZC-.1),(X_(y)+.1,y,7.8),150,44,(1,.80,.58))
    # 2층 아래: 석재 벽과 긴 영상벽
    b.b(25.75,26.0,4.4,13.0,0,Z2-.9,M['lb_empe']); b.b(25.70,25.76,4.95,12.45,.42,3.0,M['lb_oakX']); e.b(25.690,25.698,5.05,12.35,.52,2.9,M['lb_hanji']); lattice(b,25.64,5.05,12.35,.52,2.9)
    q=R.glow(25.5,8.7,1.7,2.0,7.0,42,(1,.84,.62)); q.matrix_world=R.F@Matrix.Translation((25.6,8.7,1.7))@Matrix.Rotation(math.pi/2,4,'Y')
    R.out(b,'lb_drum',.004); R.out(e,'lb_drume',0,glow=True)
def stairs(R):
    """2층으로 오르는 큰 계단: 짙은 대리석 옆판과 유리 난간, 디딤판 아래 빛선"""
    b,g,e,c=R.mb(),R.mb(),R.mb(),R.mb(); y0,y1=13.55,15.85; x=15.1; z=.02; n=26; h=(Z2-.02)/n; T=[]
    for i in range(n):
        d=.30+(1.45 if i==12 else 0); z+=h; b.b(x-.02,x+d,y0+.12,y1-.12,z-.04,z,M['lb_step']); b.b(x,x+.02,y0+.12,y1-.12,z-h,z-.04,M['lb_white']); e.b(x+.002,x+.012,y0+.2,y1-.2,z-.052,z-.041,M['lb_line']); T.append((x,z)); x+=d
    A=T[0][0]; m0,m1=T[12],(T[12][0]+1.75,T[12][1]); E=(x,Z2)
    for y,s in((y0,1),(y1,-1)):
        ya,yb=y-.12 if s>0 else y,y if s>0 else y+.12; yb=ya+.12+.12*(1); ya=yb-.24
        yprism(b,[(A-.35,0),(E[0]+.3,0),(E[0]+.3,Z2+.12),(m1[0],m1[1]+.22),(m0[0]-.05,m0[1]+.22),(A-.05,.30),(A-.35,.30)] if s>0 else [(A-.05,0),(E[0]+.3,0),(E[0]+.3,Z2+.12),(m1[0],m1[1]+.22),(m0[0]-.05,m0[1]+.22),(A-.05,.30)],ya,yb,M['lb_empe'])
        K=[(A-.05,.30),(m0[0]-.05,m0[1]+.22),(m1[0],m1[1]+.22),(E[0]+.02,Z2+.12)]; ym=(ya+yb)/2
        for (xa,za),(xb,zb) in zip(K,K[1:]):
            L=xb-xa; k=max(1,round(L/1.15))
            for i in range(k):
                u0,u1=xa+L*i/k+.007,xa+L*(i+1)/k-.007; f=lambda u:za+(zb-za)*(u-xa)/L
                yprism(g,[(u0,f(u0)-.05),(u1,f(u1)-.05),(u1,f(u1)+.9),(u0,f(u0)+.9)],ym-.008,ym+.008,M['lb_glass'])
                yprism(b,[(u0,f(u0)+.898),(u1,f(u1)+.898),(u1,f(u1)+.902),(u0,f(u0)+.902)],ym-.0085,ym+.0085,M['lb_edge'])
                for u in(u0,u1): yprism(b,[(u-.002,f(u)),(u+.002,f(u)),(u+.002,f(u)+.9),(u-.002,f(u)+.9)],ym-.0085,ym+.0085,M['lb_edge'])
                c.rod((u0+.1,ym,f(u0+.1)+.72),(u0+.1,ym+s*.075,f(u0+.1)+.80),.008,M['lb_steel'],8)
            yprism(b,[(xa,za),(xb,zb),(xb,zb+.03),(xa,za+.03)],ym-.13,ym+.13,M['lb_steel']); c.rod((xa,ym+s*.075,za+.82),(xb,ym+s*.075,zb+.82),.021,M['lb_steel'],14); c.sph((xa,ym+s*.075,za+.82),.021,M['lb_steel'],8)
    rail(c,g,[(24.42,15.95),(24.42,W-.2)],Z2+.02,1.05,0)
    b.b(17.5,28,16.35,16.6,0,2.95,M['lb_empe'])
    R.glow(18.8,14.7,.25,6,1.6,14,(1,.85,.66),up=True); R.out(b,'lb_stair',.004); R.out(g,'lb_stairg',0); R.out(e,'lb_staire',0,glow=True); R.out(c,'lb_stairr',0,True)
def tube(C,m_,r,sd,mat_):
    """닫힌 관. UV 의 u 가 고리를 따라 0..1"""
    P=[C(2*math.pi*i/m_) for i in range(m_)]; V=[]; ax=(P[0]-RC).normalized()
    for i in range(m_): T=(P[(i+1)%m_]-P[i-1]).normalized(); y=(P[i]-RC).normalized(); y=(y-T*y.dot(T)).normalized(); z=T.cross(y); V+=[tuple(P[i]+(y*math.cos(2*math.pi*j/sd)+z*math.sin(2*math.pi*j/sd))*r) for j in range(sd)]
    F=[(i*sd+j,i*sd+(j+1)%sd,(i+1)%m_*sd+(j+1)%sd,(i+1)%m_*sd+j) for i in range(m_) for j in range(sd)]; me=bpy.data.meshes.new('lb_tube'); me.from_pydata(V,[],F); me.materials.append(mat_); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.uv_layers.new(name='UVMap').data.foreach_set('uv',[q for i in range(m_) for j in range(sd) for q in(i/m_,0,i/m_,0,(i+1)/m_,0,(i+1)/m_,0)]); o=bpy.data.objects.new('lb_tube',me); bpy.context.scene.collection.objects.link(o); return o
def ring(R):
    """매달린 조형물 '펼친 쪽의 고리': 유리 쪽 다섯 줄이 빛나는 축을 나선으로 감는다. 12초에 한 쪽씩 넘어가고, 빛의 마루가 고리를 한 바퀴 돈다"""
    n=120; w=.30; T_=ACT[0]
    def blade(b,a,L):
        """축에서 바깥으로 뻗은 휜 유리 쪽 한 장. 이웃한 쪽과 비늘처럼 조금씩 겹친다"""
        ts=[0,.14,.30,.48,.66,.82,.91,.965,1.]; nw=4; nr=len(ts)-1; V=[]
        for t in ts:
            r=.12+L*t; q0=min(max((t-.82)/.18,0),1); tw=.10+.30*t; hw=w/2*(.50+.50*I.smooth(min(t/.42,1)))*max((1-q0**2.8)**(1/2.8),.42)
            for j in range(nw+1): q=(j/nw*2-1)*hw; bow=.020*math.cos(q/hw*1.4)+.13*t*t; X0,Y0=q*math.cos(tw),q*math.sin(tw)+bow; c,s=math.cos(a),math.sin(a); V.append((X0,c*r-s*Y0,s*r+c*Y0))
        F=[(i*(nw+1)+j,i*(nw+1)+j+1,(i+1)*(nw+1)+j+1,(i+1)*(nw+1)+j) for i in range(nr) for j in range(nw)]; b.add(V,F,M['lb_page'])
        E=[i*(nw+1) for i in range(nr+1)]+[nr*(nw+1)+j for j in range(1,nw+1)]+[i*(nw+1)+nw for i in range(nr-1,-1,-1)]                     # 갈아 낸 모서리
        for p,q in zip(E,E[1:]):
            A,B_=Vector(V[p]),Vector(V[q]); u=(B_-A).normalized(); k=u.cross(Vector((0,-math.sin(a),math.cos(a)))).normalized()*.0021; b.add([tuple(A-k),tuple(B_-k),tuple(B_+k),tuple(A+k)],[(0,1,2,3)],M['lb_pedge'])
    ms=[]
    for v in range(3):
        b=MB(); b.cyl((-.011,0,0),.040,.022,M['lb_brz'],20,axis=Vector((1,0,0)))
        for k in range(5): a=k*math.pi*.4; blade(b,a,.84*(1.,.965,.985)[v]); b.rod((0,.036*math.cos(a),.036*math.sin(a)),(0,.15*math.cos(a),.15*math.sin(a)),.006,M['lb_brz'],6)
        o=b.obj(f'lb_blade{v}',0,True); ms.append(o.data); bpy.data.objects.remove(o)
    tilt=Matrix.Rotation(-.20,4,'Z')@Matrix.Rotation(.16,4,'Y')          # 고리 면이 문을 향하되 살짝 젖혀진다
    C=lambda t:RC+(tilt@Vector((.55*math.sin(2*t+.6),RA*math.cos(t),RB*math.sin(t))))
    s=np.linspace(0,2*math.pi,2000); P=np.array([C(t) for t in s]); d=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); L=d[-1]
    for i in range(n):
        t=float(np.interp(L*i/n,d,s)); u=t/(2*math.pi); p=C(t); T=(C(t+.004)-C(t-.004)).normalized(); o_=(p-RC).normalized(); y=(o_-T*o_.dot(T)).normalized(); z=T.cross(y); m=Matrix(((T.x,y.x,z.x,p.x),(T.y,y.y,z.y,p.y),(T.z,y.z,z.z,p.z),(0,0,0,1)))
        k=1.0+.15*math.sin(t+2.4); o=bpy.data.objects.new('lb_ring',ms[i%3]); bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@m@Matrix.Scale(k,4)@Matrix.Rotation(2*t,4,'X'); o.color=(u,0,0,1); o['lg']='glow'
        I.anim(o,'fn',lambda q,u=u:Matrix.Rotation(2*math.pi/5*I.lt(q,T_)/T_+.24*math.sin(2*math.pi*(u-I.lt(q,T_)/T_)),4,'X'))
    # 빛나는 축과 매단 줄. 유리와 바닥에는 약한 축만 되비친다
    a=tube(C,240,.021,12,M['lb_core']); a.visible_glossy=False; c=tube(C,120,.021,8,M['lb_corer']); c.visible_camera=c.visible_diffuse=c.visible_transmission=c.visible_shadow=False
    for o in(a,c): o.matrix_world=R.F; o['lg']='glow'
    F_=[M[k].node_tree.nodes['FLOW'].outputs[0] for k in('lb_page','lb_core','lb_corer')]
    def tick(x):
        for q in F_: q.default_value=(x/T_+.62)%1.
    clock(R,'lb_clock0',T_,tick); b=R.mb()
    for i in range(14):
        t=math.radians(14+152*i/13); p=C(t); q=Vector((p.x+.0,p.y,ZC+.35)); b.rod(p,q,.0045,M['lb_steel'],6); b.cyl((p.x,p.y,p.z-.05),.02,.1,M['lb_brz'],10)
    for i in range(12):                           # 쪽 사이에 숨은 등: 밤에는 두 배로 켜져 유리 색이 짙게 밴다
        p=C(2*math.pi*(i+.5)/12)
        for e,f in((24,None),(46,1)):
            l=bpy.data.lights.new('lb_pt','POINT'); l.energy=e; l.shadow_soft_size=.10; l.color=(1,.88,.72); o=bpy.data.objects.new('lb_pt',l); bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@Matrix.Translation(p); o['lg']='glow'; o.visible_camera=False; o.visible_glossy=False
            if f: nite(o,(1,.93,.84))
    R.out(b,'lb_wires',0,True)
    # 아래 물거울: 고리가 되비친다
    b=R.mb(); e=R.mb(); c=(RC.x+.5,RC.y,0); r=2.62; b.cyl((*c[:2],.02),r,.17,M['lb_pool'],96); b.lathe((*c[:2],.0),[(r-.01,.10),(r-.01,.36),(r+.42,.36),(r+.42,.31),(r+.36,.30),(r+.36,.02)],M['lb_empeR'],96); e.lathe((*c[:2],.0),[(r+.375,.292),(r+.40,.292),(r+.40,.300),(r+.375,.300)],M['lb_line'],96); R.out(b,'lb_pool',.0,True); R.out(e,'lb_poole',0,glow=True)
    b=R.mb()
    for q,w_ in((r+.68,.07),(r+.86,.025)): b.lathe((*c[:2],.0205),[(q,0),(q,.0012),(q+w_,.0012),(q+w_,0)],M['lb_brz'],128)
    R.out(b,'lb_inlay',0)
def paving(R):
    """바닥 무늬: 문에서 고리로 이끄는 베이지 돌길, 물거울을 두른 짙은 돌 띠, 천창 칸에 맞춘 가는 가로 띠"""
    b=R.mb(); cx,cy=RC.x+.5,RC.y; ra,rb=3.55,3.97; B=lambda *a:b.b(*a[:6],M[a[6]]); y0,y1=7.45,10.55; fx=lambda y,r:cx-math.sqrt(r*r-(y-cy)**2)
    for x in BAY[1:]: B(x-.055,x+.055,5.25,W-.14,.012,.0208,'lb_empeF')
    def band(ya,yb,m,z,r=rb,x0=2.05): ys=np.linspace(ya,yb,13); b.prism([(x0,yb),(x0,ya),*[(fx(y,r),y) for y in ys]],.012,z,M[m])
    band(y0-.30,y1+.30,'lb_empeF',.0212); band(y0,y1,'lb_path',.0217); [band(y-.012,y+.012,'lb_brz',.0222) for y in(y0,y1,y0-.30,y1+.30)]
    b.lathe((cx,cy,0),[(ra,.012),(ra,.0226),(rb,.0226),(rb,.012)][::-1],M['lb_empeF'],160)
    for q,w_ in((ra-.012,.02),(rb,.02)): b.lathe((cx,cy,0),[(q,.012),(q,.0231),(q+w_,.0231),(q+w_,.012)][::-1],M['lb_brz'],160)
    R.out(b,'lb_pave',0)
def relief(R):
    """발코니 아래 오른쪽 벽: 겹겹의 산줄기 부조(뒤는 베이지 돌, 앞은 구릿빛)와 긴 의자"""
    b,e=R.mb(),R.mb(); x0,x1=4.0,9.6; za,zb=.42,3.02; B=lambda *a:b.b(*a[:6],M[a[6]]); B(x0-.10,x1+.10,0,.05,za-.12,zb+.10,'lb_empe'); e.b(x0,x1,.055,.075,za-.105,za-.09,M['lb_line']); n=90
    mat('lb_brz2','#8d6a43',.34,.9); mat('lb_brz3','#b18a5c',.3,.85)
    for k,m in enumerate(('lb_beigeF','lb_beigeL','lb_brz3','lb_brz2','lb_brz')):
        h=lambda x:za+(zb-za)*(.86-.155*k)+.20*math.sin(x*(.75+.12*k)+k*1.9)+.10*math.sin(x*(1.9+.3*k)+k*4.1)+.035*math.sin(x*5.3+k)
        P=[(x0+(x1-x0)*i/n,h(x0+(x1-x0)*i/n)) for i in range(n+1)]; yprism(b,[(x0,za),(x1,za),*P[::-1]],.05+.045*k,.05+.045*(k+1)-.012,M[m])
    B(4.7,8.9,.75,1.22,.40,.46,'lb_oakX'); [B(x-.20,x+.20,.80,1.17,.02,.40,'lb_empe') for x in(5.3,8.3)]; e.b(4.75,8.85,.78,.80,.392,.399,M['lb_line'])
    for x in(4.9,6.8,8.7): R.spot((x,1.5,Z2-1.0),(x,.1,1.3),90,64,(1,.86,.68)); can(b,x,1.5,Z2-.981,.06)
    R.out(b,'lb_relief',.003); R.out(e,'lb_reliefe',0,glow=True)
def accents(R):
    """밤 보탬: 유리벽 쪽 기둥과 나무를 바닥에서 비추는 등"""
    b=R.mb()
    for x,y,tx,ty,tz,e,an in((3.7,15.25,3.7,15.85,8.,420,44),(11.2,15.25,11.2,15.85,8.,420,44),(18.7,15.45,18.7,16.05,8.,420,44),(3.6,14.3,2.7,15.0,4.,120,80),(12.9,13.7,12.2,14.6,4.,120,80),(22.5,10.4,23.2,10.9,3.,60,80)): nite(R.spot((x,y,.06),(tx,ty,tz),e,an)); b.lathe((x,y,.02),[(.001,.004),(.07,.004),(.085,.012),(.095,.004),(.095,0)][::-1],M['lb_steel'],24)
    R.out(b,'lb_acc',0,True)
def furnish(R):
    b,g,e,c=R.mb(),R.mb(),R.mb(),R.mb(); B=lambda *a:b.b(*a[:6],M[a[6]])
    # 안내대: 짙은 대리석 벽과 긴 책상, 참나무 상판
    o=-4.5; B(10.6+o,16.4+o,4.95,5.2,0,2.75,'lb_empe'); B(10.55+o,16.45+o,4.93,5.22,2.75,2.79,'lb_steel'); e.b(10.7+o,16.3+o,5.202,5.212,.03,.05,M['lb_line']); text(R,'세종국책연구단지',(13.5+o,5.205,1.95),.46,math.pi,'lb_letter',.022); [R.spot((13.5+o+q,6.3,3.12),(13.5+o+q*.95,5.2,1.7),46,62,(1,.92,.80)) for q in(-2.1,-.7,.7,2.1)]
    B(10.9+o,15.9+o,6.6,6.72,.10,1.12,'lb_empe'); B(10.9+o,11.1+o,5.9,6.7,.10,1.12,'lb_empe'); B(15.7+o,15.9+o,5.9,6.7,.10,1.12,'lb_empe'); B(10.98+o,15.82+o,6.0,6.66,.02,.10,'lb_blk'); B(11.1+o,15.7+o,6.02,6.62,.70,.74,'lb_wal'); B(10.8+o,16.0+o,6.52,6.92,1.12,1.17,'lb_oakX'); e.b(11+o,15.8+o,6.725,6.735,1.10,1.115,M['lb_line'])
    for x in(12.1+o,14.6+o): B(x-.02,x+.02,6.35,6.39,.74,1.02,'lb_steel'); B(x-.31,x+.31,6.36,6.385,.92,1.28,'lb_blk'); B(x-.13,x+.13,6.28,6.46,.74,.752,'lb_steel'); B(x-.22,x+.22,6.08,6.21,.74,.755,'r_wht'); ochair(R,x,5.65,0)
    place('ceramic_vase_02',R.F,15.3+o,6.7,1.17,0,1.0); R.glow(13.5+o,6.0,3.1,5,.8,60,(1,.86,.68))
    # 안내 표지: 처마에 매단 푸른 띠와 비상구 등
    mat('lb_blue','#12467f',.35); mat('lb_exit','#0c8f4a',.4,emit=1.1); mat('lb_txt','#ffffff',.4,emit=.9)
    for x,y,z,w,s in((19.6,3.95,2.86,2.6,'엘리베이터'),):
        B(x-w/2,x+w/2,y-.04,y+.04,z-.13,z+.13,'lb_blue'); [b.rod((x+q,y,z+.12),(x+q,y,(Z2-.98) if z<Z2 else Z3-.98),.006,M['lb_steel'],6) for q in(-w*.4,w*.4)]; text(R,s,(x,y+.043,z),.17,math.pi,'lb_txt',.002)
    for x,y,z in((2.4,.14,2.78),(2.4,.14,Z2+2.78),(4.6,.14,Z3+2.72)): B(x-.2,x+.2,y,y+.05,z-.1,z+.1,'lb_exit'); text(R,'비상구',(x,y+.053,z),.12,math.pi,'lb_txt',.001)
    place('korean_fire_extinguisher_01',R.F,16.6,.35,.02,math.pi/2)
    # 출입 게이트
    for i in range(6):
        y=.0; x=17.0+i*1.02; 
        for k in(0,): B(x-.09,x+.09,3.0,4.5,.02,1.0,'lb_steel'); B(x-.10,x+.10,2.98,4.52,1.0,1.03,'lb_blk'); e.b(x-.05,x+.05,4.40,4.46,1.031,1.034,M['glowc'] if i%2 else M['lb_warm'])
        if i<5: g.b(x+.10,x+.49,3.74,3.756,.25,1.45,M['lb_glass']); g.b(x+.53,x+.92,3.74,3.756,.25,1.45,M['lb_glass']); [B(u-.004,u+.004,3.738,3.758,.25,1.45,'lb_edge') for u in(x+.49,x+.53)]
    # 창가 쉼터
    b.b(4.6,10.6,12.4,15.7,.02,.036,M['lb_rug'])
    for x,y,rt in((6.1,15.1,math.pi),(9.2,15.1,math.pi)): place('sofa_02',R.F,x,y,.036,rt,1.08)
    for x,y,rt in((5.3,12.95,.25),(6.7,12.85,-.2),(8.7,12.9,.2),(10.1,12.95,-.25)): place('modern_arm_chair_01',R.F,x,y,.036,rt+math.pi*0)
    for x in(6.1,9.3): place('modern_coffee_table_02',R.F,x,14.05,.036,.2); place('decorative_book_set_01',R.F,x+.15,14.1,.405,.6,.65); place('ceramic_vase_01',R.F,x-.25,13.95,.405,0,.7)
    # 키 큰 나무 세 그루와 낮은 식물
    for x,y,s,ro,k in((2.7,15.0,.98,.6,'tree_small_02'),(12.2,14.6,.98,2.4,'tree_small_02'),(23.2,10.9,.62,1.2,'tree_small_02')):
        r=.62 if s>.7 else .45; b.lathe((x,y,.02),[(.01,0),(r*.86,0),(r*.9,.02),(r,.58),(r-.03,.60),(r-.06,.52),(.01,.5)],M['r_wht'],56); b.cyl((x,y,.50),r-.06,.03,M['trunk'],40); big(R,k,k+'_LOD1',x,y,.50,ro,s)
        for i in range(5): a=i*1.257+x; one('fern_02' if i%2 else 'calathea_orbifolia_01',R.F,x+r*.55*math.cos(a),y+r*.55*math.sin(a),.52,a,.75,i)
    for x,y,i in((13.6,5.5,1),(24.0,12.6,3)): plant(R,x,y,'pachira_aquatica_01',1.05,i*1.4)
    R.out(b,'lb_furn',.006); R.out(g,'lb_furng',0); R.out(e,'lb_furne',0,glow=True)
# ---------- 대강당 ----------
HC=(62.,8.5); ROWS=15; RX0=34.0; PIT=.98; DZ=.21; TH=.205
rowz=lambda i:Z2-.02-DZ*(i+1)
rowR=lambda i:HC[0]-(RX0+PIT*i)
def arcpts(r,y0,y1,n=40):
    a0,a1=math.asin(max(min((y0-HC[1])/r,1),-1)),math.asin(max(min((y1-HC[1])/r,1),-1)); return [(HC[0]-r*math.cos(a0+(a1-a0)*i/n),HC[1]+r*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
def seat_mesh(fold=-1.22):
    """접이식 객석 의자. 정면 +x. 등받이 뒤는 휜 참나무 합판, 앞은 자줏빛 벨벳"""
    b=MB(); T=Matrix.Translation((-.10,0,.74))@Matrix.Rotation(-.20,4,'Y'); V,O,K=M['lb_velvS'],M['lb_oakS'],M['lb_blk']
    supe(b,T@Matrix.Translation((.0,0,.04)),.055,.245,.36,V,.30,.30,20,10); supe(b,T@Matrix.Translation((.045,0,-.12)),.035,.20,.15,V,.45,.4,16,8)      # 등판, 허리 받침
    n=8; vs=[]
    for j in(0,1,2,3):
        z=[-.44,-.2,.1,.335][j]
        for i in range(n+1): y=-.255+.51*i/n; vs+=[tuple(T@Vector((-.062-.028*math.cos(y/.255*1.45)-(.012 if j in(0,) else 0),y,z)))]
    m=n+1; b.add(vs,[(j*m+i+1,j*m+i,(j+1)*m+i,(j+1)*m+i+1) for j in range(3) for i in range(n)],O); vi=[tuple(Vector(v)+Vector((.014,0,0))) for v in vs]; b.add(vi,[(j*m+i,j*m+i+1,(j+1)*m+i+1,(j+1)*m+i) for j in range(3) for i in range(n)],O)
    ed=[j*m for j in range(4)]+[3*m+i for i in range(1,m)]+[j*m+n for j in(2,1,0)]+[i for i in range(n-1,-1,-1)]; b.add(vs+vi,[(p,q,q+len(vs),p+len(vs)) for p,q in zip(ed,ed[1:]+ed[:1])],O)
    S=Matrix.Translation((.06,0,.56))@Matrix.Rotation(fold,4,'Y'); supe(b,S@Matrix.Translation((.02,0,0)),.22,.232,.055,V,.4,.3,20,8); b.fr=S; b.b(-.17,.19,-.215,.215,-.075,-.045,O); b.fr=Matrix()                      # 접힌 앉는판
    b.b(-.05,.09,-.045,.045,.0,.42,K); b.b(-.13,.17,-.09,.09,0,.014,K)
    b.fr=T; b.b(-.0935,-.0905,-.021,.021,.262,.286,mat('lb_plate','#d8b77c',.42,.35)); b.fr=Matrix()                  # 등판 뒤 놋쇠 번호판
    for s in(-1,1): b.b(-.13,.13,s*.288-.022,s*.288+.022,.20,.60,V); b.b(-.17,.22,s*.288-.03,s*.288+.03,.60,.632,O); b.b(-.04,.06,s*.288-.015,s*.288+.015,0,.22,K)
    return b
def hall(R):
    b,g,e,c=R.mb(),R.mb(),R.mb(),R.mb(); B=lambda *a:b.b(*a[:6],M[a[6]]); r=R_(2); Y0,Y1=.1,W-.1; X0,X1=30.6,58.
    # 껍데기
    B(X0-.2,X1,-.3,Y0,-.2,11.8,'lb_hdark'); B(X0-.2,X1,Y1,W+.3,-.2,11.8,'lb_hdark'); B(X1,X1+.3,-.3,W+.3,-.2,11.8,'lb_hdark'); B(X0-.2,X1,-.3,W+.3,11.6,11.8,'lb_hdark'); B(X0-.2,X1,-.3,W+.3,-.2,-.1,'lb_hdark')
    for y0,y1 in((-.3,6.6),(10.4,W+.3)): B(X0-.25,X0,y0,y1,0,11.6,'lb_oakX')
    B(X0-.25,X0,6.6,10.4,7.4,11.6,'lb_oakX')
    # 들어서는 단(2층 높이)과 부채꼴 계단식 바닥
    q=arcpts(HC[0]-(RX0-.62),Y0,Y1); b.prism([(X0,Y1),(X0,Y0),*q],Z2-.4,Z2-.02,M['lb_carp'])
    for i in range(ROWS+1):
        ra=rowR(i)+.62; rb=ra-PIT; z=rowz(i) if i<ROWS else rowz(ROWS-1)-.12; rb=rb if i<ROWS else 11.55
        P,Q=arcpts(ra,Y0,Y1),arcpts(rb,Y0,Y1)
        for k in range(40): b.prism([P[k],Q[k],Q[k+1],P[k+1]],z-.42,z,M['lb_carp'])
        if i<ROWS:
            for s in(-1,1):                       # 통로 디딤단과 발밑등
                y=8.5+s*2.93; x=HC[0]-math.sqrt(ra*ra-2.93**2); zz=rowz(i-1) if i else Z2-.02; x_=x-.04; b.b(x_,x_+.36,y-.66,y+.66,z-.02,(z+zz)/2,M['lb_carp']); [(e.b(q-.022,q-.006,y-.62,y+.62,zt-.004,zt+.0025,M['lb_dim']),b.b(q-.045,q+.004,y-.66,y+.66,zt-.02,zt+.0015,M['lb_brz'])) for q,zt in((x_+.362,(z+zz)/2),(x_+.006,zz))]
    # 객석
    cols=[]; cnt=0; rs=R_(17)
    for q,fo in enumerate((-1.22,-1.13,-1.29,-.98)):                 # 접힌 각도가 조금씩 다르다
        so=seat_mesh(fo).obj(f'lb_seatp{q}',.0025,True); so.modifiers['b'].segments=2; col=bpy.data.collections.new(f'A_lb_seat{q}'); bpy.context.scene.collection.objects.unlink(so); col.objects.link(so); cols.append(col)
    for i in range(ROWS):
        rr=rowR(i); z=rowz(i); A=lambda y:math.asin(y/rr)
        for a0,a1 in((A(-7.15),A(-3.72)),(A(-2.16),A(2.16)),(A(3.72),A(7.15))):
            n=int((a1-a0)*rr/.585)
            for k in range(n): a=(a0+a1)/2+(k-(n-1)/2)*.585/rr; o=bpy.data.objects.new('lb_seat',None); o.instance_type='COLLECTION'; o.instance_collection=cols[rs.choice((0,0,0,1,1,2,2,3))]; bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@Matrix.Translation((HC[0]-rr*math.cos(a)+rs.uniform(-.006,.006),HC[1]+rr*math.sin(a),z))@Matrix.Rotation(-a+rs.uniform(-.012,.012),4,'Z'); cnt+=1
    print('객석',cnt)
    # 참나무 살 벽: 살마다 깊이가 달라 물결이 무대로 흐른다. 골에는 숨은 빛
    dep=lambda x,z:.20+.30*(.5+.5*math.sin(x*.42-z*.62+.8+.7*math.sin(x*.21+1.)))**1.6+.12*(.5+.5*math.sin(x*.95+z*.9))
    n=26; RD=[]; DC=[]; HW=(1,.90,.76)
    for side in(0,1):
        for x in np.arange(X0+.12,51.2,.155):
            zb=(Z2 if x<RX0-.6 else max(rowz(min(int((x-RX0+.6)/PIT),ROWS-1)),.9))-.05; zs=[zb+(10.7-zb)*k/n for k in range(n+1)]; D=[dep(x+side*2.3,z) for z in zs]; vs=[]
            for z,d in zip(zs,D): y=Y0+d if side==0 else Y1-d; w0=Y0 if side==0 else Y1; vs+=[(x-.026,y,z),(x+.026,y,z),(x+.026,w0,z),(x-.026,w0,z)]
            f=[]
            for k in range(n): a,a2=k*4,k*4+4; F_=[(a,a+1,a2+1,a2),(a+1,a+2,a2+2,a2+1),(a+3,a,a2,a2+3)]; f+=F_ if side==1 else [t[::-1] for t in F_]
            c.add(vs,f,M['lb_oak'])
        y=Y0 if side==0 else Y1
        for x0,x1 in((X0+.3,37),(37.2,44),(44.2,51)):          # 살 뒤에서 위로 스미는 빛
            zb=max(rowz(min(max(int((x0-RX0+.6)/PIT),0),ROWS-1)),.9) if x0>33 else Z2
            per(R.glow((x0+x1)/2,y+(.06 if side==0 else -.06),zb+.25,x1-x0,.05,34,up=True),(.9,1.55,1.6,.75),[(1,.82,.62),(1,.82,.62),(1,.78,.56),(1,.74,.50)]); per(R.glow((x0+x1)/2,y+(.85 if side==0 else -.85),10.9,x1-x0,.16,130),(.55,1.15,.5,.07),[(1,.90,.80),(1,.92,.82),(1,.86,.74),(.8,.86,1.)])
    # 곡면 음향 천장: 무대로 갈수록 낮아지는 크림색 판 일곱 장, 판 뒤끝에 숨은 빛
    for k in range(7):
        xa=31.2+k*2.95; xb=xa+3.25; zc=10.75-.30*k-.012*k*k; nx,ny=10,30
        def f(u,v): y=1.25+14.5*v; s=(y-8.5)/7.25; return (xa+(xb-xa)*u+.55*s*s*(-1),y,zc-.62*math.sin(math.pi*min(u*.92+.04,1))**1.0*(1-.25*s*s)+.42*u-.55*abs(s)**3.2)
        V=[f(i/nx,j/ny) for i in range(nx+1) for j in range(ny+1)]; m=ny+1; F_=[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(nx) for j in range(ny)]; nn=len(V)
        c.add(V+[(x,y,z+.07) for x,y,z in V],F_+[tuple(q+nn for q in t[::-1]) for t in F_]+[t for i in range(nx) for t in((i*m+m,i*m,i*m+nn,i*m+m+nn),(i*m+ny,i*m+m+ny,i*m+m+ny+nn,i*m+ny+nn))]+[t for j in range(ny) for t in((j,j+1,j+1+nn,j+nn),(nx*m+j+1,nx*m+j,nx*m+j+nn,nx*m+j+1+nn))],M['lb_cream'])
        L=[f(.0,j/ny) for j in range(1,ny)]
        RD+=[(Vector(p)+Vector((.035,0,.085)),Vector(q)+Vector((.035,0,.085))) for p,q in zip(L,L[1:])]
        for j in(3,6,9,12,15,18,21,24,27): x,y,z=f(.52,j/ny); can(b,x,y,z-.012,.06,None); DC.append((x,y,z-.012))
        per(R.glow(xa-.12,8.5,zc+.25,.10,12.,62),(.7,1.35,1.,.40),[(1,.90,.78),(1,.91,.80),(1,.84,.68),(1,.78,.60)]); per(R.light((xa+xb)/2,8.5,zc-.75,.9,11.,250),(.5,.92,.34,0),[(1,.93,.86),(1,.93,.86),(1,.88,.78),(1,1,1)])
        for y in(3,6,11,14): b.rod(((xa+xb)/2,y,zc-.3),((xa+xb)/2,y,11.6),.006,M['lb_blk'],6)
    def rods(q,m,i): [q.rod(u,v,.011+.0014*i,m,8) for u,v in RD]
    def discs(q,m,i): [q.cyl((x,y,z-.0068-.0009*i),.0516,.0004,m,20) for x,y,z in DC]
    for u,v in RD: b.rod(u,v,.010,M['lb_can'],8)
    shine(R,'lb_hrod',(.5,1.,.9,.16),6.,HW,rods); shine(R,'lb_hcan',(.35,1.,.12,.012),18.,(1,.94,.86),discs)          # 천장 줄빛과 매입등: 낮에는 켜고, 노을에는 낮추고, 밤에는 거의 끈다
    stage(R,b,g,e,c); R.out(b,'lb_hall',.004); R.out(c,'lb_hallr',0,True); R.out(e,'lb_halle',0,glow=True); R.out(g,'lb_hallg',0)
def stage(R,b,g,e,c):
    B=lambda *a:b.b(*a[:6],M[a[6]]); zs=1.85; P=arcpts(11.35,1.2,W-1.2,40)
    b.prism([(57.9,1.2),*P[::1],(57.9,W-1.2)] if False else [*P,(57.9,W-1.2),(57.9,1.2)],zs-.05,zs,M['lb_oakX']); Q=arcpts(11.30,1.2,W-1.2,40); b.prism([*Q,(57.9,W-1.2),(57.9,1.2)],.4,zs-.05,M['lb_wal'])
    for p,q in zip(P,P[1:]): e.box(((p[0]+q[0])/2-.012,(p[1]+q[1])/2,zs-.075),(.012,math.dist(p,q)+.005,.016),M['lb_warm'],math.atan2(q[1]-p[1],q[0]-p[0])-math.pi/2)
    for s in(-1,1):                               # 무대로 오르는 단
        for k in range(4): y=8.5+s*5.4; B(50.0+k*.30-.1,51.6,y-.6,y+.6,.7,.9+(k+1)*.19,'lb_oakX')
    # 무대 액자: 깊이 꺾인 참나무 날개와 어두운 막
    for side in(0,1):
        for k in range(5):
            x=51.3+k*1.25; d=.40+.22*k; y0,y1=(0,d+.35) if side==0 else (W-d-.35,W); B(x,x+.20,y0,y1,zs-.9,9.4-.12*k,'lb_oakX'); e.b(x+.21,x+.225,(y1-.05) if side==0 else (y0+.02),(y1-.02) if side==0 else (y0+.05),zs,9.2-.12*k,M['lb_dim'])
    for k in range(5): x=51.3+k*1.25; B(x,x+.20,.1,W-.1,9.0-.17*k,11.,'lb_oakX')
    # 큰 화면과 테
    w,h=13.4,5.65; zc=zs+.42+h/2; B(57.45,57.8,8.5-w/2-.12,8.5+w/2+.12,zc-h/2-.12,zc+h/2+.12,'lb_blk'); bigscreen(R,57.44,8.5,zc,w,h); q=R.glow(57.2,8.5,zc,h,w,190); q.matrix_world=R.F@Matrix.Translation((57.3,8.5,zc))@Matrix.Rotation(math.pi/2,4,'Y'); per(q,(.30,.95,.75,1.7),[(.62,.76,1.),(1,.80,.60),(.52,.66,1.),(1,.76,.56)])
    # 연단과 대담 자리
    x,y=53.0,3.5; b.fr=R.F.inverted()@R.F@Matrix.Translation((x,y,zs))@Matrix.Rotation(-.35,4,'Z') if False else Matrix.Translation((x,y,zs))@Matrix.Rotation(.35,4,'Z'); B(-.28,.28,-.42,.42,0,.05,'lb_brz'); B(-.16,.20,-.32,.32,.05,1.02,'lb_wal'); B(-.17,-.165,-.32,.32,.05,1.02,'lb_brz'); b.box((-.02,0,1.08),(.52,.80,.05),M['lb_oakX'],0,(.22,'Y')); b.rod((-.12,-.1,1.12),(-.02,-.1,1.42),.006,M['lb_blk'],8); b.rod((-.12,.1,1.12),(-.02,.1,1.42),.006,M['lb_blk'],8); [b.cyl((-.02,q,1.42),.014,.06,M['lb_blk'],10) for q in(-.1,.1)]; b.fr=Matrix()
    b.cyl((54.0,9.4,zs),3.0,.014,M['lb_rug'],72)
    for i in range(5): a=math.radians(-62+31*i); px,py=54.6+1.0*0+1.5*math.cos(a)*.9,9.4+2.3*math.sin(a); place('modern_arm_chair_01',R.F,px,py,zs+.014,-math.pi/2-0*a+math.pi*0+(-a*.55),1.0)
    for py in(8.3,10.5): place('side_table_tall_01',R.F,54.7,py,zs+.014,0,.8)
    place('ceramic_vase_01',R.F,54.7,8.3,zs+.62,0,.6)
    for px,py,k in((55.9,3.1,1),(56.2,14.2,2)): plant_(R,px,py,zs,k)
    rig(R,b,zs)
def bigscreen(R,x,y,z,w,h):
    """무대 화면: 강 쪽에서 본 이 단지의 새벽부터 아침까지(바깥 장면의 home 시점 렌더, tex_lobby.py campus 가 층으로 나눈다). 움직이는 것은 이 화면 하나뿐이다
      푸른 새벽 → 창이 하나씩 켜진다 → 하늘이 물들고 해가 건물 뒤에서 떠오른다. 시간대마다 한 장씩 겹친다(각 장은 그 시간대 조명 그룹에만 빛을 보탠다)"""
    T_=ACT[1]; CL=[]; SX,SF,S0,AR=.292,.118,.345,w/h; TXD=I.TX if os.path.exists(I.TX+'lobby_t_dw.jpg') else '/srv/render/fx/lobby/lobby_'
    #        밝기  아침 빛(곱,더함)  해  창빛  색
    LV=dict(dawn=(1.05,(.30,0.),0.,.9,(.94,1.,1.10)),day=(1.55,(1.,0.),1.,.75,(1.,1.,1.)),dusk=(1.35,(.45,0.),.35,1.,(.96,1.,1.06)),night=(1.45,(1.,0.),1.,.9,(1.,1.,1.)))
    for i,(k,(e,(wa,wb),sa,wn,tint)) in enumerate(LV.items()):
        m=bpy.data.materials.new('lb_scr_'+k); M['lb_scr_'+k]=m; m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); g=N.math; uvn=N.n('ShaderNodeUVMap').outputs[0]; uv=N.n('ShaderNodeSeparateXYZ',i0=uvn); u,v=uv.outputs[0],uv.outputs[1]; W_,A_,S_,WI=[val(N,q) for q in('WARM','AMP','SUN','WIN')]; CL.append(m); wm=g('ADD',g('MULTIPLY',W_,wa),wb); am=g('MULTIPLY',A_,sa)
        def sst(a,lo,hi): return N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},i0=a,i1=lo,i2=hi).outputs[0]
        def rgbk(c,f): return N.n('ShaderNodeVectorMath',{'operation':'SCALE'},i0=c,Scale=f).outputs[0]
        def add(a,c): return N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=a,i1=c).outputs[0]
        def im(n,cs='sRGB',it='Linear'): t=N.n('ShaderNodeTexImage',{'extension':'EXTEND','interpolation':it},Vector=uvn); t.image=bpy.data.images.load((TXD if TXD[-1]=='_' else TXD+'lobby_')+f't_{n}.jpg',check_existing=True); t.image.colorspace_settings.name=cs; return t.outputs[0]
        base=N.mix(wm,rgbk(im('off'),1.55),im('dw')); od=im('ord','Non-Color','Closest'); sky=im('sky','Non-Color'); on=sst(g('SUBTRACT',g('MULTIPLY',WI,1.10),od),0.,.10); base=add(base,rgbk(im('win'),g('MULTIPLY',on,g('MULTIPLY',wn,g('SUBTRACT',1.5,g('MULTIPLY',wm,.75))))))
        dx=g('MULTIPLY',g('SUBTRACT',u,SX),AR); dy=g('SUBTRACT',g('SUBTRACT',1,v),S_); r2=g('ADD',g('MULTIPLY',dx,dx),g('MULTIPLY',dy,dy)); ex=lambda rr:g('EXPONENT',g('MULTIPLY',r2,-1/(rr*rr)))
        halo=g('MULTIPLY',am,g('ADD',g('MULTIPLY',ex(.55),g('ADD',.07,g('MULTIPLY',sky,.16))),g('MULTIPLY',ex(.13),g('ADD',.10,g('MULTIPLY',sky,.62))))); disc=g('MULTIPLY',g('MULTIPLY',am,sky),sst(g('SQRT',r2),.0300,.0215)); col=add(add(base,rgbk(hexc('#ffb060')[:3],halo)),rgbk((3.6,3.15,2.35),disc))
        c=[a/b for a,b in zip(tint,wenv(k))]; vm=N.n('ShaderNodeVectorMath',{'operation':'MULTIPLY'},i0=col,i1=c).outputs[0]; N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeAddShader',i0=N.n('ShaderNodeBsdfTransparent').outputs[0],i1=N.n('ShaderNodeEmission',Color=vm,Strength=e).outputs[0]).outputs[0]); m.cycles.emission_sampling='NONE'
        me=bpy.data.meshes.new('lb_scr'); X_=x-.004*i; me.from_pydata([(X_,y+w/2,z-h/2),(X_,y-w/2,z-h/2),(X_,y-w/2,z+h/2),(X_,y+w/2,z+h/2)],[],[(0,1,2,3)]); me.uv_layers.new(name='UVMap').data.foreach_set('uv',[0,0,1,0,1,1,0,1]); me.materials.append(m); o=bpy.data.objects.new('lb_scr_'+k,me); bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F; o['lg']='env_'+k; o.visible_shadow=False
    F_=[{q:m.node_tree.nodes[q].outputs[0] for q in('WARM','AMP','SUN','WIN')} for m in CL]
    def tick(q):
        """0초: 해가 뜬 아침 → 화면이 푸른 새벽으로 가라앉음 → 창이 하나씩 켜짐 → 해가 건물 뒤에서 떠올라 처음과 같은 화면"""
        t=I.T0+q; w_=I.keys(t,[(0,1.),(1.3,1.),(3.1,0.),(6.2,0.),(11.2,1.)],T_); a=I.keys(t,[(0,1.),(1.2,1.),(2.9,0.),(5.6,0.),(7.6,1.)],T_); y_=SF if q<3.2 else S0+(SF-S0)*I.smooth((q-5.6)/5.9)
        n_=1. if q<1.3 else 1-I.smooth((q-1.3)/1.7) if q<3.4 else min(max((q-3.4)/4.3,0.),1.)
        for f in F_: f['WARM'].default_value=w_; f['AMP'].default_value=a; f['SUN'].default_value=y_; f['WIN'].default_value=n_
    clock(R,'lb_clock1',T_,tick)
def rig(R,b,zs):
    """객석 위 무대 조명: 대담 자리와 연단에 모아 둔 채 움직이지 않는다. 밤 본 행사에는 여덟 대, 노을에는 셋만 약하게, 낮 리허설에는 핀 조명 넷"""
    hb=MB(); hb.rod((0,0,-.20),(0,0,.14),.085,M['lb_blk'],18); hb.rod((0,0,.14),(0,0,.20),.10,M['lb_blk'],18); hb.cyl((0,0,.198),.078,.003,M['lb_hdark'],16); ho=hb.obj('lb_head',.002,True); hm=ho.data; bpy.data.objects.remove(ho); L=9.4; NC,DC_=(1,.88,.70),(.74,.86,1.); cn=cone_mesh('night',L,.085,.80,.15,NC); cd=cone_mesh('dusk',L,.085,.70,.045,DC_); lens={}
    for k,e,c in(('night',22.,NC),('dusk',5.,DC_)): q=MB(); q.cyl((0,0,.2025),.074,.0006,addm('lb_lens',k,e,c),16); o=q.obj('lb_lens'); lens[k]=o.data; bpy.data.objects.remove(o)
    def spot(k,e,an,col):
        l=bpy.data.lights.new('lb_sp','SPOT'); l.energy=e; l.spot_size=math.radians(an); l.spot_blend=.7; l.shadow_soft_size=.06; c=[a/q for a,q in zip(col,wenv(k))]; m=max(c); l.color=[v/m for v in c]; l.energy*=m; return l
    for r,x in enumerate((47.2,50.2)):
        z=8.35 if not r else 8.15; b.rod((x,1.6,z),(x,W-1.6,z),.028,M['lb_blk'],12)
        for i in range(8):
            y=2.6+i*1.69; p=Vector((x,y,z-.26)); b.rod((x,y,z),(x,y,z-.2),.012,M['lb_blk'],8); near=Vector((54.6+.3*(i%2),9.4+(y-8.5)*.16,zs+.75))
            if r and i==0: near=Vector((53.0,3.5,zs+.95))                  # 첫 대는 연단을 비춘다
            pose=lambda p=p,near=near:R.F@Matrix.Translation(p)@(near-p).normalized().to_track_quat('Z','Y').to_matrix().to_4x4()
            def put(data,lg,flip=False):
                o=bpy.data.objects.new('lb_rig',data); bpy.context.scene.collection.objects.link(o); X_=Matrix.Rotation(math.pi,4,'X')@Matrix.Translation((0,0,-.22)) if flip else Matrix(); o.matrix_world=pose()@X_
                if lg: o['lg']=lg
                return o
            put(hm,None)
            if r: put(lens['night'],'env_night').visible_shadow=False; o=put(cn,'env_night'); hide(o); o=put(spot('night',760,14,NC if i%2 else (1,.94,.84)),'env_night',True); o.visible_camera=False
            if r and i in(2,4,6): put(lens['dusk'],'env_dusk').visible_shadow=False; o=put(cd,'env_dusk'); hide(o); o=put(spot('dusk',330,13,DC_),'env_dusk',True); o.visible_camera=False
            if not r and i%2: q=R.spot(tuple(p),(54.2,8.5+(y-8.5)*.9,zs+.4),300,24); per(q,(.6,.8,.35,1.3),[(.86,.93,1.),(1,.95,.88),(.7,.82,1.),(1,.86,.68)])
    for p,q,e,an in(((50.2,7.65,7.9),(54.5,8.35,zs+.5),2100,13),((50.2,9.34,7.9),(55.1,9.4,zs+.55),2100,13),((50.2,11.03,7.9),(54.5,10.5,zs+.5),2100,13),((50.2,4.29,7.9),(53.0,3.5,zs+.9),1700,9)): per(R.spot(tuple(Vector(p)+(Vector(q)-Vector(p)).normalized()*.30),q,e,an),(.45,2.1,.30,.55),[(1,.93,.84),(1,.93,.83),(1,.88,.74),(1,.88,.72)])      # 의자와 연단만 또렷하게
    for y in(6.3,8.3,10.4,12.4): per(R.spot((56.95,y,7.55),(54.5,9.4+(y-9.4)*.55,zs+.7),1300,20),(.45,1.25,.45,.75),[(1,.95,.88),(1,.95,.88),(1,.90,.80),(1,.90,.78)])       # 뒤에서 어깨와 등받이 윤곽을 살리는 빛
    per(R.spot((56.95,3.4,7.55),(53.0,3.5,zs+1.),900,13),(.45,1.6,.45,.8),[(1,.95,.88),(1,.95,.88),(1,.90,.80),(1,.90,.78)])
    for y in(3.4,6.8,10.2,13.6): per(R.spot((50.9,y,7.55),(54.3,8.5+(y-8.5)*.92,zs),900,46),(.30,1.7,.22,.10),[(1,.93,.84),(1,.94,.86),(1,.86,.72),(1,.86,.70)])       # 무대 바닥을 고르게 밝힌다
def plant_(R,x,y,z,k):
    b=R.mb(); b.lathe((x,y,z),[(.001,0),(.24,0),(.27,.02),(.31,.5),(.29,.52),(.27,.46),(.001,.45)],M['r_wht'],40); b.cyl((x,y,z+.42),.27,.03,M['trunk'],24); R.out(b,'pot',0,True); one('pachira_aquatica_01',R.F,x,y,z+.44,k*2.,1.1,k)
def build(R):
    mats_(); shell_(R); ceiling(R); columns(R); balconies(R); backwall(R); drum(R); stairs(R); ring(R); paving(R); relief(R); furnish(R); accents(R); hall(R)
    beams(R); daylight(R)
