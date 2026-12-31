"""한국법제연구원(KLRI) 내부에 쓰는 그림: 흰 석재, 먹빛 석재, 부어 만든 옥색 유리의 결. 모두 수식으로 직접 만든 것. python tex_klri.py"""
import numpy as np
from PIL import Image
OUT='/srv/campus/data/tex/'
N=2048
def field(seed,beta=2.,lo=1.,hi=400.,ax=1.,ay=1.):
    """가장자리가 이어지는 구름 무늬(평균 0, 표준편차 1). beta 가 크면 부드럽다"""
    r=np.random.RandomState(seed); fx=np.fft.fftfreq(N)*N*ax; fy=np.fft.fftfreq(N)[:,None]*N*ay; k=np.hypot(fx,fy); k[0,0]=1; a=k**(-beta/2-.5)*np.exp(-(k/hi)**2)*(k>=lo); f=np.fft.ifft2(np.fft.fft2(r.randn(N,N))*a).real; return (f-f.mean())/f.std()
def warp(a,dx,dy):
    """a 를 (dx,dy) 화소만큼 밀어 읽는다(되풀이 경계)"""
    y,x=np.mgrid[0:N,0:N]; u=(x+dx)%N; v=(y+dy)%N; i,j=np.floor(u).astype(int),np.floor(v).astype(int); s,t=u-i,v-j; i1,j1=(i+1)%N,(j+1)%N; i%=N; j%=N
    return a[j,i]*(1-s)*(1-t)+a[j,i1]*s*(1-t)+a[j1,i]*(1-s)*t+a[j1,i1]*s*t
def veins(seed,w,kx,ky,amp=1.5,push=70,rough=1.9):
    """한 방향으로 흐르며 갈라지는 가는 돌결: 비스듬한 물결의 0 등고선을 구름 무늬로 흔든다. 굵기와 짙기가 자리마다 다르다"""
    y,x=np.mgrid[0:N,0:N]/N; ph=2*np.pi*(kx*x+ky*y)+amp*field(seed,rough+.9,1,40)+.22*field(seed+4,rough,6,260); f=np.sin(ph); f=warp(f,push*field(seed+1,2.8,2,30),push*field(seed+2,2.8,2,30))
    gy,gx=np.gradient(f); d=np.abs(f)/(np.hypot(gx,gy)+2e-3); t=np.clip(.5+.55*field(seed+3,3.,1,18),0,1); return np.exp(-(d/(w*(.35+1.3*t)))**2)*t**1.4
def save(a,name,q=92): Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8')).save(OUT+name+'.jpg',quality=q)
def lay(base,layers):
    c=np.ones((N,N,3))*np.array(base)
    for m,col,k in layers: m=np.clip(m*k,0,1)[...,None]; c=c*(1-m)+np.array(col)*m
    return c
sg=lambda x:1/(1+np.exp(-x))
def white():
    cl=field(1,3.0,1,30); c2=field(2,2.2,3,120); fine=field(3,.6,60,900); v=veins(10,2.4,1,2); v2=veins(20,1.1,2,3,2.4,40); soft=veins(10,30.,1,2)
    c=lay((.905,.900,.885),[(sg(cl*1.6-1.1),(.80,.805,.80),.55),(soft,(.74,.75,.75),.26),(v,(.60,.62,.62),.34),(v2,(.70,.695,.68),.26)])+.010*c2[...,None]+.010*fine[...,None]
    save(c,'klri_wht_c'); save(.44+.05*c2+.05*fine-.08*v,'klri_wht_r'); save(.5+.10*fine+.04*c2-.18*v,'klri_wht_h',88)
def ink():
    cl=field(31,3.2,1,9); c2=field(32,1.8,4,200); fine=field(33,.4,90,1000); v=veins(40,1.7,1,1); v2=veins(50,.9,2,-1,2.2,60); soft=veins(40,22.,1,1)
    c=lay((.105,.115,.130),[(sg(cl*1.3-.6),(.135,.147,.163),.5),(sg(-cl*1.4-1.8),(.088,.097,.110),.5),(soft,(.24,.265,.285),.22),(v,(.50,.54,.55),.30),(v2,(.34,.37,.39),.22)])+.004*c2[...,None]+.012*fine[...,None]
    save(c,'klri_ink_c'); save(.36+.03*c2+.05*fine+.05*sg(cl),'klri_ink_r'); save(.5+.10*fine+.02*c2-.10*v,'klri_ink_h',88)
def jade():
    """부어 만든 유리: 두께 차이로 생기는 느린 얼룩과 길게 늘어난 결, 드문 기포"""
    a=field(61,3.4,1,14); b=warp(field(62,2.6,1,60,.35,1.6),50*field(63,3,1,12),50*field(64,3,1,12)); r=np.random.RandomState(5); g=np.zeros((N,N)); y,x=np.mgrid[-14:15,-14:15]
    for _ in range(520):
        s=r.uniform(1.4,5.2)*(1 if r.random()<.85 else 1.8); k=np.clip(1-np.abs(np.hypot(x,y)-s)/1.3,0,1)*r.uniform(.3,1); i,j=r.randint(14,N-15,2); g[i-14:i+15,j-14:j+15]+=k
    save(np.clip(.52+.10*a+.09*b+.30*g,0,1),'klri_jade')
if __name__=='__main__': white(); ink(); jade()
