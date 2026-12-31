"""반곡동의 아파트·상가·학교·그 밖의 건물(D.BLDS 전부)과 단지 안 바닥
===============================================================================
build(ids=None)   전부 만든다. ids 를 주면 그 건물만(시험용)
[생각] 건물 외곽선의 변마다 성격을 정한다: front(남향 거실 쪽) back(북쪽, 계단실) side(옆벽) notch(짧은 꺾임). 변을 세대 → 칸으로 나누고
  칸마다 창·난간·실외기실을 그려 "층 하나"를 메시로 만든 뒤 층수만큼 인스턴스로 쌓는다. 층마다 불 켜진 집이 다른 것은 재질이 물체 난수로 정한다.
[거리] lod 0: 창틀, 난간살, 루버, 방 안까지 형태   1: 창의 들고 남, 틀, 난간 판   2: 건물 하나를 메시 하나로(창은 면 하나씩). lod() 참고
[면 속성] c=(색 rgb, a: 1 이면 물체 색을 쓴다)   w=(방 난수, 불 켜질 확률, 밝기)
[물체 색] rgb=그 층의 벽 색, alpha 1 도장벽 / 0 석재 / .5 벽돌타일
[다른 팀이 쓸 것] pads() → 단지 안 길·놀이터·주차장·운동장 다각형 [(종류, [(x,y)..])]. 나무와 덤불은 이 위를 피한다(bpy 없이 계산된다)
===============================================================================
"""
from lib import *
import sur_data as D, area, facade as K, zlib, os, sys, functools, time
from mathutils.geometry import tessellate_polygon
CACHE='/srv/render/sur_cache/apt'; FA=2.95; SRC=b''.join(open(f,'rb').read() for f in(__file__,D.__file__,area.__file__))      # 불러온 때의 소스(저장본 이름에 쓴다)
R_=random.Random
@functools.lru_cache(None)
def C_(h,a=0.): c=hexc(h) if isinstance(h,str) else h; return(c[0],c[1],c[2],float(a))
MAIN=(1.,1.,1.,1.)                  # 물체 색(그 층의 벽 색)을 그대로
N0=(0.,0.,0.)
# ================================================================ 면 모으기
FQ={'f':(4,5,6,7),'k':(1,0,3,2),'t':(7,6,2,3),'b':(0,1,5,4),'l':(0,4,7,3),'r':(5,1,2,6)}      # 상자 여덟 점: 뒤 0..3(x0z0 x1z0 x1z1 x0z1), 앞 4..7
class Q:
    """사각형 모으기. 틀(변의 시작점 p0, 방향 d, 바깥 n)을 정하고 지역 좌표 (x 오른쪽, y 바깥, z 위)로 그린다. 밖에서 볼 때 반시계가 앞면이다"""
    def __init__(s): s.P=[];s.F=[];s.M=[];s.C=[];s.W=[];s.U=[];s.n=0; s.v=[];s.f=[];s.m=[];s.c=[];s.w=[]; s.fr=((0.,0.,0.),(1.,0.),(0.,-1.)); s.lim=(-1e9,1e9)
    def at(s,p0,d,n,z=0.): s.flush(); s.fr=((p0[0],p0[1],z),tuple(d),tuple(n)); return s
    def edge(s,e,o,z=0.):
        """변 위에 그린다. 볼록한 모퉁이에서는 방을 1.3 m 물려 옆 변의 방과 겹치지 않게 한다"""
        s.at(e.p0-o,e.d,e.n,z); s.lim=(1.3 if e.c0 else .03,e.L-(1.3 if e.c1 else .03)); return s
    def turn(s,x,y,a,z=0.): return s.at((x,y),(math.cos(a),math.sin(a)),(math.sin(a),-math.cos(a)),z)      # 옥상 부속처럼 아무 데나 돌려 놓을 때
    def flush(s):
        if s.v:
            v=np.array(s.v,'f8'); (x,y,z),d,n=s.fr; s.P.append(np.stack([x+v[:,0]*d[0]+v[:,1]*n[0],y+v[:,0]*d[1]+v[:,1]*n[1],z+v[:,2]],1)); s.F.append(np.array(s.f,'i4')+np.where(np.array(s.f)<0,0,s.n)); s.M+=s.m; s.C.append(np.array(s.c,'f4')); s.W.append(np.array(s.w,'f4')); s.n+=len(v); s.v=[];s.f=[];s.m=[];s.c=[];s.w=[]
    def q4(s,a,b,c,d,m,col=MAIN,w=N0): i=len(s.v); s.v+=(a,b,c,d); s.f.append((i,i+1,i+2,i+3)); s.m.append(m); s.c.append(col); s.w.append(w)
    def pane(s,x0,x1,z0,z1,y,m,col=MAIN,w=N0):
        if x1-x0>.004 and z1-z0>.004: s.q4((x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1),m,col,w)
    def box(s,x0,x1,y0,y1,z0,z1,m,col=MAIN,fs='flrt',w=N0):
        i=len(s.v); s.v+=((x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1),(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1))
        for k in fs: a,b,c,d=FQ[k]; s.f.append((i+a,i+b,i+c,i+d)); s.m.append(m); s.c.append(col); s.w.append(w)
    def poly(s,P,z,m,col=MAIN,down=False,w=N0):
        """다각형 뚜껑(월드 xy). 틀을 쓰지 않는다"""
        s.flush(); T=tessellate_polygon([[Vector((x,y,0)) for x,y in P]]); f=[]
        for a,b,c in T:
            k=(P[b][0]-P[a][0])*(P[c][1]-P[a][1])-(P[b][1]-P[a][1])*(P[c][0]-P[a][0]); f.append((a,b,c,-1) if (k>0)!=down else (a,c,b,-1))
        F=np.array(f,'i4'); s.P.append(np.array([(x,y,z) for x,y in P],'f8')); s.F.append(np.where(F<0,-1,F+s.n)); s.M+=[m]*len(f); s.C.append(np.tile(np.array(col,'f4'),(len(f),1))); s.W.append(np.tile(np.array(w,'f4'),(len(f),1))); s.n+=len(P)
    def raw(s,P,m,c,w=None):
        """(k,4,3) 배열을 한꺼번에(월드 좌표). c: (4,) 또는 (k,4)"""
        s.flush(); k=len(P); s.P.append(np.asarray(P,'f8').reshape(-1,3)); s.F.append(np.arange(k*4,dtype='i4').reshape(k,4)+s.n); s.M+=[m]*k; s.C.append(np.broadcast_to(np.asarray(c,'f4'),(k,4)).copy()); s.W.append(np.zeros((k,3),'f4') if w is None else np.broadcast_to(np.asarray(w,'f4'),(k,3)).copy()); s.n+=k*4
    def tube(s,P,r,m,col,n=6):
        """점을 잇는 둥근 막대(지역 좌표)"""
        for a,b in zip(P,P[1:]):
            a,b=Vector(a),Vector(b); t=(b-a).normalized(); u=t.orthogonal().normalized(); v=t.cross(u); i=len(s.v); A=[u*math.cos(6.2832*k/n)*r+v*math.sin(6.2832*k/n)*r for k in range(n)]; s.v+=[tuple(a+q) for q in A]+[tuple(b+q) for q in A]
            for k in range(n): j=(k+1)%n; s.f.append((i+j,i+k,i+k+n,i+j+n)); s.m.append(m); s.c.append(col); s.w.append(N0)
    def cyl(s,x,y,z0,z1,r,m,col,n=12,r1=None,cap=True):
        r1=r if r1 is None else r1; i=len(s.v); A=[(math.cos(6.2832*k/n),math.sin(6.2832*k/n)) for k in range(n)]; s.v+=[(x+r*c,y+r*q,z0) for c,q in A]+[(x+r1*c,y+r1*q,z1) for c,q in A]
        for k in range(n): j=(k+1)%n; s.f.append((i+j,i+k,i+k+n,i+j+n)); s.m.append(m); s.c.append(col); s.w.append(N0)
        if cap:
            e=len(s.v); s.v.append((x,y,z1))
            for k in range(n): s.f.append((i+(k+1)%n+n,i+k+n,e,-1)); s.m.append(m); s.c.append(col); s.w.append(N0)
    def count(s): return sum(len(f) for f in s.F)+len(s.f)
    def mesh(s,name):
        s.flush(); me=bpy.data.meshes.new(name)
        if not s.F: return me
        V=np.concatenate(s.P); F=np.concatenate(s.F); C=np.concatenate(s.C); W=np.concatenate(s.W); use=sorted(set(s.M),key=str); mi=np.array([use.index(q) for q in s.M],'i4'); ok=F>=0; k=ok.sum(1); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype('f4').ravel()); me.loops.add(int(k.sum())); me.loops.foreach_set('vertex_index',F[ok].astype('i4')); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.r_[0,np.cumsum(k)[:-1]].astype('i4')); me.polygons.foreach_set('material_index',mi)
        me.attributes.new('c','FLOAT_COLOR','FACE').data.foreach_set('color',C.ravel()); me.attributes.new('w','FLOAT_VECTOR','FACE').data.foreach_set('vector',W.ravel())
        for q in use: me.materials.append(M[q])
        me.polygons.foreach_set('use_smooth',np.zeros(len(F),bool)); me.update(calc_edges=True); return me
COLL=[None]
def put(me,x=0,y=0,z=0,col=(1,1,1,1),name=None):
    if COLL[0] is None or COLL[0].name not in bpy.data.collections: COLL[0]=bpy.data.collections.new('SUR_apt'); bpy.context.scene.collection.children.link(COLL[0])
    o=bpy.data.objects.new(name or 'Apt_'+me.name,me); o.location=(x,y,z); o.color=col; o['lg']='city'; COLL[0].objects.link(o); return o
# ================================================================ 재질
def mats():
    K.mats()
    try:
        if M['ap_wall'].library is None: return
        raise KeyError
    except(KeyError,ReferenceError):
        for q in[q for q in M if q[:3]=='ap_']: del M[q]
    vm=K._vm
    att=lambda N,n:N.n('ShaderNodeAttribute',{'attribute_name':n})
    def lit(N,scale=1.):
        """불빛: 물체 난수와 방 난수로 켜짐·색·밝기를 정한다 → (세기, 색, 켜짐)"""
        w=N.n('ShaderNodeSeparateXYZ',i0=att(N,'w').outputs[1]); h=N.n('ShaderNodeSeparateColor',i0=N.n('ShaderNodeTexWhiteNoise',Vector=N.n('ShaderNodeCombineXYZ',i0=N.math('MULTIPLY',N.n('ShaderNodeObjectInfo').outputs['Random'],91.7),i1=N.math('MULTIPLY',w.outputs[0],57.3)).outputs[0]).outputs[1]).outputs
        on=N.math('LESS_THAN',h[0],w.outputs[1]); r=N.n('ShaderNodeValToRGB',i0=h[1]); r.color_ramp.interpolation='CONSTANT'; e=r.color_ramp.elements
        for p,c in((.0,(1.15,.80,.50)),(.22,(1.08,.98,.90)),(.50,(.98,1.12,1.32)),(.80,(.86,1.18,1.72)),(.955,(.45,.85,1.9))): q=e[0] if p==0 else e.new(p); q.position=p; q.color=(*c,1)
        e.remove(e[-1]) if len(e)>5 else None
        s=N.math('MULTIPLY',N.math('MULTIPLY',on,w.outputs[2]),N.math('MULTIPLY',N.math('ADD',.30,N.math('POWER',h[2],1.6)),scale)); return s,r.outputs[0],on
    # 벽: 도장(물때), 석재(판 줄눈), 벽돌타일
    m=mat('ap_wall','#ffffff',.82); N,p=nt(m); a=att(N,'c'); oi=N.n('ShaderNodeObjectInfo'); g=N.n('ShaderNodeNewGeometry'); P=g.outputs['Position']; c=N.mix(a.outputs['Alpha'],a.outputs['Color'],oi.outputs['Color']); al=oi.outputs['Alpha']
    q=N.n('ShaderNodeSeparateXYZ',i0=P); tn=N.n('ShaderNodeVectorMath',{'operation':'CROSS_PRODUCT'},i0=(0,0,1),i1=g.outputs['True Normal']).outputs[0]; u=N.n('ShaderNodeVectorMath',{'operation':'DOT_PRODUCT'},i0=P,i1=tn).outputs['Value']; z=q.outputs[2]; zo=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']).outputs[2]
    st_=N.n('ShaderNodeCombineXYZ',i0=N.math('MULTIPLY',u,1.7),i1=N.math('MULTIPLY',z,.10)).outputs[0]; streak=N.ramp(N.noise(st_,1.,4.,.62),[(.30,.90),(.52,1.0),(.75,1.035)]); mott=N.ramp(N.noise(P,.16,3.),[(.3,.955),(.7,1.03)])
    jl=lambda v,s,w,off=0.:N.math('LESS_THAN',N.math('FRACT',N.math('ADD',N.math('DIVIDE',v,s),off)),w/s)
    seam=N.math('SUBTRACT',1,N.math('MULTIPLY',N.math('LESS_THAN',N.math('ABSOLUTE',zo),.022),.30))                      # 층 이음 줄눈
    paint=vm(N,'MULTIPLY',vm(N,'MULTIPLY',c,streak),mott); paint=vm(N,'SCALE',paint,sc=seam)
    row=N.math('FLOOR',N.math('DIVIDE',z,.60)); colm=N.math('ADD',N.math('DIVIDE',u,1.18),N.math('MULTIPLY',N.math('FRACT',N.math('MULTIPLY',row,.5)),1.)); hs=N.n('ShaderNodeTexWhiteNoise',Vector=N.n('ShaderNodeCombineXYZ',i0=N.math('FLOOR',colm),i1=row).outputs[0]).outputs[0]
    sj=N.math('MAXIMUM',jl(z,.60,.012),N.math('LESS_THAN',N.math('FRACT',colm),.010)); speck=N.ramp(N.noise(P,38.,2.,.75),[(.32,.72),(.5,1.),(.7,1.16)])
    stone=vm(N,'SCALE',vm(N,'MULTIPLY',vm(N,'MULTIPLY',oi.outputs['Color'],speck),streak),sc=N.math('MULTIPLY',N.math('ADD',.90,N.math('MULTIPLY',hs,.18)),N.math('SUBTRACT',1,N.math('MULTIPLY',sj,.55))))
    br=N.math('FLOOR',N.math('DIVIDE',z,.075)); bc=N.math('ADD',N.math('DIVIDE',u,.21),N.math('MULTIPLY',N.math('FRACT',N.math('MULTIPLY',br,.5)),1.)); bh=N.n('ShaderNodeTexWhiteNoise',Vector=N.n('ShaderNodeCombineXYZ',i0=N.math('FLOOR',bc),i1=br).outputs[0]).outputs[0]; bj=N.math('MAXIMUM',jl(z,.075,.010),N.math('LESS_THAN',N.math('FRACT',bc),.05))
    brick=N.mix(bj,vm(N,'SCALE',vm(N,'MULTIPLY',c,streak),sc=N.math('ADD',.74,N.math('MULTIPLY',bh,.46))),hexc('#a59d92'))
    x=N.mix(N.math('LESS_THAN',al,.75),paint,brick); x=N.mix(N.math('LESS_THAN',al,.25),x,stone); N.t.links.new(x,p.inputs['Base Color']); N.t.links.new(N.math('ADD',.55,N.math('MULTIPLY',al,.27)),p.inputs['Roughness'])
    # 금속(창틀, 난간, 루버, 간판 틀)
    m=mat('ap_metal','#ffffff',.42,.35); N,p=nt(m); a=att(N,'c'); N.t.links.new(vm(N,'SCALE',a.outputs[0],sc=N.math('ADD',.92,N.math('MULTIPLY',N.n('ShaderNodeNewGeometry').outputs['Random Per Island'],.16))),p.inputs['Base Color'])
    m=mat('ap_louv','#ffffff',.5,.3); N,p=nt(m); a=att(N,'c'); zz=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeNewGeometry').outputs['Position']).outputs[2]; f=N.math('FRACT',N.math('DIVIDE',zz,.12)); N.t.links.new(vm(N,'SCALE',a.outputs[0],sc=N.ramp(f,[(.0,.25),(.38,.35),(.42,1.05),(.95,.85),(.97,.25)])),p.inputs['Base Color'])      # 먼 루버: 줄무늬로
    # 유리
    K.coated('ap_glass',.15,(.80,.92,1.),(.62,.70,.69),tilt=.004,wave=.0035,bow=0.); K.coated('ap_glassd',.20,(.72,.88,1.),(.34,.42,.44),tilt=.004,wave=.004,bow=0.); K.coated('ap_span',.17,(.78,.90,1.),None,body=(.03,.036,.042),bow=0.)
    # 방 안(천장·벽·바닥)과 커튼
    m=mat('ap_room','#ffffff',.8,spec=.2); N,p=nt(m); a=att(N,'c'); s,cc,on=lit(N,1.9); N.t.links.new(a.outputs[0],p.inputs['Base Color']); N.t.links.new(vm(N,'MULTIPLY',a.outputs[0],cc),p.inputs['Emission Color']); N.t.links.new(s,p.inputs['Emission Strength'])
    m2=mat('ap_curt','#ffffff',.95,spec=.1); N,p=nt(m2); a=att(N,'c'); s,cc,on=lit(N,1.15); g=N.n('ShaderNodeNewGeometry'); P=g.outputs['Position']; tn=vm(N,'CROSS_PRODUCT',g.outputs['True Normal'],(0,0,1)); u=N.n('ShaderNodeVectorMath',{'operation':'DOT_PRODUCT'},i0=P,i1=tn).outputs['Value']; f=N.ramp(N.math('ADD',N.math('MULTIPLY',N.math('SINE',N.math('MULTIPLY',u,38.)),.35),.5),[(.0,.72),(1.,1.06)]); b=vm(N,'MULTIPLY',a.outputs[0],f); N.t.links.new(b,p.inputs['Base Color']); N.t.links.new(vm(N,'MULTIPLY',b,cc),p.inputs['Emission Color']); N.t.links.new(s,p.inputs['Emission Strength'])
    # 먼 창: 유리·방·커튼을 면 하나로
    m3=mat('ap_win','#ffffff',.08,spec=.6); N,p=nt(m3); a=att(N,'c'); s,cc,on=lit(N,1.25); w=N.n('ShaderNodeSeparateXYZ',i0=att(N,'w').outputs[1]).outputs[0]; h=N.n('ShaderNodeTexWhiteNoise',Vector=N.n('ShaderNodeCombineXYZ',i0=N.math('MULTIPLY',w,133.),i1=N.math('MULTIPLY',N.n('ShaderNodeObjectInfo').outputs['Random'],41.)).outputs[0]).outputs[0]; b=N.ramp(h,[(.0,'#1c2226'),(.45,'#2b3236'),(.62,'#4c5151'),(.80,'#8b8a83'),(1.,'#a9a69c')]); N.t.links.new(b,p.inputs['Base Color']); p.inputs['Coat Weight'].default_value=.0; p.inputs['Specular IOR Level'].default_value=1.; p.inputs['IOR'].default_value=1.75; N.t.links.new(cc,p.inputs['Emission Color']); N.t.links.new(s,p.inputs['Emission Strength'])
    # 난간 판(중간 거리): 살 사이로 비친다
    m=bpy.data.materials.new('ap_rail'); M['ap_rail']=m; m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); a=att(N,'c'); d=N.n('ShaderNodeBsdfDiffuse',Color=a.outputs[0]); t=N.n('ShaderNodeBsdfTransparent'); N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeMixShader',i0=.30,i1=t.outputs[0],i2=d.outputs[0]).outputs[0])
    m=bpy.data.materials.new('ap_net'); M['ap_net']=m; m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); a=att(N,'c'); d=N.n('ShaderNodeBsdfDiffuse',Color=a.outputs[0]); t=N.n('ShaderNodeBsdfTransparent'); N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeMixShader',i0=.16,i1=t.outputs[0],i2=d.outputs[0]).outputs[0])
    # 등 아래 바닥에 고인 빛: 조명을 늘리지 않고(잡음 없음) 밤에만 보이는 얇은 면
    m7=bpy.data.materials.new('ap_pool'); M['ap_pool']=m7; m7.use_nodes=True; T=m7.node_tree; T.nodes.clear(); N=NT(T); o=N.n('ShaderNodeVectorMath',{'operation':'MULTIPLY'},i0=N.n('ShaderNodeTexCoord').outputs['Object'],i1=(1,1,0)); r=N.n('ShaderNodeVectorMath',{'operation':'LENGTH'},i0=o.outputs[0]).outputs['Value']; q=N.math('EXPONENT',N.math('MULTIPLY',N.math('MULTIPLY',r,r),-.14)); q=N.math('MAXIMUM',N.math('SUBTRACT',q,.03),0); e=N.n('ShaderNodeEmission',Color=N.n('ShaderNodeObjectInfo').outputs['Color'],Strength=N.math('MULTIPLY',q,.17)); N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeAddShader',i0=e.outputs[0],i1=N.n('ShaderNodeBsdfTransparent').outputs[0]).outputs[0]); m7.cycles.emission_sampling='NONE'
    # 옥상, 간판, 등, 비닐, 바닥
    m=mat('ap_roof','#ffffff',.85); N,p=nt(m); a=att(N,'c'); P=N.n('ShaderNodeNewGeometry').outputs['Position']; N.t.links.new(vm(N,'MULTIPLY',vm(N,'MULTIPLY',a.outputs[0],N.ramp(N.noise(P,.35,5.,.65),[(.28,.72),(.5,1.),(.75,1.14)])),N.ramp(N.noise(P,3.,3.,.6),[(.3,.92),(.7,1.06)])),p.inputs['Base Color']); N.t.links.new(N.ramp(N.noise(P,.22,3.),[(.35,.45),(.6,.9)]),p.inputs['Roughness'])
    m4=mat('ap_sign','#ffffff',.35); N,p=nt(m4); a=att(N,'c'); N.t.links.new(a.outputs[0],p.inputs['Base Color']); N.t.links.new(a.outputs[0],p.inputs['Emission Color']); N.t.links.new(N.n('ShaderNodeSeparateXYZ',i0=att(N,'w').outputs[1]).outputs[2],p.inputs['Emission Strength'])
    m=mat('ap_pv','#3a3f4a',.24,.0,spec=.35); N,p=nt(m); w_=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]).outputs; ln=lambda a,k,w:N.math('GREATER_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',N.math('MULTIPLY',a,k)),.5)),.5-w); ce=N.math('MAXIMUM',ln(w_[0],1.,.02),ln(w_[1],1.,.02)); fm=N.math('MAXIMUM',ln(w_[0],1/6,.012),ln(w_[1],1/12,.008)); N.t.links.new(N.mix(fm,N.mix(ce,N.mix(N.n('ShaderNodeNewGeometry').outputs['Random Per Island'],hexc('#2c313b'),hexc('#3c424d')),hexc('#4d545d')),hexc('#8a8f94')),p.inputs['Base Color'])      # 바깥 건물의 태양광: 채도를 낮춘 짙은 회색
    m5=mat('ap_lamp','#fff3e0',.5,emit=7); m6=mat('ap_red','#ff2a18',.4,emit=14)
    m=mat('ap_vinyl','#e9eef0',.32,trans=0); N,p=nt(m); P=N.n('ShaderNodeNewGeometry').outputs['Position']; N.t.links.new(N.ramp(N.noise(P,.5,4.),[(.3,'#b9c2c2'),(.7,'#eef2f2')]),p.inputs['Base Color'])
    for q in(m0 for m0 in(M['ap_room'],m2,m3,m4,m5,m6)): q.cycles.emission_sampling='NONE'
    m=mat('ap_pave','#ffffff',.85); N,p=nt(m); a=att(N,'c'); P=N.n('ShaderNodeNewGeometry').outputs['Position']; t=N.n('ShaderNodeTexBrick',Vector=N.n('ShaderNodeVectorRotate',{'rotation_type':'Z_AXIS'},Vector=P,Angle=.62).outputs[0],Scale=1.,Color1=(1.06,1.05,1.04,1),Color2=(.90,.90,.91,1),Mortar=(.62,.60,.57,1),**{'Mortar Size':.012,'Brick Width':.6,'Row Height':.3}); N.t.links.new(vm(N,'MULTIPLY',vm(N,'MULTIPLY',a.outputs[0],t.outputs[0]),N.ramp(N.noise(P,.45,5.,.62),[(.28,.80),(.5,1.),(.74,1.10)])),p.inputs['Base Color'])
    m=mat('ap_rub','#ffffff',.9); N,p=nt(m); a=att(N,'c'); P=N.n('ShaderNodeNewGeometry').outputs['Position']; N.t.links.new(vm(N,'MULTIPLY',vm(N,'MULTIPLY',a.outputs[0],N.ramp(N.noise(P,60.,2.),[(.3,.8),(.7,1.15)])),N.ramp(N.noise(P,.5,4.),[(.3,.86),(.7,1.06)])),p.inputs['Base Color'])
    m=mat('ap_sand','#ffffff',.95); N,p=nt(m); a=att(N,'c'); P=N.n('ShaderNodeNewGeometry').outputs['Position']; N.t.links.new(vm(N,'MULTIPLY',vm(N,'MULTIPLY',a.outputs[0],N.ramp(N.noise(P,.12,6.,.66),[(.3,.74),(.5,1.),(.72,1.16)])),N.ramp(N.noise(P,9.,3.,.7),[(.3,.88),(.7,1.1)])),p.inputs['Base Color'])
    m=bpy.data.materials.new('ap_canopy'); M['ap_canopy']=m; m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); d=N.n('ShaderNodeBsdfPrincipled',Base_Color=(.42,.50,.53,1),Roughness=.2); t=N.n('ShaderNodeBsdfTransparent',Color=(.75,.85,.88,1)); N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeMixShader',i0=.45,i1=t.outputs[0],i2=d.outputs[0]).outputs[0])
# ================================================================ 외곽선 읽기
class E_:
    def __init__(s,a,b,i): s.p0=np.array(a,float); s.p1=np.array(b,float); v=s.p1-s.p0; s.L=float(np.hypot(*v)); s.d=v/max(s.L,1e-9); s.n=np.array([s.d[1],-s.d[0]]); s.i=i; s.k='notch'; s.S=-s.n[1]; s.mid=(s.p0+s.p1)/2; s.opp=None; s.th=99.
def clean(P,tol=.35):
    """한 줄로 놓인 점과 아주 짧은 변을 없앤다"""
    P=[np.array(p,float) for p in P]; ch=True
    while ch and len(P)>4:
        ch=False
        for i in range(len(P)):
            a,b,c=P[i-1],P[i],P[(i+1)%len(P)]; u,v=b-a,c-b; lu,lv=np.hypot(*u),np.hypot(*v)
            if lu<tol or lv<1e-6 or abs(u[0]*v[1]-u[1]*v[0])/max(lu*lv,1e-9)<.03 and u@v>0: P.pop(i); ch=True; break
    return P
def inside(P,x,y):
    c=False; n=len(P)
    for i in range(n):
        (x0,y0),(x1,y1)=P[i],P[(i+1)%n]
        if (y0>y)!=(y1>y) and x<(x1-x0)*(y-y0)/(y1-y0)+x0: c=not c
    return c
def inside_np(P,X,Y):
    c=np.zeros(X.shape,bool); n=len(P)
    for i in range(n):
        (x0,y0),(x1,y1)=P[i],P[(i+1)%n]
        if y0!=y1: c^=((y0>Y)!=(y1>Y))&(X<(x1-x0)*(Y-y0)/(y1-y0)+x0)
    return c
def edges(P):
    """변마다 성격을 정한다: 마주 보는 나란한 변과의 거리가 건물 두께다. 두께보다 긴 변이 긴 면, 그 가운데 더 남쪽을 보는 것이 거실 쪽"""
    n=len(P); EE=[E_(P[i],P[(i+1)%n],i) for i in range(n)]; L=sorted((e.L for e in EE),reverse=True); tower=n==4 and L[0]/L[-1]<1.45 and L[-1]>13
    for i,e in enumerate(EE): e.az=2 if i==n-1 and i%2==0 else i%2; a,c=EE[i-1],EE[(i+1)%n]; e.c0=a.d[0]*e.d[1]-a.d[1]*e.d[0]>.2; e.c1=e.d[0]*c.d[1]-e.d[1]*c.d[0]>.2
    for e in EE:
        for g in EE:
            if g is e or e.n@g.n>-.9 or min(e.L,g.L)<4: continue
            t=-(g.mid-e.p0)@e.n; a,b=sorted(((g.p0-e.p0)@e.d,(g.p1-e.p0)@e.d)); ov=min(b,e.L)-max(a,0)
            if t>5 and ov>min(e.L,g.L)*.35 and t<e.th: e.th=t; e.opp=g
    for e in EE:
        if tower: e.k='front' if e.S>.25 else 'back'
        elif e.L<4.2: e.k='notch'
        elif e.L>e.th*1.12 or(e.th>=28 and e.L>15.5) or(e.opp is None and e.L>9): e.k='front' if e.S>(e.opp.S if e.opp is not None and e.th<30 else .2) else 'back'
        elif e.L>e.th*.55 or e.L>7: e.k='side'
        else: e.k='front' if e.S>.35 else 'back' if e.L>5 else 'notch'
    return EE
# ================================================================ 색 배합: 단지마다 하나. 흰색·따뜻한 회색 바탕에 짙은 회색, 갈색 포인트
STY=[dict(main='#dedbd3',top='#8f8b85',a1='#a39d94',a2='#55565a',a3='#8f6f5c',stone='#b3a794',fr='#3c4044',rail='split'),
     dict(main='#d9d9d6',top='#6e7073',a1='#b0aca4',a2='#46494d',a3='#7e6857',stone='#a8a297',fr='#c9cbca',rail='rail'),
     dict(main='#e2dacb',top='#a08a74',a1='#c0ae98',a2='#6d5a4b',a3='#8b8f8f',stone='#b7a58b',fr='#4a4745',rail='rail'),
     dict(main='#d4d6d6',top='#59626a',a1='#9ea5a8',a2='#3f474f',a3='#77919a',stone='#9d9b96',fr='#33383c',rail='split'),
     dict(main='#e4e1da',top='#b9b2a6',a1='#c9c2b6',a2='#7b7469',a3='#949c8c',stone='#aea595',fr='#d3d2cd',rail='rail')]
S1={1162733700+k for k in(*range(21,26),27,*range(29,40))}; S2={1162734600+k for k in range(98,112)}; S9={1532471540,1162680390,1162680389,1162680384,1532471539,625200989,1162680385,1162680387,1162680386,625204573,1532471541,1162680382,1162680381}      # 단지 옆 흰 아파트 17개 동, 산 밑 14개 동, 국토연구원 옆 13개 동
SHOP1={1162733726,1162733728,1162733740}                                                       # 흰 아파트의 도로변 2층 상가
WHITE=dict(main='#e6e8e8',top='#e6e8e8',a1='#d9dcde',a2='#4a4e53',a3='#d9dcde',stone='#a9abaa',fr='#2e3134',rail='split',sd='#d9dcdd',pc='#e6e8e8',ac='#60656a',capc='#dfe1e1',swin=True,band=False,bdark=False,crown=False,cap=1)
TWO={1162733721:((-1,.3),.5,13,15),1162733723:((-1,0),.45,26,22),1162733725:((-1,-1),.48,12,14),1162733730:((-1,0),.5,22,16),
     1532471540:((-1,0),.42,24,12),625200989:((-1,0),.5,29,24),1162680385:((-1,0),.5,28,24),1162680387:((-1,0),.5,22,17),625204573:((-1,0),.5,29,22),1162680382:((-1,0),.5,24,16),1162680381:((-1,-1),.5,28,13)}      # 한 동이 두 높이: (먼저 쪽 방향, 그쪽 길이 비율, 그쪽 층수, 나머지 층수)
def base(b):
    """1층 바닥 높이: 땅이 기울었으면 높은 쪽에 가깝게(낮은 쪽은 기단이 드러난다)"""
    if 'z' in b: return b['z']                                                # 둘로 나눈 동은 한 바닥
    z=sorted(D.h(*p) for p in b['p']); return z[int(len(z)*.7)]+.12
def lod(b):
    """단지, 주변 연구원(세 곳이 모인 자리, KDI)과의 거리로 정한다"""
    c=b['c']; q=lambda x,y:math.hypot(c[0]-x,c[1]-y); d=min(q(0,0)-0,q(-290,-320)+150,q(461,-1520)+170,q(90,-223)+150); return 0 if d<400 else 1 if d<900 else 2
# ================================================================ 칸 그리기 (x 는 변의 시작에서 오른쪽으로)
ROOMC=[('#cfc9bd','#8d6f52'),('#d9d6cf','#a78a68'),('#c2bdb2','#6f5a48'),('#d5cbb8','#94795c'),('#bfc3c2','#8a7a68')]; CURT=['#e8e4da','#d8d3c8','#c7c2b8','#ece9e2','#b9b3a8','#a9aaa8','#d9cdb9']
PL={'L':.46,'B':.26,'K':.36,'U':.08,'S':.92,'D':.12,'H':.95,'off':.34,'shop':.86,'cls':.10,'cor':.5}      # 방 종류별 불 켜질 확률
def hole(q,x0,x1,z0,z1,y,a,b,c,d,col,rv=.16,rc=None):
    """구멍 난 벽과 창 옆면"""
    q.pane(x0,x1,z0,c,y,'ap_wall',col); q.pane(x0,x1,d,z1,y,'ap_wall',col); q.pane(x0,a,c,d,y,'ap_wall',col); q.pane(b,x1,c,d,y,'ap_wall',col); rc=rc or col
    if rv: q.q4((a,y,c),(b,y,c),(b,y-rv,c),(a,y-rv,c),'ap_wall',rc); q.q4((a,y-rv,d),(b,y-rv,d),(b,y,d),(a,y,d),'ap_wall',rc); q.q4((a,y,c),(a,y-rv,c),(a,y-rv,d),(a,y,d),'ap_wall',rc); q.q4((b,y-rv,c),(b,y,c),(b,y,d),(b,y-rv,d),'ap_wall',rc)
def room(q,a,b,c,d,y,r,k,lo,dep=3.4,ceil=2.45,g='ap_room'):
    """유리 뒤의 방: 상자 다섯 면 + 커튼. lo=1 은 뒤판만"""
    i=r.random(); W=lambda e:(i,PL[k],e); wl,fl=ROOMC[r.randrange(5)]; wl=C_(wl); fl=C_(fl); x0,x1=a-.35,b+.35; z0,z1=min(.02,c-.05) if c<1.5 else c-.05,max(ceil,d+.03); cd=y-.22; l0,l1=q.lim; m0,m1=max(x0,l0),min(x1,l1); far_=m1-m0<.5
    if not far_: x0,x1=m0,m1
    if lo==0 and not far_:
        q.q4((x0,y-dep,z0),(x1,y-dep,z0),(x1,y-dep,z1),(x0,y-dep,z1),g,wl,W(.62)); q.q4((x0,y-.02,z0),(x0,y-dep,z0),(x0,y-dep,z1),(x0,y-.02,z1),g,wl,W(.5)); q.q4((x1,y-dep,z0),(x1,y-.02,z0),(x1,y-.02,z1),(x1,y-dep,z1),g,wl,W(.5)); q.q4((x0,y-.02,z0),(x1,y-.02,z0),(x1,y-dep,z0),(x0,y-dep,z0),g,fl,W(.55)); q.q4((x0,y-dep,z1),(x1,y-dep,z1),(x1,y-.02,z1),(x0,y-.02,z1),g,C_('#e9e7e2'),W(.75))
        m=(x0+x1)/2; q.q4((m-.55,y-dep*.62,z1-.05),(m+.55,y-dep*.62,z1-.05),(m+.55,y-dep*.36,z1-.05),(m-.55,y-dep*.36,z1-.05),g,C_('#ffffff'),W(2.6))
        if k in'LB' and r.random()<.75: h=r.uniform(.7,1.9); u=r.uniform(x0+.1,x1-1.3); v=r.uniform(.8,1.9); q.box(u,min(u+v,x1),y-dep+.01,y-dep+.6,z0,z0+h,g,C_(r.choice(['#5a4637','#8a7660','#d8d4cc','#3a3c40','#7b5f49'])),'flrt',W(.34))
    else: q.pane(max(a-.05,min(l0*.42,b-.3)),min(b+.05,max(l1+(b+.05-l1)*.0+.75 if l1<1e8 and b>l1 else 1e9,a+.3)),c-.02,d+.02,y-.9 if lo else y-.5,g,wl,W(.6))
    if k in'LBK':                                                      # 커튼·블라인드
        t=r.random(); cc=C_(r.choice(CURT)); w=b-a
        if k=='L' and t<.62:
            u=r.uniform(.10,.26)*w; v=r.uniform(.0,.30)*w; q.pane(a-.02,a+u,z0,d+.02,cd,'ap_curt',cc,W(.62)); q.pane(b-v,b+.02,z0,d+.02,cd,'ap_curt',cc,W(.62))
        elif t<.80 and k!='L' or t<.72: h=d-(d-c)*r.choice([.25,.4,.55,.75,1.]); q.pane(a-.02,b+.02,h,d+.02,cd,'ap_curt',cc,W(.72))
        elif t<.93: q.pane(a-.02,b+.02,z0,d+.02,cd,'ap_curt',cc,W(.72))
def win(q,a,b,c,d,y,cols,fc,lo,r,k,tr=None,glass='ap_glass',fw=.055,dep=3.4,rm=True,sash=True,ceil=2.45):
    """창: y=바깥 틀 면. cols 짝, tr 가로대 높이"""
    g=y-.07
    if lo==0:
        q.box(a,a+fw,g-.04,y,c,d,'ap_metal',fc,'fr'); q.box(b-fw,b,g-.04,y,c,d,'ap_metal',fc,'fl'); q.box(a+fw,b-fw,g-.04,y,c,c+fw,'ap_metal',fc,'ft'); q.box(a+fw,b-fw,g-.04,y,d-fw,d,'ap_metal',fc,'fb')
        X=[a+fw+(b-a-2*fw)*i/cols for i in range(cols+1)]
        for i in range(1,cols): o=.018 if sash and i%2 else 0.; q.box(X[i]-.032,X[i]+.032,g-.04,y-.012-o,c+fw,d-fw,'ap_metal',fc,'flr')
        if tr: q.box(a+fw,b-fw,g-.04,y-.006,tr-.03,tr+.03,'ap_metal',fc,'ftb')
        for i in range(cols):
            for z0,z1 in(((c+fw,tr-.03),(tr+.03,d-fw)) if tr else((c+fw,d-fw),)):
                o=-.03 if sash and i%2 else 0.; q.pane(X[i]+(.032 if i else 0),X[i+1]-(.032 if i<cols-1 else 0),z0,z1,g+o,glass)
    else:
        q.pane(a,b,c,d,g,glass); f=fw*1.1; q.pane(a,b,c,c+f,y,'ap_metal',fc); q.pane(a,b,d-f,d,y,'ap_metal',fc); q.pane(a,a+f,c+f,d-f,y,'ap_metal',fc); q.pane(b-f,b,c+f,d-f,y,'ap_metal',fc)
        for i in range(1,cols): x=a+(b-a)*i/cols; q.pane(x-.035,x+.035,c+f,d-f,y-.01,'ap_metal',fc)
        if tr: q.pane(a+f,b-f,tr-.035,tr+.035,y-.008,'ap_metal',fc)
    if rm: room(q,a,b,c,d,g-.02,r,k,lo,dep,ceil)
def louver(q,a,b,c,d,y,col,lo):
    """실외기실 루버창"""
    if lo==0:
        q.pane(a,b,c,d,y-.16,'ap_metal',C_('#0c0d0e'))
        n=int((d-c)/.12)
        for i in range(n): z=c+(d-c)*(i+.5)/n; q.q4((a,y-.02,z-.045),(b,y-.02,z-.045),(b,y-.10,z+.05),(a,y-.10,z+.05),'ap_metal',col)
        for x in((a,a+.05),(b-.05,b)): q.box(*x,y-.12,y,c,d,'ap_metal',col,'flr')
        q.box(a,b,y-.12,y,d-.05,d,'ap_metal',col,'fb'); q.box(a,b,y-.12,y,c,c+.05,'ap_metal',col,'ft')
    else: q.pane(a,b,c,d,y-.06,'ap_louv',col)
def rail(q,a,b,y,z0,z1,col,lo):
    """밖에 붙은 난간(살 11 cm)"""
    q.box(a-.04,b+.04,y,y+.05,z1-.045,z1,'ap_metal',col,'ftb'); q.box(a-.04,b+.04,y+.005,y+.045,z0,z0+.035,'ap_metal',col,'ftb')
    if lo==0:
        n=max(2,int((b-a)/.115))
        for i in range(n+1): x=a+(b-a)*i/n; q.box(x-.009,x+.009,y+.014,y+.034,z0+.035,z1-.045,'ap_metal',col,'flr')
    else: q.pane(a,b,z0,z1,y+.025,'ap_rail',col)
# 칸: (종류, 폭). 앞면 한 세대 = 안방·거실·실외기실·방·방
U4=[('B',.245),('L',.315),('A',.075),('B',.185),('B',.18)]; U3=[('L',.42),('A',.10),('B',.24),('B',.24)]; U2=[('L',.60),('B',.40)]
def lay_front(L,r,w=14.2):
    """앞면을 세대로 나눈다 → [(종류,x0,x1)]. 이웃한 세대는 거울처럼 뒤집힌다. 세대 사이는 기둥(P)"""
    if L<5.2: return [('B',0,L)]
    if L<8.6: return [('L',0,L*.62),('B',L*.62,L)]
    n=max(1,round(L/w)); u=L/n; pat=U4 if u>12.4 else U3 if u>9.4 else U2; o=[]; pw=.42
    for i in range(n):
        x=i*u+(pw/2 if i else 0); W=u-(pw/2 if i else 0)-(pw/2 if i<n-1 else 0)
        for k,f in(pat if i%2==0 else pat[::-1]): o.append((k,x,x+W*f)); x+=W*f
        if i<n-1: o.append(('P',x,x+pw))
    return o
def lay_back(L,r,w=14.2,flip=False):
    """북쪽 면: 두 세대마다 가운데에 계단실·승강기(C). 부엌(K), 다용도실(U), 작은 창(b), 방(N)"""
    if L<5.2: return [('K',0,L)]
    if L<9: return [('N',0,L*.5),('K',L*.5,L)]
    n=max(1,round(L/w)); u=L/n; o=[]; core=min(6.4,u*.45)
    x=0; i=0
    while i<n:
        if i+1<n: W=2*u; o+=[('N',x,x+u-core/2-4.0),('U',x+u-core/2-4.0,x+u-core/2-2.6),('K',x+u-core/2-2.6,x+u-core/2),('C',x+u-core/2,x+u+core/2),('K',x+u+core/2,x+u+core/2+2.6),('U',x+u+core/2+2.6,x+u+core/2+4.0),('N',x+u+core/2+4.0,x+W)]; x+=W; i+=2
        else: c=min(core,u*.4); o+=[('C',x,x+c),('K',x+c,x+c+(u-c)*.32),('U',x+c+(u-c)*.32,x+c+(u-c)*.50),('N',x+c+(u-c)*.50,x+u)]; x+=u; i+=1
    return o
def layout(e,r):
    if e.k=='front': return lay_front(e.L,r)
    if e.k=='back': return lay_back(e.L,r)
    return [('S' if e.k=='side' else 'W',0,e.L)]
RY={'L':0.,'B':-.32,'A':-.32,'P':.30,'N':0.,'K':0.,'U':-.12,'C':.22,'S':0.,'W':0.}                # 칸마다 벽이 들고 난 정도
def openings(k,a,b,st):
    """칸 → 창 구멍 (x0,x1,z0,z1). 먼 건물도 이것을 쓴다"""
    w=b-a; m=(a+b)/2; lo_=.12 if st['rail']=='rail' else .30
    if k=='L': return (a+.22,b-.22,lo_,2.52)
    if k=='B': h=min(w/2-.35,1.45); return (m-h,m+h,.42 if st['rail']=='split' else .86,2.46)
    if k=='A': return (a+.12,b-.12,.42,2.46)
    if k=='N': h=min(w/2-.5,1.05); return (m-h,m+h,.95,2.40)
    if k=='K': h=min(w/2-.35,.72); return (m-h,m+h,1.12,2.32)
    if k=='U': h=min(w/2-.22,.5); return (m-h,m+h,.95,2.40)
    if k=='C': return (a+.55,a+1.85,1.72,2.95)
    return None
def unit_bay(q,k,a,b,st,lo,r,H=FA,g0=False):
    """아파트 한 칸"""
    y=RY[k]; fc=C_(st['fr']); acc=C_(st['a1']); dk=C_(st['a2']); o=openings(k,a,b,st); wc={'L':MAIN,'B':MAIN,'A':C_(st['ac']) if 'ac' in st else dk,'P':C_(st['pc']) if 'pc' in st else dk,'C':acc}.get(k,MAIN)
    if k=='B' and st.get('bdark'): wc=acc
    if k in'PW': q.box(a,b,-.4,y,0,H,'ap_wall',wc,'flr') if k=='P' else q.pane(a,b,0,H,0,'ap_wall',wc); return
    if k=='S': return side(q,a,b,st,lo,r,H)
    x0,x1,z0,z1=o; hole(q,a,b,0,H,y,x0,x1,z0,z1,wc,.17 if lo==0 else .15)
    if y!=0: q.q4((a,0,0),(a,y,0),(a,y,H),(a,0,H),'ap_wall',wc) if y<0 else q.q4((a,0,0),(a,y,0),(a,y,H),(a,0,H),'ap_wall',wc); q.q4((b,y,0),(b,0,0),(b,0,H),(b,y,H),'ap_wall',wc)
    yw=y-.10
    if k=='A': louver(q,x0,x1,z0,z1,y-.03,C_(st['fr']),lo); return
    if k=='L':
        n=4 if x1-x0>4.1 else 3 if x1-x0>3. else 2; sp=st['rail']=='split'; win(q,x0,x1,z0,z1,yw,n,fc,lo,r,'L',1.18 if sp else None,sash=not sp)
        if not sp: rail(q,x0-.05,x1+.05,y+.01,.10,1.22,C_(st['a2']),lo)
        if lo<2: q.box(a+.02,b-.02,y,y+.16,-.17,.09,'ap_wall',C_(st['a1']) if st.get('band') else MAIN,'ftblr')            # 바닥판 끝이 살짝 나온 띠
    elif k=='B': win(q,x0,x1,z0,z1,yw,2,fc,lo,r,'B',1.18 if st['rail']=='split' else None); rail(q,x0-.03,x1+.03,y+.01,z0+.06,1.22,C_(st['a2']),lo) if st['rail']=='rail' else None
    elif k=='C':
        win(q,x0,x1,z0,z1,yw,2,fc,lo,r,'S',dep=1.6,ceil=2.97); m=a+(b-a)*.62
        if lo==0: q.box(m-.02,m+.02,y,y+.03,0,H,'ap_wall',dk,'flr')
    else: win(q,x0,x1,z0,z1,yw,2,fc,lo,r,{'N':'B','K':'K','U':'U'}[k])
    if k=='K' and lo<2: q.box(b-.22,b-.15,y,y+.12,0,H,'ap_metal',C_('#c9c6bd'),'flr'); q.box(x1,b-.15,y+.04,y+.09,.55,.60,'ap_metal',C_('#c9c6bd'),'ftb') if lo==0 else None
    if lo==0 and k!='C': q.box(x0-.05,x1+.05,y,y+.045,z0-.05,z0,'ap_wall',MAIN,'ftblr')                                            # 창대
def side(q,a,b,st,lo,r,H=FA):
    """옆벽: 넓은 바탕과 짙은 세로 면, 작은 창 한 줄"""
    sd=C_(st.get('sd',st['a2'])); L=b-a; s=st['side']; w=L*.30; x=a+L*(.12 if s else .58); q.pane(a,x,0,H,0,'ap_wall',MAIN); q.pane(x+w,b,0,H,0,'ap_wall',MAIN)
    q.q4((x,0,0),(x,-.07,0),(x,-.07,H),(x,0,H),'ap_wall',sd); q.q4((x+w,-.07,0),(x+w,0,0),(x+w,0,H),(x+w,-.07,H),'ap_wall',sd)
    if st['swin'] and L>8: m=x+w/2; hole(q,x,x+w,0,H,-.07,m-.38,m+.38,1.0,2.35,sd,.14); win(q,m-.38,m+.38,1.0,2.35,-.15,1,C_(st['fr']),lo,r,'D')
    else: q.pane(x,x+w,0,H,-.07,'ap_wall',sd)
# ================================================================ 1층: 석재, 현관, 필로티
def entrance(q,a,b,st,lo,r,H):
    """공동 현관: 깊이 들어간 자리의 유리문과 앞으로 나온 지붕, 불 켜진 로비"""
    m=(a+b)/2; w=1.9; dk=C_(st['a2']); hole(q,a,b,0,H,.22,m-w,m+w,0.,2.62,MAIN,1.1,MAIN); y=-.88
    q.pane(m-w,m+w,0,2.62,y-3.2,'ap_room',C_('#d9cfc0'),(r.random(),.98,1.0)); q.pane(m-w,m+w,0,2.62,y,'ap_glass'); q.q4((m-w,y,.01),(m+w,y,.01),(m+w,y-3.2,.01),(m-w,y-3.2,.01),'ap_room',C_('#9d958a'),(.3,.98,.6)); q.q4((m-w,y-3.2,2.6),(m+w,y-3.2,2.6),(m+w,y,2.6),(m-w,y,2.6),'ap_room',C_('#f2efe8'),(.3,.98,1.6))
    for x in(m-w,m-.95,m,m+.95,m+w): q.box(x-.03,x+.03,y,y+.05,0,2.62,'ap_metal',dk,'flr')
    q.box(m-w,m+w,y,y+.05,2.15,2.21,'ap_metal',dk,'ftb')
    q.box(m-w-.5,m+w+.5,.22,2.5,2.66,2.92,'ap_wall',dk,'ftblr'); q.pane(m-w-.5,m+w+.5,2.70,2.88,2.505,'ap_metal',C_('#8b8d8e'))
    for x in(m-w-.32,m+w+.32): q.box(x-.12,x+.12,2.1,2.34,0,2.66,'ap_wall',C_(st['stone']),'flrk')
    for x in(m-1.1,m+1.1): q.box(x-.10,x+.10,1.2,1.4,2.645,2.66,'ap_lamp',MAIN,'b')
    q.q4((m-w-.5,2.6,.02),(m+w+.5,2.6,.02),(m+w+.5,.22,.02),(m-w-.5,.22,.02),'ap_roof',C_('#a8a39a'))
def piloti(q,a,b,st,lo,H,dep):
    """뚫린 1층 통로(건물 두께의 절반까지. 반대쪽 변도 같은 자리를 뚫는다)"""
    q.pane(a,b,2.85,H,0,'ap_wall',MAIN); c=C_(st['stone']); q.q4((a,0,0),(a,-dep,0),(a,-dep,2.85),(a,0,2.85),'ap_wall',MAIN); q.q4((b,-dep,0),(b,0,0),(b,0,2.85),(b,-dep,2.85),'ap_wall',MAIN); q.q4((a,-dep,2.85),(b,-dep,2.85),(b,0,2.85),(a,0,2.85),'ap_wall',C_('#cfccc4')); q.q4((a,0,.03),(b,0,.03),(b,-dep,.03),(a,-dep,.03),'ap_roof',C_('#9b958b'))
    n=max(1,round((b-a)/6.5))
    for i in range(n+1): x=min(max(a+(b-a)*i/n,a+.4),b-.4); q.box(x-.4,x+.4,-.8,.02,0,2.85,'ap_wall',MAIN,'fklr')
    for i in range(n): x=a+(b-a)*(i+.5)/n; q.box(x-.5,x+.5,-dep*.5-.08,-dep*.5+.08,2.80,2.85,'ap_lamp',MAIN,'b')
def apron(q,e,w): q.box(-w*.9,e.L+w*.9,.02,w,-7.5,-.05-.018*e.az,'ap_pave',C_('#aca598'),'ftlr')                # 벽 둘레의 포장 띠(모퉁이에서 겹치는 두 장이 같은 높이면 검게 깜빡여 조금씩 낮춘다)
def ground(q,EE,st,lo,r,o,H=FA,zb=0.):
    """1층. 계단실 칸은 현관으로, 한 세대는 필로티로"""
    pil=None; F=[e for e in EE if e.k=='front' and e.L>22 and e.opp is not None and 8<e.th<22]
    if F and st['pil']:
        e=F[0]; n=max(1,round(e.L/14.2)); u=e.L/n; i=0 if st['side'] else n-1; pil=(e,i*u+.2,(i+1)*u-.2); g=e.opp; x0,x1=pil[1:]          # 계단실(현관)은 남기고 그 옆만 뚫는다
        for k,a,b in layout(g,r):
            if k!='C': continue
            t=sorted(((g.p0+g.d*v-e.p0)@e.d) for v in(a-.3,b+.3))
            if t[1]>x0 and t[0]<x1: x0,x1=(x0,t[0]) if t[0]-x0>x1-t[1] else (t[1],x1)
        x0,x1=max(x0,.3),min(x1,e.L-.3); pil=(e,x0,x1) if x1-x0>4. else None
    for e in EE:
        q.edge(e,o); cut=None
        if pil:
            if e is pil[0]: cut=pil[1:]
            elif e is pil[0].opp: g=pil[0]; t=sorted((g.p0+g.d*x-e.p0)@e.d for x in pil[1:]); cut=(max(t[0],.3),min(t[1],e.L-.3))
        for k,a,b in layout(e,r):
            if cut and b>cut[0]+.05 and a<cut[1]-.05:
                for u,v in((a,min(b,cut[0])),(max(a,cut[1]),b)):
                    if v-u>.05: q.pane(u,v,0,H,0,'ap_wall',MAIN)
                continue
            if k=='C':
                entrance(q,a,b,st,lo,r,H); m=(a+b)/2; g=hh(*(e.p0+e.d*m+e.n*6.4))+.14-zb                 # 현관 앞 경사로(단지 길까지)
                w_=e.p0+e.d*m+e.n*2.6; pool(*w_,zb+.03,1.7,(1.,.86,.66)) if lo<2 else None
                q.q4((m-1.7,6.4,g),(m+1.7,6.4,g),(m+1.7,1.25,-.04),(m-1.7,1.25,-.04),'ap_pave',C_('#b0a99c'))
                for x in(m-1.7,m+1.7): u,v=min(x,x+.16*(1 if x>m else -1)),max(x,x+.16*(1 if x>m else -1)); [q.q4((w_,6.4,g-1.5),(w_,1.25,-3.),(w_,1.25,.10),(w_,6.4,g+.14),'ap_wall',MAIN) for w_ in(u,v)]; q.q4((u,6.4,g+.14),(v,6.4,g+.14),(v,1.25,.10),(u,1.25,.10),'ap_wall',MAIN)
                if abs(g)>.45 and lo<2:
                    for x in(m-1.62,m+1.62): q.tube([(x,1.4,1.0),(x,6.3,g+1.)],.025,'ap_metal',C_('#8d9395'),5); [q.tube([(x,y,g*(y-1.25)/5.15),(x,y,g*(y-1.25)/5.15+1.)],.02,'ap_metal',C_('#8d9395'),4) for y in(1.5,3.,4.6,6.2)]
            else: unit_bay(q,k,a,b,st,lo,r,H)
        if cut: piloti(q,*cut,st,lo,H,e.th/2 if e.th<30 else 7)
        q.pane(0,e.L,-8,0,.04,'ap_wall',MAIN); q.q4((0,.04,0),(e.L,.04,0),(e.L,-.4,0),(0,-.4,0),'ap_wall',MAIN); apron(q,e,1.3)                                                  # 기단
# ================================================================ 옥상
def pvrows(P,rot,z,tilt=12,gap=.55,m=1.1,skip=(),need=5,wide=2,inset=.6,rows=99,frac=1.):
    """지붕 모양 안에 태양광 줄을 채운다 → [(가운데 x,y, 길이, 폭)]. rows: 남쪽 가장자리부터 몇 줄, frac: 남쪽에서 지붕 깊이의 몇 할까지"""
    c,s=math.cos(rot),math.sin(rot); A=np.array(P); U=A@np.array([c,s]); V=A@np.array([-s,c]); Pr=list(zip(U,V)); w=wide*2.1*math.cos(math.radians(tilt)); out=[]; v=V.min()+inset+w/2
    while v<V.max()-inset-w/2 and v<V.min()+np.ptp(V)*frac and len({q[5] for q in out})<rows:
        x=np.arange(U.min()+inset+m/2,U.max()-inset,m); ok=np.ones(len(x),bool)
        for dx in(-m/2,m/2):
            for dy in(-w/2,w/2): ok&=inside_np(Pr,x+dx,np.full(len(x),v+dy))
        for X_,Y_,R2 in skip: g=x*c-v*s,x*s+v*c; ok&=np.hypot(g[0]-X_,g[1]-Y_)>R2
        i=0
        while i<len(x):
            if ok[i]:
                j=i
                while j+1<len(x) and ok[j+1]: j+=1
                if j-i+1>=need: u=(x[i]+x[j])/2; out.append((u*c-v*s,u*s+v*c,(j-i+1)*m,w,j-i+1,v))
                i=j+1
            else: i+=1
        v+=w+gap
    return [q[:5] for q in out]
class PV:
    """태양광 면만 모은다(uv 한 칸 = 셀 하나)"""
    def __init__(s): s.P=[]; s.U=[]
    def add(s,x,y,z,L,w,rot,tilt,n,wide):
        c,q=math.cos(rot),math.sin(rot); h=math.tan(math.radians(tilt))*w; f=lambda a,b,e:(x+a*c-b*q,y+a*q+b*c,z+e)      # 낮은 쪽이 -v(앞)
        s.P.append([f(-L/2,-w/2,0),f(L/2,-w/2,0),f(L/2,w/2,h),f(-L/2,w/2,h)]); s.U.append([(0,0),(n*6,0),(n*6,wide*12),(0,wide*12)])
    def mesh(s,name):
        me=bpy.data.meshes.new(name); n=len(s.P); me.vertices.add(n*4); me.vertices.foreach_set('co',np.array(s.P,'f4').ravel()); me.loops.add(n*4); me.loops.foreach_set('vertex_index',np.arange(n*4,dtype='i4')); me.polygons.add(n); me.polygons.foreach_set('loop_start',np.arange(0,n*4,4)); me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.array(s.U,'f4').ravel()); me.materials.append(M['ap_pv']); me.polygons.foreach_set('use_smooth',np.zeros(n,bool)); me.update(calc_edges=True); return me
def ventcap(q,x,y,z,h=.9,col='#b9bcbd'): q.cyl(x,y,z,z+h,.11,'ap_metal',C_(col),8); q.cyl(x,y,z+h,z+h+.22,.20,'ap_metal',C_(col),8,.13)
def acunit(q,x,y,z,r):
    """실외기: 상자, 팬 구멍 테두리"""
    w=r.choice([.95,1.2,1.7]); q.box(x-w/2,x+w/2,y-.4,y+.4,z+.12,z+1.55,'ap_metal',C_('#cfcfca'),'fklrt'); [q.cyl(x+u,y,z+1.55,z+1.63,.30,'ap_metal',C_('#3a3d3f'),10) for u in((0,) if w<1.4 else(-.42,.42))]
def roof(q,pv,P,EE,o,z,st,lo,r,kind='apt',num=None):
    """옥상: 난간벽과 갓돌, 방수면, 옥탑, 태양광, 환기구, 피뢰침. 좌표는 건물 가운데(o) 기준"""
    L=[(p[0]-o[0],p[1]-o[1]) for p in P]; ph=1.25 if kind=='apt' else 1.1; wc=C_(st['top']) if kind=='apt' else C_(st['main']); rc=C_(st['roof']); q.poly(L,z+.04,'ap_roof',rc)
    if lo<2: q.poly(L,z-.02,'ap_wall',C_('#b5b2ab'),down=True)
    for e in EE:
        q.at(e.p0-o,e.d,e.n,z); q.box(0,e.L,-.2,.03,-.02,ph-.06,'ap_wall',wc,'fk'); q.box(-.04,e.L+.04,-.25,.08,ph-.06,ph,'ap_metal',C_(st.get('capc',st['a2'])),'fktb')
    F=max((e for e in EE if e.k=='front'),key=lambda e:e.L,default=max(EE,key=lambda e:e.L)); rot=math.atan2(F.d[1],F.d[0]); skip=[]; top=z
    if kind=='apt':
        cores=[]
        for e in EE:                                                                # 계단실 자리마다 옥탑(승강기 기계실, 물탱크)
            if e.k!='back': continue
            for k,a,b in layout(e,r):
                if k=='C' and b-a>3: cores.append((e,(a+b)/2,b-a))
        if st.get('attic'): attic(q,pv,L,F,rot,z,st,lo,r); cores=[] if st['attic']!='flat' else cores[:2]
        elif not cores: B=max(EE,key=lambda e:-e.S*e.L); cores=[(B,B.L/2,min(6,B.L*.5))]
        for i,(e,s,w) in enumerate(cores[:4]):
            dep=min(7.2,max(e.th if e.th<40 else 12,8)*.55); w=w+r.uniform(-.2,1.4); h=r.choice([4.4,5.2,5.8]) if i==0 else r.choice([3.1,3.6,4.4]); q.at(e.p0-o,e.d,e.n,z); q.box(s-w/2,s+w/2,-dep-.6,-.35,0,h,'ap_wall',wc if i%2 else C_(st['a1']),'fklr'); q.box(s-w/2-.12,s+w/2+.12,-dep-.72,-.23,h,h+.28,'ap_wall',C_(st.get('capc',st['a2'])),'fklrtb'); sh=st.get('shed') and i==0
            if sh: shedroof(q,pv,e,o,s,w,dep,z+h+.28,C_(st['a1']))
            if lo<2:
                q.box(s-w/2+.7,s-w/2+1.7,-dep-.64,-dep-.6,.1,2.2,'ap_metal',C_('#6d7173'),'k'); q.box(s+.4,s+w/2-.5,-dep-.63,-dep-.6,1.6,2.6,'ap_louv',C_('#8c9092'),'k')
                if i==0 and not sh: q.box(s-w/2+.5,s+w/2-.8,-dep+.2,-2.,h+.28,h+1.9,'ap_wall',C_('#d5d3cc'),'fklrt'); top=z+h+1.9                    # 물탱크
                if not sh: [ventcap(q,s-w/2+.5+u*.7,-1.0,h+.28,.6) for u in range(3)]
            c=e.p0-o+e.d*s-e.n*(dep/2+.5); skip.append((*c,max(w,dep)*.62)); q.at(c,e.d,e.n,z+h+.28); q.tube([(w*.4,0,0),(w*.4,0,5.2)],.035,'ap_metal',C_('#9aa0a3'),4)              # 피뢰침
            if i==0 and lo<2: q.tube([(-w*.3,.6,0),(-w*.3,.6,2.6)],.03,'ap_metal',C_('#8b9093'),4); [q.tube([(-w*.3-.5,.6,2.6-.35*j),(-w*.3+.5,.6,2.6-.35*j)],.015,'ap_metal',C_('#a7abad'),3) for j in range(3)]
        if st['pv']:
            zz=z+(1.5 if st['pv']==2 else .55)                                  # 2: 남쪽 난간을 따라 한 줄, 1: 남쪽 일부
            for x,y,l,w,n in pvrows(L,rot,z,skip=skip,inset=.15 if st['pv']==2 else 1.0,gap=.4 if st['pv']==2 else 1.5,rows=1 if st['pv']==2 else 99,frac=1. if st['pv']==2 else .42):
                if st['pv']==1 and r.random()<.12: continue
                pv.add(x,y,zz,l,w,rot,12,n,2); q.turn(x,y,rot,zz); h=math.tan(math.radians(12))*w
                q.q4((-l/2,w/2,-.05),(-l/2,-w/2,h-.05),(l/2,-w/2,h-.05),(l/2,w/2,-.05),'ap_metal',C_('#7d8284'))
                if lo<2:
                    k=max(2,int(l/5.5)+1)
                    for i in range(k):
                        u=-l/2+.4+(l-.8)*i/(k-1); [q.box(u-.05,u+.05,v-.05,v+.05,z-zz,e_-.05,'ap_metal',C_('#8b9092'),'fklr') for v,e_ in((w*.36,h*.14),(-w*.36,h*.86))]
        if lo<2:
            q.turn(0,0,rot,z)
            for i in range(int(F.L/4.6)):                                              # 환기구 줄
                p=F.p0-o+F.d*(2.+i*4.6)-F.n*(F.th*.5 if F.th<40 else 6)
                if inside(L,*p) and all(math.hypot(p[0]-a,p[1]-b)>w for a,b,w in skip): q.at(p,F.d,F.n,z); q.box(-.35,.35,-.35,.35,0,.55,'ap_wall',C_('#c2bfb8'),'fklrt'); ventcap(q,-.12,0,.55,.45); ventcap(q,.16,.1,.55,.35)
        if st.get('crown') and lo<2 and F.L>18:                                        # 옥상 장식 틀
            q.at(F.p0-o,F.d,F.n,z); n=max(2,round(F.L/7)); ac=C_(st.get('crc',st['a2'])); [q.box(x-.22,x+.22,-1.9,-.3,0,4.2,'ap_wall',ac,'fklr') for x in np.linspace(.3,F.L-.3,n+1)]; q.box(0,F.L,-2.1,.25,4.2,4.62,'ap_wall',ac,'fklrtb')
        if st.get('latt') and lo<2 and F.L>14: lattice(q,F,o,z,C_(st['crc']))
        if st.get('cap') in(0,2):                                                       # 옥상 난간 아래 간접 조명 선
            for e in EE:
                if e.L>6: q.at(e.p0-o,e.d,e.n,z); q.box(.2,e.L-.2,.03,.10,-.10,-.02,'ap_sign',C_('#ffe0b4'),'fb',(0,0,2.6))
        if num and num>21:
            for e in EE:
                if e.L>8 and e.k in('side','front'): q.at(e.p0-o,e.d,e.n,z+ph); q.box(.1,.32,-.24,-.02,0,.26,'ap_red',MAIN,'fklrt')
    else:
        A=np.array(L); ar=abs(sum(L[i][0]*L[(i+1)%len(L)][1]-L[(i+1)%len(L)][0]*L[i][1] for i in range(len(L)))/2); c=A.mean(0); c=c if inside(L,*c) else np.mean([A.mean(0),F.p0-o+F.d*F.L/2-F.n*8],0); w=min(math.sqrt(ar)*.32,11); d=w*r.uniform(.55,.8); h=r.choice([3.4,4.2,4.8]); q.turn(*c,rot,z); q.box(-w/2,w/2,-d/2,d/2,0,h,'ap_wall',C_(st['a1']),'fklr'); q.box(-w/2-.1,w/2+.1,-d/2-.1,d/2+.1,h,h+.25,'ap_wall',C_(st['a2']),'fklrtb'); skip.append((*c,max(w,d)*.66))
        if lo<2:
            q.box(-w/2+.6,-w/2+1.6,d/2,d/2+.04,.1,2.2,'ap_metal',C_('#6d7173'),'f'); q.box(0,w/2-.8,d/2,d/2+.03,1.5,2.7,'ap_louv',C_('#8c9092'),'f')
            for i in range(int(min(ar/70,16))):                                        # 실외기 무리
                p=c+np.array([math.cos(rot),math.sin(rot)])*(w/2+1.5+(i%4)*1.9)+np.array([-math.sin(rot),math.cos(rot)])*(-d/2+(i//4)*1.5)
                if inside(L,*p): q.turn(*p,rot,z); acunit(q,0,0,.05,r)
            skip.append((*(c+np.array([math.cos(rot),math.sin(rot)])*(w/2+4.2)),4.6))
        if st['pv']:
            for x,y,l,w_,n in pvrows(L,rot,z,skip=skip,inset=1.1,gap=st.get('pgap',1.4),need=4,frac=st.get('pfr',1.)):
                pv.add(x,y,z+(.5 if kind!='shop' else 1.6),l,w_,rot,12,n,2)
                q.turn(x,y,rot,z); hh=math.tan(math.radians(12))*w_; zz=.5 if kind!='shop' else 1.6; q.q4((-l/2,w_/2,zz-.05),(-l/2,-w_/2,zz+hh-.05),(l/2,-w_/2,zz+hh-.05),(l/2,w_/2,zz-.05),'ap_metal',C_('#7d8284'))
                if lo<2: [q.box(u-.04,u+.04,v-.04,v+.04,0,e_,'ap_metal',C_('#8b9092'),'fklr') for u in np.linspace(-l/2+.4,l/2-.4,max(2,int(l/5)+1)) for v,e_ in((w_*.36,zz+hh*.12),(-w_*.36,zz+hh*.84))]
        if st.get('garden'): deck(q,L,rot,z,skip,st.get('pfr',0.) if st['pv'] else 0.,lo,r)
    return top
def shedroof(q,pv,e,o,s,w,dep,z,wc):
    """계단탑 위의 비스듬한 지붕(남쪽이 낮다)과 태양광"""
    a,b,y0,y1,h=s-w/2-.12,s+w/2+.12,-dep-.72,-.23,3.1; q.at(e.p0-o,e.d,e.n,z); q.q4((a,y1,0),(b,y1,0),(b,y1,h),(a,y1,h),'ap_wall',wc); q.q4((a,y0,0),(a,y1,0),(a,y1,h),(a,y0,.02),'ap_wall',wc); q.q4((b,y1,0),(b,y0,0),(b,y0,.02),(b,y1,h),'ap_wall',wc); q.q4((b,y0-.25,.06),(a,y0-.25,.06),(a,y1+.1,h+.12),(b,y1+.1,h+.12),'ap_metal',C_('#8d9296')); q.q4((a,y0-.25,-.02),(b,y0-.25,-.02),(b,y1+.1,h+.02),(a,y1+.1,h+.02),'ap_metal',C_('#8d9296'))
    c=e.p0-o+e.d*s+e.n*(y0+y1)/2; W=(y1-y0)*.9; T=math.degrees(math.atan2(h,y1-y0+.35)); n=max(2,int((b-a-.4)/1.1)); pv.add(*c,z+.22+h*.05,n*1.1,W,math.atan2(-e.d[1],-e.d[0]),T,n,max(1,round(W/math.cos(math.radians(T))/2.1)))
def lattice(q,F,o,z,c):
    """옥상 서쪽 끝의 흰 격자 틀"""
    W=min(12.,F.L*.42); D_=min(F.th if F.th<40 else 12,15.)-1.; q.at(F.p0-o,F.d,F.n,z)
    for y in(-.35,-D_*.5,-D_): q.box(.2,W,y-.14,y+.14,3.0,3.35,'ap_wall',c,'fklrtb'); [q.box(x-.14,x+.14,y-.14,y+.14,0,3.0,'ap_wall',c,'fklr') for x in(.36,W*.5,W-.16)]
    for x in np.arange(.4,W,1.15): q.box(x-.09,x+.09,-D_-.2,-.15,3.35,3.6,'ap_wall',c,'fklrtb')
def _span(L,c,s,u0,u1):
    """지붕을 돌린 좌표에서 u0..u1 구간이 모두 들어 있는 v 의 가장 긴 구간"""
    A=np.array(L); V=A@np.array([-s,c]); v=np.arange(V.min(),V.max()+.01,.4); ok=np.ones(len(v),bool); Pr=list(zip(A@np.array([c,s]),V))
    for u in(u0,(u0+u1)/2,u1): ok&=inside_np(Pr,np.full(len(v),u),v)
    best=(0,0); i=0
    while i<len(v):
        if ok[i]:
            j=i
            while j+1<len(v) and ok[j+1]: j+=1
            if v[j]-v[i]>best[1]-best[0]: best=(v[i],v[j])
            i=j+1
        else: i+=1
    return best
def attic(q,pv,L,F,rot,z,st,lo,r):
    """뒤로 물린 위 두 층. gable: 회색 금속 박공지붕 집이 여러 채 이어진 윤곽, flat: 계단처럼 높이가 다른 평지붕, red: 낮은 집의 작은 붉은 박공지붕"""
    m=st['attic']; c,s=math.cos(rot),math.sin(rot); U=np.array(L)@np.array([c,s]); T=float(np.ptp(U)); n=max(1,round(T/(5.2 if m=='red' else 9.5))); w=T/n; wc=C_('#dfe0dd'); gc=[C_(x) for x in(('#7f4a41','#8a544a','#75443c') if m=='red' else('#6c7379','#62696f','#777e84'))]; q.turn(0,0,rot,z)
    for i in range(n):
        u0,u1=U.min()+i*w+.25,U.min()+(i+1)*w-.25; v0,v1=_span(L,c,s,u0+.4,u1-.4)
        if v1-v0<5: continue
        v0+=1.4 if m=='red' else 2.3; v1-=1.
        if m=='red':                                                                    # 보행 광장(동쪽) 가장자리에만, 한 채씩 띄엄띄엄
            if i%4==3: continue
            v0,v1=(v0,min(v0+5.,v1)) if s>0 else(max(v1-5.,v0),v1)
        fl=1 if m=='red' or(i+int(st['side']))%3==0 else 2; h=fl*FA-(.4 if m=='red' else 0); f=lambda x,v,z_:(x,-v,z_)          # turn(): y 는 -v 쪽이 바깥
        q.box(u0,u1,-v1,-v0,0,h,'ap_wall',wc,'fklr'); nw=max(1,round((u1-u0)/3.6)); g=(u1-u0)/nw
        for k in range(fl):
            for j in range(nw): x=u0+g*(j+.5); a=min(g*.36,1.25); W=(r.random(),.3,.55); q.pane(x-a,x+a,k*FA+.35,k*FA+2.35,-v0+.03,'ap_win',MAIN,W); q.q4((x+a*.7,-v1-.03,k*FA+.95),(x-a*.7,-v1-.03,k*FA+.95),(x-a*.7,-v1-.03,k*FA+2.3),(x+a*.7,-v1-.03,k*FA+2.3),'ap_win',MAIN,W)
        for sd in(-1,1):                                                              # 옆창(이웃한 집에 가리는 것은 보이지 않는다)
            for k in range(fl):
                nv=max(1,round((v1-v0)/4.2))
                for j in range(nv): y=-v1+(v1-v0)*(j+.5)/nv; x=u0-.03 if sd<0 else u1+.03; g_=.75; A=[(x,y-g_*sd,k*FA+.7),(x,y+g_*sd,k*FA+.7),(x,y+g_*sd,k*FA+2.3),(x,y-g_*sd,k*FA+2.3)]; q.q4(*A,'ap_win',MAIN,(r.random(),.3,.55))
        if m=='flat': q.box(u0-.1,u1+.1,-v1-.1,-v0+.1,h,h+.5,'ap_wall',wc,'fklr'); q.q4((u0-.1,-v0+.1,h+.44),(u1+.1,-v0+.1,h+.44),(u1+.1,-v1-.1,h+.44),(u0-.1,-v1-.1,h+.44),'ap_roof',C_('#85735f')); continue
        p=(u1-u0)/2*(.62 if m=='red' else r.choice([.55,.7])); x=(u0+u1)/2; o_=.3; rc=gc[r.randrange(3)]; y0,y1=-v0+.45,-v1-.45; e=o_*p/((u1-u0)/2); q.q4((u0,-v0,h),(u1,-v0,h),(x,-v0,h+p),(x,-v0,h+p),'ap_wall',wc); q.q4((u1,-v1,h),(u0,-v1,h),(x,-v1,h+p),(x,-v1,h+p),'ap_wall',wc)
        for t,(z0,z1) in((.10,(0,0)),(-.06,(0,0))): q.q4((u0-o_,y1,h-e+t),(u0-o_,y0,h-e+t),(x,y0,h+p+t),(x,y1,h+p+t),'ap_metal',rc); q.q4((u1+o_,y0,h-e+t),(u1+o_,y1,h-e+t),(x,y1,h+p+t),(x,y0,h+p+t),'ap_metal',rc)
        for y in(y0,y1): q.q4((u0-o_,y,h-e-.14),(x,y,h+p-.14),(x,y,h+p+.12),(u0-o_,y,h-e+.12),'ap_metal',C_('#e4e5e4')); q.q4((x,y,h+p-.14),(u1+o_,y,h-e-.14),(u1+o_,y,h-e+.12),(x,y,h+p+.12),'ap_metal',C_('#e4e5e4'))
        if m=='gable' and r.random()<.5:                                               # 한쪽 경사면의 태양광
            hw=(u1-u0)/2; k=max(3,int((v1-v0-1.)/1.1)); vc=(v0+v1)/2; uc=x+hw*.5; X_,Y_=uc*c-vc*s,uc*s+vc*c; W=hw*.82; tl=math.degrees(math.atan2(p,hw)); pv.add(X_,Y_,z+h+p*.09+.2,k*1.1,W,rot+math.pi/2,tl,k,max(1,round(W/math.cos(math.radians(tl))/2.1)))
def deck(q,L,rot,z,skip,fr,lo,r):
    """상가 옥상 정원: 화단, 나무판 길, 실외기 가림"""
    c,s=math.cos(rot),math.sin(rot); A=np.array(L); U,V=A@np.array([c,s]),A@np.array([-s,c]); q.turn(0,0,rot,z); n=0; B=[]
    for _ in range(70):
        if n>=(9 if lo<2 else 5): break
        l,w=r.uniform(4,9),r.uniform(1.8,3.4); u,v=r.uniform(U.min()+l/2+1.2,max(U.max()-l/2-1.2,U.min()+l/2+1.3)),r.uniform(V.min()+np.ptp(V)*fr+w/2+1.6,max(V.max()-w/2-1.2,V.min()+np.ptp(V)*fr+w/2+1.7))
        C=[(u+a*l/2,v+b*w/2) for a in(-1,1) for b in(-1,1)]
        if not all(inside(L,x*c-y*s,x*s+y*c) for x,y in C) or any(math.hypot(u*c-v*s-x,u*s+v*c-y)<R+l*.45 for x,y,R in skip) or any(abs(u-a)<(l+l2)/2+1. and abs(v-b)<(w+w2)/2+1. for a,b,l2,w2 in B): continue
        B.append((u,v,l,w)); n+=1; q.box(u-l/2,u+l/2,-v-w/2,-v+w/2,0,.45,'ap_wall',C_('#a79c8c'),'fklr'); q.q4((u-l/2,-v+w/2,.42),(u+l/2,-v+w/2,.42),(u+l/2,-v-w/2,.42),(u-l/2,-v-w/2,.42),'ap_roof',C_(r.choice(['#6d7a42','#77803f','#5f6f3f'])))
# ================================================================ 동 번호(옆벽)
_DG={}
def digits(txt,w=False):
    """숫자 메시(높이 1, 가운데 정렬)"""
    k=txt+'w'*w
    if k in _DG and _DG[k].name in bpy.data.meshes: return _DG[k]
    c=bpy.data.curves.new('num','FONT'); c.body=txt; c.align_x='CENTER'; c.size=1.4; c.resolution_u=3; o=bpy.data.objects.new('num',c); me=bpy.data.meshes.new_from_object(o); me.name='num_'+txt; me.materials.clear(); me.materials.append(M['ap_numw' if w else 'ap_num']); _DG[k]=me; return me
def number(b,EE,o,z,H,st):
    n=''.join(q for q in b['name'] if q.isdigit())
    if not n or not b['name'].endswith('동'): return
    d=hexc(st['top']); dk=d[0]*.3+d[1]*.6+d[2]*.1<.30; mat('ap_num','#55565a',.6); mat('ap_numw','#e6e4de',.6)
    for e in EE:
        if e.k!='side' or e.L<9: continue
        s=e.L*(.71 if st['side'] else .29); p=e.p0+e.d*s+e.n*.03; ob=put(digits(n,dk),name='Apt_num'); h=2.5; ob.matrix_world=Matrix(((e.d[0]*h,0,e.n[0],p[0]),(e.d[1]*h,0,e.n[1],p[1]),(0,h,0,z+H-5.2),(0,0,0,1)))
# ================================================================ 아파트 한 동
def style(b):
    r=R_(b['id']*7+1); g=comp(b); s=dict(STY[zlib.crc32(b'c%d'%g)%len(STY)]) if g else dict(STY[r.randrange(len(STY))]); s.update(side=r.random()<.5,swin=r.random()<.6,pil=r.random()<.42,band=r.random()<.5,bdark=r.random()<.35,roof=r.choice(['#8f918d','#7e8580','#9b988f']),pv=0)
    k=zlib.crc32(b'v%d'%g)%3; s['pv']=(2,0,1)[k]; s['roof']=('#82786a','#747c4e','#8f918d')[k] if b['id']%3 else '#82786a'                      # 위성사진: 태양광은 남쪽 한 줄이나 일부뿐이고 나머지는 흙빛·잔디 옥상
    t=zlib.crc32(b't%d'%g)%5; s['top']=s['top'] if t in(0,3) else s['main'] if t in(1,4) else '#c9c4ba'; s['cap']=t; s['crown']=k==2 and zlib.crc32(b'w%d'%g)%2==0
    if b['id']%5==0 and b['id'] not in S9: s['a1']=s['a3']; s['bdark']=False
    i=b['id']; nf=round(b['H']/FA)
    if i in S1: s.update(WHITE,roof='#747c4e' if nf<16 and i not in(1162733729,1162733738) else '#82786a',pv=2 if nf>=16 and i!=1162733722 else 0,shed=nf>=19 and i!=1162733722)                                       # 높은 동만 남쪽 난간을 따라 태양광 한 줄
    if i in S2: s.update(main='#dfe0dd',top='#dfe0dd',a1='#c4c7c9',a2='#565b61',a3='#c9ccce',stone='#a7a29a',fr='#34383c',rail='split',sd='#cfd1d2',pc='#dfe0dd',ac='#666b70',capc='#dcdedd',bdark=False,crown=False,cap=1,roof='#85735f',pv=0,attic='red' if nf<6 else 'gable' if i in S2G else 'flat')
    if i in S9: s.update(top=s['main'],roof='#3f9a63',pv=0,capc='#eceeec',crc='#e8eae8',crown=False,cap=1,latt=b.get('half',0)==0)                         # 초록 방수 바닥, 흰 난간과 격자 틀
    return s
S2G={1162734600+k for k in(100,101,102,103,108,109)}                                           # 회색 박공지붕이 여러 채 얹힌 동
def halves(b):
    """두 높이인 동을 긴 축의 한 자리에서 둘로 자른다"""
    (dx,dy),fr,na,nb=TWO[b['id']]; _,a,_,_=obb(b['p']); u=np.array([math.cos(a),math.sin(a)]); u=u if u[0]*dx+u[1]*dy>0 else -u; P=[np.array(p,float) for p in b['p']]; t=[float(p@u) for p in P]; k=max(t)-(max(t)-min(t))*fr; z=base(b); o=[]
    for h,(sg,n) in enumerate(((1,na),(-1,nb))):
        q=[]
        for i in range(len(P)):
            j=(i+1)%len(P); d0,d1=(t[i]-k)*sg,(t[j]-k)*sg
            if d0>=0: q.append(tuple(P[i]))
            if d0*d1<0: q.append(tuple(P[i]+(P[j]-P[i])*d0/(d0-d1)))
        o.append(dict(b,p=q,H=n*FA,z=z,half=h,name=b['name'] if n==max(na,nb) else ''))
    return o
def windowed(b,EE):
    """옆벽에도 큰 창이 나는 동: 길모퉁이의 105동(길 쪽)과 테라스 탑인 102동(사방)"""
    for e in EE:
        if e.k=='side' and(b['id']==1162733725 and e.S>.2 or b['id']==1162733722): e.k='front' if e.S>-.3 else 'back'
def accents(b,EE,o,st,nf,z,k):
    """앞줄 세 동의 길 쪽 면: 두 층마다 지나가는 흰 가로띠와, 창 옆에서 두 층씩 엇갈리는 주황 세로 띠"""
    q=Q(); nb=2 if nf>10 else 1; c=C_('#d08a45')
    for e in EE:
        if e.L<8 or e.S<-.3 or e.k=='notch': continue
        q.edge(e,o); X=[]; pk=''
        for kk,a,c_ in layout(e,R_(b['id'])) if e.k=='front' else ():
            if kk=='A': X.append((a+.03,c_-.03,-.285))
            elif kk=='B' and pk=='B': X.append((a-.34,a+.34,-.30))
            pk=kk
        for j,f in enumerate(range(nb+1,nf,2)):
            q.box(0,e.L,0,.13,f*FA-.17,f*FA+.17,'ap_wall',MAIN,'ftblr'); t=min(f+2,nf)*FA-.17
            for i,(x0,x1,y) in enumerate(X):
                if (i*2+j*3)%5<2: q.pane(x0,x1,f*FA+.17,t,y,'ap_wall',c)
    put(q.mesh(f'a{k}x'),*o,z,C_(st['main'],1.))
def terraces(b,EE,o,st,nf,z,k):
    """두세 층마다 들쭉날쭉 튀어나온 테라스"""
    q=Q(); r=R_(b['id'])
    for e in EE:
        if e.L<6: continue
        q.edge(e,o); n=max(1,round(e.L/5.4)); w=e.L/n
        for f in range(3,nf):
            for i in range(n):
                if r.random()<.30: a,c=i*w+.25,i*w+w*r.choice([.62,.94]); d=r.choice([1.2,1.7]); y=f*FA; q.box(a,c,.0,d,y-.22,y+.06,'ap_wall',MAIN,'ftblr'); q.box(a,c,d-.12,d,y+.06,y+1.12,'ap_wall',MAIN,'fktlr'); [q.box(x,x+.12,0,d,y+.06,y+1.12,'ap_wall',MAIN,'lrt') for x in(a,c-.12)]; r.random()<.4 and q.box(a,c,0,d*.8,y+FA-.2,y+FA+.05,'ap_wall',MAIN,'ftblr')
    put(q.mesh(f'a{k}x'),*o,z,C_(st['main'],1.))
def lounge(b,P,o,st,z,lo):
    """낮은 쪽 옥상의 유리 라운지와, 뒤쪽 탑으로 건너가는 두 층 높이의 짙은 색 공중 다리"""
    c,a,L,W=obb(P); u=np.array([math.cos(a),math.sin(a)]); v=np.array([-u[1],u[0]]); nf=round(b['H']/FA); zt=nf*FA; gs=dict(BST['shop'][1],fr='#3a3e42',a1='#6c7176',a2='#3a3e42',main='#d9dcdb'); q=Q(); r=R_(9); R4=[c+u*x*L*.44+v*y*W*.42 for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
    def glassbox(R4,z0):
        for e in edges(R4):
            q.edge(e,o)
            for f in range(2):
                q.at(e.p0-o,e.d,e.n,z0+f*FA)
                for x0,x1 in modules(e,4.4): cbay(q,'cw',x0,x1,FA,gs,lo,r,'cor')
        l=[tuple(p-o) for p in R4]; q.poly(l,z0+2*FA,'ap_roof',C_('#6f7375')); q.poly(l,z0,'ap_wall',C_('#5b6065'),down=True)
        for e in edges(R4): q.at(e.p0-o,e.d,e.n,z0+2*FA); q.box(-.1,e.L+.1,-.2,.12,-.25,.45,'ap_wall',C_('#5b6065'),'fklrtb')
    glassbox(R4,zt+.05); g=next((x for x in D.BLDS if x['id']==1162733722),None)
    if g is not None:
        t=np.array(obb(g['p'])[0]); d=t-c; l=float(np.hypot(*d)); d/=l; n=np.array([-d[1],d[0]]); s0=next(x for x in np.arange(0,l,.4) if not inside(R4,*(c+d*x)))-.6; s1=next(x for x in np.arange(l,0,-.4) if not inside(g['p'],*(c+d*x)))+.5
        if s1-s0>2: glassbox([c+d*s0-n*2.3,c+d*s1-n*2.3,c+d*s1+n*2.3,c+d*s0+n*2.3],zt+.05)
    put(q.mesh('a_lounge'),*o,z,C_(st['main'],1.))
def apt(b,lo):
    if b['id'] in TWO and 'half' not in b: [apt(x,lo) for x in halves(b)]; return
    P=clean(b['p']); EE=edges(P); windowed(b,EE); st=style(b); r=R_(b['id']); o=np.array(b['c']); z=base(b); nf=max(3,round(b['H']/FA)); H=nf*FA; k=str(b['id'])[-6:]
    if lo==2: return far(b,P,EE,st,r,o,z,nf)
    q=Q(); ground(q,EE,st,lo,r,o,zb=z); put(q.mesh(f'a{k}g'),*o,z,C_(st['stone'],0.))
    T=[]
    for v in range(2 if lo==0 else 1):
        q=Q(); rr=R_(b['id']*3+v)
        for e in EE:
            q.edge(e,o)
            for kk,a,c in layout(e,rr): unit_bay(q,kk,a,c,st,lo,rr)
        T.append(q.mesh(f'a{k}t{v}'))
    nb=2 if nf>10 else 1; nt_=3 if nf>16 else 2 if nf>9 else 0; mc,tc,sc=C_(st['main'],1.),C_(st['top'],1.),C_(st['stone'],0.)
    for f in range(1,nf): put(T[(f*7+f//3)%len(T)],*o,z+f*FA,sc if f<=nb else tc if f>=nf-nt_ else mc)
    q=Q(); pv=PV(); roof(q,pv,P,EE,o,H,st,lo,r,num=nf); put(q.mesh(f'a{k}r'),*o,z,C_(st['top'],1.))
    if pv.P: put(pv.mesh(f'a{k}pv'),*o,z)
    number(b,EE,o,z,H,st)
    if b['id'] in(1162733721,1162733724,1162733725): accents(b,EE,o,st,nf,z,k)
    if b['id']==1162733722: terraces(b,EE,o,st,nf,z,k)
    if b['id']==1162733721 and b['half']==0: lounge(b,P,o,st,z,lo)
# ---------------------------------------------------------------- 먼 건물: 하나의 메시
FAR={}
def farq(b):
    """먼 건물은 400 m 칸마다 한 메시로 모은다"""
    k=(int(b['c'][0]//500),int(b['c'][1]//500)); return FAR.setdefault(k,(Q(),PV()))
def shift(q,o,z,fn):
    """건물 가운데 기준으로 그린 것을 월드로 옮긴다"""
    q.flush(); i=len(q.P); fn(); q.flush()
    for j in range(i,len(q.P)): q.P[j]=q.P[j]+np.array([o[0],o[1],z])
def quads(e,X0,X1,Z0,Z1,y):
    """변 위의 사각형들 → (k,4,3)"""
    X0,X1,Z0,Z1=[np.asarray(v,float).ravel() for v in np.broadcast_arrays(X0,X1,Z0,Z1)]; f=lambda x,z:np.stack([e.p0[0]+e.d[0]*x+e.n[0]*y,e.p0[1]+e.d[1]*x+e.n[1]*y,z],-1); return np.stack([f(X0,Z0),f(X1,Z0),f(X1,Z1),f(X0,Z1)],1)
def far(b,P,EE,st,r,o,z,nf):
    q,pv=farq(b); rs=np.random.RandomState(b['id']%2**31); H=nf*FA; nb=2 if nf>10 else 1; nt_=3 if nf>16 else 2 if nf>9 else 0; zb,zt=nb*FA+FA,(nf-nt_)*FA; mc,tc,sc=C_(st['main']),C_(st['top']),C_(st['stone'])
    for e in EE:
        for a,c_,col in((-6,zb,sc),(zb,zt,mc),(zt,H,tc)): q.raw(quads(e,0,e.L,z+a,z+c_,0.),'ap_wall',col)
        A=[]; B=[]; KK=[]
        for k,a,b_ in layout(e,r):
            w=openings(k,a,b_,st)
            if k in'APC' or(k=='B' and st.get('bdark')): q.raw(quads(e,a,b_,z+zb,z+zt,.02),'ap_wall',C_(st['a1'] if k in'BC' else st.get('ac',st['a2']) if k=='A' else st.get('pc',st['a2'])))
            if k=='S': L=b_-a; x=a+L*(.12 if st['side'] else .58); q.raw(quads(e,x,x+L*.3,z+zb,z+H,.02),'ap_wall',C_(st.get('sd',st['a2'])))
            if w: A.append(w); KK.append(k)
        if not A: continue
        A=np.array(A); f=np.arange(1,nf)[:,None]*FA+z; n=len(A); X=quads(e,np.broadcast_to(A[:,0],(nf-1,n)),np.broadcast_to(A[:,1],(nf-1,n)),f+A[:,2],f+A[:,3],.04); pr=np.array([PL.get({'N':'B','C':'S','A':'U'}.get(k,k),.2) for k in KK]); W=np.stack([rs.rand((nf-1)*n),np.broadcast_to(pr,(nf-1,n)).ravel(),np.full((nf-1)*n,.55)],1)
        lou=np.broadcast_to(np.array([k=='A' for k in KK]),(nf-1,n)).ravel(); q.raw(X[~lou],'ap_win',MAIN,W[~lou])
        if lou.any(): q.raw(X[lou],'ap_metal',C_('#54585b'))
        Lk=[i for i,k in enumerate(KK) if k=='L']
        if Lk: q.raw(quads(e,np.broadcast_to(A[Lk,0]-.2,(nf-1,len(Lk))),np.broadcast_to(A[Lk,1]+.2,(nf-1,len(Lk))),f-.16,f+.07,.12),'ap_wall',mc)              # 거실 바닥판 띠
    shift(q,o,z,lambda:None); pv0=len(pv.P); shift(q,o,z,lambda:roof(q,pv,P,EE,o,H,st,2,r,num=nf))
    for i in range(pv0,len(pv.P)): pv.P[i]=[(x+o[0],y+o[1],zz+z) for x,y,zz in pv.P[i]]
# ================================================================ 단지 묶음(길로 둘러싸인 구역)
_CP={}
def comps():
    """길로 둘러싸인 구역에 번호를 붙인다(2 m 칸). 아파트가 있는 구역만 단지로 본다"""
    if _CP: return _CP
    f=f'{CACHE}/comp.npy'; road=np.zeros((D.NM,D.NM),'uint8')
    if os.path.exists(f): G=np.load(f)
    else:
        from PIL import Image,ImageDraw
        im=Image.new('L',(D.NM,D.NM)); d=ImageDraw.Draw(im)
        for q in D.ROADS:
            if q['cls'] in('footway','path','steps','cycleway','service','pedestrian','track'): continue
            d.line(D._px(q['p']),fill=255,width=max(2,round(q['w']/D.PX)+1),joint='curve')
        n=1; W=im.load()
        for b in D.BLDS:
            if b['ty']!='apartments': continue
            i,j=int((b['c'][0]+D.R0)/D.PX),int((b['c'][1]+D.R0)/D.PX)
            if 0<=i<D.NM and 0<=j<D.NM and W[i,j]==0: ImageDraw.floodfill(im,(i,j),n); n+=1
        G=np.asarray(im).copy(); G[G==255]=0; os.makedirs(CACHE,exist_ok=True); np.save(f,G)
    _CP['G']=G; return _CP
def comp(b): G=comps()['G']; i,j=int((b['c'][0]+D.R0)/D.PX),int((b['c'][1]+D.R0)/D.PX); return int(G[j,i]) if 0<=i<D.NM and 0<=j<D.NM else 0
# ================================================================ 상가·업무·학교·공공 건물
BST={'shop':[dict(k='grid',main='#c9c3b8',top='#c9c3b8',a1='#8e8a84',a2='#4b4c4f',fr='#3a3d40',stone='#b5aa9a'),dict(k='cw',main='#b9bdbf',top='#b9bdbf',a1='#8c9194',a2='#3f444a',fr='#8f9496',stone='#8d8b88'),dict(k='strip',main='#d6d4ce',top='#d6d4ce',a1='#a5a29b',a2='#54565a',fr='#44484c',stone='#a59f95'),dict(k='grid',main='#8b7a6c',top='#8b7a6c',a1='#b7aa9b',a2='#3f3a37',fr='#33363a',stone='#6f6259'),dict(k='fin',main='#c4c6c6',top='#c4c6c6',a1='#9da1a3',a2='#4a4f54',fr='#5a6066',stone='#97938c')],
     'pub':[dict(k='fin',main='#dcdad4',top='#dcdad4',a1='#b1ada5',a2='#5b5e62',fr='#6b7074',stone='#b8ad9d'),dict(k='punch',main='#a5765c',top='#a5765c',a1='#c9c3b7',a2='#54504c',fr='#3b3e42',stone='#b0a699',brick=1),dict(k='strip',main='#e0ded8',top='#e0ded8',a1='#b0b3b3',a2='#5c6468',fr='#4a4f53',stone='#a8a39a'),dict(k='punch',main='#d3cbbd',top='#d3cbbd',a1='#a89a88',a2='#5b5149',fr='#3e4246',stone='#a69a8a')],
     'sch':[dict(k='sch',main='#e4e1d9',top='#e4e1d9',a1='#c98f5a',a2='#6e7a80',fr='#c8cac9',stone='#b26f52'),dict(k='sch',main='#dcdcd8',top='#dcdcd8',a1='#7f9aa3',a2='#5a6a72',fr='#c8cac9',stone='#a9a297'),dict(k='sch',main='#d9cfc0',top='#d9cfc0',a1='#a7b08c',a2='#6b6257',fr='#c8cac9',stone='#a0785f')]}
SIGN=['#e8e6e0','#e8e6e0','#dedfe0','#2a2d33','#24324f','#b8322b','#c8641f','#1f6b46','#d9a51d','#2b5fa0','#6d2f3c','#3a3a3a','#f0efe9','#7a5a3c']
def fronts(EE,o=None):
    """길 쪽을 보는 변"""
    out=[]
    for e in EE:
        if e.L<6: continue
        for t in(8,14,20,27):
            p=e.mid+e.n*t
            if D.at('road',*p): out.append((t,e)); break
    return [e for t,e in sorted(out,key=lambda q:q[0])]
def cbay(q,k,a,b,H,st,lo,r,use,first=False,last=False):
    """상가·업무 건물 한 칸. use: off(사무실) shop(점포) cls(교실)"""
    w=b-a; fc=C_(st['fr']); dk=C_(st['a2']); ac=C_(st['a1']); cm=2.7
    if w<1.6: q.pane(a,b,0,H,0,'ap_wall',MAIN); return
    if k=='grid':
        p=.36; z0,z1=.62,H-.62; q.pane(a,b,0,z0,0,'ap_wall',MAIN); q.pane(a,b,z1,H,0,'ap_wall',MAIN); hole(q,a,b,z0,z1,0,a+p,b-p,z0,z1,MAIN,.30); win(q,a+p,b-p,z0,z1,-.26,max(2,round((w-2*p)/1.35)),fc,lo,r,use,z0+.75 if r.random()<2 else None,'ap_glassd',.05,5.5,ceil=max(cm,z1))
        q.box(a,a+p,0,.16,0,H,'ap_wall',MAIN,'fr'); q.box(b-p,b,0,.16,0,H,'ap_wall',MAIN,'fl')
        if lo==0: q.box(a+p,b-p,0,.05,z1+.12,z1+.2,'ap_wall',ac,'ftb')
    elif k in('cw','fin'):
        z0,z1=.55,H-.70; n=max(1,round(w/1.25)); g=-.05; X=[a+w*i/n for i in range(n+1)]
        q.pane(a,b,0,z0,g,'ap_span'); q.pane(a,b,z1,H,g,'ap_span')
        for i in range(n): q.pane(X[i],X[i+1],z0,z0+.62,g,'ap_glassd'); q.pane(X[i],X[i+1],z0+.62,z1,g,'ap_glassd')
        room(q,a,b,z0,z1,g-.05,r,use,lo,5.5,max(cm,z1)); D_=.42 if k=='fin' else .07; tk=.05 if k=='fin' else .06
        for i in range(n): q.box(X[i]-tk/2,X[i]+tk/2,g,D_ if (k=='cw' or i%1==0) else .05,0,H,'ap_metal',C_(st['main']) if k=='fin' else fc,'flr')
        for z in(0.,z0,z0+.62,z1): q.box(a,b,g,.05 if z else .12,z-.03,z+.04 if z else .16,'ap_metal',fc if z else ac,'ftb')
    elif k=='strip':
        z0,z1=1.0,H-.75; n=max(1,round(w/1.4)); q.pane(a,b,0,z0,0,'ap_wall',MAIN); q.pane(a,b,z1,H,0,'ap_wall',MAIN); q.q4((a,0,z0),(b,0,z0),(b,-.2,z0),(a,-.2,z0),'ap_wall',ac); q.q4((a,-.2,z1),(b,-.2,z1),(b,0,z1),(a,0,z1),'ap_wall',ac); win(q,a,b,z0,z1,-.13,n,fc,lo,r,use,None,'ap_glassd',.05,5.5,ceil=max(cm,z1))
        if lo==0: q.box(a,b,0,.03,z0-.5,z0-.485,'ap_metal',dk,'ftb'); q.box(a,a+.02,-.01,.006,0,z0,'ap_metal',dk,'f'); q.box(a,a+.02,-.01,.006,z1,H,'ap_metal',dk,'f')
    elif k=='punch':
        n=max(1,round(w/2.7)); u=w/n
        for i in range(n): x=a+i*u; m=x+u/2; h=min(u*.32,.85); hole(q,x,x+u,0,H,0,m-h,m+h,.75,H-.75,MAIN,.24,ac); win(q,m-h,m+h,.75,H-.75,-.2,2 if h>.6 else 1,fc,lo,r,use,H-1.5,'ap_glass',.05,5.,ceil=max(cm,H-.7))
    elif k=='sch':                                                       # 교실: 넓은 창 세 짝, 창 아래 색 판, 위에 차양
        p=.45; z0,z1=.92,H-.62; n=max(1,round((w-2*p)/2.9)); hole(q,a,b,0,H,0,a+p,b-p,z0,z1,MAIN,.24); u=(w-2*p)/n
        for i in range(n): x=a+p+i*u; win(q,x+.03,x+u-.03,z0,z1,-.17,3,fc,lo,r,use,z1-.75,'ap_glass',.05,6.,ceil=max(cm,z1))
        q.box(a+p,b-p,0,.05,.18,z0-.04,'ap_wall',ac if r.random()<.5 else dk,'ftblr'); q.box(a+p-.1,b-p+.1,0,.62,z1+.04,z1+.12,'ap_metal',C_('#c9cbca'),'ftblr')
def shopfront(q,a,b,H,st,lo,r,sign=True):
    """1층 점포: 기둥 사이 통유리, 문, 간판띠"""
    w=b-a; p=.34; z1=H-1.15; dk=C_(st['a2']); q.pane(a,a+p,0,H,0,'ap_wall',MAIN); q.pane(b-p,b,0,H,0,'ap_wall',MAIN); q.pane(a+p,b-p,z1,H,0,'ap_wall',MAIN); hole(q,a+p,b-p,0,z1,0,a+p,b-p,0,z1,MAIN,.28); n=max(2,round((w-2*p)/1.5)); wl=C_(r.choice(['#e9e2d4','#dfe4e6','#d8c4a4','#efe9df','#b9a58c']))
    y=-.2; W=(r.random(),PL['shop'],1.25); q.pane(a+p,b-p,.12,z1,y,'ap_glass'); q.box(a+p,b-p,y-.05,y+.03,0,.12,'ap_metal',dk,'ft'); X=[a+p+(w-2*p)*i/n for i in range(n+1)]
    for x in X: q.box(x-.03,x+.03,y-.05,y+.03,.12,z1,'ap_metal',dk,'flr')
    q.box(a+p,b-p,y-.05,y+.03,2.35,2.42,'ap_metal',dk,'ftb')
    room(q,a+p,b-p,.1,z1,y-.05,r,'shop',lo,7.,z1)
    if lo==0:                                                            # 안의 진열대
        for i in range(max(1,int(w/2.6))): x=a+p+.6+i*2.4; q.box(x,min(x+1.5,b-p-.2),y-3.2,y-2.6,.1,r.uniform(.9,1.9),'ap_room',C_(r.choice(['#8a6d4d','#d9d5cc','#4a4f55','#a8493a','#5f7d6a'])),'flrt',(W[0],W[1],.7))
    if sign: c=C_(r.choice(SIGN)); q.box(a+p+.1,b-p-.1,0,.16,z1+.14,H-.2,'ap_sign',c,'ftblr',(0,0,1.1)); glyph(q,a+p+.1,b-p-.1,z1+.14,H-.2,.163,c,r)
def glyph(q,a,b,z0,z1,y,c,r):
    """간판 안의 색 면(글자 없음): 네모 표시 하나와 가는 띠"""
    lum=c[0]*.3+c[1]*.6+c[2]*.1; k=C_(r.choice(['#f4f2ea','#f4f2ea','#f2d36b'] if lum<.35 else ['#b8322b','#24324f','#2a2d33','#1f6b46','#2b5fa0'])); h=z1-z0; w=b-a; m=(a+b)/2; L=min(w*.62,h*5.5); x=m-L/2; q.pane(x,x+h*.56,z0+h*.22,z1-h*.22,y,'ap_sign',k,(0,0,1.6)); q.pane(x+h*.8,x+L,z0+h*.36,z1-h*.36,y,'ap_sign',k,(0,0,1.6))
def signs(q,EE,o,H1,H,nf,r,st):
    """길 쪽 위층 간판: 층마다 다른 길이의 색 판, 모서리의 세로 간판"""
    F=fronts(EE)[:2]
    for j,e in enumerate(F):
        q.at(e.p0-o,e.d,e.n)
        for f in range(1,min(nf,6)):
            z=H1+(f-1)*H; x=.9
            while x<e.L-2:
                w=r.uniform(2.2,5.8)
                if x+w>e.L-.8: break
                if r.random()<(.62 if f<4 else .38)*(1 if j==0 else .6): c=C_(r.choice(SIGN)); q.box(x,x+w,.17,.34,z-.40,z+.36,'ap_sign',c,'ftblr',(0,0,1.)); glyph(q,x,x+w,z-.40,z+.36,.343,c,r)
                x+=w+r.uniform(.25,1.6)
        s=.9 if j%2 else e.L-.9
        for f in range(1,min(nf-1,7)):
            if r.random()<.75: c=C_(r.choice(SIGN)); z=H1+(f-1)*H; q.box(s-.09,s+.09,.12,1.12,z+.2,z+2.9,'ap_sign',c,'fblrt',(0,0,1.))
def modules(e,m):
    n=max(1,round(e.L/m)); return [(e.L*i/n,e.L*(i+1)/n) for i in range(n)]
def mix_(b,e,i,n,k):
    """한 면 안에서 칸마다 외벽을 달리한다: 석재·패널 면에는 유리 띠 하나, 유리 면에는 막힌 패널 칸"""
    if n<5: return k
    h=(b['id']*31+e.i*7)%97; w=1+(h%3>0)+(n>11); at=1 if h%2 else n-1-w; inn=at<=i<at+w
    if k in('grid','punch','strip'): return 'cw' if inn and h%5<4 else k
    if k in('cw','fin'): return 'punch' if inn and h%4<3 else k
    return k
def block(b,lo):
    ty=b['ty']; ar=b['area']; r=R_(b['id']); P=clean(b['p']); EE=edges(P); o=np.array(b['c']); z=base(b); k=str(b['id'])[-6:]
    kind='shop' if ty in('commercial','retail') else 'sch' if ty in('school','education','kindergarten') else 'pub'; st=dict(r.choices(BST[kind],[5,1.6,3,4,1.4] if kind=='shop' else [1.2,3,3,3] if kind=='pub' else [1,1,1])[0]); st.update(side=False,roof=r.choice(['#5f8a70','#8f918d','#7f827f','#9a958a']) if kind=='shop' else '#a5a7a4' if kind=='sch' else r.choice(['#94958f','#a8a59c']),pv=1)
    hf=b['id']//7%2                                                          # 위성사진: 상가·공공 건물의 절반은 태양광이 없고, 있는 곳도 한쪽 3할뿐이다. 나머지는 나무판과 옥상 정원
    if kind=='shop': st.update(roof=('#82756a','#7a716a','#887a6b')[b['id']%3],pv=int(b['id']//7%3>0),pfr=.34,garden=1)
    elif kind=='sch': st.update(roof='#dfe0dc',pfr=.8,pgap=5.5)
    else: st.update(pv=hf,pfr=.34)
    if b['id'] in SHOP1: st=dict(BST['shop'][2],main='#dcdedd',top='#dcdedd',a1='#b7baba',a2='#4a4e53',fr='#2e3134',stone='#a9abaa',side=False,roof='#747c4e' if b['id']==1162733726 else '#82786a',pv=0)
    if b['id']==608956732: st=dict(BST['pub'][0],side=False,roof='#d4cdbf',pv=0)                          # 단지 옆 둥근 건물
    Hh=b['H']; Hs=3.6 if ty in('kindergarten','dormitory') else 4.0; nf=b['lv'] or max(1,round(Hh/Hs)); H=Hs if not b['lv'] or b['lv']*Hs<Hh*1.25 else Hh/nf; H1=H+.7 if kind=='shop' else H; m={'grid':4.4,'cw':5.,'strip':5.6,'fin':5.,'punch':5.4,'sch':9.}[st['k']]; wa=.5 if st.get('brick') else 1.; use={'shop':'off','sch':'cls'}.get(kind,'off')
    if lo==2: return farblock(b,P,EE,st,r,o,z,nf,H,H1,m,kind)
    big=ar>90
    q=Q(); G=set(id(e) for e in fronts(EE)); r2=R_(b['id']+1)
    for e in EE:                                                         # 1층
        q.edge(e,o); q.pane(0,e.L,-8,0,.03,'ap_wall',MAIN); apron(q,e,3.2 if kind=='shop' else 2.2 if len(EE)<18 else .9)
        for i,(a,c) in enumerate(modules(e,m)):
            if kind=='shop' and c-a>2.6 and(id(e) in G or r2.random()<.45): (shopfront(q,a,c,H1,st,lo,r2),pool(*(e.p0+e.d*(a+c)/2+e.n*2.2),z-.02,1.6,r2.choice([(1.,.9,.74),(1.,.8,.55),(.8,.95,1.1)])))
            elif kind!='shop' and c-a>3.5 and i==len(modules(e,m))//2 and id(e) in G: shopfront(q,a,c,H1,st,lo,r2,False)
            else: cbay(q,mix_(b,e,i,round(e.L/m),'punch' if st['k'] in('cw','fin') and kind=='shop' else st['k']),a,c,H1,st,lo,r2,'cor' if kind!='shop' else 'off')
    put(q.mesh(f'b{k}g'),*o,z,C_(st['stone'],0. if not st.get('brick') else .5)); T=[]
    if nf>1:
        for v in range(2 if lo==0 and nf>4 else 1):
            q=Q(); rr=R_(b['id']*3+v)
            for e in EE:
                q.edge(e,o)
                for i,(a,c) in enumerate(modules(e,m)): cbay(q,mix_(b,e,i,round(e.L/m),st['k']),a,c,H,st,lo,rr,use)
            T.append(q.mesh(f'b{k}t{v}'))
        for f in range(1,nf): put(T[(f*5+f//2)%len(T)],*o,z+H1+(f-1)*H,C_(st['main'],wa))
    Ht=H1+(nf-1)*H; q=Q(); pv=PV(); roof(q,pv,P,EE,o,Ht,st,lo,r,kind)
    if kind=='shop' and b['id'] not in SHOP1: signs(q,EE,o,H1,H,nf,r,st)
    if ty=='church' or b['id']==1339366804:                                   # 종탑
        e=max(EE,key=lambda e:e.L); q.at(e.p0-o,e.d,e.n); w=3.4; q.box(.2,.2+w,-w,-.05,0,Ht+9,'ap_wall',C_('#b98a6d'),'fklrt'); m_=.2+w/2; [q.box(m_-a,m_+a,-w/2-.1,-w/2+.1,Ht+9+c,Ht+9+d,'ap_sign',C_('#f4f2ea'),'fklrt',(0,0,3.)) for a,c,d in((.11,0,3.),(.75,1.9,2.12))]
    put(q.mesh(f'b{k}r'),*o,z,C_(st['main'],wa))
    if pv.P: put(pv.mesh(f'b{k}pv'),*o,z)
def farblock(b,P,EE,st,r,o,z,nf,H,H1,m,kind):
    q,pv=farq(b); rs=np.random.RandomState(b['id']%2**31); Ht=H1+(nf-1)*H; wc=C_(st['main']); sc=C_(st['stone'])
    for e in EE:
        q.raw(quads(e,0,e.L,z-6,z+H1,0.),'ap_wall',sc); q.raw(quads(e,0,e.L,z+H1,z+Ht,0.),'ap_wall',wc) if nf>1 else None
        if e.L<2.4: continue
        w=1.4 if st['k']!='sch' else 3.; M_=np.array(modules(e,w if st['k']=='punch' else 3. if st['k']!='grid' else 4.4)); g={'grid':.35,'cw':.05,'fin':.08,'strip':.02,'punch':.35,'sch':.2}[st['k']]; f=np.arange(nf); f=np.where(f==0,0,H1+(f-1)*H)[:,None]+z; n=len(M_); a0,a1=(.6,H-.65) if st['k']!='sch' else(.9,H-.6)
        q.raw(quads(e,np.broadcast_to(M_[:,0]+g,(nf,n)),np.broadcast_to(M_[:,1]-g,(nf,n)),f+a0,f+a1,.04),'ap_win',MAIN,np.stack([rs.rand(nf*n),np.full(nf*n,.4 if kind!='sch' else .12),np.full(nf*n,.6)],1))
        if kind=='shop' and e.L>8:
            for f_ in range(1,min(nf,5)):
                x=1.
                while x<e.L-3:
                    w_=r.uniform(2.5,6); 
                    if r.random()<.4 and x+w_<e.L-.5: q.raw(quads(e,x,x+w_,z+H1+(f_-1)*H-.45,z+H1+(f_-1)*H+.4,.2),'ap_sign',C_(r.choice(SIGN)),(0,0,1.))
                    x+=w_+.6
    pv0=len(pv.P); shift(q,o,z,lambda:roof(q,pv,P,EE,o,Ht,st,2,r,kind))
    for i in range(pv0,len(pv.P)): pv.P[i]=[(x+o[0],y+o[1],zz+z) for x,y,zz in pv.P[i]]
# ================================================================ 단독주택·농가, 비닐하우스, 온실, 지붕만 있는 것
def obb(P):
    """둘러싸는 가장 작은 직사각형 → 가운데, 긴 축 각도, 길이, 폭"""
    A=np.array(P); best=None
    for i in range(len(P)):
        v=A[(i+1)%len(P)]-A[i]; l=np.hypot(*v)
        if l<.5: continue
        d=v/l; n=np.array([-d[1],d[0]]); u=A@d; w=A@n; s=(np.ptp(u),np.ptp(w))
        if best is None or s[0]*s[1]<best[0]: c=d*(u.max()+u.min())/2+n*(w.max()+w.min())/2; best=(s[0]*s[1],c,math.atan2(d[1],d[0]),*s)
    _,c,a,L,W=best; return (c,a,L,W) if L>=W else(c,a+math.pi/2,W,L)
RF=['#565b60','#6b4a3f','#3f4a57','#7b7f80','#8a4f3d','#4d5b52','#6d6f70']; HW=['#e2ddd2','#d3c7b4','#b98f74','#cfd0cd','#a58a74','#ece9e2']
def house(q,b,lo,r):
    """박공이나 평지붕의 2층 주택, 시골집"""
    c,a,L,W=obb(b['p']); z=base(b); L*=.94; W*=.94; far_=b['d']>1500; h=5.8 if not far_ and b['area']<260 and b['ty']=='detached' else 3.2; wc=C_(r.choice(HW)); rc=C_(r.choice(RF)); q.turn(*c,a,z); q.box(-L/2,L/2,-W/2,W/2,-3,h,'ap_wall',wc,'fklr'); ov=.5; ph=W*r.uniform(.22,.36); gw=C_('#ffffff')
    def wn(x0,x1,z0,z1,y,s): 
        P=((x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)); P=P if s>0 else P[::-1]; q.q4(*P,'ap_win',gw,(r.random(),.5,.8))
        if lo<2: [q.box(u-.04,u+.04,min(y,y+.06*s),max(y,y+.06*s),z0,z1,'ap_metal',C_('#3f4346'),'fklr') for u in(x0,(x0+x1)/2,x1)]; q.box(x0-.04,x1+.04,min(y,y+.06*s),max(y,y+.06*s),z1-.04,z1+.04,'ap_metal',C_('#3f4346'),'fktb')
    for s in(1,-1):
        n=max(1,int(L/3.6))
        for f in range(2 if h>5 else 1):
            for i in range(n):
                m=-L/2+L*(i+.5)/n; w=r.uniform(.6,1.3)
                if r.random()<.85: wn(m-w,m+w,f*2.9+(.9 if r.random()<.6 or f else .15),f*2.9+2.4,s*(W/2+.03),s)
    if lo<2:
        for s in(1,-1):
            for f in range(2 if h>5 else 1):
                if r.random()<.8: m=r.uniform(-W*.18,W*.18); x=s*(L/2+.03); p_=[(x,m-.7,f*2.9+.9),(x,m+.7,f*2.9+.9),(x,m+.7,f*2.9+2.3),(x,m-.7,f*2.9+2.3)]; q.q4(*(p_ if s<0 else p_[::-1]),'ap_win',gw,(r.random(),.5,.8)); q.box(min(x,x+.06*s),max(x,x+.06*s),m-.76,m+.76,f*2.9+2.28,f*2.9+2.36,'ap_metal',C_('#3f4346'),'fklrtb'); q.box(min(x,x+.06*s),max(x,x+.06*s),m-.76,m+.76,f*2.9+.84,f*2.9+.92,'ap_metal',C_('#3f4346'),'fklrtb')
        q.box(-L/2+.4,-L/2+L*.55,W/2,W/2+2.6,-1.5,.12,'ap_metal',C_('#8a6b4d'),'flrt'); q.box(-L/2,L/2,W/2-.0,W/2+.03,0,.7,'ap_wall',C_('#8f8678'),'f'); q.box(-L/2,L/2,-W/2-.03,-W/2,0,.7,'ap_wall',C_('#8f8678'),'k')
        if h>5 and r.random()<.6: q.box(L/2,L/2+3.4,-W*.35,W*.35,-3,3.0,'ap_wall',C_(r.choice(HW)),'fkrt'); q.box(L/2-.05,L/2+3.6,-W*.38,W*.38,3.0,3.2,'ap_roof',C_('#7d7f80'),'fklrtb'); q.box(L/2+.4,L/2+3.1,W*.35,W*.35+.04,-.1,2.4,'ap_louv',C_('#b9bbb8'),'f'); q.box(L/2+3.4,L/2+3.43,-W*.2,W*.2,1.2,2.2,'ap_win',gw,'r',(r.random(),.4,.7))
    if r.random()<(.75 if h>5 else .9):
        for s in(1,-1): q.q4(*((-L/2-ov,s*(W/2+ov),h-.12),(L/2+ov,s*(W/2+ov),h-.12),(L/2+ov,0,h+ph),(-L/2-ov,0,h+ph))[::s],'ap_roof',rc); q.box(-L/2-ov,L/2+ov,min(s*(W/2+ov),s*(W/2+ov-.1)),max(s*(W/2+ov),s*(W/2+ov-.1)),h-.32,h-.10,'ap_metal',rc,'fkb')
        for s in(1,-1): x=s*(L/2-.02); i=len(q.v); q.v+=[(x,-W/2,h),(x,W/2,h),(x,0,h+ph)]; q.f.append((i,i+1,i+2,-1) if s<0 else(i+1,i,i+2,-1)); q.m.append('ap_wall'); q.c.append(wc); q.w.append(N0)
        if r.random()<.35 and lo<2: q.q4((-L*.3,W*.42,h+ph*.16+.1),(L*.3,W*.42,h+ph*.16+.1),(L*.3,W*.12,h+ph*.76+.1),(-L*.3,W*.12,h+ph*.76+.1),'ap_metal',C_('#16202f'))
    else: q.box(-L/2-.1,L/2+.1,-W/2-.1,W/2+.1,h,h+.7,'ap_wall',C_(r.choice(HW)),'fklr'); q.box(-L/2+.1,L/2-.1,-W/2+.1,W/2-.1,h,h+.25,'ap_roof',C_('#8f918d'),'t')
    if lo<2: q.box(L/2-3.2,L/2-.4,W/2,W/2+1.5,2.5,2.62,'ap_metal',C_('#55595c'),'fklrtb')
def green(q,b,r):
    """비닐하우스: 둥근 아치가 나란히. 넓은 것은 수목원의 유리 온실"""
    if b['area']>4000: return glasshouse(q,b)
    c,a,L,W=obb(b['p']); z=D.h(*c)-.1; q.turn(*c,a,z); n=max(1,round(W/7.)); w=W/n
    for j in range(n):
        y=-W/2+w*(j+.5); A=[(math.cos(t),math.sin(t)) for t in np.linspace(math.pi,0,9)]; S=[(y+u*w/2*.96,1.3+v*min(w*.32,2.4)) for u,v in A]; S=[(S[0][0],0)]+S+[(S[-1][0],0)]
        for (y0,z0),(y1,z1) in zip(S,S[1:]): q.q4((-L/2,y1,z1),(L/2,y1,z1),(L/2,y0,z0),(-L/2,y0,z0),'ap_vinyl',MAIN)
        for x in(-L/2,L/2):
            i=len(q.v); q.v+=[(x,u,v) for u,v in S]; e=len(S)
            for t in range(1,e-1): q.f.append((i,i+t,i+t+1,-1)); q.m.append('ap_vinyl'); q.c.append(MAIN); q.w.append(N0)
        if L<140:
            for x in np.arange(-L/2,L/2,4.): q.tube([(x,u,v+.03) for u,v in S],.05,'ap_metal',C_('#9aa3a6'),3)
def glasshouse(q,b):
    """꽃잎 모양 유리 온실: 외곽선을 안으로 줄이며 올린 둥근 껍질"""
    P=[np.array(p) for p in clean(b['p'],.8)]; n=len(P); z=base(b); o=np.mean(P,0); N=[]
    for i in range(n): a,c=P[i-1],P[(i+1)%n]; d=(c-a)/max(np.hypot(*(c-a)),1e-6); N.append(np.array([-d[1],d[0]]))
    S=[(0,-4),(0,7),(1.6,11.5),(4.2,15.5),(7.6,18.8),(11.,21.),(14.,22.2)]; q.flush(); R=[[(*(P[i]+N[i]*t),z+h) for i in range(n)] for t,h in S]
    for u,v in zip(R,R[1:]):
        for i in range(n): j=(i+1)%n; q.raw(np.array([[u[i],u[j],v[j],v[i]]]),'ap_win',MAIN,(.1*(i%9),.7,.35))
        for i in range(0,n): q.at((0,0),(1,0),(0,1)); q.tube([u[i],v[i]],.22,'ap_metal',C_('#dfe3e4'),3)
    q.poly([(x,y) for x,y,_ in R[-1]],z+S[-1][1],'ap_roof',C_('#cfd6d8'))
def shed(q,b,r):
    """기둥과 지붕만"""
    c,a,L,W=obb(b['p']); z=D.h(*c); h=4.2; q.turn(*c,a,z); q.box(-L/2,L/2,-W/2,W/2,h,h+.35,'ap_metal',C_('#c9ccce'),'fklrtb'); [q.box(x-.12,x+.12,y-.12,y+.12,-.5,h,'ap_metal',C_('#8b9092'),'fklr') for x in np.linspace(-L/2+.6,L/2-.6,max(2,int(L/7)+1)) for y in(-W/2+.5,W/2-.5)]
def yard1(q,pv,lo):
    """자갈 주차장 동쪽의 낮은 건물들: 빨간 지붕 단층, 회색 평지붕 단층, 서쪽과 남쪽을 두른 ㄱ자 차양(남쪽은 태양광)"""
    def roofed(a,b_,w,h,sol):
        a,b_=np.array(a,float),np.array(b_,float); d=b_-a; L=float(np.hypot(*d)); m=(a+b_)/2; t=math.atan2(d[1],d[0]); z=max(D.h(*a),D.h(*b_)); q.turn(*m,t,z); q.box(-L/2,L/2,-w/2,w/2,h,h+.22,'ap_metal',C_('#7e8486' if not sol else '#5b6065'),'fklrtb'); n=max(2,round(L/5.5))
        for x in np.linspace(-L/2+.4,L/2-.4,n+1): q.box(x-.09,x+.09,-w/2+.35,-w/2+.53,-2.,h,'ap_metal',C_('#8b9092'),'fklr'); q.box(x-.09,x+.09,w/2-.53,w/2-.35,-2.,h,'ap_metal',C_('#8b9092'),'fklr'); q.box(x-.06,x+.06,-w/2+.1,w/2-.1,h-.25,h,'ap_metal',C_('#8b9092'),'fklrb')
        if sol: k=int((L-1.)/1.1); pv.add(*m,z+h+.3,k*1.1,5.2,t if math.sin(t)*0+math.cos(t)>0 else t+math.pi,3,k,3)
        elif lo<2: [q.box(x-.03,x+.03,-w/2,w/2,h+.22,h+.29,'ap_metal',C_('#6d7274'),'fklrt') for x in np.arange(-L/2+.6,L/2,1.2)]
    roofed((-143.5,-318.),(-172.5,-353.),6.2,3.5,0); roofed((-168.,-357.),(-145.5,-376.),6.2,3.5,1)
    z=D.h(-140,-352)+.12; wc=C_('#cfccc4'); W=(.3,.3,.5)
    P=clean([(-135.5,-336.),(-141.,-347.),(-150.,-357.5),(-142.5,-365.5),(-129.,-341.)]); EE=edges(P); q.poly([tuple(p) for p in P],z+3.6,'ap_roof',C_('#7f8587'))
    for e in EE:
        q.at(e.p0,e.d,e.n,z); q.pane(0,e.L,-2.,3.6,0,'ap_wall',wc); q.box(-.1,e.L+.1,-.15,.12,3.45,3.85,'ap_metal',C_('#6d7274'),'fklrtb'); n=max(1,int(e.L/3.4))
        for i in range(n): x=e.L*(i+.5)/n; dr=i%3==1; q.pane(x-(.6 if dr else 1.),x+(.6 if dr else 1.),.05 if dr else .95,2.3,.03,'ap_win',MAIN,W); q.box(x-(.7 if dr else 1.1),x+(.7 if dr else 1.1),0,.06,2.3,2.38,'ap_metal',C_('#5d6265'),'ftblr')
    t=math.atan2(12.,9.5); L_,B_,h=13.5,4.6,3.5; q.turn(-147.6,-346.6,t,z); q.box(-L_/2,L_/2,-B_/2,B_/2,-2.,h,'ap_wall',C_('#e3ded4'),'fklr'); rc=C_('#8f3f3a'); a,b,p=L_/2+.35,B_/2+.35,1.05
    q.q4((-a,b,h-.05),(a,b,h-.05),(a,0,h+p),(-a,0,h+p),'ap_metal',rc); q.q4((a,-b,h-.05),(-a,-b,h-.05),(-a,0,h+p),(a,0,h+p),'ap_metal',rc); [q.q4((x,-B_/2,h),(x,B_/2,h),(x,0,h+p-.05),(x,0,h+p-.05),'ap_wall',C_('#e3ded4')) for x in(-L_/2,L_/2)]
    for x in(-4.8,-1.6,1.6,4.8): q.pane(x-.8,x+.8,.9,2.2,B_/2+.03,'ap_win',MAIN,W); q.q4((x+.8,-B_/2-.03,.9),(x-.8,-B_/2-.03,.9),(x-.8,-B_/2-.03,2.2),(x+.8,-B_/2-.03,2.2),'ap_win',MAIN,W)
    q.turn(-169.8,-355.6,t,D.h(-169.8,-355.6)); q.box(-3.,3.,-2.6,2.6,.1,3.1,'ap_wall',C_('#e9e9e5'),'fklrt')                  # 흰 관리실
def parking(q,b,r):
    """지상 주차장: 땅을 따라 기운 바닥, 칸 선, 가운데 화단, 세워 둔 차, 조명 기둥"""
    c,a,L,W=obb(b['p']); u,v=np.array([math.cos(a),math.sin(a)]),np.array([-math.sin(a),math.cos(a)]); n,k=max(2,int(L/7)),max(2,int(W/7)); X=np.linspace(-L/2,L/2,n+1); Y=np.linspace(-W/2,W/2,k+1); Z=hhv(np.array([[c+u*x+v*y for x in X] for y in Y]))
    def zz(x,y): i=min(max((x+L/2)/L*n,0),n-1e-6); j=min(max((y+W/2)/W*k,0),k-1e-6); I,J_=int(i),int(j); f,g=i-I,j-J_; return Z[J_,I]*(1-f)*(1-g)+Z[J_,I+1]*f*(1-g)+Z[J_+1,I]*(1-f)*g+Z[J_+1,I+1]*f*g+.14
    def sl(x0,x1,y0,y1,dz,m,col,st_=7.):
        N=max(1,int(abs(x1-x0)/st_)); K_=max(1,int(abs(y1-y0)/st_)); P=[]
        for i in range(N):
            for j in range(K_): A=[(x0+(x1-x0)*(i+e)/N,y0+(y1-y0)*(j+g)/K_) for e,g in((0,0),(1,0),(1,1),(0,1))]; P.append([(*(c+u*x+v*y),zz(x,y)+dz) for x,y in A])
        q.raw(np.array(P),m,col)
    P=[]
    for i in range(n):
        for j in range(k): P.append([(*(c+u*X[i+e]+v*Y[j+g]),Z[j+g,i+e]+.14) for e,g in((0,0),(1,0),(1,1),(0,1))])
    q.raw(np.array(P),'ap_pave',C_('#a29c92')); e=[(x,-W/2) for x in X]+[(L/2,y) for y in Y[1:]]+[(x,W/2) for x in X[::-1][1:]]+[(-L/2,y) for y in Y[::-1][1:]]; q.raw(np.array([[(*(c+u*x1+v*y1),zz(x1,y1)),(*(c+u*x0+v*y0),zz(x0,y0)),(*(c+u*x0+v*y0),zz(x0,y0)-1.2),(*(c+u*x1+v*y1),zz(x1,y1)-1.2)] for (x0,y0),(x1,y1) in zip(e,e[1:])]),'ap_wall',C_('#b3aea4')); W_=C_('#dedfda')
    CARS=['#e9e9e6','#e9e9e6','#d9dadb','#1c1e21','#2a2d31','#8a8e92','#b9bcbf','#5a6068','#3d4a5c','#6e2b2b']; y=-W/2+7
    while y+10.4<W/2-5:
        sl(-L/2+7,L/2-7,y+4.6,y+5.8,.012,'ap_roof',C_('#5f6b45'))
        for t in(0,5.8):
            for x in np.arange(-L/2+7,L/2-6.9,2.5):
                sl(x-.05,x+.05,y+t,y+t+4.6,.012,'ap_roof',W_)
                if x+2.5<L/2-7 and r.random()<.55: p=c+u*(x+1.25)+v*(y+t+2.3+r.uniform(-.2,.2)); q.turn(*p,a+math.pi/2+(math.pi if t else 0),zz(x+1.25,y+t+2.3)); car(q,C_(r.choice(CARS)),r)
        for x in np.arange(-L/2+18,L/2-10,28.): p=c+u*x+v*(y+5.2); q.turn(*p,a,zz(x,y+5.2)); q.cyl(0,0,0,6.5,.07,'ap_metal',C_('#5a5f63'),6); [q.box(-.12,.12,min(0,s*1.1),max(0,s*1.1),6.45,6.55,'ap_metal',C_('#5a5f63'),'fklrtb') for s in(-1,1)]; [q.box(-.09,.09,s*.8-.25,s*.8+.25,6.43,6.45,'ap_lamp',MAIN,'b') for s in(-1,1)]
        y+=17.5
def car(q,col,r):
    """세워 둔 차(+x 앞): 몸통, 유리, 바퀴"""
    h=r.choice([0,0,.22]); L=2.25; w=.92; gl=C_('#ffffff'); S=[(-L,.35),(-L,.82+h*.4),(-L+.1,.95+h*.5),(L-1.1,.95+h*.4),(L-.12,.78+h*.3),(L,.6),(L,.35)]; T=[(-L+(.75 if not h else .2),.94+h*.5),(-L+(1.25 if not h else .5),1.42+h),(L-2.1,1.42+h),(L-1.15,.94+h*.4)]
    for A,W0,W1,m,cc in((S,w,w,'ap_metal',col),(T,w-.08,w-.2,'ap_win',gl)):
        for (x0,z0),(x1,z1) in zip(A,A[1:]):
            f=lambda z:W0 if A is S or z<1.1 else W1; top=A is T and abs(z0-z1)<.01; q.q4((x0,f(z0),z0),(x1,f(z1),z1),(x1,-f(z1),z1),(x0,-f(z0),z0),'ap_metal' if top else m,col if top else cc,(0,0,0))
        for s_ in(-1,1):
            i=len(q.v); q.v+=[(x,s_*(W0 if A is S or z<1.1 else W1),z) for x,z in A]; e=len(A)
            for t in range(1,e-1): q.f.append((i,i+t,i+t+1,-1) if s_<0 else(i,i+t+1,i+t,-1)); q.m.append(m); q.c.append(cc); q.w.append(N0)
    for x in(-1.35,1.35):
        for y in(-w+.02,w-.2): q.box(x-.32,x+.32,y,y+.18,0,.62,'ap_metal',C_('#121314'),'fklr')
# ================================================================ 단지 안 바닥: 길, 놀이터, 마당, 운동장
VERP='p5'; _PD=[]
_DL={}
def _dil(m,e):
    """마스크를 e m 만큼 부풀린 것(한 번만 계산)"""
    k=int(round(e/D.PX)); q=(id(m),k)
    if len(_DL)>24: _DL.clear()
    if q not in _DL:
        o=m>0
        for _ in range(k): t=o.copy(); t[1:]|=o[:-1]; t[:-1]|=o[1:]; u=t.copy(); u[:,1:]|=t[:,:-1]; u[:,:-1]|=t[:,1:]; o=u if _%3 else o|(t&u); o=o|t
        _DL[q]=(o,m)
    return _DL[q][0]
def _free(P,mk):
    """점들이 비어 있는지: mk=[(마스크, 여유 m)]"""
    P=np.asarray(P,float).reshape(-1,2); I=((P[:,0]+D.R0)/D.PX).astype(int); J_=((P[:,1]+D.R0)/D.PX).astype(int); ok=(I>8)&(J_>8)&(I<D.NM-9)&(J_<D.NM-9); I=np.clip(I,0,D.NM-1); J_=np.clip(J_,0,D.NM-1)
    for m,e in mk: ok&=~_dil(m,e)[J_,I]
    return ok
def _seg(a,b,d=2.): n=max(2,int(math.dist(a,b)/d)+1); return np.linspace(a,b,n)
def plan():
    """단지 안 바닥 배치. 결과는 [dict(k=종류, ..)]. 길 way: p 꺾은선, w 폭 / 원 disc: c, r / 네모 rect: c, a 각도, L, W / 물건 at: c, a"""
    if _PD: return _PD
    f=f'{CACHE}/plan_{VERP}.json'
    if os.path.exists(f): _PD.extend(json.load(open(f))); return _PD
    D.load(); G=comps()['G']; road,bld,wat,site,camp=[D.mask(q) for q in('road','bld','water','site','camp')]; hard=[(site,3.),(camp,3.),(wat,4.)]; out=[]; by={}
    for b in D.BLDS:
        if b['ty']=='apartments' and b['area']>=150: by.setdefault(comp(b),[]).append(b)
    big=np.asarray(G)
    for b in D.BLDS:                                                     # 학교 운동장
        if b['ty']!='school' or b['area']<900: continue
        c0,a,_,_=obb(b['p']); best=None
        for L,W in((82,48),(66,40),(52,32),(40,26)):
            for t in(a,a+math.pi/2):
                u,v=np.array([math.cos(t),math.sin(t)]),np.array([-math.sin(t),math.cos(t)]); S=np.array([(x,y) for x in np.linspace(-L/2,L/2,14) for y in np.linspace(-W/2,W/2,9)])
                for dx in range(-110,111,10):
                    for dy in range(-110,111,10):
                        c=c0+u*dx+v*dy; q=c+S[:,:1]*u+S[:,1:]*v
                        if best and best[0]<=math.hypot(dx,dy): continue
                        if _free(q,[(bld,4.),(road,4.),*hard]).all() and not any(z['k']=='field' and math.dist(z['c'],c)<(z['L']+L)*.5+4 for z in out) and not any(D.at('road',*w) for w in _seg(c0,c)): best=(math.hypot(dx,dy),c.tolist(),t,L,W)
            if best: break
        if best: hs=[D.h(*(np.array(best[1])+np.array([math.cos(best[2]),math.sin(best[2])])*q)) for q in(-best[3]/2,best[3]/2)]; out.append(dict(k='field',c=best[1],a=best[2],L=best[3],W=best[4],g=0,near=b['d'])) if abs(hs[0]-hs[1])<5 else None
    fm=np.zeros_like(bld)
    from PIL import Image,ImageDraw
    im=Image.fromarray(fm); dr=ImageDraw.Draw(im); [dr.polygon(D._px(z),fill=255) for z in(_rect(q) for q in out)]; fm=np.asarray(im)
    hard=hard+[(fm,3.)]
    for g,B in by.items():
        if not g: continue
        r=R_(g*31+7); near=min(b['d'] for b in B); other=(big!=g).astype('uint8'); lanes=[]; doors=[]
        for b in B:                                                      # 북쪽 접근로: 계단실 앞을 지나는 폭 5 m 길
            for e in edges(clean(b['p'])):
                if e.k!='back' or e.L<11: continue
                for k,x0,x1 in layout(e,r):
                    if k=='C': doors.append((e.p0+e.d*(x0+x1)/2,e.n))
                q=_seg(e.p0-e.d*5+e.n*6.6,e.p1+e.d*5+e.n*6.6); ok=_free(q,[(bld,3.2),(road,3.5),(other,2.),*hard]); best=(0,0); i=0
                while i<len(q):
                    if ok[i]:
                        j=i
                        while j+1<len(q) and ok[j+1]: j+=1
                        if j-i>best[1]-best[0]: best=(i,j)
                        i=j+1
                    else: i+=1
                if best[1]-best[0]>5: lanes.append((q[best[0]],q[best[1]]))
        for a,c in lanes: out.append(dict(k='way',p=[a.tolist(),c.tolist()],w=5.,g=g))
        N=[];own=[]
        for i,(a,c) in enumerate(lanes):
            for t in(0,.5,1): N.append(a+(c-a)*t); own.append(i)
        E=[]
        for i in range(len(N)):
            for j in range(i+1,len(N)):
                if own[i]==own[j]: continue
                l=float(np.hypot(*(N[i]-N[j])))
                if l<75: E.append((l,i,j))
        E.sort(); par=list(range(len(lanes))); fd=lambda x:x if par[x]==x else fd(par[x]); extra=0
        for l,i,j in E:                                                  # 가까운 길끼리 잇는다(건물을 뚫지 않는 것만)
            a,b_=fd(own[i]),fd(own[j]); new=a!=b_
            if not new and(extra>len(lanes)*.35 or r.random()>.12 or l<22): continue
            if l>4 and not _free(_seg(N[i],N[j]),[(bld,3.),(road,2.),(other,1.),*hard]).all(): continue
            par[a]=b_; extra+=not new; m=(N[i]+N[j])/2; v=N[j]-N[i]; n=np.array([-v[1],v[0]])/max(l,1e-6); bow=m+n*r.uniform(-.10,.10)*l; T=np.linspace(0,1,7)[:,None]; q=(1-T)**2*N[i]+2*T*(1-T)*bow+T**2*N[j]; q=q if _free(q,[(bld,2.5),(road,1.),*hard]).all() else np.array([N[i],N[j]]); out.append(dict(k='way',p=q.tolist(),w=4.2 if new else 3.,g=g))
        for d,n in doors:                                                # 현관에서 접근로까지
            q=np.array([d+n*2.2,d+n*6.6]); out.append(dict(k='way',p=q.tolist(),w=3.4,g=g))
        gates=0; cand=[]
        for i,p in enumerate(N):                                         # 큰길로 나가는 길
            if i%3==1: continue
            for t in np.linspace(0,6.283,17)[:-1]:
                v=np.array([math.cos(t),math.sin(t)]); 
                for l in range(8,46,2):
                    if D.at('road',*(p+v*l)): cand.append((l,i,t)); break
        cand.sort(key=lambda q:q[0]); used=[]
        for l,i,t in cand:
            p=N[i]; v=np.array([math.cos(t),math.sin(t)]); q=p+v*(l+1)
            if gates>=max(2,len(B)//7) or any(np.hypot(*(q-u))<70 for u in used) or not _free(_seg(p,p+v*(l-2)),[(bld,4.),*hard]).all(): continue
            used.append(q); gates+=1; out.append(dict(k='way',p=[p.tolist(),q.tolist()],w=6.4,g=g)); out.append(dict(k='gate',c=(p+v*max(l-8,l*.5)).tolist(),a=t,g=g,near=near)) if l>9 else None
        # 넓은 빈 자리: 놀이터, 정자 마당, 운동 마당
        A=np.concatenate([np.array(b['p']) for b in B]); lo,hi=A.min(0)-20,A.max(0)+20; xs,ys=np.arange(lo[0],hi[0],5.),np.arange(lo[1],hi[1],5.); X,Y=np.meshgrid(xs,ys); C=np.stack([X.ravel(),Y.ravel()],1); C=C[_free(C,[(bld,6.),(road,8.),(other,6.),*hard])]
        if not len(C): continue
        ob=[_seg(e.p0,e.p1,2.5) for b in D.BLDS if abs(b['c'][0]-(lo[0]+hi[0])/2)<(hi[0]-lo[0])/2+60 and abs(b['c'][1]-(lo[1]+hi[1])/2)<(hi[1]-lo[1])/2+60 for e in edges(clean(b['p']))]+[_seg(np.array(a),np.array(b_),2.5) for q in out if q['k']=='field' for z in(_rect(q),) for a,b_ in zip(z,z[1:]+z[:1])]; ob=np.concatenate(ob); d=np.concatenate([np.hypot(*(C[i:i+400,None]-ob[None]).transpose(2,0,1)).min(1) for i in range(0,len(C),400)])
        ln=[_seg(np.array(q['p'][i]),np.array(q['p'][i+1]),2.) for q in out if q['g']==g and q['k']=='way' for i in range(len(q['p'])-1)]; ln=np.concatenate(ln) if ln else np.zeros((1,2)); dl=np.concatenate([np.hypot(*(C[i:i+400,None]-ln[None]).transpose(2,0,1)).min(1) for i in range(0,len(C),400)])
        ok=dl<48; C,d,dl=C[ok],d[ok],dl[ok]
        if not len(C): continue
        spot=[]; kinds=['play','plaza','court','play2','plaza','fit','play','court','plaza','play2']; sc=np.minimum(d-3.5,dl-2.8)
        for k in kinds[:max(2,min(10,len(B)//2+1))]:
            q=sc.copy()
            for c,rr in spot: q=np.minimum(q,np.hypot(*(C-c).T)-rr-3)
            i=int((q-dl*.05).argmax()); R=float(min(q[i],{'play':11.,'play2':8.5,'plaza':9.,'court':10.5,'fit':6.5}[k]))
            if R<4.6: break
            c=C[i]; spot.append((c,R)); j=np.hypot(*(ln-c).T).argmin(); v=ln[j]-c; l=np.hypot(*v); u=v/max(l,1e-6)
            if k=='court' and R<7.6: k='fit'
            if not _free(_seg(c+u*(R-.5),ln[j]),[(bld,1.),(fm,1.)]).all(): sc=np.where(np.hypot(*(C-c).T)<6,-9,sc); spot.pop(); continue
            out.append(dict(k=k,c=c.tolist(),r=R,a=math.atan2(u[1],u[0]),g=g,near=near)); out.append(dict(k='way',p=[(c+u*(R-.5)).tolist(),ln[j].tolist()],w=2.4,g=g))
    os.makedirs(CACHE,exist_ok=True); t=f'{f}.{os.getpid()}'; json.dump(out,open(t,'w')); os.replace(t,f); _PD.extend(out); return _PD
def _rect(q): u,v=np.array([math.cos(q['a']),math.sin(q['a'])]),np.array([-math.sin(q['a']),math.cos(q['a'])]); c=np.array(q['c']); return [tuple(map(float,c+u*x*q['L']/2+v*y*q['W']/2)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
def ribbon(p,w):
    """꺾은선 → 다각형(양옆 선)"""
    p=np.asarray(p,float); t=np.gradient(p,axis=0); t/=np.maximum(np.hypot(*t.T),1e-9)[:,None]; n=np.stack([-t[:,1],t[:,0]],1)*w/2; return p+n,p-n
def pads():
    """단지 안 길·놀이터·마당·운동장 다각형 [(종류, [(x,y)..])]. 나무와 덤불은 이 위를 피한다"""
    out=[]
    for q in plan():
        if q['k']=='way': a,b=ribbon(q['p'],q['w']); out.append(('way',[tuple(map(float,v)) for v in a]+[tuple(map(float,v)) for v in b[::-1]]))
        elif q['k']=='field': out.append(('field',_rect(q)))
        elif 'r' in q: out.append((q['k'],[(q['c'][0]+q['r']*math.cos(t),q['c'][1]+q['r']*math.sin(t)) for t in np.linspace(0,6.283,17)[:-1]]))
    return out
def hh(x,y):
    """실제 땅 높이: sur_land 가 이미 올라와 있으면 그 값"""
    m=sys.modules.get('sur_land')
    if m is not None and hasattr(m,'H') and HB[0] and os.environ.get('APT_NOLAND')!='1':
        try: return float(m.H(x,y))
        except Exception: HB[0]=False
    return D.h(x,y)
HB=[True]
def hhv(P):
    """점 여럿의 땅 높이를 한꺼번에"""
    P=np.asarray(P,float); m=sys.modules.get('sur_land')
    if m is not None and hasattr(m,'HH') and HB[0] and os.environ.get('APT_NOLAND')!='1':
        try: return np.asarray(m.HH(P[...,0].ravel(),P[...,1].ravel()),float).reshape(P.shape[:-1])
        except Exception: HB[0]=False
    return np.array([D.h(*p) for p in P.reshape(-1,2)]).reshape(P.shape[:-1])
def drape(q,p,w,dz,m,col,step=1.6,nx=4,skirt=.4):
    """땅에 붙는 띠. 가장자리는 아래로 접혀 경계석이 된다"""
    p=np.asarray(p,float); s=[p[0]]
    for a,b in zip(p,p[1:]): n=max(1,int(np.hypot(*(b-a))/step)); s+=[a+(b-a)*(i+1)/n for i in range(n)]
    A,B=ribbon(s,w); X=np.stack([A+(B-A)*i/(nx-1) for i in range(nx)],1); Z=hhv(X); Z=np.maximum(Z,Z.mean(1,keepdims=True))*.5+Z*.5+dz; V=np.concatenate([X,Z[...,None]],2); a,b,c,d=V[:-1,:-1],V[:-1,1:],V[1:,1:],V[1:,:-1]; F=np.stack([b,a,d,c],2).reshape(-1,4,3); q.raw(F[:,::-1] if np.cross(F[0,1]-F[0,0],F[0,2]-F[0,0])[2]<0 else F,m,col)
    for r,sg in((0,1),(nx-1,-1)): u=V[:,r]; k=np.array([0,0,skirt]); f=np.stack([u[:-1],u[1:],u[1:]-k,u[:-1]-k],1); q.raw(f if sg>0 else f[:,::-1],'ap_wall',C_('#b9b4aa'))
def disc(q,c,R,dz,m,col,fn=None,n=28,rings=5,a0=0.,sq=1.):
    """땅에 붙는 둥근 바닥. fn(x,y)→색 을 주면 칸마다 색을 정한다"""
    T=np.linspace(0,2*np.pi,n+1); rr=np.linspace(0.,R,rings+1); wob=lambda t:1+.07*math.sin(2*t+a0)+.05*math.sin(3*t+1.7*a0); z0=np.mean([hh(c[0]+R*.6*math.cos(t),c[1]+R*.6*math.sin(t)) for t in T[::4]]); P=[[(c[0]+r*wob(t)*math.cos(t),c[1]+r*wob(t)*math.sin(t)*sq) for t in T] for r in rr]; G_=hhv(np.array(P)); Z=[[z0*(1-.7*(r/R)**3)+float(g)*.7*(r/R)**3+dz for g in row] for r,row in zip(rr,G_)]; f=[]; cl=[]
    for i in range(rings):
        for j in range(n): f.append([(*P[i][j],Z[i][j]),(*P[i+1][j],Z[i+1][j]),(*P[i+1][j+1],Z[i+1][j+1]),(*P[i][j+1],Z[i][j+1])]); m_=np.mean([P[i][j],P[i+1][j+1]],0)-np.array(c); cl.append(fn(*m_) if fn else col)
    q.raw(np.array(f),m,np.array(cl)); e=np.array([(*P[-1][j],Z[-1][j]) for j in range(n+1)]); k=np.array([0,0,.5]); q.raw(np.stack([e[:-1]-k,e[1:]-k,e[1:],e[:-1]],1),'ap_wall',C_('#b9b4aa')); return z0+dz
def pool(x,y,z,k=1.,col=(1.,.78,.52)):
    """바닥에 고인 불빛 한 자리"""
    o=put(obj('pool',lambda q:q.q4((-5,-5,0),(5,-5,0),(5,5,0),(-5,5,0),'ap_pool')),x,y,z,(*[c*k for c in col],1)); o.visible_shadow=False; return o
# ---------------------------------------------------------------- 마당에 놓는 물건(메시 하나를 여러 번 놓는다)
_OB={}
def obj(key,fn):
    if key not in _OB or _OB[key].name not in bpy.data.meshes: q=Q(); q.at((0,0),(1,0),(0,1)); fn(q); _OB[key]=q.mesh('o_'+key)
    return _OB[key]
def lampm(q): q.cyl(0,0,0,.25,.09,'ap_metal',C_('#3c4043'),8); q.cyl(0,0,.25,4.1,.05,'ap_metal',C_('#3c4043'),8); q.box(-.04,.75,-.05,.05,4.06,4.14,'ap_metal',C_('#3c4043'),'fklrtb'); q.box(.28,.72,-.045,.045,4.045,4.06,'ap_lamp',MAIN,'b')
def benchm(q): q.box(-.9,.9,-.22,.22,.40,.46,'ap_metal',C_('#8a6847'),'fklrtb'); q.box(-.9,.9,-.27,-.22,.52,.85,'ap_metal',C_('#8a6847'),'fklrtb'); [q.box(x-.03,x+.03,-.25,.2,0,.42,'ap_metal',C_('#3c4043'),'fklr') for x in(-.7,.7)]
def pavil(q):
    """정자: 여덟 기둥이 아닌 네 기둥, 낮은 우진각 지붕과 마루"""
    w=2.3; q.box(-w,w,-w,w,.35,.5,'ap_metal',C_('#7b5c40'),'fklrtb'); [q.box(x-.1,x+.1,y-.1,y+.1,0,2.8,'ap_metal',C_('#5e4430'),'fklr') for x in(-w+.2,0,w-.2) for y in(-w+.2,w-.2)]; q.box(-w-.1,w+.1,-w-.1,w+.1,2.7,2.9,'ap_metal',C_('#5e4430'),'fklrb'); e=w+.9; c=[(-e,-e,2.75),(e,-e,2.75),(e,e,2.75),(-e,e,2.75)]
    for i in range(4): a,b=c[i],c[(i+1)%4]; t=[(-.5,0,4.25),(.5,0,4.25)]; A=Vector(a); B_=Vector(b); up=[Vector((max(-.5,min(.5,v.x)),0,4.25)) for v in(B_,A)]; q.q4(b,a,tuple(up[1]),tuple(up[0]),'ap_roof',C_('#4a4f52')) if up[0]!=up[1] else(q.v.extend([b,a,tuple(up[0])]),q.f.append((len(q.v)-3,len(q.v)-2,len(q.v)-1,-1)),q.m.append('ap_roof'),q.c.append(C_('#4a4f52')),q.w.append(N0))
    for s in(-1,1): q.box(-w+.3,w-.3,s*(w-.25)-.03,s*(w-.25)+.03,.85,.92,'ap_metal',C_('#5e4430'),'fklrtb')
def pergm(q):
    """그늘시렁: 기둥 여섯과 살 지붕, 긴 의자"""
    for x in(-3.6,0,3.6):
        for y in(-1.4,1.4): q.box(x-.08,x+.08,y-.08,y+.08,0,2.7,'ap_metal',C_('#4b4f52'),'fklr')
    for y in(-1.4,1.4): q.box(-4.1,4.1,y-.07,y+.07,2.7,2.9,'ap_metal',C_('#4b4f52'),'fklrtb')
    for i in range(24): x=-4.+i*8/23; q.box(x-.03,x+.03,-1.95,1.95,2.9,3.04,'ap_metal',C_('#8a6847'),'fklrtb')
    for x in(-1.8,1.8): q.box(x-1.2,x+1.2,-1.1,-.65,.38,.46,'ap_metal',C_('#8a6847'),'fklrtb'); q.box(x-1.1,x+1.1,-1.0,-.75,0,.38,'ap_metal',C_('#4b4f52'),'fklr')
def playm(q,v=0):
    """조합 놀이대: 층계 탑 둘, 지붕, 그물다리, 미끄럼틀"""
    A=[C_(c) for c in(('#3f7f8f','#d98b3a','#e7e3d8'),('#b5533c','#5b8a5a','#efe6cf'))[v%2]]; W=C_('#8d6e4e')
    for i,(x,h) in enumerate(((-2.6,1.5),(2.2,2.1))):
        for a in(-.8,.8):
            for b in(-.8,.8): q.cyl(x+a,b,0,h+2.2,.07,'ap_metal',W,7)
        q.box(x-.85,x+.85,-.85,.85,h-.1,h,'ap_metal',A[2],'fklrtb'); e=1.15; t=(x,0,h+3.1); c=[(x-e,-e,h+2.15),(x+e,-e,h+2.15),(x+e,e,h+2.15),(x-e,e,h+2.15)]
        for j in range(4): k=len(q.v); q.v+=[c[(j+1)%4],c[j],t]; q.f.append((k,k+1,k+2,-1)); q.m.append('ap_metal'); q.c.append(A[i]); q.w.append(N0)
        for y in(-.85,.82): q.box(x-.8,x+.8,y,y+.03,h+.15,h+.8,'ap_metal',A[1-i],'fklrt')
    q.q4((-1.75,-.5,1.5),(1.35,-.5,2.1),(1.35,.5,2.1),(-1.75,.5,1.5),'ap_metal',A[2])
    for y in(-.5,.5): q.tube([(-1.75,y,2.4),(1.35,y,3.0)],.03,'ap_metal',W,5)
    for x,y,h,dx in((3.05,0,2.1,1),(-3.45,0,1.5,-1)):                       # 미끄럼틀
        L=h*1.7; P=[(x,h),(x+dx*L*.35,h*.62),(x+dx*L*.75,h*.2),(x+dx*L,.22),(x+dx*(L+.5),.2)]
        for (x0,z0),(x1,z1) in zip(P,P[1:]): q.q4((x0,-.3,z0),(x1,-.3,z1),(x1,.3,z1),(x0,.3,z0),'ap_metal',A[1]); [q.box(min(x0,x1),max(x0,x1),s*.3-.02,s*.3+.02,min(z0,z1),max(z0,z1)+.2,'ap_metal',A[1],'fk') for s in(-1,1)]
    for i in range(6): q.box(-2.6+.0-.4,-2.6+.4,-1.1-i*.22,-.9-i*.22,1.2-i*.24,1.26-i*.24,'ap_metal',W,'fklrtb')
def swingm(q):
    for x in(-1.9,1.9): q.tube([(x,-1.,0),(x,0,2.4),(x,1.,0)],.045,'ap_metal',C_('#c5643a'),6)
    q.tube([(-1.9,0,2.4),(1.9,0,2.4)],.05,'ap_metal',C_('#c5643a'),6)
    for x in(-.8,.8): [q.tube([(x+d,0,2.38),(x+d,.12,.5)],.012,'ap_metal',C_('#9aa0a3'),3) for d in(-.22,.22)]; q.box(x-.24,x+.24,.02,.22,.46,.5,'ap_metal',C_('#2a2d30'),'fklrtb')
def fitm(q):
    for i,x in enumerate((-2.2,0,2.2)): q.cyl(x,0,0,1.5+i*.25,.06,'ap_metal',C_('#4d7a55'),7); q.tube([(x-.5,0,1.2+i*.2),(x+.5,0,1.2+i*.2)],.03,'ap_metal',C_('#d9a441'),5); q.box(x-.3,x+.3,-.35,-.1,.4,.5,'ap_metal',C_('#4b4f52'),'fklrtb')
def gatem(q):
    """단지 문주: 돌 기둥과 얇은 지붕판. 이름은 넣지 않는다. y 방향으로 길을 가로지른다"""
    for y in(-6.2,6.2): q.box(-.6,.6,y-.55,y+.55,0,5.6,'ap_wall',C_('#a89c8b'),'fklrt'); q.box(-.62,-.6,y-.3,y+.3,.6,5.,'ap_lamp',MAIN,'l') if 0 else None
    q.box(-1.5,1.5,-9.4,7.6,5.6,5.95,'ap_metal',C_('#4c4f52'),'fklrtb'); q.box(-1.2,1.2,-6.8,6.8,5.56,5.6,'ap_metal',C_('#a07c58'),'b'); [q.box(-.08,.08,y-.8,y+.8,5.53,5.56,'ap_lamp',MAIN,'b') for y in(-4,0,4)]; q.box(-1.3,1.3,-9.2,-6.9,0,2.9,'ap_wall',C_('#d8d4cb'),'fklrt'); q.box(-1.32,-1.3,-8.9,-7.2,1.0,2.4,'ap_win',MAIN,'l',(.3,.95,.8)); q.box(1.3,1.32,-8.9,-7.2,1.0,2.4,'ap_win',MAIN,'r',(.4,.95,.8))
def rampm(q):
    """지하 주차장 출입구 지붕: 둥근 투명 지붕과 낮은 벽, 안은 어둡다. +x 가 들어가는 쪽"""
    L=15.; W=3.6
    for y in(-W,W): q.box(-L/2,L/2,min(y,y+.25*(1 if y>0 else -1)),max(y,y+.25*(1 if y>0 else -1)),-1,1.15,'ap_wall',C_('#b8b1a5'),'fklrt')
    S=[(W*math.cos(t),1.15+2.5*math.sin(t)) for t in np.linspace(0,math.pi,11)]
    for (y0,z0),(y1,z1) in zip(S,S[1:]): q.q4((-L/2,y0,z0),(L/2,y0,z0),(L/2,y1,z1),(-L/2,y1,z1),'ap_canopy',MAIN)
    for x in np.linspace(-L/2,L/2,7): q.tube([(x,y,z) for y,z in S],.05,'ap_metal',C_('#8b9295'),4)
    q.q4((L/2-.3,-W,-.5),(L/2-.3,W,-.5),(L/2-.3,W,1.2),(L/2-.3,-W,1.2),'ap_metal',C_('#15171a')); q.q4((-L/2,-W,.06),(L/2,-W,.05),(L/2,W,.05),(-L/2,W,.06),'ap_roof',C_('#55585a'))
def terrain_things():
    """배치(plan)를 실제 모양으로"""
    GR={}; r=R_(77); WC=C_('#b3aca0'); n0=0
    def gq(c): return GR.setdefault((int(c[0]//600),int(c[1]//600)),Q())
    def put_(me,x,y,a,z=None,s=1.): o=put(me); o.matrix_world=Matrix.Translation((x,y,hh(x,y)+.1 if z is None else z))@Matrix.Rotation(a,4,'Z')@Matrix.Scale(s,4); return o
    for i,p in enumerate(plan()):
        k=p['k']; c=p.get('c') or p['p'][0]; q=gq(c); near=lod(dict(c=c,d=math.hypot(*c)))
        if k=='way':
            w=p['w']; drape(q,p['p'],w,.12+.012*(i%5)/5,'ap_pave',C_(['#b5ada0','#aaa79f','#b9ae9c'][p['g']%3]) if w>2.5 else C_('#a99e8d'))
            if near<2:                                                    # 보행등, 긴 의자
                L=0.; P=np.array(p['p']); T=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
                for s in np.arange(6,T[-1]-3,17.):
                    j=min(int(np.searchsorted(T,s,'right'))-1,len(P)-2); d=(P[j+1]-P[j])/max(T[j+1]-T[j],1e-6); u=P[j]+d*(s-T[j]); n=np.array([-d[1],d[0]])*(1 if int(s)%2 else -1); v=u+n*(w/2+.35)
                    if D.at('road',*v) or D.at('bld',*v): continue
                    put_(obj('lamp',lampm),*v,math.atan2(-n[1],-n[0])); pool(*(v-n*.6),hh(*(v-n*.6))+.2)
                    if near==0 and w>2.5 and r.random()<.45: v=u+n*(w/2+.6)+d*4; put_(obj('bench',benchm),*v,math.atan2(-n[1],-n[0])-math.pi/2)
        elif k in('play','play2'):
            v=r.randrange(2); pal=[C_(x) for x in((('#b98a5e','#5f8fa0','#c7b58f','#7fa3a0')),(('#7e9a62','#c98d4c','#b9ad93','#5e8796')))[v]]; o=r.uniform(0,99); f=lambda x,y:pal[0] if noise.noise(Vector((x*.16+o,y*.16,1.)))>.12 else pal[1] if noise.noise(Vector((x*.13-o,y*.13,4.)))>.05 else pal[2]
            z=disc(q,c,p['r'],.13,'ap_rub',pal[0],f,36,8,a0=o); s=min(1.,p['r']/9.)
            if near<2: ca,sa=math.cos(p['a']+1.2),math.sin(p['a']+1.2); put_(obj(f'play{v}',lambda u,v=v:playm(u,v)),*c,p['a']+1.2,z,s); put_(obj('swing',swingm),c[0]-sa*p['r']*.52,c[1]+ca*p['r']*.52,p['a']+1.2,z,s); [put_(obj('bench',benchm),c[0]+p['r']*.93*math.cos(t),c[1]+p['r']*.93*math.sin(t),t+math.pi/2,z) for t in(p['a']+.5,p['a']+2.6,p['a']+4.)]
        elif k=='plaza':
            z=disc(q,c,p['r'],.12,'ap_pave',C_('#a59c8d'),lambda x,y:C_('#8f887c') if int(math.hypot(x,y)/1.7)%2 else C_('#b8b0a2'),32,6,a0=0.)
            if near<2: put_(obj('pavil',pavil) if i%2 else obj('perg',pergm),*c,p['a'],z); [put_(obj('bench',benchm),c[0]+p['r']*.75*math.cos(t),c[1]+p['r']*.75*math.sin(t),t+math.pi/2,z) for t in np.arange(0,6.2,1.57)+p['a']+.78]
        elif k=='fit':
            z=disc(q,c,p['r'],.12,'ap_rub',C_('#8f6a54'),None,28,4,a0=1.); near<2 and put_(obj('fit',fitm),*c,p['a'],z)
        elif k=='court':
            z=max(hh(c[0]+x,c[1]+y) for x in(-6,0,6) for y in(-6,0,6))+.12; a=p['a']; L,W=min(p['r']*1.62,15.),min(p['r']*.95,8.4); q.turn(*c,a,z); q.box(-L/2,L/2,-W/2,W/2,-1.2,0,'ap_rub',C_('#7c4a3f'),'fklrt'); x,y=L/2-1.,W/2-1.; q.q4((-x,y,.012),(x,y,.012),(x,-y,.012),(-x,-y,.012),'ap_rub',C_('#4f7561')); w=C_('#e6e6e0')
            for u in(-x,-x*.3,x*.3,x): q.q4((u-.04,y,.02),(u+.04,y,.02),(u+.04,-y,.02),(u-.04,-y,.02),'ap_roof',w)
            for v in(-y,y,0): q.q4((-x,v+.04,.02),(x,v+.04,.02),(x,v-.04,.02),(-x,v-.04,.02),'ap_roof',w)
            q.pane(-.01,.01,.8,1.5,0,'ap_metal',w); q.q4((0,-y-.3,.75),(0,y+.3,.75),(0,y+.3,1.5),(0,-y-.3,1.5),'ap_rail',C_('#e6e6e0')); [q.box(-.04,.04,s*(y+.3)-.04,s*(y+.3)+.04,0,1.55,'ap_metal',C_('#4b4f52'),'fklrt') for s in(-1,1)]
        elif k=='field':
            a=p['a']; L,W=p['L'],p['W']; turf=int(abs(c[0]))%3==0; u,v=np.array([math.cos(a),math.sin(a)]),np.array([-math.sin(a),math.cos(a)]); G=[[c[0]+u[0]*x+v[0]*y,c[1]+u[1]*x+v[1]*y,1.] for x in np.linspace(-L/2,L/2,9) for y in np.linspace(-W/2,W/2,6)]; A_=np.array(G); H_=hhv(A_[:,:2]); cf=np.linalg.lstsq(A_,H_,rcond=None)[0]; off=float((H_-A_@cf).max())*.6+.10          # 기운 평면 하나로 다진 바닥
            pt=lambda x,y,e=0.:(lambda w_:(w_[0],w_[1],cf[0]*w_[0]+cf[1]*w_[1]+cf[2]+off+e))(np.array(c)+u*x+v*y); rc=lambda x0,x1,y0,y1,e,m,cc:q.raw(np.array([[pt(x0,y0,e),pt(x1,y0,e),pt(x1,y1,e),pt(x0,y1,e)]]),m,cc)
            rc(-L/2,L/2,-W/2,W/2,0,'ap_sand' if not turf else 'ap_rub',C_('#ac9678') if not turf else C_('#94503f')); E4=[(-L/2,-W/2),(L/2,-W/2),(L/2,W/2),(-L/2,W/2)]; q.raw(np.array([[pt(*E4[(j+1)%4]),pt(*E4[j]),pt(*E4[j],-3.),pt(*E4[(j+1)%4],-3.)] for j in range(4)]),'ap_wall',C_('#aaa59b')); x,y=L/2-5.5,W/2-5.5; w=C_('#dcd9cf')
            if turf: rc(-x,x,-y,y,.02,'ap_sand',C_('#566f3c'))
            for t in(-x+1,0,x-1): rc(t-.05,t+.05,-y+1,y-1,.04,'ap_roof',w)
            for t in(-y+1,y-1): rc(-x+1,x-1,t-.05,t+.05,.04,'ap_roof',w)
            for s_ in(-1,1): t=s_*(x-1.2); q.at((0,0),(1,0),(0,1)); q.tube([pt(t,-3.),pt(t,-3.,2.3),pt(t,3.,2.3),pt(t,3.)],.06,'ap_metal',C_('#eceae4'),6)
            q.at((0,0),(1,0),(0,1)); n=int(L/6)                               # 공 막는 그물 울타리(한쪽)
            for j in range(n+1): t=-L/2+L*j/n; q.tube([pt(t,W/2+.4),pt(t,W/2+.4,5.)],.05,'ap_metal',C_('#4f6b5a'),5)
            q.raw(np.array([[pt(L/2,W/2+.4,.2),pt(-L/2,W/2+.4,.2),pt(-L/2,W/2+.4,5.),pt(L/2,W/2+.4,5.)]]),'ap_net',C_('#4f6b5a'))
        elif k=='gate':
            z=hh(*c)+.05; put_(obj('gate',gatem),*c,p['a'],z)
            if near<2:
                t=p['a']; u=np.array(c)+np.array([-math.sin(t),math.cos(t)])*14-np.array([math.cos(t),math.sin(t)])*6
                if _free([u+np.array([math.cos(t),math.sin(t)])*x for x in(-8,-4,0,4,8)],[(D.mask('bld'),4.),(D.mask('road'),3.)]).all(): put_(obj('ramp',rampm),*u,t+math.pi,hh(*u)+.12)
    for k,q in GR.items(): put(q.mesh(f'ground_{k[0]}_{k[1]}'))
# ================================================================ 전부
def cachefile():
    """만든 결과를 파일로 남긴다. 이 파일이나 지도 자료가 바뀌면 새로 만든다(단지 안의 땅 높이가 달라져도)"""
    import hashlib; h=hashlib.md5(SRC+b''.join(open(f,'rb').read() for f in(ROOT+'/data/wide_buildings.json',ROOT+'/data/wide_ways.json'))).hexdigest()[:10]; return f'{CACHE}/build_{h}.blend'
def ground_at(): return hhv(np.array([v for q in plan() for v in(q.get('p') or [q['c']])])[::3])
def load_cache(f):
    """저장본을 연결(link)한다. 물체가 수만 개인 장면에서는 물체를 만들거나 재질을 붙이는 일이 하나에 30 ms 씩 걸려(전체 10분 이상) 피한다.
    연결한 것도 조명 그룹, 색, 재질 노드는 그대로 고칠 수 있다(저장만 안 된다)"""
    t=time.time(); old=set(bpy.data.materials)
    with bpy.data.libraries.load(f,link=True) as(a,b): b.collections=['SUR_apt']
    c=b.collections[0]; COLL[0]=c
    if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
    for m in set(bpy.data.materials)-old:
        n=m.name.split('.')[0]
        if n[:3]=='ap_': M[n]=m
    print('sur_apt 저장본',os.path.basename(f),'물체',len(c.objects),round(time.time()-t,1),'초',flush=True)
def fresh(f):
    """저장본이 있고, 단지 안의 땅 높이가 만들 때와 같은지"""
    return os.path.exists(f) and os.path.exists(f+'.npy') and np.percentile(np.abs(np.load(f+'.npy')-ground_at()),98)<.10
def use_land():
    try:
        if os.environ.get('APT_NOLAND')!='1': import sur_land                                    # 실제 땅 높이(H)를 쓴다. 없으면 D.h
    except Exception as ex: print('sur_apt: sur_land 없이',repr(ex)[:80])
def bake(f):
    """빈 장면에서 만들어 저장본으로 남긴다"""
    mats(); COLL[0]=None; make(); os.makedirs(CACHE,exist_ok=True); g=f'{f}.{os.getpid()}.tmp.blend'; bpy.data.libraries.write(g,{COLL[0]},compress=True); np.save(f+'.npy',ground_at()); os.replace(g,f)
    for q in sorted((CACHE+'/'+q for q in os.listdir(CACHE) if q.startswith('build_') and q.endswith('.blend') and '.tmp' not in q),key=os.path.getmtime)[:-4]: os.remove(q); os.path.exists(q+'.npy') and os.remove(q+'.npy')
def build(ids=None):
    use_land(); f=cachefile(); D.load(); COLL[0]=None
    if ids is not None: mats(); return make(ids)
    try:
        if os.environ.get('APT_NEW')=='1' or not fresh(f):                                        # 저장본이 없으면 따로 띄운 빈 장면에서 만든다(1~3분)
            import subprocess; e=dict(os.environ,APT_NEW='0'); r=subprocess.run([sys.executable,os.path.abspath(__file__),'bake'],env=e,capture_output=True,text=True); print('\n'.join(q for q in r.stdout.splitlines() if 'sur_apt' in q),flush=True)
            if r.returncode: print('sur_apt 만들기 실패',r.stderr[-600:],flush=True)
        return load_cache(f)
    except Exception as ex: print('sur_apt 저장본을 못 읽어 바로 만든다',repr(ex)[:200],flush=True)
    mats(); make()
def extra():
    """지도 자료에서 빠진 건물: 농림수산식품교육문화정보원(sites.json 에만 있고 맡은 팀이 없다)"""
    o=[]
    for t in D.SITES:
        if t['id']!='EPIS' or os.path.exists(ROOT+'/blender/bld_epis.py'): continue
        for i,p in enumerate(t['footprint']):
            p=[tuple(map(float,q)) for q in p]; a=sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))/2; p=p if a>0 else p[::-1]; c=tuple(np.mean(p,0)); o.append(dict(p=p,H=t['floors']*4.,lv=t['floors'],ty='office',name='',area=abs(a),c=c,d=math.hypot(*c),id=970000001+i))
    return o
def make(ids=None):
    COLL[0]=None; FAR.clear(); _DG.clear(); _OB.clear(); n=[0,0,0]; t=time.time()
    for b in D.BLDS+extra():
        if ids is not None and b['id'] not in ids: continue
        if b['id']==608956734: continue                                  # 단지 옆 2층 주차 건물은 sur_deck.py 가 만든다
        if b['id']==608956732: continue                                  # 누리뜰어린이집은 bld_nuri.py 가 만든다(난수는 건물마다 따로라 다른 건물은 그대로다)
        lo=lod(b); n[lo]+=1
        try:
            r=R_(b['id'])
            if b['id']==1206605815: yard1(*farq(b),lo)
            elif b['ty']=='apartments' and b['area']>=150: apt(b,lo)
            elif b['ty']=='greenhouse': green(farq(b)[0],b,r)
            elif b['ty']=='roof' or b['ty']=='apartments': shed(farq(b)[0],b,r)
            elif b['ty']=='parking': parking(farq(b)[0],b,r)
            elif b['ty']=='detached' or b['area']<230 or b['H']<8 and b['area']<400 and b['ty']!='kindergarten': house(farq(b)[0],b,lo,r)
            else: block(b,lo)
        except Exception as ex:
            print('sur_apt 건너뜀',b['id'],b['ty'],repr(ex)[:200],flush=True)
            if os.environ.get('TRACE'): import traceback; traceback.print_exc()
    for k,(q,pv) in FAR.items():
        if q.count(): put(q.mesh(f'far_{k[0]}_{k[1]}'))
        if pv.P: put(pv.mesh(f'farpv_{k[0]}_{k[1]}'))
    if ids is None:
        try: terrain_things()
        except Exception as ex:
            print('sur_apt 바닥 건너뜀',repr(ex)[:300],flush=True)
            if os.environ.get('TRACE'): import traceback; traceback.print_exc()
    print('sur_apt 건물',n,round(time.time()-t,1),'초',flush=True)
if __name__=='__main__' and sys.argv[1:]==['bake']:
    bpy.ops.wm.read_factory_settings(use_empty=True); import sur_apt as A; A.use_land(); D.load(); A.bake(A.cachefile())
