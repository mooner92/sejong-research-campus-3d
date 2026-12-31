"""한 장 걸러 렌더한 동작 프레임의 사이를 채운다(RIFE v4.26, MIT). 앞뒤 두 장의 움직임을 재서 가운데 장면을 만든다
  python between.py <프레임 폴더> <전체 장수> [box: x0,y0,x1,y1]     이미 있는 장은 건드리지 않는다. 마지막 장은 첫 장과 이어진다"""
import sys,os,glob,hashlib,json
V='/srv/render/vfi'; sys.path[:0]=[V+'/py',V+'/py2']
import numpy as np, torch
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
def net(dev):
    f=V+'/rife426h.pkl'; assert hashlib.sha256(open(f,'rb').read()).hexdigest()=='4cc518e172156ad6207b9c7a43364f518832d83a4325d484240493a9e2980537'
    import importlib.util,types
    for n in('ccvfi','ccvfi.arch','ccvfi.arch.arch_utils'): m=types.ModuleType(n); m.__path__=[V+'/py2/'+n.replace('.','/')]; sys.modules[n]=m      # 꾸러미 전체를 불러오지 않고 신경망 정의만 쓴다
    class Reg:
        def register(s,*a,**k): return lambda c:c
    sys.modules['ccvfi.arch'].ARCH_REGISTRY=Reg(); T=types.ModuleType('ccvfi.type'); T.ArchType=type('A',(),{'__getattr__':lambda s,k:k})(); sys.modules['ccvfi.type']=T
    from importlib import import_module; f_=[q for q in os.listdir(V+'/py2/ccvfi/arch') if 'ifnet' in q.lower() or 'rife' in q.lower()][0][:-3]; IF=import_module('ccvfi.arch.'+f_).IFNet
    s=torch.load(f,map_location='cpu',weights_only=True); m=IF(); m.load_state_dict({k.replace('module.',''):v for k,v in s.items() if 'module.' in k},strict=False); return m.eval().to(dev)
def main(d,N,box=None):
    import fcntl,time; LANE=None          # act.py 의 lane() 과 같은 차례를 쓴다
    while not LANE:
        for k in range(int(os.environ.get('LANES','1'))):
            f=open('/dev/shm/kei_lane'+os.environ.get('CUDA_VISIBLE_DEVICES','1')+(f'_{k}' if k else ''),'w')
            try: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB); LANE=f; break
            except OSError: f.close()
        else: time.sleep(.5)
    dev='cuda' if torch.cuda.is_available() else 'cpu'; m=net(dev); L=('dawn','day','dusk','night'); rd=lambda j,l:np.asarray(Image.open(f'{d}/{j%N:04d}_{l}.jpg').convert('RGB')); K=[j for j in range(N) if os.path.exists(f'{d}/{j:04d}_night.jpg')]; todo=[(j,a,b) for a,b in zip(K,K[1:]+[K[0]+N]) for j in range(a+1,b)]; assert max([b-a for _,a,b in todo] or [0])<=4,'빈 구간이 너무 길다'
    with ThreadPoolExecutor(6) as ex:
        for j,ka,kb in todo:
            for l in L:
                a,b=ex.map(lambda q:rd(q,l),(ka,kb)); h,w,_=a.shape; x0,y0,x1,y1=[int(v) for v in((box[0]*w,box[1]*h,box[2]*w,box[3]*h) if box else(0,0,w,h))]; H,W=((y1-y0+63)//64)*64,((x1-x0+63)//64)*64; y0=max(0,min(y0,h-H)); x0=max(0,min(x0,w-W)); py,px=max(0,H-h),max(0,W-w)
                t=lambda q:torch.from_numpy(np.pad(q[y0:y0+H,x0:x0+W],((0,py),(0,px),(0,0)),'edge').copy()).to(dev).permute(2,0,1)[None].float()/255
                with torch.inference_mode(): r=m(torch.cat([t(a),t(b)],1),(j-ka)/(kb-ka),[16,8,4,2,1])
                r=(r[0].permute(1,2,0).clamp(0,1)*255+.5).byte().cpu().numpy(); o=a.copy(); o[y0:y0+H,x0:x0+W]=r[:min(H,h-y0),:min(W,w-x0)]; ex.submit(lambda im,f:(Image.fromarray(im).save(f+'.part','JPEG',quality=93,subsampling=0),os.replace(f+'.part',f)),o,f'{d}/{j:04d}_{l}.jpg')
    print('사이 장면',len(todo),dev,flush=True)
if __name__=='__main__':
    d,N=sys.argv[1],int(sys.argv[2]); n=os.path.basename(d.rstrip('/')).replace('_loop','_'); f=f'/srv/campus/data/acts/{n}.json'; main(d,N,[float(v) for v in sys.argv[3].split(',')] if len(sys.argv)>3 else json.load(open(f))['box'] if os.path.exists(f) else None)
