"""blur.py 와 같은 방법(RIFE 로 셔터가 열린 동안의 움직임을 겹침). 이미 48 fps 자리에 렌더한 장을 받아, 렌더하지 않은 장이 있으면 앞뒤 장에서 메운다
  k12_blur.py <장 폴더> <나올 폴더> <셔터(1/48초의 배수)> <시간대,..> [처음 끝]"""
import sys,os,glob,shutil; sys.path.insert(0,'/srv/campus/blender')
import between as BT, numpy as np, torch
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
d,o,sh,looks=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4].split(','); M=int(os.environ.get('M',7)); torch.set_num_threads(3)
os.makedirs(o,exist_ok=True); dev='cuda'; m=BT.net(dev); m=m.half() if os.environ.get('HALF') else m; dt=torch.float16 if os.environ.get('HALF') else torch.float32
with ThreadPoolExecutor(3) as ex, torch.inference_mode():
    for l in looks:
        F={int(os.path.basename(f)[:4]):f for f in glob.glob(f'{d}/[0-9]*_{l}.jpg') if '.part' not in f}; K=sorted(F); N=K[-1]; C={}; r=range(int(sys.argv[5]),int(sys.argv[6])+1) if len(sys.argv)>5 else range(N+1)
        def fr(i):
            if i not in C:
                [C.pop(q) for q in list(C) if q<i-4]; a=torch.from_numpy(np.asarray(Image.open(F[i]).convert('RGB')).copy()).to(dev).permute(2,0,1)[None].to(dt)/255; h,w=a.shape[2:]; C[i]=(torch.nn.functional.pad(a.float(),(0,-w%64,0,-h%64),'replicate').to(dt),h,w)
            return C[i]
        for k in r:
            p=f'{o}/{k:04d}_{l}.jpg'
            if k in(0,N): shutil.copyfile(F[k],p); continue
            g=min(1.,k/3,(N-k)/3)*sh; acc=0
            for q in range(M):
                t=min(max(k+(q/(M-1)-.5)*g,0),N); a_=max(v for v in K if v<=t); b_=min((v for v in K if v>t),default=a_); f=(t-a_)/(b_-a_) if b_>a_ else 0; (a,h,w),(b,_,_)=fr(a_),fr(b_); x=a if f<.02 else b if f>.98 else m(torch.cat([a,b],1),f,[16,8,4,2,1]); acc=acc+x.float().clamp(0,1)[...,:h,:w]**2.2/M
            im=(acc**(1/2.2)*255+.5)[0].permute(1,2,0).byte().cpu().numpy(); ex.submit(lambda im,p:Image.fromarray(im).save(p,quality=94,subsampling=0),im,p)
        print(l,len(r),'장, 렌더한 장',len(K),'최대 메모리',torch.cuda.max_memory_allocated()//2**20,flush=True)
