"""순환경제 → 물관리로 되돌아가는 장을 만든다. 앞으로 갈 때의 24 fps 장을 거꾸로 읽되, 물이 있는 네모는 다시 뽑은 장(morph_rev_kei23.py)을 얹고, 구간마다 빠르기를 달리해 RIFE 로 사이를 채우며 셔터 번짐을 넣는다
  rev_kei.py <다시 뽑은 폴더> <나올 폴더> <시간대,..> [장 번호 식]      REV=0 이면 단순히 거꾸로(견주어 보기용)"""
import sys,os,time,shutil; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,os.path.dirname(H)]
import between as BT, numpy as np, torch
from PIL import Image,ImageFilter
from concurrent.futures import ThreadPoolExecutor
from glint import glint
D='/srv/render/morph/kei23/seq'; SM='/srv/campus/site/media/'; N=67; CR,O,LK=sys.argv[1],sys.argv[2],sys.argv[3].split(','); os.makedirs(O,exist_ok=True); torch.set_num_threads(3); HALF=bool(os.environ.get('HALF')); dt=torch.float16 if HALF else torch.float32
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,'f8')-a)/(b-a),0,1))
# ---- 빠르기: 앞으로 갈 때의 자리(24 fps 번호)마다. 거의 멈춘 끝부분은 빨리 지나고, 물이 밀려드는 곳은 조금 늦추고, 고리와 로봇이 잠기는 곳은 당기고, 섬이 다 올라와서는 가라앉듯 멈춘다
V=lambda f:np.interp(f,[0,1.5,5,12,20,34,46,51,57,60,63,67],[.42,.55,.85,1.0,1.12,1.25,1.15,.95,.92,1.25,2.1,2.3]); f_=np.linspace(0,N,6701); T_=np.r_[0,np.cumsum(np.diff(f_)/V((f_[1:]+f_[:-1])/2))]/24; TT=T_[-1]-T_[::-1]; FF=f_[::-1]      # 되돌아가는 때 → 자리
start=.10; warp=lambda t:np.where(t<start,t*t/(2*start),t-start/2)                  # 처음 0.1초는 멈춘 데서 붙는다
K=round((TT[-1]+start/2)*48); C_=lambda k:float(np.interp(warp(np.asarray(k*(TT[-1]+start/2)/K)),TT,FF))
BX,FE=(560,195,1565,825),56; yy,xx=np.mgrid[0:900,0:1600]; MK=(S(BX[0]+4,BX[0]+FE,xx)*S(BX[2]-4,BX[2]-FE,xx)*S(BX[1]+4,BX[1]+FE,yy)*S(BX[3]-4,BX[3]-FE,yy)).astype('f4')[...,None]
rd=lambda f:np.asarray(Image.open(f).convert('RGB').resize((1600,900),Image.LANCZOS),'f4')/255
def low(a,s=110):
    t=torch.from_numpy(a.copy()).permute(2,0,1)[:,None].float(); t=torch.nn.functional.interpolate(t,(225,400),mode='area'); g=s/4; n=int(3*g); k=torch.exp(-torch.arange(-n,n+1).float()**2/2/g/g); k/=k.sum()
    t=torch.nn.functional.conv2d(torch.nn.functional.pad(t,(n,n,n,n),'replicate'),k.view(1,1,1,-1)); t=torch.nn.functional.conv2d(t,k.view(1,1,-1,1)); return torch.nn.functional.interpolate(t,(900,1600),mode='bicubic',align_corners=False)[:,0].permute(1,2,0).numpy()
MIN_=lambda j:float(S(55,50,j)); at=lambda j,l:f'{CR}/{j:04d}_{l}.jpg'; NET=[None]
def crop(j,l):
    """다시 뽑은 물 부분. 없는 장은 앞뒤의 뽑은 장에서 메운다(나머지 화면은 제 장을 그대로 쓴다)"""
    if os.path.exists(at(j,l)): return rd(at(j,l))
    a=next(q for q in range(j,-1,-1) if os.path.exists(at(q,l))); b=next(q for q in range(j,N) if os.path.exists(at(q,l))); T=lambda q:torch.nn.functional.pad(torch.from_numpy(rd(at(q,l)).copy()).permute(2,0,1)[None].cuda(),(0,-1600%64,0,-900%64),'replicate').to(dt)
    with torch.inference_mode(): r=NET[0](torch.cat([T(a),T(b)],1),(j-a)/(b-a),[16,8,4,2,1])
    print('메움',a,j,b,l,flush=True); return r[0,:,:900,:1600].float().clamp(0,1).permute(1,2,0).cpu().numpy()
def comp(j,l):
    a=rd(f'{D}/{j:04d}_{l}.jpg'); w=MIN_(j)
    return a if w<=0 or os.environ.get('REV')=='0' else a+(crop(j,l)-a)*MK*w
gain={}
def src(j,l):
    a=glint(comp(j,l),j); w=1-float(S(0,.30,j/N))
    if w<=.002: return a
    if l not in gain: q=comp(0,l)**2.2; A=rd(f'{SM}{l}/KEI_2.jpg')**2.2; gain[l]=np.clip((low(A)+.004)/(low(q)+.004),.75,1.3)
    return np.clip(a**2.2*(1+(gain[l]-1)*w),0,1)**(1/2.2)
sv=lambda im,p:(Image.fromarray(im).save(p+'.tmp','JPEG',quality=94,subsampling=0),os.rename(p+'.tmp',p))
if __name__=='__main__':
    print('장수',K+1,'길이',round(K/48,2),'초',flush=True); m=BT.net('cuda'); m=m.half() if HALF else m; NET[0]=m; R=range(K+1) if len(sys.argv)<5 else eval(sys.argv[4])
    with ThreadPoolExecutor(4) as ex, torch.inference_mode():
        for l in LK:
            C={}
            def fr(i):
                if i not in C: [C.pop(q) for q in list(C) if q>i+6]; a=torch.from_numpy(np.ascontiguousarray(src(i,l))).permute(2,0,1)[None].float().cuda(); C[i]=torch.nn.functional.pad(a,(0,-1600%64,0,-900%64),'replicate').to(dt)
                return C[i]
            for k in R:
                p=f'{O}/{k:04d}_{l}.jpg'
                if k==0: shutil.copyfile(f'{D}/{N:04d}_{l}.jpg',p); continue
                c=C_(k); dc=abs(C_(min(k+.5,K))-C_(max(k-.5,0))); fast=50<c<60; g=min(1.,k/4,(K-k)/4)*2*dc*(.4 if fast else .5); M=(9 if fast else 5) if g>.02 else 1; acc=0
                for q in range(M):
                    t=min(max(c+(q/(M-1)-.5)*g if M>1 else c,0),N); i=min(int(t),N-1); f=t-i; r=fr(i) if f<.02 else fr(i+1) if f>.98 else m(torch.cat([fr(i),fr(i+1)],1),f,[16,8,4,2,1]); acc=acc+r.float().clamp(0,1)[...,:900,:1600]**2.2/M
                ex.submit(sv,(acc**(1/2.2)*255+.5)[0].permute(1,2,0).byte().cpu().numpy(),p)
            print(l,time.strftime('%T'),'최대 메모리',torch.cuda.max_memory_allocated()//2**20,flush=True)
