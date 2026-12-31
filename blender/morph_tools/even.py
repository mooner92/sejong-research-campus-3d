"""되돌아가는 장의 빠르기를 고르게 한다. RIFE 에 사이의 때(0.3 같은 값)를 바로 물으면 앞뒤 장 가까이에서는 덜 움직이고 가운데서 몰아 움직여 화면이 한 장 걸러 툭툭 걸린다.
가운데(0.5)만 세 번 되풀이해 물으면 여덟 칸이 고르게 나뉜다. 그 칸들을 셔터가 열린 동안만큼 겹친다
  even.py kei <다시 뽑은 폴더> <나올 폴더> <시간대,..> [장 번호 식]       빠르기와 합성은 rev_kei.py 의 것
  even.py seq <장 폴더> <나올 폴더> <시간대,..> [장 번호 식] [셔터=0.5]   빈 번호가 있는 48 fps 장(KOTI)
차례: try.gpu(True) 로 GPU 를 잡는다. MINE=0/1 이면 그 GPU 의 차례를 이미 자기 렌더가 쥐고 있다는 뜻"""
import sys,os,glob,time,shutil; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,os.path.dirname(H)]
MODE,A,O,LK=sys.argv[1:5]; LK=LK.split(','); lock=None
if os.environ.get('MINE'): os.environ['CUDA_VISIBLE_DEVICES']=os.environ['MINE']
else:
    from importlib import import_module; T=import_module('try'); lock=T.gpu(True)
    if isinstance(lock,T.Later): lock.ensure()
import between as BT, numpy as np, torch
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
M=int(os.environ.get('M',9)); os.makedirs(O,exist_ok=True); torch.set_num_threads(3); dt=torch.float16
class Even:
    """K: 가진 장의 번호, get(k): 0~1 의 1600x900x3"""
    def __init__(s,m,K,get,keep): s.m,s.K,s.get,s.keep,s.F,s.S=m,sorted(K),get,keep,{},{}
    def key(s,k):
        if k not in s.F: a=torch.from_numpy(np.ascontiguousarray(s.get(k))).permute(2,0,1)[None].float().cuda(); s.F[k]=torch.nn.functional.pad(a,(0,-1600%64,0,-900%64),'replicate').to(dt)
        return s.F[k]
    def sub(s,a,b,n):
        if n==0: return s.key(a)
        if n==8: return s.key(b)
        if (a,n) not in s.S: d=n&-n; s.S[a,n]=s.m(torch.cat([s.sub(a,b,n-d),s.sub(a,b,n+d)],1),.5,[16,8,4,2,1]).clamp(0,1).to(dt)
        return s.S[a,n]
    def at(s,t):
        a=max(k for k in s.K if k<=t+1e-6); b=min((k for k in s.K if k>t+1e-6),default=a)
        if a==b: return s.key(a).float()**2.2
        x=(t-a)/(b-a)*8; n=min(int(x+1e-6),7); f=x-n; p=s.sub(a,b,n).float()**2.2; return p if f<.02 else p*(1-f)+s.sub(a,b,n+1).float()**2.2*f
    def drop(s,t): [s.F.pop(q) for q in list(s.F) if abs(q-t)>s.keep]; [s.S.pop(q) for q in list(s.S) if abs(q[0]-t)>s.keep]
sv=lambda im,p:(Image.fromarray(im).save(p+'.tmp','JPEG',quality=95,subsampling=0),os.rename(p+'.tmp',p))
if MODE=='kei':
    av=sys.argv; sys.argv=['rev_kei.py',A,O,','.join(LK)]; import rev_kei as Q; sys.argv=av; Q.HALF=True; Q.dt=dt; END=Q.K
    def span(k): dc=abs(Q.C_(min(k+.5,Q.K))-Q.C_(max(k-.5,0))); return Q.C_(k),min(1.,k/4,(Q.K-k)/4)*dc*(.8 if 50<Q.C_(k)<60 else 1.)
else:
    idx={l:{int(os.path.basename(f)[:4]):f for f in glob.glob(f'{A}/[0-9]*_{l}.jpg') if '.part' not in f} for l in LK}; END=max(idx[LK[0]]); SH=float(sys.argv[6]) if len(sys.argv)>6 else .5
    def span(k): return k,min(1.,k/3,(END-k)/3)*SH
R=range(END+1) if len(sys.argv)<6 else eval(sys.argv[5])
try:
    m=BT.net('cuda').half()
    if MODE=='kei': Q.NET[0]=m
    with ThreadPoolExecutor(4) as ex, torch.inference_mode():
        for l in LK:
            E=Even(m,range(Q.N+1),lambda j:Q.src(j,l),2) if MODE=='kei' else Even(m,idx[l],lambda j:np.asarray(Image.open(idx[l][j]).convert('RGB'),'f4')/255,9)
            for k in R:
                p=f'{O}/{k:04d}_{l}.jpg'
                if MODE=='kei' and k==0: shutil.copyfile(f'{Q.D}/{Q.N:04d}_{l}.jpg',p); continue
                if MODE!='kei' and k in(0,END): shutil.copyfile(idx[l][k],p); continue
                c,g=span(k); top=max(E.K); n=M if g>.02 else 1; acc=sum(E.at(min(max(c+((q/(n-1)-.5)*g if n>1 else 0),0),top)) for q in range(n))/n
                ex.submit(sv,(acc[0,:,:900,:1600].clamp(0,1)**(1/2.2)*255+.5).permute(1,2,0).byte().cpu().numpy(),p); E.drop(c)
            print(l,len(R),time.strftime('%T'),'최대 메모리',torch.cuda.max_memory_allocated()//2**20,flush=True)
finally:
    if lock: lock.close()
