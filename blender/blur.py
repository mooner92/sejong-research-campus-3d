"""전환 영상 마무리: 24 fps 로 렌더한 장 사이를 RIFE 로 채워 48 fps 로 만들고, 셔터가 열린 동안의 움직임을 겹쳐 실제 카메라 같은 번짐을 넣는다
  python blur.py <장 폴더> <나올 폴더> [셔터=0.5(원래 장 간격의 배수)] [시간대,..]      처음과 끝 장은 정지 화면 그대로 둔다"""
import sys,os,glob,shutil
import between as BT, numpy as np, torch
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
def main(d,o,sh=.5,looks=('dawn','day','dusk','night'),M=5):
    os.makedirs(o,exist_ok=True); dev='cuda' if torch.cuda.is_available() else 'cpu'; m=BT.net(dev)
    with ThreadPoolExecutor(6) as ex, torch.inference_mode():
        for l in looks:
            F=sorted(glob.glob(f'{d}/[0-9]*_{l}.jpg')); N=len(F)-1; C={}
            def fr(i):
                if i not in C:
                    [C.pop(q) for q in list(C) if q<i-2]; a=torch.from_numpy(np.asarray(Image.open(F[i]).convert('RGB')).copy()).to(dev).permute(2,0,1)[None].float()/255; h,w=a.shape[2:]; C[i]=(torch.nn.functional.pad(a,(0,-w%64,0,-h%64),'replicate'),h,w)
                return C[i]
            for k in range(2*N+1):
                if k in(0,2*N): shutil.copyfile(F[k//2],f'{o}/{k:04d}_{l}.jpg'); continue
                c=k/2; g=min(1.,k/4,(2*N-k)/4)*sh; acc=0
                for q in range(M):
                    t=min(max(c+(q/(M-1)-.5)*g,0),N); i=min(int(t),N-1); f=t-i; (a,h,w),(b,_,_)=fr(i),fr(i+1); r=a if f<.02 else b if f>.98 else m(torch.cat([a,b],1),f,[16,8,4,2,1]); acc=acc+r.clamp(0,1)[...,:h,:w]**2.2/M
                im=(acc**(1/2.2)*255+.5)[0].permute(1,2,0).byte().cpu().numpy(); ex.submit(lambda im,p:Image.fromarray(im).save(p,quality=94,subsampling=0),im,f'{o}/{k:04d}_{l}.jpg')
            print(l,2*N+1,'장',flush=True)
if __name__=='__main__': main(sys.argv[1],sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else .5,sys.argv[4].split(',') if len(sys.argv)>4 else ('dawn','day','dusk','night'))
