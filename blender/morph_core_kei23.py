"""물관리연구실 → 순환경제연구실 전환 전용 엔진. morph.py 를 바탕으로 물체 나누기, 겹마다 다른 처리, 필요 없는 겹 건너뛰기, 장면을 한 번만 만드는 작업 모드를 더했다
  python morph_core_kei23.py morph_kei23 prev [장수] [너비]      뼈대 장(LOOK=day,night)
  python morph_core_kei23.py morph_kei23 seq [너비=1600]         모든 장, 네 시간대(LOOK 으로 줄일 수 있다)
  python morph_core_kei23.py morph_kei23 serve <명령 폴더>       장면을 띄워 두고 *.py 명령 파일을 차례로 실행한다(안무를 고칠 때마다 장면을 다시 만들지 않는다)"""
import sys,os,time,glob,importlib,traceback; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
if __name__=='__main__': sys.modules['morph_core_kei23']=sys.modules['__main__']
import importlib as IL; TRY=IL.import_module('try'); os.environ.setdefault('CUDA_VISIBLE_DEVICES','0,1')          # 두 장이 다 보이되 렌더는 차례를 잡은 한 장에서만 한다
import numpy as np, bpy, bmesh
import lib
from lib import *
import inst as Q,interior as I,world4 as W4,indoor
from PIL import Image
OUT=os.environ.get('OUT','/srv/render/morph'); FPS=24; smooth=I.smooth
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,'f8')-a)/(b-a),0,1))
class Ctx:
    def __init__(s,m):
        s.m=m; s.F=Q.room(m.K).F.copy(); s.inv=s.F.inverted(); s.off=Vector((*m.OFF,0)); s.sh=s.F@Matrix.Translation(-s.off)@s.inv; s.A,s.B,s.D=set(),set(),[]; s.base={}
    def new(s,name,me,lg='int'):
        o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.matrix_world=s.F; o.lightgroup=lg; return o
    def bounds(s,o): return np.array([tuple(s.inv@o.matrix_world@Vector(v)) for v in o.bound_box])
    def split(s,o,name,pred):
        """o 에서 면의 가운데(층 좌표)가 pred 를 만족하는 면을 떼어 새 물체로. 없으면 None"""
        me=o.data; n=len(me.polygons); c=np.empty(n*3,'f4'); me.polygons.foreach_get('center',c); M=np.array(s.inv@o.matrix_world); c=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]; k=pred(c)
        if not k.any(): return None
        def cut(me,drop):
            b=bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table(); bmesh.ops.delete(b,geom=[b.faces[i] for i in np.nonzero(drop)[0]],context='FACES'); b.to_mesh(me); b.free()
        m2=me.copy(); cut(m2,~k); cut(me,k); q=o.copy(); q.data=m2; q.name=name; bpy.context.scene.collection.objects.link(q); return q
    def dup(s,O):
        r=[]
        for o in O:
            d=o.copy(); d.name='mo_'+o.name; bpy.context.scene.collection.objects.link(d); d.matrix_world=s.sh@o.matrix_world; s.D.append((d,o)); s.A.add(d); s.B.add(o); d['sub']=1.; r.append(d)
        return r
    def only(s,O,l): (s.A if l=='A' else s.B).update(O); return O
    def layer(s,l):
        for o in s.A: o.hide_render=l!='A'
        for o in s.B: o.hide_render=l!='B'
        if hasattr(s.m,'layer'): s.m.layer(s,l)
    def follow(s):
        bpy.context.view_layer.update()
        for d,o in s.D: d.matrix_world=s.sh@o.matrix_world
    # 물체를 옮긴다: L 은 앞 방/다음 방 층 좌표에서의 변환(처음 자세 기준)
    def keep(s,O):
        for o in O: s.base[o]=s.inv@o.matrix_world
        return O
    def move(s,O,L):
        X=s.F@L
        for o in O: o.matrix_world=X@s.base[o]
def ident(v): return v.id_data
SNAP={}
def snapshot():
    """만들어진 장면을 파일로 남기고, 파이썬 쪽에서 붙들고 있는 재질과 노드의 이름을 적어 둔다"""
    import inst_kei as KI
    SNAP['f']=f'/srv/render/morph/kei23/_base_{os.getpid()}.blend'; T={m.node_tree.name_full if 0 else m.node_tree.as_pointer():m.name for m in bpy.data.materials if m.node_tree}; SNAP['M']={k:m.name for k,m in M.items()}; SNAP['KN']={k:[(T[n.id_data.as_pointer()],n.name) for n in v] for k,v in KI.KN.items()}; [setattr(m,'use_fake_user',True) for m in bpy.data.materials]; I.animate(I.T0); bpy.context.view_layer.update(); bpy.ops.wm.save_as_mainfile(filepath=SNAP['f'],copy=True,compress=False)
def restore():
    import inst_kei as KI
    bpy.ops.wm.open_mainfile(filepath=SNAP['f']); [M.__setitem__(k,bpy.data.materials[v]) for k,v in SNAP['M'].items() if v in bpy.data.materials]; KI.KN.clear(); KI.KN.update({k:[bpy.data.materials[a].node_tree.nodes[b] for a,b in v] for k,v in SNAP['KN'].items()})
def lean(C,x0=33.):
    """카메라 뒤쪽의 먼 방(x<x0)을 지우고 그림을 2K 로 묶어 GPU 메모리를 아낀다(미리보기용)"""
    keep={q for e in bpy.data.objects if e.instance_type=='COLLECTION' and e.instance_collection for q in e.instance_collection.all_objects}; n=0
    for o in list(bpy.data.objects):
        if o in keep or o.parent or o.children: continue
        X=[(C.inv@o.matrix_world.translation).x] if o.type!='MESH' else list(C.bounds(o)[:,0])
        if o.type in('MESH','EMPTY','LIGHT') and max(X)<x0 and min(X)>-30 and(o.type!='LIGHT' or o.data.type!='SUN'): I.ANIM.pop(o.name,None); bpy.data.objects.remove(o); n+=1
    r=bpy.context.scene.render; r.use_simplify=True; bpy.context.scene.cycles.texture_limit_render='2048'; print('가볍게: 지운 물체',n,flush=True)
class Run:
    def __init__(s,name,light=False):
        s.name=name; s.m=m=IL.reload(IL.import_module(name)); t=time.time(); s.C=C=Ctx(m); La,Lb=(Q.module(m.K).LABS[m.I0+q] for q in(0,1)); s.sc=bpy.context.scene; s.cam=s.sc.camera
        I.animate(I.T0); bpy.context.view_layer.update(); light and lean(C); m.setup(C); s.a=(Vector(La[1]),Vector(La[2]),La[3]); s.b=(Vector(Lb[1])-C.off,Vector(Lb[2])-C.off,Lb[3]); s.N=round(m.SEC*FPS); s.tmp=f'/dev/shm/kei_mo_{os.getpid()}'; print('준비',round(time.time()-t,1),'초, 겹',len(C.A),len(C.B),flush=True)
    def where(s,P,off,w,h):
        q=np.squeeze(P['dist']).astype('f4'); q=np.where((q<=0)|~np.isfinite(q),60.,np.minimum(q,60.)); f=s.cam.data.lens/s.cam.data.sensor_width; x=((np.arange(w)+.5)/w-.5)/f; y=(.5-(np.arange(h)+.5)/h)*h/w/f
        D=np.stack([np.broadcast_to(x,(h,w)),np.broadcast_to(y[:,None],(h,w)),np.full((h,w),-1.)],-1); D/=np.linalg.norm(D,axis=-1,keepdims=True); X=np.array(s.C.inv@s.cam.matrix_world); return (D@X[:3,:3].T*q[...,None]+X[:3,3]-np.array(off)).astype('f4'),q
    def frame(s,u,w,h):
        m,C=s.m,s.C; e=getattr(m,'ease',lambda u:smooth(u))(u); a,b=s.a,s.b; L=[a[0].lerp(b[0],e),a[1].lerp(b[1],e),a[2]+(b[2]-a[2])*e]; tt=[time.time()]; m.pose(C,u); C.follow(); tt.append(time.time()); R={}; need=m.layers(u) if hasattr(m,'layers') else 'A' if u<=0 else 'B' if u>=1 else 'AB'
        for l,off in(('A',Vector((0,0,0))),('B',C.off)):
            if l not in need: continue
            C.layer(l); W4.aim(tuple(C.F@(L[0]+off)),tuple(C.F@(L[1]+off)),L[2],2.2); bpy.context.view_layer.update(); f=f'{s.tmp}{l}.exr'; s.sc.render.filepath=f; bpy.ops.render.render(write_still=True); tt.append(time.time()); P=W4.readexr(f); os.remove(f); R[l]=(P,*s.where(P,off,w,h))
        s.tt=[round(b-a,1) for a,b in zip(tt,tt[1:])]
        if len(R)==1: return next(iter(R.values()))[0]
        (Pa,pa,da),(Pb,pb,db)=R['A'],R['B']; sa,sb=(np.clip(np.asarray(m.front(p,u),'f4'),0,1) for p in(pa,pb)); k=sb*(1-(1-sa)*S(.05,.25,db-da)); k=k.astype('f4'); return {q:(Pa[q]*(1-g)+v*g if q in Pa else v) for q,v in Pb.items() for g in(k[...,None] if v.ndim==3 else k,)}
    def shoot(s,J,w,spp,looks,d,pre='',skip=False):
        os.makedirs(d,exist_ok=True); h=w*9//16; os.environ['FULL']='1'; W4.engine((w,h),spp,7,3); [setattr(q,'use',i==GPU[0]) for i,q in enumerate([q for q in bpy.context.preferences.addons['cycles'].preferences.devices if q.type=='OPTIX'])]; s.sc.cycles.seed=0; r=[]
        for j in J:
            f=f'{d}/{pre}{j:04d}'
            if skip and all(os.path.exists(f'{f}_{l}.jpg') for l in looks): continue
            t=time.time(); P=s.frame(j/s.N,w,h); np.random.seed(7); [W4.develop(P,'in',l).save(f'{f}_{l}.jpg',quality=94,subsampling=0) for l in looks]; r.append(f'{f}_{looks[0]}.jpg'); print(s.name,j,'/',s.N,round(time.time()-t,1),s.tt,flush=True)
        return r
    def seq(s,J,w,spp,looks,d,part=6):
        """긴 렌더: part 장마다 GPU 차례를 놓았다가 다시 잡고, 색 보정과 저장은 다음 장을 렌더하는 동안 뒤에서 한다. 이미 있는 장(다른 일꾼이 그린 장)은 건너뛴다"""
        from concurrent.futures import ThreadPoolExecutor
        os.makedirs(d,exist_ok=True); h=w*9//16; os.environ['FULL']='1'; ok=lambda j:all(os.path.exists(f'{d}/{j:04d}_{l}.jpg') for l in looks); F=[]; J=list(J)
        def save(P,j):
            np.random.seed(7)
            for l in looks: W4.develop(P,'in',l).save(f'{d}/.{j:04d}_{l}.jpg',quality=94,subsampling=0); os.rename(f'{d}/.{j:04d}_{l}.jpg',f'{d}/{j:04d}_{l}.jpg')
            os.path.exists(f'{d}/{j:04d}.busy') and os.remove(f'{d}/{j:04d}.busy')
        with ThreadPoolExecutor(1) as ex:
            while J:
                lk=lock(); W4.engine((w,h),spp,7,3); [setattr(q,'use',i==GPU[0]) for i,q in enumerate([q for q in bpy.context.preferences.addons['cycles'].preferences.devices if q.type=='OPTIX'])]; s.sc.cycles.seed=0; n=0
                try:
                    while J and n<part:
                        j=J.pop(0); b=f'{d}/{j:04d}.busy'
                        if ok(j) or(os.path.exists(b) and time.time()-os.path.getmtime(b)<600): continue
                        open(b,'w').close(); t=time.time(); P=s.frame(j/s.N,w,h); n+=1
                        while len([f for f in F if not f.done()])>1: time.sleep(.2)
                        F.append(ex.submit(save,P,j)); print(s.name,j,'/',s.N,round(time.time()-t,1),s.tt,flush=True)
                finally: lk.close()
                time.sleep(.5)
        [f.result() for f in F]
def sheet(F,out,c=3,w=None):
    im=[Image.open(f).convert('RGB') for f in F]; W,H=im[0].size
    if w: H=round(H*w/W); W=w; im=[q.resize((W,H),Image.LANCZOS) for q in im]
    Z=Image.new('RGB',(c*(W+4),(len(im)+c-1)//c*(H+4)))
    for i,q in enumerate(im): Z.paste(q,(i%c*(W+4),i//c*(H+4)))
    Z.save(out,quality=88); print('그림',out,flush=True)
GPU=[0]
class lock:
    """두 GPU 가운데 먼저 비는 것의 차례를 잡는다. 최종 렌더가 1 번을 쓰는 동안(TRY.final)에는 0 번만"""
    def __init__(s):
        import fcntl; w=f'/dev/shm/kei_want_{os.getpid()}'; me=w.replace('want','first')
        while True:
            open(me,'w').close()
            for g in(0,) if TRY.final() else (1,0):
                f=open(f'/dev/shm/kei_gpu{g}.lock','w')
                try: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB); s.f=f; GPU[0]=g; [os.remove(q) for q in(w,me) if os.path.exists(q)]; print('GPU',g,flush=True); return
                except OSError: f.close()
            open(w,'w').close(); time.sleep(.3)
    def close(s): s.f.close()
def main():
    name,mode=sys.argv[1:3]; t0=time.time(); indoor.scene('KEI'); print('장면',round(time.time()-t0,1),'초',flush=True); looks=os.environ.get('LOOK','day' if mode=='prev' else ','.join(W4.LOOKN)).split(',')
    if mode=='serve':
        snapshot(); print('저장',round(time.time()-t0,1),flush=True); D=sys.argv[3]; G=dict(globals()); first=True
        while True:
            for f in sorted(glob.glob(D+'/*.py')):
                o=f+'.log'; so,se=sys.stdout,sys.stderr
                with open(o,'w') as h:
                    sys.stdout=sys.stderr=h; t=time.time()
                    try: exec(compile(open(f).read(),f,'exec'),G)
                    except Exception: traceback.print_exc()
                    print('끝',round(time.time()-t,1),flush=True)
                sys.stdout,sys.stderr=so,se; os.rename(f,f+'.done')
            if os.path.exists(D+'/stop'): return
            time.sleep(.5)
    R=Run(name,'LEAN' in os.environ); lk=lock(); d=f'{OUT}/kei23/'+('prev' if mode=='prev' else 'seq')
    if mode=='prev': n=int(sys.argv[3]) if len(sys.argv)>3 else 9; w=int(sys.argv[4]) if len(sys.argv)>4 else 640; sheet(R.shoot(sorted({round(R.N*i/(n-1)) for i in range(n)}),w,int(os.environ.get('SPP',16)),looks,d),d+'/sheet.jpeg')
    else: lk.close(); R.seq(range(R.N+1),int(sys.argv[3]) if len(sys.argv)>3 else 1600,int(os.environ.get('SPP',28)),looks,d)
if __name__=='__main__': main()
