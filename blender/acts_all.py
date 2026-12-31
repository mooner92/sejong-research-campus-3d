"""연구실 동작 최종 렌더와 페이지 반영
  python acts_all.py plan                 방마다 남은 장수
  python acts_all.py run KEI_0,KLI_1      순서대로 정지 화면 → 반복 영상 → 변환 → 페이지에 넣기(두 장의 GPU)
  python acts_all.py watch                approved.txt 를 보며 계속
  python acts_all.py put KLI_1            렌더가 끝난 것만 페이지에 넣기"""
import sys,os,json,subprocess,time,threading,queue,shutil,glob
H=os.path.dirname(os.path.abspath(__file__)); OUT='/srv/render/acts'; M='/srv/campus/site/media'; AD='/srv/campus/data/acts/'; LOOK=('dawn','day','dusk','night'); PUT=threading.Lock()
labs=lambda:[f'{k}_{i}' for i in range(5) for k in('KEI','STEPI','KOTI','KIEP','KLI','KIET','KIHASA','NYPI','KRIVET') if i<(5 if k=='KEI' else 3)]
def frames(n): f=f'{AD}{n}.json'; return int(round(json.load(open(f))['T']*24)) if os.path.exists(f) else 0
loop=lambda n:n.replace('_','_loop')
def left(n,st=None): t=frames(n); return t and sum(not os.path.exists(f'{OUT}/{loop(n)}/{j:04d}_night.jpg') for j in range(0,t,st or 1))
def still(n): return os.path.exists(f'{OUT}/{n}/still_night.jpg')
SL=f'{OUT}/steps.json'                       # 방마다 몇 장에 한 장을 렌더할지(느린 동작은 3)
def step(n): return int(json.load(open(SL)).get(n,2)) if os.path.exists(SL) else 2
NEED=4300                       # 한 작업이 쓰는 GPU 메모리(MB)
def free(g): return int(subprocess.run(['nvidia-smi','-i',str(g),'--query-gpu=memory.free','--format=csv,noheader,nounits'],capture_output=True,text=True).stdout)
G=os.environ.get('LANE','1'); HOLD=None; LK=threading.Lock(); RUN={}          # 이 대기열은 GPU 한 장을 끝까지 혼자 쓴다(시험 렌더는 다른 한 장)
def beat():
    while True: open('/dev/shm/kei_final','w').close(); time.sleep(15)
def hold():
    global HOLD; threading.Thread(target=beat,daemon=True).start()
    import fcntl; HOLD=open(f'/dev/shm/kei_gpu{G}.lock','w')
    while True:
        try: fcntl.flock(HOLD,fcntl.LOCK_EX|fcntl.LOCK_NB); return
        except OSError: time.sleep(.05)
def call(mode,n):
    """메모리가 남으면 다른 방과 나란히 렌더한다(준비 시간이 반이라 겹치면 더 빠르다)"""
    k,i=n.split('_')
    while True:
        with LK:
            if len(RUN)<int(os.environ.get('N','2')): RUN[n+mode]=time.time(); break
        time.sleep(5)
    try:
        with open(f'{OUT}/log_{n}_{mode}.txt','a') as lg: return subprocess.run([sys.executable,'-u','act.py',mode,k,i],cwd=H,env={**os.environ,'OUT':CK if mode=='check' else OUT,'NOLOCK':'1','CUDA_VISIBLE_DEVICES':G,'STEP':str(step(n)),'RES':'1920x1080','SPP':'150' if mode=='base' else '28','XPMEM':'900',**({'XP':'numpy'} if mode=='base' else {})},stdout=lg,stderr=subprocess.STDOUT).returncode
    finally: RUN.pop(n+mode,None)
def put(n):
    with PUT:
        k=frames(n) and not left(n)
        if k: [os.remove(f) for l in LOOK for e in('webm','mp4') for f in[f'{M}/{l}/{loop(n)}.{e}'] if os.path.exists(f)]; time.sleep(1); shutil.copyfile(f'{AD}{n}.json',f"{AD.replace('/acts/','/acts_live/')}{n}.json")      # 새 정지 화면에 옛 영상이 겹치지 않게 먼저 내린다. 움직이는 영역은 영상이 나갈 때 함께 페이지에 알린다
        if still(n):
            for l in LOOK: a,b=f'{OUT}/{n}/still_{l}.jpg',f'{M}/{l}/{n}.jpg'; shutil.copyfile(a,b+'.part'); os.replace(b+'.part',b)
        if k: subprocess.run(['nice','-n','10',sys.executable,'encode.py',OUT,'24',loop(n)],cwd=H,check=True,stdout=subprocess.DEVNULL); subprocess.run(['nice','-n','5',sys.executable,'-u','crisp.py','loop',loop(n)],cwd=H,check=True)
        print(time.strftime('%H:%M'),'페이지에 넣음',n,'정지 화면' if still(n) else '','동작' if frames(n) and not left(n) else '',flush=True)
CK='/tmp/campus/act'
def check(n):
    """코드가 바뀐 뒤 점검하지 않은 방은 움직이는 영역과 속도를 다시 잰다(그림은 CK/<키>/act<방>.jpeg)"""
    k,i=n.split('_'); f=f'{CK}/{k}/act{i}.jpeg'; src=f'{H}/inst_{k.lower()}.py'
    if os.path.exists(f) and os.path.exists(f'{AD}{n}.json') and os.path.getmtime(f)>os.path.getmtime(src): return
    call('check',n); L=open(f'{OUT}/log_{n}_check.txt').read().split('== ')[-1]; import re; v=[float(x) for x in re.findall(r'가장 빠를 때 +([\d.]+)px',L)]; d=json.load(open(SL)) if os.path.exists(SL) else {}; d[n]=3 if v and max(v)<=9 else 2; json.dump(d,open(SL,'w')); print(time.strftime('%H:%M'),'점검',n,'속도',max(v or [0]),re.findall(r'움직이는 영역 \d+%|!![^\n]+|되풀이가 이어지지[^\n]*',L),flush=True)
def one(n):
    t=time.time(); r=0
    if n.endswith('!'):
        n=n[:-1]
        if not still(n): call('base',n)
        put(n); return
    check(n)
    if not still(n): r=call('base',n)
    for _ in range(3):
        if not left(n,step(n)): break
        r=call('seq',n)
    if step(n)>1 and not left(n,step(n)) and left(n): subprocess.run([sys.executable,'between.py',f'{OUT}/{loop(n)}',str(frames(n))],cwd=H,env={**os.environ,'CUDA_VISIBLE_DEVICES':G})
    print(time.strftime('%H:%M'),n,f'{round((time.time()-t)/60)}분 남음 {left(n)}','' if not r else f'종료코드 {r}',flush=True); put(n)
if __name__=='__main__':
    m=sys.argv[1]; L=sys.argv[2].split(',') if len(sys.argv)>2 else labs(); os.makedirs(OUT,exist_ok=True)
    if m=='plan': [print(n,'정지' if still(n) else '-',left(n),'/',frames(n)) for n in L]
    elif m=='put': [put(n) for n in L]
    elif m=='watch': hold(); print('GPU',G,'확보',flush=True)
    if m=='watch':      # approved.txt 에 적힌 방을 차례로. 줄을 더하면 이어서 하고, END 가 있으면 다 끝낸 뒤 멈춘다
        busy=set(); lk=threading.Lock(); fail={}
        def nx():
            with lk:
                A=[x.strip() for x in open(f"{OUT}/{os.environ.get('LIST','approved.txt')}") if x.strip()]
                for n in A:
                    if n.endswith('!'):
                        if n not in busy and fail.get(n,0)<2 and not still(n[:-1]): busy.add(n); return n
                        continue
                    if n!='END' and n not in busy and n+'!' not in busy and fail.get(n,0)<2 and(left(n)or not still(n)or not os.path.exists(f'/srv/render/crisp_done/dawn_{loop(n)}.mp4')): busy.add(n); return n
                return 'END' if 'END' in A and not busy else None
        def w():
            while True:
                n=nx()
                if n=='END': return
                if not n: time.sleep(20); continue
                try: one(n)
                except Exception as e: print(n,'오류',repr(e)[:200],flush=True)
                if not still(n.rstrip('!')) or not n.endswith('!') and left(n): fail[n]=fail.get(n,0)+1
                busy.discard(n)
        T=[threading.Thread(target=w) for _ in range(int(os.environ.get('N','2')))]; [t.start() for t in T]; [t.join() for t in T]; print('끝')
    elif m=='run':
        hold(); q=queue.Queue(); [q.put(n) for n in L]
        def w():
            while True:
                try: n=q.get_nowait()
                except queue.Empty: return
                try: one(n)
                except Exception as e: print(n,'오류',e,flush=True)
        T=[threading.Thread(target=w) for _ in range(int(os.environ.get('N','2')))]; [t.start() for t in T]; [t.join() for t in T]; print('끝')
