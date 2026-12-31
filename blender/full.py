"""전체 맵 장면(4시간대 동시). 다른 스크립트가 import 해서 사용"""
import sys,os,time; sys.path.insert(0,'/srv/campus/blender')
from lib import *
import world4 as W4, exterior as X, interior as I, area, assets
def bigtree(asset,obj,scale,name):
    c=assets.asset(asset,obj); o=[q for q in c.objects if q.type=='MESH'][0]; me=o.data; n=len(me.vertices); a=np.empty(n*3,'f4'); me.vertices.foreach_get('co',a); a=a.reshape(-1,3); a=a*np.array(o.scale)*scale; a[:,:2]-=np.median(a[a[:,2]<.4*scale][:,:2],0) if (a[:,2]<.4*scale).any() else 0; me.vertices.foreach_set('co',a.ravel()); me.update()
    p=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(p); p.location=(0,0,-9000); return p
def merged(name,pts,protos,seed):
    """먼 숲: 한 덩어리 메시로 합쳐 프레임당 준비 시간을 없앤다"""
    rs=np.random.RandomState(seed); pts=np.array(pts,'f8'); V=[];F=[];MI_=[];mats=[]; off=0; pick=rs.randint(0,len(protos),len(pts))
    for i,p in enumerate(protos):
        P=pts[pick==i]
        if not len(P): continue
        me=p.data; v=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); q=np.array([list(f.vertices) for f in me.polygons if len(f.vertices)==4]); mi=np.array([f.material_index for f in me.polygons if len(f.vertices)==4]); use=np.unique(q); v=v[use]; q=np.searchsorted(use,q)
        a=rs.rand(len(P))*6.283; c,s=np.cos(a)[:,None],np.sin(a)[:,None]; k=P[:,3:4]; W=np.stack([(v[None,:,0]*c-v[None,:,1]*s)*k+P[:,:1],(v[None,:,0]*s+v[None,:,1]*c)*k+P[:,1:2],v[None,:,2]*k+P[:,2:3]],-1).reshape(-1,3)
        V.append(W); F.append((q[None]+np.arange(len(P))[:,None,None]*len(v)+off).reshape(-1,4)); off+=len(W); ids=[]
        for m in me.materials:
            if m not in mats: mats.append(m)
            ids.append(mats.index(m))
        MI_.append(np.tile(np.array(ids)[mi],len(P)))
    V=np.concatenate(V).astype('f4'); F=np.concatenate(F).astype('i4'); MI_=np.concatenate(MI_).astype('i4'); me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4)); me.polygons.foreach_set('material_index',MI_)
    for m in mats: me.materials.append(m)
    me.update(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); print(name,len(F)); return o
NEAR=float(os.environ.get('NEARR',380))
def trees(_,street,forest):
    r=random.Random(4); near=[bigtree('tree_small_02','tree_small_02_LOD1',1.75,'tn0'),bigtree('island_tree_02','island_tree_02_LOD1',2.1,'tn1'),None]
    near[2]=near[0].copy(); near[2].data=near[0].data; bpy.context.scene.collection.objects.link(near[2])
    mid=[X.treeproto(f'tm{i}',M[f'leaf{i%3}'],420,9,3.4,.55,40+i,i==2) for i in range(3)]; far=[X.treeproto(f'tf{i}',M[f'leaf{i%3}'],46,9,3.6,1.7,20+i,i==2) for i in range(4)]; P=[]
    def S(s,t,k=1): x,y=st(s,t); P.append((x,y,.1,k*r.uniform(.7,1.0)))
    for s in np.arange(107,170,9.2):
        for t in(30,40,63,73,85):
            if r.random()<.8 and not(115<s<134 and t==40): S(s+r.uniform(1,5),t+r.uniform(-2,2))
    for s in np.arange(-34,-8,8):
        for t in(30,51,68,95): S(s+r.uniform(-1,1),t)
    for s in np.arange(4,24,5): S(s,77); S(s,96)
    for s in np.arange(-36,170,9): S(s,-42,1.1); S(s,126,1.1)
    for t in np.arange(-38,124,9): S(174,t,1.1)
    for t in np.arange(-38,20,9): S(-39,t,1.1)
    for t in np.arange(105,124,9): S(-39,t,1.1)
    for t in(75,80,86): P.append((*st(42+t%7,t),5.1,.6))
    inside=lambda p:-41<to_st(*p[:2])[0]<176 and -43<to_st(*p[:2])[1]<127
    A=[p for p in street if not inside(p)]+forest; d=[math.hypot(p[0]-10,p[1]-10) for p in A]; n=[p for p,q in zip(A,d) if q<NEAR]; print('near',len(n)+len(P))
    scatter('TN',P+n,near); merged('TM',[p for p,q in zip(A,d) if NEAR<=q<1100],mid,1); merged('TF',[p for p,q in zip(A,d) if q>=1100],far,2)
CITY=('Apt','StreetLamps','plz','PLACEHOLDER','B_F','C_F','D_F','A_main','B_box','C_box','D_box','B_ROOF','C_ROOF','D_ROOF')
def ground_tex():
    """단지 주변 땅에 실사 잔디 텍스처를 섞는다"""
    for mn,sc,k in(('land',7.,.75),('grass',5.,.85)):
        m=M[mn]; N,p=nt(m); src=p.inputs['Base Color'].links[0].from_socket; g=N.n('ShaderNodeNewGeometry').outputs['Position']
        def im(s_): t=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeMapping',Vector=g,Scale=(1/s_,)*3).outputs[0]); t.image=bpy.data.images.load(assets.PH+'tex/leafy_grass_diff.jpg',check_existing=True); return t.outputs[0]
        c=N.mix(N.ramp(N.noise(g,.09,5),[(.4,0.),(.6,1.)]),im(sc),im(sc*2.7)); c=N.n('ShaderNodeHueSaturation',Hue=.585,Saturation=.92,Value=.66,Color=c).outputs[0]; v=N.ramp(N.noise(g,.035,6,.65),[(.3,.62),(.7,1.18)]); x=N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=1,i6=c,i7=v); d=N.n('ShaderNodeVectorMath',{'operation':'LENGTH'},i0=g).outputs['Value']; near=N.math('MULTIPLY',N.ramp(N.math('DIVIDE',d,1600),[(.15,1.),(.6,0.)]),k); N.t.links.new(N.mix(near,src,x.outputs[2]),p.inputs['Base Color'])
def build(interiors=True,sun=None):
    t=time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); W4.setup(None,sun); X.trees=trees
    import inst as Q; keys=Q.ready() if interiors is True else list(interiors or []); X.OPEN={}
    for k in keys: X.OPEN.setdefault(Q.INST[k]['b'],set()).add(Q.INST[k]['f'])
    B0=I.build; I.build=(lambda:B0(keys)) if keys else (lambda:I.mats())
    area.build(); ground_tex()
    if os.environ.get('DETAIL','1')=='1': import detail; detail.build(area.STREET)
    mt=bpy.data.materials
    mt['apt'].node_tree.nodes['NIGHT'].outputs[0].default_value=1.6; mt['core'].node_tree.nodes['NIGHT'].outputs[0].default_value=3.5; mt['street'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=22
    ce=mt['core'].node_tree.nodes['Principled BSDF'].inputs['Emission Color']; ce.default_value=hexc('#ffc48c')
    for n in('lamp','lampw'): mt[n].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=5
    for o in bpy.data.objects:
        if o.name.startswith('plz'): o.data.energy=4800*o['e']; o.hide_render=False
    A=[o for o in bpy.data.objects if o.type=='MESH' and any(m and m.name=='apt' for m in o.data.materials)]; print('apt objs',[o.name for o in A][:5]); S=set(A)
    W4.assign(lambda o:o in S or o.name.startswith(CITY)); print('full build',round(time.time()-t,1),flush=True)
