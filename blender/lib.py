"""공용 헬퍼: 메시 빌더, 재질, 좌표계"""
import bpy, math, json, random
import numpy as np
from mathutils import Vector, Matrix, noise
ROOT='/srv/campus'
LON0,LAT0=127.3047,36.495
def ll(lon,lat): return ((lon-LON0)*111320*math.cos(math.radians(LAT0)),(lat-LAT0)*110950)
# 단지 축 좌표계(A동 장축 기준): s=북서→남동, t=남서→북동
U=np.array([.7715,-.6362]); V=np.array([.6362,.7715]); O=np.array([-107.,20.])
ANG=math.atan2(U[1],U[0])
def st(s,t): p=O+U*s+V*t; return float(p[0]),float(p[1])
def to_st(x,y): d=np.array([x,y])-O; return float(d@U),float(d@V)

class MB:
    def __init__(s,frame=None): s.v=[];s.f=[];s.m=[];s.mats=[];s.fr=frame or Matrix()
    def mi(s,m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def add(s,vs,fs,m):
        n=len(s.v); s.v+=[tuple(s.fr@Vector(v)) for v in vs]; s.f+=[tuple(i+n for i in f) for f in fs]; s.m+=[s.mi(m)]*len(fs)
    def box(s,c,d,m,rot=0,tilt=None):
        x,y,z=[a/2 for a in d]; M=Matrix.Rotation(rot,4,'Z')
        if tilt: M=M@Matrix.Rotation(tilt[0],4,tilt[1])
        vs=[Vector(c)+M@Vector(p) for p in((-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z))]
        s.add(vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    def b(s,x0,x1,y0,y1,z0,z1,m): s.box(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(abs(x1-x0),abs(y1-y0),abs(z1-z0)),m)
    def prism(s,p,z0,z1,m,mt=None):
        n=len(p); a=sum(p[i][0]*p[(i+1)%n][1]-p[(i+1)%n][0]*p[i][1] for i in range(n))
        if a<0: p=p[::-1]
        vs=[(x,y,z0) for x,y in p]+[(x,y,z1) for x,y in p]
        s.add(vs,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m); s.add(vs,[tuple(range(n,2*n)),tuple(range(n-1,-1,-1))],mt or m)
    def cyl(s,c,r,h,m,n=20,r2=None,axis=None,cap=True):
        r2=r if r2 is None else r2; R=axis.to_track_quat('Z','Y').to_matrix() if axis else Matrix.Identity(3)
        vs=[Vector(c)+R@Vector((q*math.cos(2*math.pi*i/n),q*math.sin(2*math.pi*i/n),z)) for q,z in((r,0),(r2,h)) for i in range(n)]
        s.add(vs,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+([tuple(range(n,2*n)),tuple(range(n-1,-1,-1))] if cap else []),m)
    def rod(s,a,b,r,m,n=10): a,b=Vector(a),Vector(b); s.cyl(a,r,(b-a).length,m,n,axis=(b-a))
    def lathe(s,c,prof,m,n=32):
        k=len(prof); vs=[(c[0]+r*math.cos(2*math.pi*i/n),c[1]+r*math.sin(2*math.pi*i/n),c[2]+z) for i in range(n) for r,z in prof]
        s.add(vs,[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+j+1,i*k+j+1) for i in range(n) for j in range(k-1)],m)
    def sph(s,c,r,m,n=16,sz=1): s.lathe(c,[(r*math.sin(math.pi*j/n)+1e-5,-r*sz*math.cos(math.pi*j/n)) for j in range(n+1)],m,n*2)
    def obj(s,name,bevel=0,smooth=False,coll=None):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f)
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index',s.m)
        if smooth: me.shade_smooth() if not hasattr(me,'set_sharp_from_angle') else (me.polygons.foreach_set('use_smooth',[True]*len(s.f)),me.set_sharp_from_angle(angle=math.radians(38)))
        me.update(); o=bpy.data.objects.new(name,me); (coll or bpy.context.scene.collection).objects.link(o)
        if bevel: b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=2; b.limit_method='ANGLE'
        return o

M={}
def hexc(h): h=h.lstrip('#'); return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/3294 for i in(0,2,4))+(1,)
def mat(name,col='#ffffff',rough=.5,metal=0,emit=0,alpha=1,trans=0,coat=0,spec=.5):
    if name in M: return M[name]
    m=bpy.data.materials.new(name); M[name]=m; m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']
    c=hexc(col); I=p.inputs
    I['Base Color'].default_value=c; I['Roughness'].default_value=rough; I['Metallic'].default_value=metal; I['Alpha'].default_value=alpha
    I['Transmission Weight'].default_value=trans; I['Coat Weight'].default_value=coat; I['Specular IOR Level'].default_value=spec
    if emit: I['Emission Color'].default_value=c; I['Emission Strength'].default_value=emit
    m.diffuse_color=c; return m
class NT:
    """노드 트리 간편 작성"""
    def __init__(s,t): s.t=t
    def n(s,ty,props={},**inp):
        x=s.t.nodes.new(ty)
        for k,v in props.items(): setattr(x,k,v)
        for k,v in inp.items():
            k=int(k[1:]) if k[0]=='i' and k[1:].isdigit() else k.replace('_',' ')
            if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,x.inputs[k])
            else: x.inputs[k].default_value=v
        return x
    def math(s,op,a,b=0,c=0): return s.n('ShaderNodeMath',{'operation':op},i0=a,i1=b,i2=c).outputs[0]
    def mix(s,f,a,b): return s.n('ShaderNodeMix',{'data_type':'RGBA'},i0=f,i6=a,i7=b).outputs[2]
    def ramp(s,f,stops):
        r=s.n('ShaderNodeValToRGB',i0=f); e=r.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for q,(p,c) in zip(e,stops): q.position=p; q.color=hexc(c) if isinstance(c,str) else (c,c,c,1)
        return r.outputs[0]
    def noise(s,vec,scale,detail=4,rough=.55): return s.n('ShaderNodeTexNoise',Vector=vec,Scale=scale,Detail=detail,Roughness=rough).outputs[0]
def nt(m): return NT(m.node_tree), m.node_tree.nodes['Principled BSDF']
def glass(name,tint,refl=.12,rough=.02,op=.35):
    """얇은 유리: 투과+프레넬 반사 (굴절 없음 → 노이즈 적음)"""
    m=bpy.data.materials.new(name); M[name]=m; m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T)
    fr=N.n('ShaderNodeLayerWeight',Blend=.25).outputs['Fresnel']; f=N.math('ADD',N.math('MULTIPLY',fr,.85),refl)
    tr=N.n('ShaderNodeBsdfTransparent',Color=hexc(tint)); di=N.n('ShaderNodeBsdfPrincipled',Base_Color=tuple(c*.35 for c in hexc(tint)[:3])+(1,),Roughness=.2)
    a=N.n('ShaderNodeMixShader',i0=op,i1=tr.outputs[0],i2=di.outputs[0]); g=N.n('ShaderNodeBsdfGlossy',Color=(.93,.96,1,1),Roughness=rough)
    s=N.n('ShaderNodeMixShader',i0=N.math('MINIMUM',f,1),i1=a.outputs[0],i2=g.outputs[0]); o=N.n('ShaderNodeOutputMaterial',Surface=s.outputs[0]); return m
def scatter(name,pts,protos,seed=1):
    """pts: (x,y,z,scale) → 면 인스턴싱(메모리 절약)"""
    rnd=random.Random(seed); g=[[] for _ in protos]
    for p in pts: g[rnd.randrange(len(protos))].append(p)
    for i,(pp,pr) in enumerate(zip(g,protos)):
        if not pp: continue
        v=[];f=[]
        for x,y,z,s in pp:
            a=rnd.random()*6.283; n=len(v); h=s*.70711
            v+=[(x+h*math.cos(a+k*math.pi/2),y+h*math.sin(a+k*math.pi/2),z) for k in range(4)]; f.append((n,n+1,n+2,n+3))
        me=bpy.data.meshes.new(name+str(i)); me.from_pydata(v,[],f); o=bpy.data.objects.new(name+str(i),me); bpy.context.scene.collection.objects.link(o)
        c=pr.copy(); bpy.context.scene.collection.objects.link(c); c.parent=o; c.location=(0,0,0); o.instance_type='FACES'; o.use_instance_faces_scale=True; o.show_instancer_for_render=False; o.show_instancer_for_viewport=False
