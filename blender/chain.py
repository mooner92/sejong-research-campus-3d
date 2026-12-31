"""떨어진 방으로 갈 때: 사이의 전환들을 하나로 이어 '출발은 천천히, 가운데는 휙, 도착은 제 속도로' 지나가는 영상
  python chain.py <out.mp4> <시간대> <너비> <폴더>[,<폴더>..]      폴더마다 0000_day.jpg.. 가 앞으로 가는 순서로 들어 있다. 폴더 뒤에 :r 을 붙이면 거꾸로 읽는다
가운데 방에서 멈칫하지 않도록, 화면이 거의 안 변하는 장(전환의 처음과 끝)은 빨리 지나간다. 빨라진 만큼 사이 장을 섞어 움직임 번짐을 만든다"""
import sys,os,glob,subprocess
import numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
FPS=48
def length(n): return 1.5+.45*n                                   # 전환 n 개를 잇는 길이(초): 2개 2.4, 3개 2.85, 4개 3.3
def plan(E,n):
    """E: 전환마다 장과 장 사이의 변화량. 결과: 나갈 장마다 (읽을 곳의 처음, 끝) — 전환 번호+0..1 로 센 연속된 자리"""
    D=length(n); N=round(D*FPS); t=(np.arange(N+1))/FPS; r,f=.55,1.45; s=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1))
    v=(.16+.84*s(t/r))*np.minimum(1,.03+.97*s((D-t)/f)**.8); q=np.concatenate([[0],np.cumsum((v[1:]+v[:-1])/2)]); q=q/q[-1]*n
    W=[]
    for e in E:
        e=np.maximum(e,0); g=e/max(e.sum(),1e-9); u=np.full(len(e),1/len(e)); c=np.concatenate([[0],np.cumsum(.62*g+.38*u)]); W.append(c/c[-1])      # 변화가 큰 곳에 시간을 더 준다
    def src(a):
        i=min(int(a),n-1); return i,float(np.interp(a-i,W[i],np.arange(len(W[i]))))
    return q,src,N
def main(o,look,w,dirs):
    h=w*9//16; L=[]
    for d in dirs:
        r=d.endswith(':r'); d=d[:-2] if r else d; x=sorted(glob.glob(f'{d}/[0-9]*_{look}.jpg')); assert x,d; L.append(x[::-1] if r else x)
    small=lambda f:np.asarray(Image.open(f).convert('L').resize((160,90),Image.BILINEAR),'f4')
    with ThreadPoolExecutor(6) as ex: S=[np.stack(list(ex.map(small,x))) for x in L]
    E=[np.abs(np.diff(s,axis=0)).mean((1,2)) for s in S]; n=len(L); q,src,N=plan(E,n)
    C={}
    def get(i,j):
        if (i,j) not in C:
            if len(C)>40: C.pop(next(iter(C)))
            C[i,j]=(np.asarray(Image.open(L[i][j]).convert('RGB').resize((w,h),Image.LANCZOS),'f4')/255)**2.2
        return C[i,j]
    def at(a):
        i,x=src(a); j=int(x); k=min(j+1,len(L[i])-1); f=x-j; return get(i,j) if f<.04 else get(i,k) if f>.96 else get(i,j)*(1-f)+get(i,k)*f
    jpg=o.endswith('.jpg'); p=None if jpg else subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(FPS),'-i','-','-vf','format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-threads','4','-movflags','+faststart',o],stdin=subprocess.PIPE); sp=[]
    for k in range(N+1):
        a=q[k]; b=a+(q[min(k+1,N)]-a)*.62; i,x=src(a); i2,x2=src(b); m=max(1,min(9,int(np.ceil((x2-x) if i==i2 else 3))*1)); im=at(a) if m==1 else sum(at(a+(b-a)*z/(m-1)) for z in range(m))/m; sp.append(round((x2-x)/.62 if i==i2 else -1,1))
        x_=(np.clip(im,0,1)**(1/2.2)*255+.5).astype('u1'); Image.fromarray(x_).save(o%k,quality=95,subsampling=0) if jpg else p.stdin.write(x_.tobytes())
    if p: p.stdin.close(); assert p.wait()==0
    print(o,N+1,'장',round((N+1)/FPS,2),'초, 한 장에 지나간 원본 장수(처음·가운데·끝)',sp[2],max(sp),sp[-4])
G='/srv/render/morph/out/'
def go(n,looks,w=1920):
    """KOTI_go02 처럼 이름만 주면 사이의 전환(KOTI_leg0, KOTI_leg1)을 찾아 이어 장으로 낸다 → out/KOTI_go02, 거꾸로는 out/KOTI_go02_rev. 그다음 crisp.py leg KOTI_go02 로 페이지에 넣는다"""
    k,q=n.split('_go'); a,b=int(q[0]),int(q[1])
    for l in looks:
        for rev in(0,1):
            D=[]
            for i in(range(b-1,a-1,-1) if rev else range(a,b)):
                f=f'{G}{k}_leg{i}'; R_=[x for x in(f+'_rev',f+'_r') if rev and glob.glob(f'{x}/[0-9]*_{l}.jpg')]; D.append(R_[0] if R_ else f+':r' if rev else f)
            o=f'{G}{n}'+('_rev' if rev else ''); os.makedirs(o,exist_ok=True); main(f'{o}/%04d_{l}.jpg',l,w,D)
if __name__=='__main__':
    if sys.argv[1]=='go': [go(n,(sys.argv[3] if len(sys.argv)>3 else 'day,night,dusk,dawn').split(',')) for n in sys.argv[2].split(',')]
    else: main(sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4].split(','))
