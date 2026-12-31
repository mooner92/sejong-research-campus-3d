"""조립 모션 시험: 임시 부품으로 세운 B동. python motion_test.py <출력폴더> [시작 끝]"""
import sys,os,time; sys.path.insert(0,'/srv/campus/blender')
from importlib import import_module; LOCK=import_module('try').gpu(True)
import full; from full import *; import clips as C, assemble as AS, inst as Q
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); FPS,T=24,6.0; N=int(FPS*T); a0,a1=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,N+1)
full.build(False); P=Q.foot('B')
for o in bpy.data.collections['T_B'].objects: o.hide_render=True
FH=4.; rs=random.Random(3); MESH={}
def mesh(k,fn,bev=0):
    if k not in MESH: b=MB(); fn(b); o=b.obj('m_'+k,bev); bpy.context.view_layer.update(); MESH[k]=o.data if not bev else bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    return MESH[k]
def put(me,m,f,k,u,lg=None):
    o=bpy.data.objects.new('p_'+k,me); bpy.context.scene.collection.objects.link(o); o.matrix_world=m; o['b'],o['f'],o['k'],o['u']='B',f,k,u; o['lg']=lg or 'int' if lg else o.get('lg') or 'int'
def bay(b):
    b.b(-.62,-.34,-.05,.16,0,FH,M['white']); b.b(.34,.62,-.05,.16,0,FH,M['white']) if 0 else None
    b.b(-.34,.62,-.02,.10,0,.62,M['panel']); b.b(-.34,.62,-.02,.16,.60,.68,M['white']); b.b(-.34,.62,-.02,.10,3.55,FH,M['panel'])
    for x in(-.34,.12,.56): b.b(x,x+.06,.0,.12,.66,3.56,M['mull'])
    for z in(.66,1.5,3.5): b.b(-.34,.62,.0,.11,z,z+.06,M['mull'])
    b.add([(-.34,.05,.66),(.62,.05,.66),(.62,.05,3.56),(-.34,.05,3.56)],[(3,2,1,0)],M['glass'])
def fin(b): b.b(-.09,.09,.10,.62,0,FH*1.0,M['white'])
def room(b): b.b(-.62,.62,-5,-4.9,0,FH,M['core']); b.b(-.62,.62,-5,-.3,3.5,3.55,M['white']); b.b(-.3,.3,-2.2,-1.6,3.42,3.5,M['lampw'])
def slab(b): c=np.mean(P,0); b.prism([tuple(np.array(p)-c) for p in P],0,.35,M['slab'])
bm,fm,rm,sm_=mesh('bay',bay,.012),mesh('fin',fin,.015),mesh('room',room),mesh('slab',slab); c=np.mean(P,0); per=sum(math.dist(P[i],P[(i+1)%len(P)]) for i in range(len(P)))
for f in range(13):
    put(sm_,Matrix.Translation((*c,f*FH)),f,'slab',0)
    if f==12: break
    L0=0
    for i in range(len(P)):
        a,b_=np.array(P[i]),np.array(P[(i+1)%len(P)]); L=np.linalg.norm(b_-a); d=(b_-a)/L; g=math.atan2(-d[1],-d[0]); n=max(1,round(L/1.24)); s=L/n
        for j in range(n):
            q=a+d*(j+.5)*s; m=Matrix.Translation((*q,f*FH))@Matrix.Rotation(g+math.pi,4,'Z')@Matrix.Scale(-1,4,(0,1,0)) if 0 else Matrix.Translation((*q,f*FH))@Matrix.Rotation(math.atan2(d[1],d[0])+math.pi,4,'Z'); m=m@Matrix.Diagonal((s/1.24,1,1,1)); u=(L0+(j+.5)*s)/per
            put(bm,m,f,'bay',u); put(rm,m,f,'room',u,'city')
            if (j+f//2)%2==0: put(fm,m,f,'fin',u)
        L0+=L
print('부품',sum('k' in o for o in bpy.data.objects),flush=True)
D=AS.blueprint('B',[tuple(p) for p in P],12,FH); A=AS.Assembly(); A.pose({'B':0.}); vl=bpy.context.view_layer
for o in bpy.data.objects:
    if 'k' in o or o.name.startswith('bp_'): o.lightgroup='city' if o.get('k')=='room' else 'glow' if o.name.startswith('bp_') else 'int'
g=bpy.data.node_groups['Haze']
W4.engine((960,540),18,6,3); K=C.STOP['B']; p0,t0,l0=np.array(K[0]),np.array(K[1]),K[2]; ctr=np.array([*c,22.])
def cam(u):
    e=1-(1-u)**2.4; th=math.radians(64*(1-e)); v=p0-ctr; R=np.array([[math.cos(th),-math.sin(th),0],[math.sin(th),math.cos(th),0],[0,0,1]]); k=1+.32*(1-e); p=ctr+R@v*k+np.array([0,0,26*(1-e)]); t=ctr*(1-e)+t0*e; return p,t,l0
for i in range(a0,min(a1,N+1)):
    if os.path.exists(f'{OUT}/{i:04d}_dusk.jpg'): continue
    t=time.time(); u=i/N; D(min(u/.42,1)+max(0,min((u-.62)/.25,1))); A.pose({'B':min(max((u-.13)/.80,0),1)}); p,q,l=cam(u); W4.aim(tuple(p),tuple(q),l); t1=time.time(); vl.update(); t2=time.time(); bpy.context.scene.render.filepath='/dev/shm/kei_mt.exr'; bpy.ops.render.render(write_still=True); t3=time.time(); P_=W4.readexr('/dev/shm/kei_mt.exr',W4.ON); [W4.develop(P_,'ext',k).save(f'{OUT}/{i:04d}_{k}.jpg',quality=93,subsampling=0) for k in('day','dusk')]; print(i,'전체',round(time.time()-t,1),'자세',round(t1-t,1),'갱신',round(t2-t1,1),'렌더',round(t3-t2,1),'후처리',round(time.time()-t3,1),flush=True)
