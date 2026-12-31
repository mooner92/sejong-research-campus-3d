"""방 전환 최종 렌더 대기열: python legq.py <목록 파일>. 한 줄에 '<안무> <키_leg번호> [back | <거꾸로 안무>[+back]]' 또는 'chain <키_go번호번호>'(사이 전환이 out 에 다 놓이면 건너뛰기 영상)
W 개(기본 2)를 나란히. 줄을 더하면 이어서 한다. 앞으로, (있으면) 거꾸로를 1920 너비로 그리고 crisp.py 로 페이지용 영상까지 만든다. 끝난 것은 <목록>.done"""
import sys,os,time,subprocess,threading
H=os.path.dirname(os.path.abspath(__file__)); q=sys.argv[1]; dn=q+'.done'; bad={}; busy=set(); K=threading.Lock(); O=os.path.dirname(q)+'/morph/out/'
run=lambda *a:subprocess.run([sys.executable,'-u',*a],cwd=H).returncode
def ready(x):
    p=x.split()
    if p[0]!='chain': return True
    k,g=p[1].split('_go'); return all(os.path.isdir(f'{O}{k}_leg{i}') for i in range(int(g[0]),int(g[1]))) and not any(b.split()[-1 if b.startswith('chain') else 1].startswith(k+'_leg') for b in busy)
def nx():
    with K:
        D=set(open(dn).read().split('\n')) if os.path.exists(dn) else set(); L=list(dict.fromkeys(x.strip() for x in open(q) if x.strip()))
        for x in L:
            if x not in D and x not in busy and bad.get(x,0)<3 and ready(x): busy.add(x); return x
def one(x):
    m,k,*b=x.split(); t=time.time(); print(time.strftime('%H:%M'),'시작',x,flush=True)
    r=run('chain.py','go',k) if m=='chain' else run('lane_run.py','morph2.py',m,'all','1920')
    if not r and b: n,_,z=b[0].partition('+'); r=run('lane_run.py','morph2.py',*((m,'all','1920','back') if n=='back' else (n,'all','1920',*([z] if z else []))))
    if not r: r=run('crisp.py','leg',k)
    print(time.strftime('%H:%M'),'끝' if not r else f'실패 {r}',x,round((time.time()-t)/60,1),'분',flush=True)
    with K:
        busy.discard(x)
        if r: bad[x]=bad.get(x,0)+1
        else: open(dn,'a').write(x+'\n')
def w():
    while True:
        x=nx()
        if x: one(x)
        else: time.sleep(20)
T=[threading.Thread(target=w) for _ in range(int(os.environ.get('W','2')))]; [t.start() for t in T]; [t.join() for t in T]
