"""건물이 솟아오르는 모션 시험(기존 B동 층 물체 사용): python motion2.py <출력> [시작 끝]
한 동작: 층들이 겹쳐진 채 땅에서 올라오며 층 사이가 아코디언처럼 잠깐 벌어졌다가 닫힌다. 그 뒤 아래층부터 불이 켜진다. 카메라는 천천히 14도만 돈다"""
import sys,os,time; sys.path.insert(0,'/srv/campus/blender')
from importlib import import_module; LOCK=import_module('try').gpu(True)
import full; from full import *; import clips as C, inst as Q
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); FPS,T=20,3.2; N=int(FPS*T); a0,a1=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,N+1)
full.build(False); FH=4.; O=[(o,o.get('floor',1),o.matrix_world.copy()) for o in bpy.data.collections['T_B'].objects]; NF=max(f for _,f,_ in O)
W4.engine((1280,720),18,6,3); K=C.STOP['B']; p0,t0,l0=np.array(K[0]),np.array(K[1]),K[2]; c=np.mean(Q.foot('B'),0); ctr=np.array([*c,t0[2]])
ez=lambda t:(lambda t:1-(1-t)**4.2)(min(max(t,0),1)); io=lambda t:(lambda t:t*t*t*(t*(t*6-15)+10))(min(max(t,0),1))
def pose(u):
    r=io((u-.02)/.70); gap=2.6*math.sin(math.pi*min(max((u-.10)/.70,0),1))**1.4                       # 솟는 높이와 층 사이 벌어짐
    for o,f,m in O:
        z=-(1-r)*(NF*FH+4)+gap*(f-1)*.55; o.matrix_world=Matrix.Translation((0,0,z))@m
def cam(u):
    e=io(u*.5+.5)*2-1; th=math.radians(14*(1-e)); v=p0-ctr; R=np.array([[math.cos(th),-math.sin(th),0],[math.sin(th),math.cos(th),0],[0,0,1]]); return ctr+R@v*(1+.05*(1-e))+np.array([0,0,5*(1-e)]),t0*1.,l0
for i in range(a0,min(a1,N+1)):
    if os.path.exists(f'{OUT}/{i:04d}_day.jpg'): continue
    t=time.time(); u=i/N; pose(u); p,q,l=cam(u); W4.aim(tuple(p),tuple(q),l); bpy.context.view_layer.update(); W4.render4(f'{OUT}/{i:04d}','ext',looks=['dusk','day']); print(i,round(time.time()-t,1),flush=True)
