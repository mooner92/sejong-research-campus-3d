"""영상을 정지 화면만큼 또렷하게: 움직이지 않는 자리는 2560 정지 화면의 고운 결을 쓰고, 움직이는 물건만 영상에서 가져와 1920x1080 H.264 로 바로 쓴다
  python crisp.py loop KEI_loop2,KLI_loop1 [day,night]     동작 영상 → site/media/<시간대>/<이름>.mp4
  python crisp.py leg KEI_leg2[,..]                         전환 영상(앞뒤 짧은 구간만 정지 화면의 결을 섞는다). <이름>_rev 가 있으면 거꾸로 갈 때 그것을 쓴다
  python crisp.py test KEI_loop2 day 60 out.png             한 장만 보기
끝까지 풀어 보고 멀쩡한 파일만 내놓는다. GPU 메모리는 1 GB 안쪽"""
import sys,os,glob,subprocess,fcntl,time,json
V='/srv/render/vfi'; sys.path[:0]=[V+'/py',V+'/py2']
import numpy as np, torch, torch.nn.functional as F
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
A='/srv/render/acts/'; G='/srv/render/morph/out/'; M='/srv/campus/site/media/'; W,H=1920,1080; LK=('day','night','dusk','dawn')
def pick():
    if os.environ.get('DEV'): return os.environ['DEV']
    fr=[int(v) for v in subprocess.run(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],capture_output=True,text=True).stdout.split()]; g=max(range(len(fr)),key=fr.__getitem__); return f'cuda:{g}' if fr[g]>1500 else 'cpu'
dev=pick(); NV=os.environ.get('NV',dev[-1] if dev.startswith('cuda') else '1'); torch.set_num_threads(int(os.environ.get('THREADS','10')))
rd=lambda f:np.asarray(Image.open(f).convert('RGB'))
def T(a):
    x=torch.from_numpy(a.copy()).to(dev).permute(2,0,1)[None].float()/255; return x if x.shape[2:]==(H,W) else F.interpolate(x,(H,W),mode='bicubic',antialias=True,align_corners=False).clamp(0,1)
def gk(s): r=int(3*s+.5); x=torch.arange(-r,r+1,device=dev).float(); k=torch.exp(-x*x/2/s/s); return k/k.sum(),r
def low(x,s=2.2):
    k,r=gk(s); c=x.shape[1]; x=F.pad(x,(r,r,r,r),'replicate'); x=F.conv2d(x,k.view(1,1,1,-1).repeat(c,1,1,1),groups=c); return F.conv2d(x,k.view(1,1,-1,1).repeat(c,1,1,1),groups=c)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(((x-a)/(b-a)).clamp(0,1))
class Ref:
    """정지 화면 S 와, 그것과 같은 순간의 영상 장 U0"""
    def __init__(s,still,u0): S=T(rd(still)); U=T(rd(u0)); s.lo=low(S); s.hf=S-s.lo; s.ul=low(U); s.uh=U-s.ul; d=F.interpolate(S-U,(H//8,W//8),mode='area').clamp(-.06,.06); s.bias=F.interpolate(low(d,7.),(H,W),mode='bilinear',align_corners=False)      # 같은 순간인데 영상이 통째로 어둡거나 밝으면 정지 화면에 맞춘다
def mix(u,r,k=1.,boost=.45):
    """k: 정지 화면의 결을 쓰는 정도(0..1)"""
    U=T(u) if isinstance(u,np.ndarray) else u; l=low(U); h=U-l; sharp=h*(1+boost)
    if r is None or k<=0: return (l+sharp).clamp(0,1)
    d=low((h-r.uh).abs().mean(1,keepdim=True),2.); g=low((l-r.ul).abs().mean(1,keepdim=True),2.); e=low(r.uh.abs().mean(1,keepdim=True),3.)      # 결이 달라진 정도, 밝기가 달라진 정도, 원래 결의 세기
    m=torch.maximum(ss(.010,.024,d-.35*e),ss(.05,.14,g)); m=F.max_pool2d(m,13,1,6); m=low(m,3.).clamp(0,1); m=1-(1-m)*k
    q=(l.mean(1,keepdim=True)/r.lo.mean(1,keepdim=True).clamp_min(.02)).clamp(.4,1.6); return (l+r.hf*q*(1-m)+sharp*m+r.bias*k).clamp(0,1)
DN='/srv/render/crisp_done/'; os.makedirs(DN,exist_ok=True)
def fresh(o,src):
    """원본 장면보다 나중에 이미 변환했으면 True (다시 하려면 FORCE=1)"""
    m=DN+o.split('/')[-2]+'_'+os.path.basename(o); return not os.environ.get('FORCE') and os.path.exists(m) and os.path.exists(o) and os.path.getmtime(m)>max(map(os.path.getmtime,src))
def safe(f,n,l):
    """그래픽 메모리가 모자라 실패하면 기다렸다가 다시, 세 번째에는 CPU 로. 하나가 실패해도 나머지는 계속한다"""
    global dev,NV
    dev=pick(); NV=dev[-1] if dev.startswith('cuda') else ''      # 영상마다 그때 빈 그래픽카드를 고른다
    for w in range(12):
        if dev!='cpu' or os.environ.get('DEV'): break
        time.sleep(15); dev=pick(); NV=dev[-1] if dev.startswith('cuda') else ''      # CPU 로는 열 배 넘게 걸린다. 3분까지는 자리를 기다린다
    for k in range(12 if os.environ.get('NOCPU') else 3):
        try: return f(n,[l])
        except Exception as e:
            print(time.strftime('%H:%M'),n,l,'다시',k+1,type(e).__name__,str(e)[:90].replace('\n',' '),flush=True); torch.cuda.empty_cache()
            if k==1 and not os.environ.get('NOCPU'): dev,NV='cpu',''
            else:
                time.sleep(25); dev=pick(); NV=dev[-1] if dev.startswith('cuda') else ''
    print(time.strftime('%H:%M'),n,l,'실패',flush=True)
def write(o,gen,fps,crf):
    os.makedirs(os.path.dirname(o),exist_ok=True); lk=open('/dev/shm/kei_enc_'+os.path.basename(o)+'_'+o.split('/')[-2]+'.lock','w'); fcntl.flock(lk,fcntl.LOCK_EX); p=o+'.part.mp4'
    x=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-vf','format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',*(['-c:v','h264_nvenc','-gpu',NV,'-preset','p6','-tune','hq','-profile:v','high','-rc','vbr','-cq',str(crf+1),'-b:v','0','-spatial-aq','1','-g',str(fps),'-bf','2'] if NV else ['-c:v','libx264','-preset','medium','-crf',str(crf),'-g',str(fps),'-bf','2','-threads','6']),'-movflags','+faststart',p],stdin=subprocess.PIPE); n=0
    for f in gen: x.stdin.write((f[0].permute(1,2,0)*255+.5).byte().cpu().numpy().tobytes()); n+=1
    x.stdin.close(); assert x.wait()==0; r=subprocess.run(['ffmpeg','-v','error','-threads','2','-i',p,'-f','null','-'],capture_output=True,text=True)
    if r.stderr.strip(): os.remove(p); raise RuntimeError('깨진 영상 '+o)
    os.replace(p,o); open(DN+o.split('/')[-2]+'_'+os.path.basename(o),'w').close(); return n
def stream(L):
    with ThreadPoolExecutor(4) as ex:
        Q=[ex.submit(rd,f) for f in L[:8]]; i=8
        while Q:
            yield Q.pop(0).result()
            if i<len(L): Q.append(ex.submit(rd,L[i])); i+=1
def still(k,i,l): f=f'{A}{k}_{i}/still_{l}.jpg'; return f if os.path.exists(f) else f'{M}{l}/{k}_{i}.jpg'
L48=bool(os.environ.get('L48'))      # 방 안의 움직임을 초당 48장으로: 두 장 사이를 RIFE 로 채운다(마지막 장은 첫 장으로 이어진다)
def dbl(G):
    import between as BT; m=BT.net(dev); a=None; h_=(H+63)//64*64
    t=lambda u:F.pad(T(u),(0,0,0,h_-H),'replicate')
    for u in G:
        b=t(u)
        if a is not None: yield a[...,:H,:]; yield m(torch.cat([a,b],1),.5,[16,8,4,2,1])[...,:H,:].clamp(0,1)
        a=b
def loop(n,looks=LK):
    k,i=n.split('_loop'); N=round(json.load(open(f'/srv/campus/data/acts/{k}_{i}.json'))['T']*24)
    for l in looks:
        t=time.time(); L=[f'{A}{n}/{j:04d}_{l}.jpg' for j in range(N)]; 
        if not all(map(os.path.exists,L)): print(time.strftime('%H:%M'),n,l,'원본 장면이 없어 건너뜀',flush=True); continue
        if fresh(f'{M}{l}/{n}.mp4',(L[0],L[-1])): continue
        r=Ref(still(k,i,l),L[0])
        with torch.inference_mode(): c=write(f'{M}{l}/{n}.mp4',(mix(u,r) for u in dbl(stream(L+L[:1]))) if L48 else (mix(u,r) for u in stream(L)),48 if L48 else 24,18 if L48 else 17)
        print(time.strftime('%H:%M'),n,l,c,'장',round(time.time()-t),'초',dev,flush=True)
LAST={'KEI':4,'LOBBY':1}; ENTRY={'NYPI':'0s'}      # 마지막 방 번호(기본 2), 들어설 때의 정지 화면이 따로 있는 기관(ride.py 의 AT)
def leg(n,looks=LK):
    if n.startswith('ride_'): _,k,k2=n.split('_'); i,z=LAST.get(k,2),ENTRY.get(k2,0)                            # ride_KEI_STEPI: 위층 기관의 마지막 방 → 아래층 기관의 첫 방(ride.py)
    else: k,i=(n.split('_leg') if '_leg' in n else n.split('_go')); k2=k; i,z=(int(i),int(i)+1) if '_leg' in n else (int(i[0]),int(i[1]))      # KOTI_go02: 첫 방에서 셋째 방으로 건너뛰기(chain.py)
    for l in looks:
        for rev in(0,1):
            t=time.time(); own=(sorted(glob.glob(f'{G}{n}_rev/[0-9]*_{l}.jpg')) or sorted(glob.glob(f'{G}{n}_r/[0-9]*_{l}.jpg'))) if rev else []; L=own or sorted(glob.glob(f'{G}{n}/[0-9]*_{l}.jpg'))[::-1 if rev else 1]; a,b=(z,i) if rev else (i,z); N=len(L)
            if fresh(f'{M}{l}/{n}'+('_r' if rev else '')+'.mp4',(L[0],L[-1])): continue
            s=lambda j:max(0.,1-j/14); ra,rb=Ref(still(k2 if rev else k,a,l),L[0]),Ref(still(k if rev else k2,b,l),L[-1])
            sm=lambda t:(lambda t:t*t*(3-2*t))(min(1.,max(0.,t)))
            def gen():      # 처음 7장과 마지막 11장은 정지 화면에 천천히 녹인다: 빛이나 재질이 조금 달라도 넘어가는 순간이 보이지 않는다
                for j,u in enumerate(stream(L)):
                    x,y=s(j),s(N-1-j); o=mix(u,ra if x>0 else rb if y>0 else None,x if x>0 else y); w,r=(sm(1-j/7),ra) if j<7 else (sm(1-(N-1-j)/11),rb) if N-1-j<11 else (0,None); yield o*(1-w)+(r.lo+r.hf)*w if w else o
            with torch.inference_mode(): c=write(f'{M}{l}/{n}'+('_r' if rev else '')+'.mp4',gen(),48,17)
            print(time.strftime('%H:%M'),n,l,'거꾸로' if rev else '앞으로',c,'장',round(time.time()-t),'초',dev,flush=True)
if __name__=='__main__':
    m=sys.argv[1]
    if m=='test':
        n,l,j,o=sys.argv[2:6]; k,i=n.split('_loop')
        with torch.inference_mode(): r=Ref(still(k,i,l),f'{A}{n}/0000_{l}.jpg'); u=rd(f'{A}{n}/{int(j):04d}_{l}.jpg'); x=mix(u,r); Z=Image.new('RGB',(W*2,H)); Z.paste(Image.fromarray(u),(0,0)); Z.paste(Image.fromarray((x[0].permute(1,2,0)*255+.5).byte().cpu().numpy()),(W,0)); Z.save(o)
    else:
        for l in (sys.argv[3].split(',') if len(sys.argv)>3 else LK):
            for n in sys.argv[2].split(','): safe(loop if m=='loop' else leg,n,l)
