"""한 기관 내부만 빠르게 확인: python try.py KEI [0,1,2 | all] [day,night]  → $OUT/<키>/lab0_day.jpg + sheet.jpg
샷을 직접 줄 수도 있음: python try.py KEI "x,y,z:tx,ty,tz:lens" day   (층 로컬 좌표). GPU 는 잠금으로 한 장당 한 작업만 쓴다"""
import sys,os,time,fcntl; sys.path.insert(0,'/srv/campus/blender')
class Later:
    """장면을 만드는 동안에는 GPU 를 잡지 않고, 첫 렌더 직전에 차례를 잡는다(world4.render4 가 ensure() 를 부른다). close() 하면 놓는다"""
    f=None; closed=False
    def close(s):
        if s.f: s.f.close(); s.f=None
        s.closed=True
    def ensure(s):
        if s.f or s.closed: return
        import glob; w=f'/dev/shm/kei_want_{os.getpid()}'; me=w.replace('want','first'); first=os.environ.get('FIRST')
        while True:
            if first: open(me,'w').close()
            if first or not any(time.time()-os.path.getmtime(q)<5 for q in glob.glob('/dev/shm/kei_first_*') if os.path.exists(q)):
                f=open('/dev/shm/kei_gpu0.lock','w')
                try:
                    fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB); s.f=f; [os.remove(q) for q in(w,me) if os.path.exists(q)]; return
                except OSError: f.close()
            open(w,'w').close(); time.sleep(.5)
LATER=None
def ensure():
    if LATER: LATER.ensure()
def final():
    """acts_all.py 가 GPU 1 번을 최종 렌더 전용으로 쓰는 동안 참"""
    return os.path.exists('/dev/shm/kei_final') and time.time()-os.path.getmtime('/dev/shm/kei_final')<60
def pool():
    """다른 서버에서 돌 때: GPUS=1 SLOTS=4 처럼 쓸 카드와 한 장에 함께 돌 수를 준다. 이 서버에서는 비워 둔다"""
    return [int(g) for g in os.environ['GPUS'].split(',')] if os.environ.get('GPUS') else None
class Slot:
    """렌더 직전에 빈 자리를 잡는다. close() 하면 놓는다"""
    f=None; closed=False
    def __init__(s,g): s.g=g
    def close(s):
        if s.f: s.f.close(); s.f=None
        s.closed=True
    def ensure(s):
        if s.f or s.closed: return
        while True:
            for k in range(int(os.environ.get('SLOTS','2'))):
                f=open(f'/dev/shm/kei_slot{s.g}_{k}.lock','w')
                try: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB); s.f=f
                except OSError: f.close(); continue
                import subprocess                                          # MINFREE=7000: 큰 장면은 그만큼 메모리가 빌 때까지 자리를 쥐고 기다린다
                while os.environ.get('MINFREE') and int(subprocess.run(['nvidia-smi','-i',str(s.g),'--query-gpu=memory.free','--format=csv,noheader,nounits'],capture_output=True,text=True).stdout or 0)<int(os.environ['MINFREE']): time.sleep(3)
                return
            time.sleep(.5)
def gpu(want=False):
    """GPU 두 장 가운데 빈 것을 잡는다. want=True 면 기다리는 동안 표시를 남겨 긴 렌더가 자리를 비켜 준다"""
    global LATER
    if pool(): g=pool()[os.getpid()%len(pool())]; os.environ['CUDA_VISIBLE_DEVICES']=str(g); LATER=Slot(g); return LATER
    if final(): os.environ['CUDA_VISIBLE_DEVICES']='0'; LATER=Later(); return LATER      # 시험 렌더는 모두 0 번에서, 렌더 직전에 차례를 잡는다
    w=f'/dev/shm/kei_want_{os.getpid()}'; me=f'/dev/shm/kei_first_{os.getpid()}'; first=os.environ.get('FIRST'); import glob          # FIRST=1: 사용자에게 바로 보여 줄 짧은 렌더만. 다른 작업은 이 차례가 잡힐 때까지 기다린다
    while True:
        if first: open(me,'w').close()
        for g in(1,0) if first or not any(time.time()-os.path.getmtime(q)<5 for q in glob.glob('/dev/shm/kei_first_*') if os.path.exists(q)) else ():
            f=open(f'/dev/shm/kei_gpu{g}.lock','w')
            try:
                fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB); os.environ['CUDA_VISIBLE_DEVICES']=str(g)
                [os.remove(q) for q in(w,w.replace('want','wait'),me) if os.path.exists(q)]
                return f
            except OSError: f.close()
        open(w if want else w.replace('want','wait'),'w').close()       # wait: 양보를 요구하지는 않지만 기다리는 중이라는 표시
        time.sleep(1)
def anyone():
    """단지 작업이 하나라도 GPU 를 기다리는지(낮은 우선순위 작업이 물러설 때 본다)"""
    import glob
    return any(time.time()-os.path.getmtime(f)<10 for p in('want','wait') for f in glob.glob(f'/dev/shm/kei_{p}_*') if os.path.exists(f))
def wanted():
    """누가 짧은 작업으로 기다리고 있는지(최근 10초 안에 갱신된 표시만)"""
    import glob
    return any(time.time()-os.path.getmtime(f)<10 for f in glob.glob('/dev/shm/kei_want_*') if os.path.exists(f))
if __name__=='__main__':
    k=sys.argv[1]; a=sys.argv[2] if len(sys.argv)>2 else 'all'; looks=(sys.argv[3] if len(sys.argv)>3 else 'day,night').split(','); t=time.time(); lock=gpu(True); print('gpu',os.environ['CUDA_VISIBLE_DEVICES'],'wait',round(time.time()-t,1),flush=True); t=time.time()
    import indoor, clips as C, inst as Q, world4 as W4, interior as I; from PIL import Image
    out=os.environ.get('OUT','/tmp/kei_try')+'/'+k; os.makedirs(out,exist_ok=True); indoor.scene(k); W4.engine(tuple(map(int,os.environ.get('RES','960x540').split('x'))),int(os.environ.get('SPP',40)),8,4); print('build',round(time.time()-t,1),flush=True); P=C.lp(k); L=Q.module(k).LABS
    if ':' in a: S=[(f's{i}',*[tuple(map(float,p.split(','))) for p in q.split(':')[:2]],float(q.split(':')[2])) for i,q in enumerate(a.split(';'))]
    else: S=[(f'lab{i}',*L[i][1:]) for i in(range(len(L)) if a=='all' else map(int,a.split(',')))]
    F=[]
    for n,c,q,l in S: t=time.time(); I.animate(5); W4.aim(P(*c),P(*q),l); W4.render4(f'{out}/{n}','in',looks=looks); F+=[f'{out}/{n}_{x}.jpg' for x in looks]; print(n,round(time.time()-t,1),flush=True)
    w=len(looks); im=[Image.open(f).resize((800,450)) for f in F]; Z=Image.new('RGB',(804*w,454*len(S)))
    for i,q in enumerate(im): Z.paste(q,(804*(i%w),454*(i//w)))
    Z.save(out+'/sheet.jpeg',quality=88); print('sheet',out+'/sheet.jpeg')
