"""AI모빌리티 → 철도·항공우주·물류 전환 전용 엔진. morph.py 를 바탕으로 48 fps, 완전히 가려진 겹 건너뛰기, 장면을 한 번만 만드는 작업 모드를 더했다
  python morph_core_koti12.py morph_koti12 seq [나눔=0/1]      모든 장 1600x900, 네 시간대: $OUT/morph_koti12/{j:04d}_<시간대>.jpg (나눔 1/2 는 뒤 절반을 다른 프로세스가 맡을 때)
  python morph_core_koti12.py morph_koti12 prev [장수=9] [너비=640]
  python morph_core_koti12.py morph_koti12 serve <명령 폴더>     장면을 띄워 두고 *.py 명령 파일을 차례로 실행한다(안무의 pose·front 는 명령마다 다시 읽는다)"""
import sys,os,time,math,glob,fcntl,traceback; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
if __name__=='__main__': sys.modules['morph_core_koti12']=sys.modules['__main__']
os.environ['NOLOCK']='1'; os.environ.setdefault('CUDA_VISIBLE_DEVICES','0,1')          # 두 장이 다 보이되 렌더는 차례를 잡은 한 장에서만 한다
from morph import *
FPS=48; GP=[0]
class turn:
    """두 GPU 가운데 먼저 비는 것(want 를 주면 그것만)의 차례를 잡는다"""
    def __init__(s,want=None):
        me=f'/dev/shm/kei_first_{os.getpid()}'
        while True:
            open(me,'w').close()
            for g in(want,) if want is not None else (0,) if TRY.final() else (0,1):
                f=open(f'/dev/shm/kei_gpu{g}.lock','w')
                try: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB); GP[0]=g; os.remove(me); s.f=f; return
                except OSError: f.close()
            time.sleep(.25)
    def close(s): s.f.close()
class Run:
    def __init__(s,name):
        s.name=name; t=time.time(); s.m=m=import_module(name); indoor.scene(m.K); s.C=C=Ctx(m); La,Lb=(Q.module(m.K).LABS[m.I0+q] for q in(0,1)); s.sc=bpy.context.scene; s.cam=s.sc.camera; I.animate(I.T0); bpy.context.view_layer.update(); m.setup(C)
        s.a=(Vector(La[1]),Vector(La[2]),La[3]); s.b=(Vector(Lb[1])-C.off,Vector(Lb[2])-C.off,Lb[3]); s.N=round(m.SEC*FPS); s.tmp=f'/dev/shm/kei_mo_{os.getpid()}'; print('장면',round(time.time()-t,1),'초',s.N+1,'장',flush=True)
    def reload(s): g=s.m.G; exec(compile(open(s.m.__file__).read(),s.m.__file__,'exec'),s.m.__dict__); s.m.G=g; s.N=round(s.m.SEC*FPS)
    def L(s,u): e=getattr(s.m,'ease',lambda u:smooth(u))(u); a,b=s.a,s.b; return [a[0].lerp(b[0],e),a[1].lerp(b[1],e),a[2]+(b[2]-a[2])*e]
    def aim(s,L,off): W4.aim(tuple(s.C.F@(L[0]+off)),tuple(s.C.F@(L[1]+off)),L[2],2.2); bpy.context.view_layer.update()
    def where(s,P,off,w,h):
        q=np.squeeze(P['dist']).astype('f4'); q=np.where((q<=0)|~np.isfinite(q),60.,np.minimum(q,60.)); f=s.cam.data.lens/s.cam.data.sensor_width; x=((np.arange(w)+.5)/w-.5)/f; y=(.5-(np.arange(h)+.5)/h)*h/w/f
        D=np.stack([np.broadcast_to(x,(h,w)),np.broadcast_to(y[:,None],(h,w)),np.full((h,w),-1.)],-1); D/=np.linalg.norm(D,axis=-1,keepdims=True); X=np.array(s.C.inv@s.cam.matrix_world); return (D@X[:3,:3].T*q[...,None]+X[:3,3]-np.array(off)).astype('f4'),q
    def free(s):
        """GPU 에 올려 둔 장면을 내린다(안 그러면 다음 차례의 작업이 메모리가 모자라 몇 배 느려진다)"""
        r=s.sc.render; k=(r.resolution_x,r.resolution_y,s.sc.cycles.samples); r.resolution_x,r.resolution_y=32,18; s.sc.cycles.samples=1; r.use_persistent_data=False; r.filepath=s.tmp+'f.exr'; bpy.ops.render.render(write_still=False); r.resolution_x,r.resolution_y,s.sc.cycles.samples=k
    def shoot(s,J,w=480,spp=16,looks=('day',),d=None,pre='p',skip=False,want=None,only=None,chunk=8,defer=None):
        """defer: 룩 네 장을 만드는 일(CPU)을 develop 작업에 맡긴다. 이미 있거나 다른 프로세스가 맡은 장은 건너뛴다"""
        m,C=s.m,s.C; d=d or f'{OUT}/{s.name}_prev'; os.makedirs(d,exist_ok=True); h=w*9//16; J=[j for j in J if not(skip and all(os.path.exists(f'{d}/{pre}{j:04d}_{l}.jpg') for l in looks))]; lk=None; n=0
        try:
            for j in J:
                if defer:
                    try: os.close(os.open(f'{d}/{j:04d}.claim',os.O_CREAT|os.O_EXCL))
                    except FileExistsError: continue
                if lk is None:
                    lk=turn(want); print('GPU',GP[0],flush=True); W4.engine((w,h),spp,7 if w>=1200 else 6,3); [setattr(q,'use',i==GP[0]) for i,q in enumerate([q for q in bpy.context.preferences.addons['cycles'].preferences.devices if q.type=='OPTIX'])]; s.sc.cycles.seed=0
                t=time.time(); u=j/s.N; L=s.L(u); I.animate(I.T0); m.pose(C,u); C.follow(); R={}; tt=[]
                for l,off in(('A',Vector((0,0,0))),('B',C.off)):
                    if l not in(only or m.layers(u)): continue
                    late=list(m.late(u)) if l=='B' else []                                 # 면이 지나는 동안 드러나는 큰 물건(도심항공기): 없는 그림 N 과 있는 그림 B 를 따로 뽑아 섞는다
                    for l_ in(('N','B') if late else (l,)):
                        C.layer(l)
                        if l_=='N': [setattr(o,'hide_render',True) for o in late]
                        s.aim(L,off); f=f'{s.tmp}{l_}.exr'; s.sc.render.filepath=f; q=time.time(); bpy.ops.render.render(write_still=True); tt.append(round(time.time()-q,1)); P=W4.readexr(f); os.remove(f); R[l_]=(P,*s.where(P,off,w,h)); [setattr(o,'hide_render',False) for o in late]
                if len(R)==1: P=next(iter(R.values()))[0]
                else:
                    mix=lambda Pa,Pb,k:{q:(Pa[q]*(1-g)+v*g if q in Pa else v) for q,v in Pb.items() for g in((k[...,None] if v.ndim==3 else k).astype('f4'),)}
                    def over(b): (Pa,pa,da),(Pb,pb,db)=R['A'],R[b]; sa,sb=np.clip(m.front(pa,u,'A'),0,1),np.clip(m.front(pb,u,'B',pa),0,1); return mix(Pa,Pb,sb*(1-(1-sa)*S(.12,.5,db-da)))
                    P=over('B')
                    if 'N' in R: P=mix(over('N'),P,m.wipe(R['B'][1],u))
                if defer: f=f'{defer}/{j:04d}_{os.getpid()}'; np.savez(f+'.part.npz',**{k:np.asarray(v,'f2' if k not in('dist',) else 'f4') for k,v in P.items()}); os.rename(f+'.part.npz',f+'.npz'); print(s.name,j,'/',s.N,round(time.time()-t,1),''.join(R),tt,flush=True); n+=1; looks_=()
                else: looks_=looks
                np.random.seed(7); [W4.develop(P,'in',l).save(f'{d}/{pre}{j:04d}_{l}.jpg',quality=94,subsampling=0) for l in looks_]
                if not defer: print(s.name,j,'/',s.N,round(time.time()-t,1),''.join(R),tt,flush=True); n+=1
                if n%chunk==0 and any(time.time()-os.path.getmtime(q)<3 for q in glob.glob('/dev/shm/kei_first_*') if os.path.exists(q) and q.split('_')[-1] not in os.environ.get('PARTNER','')): s.free(); lk.close(); lk=None; time.sleep(1.2)       # 기다리는 짧은 작업이 있으면 비켜 준다
        finally:
            if lk: s.free(); lk.close()
def main():
    name,mode=sys.argv[1:3]; R=Run(name)
    if mode=='serve':
        D=sys.argv[3]; os.makedirs(D,exist_ok=True); X=dict(globals(),R=R,C=R.C,m=R.m)
        while True:
            for f in sorted(glob.glob(D+'/*.py')):
                so,se=sys.stdout,sys.stderr
                with open(f+'.log','w') as h:
                    sys.stdout=sys.stderr=h; t=time.time()
                    try: R.reload(); exec(compile(open(f).read(),f,'exec'),X)
                    except Exception: traceback.print_exc()
                    print('끝',round(time.time()-t,1),flush=True)
                sys.stdout,sys.stderr=so,se; os.rename(f,f+'.done')
            if os.path.exists(D+'/stop'): return
            time.sleep(.3)
    if mode=='seq':
        i,n=map(int,(sys.argv[3] if len(sys.argv)>3 else '0/1').split('/')); J=list(range(R.N+1)); R.shoot(J if i==0 else J[::-1],1600,int(os.environ.get('SPP',28)),W4.LOOKN,f'{OUT}/{name}','',True)
    else: n=int(sys.argv[3]) if len(sys.argv)>3 else 9; R.shoot(sorted({round(R.N*i/(n-1)) for i in range(n)}),int(sys.argv[4]) if len(sys.argv)>4 else 640)
if __name__=='__main__': main()
