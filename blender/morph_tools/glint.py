"""21~28장: 물속 선별 문의 안쪽 등이 검은 반사 자리로만 새어 흰 점처럼 뜬다. 문이 수면에 가까워질수록 밝아지게 눌러 준다"""
import numpy as np
from PIL import Image
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(max((x-a)/(b-a),0),1))
X0,Y0,X1=605,555,665
def glint(x,j):
    """x: 1600x900x3, 0~1"""
    if not 20<=j<=28: return x
    Y1=590 if j<=22 else 650; keep=.55*S(24,29.5,j); b=x[Y0:Y1,X0:X1].copy(); lo=b.min(-1)                       # 물은 붉은 성분이 거의 없다: 가장 작은 성분이 밝으면 흰 등이다
    m=np.clip((lo-.20)/.20,0,1)*np.clip((lo/np.maximum(b.max(-1),1e-3)-.58)/.15,0,1); P=np.pad(m,3,'edge'); m=np.max([P[3+dy:3+dy+m.shape[0],3+dx:3+dx+m.shape[1]] for dy in range(-3,4) for dx in range(-3,4) if dx*dx+dy*dy<=10],0)
    P=np.pad(m,1,'edge'); m=sum(P[1+dy:1+dy+m.shape[0],1+dx:1+dx+m.shape[1]] for dy in(-1,0,1) for dx in(-1,0,1))/9
    yy,xx=np.mgrid[0:b.shape[0],0:b.shape[1]]; e=np.minimum.reduce([yy,b.shape[0]-1-yy,xx,b.shape[1]-1-xx])/6.; m=m*np.clip(e,0,1)
    out=b.copy(); w=1-m; # 가려진 자리는 같은 세로줄 위아래의 성한 물빛으로 메운다
    for c in range(b.shape[1]):
        g=w[:,c]>.98
        if g.all() or g.sum()<4: continue
        r=np.arange(b.shape[0]); k=np.convolve
        for q in range(3): v=np.interp(r,r[g],b[g,c,q]); out[:,c,q]=v
    x=x.copy(); x[Y0:Y1,X0:X1]=b*(1-m[...,None]*(1-keep))+out*(m*(1-keep))[...,None]; return x
if __name__=='__main__':
    D='/srv/render/morph/kei23/seq/'; R=[]
    for l in('day','night'):
        A=[np.asarray(Image.open(D+f'{j:04d}_{l}.jpg'),'f4')/255 for j in range(20,30)]
        for f in(lambda a,j:a,glint): R.append(np.concatenate([f(a,j)[530:670,570:710] for j,a in zip(range(20,30),A)],1))
    im=Image.fromarray((np.concatenate(R)*255).astype('u1')); im.resize((im.width*3//2,im.height*3//2),Image.LANCZOS).save('gl.png')
