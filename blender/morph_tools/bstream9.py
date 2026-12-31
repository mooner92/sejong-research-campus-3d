"""blur.py 와 같은 계산을 렌더 뒤를 따라가며 뒤쪽 장부터 한다. 앞쪽 스무 장은 첫 장이 정지 화면과 같은 밝기로 이어지게 넓은 범위의 밝기를 맞춘다"""
import sys,os,glob,time,shutil; sys.path[:0]=['/srv/campus/blender','/tmp/campus/mo/fin']
import between as BT, numpy as np, torch
from PIL import Image,ImageFilter
from concurrent.futures import ThreadPoolExecutor
torch.cuda.set_per_process_memory_fraction(4/23.46); torch.backends.cudnn.benchmark=False
torch.backends.cudnn.benchmark=False
D='/srv/render/morph/kei23/seq'; O=sys.argv[1]; sh=float(sys.argv[2]); looks=('dawn','day','dusk','night'); N=67; M=int(os.environ.get("M",5)); os.makedirs(O,exist_ok=True); m=BT.net('cuda'); SM='/srv/campus/site/media/'; S=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(max((x-a)/(b-a),0),1))
rd=lambda f:np.asarray(Image.open(f).convert('RGB').resize((1600,900),Image.LANCZOS),'f4')/255
def low(a,s=110):
    t=torch.from_numpy(a.copy()).permute(2,0,1)[:,None].float(); t=torch.nn.functional.interpolate(t,(225,400),mode='area'); g=s/4; n=int(3*g); k=torch.exp(-torch.arange(-n,n+1).float()**2/2/g/g); k/=k.sum()
    t=torch.nn.functional.conv2d(torch.nn.functional.pad(t,(n,n,n,n),'replicate'),k.view(1,1,1,-1)); t=torch.nn.functional.conv2d(t,k.view(1,1,-1,1)); return torch.nn.functional.interpolate(t,(900,1600),mode='bicubic',align_corners=False)[:,0].permute(1,2,0).numpy()
from glint import glint
ok=lambda j,l:os.path.exists(f'{D}/{j:04d}_{l}.jpg') and os.path.getsize(f'{D}/{j:04d}_{l}.jpg')>0
gain={}; C={}
def src(j,l):
    while not ok(j,l): time.sleep(1)
    f=f'{D}/{j:04d}_{l}.jpg'; w=1-S(0,.30,j/N)
    if w<=.002: return glint(np.asarray(Image.open(f).convert('RGB'),'f4')/255,j)
    if l not in gain: a=rd(f'{D}/0000_{l}.jpg')**2.2; A=rd(f'{SM}{l}/KEI_2.jpg')**2.2; gain[l]=np.clip((low(A)+.004)/(low(a)+.004),.75,1.3)
    return np.clip(rd(f)**2.2*(1+(gain[l]-1)*w),0,1)**(1/2.2)
def fr(i,l):
    if (i,l) not in C:
        [C.pop(q) for q in list(C) if q[0]>i+1 or(q[1]!=l)]; a=torch.from_numpy(np.ascontiguousarray(src(i,l))).permute(2,0,1)[None].float().cuda(); h,w=a.shape[2:]; C[i,l]=(torch.nn.functional.pad(a,(0,-w%64,0,-h%64),'replicate'),h,w)
    return C[i,l]
sv=lambda im,p:(Image.fromarray(im).save(p+'.tmp','JPEG',quality=94,subsampling=0),os.rename(p+'.tmp',p))
R=range(2*N,-1,-1) if len(sys.argv)<4 else eval(sys.argv[3])
with ThreadPoolExecutor(4) as ex, torch.inference_mode():
    for k in R:
        for l in looks:
            p=f'{O}/{k:04d}_{l}.jpg'
            if k==2*N:
                while not ok(N,l): time.sleep(1)
                shutil.copyfile(f'{D}/{N:04d}_{l}.jpg',p); continue
            if k==0: a,h,w=fr(0,l); ex.submit(sv,(a[0,:,:h,:w]*255+.5).permute(1,2,0).byte().cpu().numpy(),p); continue
            c=k/2; g=min(1.,k/4,(2*N-k)/4)*sh; acc=0
            for q in range(M):
                t=min(max(c+(q/(M-1)-.5)*g,0),N); i=min(int(t),N-1); f=t-i
                if f<.02: a,h,w=fr(i,l); r=a
                elif f>.98: a,h,w=fr(i+1,l); r=a
                else:
                    (a,h,w),(b,_,_)=fr(i,l),fr(i+1,l)
                    r=m(torch.cat([a,b],1),f,[16,8,4,2,1])
                    r=r.float()
                acc=acc+r.clamp(0,1)[...,:h,:w]**2.2/M
            ex.submit(sv,(acc**(1/2.2)*255+.5)[0].permute(1,2,0).byte().cpu().numpy(),p)
        if k%10==0: print(k,time.strftime('%T'),flush=True)
print('끝',flush=True)
