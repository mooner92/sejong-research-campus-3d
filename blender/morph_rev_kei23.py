"""되돌아가는 전환(순환경제 → 물관리)에 쓸 물 부분만 다시 뽑는다. 화면에서 물이 보이는 네모만 렌더해, 앞으로 갈 때의 장(kei23/seq)에 부드럽게 얹는다
  python morph_rev_kei23.py <나올 폴더> <처음> <끝> [너비=1600] [표본=24] [걸음=9]      24 fps 번호. 걸음마다 먼저 뽑고 나머지를 채운다. 이미 있는 장은 건너뛴다"""
import sys,os,time; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import morph_core_kei23 as E; from morph_core_kei23 import *; from concurrent.futures import ThreadPoolExecutor
BOX=(560/1600,195/900,1565/1600,825/900)                                          # 왼, 위, 오른, 아래
class polite:
    def __init__(s):
        s.f=TRY.gpu(True)
        if isinstance(s.f,TRY.Later): s.f.ensure()
        E.GPU[0]=int(os.environ['CUDA_VISIBLE_DEVICES'].split(',')[0]); os.environ['CUDA_VISIBLE_DEVICES']='0,1'; print('GPU',E.GPU[0],flush=True)
    def close(s): s.f.close()
class shared:
    """한 차례를 내 다른 렌더(SHARE=그 번호)와 나눠 쓴다: 그쪽이 GPU 0 의 차례를 쥐고 있는 동안에만 렌더한다"""
    @staticmethod
    def held():
        n=str(os.stat('/dev/shm/kei_gpu0.lock').st_ino); return any(l.split()[1]=='FLOCK' and l.split()[4]==os.environ['SHARE'] and l.split()[5].endswith(':'+n) for l in open('/proc/locks') if len(l.split())>5)
    def __init__(s):
        while not s.held(): time.sleep(1)
        E.GPU[0]=0; print('차례를 나눠 씀',flush=True)
    def close(s): pass
def room(g):
    """그 GPU 의 빈 메모리(MB). 이 프로세스가 이미 쥔 것은 빈자리로 친다"""
    import subprocess; q=lambda *a:subprocess.run(['nvidia-smi','-i',str(g),*a],capture_output=True,text=True).stdout; own=sum(int(l.split(',')[1]) for l in q('--query-compute-apps=pid,used_memory','--format=csv,noheader,nounits').splitlines() if l.split(',')[0].strip()==str(os.getpid())); return int(q('--query-gpu=memory.free','--format=csv,noheader,nounits') or 0)+own
def main():
    d,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); w=int(sys.argv[4]) if len(sys.argv)>4 else 1600; spp=int(sys.argv[5]) if len(sys.argv)>5 else 24; step=int(sys.argv[6]) if len(sys.argv)>6 else 9; looks=os.environ.get('LOOK',','.join(W4.LOOKN)).split(','); os.makedirs(d,exist_ok=True)
    indoor.scene('KEI'); R=E.Run('morph_kei23_rev',True); C=R.C; FAR=Matrix.Translation((0,0,-400)); PM={}
    for o in C.A|C.B:
        if o.hide_render: o.hide_render=False
    def layer(l):
        """겹을 바꿀 때 물체를 숨기지 않고 멀리 치운다(숨김을 바꾸면 장면 관계를 매번 다시 계산해 한 장에 15초가 더 든다)"""
        PM or PM.update({o:o.matrix_world.copy() for o in C.A|C.B})
        for o,M_ in PM.items(): o.matrix_world=M_ if o in (C.A if l=='A' else C.B) else FAR@M_
    C.layer=layer; h=w*9//16; r=R.sc.render; r.use_border=True; r.use_crop_to_border=False; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=BOX[0],BOX[2],1-BOX[3],1-BOX[1]; J=[j for j in sorted(range(a,b+1),key=lambda j:(j%step!=0,j%2,j if os.environ.get('UP') else -j)) if not all(os.path.exists(f'{d}/{j:04d}_{l}.jpg') for l in looks)]; F=[]
    def save(P,j):
        np.random.seed(7)
        for l in looks: W4.develop(P,'in',l).save(f'{d}/.{j:04d}_{l}.jpg',quality=95,subsampling=0); os.rename(f'{d}/.{j:04d}_{l}.jpg',f'{d}/{j:04d}_{l}.jpg')
    with ThreadPoolExecutor(1) as ex:
        while J:
            lk=None
            while lk is None:                                                    # 빈 메모리가 있을 때만 차례를 잡는다
                if max(room(g) for g in((0,) if TRY.final() else (0,1)))<int(os.environ.get('NEED',4300)): time.sleep(2); continue
                lk=shared() if os.environ.get('SHARE') else polite() if not os.environ.get('FIRST') else E.lock()
                if room(E.GPU[0])<int(os.environ.get('NEED',4300)): lk.close(); lk=None; time.sleep(3)
            os.environ['FULL']='1'; W4.engine((w,h),spp,7,3); [setattr(q,'use',i==E.GPU[0]) for i,q in enumerate([q for q in bpy.context.preferences.addons['cycles'].preferences.devices if q.type=='OPTIX'])]; R.sc.cycles.seed=0; n=0
            try:
                while J and n<8:
                    if os.environ.get('SHARE') and not shared.held(): break
                    j=J.pop(0); t=time.time()
                    if all(os.path.exists(f'{d}/{j:04d}_{l}.jpg') for l in looks): continue
                    P=R.frame(j/R.N,w,h); [setattr(o,'matrix_world',M_) for o,M_ in PM.items()]; PM.clear(); n+=1
                    while len([f for f in F if not f.done()])>1: time.sleep(.2)
                    F.append(ex.submit(save,P,j)); print(j,round(time.time()-t,1),R.tt,flush=True)
            except RuntimeError as e: print('다시',str(e)[:80],flush=True); J.insert(0,j); [setattr(o,'matrix_world',M_) for o,M_ in PM.items()]; PM.clear(); time.sleep(6)
            finally:                                                             # GPU 에 올려 둔 장면을 내리고 차례를 놓는다
                k=(r.resolution_x,r.resolution_y); r.resolution_x,r.resolution_y=32,18; R.sc.cycles.samples=1; r.use_persistent_data=False; r.filepath=R.tmp+'f.exr'
                try: bpy.ops.render.render(write_still=False)
                except RuntimeError: pass
                r.resolution_x,r.resolution_y=k; lk.close()
            time.sleep(1.2)
    [f.result() for f in F]; print('끝',flush=True)
main()
