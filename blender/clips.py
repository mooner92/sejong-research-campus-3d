"""장면 정의: 멈춤 지점(STOP)과 그 사이를 잇는 클립. 화면 좌표(proj)도 여기서 뽑는다"""
from lib import *
import exterior as X, interior as I
Bp=lambda x,y,z:I.P((x,y,z),I.fb(0,0))
S=lambda s,t,z:(*st(s,t),z)
FPS=30
# ---- 실외 멈춤 지점 (카메라, 바라보는 점, 렌즈)
STOP={      # 2026-12-30 새 건물에 맞춘 구도. 카메라가 짧고 자연스럽게 이어지도록 놓았다
 'home':(S(-172,36,54),S(58,50,18),30),
 'A':(S(-72,60.5,17.5),S(30,34,17),25),
 'B':(S(-64,50,14),S(40,101,21),21),
 'C':(S(58,63,21),S(119,4,25),22),
 'D':(S(72,37,30),S(150,108,24),25),
 'city':((-213,689,350),(-22,-394,45),28),
}
import inst as Q
VIA={('B','C'):[(S(6,57,25),S(92,34,20),23)],('C','D'):[(S(63,50,26),S(152,58,22),23)],('D','city'):[(S(-30,86,120),S(120,20,10),27)]}
TOUR=[('home','A',2.6),('A','B',1.8),('B','C',3.2),('C','D',2.4),('D','city',3.4)]
ez=lambda u:u*u*u*(u*(u*6-15)+10)
sm=lambda t,a,b:ez(min(max((t-a)/(b-a),0),1))
def path(keys,u):
    """keys 를 지나는 부드러운 곡선(중심 Catmull-Rom, 거리 기반 매개변수). u 0..1"""
    V_=np.array([[*k[0],*k[1],k[2]] for k in keys],'f8'); d=[0]
    for a,b in zip(V_,V_[1:]): d.append(d[-1]+max(math.sqrt(np.linalg.norm(b[:3]-a[:3])+.35*np.linalg.norm(b[3:6]-a[3:6])),1e-6))
    T=np.array(d)/d[-1]; i=int(np.clip(np.searchsorted(T,u,'right')-1,0,len(T)-2)); h=T[i+1]-T[i]; x=(u-T[i])/h
    def tan(j):
        if j==0: return (V_[1]-V_[0])/(T[1]-T[0])
        if j==len(T)-1: return (V_[-1]-V_[-2])/(T[-1]-T[-2])
        a,b=T[j]-T[j-1],T[j+1]-T[j]; return ((V_[j]-V_[j-1])/a*b+(V_[j+1]-V_[j])/b*a)/(a+b)
    r=(2*x**3-3*x*x+1)*V_[i]+(x**3-2*x*x+x)*h*tan(i)+(-2*x**3+3*x*x)*V_[i+1]+(x**3-x*x)*h*tan(i+1); return r
CLIPS={}
for h in('home',): CLIPS[h]=dict(scene='full',inst=None,T=1,keys=[STOP[h],STOP[h]],kind=lambda u:0)
for a,b,T in TOUR: CLIPS[f'{a}_{b}']=dict(scene='full',inst=None,T=T,keys=[STOP[a],*VIA.get((a,b),[]),STOP[b]],kind=lambda u:0)
def lp(k):
    F=Q.frame(Q.INST[k]['b'],Q.INST[k]['f']); return lambda x,y,z:tuple(F@Vector((x,y,z)))
def legs(k):
    """연구실 사이 이동: 전시물을 훑고 → 문을 바라보며 통과 → 다음 방"""
    P=lp(k); m=Q.module(k); L=m.LABS; PX=Q.INST[k].get('PX',Q.BLD[Q.INST[k]['b']]['PX']); own=getattr(m,'LEG',{}); o=[]
    for i,(a,b) in enumerate(zip(L,L[1:])):
        x=PX[i]; w=own.get(i) or [((x-8.5,12.85,1.6),(x-4,7.9,1.42),20),((x-.7,13.0,1.6),(x+9,12.5,1.5),20)]
        o.append([(P(*c[0]),P(*c[1]),c[2]) for c in [a[1:],*w,b[1:]]])
    return o
def entry(k):
    """건물 앞 → 그 기관 층의 끝면 유리 → 첫 연구실. 지붕은 열지 않는다"""
    q=Q.INST[k]; B=Q.BLD[q['b']]; P=lp(k); (gx,gy),(dx,dy)=B['gate'],B['dir']; L0=Q.module(k).LABS[0]
    K=[STOP[q['b']],*[(P(*a),P(*b),l) for a,b,l in B['app']],(P(gx-dx*.6,gy-dy*.6,1.7),P(gx+dx*13,gy+dy*13,1.55),20)]
    if gx<-12: K.append((P(-7,15.2,1.65),P(5,11.2,1.55),20))
    return K+[(P(*L0[1]),P(*L0[2]),L0[3])]
for k in [q for q in Q.ready() if Q.INST[q]['b'] in 'BCD']:      # 날아 들어가는 길과 방 사이 길은 B·C·D 동만(다른 곳은 고정 카메라 화면만 쓴다. act.py, try.py 는 lp() 만 있으면 된다)
    CLIPS[f'{k}_in']=dict(scene='full',inst=k,T=4.6 if Q.INST[k]['b']!='D' else 5.2,keys=entry(k),kind=lambda u:sm(u,.5,.72),kindi=lambda u:sm(u,.12,.55))
    for i,K in enumerate(legs(k)): CLIPS[f'{k}_leg{i}']=dict(scene='in',inst=k,T=4.4,keys=K,kind=lambda u:1)
# ---- 멈춤 지점의 반복 영상: 카메라가 작은 타원을 그리며 돌고 제자리로 온다(처음 자세 = 정지 화면)
LOOPX=.7                                                     # 끝과 처음을 섞는 여분(초)
def orbit(k,A,B,H,look=.3):
    p,t,l=np.array(k[0],float),np.array(k[1],float),k[2]; f=t-p; f[2]=0; f/=np.linalg.norm(f); r=np.array([f[1],-f[0],0]); z=np.array([0,0,1.])
    def cam(sec,T): a=2*math.pi*sec/T; s,c=math.sin(a),1-math.cos(a); return np.array([*(p+r*A*s+f*B*c+z*H*s),*(t+r*A*look*s),l])
    return cam
for k in [q for q in Q.ready() if Q.INST[q]['b'] in 'BCD']:
    P=lp(k); L=Q.module(k).LABS
    for i,q in enumerate(L): CLIPS[f'{k}_loop{i}']=dict(scene='in',inst=k,T=7.,fps=24,loop=orbit((P(*q[1]),P(*q[2]),q[3]),.95,.55,.10),keys=[(P(*q[1]),P(*q[2]),q[3])]*2,kind=lambda u:1)
_LUT={}
def lut(name):
    """화면 변화량(이동/피사체 거리 + 회전)이 고르게 나뉘도록 시간축을 다시 잡는다"""
    if name not in _LUT:
        K=CLIPS[name]['keys']; n=1200; P=np.array([path(K,i/n) for i in range(n+1)]); d=P[:,3:6]-P[:,:3]; L=np.linalg.norm(d,axis=1); d/=L[:,None]; near=np.clip(L,3,160)
        c=np.sqrt((np.linalg.norm(np.diff(P[:,:3],axis=0),axis=1)/near[1:])**2+(1.25*np.arccos(np.clip((d[1:]*d[:-1]).sum(1),-1,1)))**2)+1e-7
        k=np.ones(121)/121; c=np.convolve(np.pad(c,60,'edge'),k,'valid'); q=np.concatenate([[0],np.cumsum(c)]); _LUT[name]=(q/q[-1],np.linspace(0,1,n+1))
    return _LUT[name]
def warp(name,u): a,b=lut(name); return float(np.interp(CLIPS[name].get('ease',ez)(u),a,b))
def cam(name,u):
    c=CLIPS[name]
    if 'loop' in c: return c['loop'](u*c['T'],c['T'])
    return path(c['keys'],warp(name,u))
def still(n,keys): CLIPS[n]=dict(scene='full',inst=None,T=1,keys=[keys,keys],kind=lambda u:0)
