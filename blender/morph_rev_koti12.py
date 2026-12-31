"""되돌아가는 전환(열차 방 → 자율주행차 방)을 뽑는다. 엔진은 morph_core_koti12.py 그대로이고 카메라의 처음과 끝만 바꾼다
  python morph_rev_koti12.py serve <명령 폴더>              장면을 띄워 두고 *.py 명령을 차례로 실행(안무는 명령마다 다시 읽는다). <폴더>/stop 이 있으면 끝낸다
  python morph_rev_koti12.py seq <나올 폴더> <중간 폴더(/dev/shm)> [뒤에서부터=0/1]   모든 장 1600x900. 두 겹을 섞어 시간대 그림을 만드는 일은 morph_tools/rev_work.py <중간 폴더> <나올 폴더> 가 한다
차례: ONCPU=1 이면 GPU 없이 CPU 로(작은 미리보기), FIRST=1 이면 먼저, 아니면 try.gpu(True) 의 순서를 따른다"""
import sys,os,time,glob,traceback; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import morph_core_koti12 as E; from morph_core_koti12 import *
class polite:
    def __init__(s,want=None):
        s.f=TRY.gpu(True)
        if isinstance(s.f,TRY.Later): s.f.ensure()
        E.GP[0]=int(os.environ['CUDA_VISIBLE_DEVICES'].split(',')[0]); os.environ['CUDA_VISIBLE_DEVICES']='0,1'
    def close(s): s.f.close()
class cpu:
    def __init__(s,want=None): pass
    def close(s): pass
if os.environ.get('ONCPU'):                                                     # GPU 차례를 기다리는 동안 뼈대만 보는 작은 렌더(스레드 6개)
    _e=W4.engine
    def engine(*a,**k): _e(*a,**k); c=bpy.context.scene; c.cycles.device='CPU'; c.render.threads_mode='FIXED'; c.render.threads=6
    W4.engine=engine; E.turn=cpu
elif not os.environ.get('FIRST'): E.turn=polite
def make(name='morph_koti12_rev'):
    R=E.Run(name); R.a,R.b=R.b,R.a; C,m=R.C,R.m; I.animate(I.T0); m.pose(C,1.); bpy.context.view_layer.update(); KEEP={o for o,*_ in m.G['car'][1]+m.G['car'][2]}; n=0
    for o in bpy.data.objects:                                                   # 보이지 않는 도시 연구실 쪽은 빼고, 재질 그림은 2K 로 묶어 메모리를 줄인다
        if o.type!='MESH' or o.hide_render or o in C.A or o in C.B or o in KEEP: continue
        b=[C.inv@o.matrix_world@Vector(v) for v in o.bound_box]
        if min(v.x for v in b)>-3 and max(v.x for v in b)<17.95 and min(v.z for v in b)>-.5 and max(v.z for v in b)<4.2 and min(v.y for v in b)>-.5 and max(v.y for v in b)<24: o.hide_render=True; n+=1
    bpy.context.scene.render.use_simplify=True; bpy.context.scene.cycles.texture_limit_render='2048'; print('가볍게',n,flush=True); return R
def steady(R,J,*a,**k):
    """GPU 메모리가 모자라 멈추면 비우고 잠시 뒤 남은 장부터 잇는다"""
    d,z,pre=k['d'],k.get('defer'),k.get('pre','p'); done=lambda j:os.path.exists(f'{d}/{j:04d}.ok') or all(os.path.exists(f'{d}/{pre}{j:04d}_{l}.jpg') for l in k['looks'])
    for n in range(40):
        L=[j for j in J if not done(j)]
        if not L: return
        try: R.shoot(L,*a,**k); return
        except RuntimeError as e:
            print('다시',n,str(e)[:80].replace('\n',' '),flush=True)
            if z:
                for j in L:
                    if os.path.exists(f'{d}/{j:04d}.claim') and not glob.glob(f'{z}/{j:04d}_*') and not os.path.exists(f'{d}/{j:04d}_night.jpg'): os.remove(f'{d}/{j:04d}.claim')
            time.sleep(6)
def room(g):
    """그 GPU 의 빈 메모리(MB). 이 프로세스가 이미 쥔 것은 빈자리로 친다"""
    import subprocess; q=lambda *a:subprocess.run(['nvidia-smi','-i',str(g),*a],capture_output=True,text=True).stdout; own=sum(int(l.split(',')[1]) for l in q('--query-compute-apps=pid,used_memory','--format=csv,noheader,nounits').splitlines() if l.split(',')[0].strip()==str(os.getpid())); return int(q('--query-gpu=memory.free','--format=csv,noheader,nounits') or 0)+own
NEED=int(os.environ.get("NEED",3900))
def fast(R,J,d,z,w=1600,spp=28,own=None):
    """렌더만 이 프로세스가 하고, 두 겹을 섞고 네 시간대 그림을 만드는 일은 morph_tools/rev_work.py 에 넘긴다. 겹을 바꿀 때 물체를 숨기지 않고 멀리 치운다(숨기면 매번 장면 관계를 다시 계산해 한 장에 15초가 더 든다)"""
    import pickle
    m,C,s=R.m,R.C,R; h=w*9//16; FAR=Matrix.Translation((0,0,-400)); os.makedirs(d,exist_ok=True); os.makedirs(z,exist_ok=True); [setattr(o,'hide_render',False) for o in C.A|C.B]; lk=None; n=0; sd=bpy.data.objects['sun_dusk']; J=list(J); bad=0
    done=lambda j:os.path.exists(f'{d}/{j:04d}_night.jpg') or os.path.exists(f'{z}/{j:04d}.pkl') or glob.glob(f'{z}/{j:04d}.pkl.*')
    try:
        while J:
            j=J.pop(0)
            if done(j): continue
            new=lk is None
            while lk is None:                                                    # 다른 작업이 차례를 놓고도 메모리를 쥐고 있을 때가 있다. 빈자리가 날 때만 차례를 잡는다
                if max(room(g) for g in((0,) if TRY.final() else (0,1)))<NEED: time.sleep(1); continue
                lk=E.turn()
                if room(E.GP[0])<NEED: lk.close(); lk=None; time.sleep(2)
                else: print('GPU',E.GP[0],'빈 메모리',room(E.GP[0]),flush=True)
            if new: os.environ['FULL']='1'; W4.engine((w,h),spp,7,3); [setattr(q,'use',i==E.GP[0]) for i,q in enumerate([q for q in bpy.context.preferences.addons['cycles'].preferences.devices if q.type=='OPTIX'])]; s.sc.cycles.seed=0
            t=time.time(); u=j/s.N; L=s.L(u); I.animate(I.T0); m.pose(C,u); C.follow(); C.layer=Ctx.layer.__get__(C); m.G.pop('layer0',None); PM={o:o.matrix_world.copy() for o in C.A|C.B}; late=set(m.late(u)); X=dict(j=j,u=u,w=w,h=h,solid=m.G['solid_r'](u*m.SEC),L={}); tt=[round(time.time()-t,1)]
            try:
                for l,off in(('A',Vector((0,0,0))),('B',C.off)):
                    if l not in m.layers(u): continue
                    for l_ in(('N','B') if late and l=='B' else (l,)):
                        q=time.time(); [setattr(o,'matrix_world',M_ if (o in (C.A if l=='A' else C.B) and not(l_=='N' and o in late)) else FAR@M_) for o,M_ in PM.items()]; g=not(l=='A' and 0<u and m.edge(u*m.SEC)>21.5)
                        if sd.visible_glossy!=g: sd.visible_glossy=g; sd.update_tag()
                        s.aim(L,off); f=f'{z}/{j:04d}_{l_}.exr'; s.sc.render.filepath=f; bpy.ops.render.render(write_still=True); X['L'][l_]=(f,np.array(C.inv@s.cam.matrix_world),s.cam.data.lens/s.cam.data.sensor_width,tuple(off)); tt.append(round(time.time()-q,1))
            except RuntimeError as e:
                print('다시',j,str(e)[:70].replace('\n',' '),flush=True); J.insert(0,j); bad+=1
                try: s.free()
                except RuntimeError: pass
                lk.close(); lk=None; time.sleep(6)
                if bad>30: raise
                continue
            finally: [setattr(o,'matrix_world',M_) for o,M_ in PM.items()]
            pickle.dump(X,open(f'{z}/{j:04d}.part','wb')); os.rename(f'{z}/{j:04d}.part',f'{z}/{j:04d}.pkl'); n+=1; print(j,round(time.time()-t,1),''.join(X['L']),tt,flush=True)
            while len(glob.glob(z+'/*.exr'))>60: time.sleep(1)
            if n%8==0 and any(time.time()-os.path.getmtime(q)<3 for q in glob.glob('/dev/shm/kei_first_*') if os.path.exists(q)): s.free(); lk.close(); lk=None; time.sleep(1.2)
    finally:
        if lk:
            try: s.free()
            finally: lk.close()
def main():
    R=make(); mode,D=sys.argv[1:3]
    if mode=='serve':
        os.makedirs(D,exist_ok=True); X=dict(globals(),R=R,C=R.C,m=R.m,steady=steady,fast=fast)
        while not os.path.exists(D+'/stop'):
            for f in sorted(glob.glob(D+'/*.py')):
                so,se=sys.stdout,sys.stderr
                with open(f+'.log','w') as h:
                    sys.stdout=sys.stderr=h; t=time.time()
                    try: R.reload(); exec(compile(open(f).read(),f,'exec'),X)
                    except Exception: traceback.print_exc()
                    print('끝',round(time.time()-t,1),flush=True)
                sys.stdout,sys.stderr=so,se; os.rename(f,f+'.done')
            time.sleep(.3)
    else:
        z=sys.argv[3]; J=list(range(R.N+1)); J=J[::-1] if len(sys.argv)>4 and sys.argv[4]=='1' else J; fast(R,J,D,z,spp=int(os.environ.get('SPP',28)))
if __name__=='__main__': main()
