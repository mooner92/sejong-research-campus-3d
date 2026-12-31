"""화려한 버전(site/show)이 쓰는 거리 지도와 카메라: 정지 화면과 같은 시점에서 화소마다 카메라까지의 거리
  python depth.py in KEI,KOTI,..        연구실 → site/media/depth/<키>_<번호>.png + cam.json
  python depth.py out home,A,B,..       바깥(campus.py)
PNG 의 R,G 가 16비트 값 v 의 위아래 바이트. 거리 = lo*(hi/lo)**(v/65535) (안 .3~80 m, 밖 1~30000 m). B 는 가장자리 표시.
cam.json: 이름 → {p:[자리], m:[3x3 카메라→좌표], f:가로 1 기준 초점, lo, hi, near:[x0,x1] 방의 범위}. 안은 그 기관 층 좌표(x 복도 방향, y 창에서 안쪽, z 위), 밖은 장면 좌표(m)
CPU 로 돈다(THREADS, 기본 8). GPU 차례를 쓰지 않는다"""
import sys,os,json,time; sys.path.insert(0,'/srv/campus/blender'); os.environ.setdefault('XP','numpy'); os.environ['NOLOCK']='1'
import numpy as np
from lib import *
import world4 as W4,interior as I,inst as Q
from PIL import Image
O='/srv/campus/site/media/depth'; os.makedirs(O,exist_ok=True); W,H=1280,720
def ready():
    s=bpy.context.scene; W4.engine((W,H),1,1,1); s.cycles.device='CPU'; s.render.threads_mode='FIXED'; s.render.threads=int(os.environ.get('THREADS','8')); s.cycles.use_denoising=False; s.cycles.filter_width=.01; s.cycles.use_adaptive_sampling=False; s.cycles.max_bounces=0; s.cycles.transparent_max_bounces=16; s.cycles.seed=0
def one(n,inv,lo,hi,extra):
    s=bpy.context.scene; c=s.camera; c.data.dof.use_dof=False; bpy.context.view_layer.update(); t=time.time(); tmp=f'/dev/shm/kei_dep_{os.getpid()}.exr'; s.render.filepath=tmp; bpy.ops.render.render(write_still=True); P=W4.readexr(tmp); os.remove(tmp)
    d=np.squeeze(P['dist']).astype('f8'); d=np.where((d<=0)|~np.isfinite(d),hi,np.clip(d,lo,hi)); v=np.round(np.log(d/lo)/np.log(hi/lo)*65535).astype('u4'); g=np.maximum(np.abs(np.diff(np.log(d),axis=1,append=np.log(d[:,-1:]))),np.abs(np.diff(np.log(d),axis=0,append=np.log(d[-1:]))))
    Image.fromarray(np.stack([v>>8,v&255,np.clip(g*600,0,255).astype('u4')],-1).astype('u1')).save(f'{O}/{n}.png',optimize=True); M=np.array(inv@c.matrix_world) if inv is not None else np.array(c.matrix_world); f=O+'/cam.json'
    import fcntl
    with open(f+'.lock','w') as k: fcntl.flock(k,fcntl.LOCK_EX); D=json.load(open(f)) if os.path.exists(f) else {}; D[n]=dict(p=[round(float(x),4) for x in M[:3,3]],m=[[round(float(x),6) for x in r] for r in M[:3,:3]],f=round(c.data.lens/c.data.sensor_width,5),lo=lo,hi=hi,**extra); open(f+'.part','w').write(json.dumps(D)); os.replace(f+'.part',f)
    print('거리',n,round(time.time()-t,1),'초',round(os.path.getsize(f'{O}/{n}.png')/1e3),'KB',flush=True)
if __name__=='__main__':
    m,L=sys.argv[1],sys.argv[2].split(',')
    if m=='in':
        import indoor,clips as C
        for k in L:
            indoor.scene(k); ready(); F=Q.room(k); inv=F.F.inverted(); LB=Q.module(k).LABS; I.animate(I.T0)
            for i,(_,c,q,l) in enumerate(LB): P=C.lp(k); W4.aim(P(*c),P(*q),l,2.2); one(f'{k}_{i}',inv,.3,80.,dict(near=[float(F.xs[i]),float(F.xs[i+1])] if hasattr(F,'xs') and len(F.xs)>i+1 else None))
    else:
        import campus,clips as C; from importlib import import_module
        campus.build(); ready()
        for n in L: s=C.STOP[n] if n in C.STOP else import_module('bld_'+n.lower()).STOP; W4.aim((*s[0],),(*s[1],),s[2]); one(n,None,1.,30000.,{})
