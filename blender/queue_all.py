"""최종 렌더 대기열. GPU 두 장을 나눠 쓰고, 끊겨도 이미 있는 프레임은 건너뛰며 이어진다
  python queue_all.py plan            할 일과 남은 장수
  python queue_all.py run [이름조각]   실행(이름에 조각이 든 것만)"""
import sys,os,subprocess,time,threading,queue as Q_
sys.path.insert(0,'/srv/campus/blender'); HERE=os.path.dirname(os.path.abspath(__file__))
OUT=os.environ.get('OUT','/srv/render/final'); PY=sys.executable
def jobs():
    import clips as C, inst as I
    J=[]; add=lambda n,mode,arg,spp,it,fr:J.append(dict(n=n,mode=mode,arg=arg,spp=spp,it=it,fr=fr))
    seq=lambda c:(lambda q:[f'{i:04d}' for i in range(int(round(q['T']*q.get('fps',C.FPS)))+(int(round(C.LOOPX*q['fps'])) if 'loop' in q else 0)+1)])(C.CLIPS[c])
    tour=[f'{a}_{b}' for a,b,_ in C.TOUR]; K=sorted(I.ready(),key=lambda k:k!='KEI')
    add(','.join(tour[:3]),'still','0',160,'0',['u0.00']); add(','.join(tour[3:]),'still','0,1',160,'0',['u0.00','u1.00'])
    L={k:[f'{k}_leg{i}' for i in range(len(I.module(k).LABS)-1)] for k in K}
    for k in K: add(','.join(L[k]),'still','ends',150,'0',None)                      # 연구실 정지화면
    for c in tour: add(c,'seq','0,1,99999',36,'0',seq(c))
    for k in K[:1]: add(f'{k}_in','seq','0,1,99999',36,'1',seq(f'{k}_in')); [add(c,'seq','0,1,99999',40,'0',seq(c)) for c in L[k]]
    for k in K[1:]: add(f'{k}_in','seq','0,1,99999',36,'1',seq(f'{k}_in'))
    for k in K[1:]: [add(c,'seq','0,1,99999',40,'0',seq(c)) for c in L[k]]
    n=max(len(I.module(k).LABS) for k in K)
    for i in range(n):                 # 방마다 반복 영상: 첫 방부터 기관을 돌아가며
        for k in K:
            if i<len(I.module(k).LABS): add(f'{k}_loop{i}','seq','0,1,99999',30,'0',seq(f'{k}_loop{i}'))
    return J
def left(j):
    N=j['n'].split(','); return sum(not os.path.exists(f'{OUT}/{c}/{f}_night.jpg') for c in N for f in (j['fr'] or ['u0.00']+(['u1.00'] if c==N[-1] else [])))
def work(g,q):
    while True:
        try: j=q.get_nowait()
        except Q_.Empty: return
        if not left(j): continue
        t=0
        while t<3:
            e={**os.environ,'OUT':OUT,'RES':'1600x900','SPP':str(j['spp']),'INTERIORS':j['it']}; e.pop('CUDA_VISIBLE_DEVICES',None); a=time.time(); n0=left(j)
            with open(f"{OUT}/log/{j['n'].split(',')[0]}_{j['mode']}.log",'a') as f: r=subprocess.run(['nice','-n','5',PY,'shoot.py',j['n'],j['mode'],j['arg']],cwd=HERE,env=e,stdout=f,stderr=subprocess.STDOUT)
            n1=left(j); print(time.strftime('%H:%M'),j['n'],j['mode'],f'{n0-n1}장',f'{round(time.time()-a)}초','남음',n1,'' if r.returncode==0 else f'종료코드 {r.returncode}',flush=True)
            if not n1: break
            t+=r.returncode!=75      # 75=자리 양보: 실패로 세지 않고 이어서 한다
            time.sleep(8)
if __name__=='__main__':
    J=[j for j in jobs() if len(sys.argv)<3 or any(x in j["n"] for x in sys.argv[2].split(","))]
    if len(sys.argv)>3: J=[j for j in J if j['mode']==sys.argv[3]]
    if sys.argv[1]=='plan':
        for j in J: print(j['mode'],j['spp'],j['n'],left(j),'/',(len(j['fr'])*len(j['n'].split(',')) if j['fr'] else len(j['n'].split(','))+1))
        print('합계',sum(map(left,J)))
    else:
        os.makedirs(OUT+'/log',exist_ok=True); q=Q_.Queue(); [q.put(j) for j in J]; T=[threading.Thread(target=work,args=(g,q)) for g in(0,1)]; [t.start() for t in T]; [t.join() for t in T]; print('끝. 남은 장수',sum(map(left,J)))
