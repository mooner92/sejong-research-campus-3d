"""방에서 방으로 넘어가는 전환 엔진 2판. 카메라는 거의 그대로 있고 공간과 물건이 바뀐다
  python morph2.py <안무> prev [장수=9] [너비=640]     뼈대 장을 한 장으로            morph/<키>_leg<번호>/prev/sheet.jpeg
  python morph2.py <안무> strip [간격=1]               480 너비 전 구간: 줄 그림, mp4, 앞뒤 장 차이 그래프    .../strip/{sheet,diff}.jpeg, strip.mp4
  python morph2.py <안무> check                        첫 두 장과 끝 두 장을 페이지의 정지 화면과 견준다     .../check/sheet.jpeg
  python morph2.py <안무> all                          최종: seq(1600x900, 네 시간대, 끊기면 이어서) → 양 끝 밝기 맞춤 → blur → morph/out/<키>_leg<번호>/{k:04d}_<시간대>.jpg (48 fps)
  python morph2.py <안무> serve <폴더>                 장면을 한 번만 만들어 두고, 폴더에 넣는 이름.cmd(한 줄: prev 9 640)를 차례로 돌린다. 안무 파일은 매번 처음부터 다시 읽는다. 결과는 이름.log, 10분 쉬거나 stop 파일이 있으면 끝난다
  뒤에 back 을 붙이면 거꾸로 넘기는 판(폴더 이름 끝에 _r)
  환경값: LOOK=day,night  SPP=  FRAMES=20,30-40(prev 에서 볼 장)  TRIM=12(남길 옆방 거리 m. 기본은 정지 화면과 같은 30)  OUT=
          CPU=1 GPU 차례가 멀 때 작은 그림으로 자리만 본다: CPU=1 SPP=2 python morph2.py <안무> prev 9 240 (장마다 10~25초)
GPU 는 첫 렌더 직전에만 잡고 렌더가 끝나면 놓는다. 여러 안무를 한꺼번에 띄워도 된다

물체를 감출 때는 C.show 나 C.only 를 쓴다. pose 에서 hide_render 를 직접 바꾸면 창으로 드는 빛이 틀어진다(Ctx.layer 의 설명)
두 겹을 따로 렌더해 3차원 자리로 섞는다. A 겹 = 앞 방, B 겹 = 다음 방. 카메라 길이 같아서 바닥·천장·창이 두 겹에서 겹친다
좌표: 앞 방 물건은 층 좌표 그대로. 다음 방 물건은 다음 방의 층 좌표(= 앞 방 좌표 + OFF). 경계 p 와 C.grid·C.tubes·C.put 으로 만든 것은 늘 앞 방 좌표
첫 장(u=0)과 끝 장(u=1)은 엔진이 모든 것을 정지 자세로 되돌리고 새로 만든 것을 감춘다. 안무는 그 바로 옆 장이 이어지게만 하면 된다(check 가 잰다)

안무 파일 morph_<이름>.py  (보기: morph_demo2.py)
  from morph2 import *
  K='KEI'; I0=2; SEC=2.6; OFF=(17.1,0.)      I1 은 안 쓰면 I0+1. FPS=24(사이 장은 blur 가 채운다) 또는 48
  def setup(C): 한 번. 떼고, 베끼고, 시간표를 붙인다
  def pose(C,u): (선택) 매 장. 시간표로 안 되는 것. C.t=안무 시각(초), C.now=실제로 흐른 초(거꾸로 넘길 때도 앞으로 흐른다: 물과 바람의 흐름에 쓴다), C.back=거꾸로인지
  def dist(p,u): 경계까지의 거리(m). 양수면 다음 방. 아래 경계 모음을 np.maximum(더하기)·np.minimum(겹친 곳)·lag 로 엮는다.  또는 def front(p,u): 0..1 을 바로
                 인자를 (p,u,l) 이나 (p,u,l,pa) 로 받으면 l='A'|'B' 겹, pa=그 화소에서 앞 방 겹의 자리
  def clock(C,u): (선택) 방에 원래 있는 동작을 쓴다 → (앞 방, 다음 방) 이 정지 화면에서 지난 초. 0 이면 멈춤, 음수면 정지 화면 조금 전 모습(끝에서 0 으로 가면 다음 방의 동작이 이어져 멎는다). C.act 와 함께 쓰면 그 위에 곱해진다
  def late(C,u): (선택) 다음 방 겹에서 따로 드러낼 물건들, def wipe(p,u): 그 물건이 드러난 정도 0..1. 경계가 큰 물건을 지나며 단면으로 자르지 않게 한다(그 동안 한 장에 세 번 렌더)
  SOFT_EDGE=.06 경계 폭(m)   WET=dict(dark=.25,shine=.35) 지나간 바닥이 젖었다 마른다   layers(u)->'A'|'B'|'AB'(안 쓰면 스스로 가려 필요 없는 겹을 건너뛴다)   ease(u), cam(C,u,L), light(P,p,s,u) 는 morph.py 와 같다
  거꾸로(셋 중 하나): ① 페이지가 그냥 거꾸로 돌린다 ② back: 같은 안무를 BACK=Keys((0,0),(1.9,1,SOFT)) 의 빠르기로 다시 렌더한다(실제 초 → 거꾸로 간 정도). 흐름은 C.now 로 ③ I0=3; I1=2 인 안무를 따로 쓴다(OFF 부호를 뒤집는다)

C 의 도우미(때는 모두 초)
  C.find('kei_isl','ws_',room=0|1)       이름 앞부분으로 찾기. room 0=앞 방, 1=다음 방 안의 것만
  C.split(o,where=,mat=,whole=)          묶인 메시에서 떼기. where=(x0,x1,y0,y1,z0,z1)(None 은 끝없음) 또는 함수(면 가운데 (n,3))->참거짓, mat='재질'|(여럿), whole=True 이어진 조각이 통째로 들어갈 때만, 'any' 걸치기만 해도
  C.pieces(o,where=,mat=,by=)            이어진 조각마다(by=None) 또는 by(면 가운데)->정수 번호마다 한 물체씩. [물체,..] 가운데 x 순. 원래 물체에는 나머지가 남는다
  C.act(O,pos=,rot=,size=,press=,show=,pivot=,axis=,lag=,each=)   묶음을 시간표로 옮기고 돌리고 누르기. 아래 C.act 설명
  C.move(O,행렬)                          pose 에서 직접: 정지 자세에 곱할 층 좌표 변환
  C.dup(O)                               물건을 상대 겹에도 같은 화면 자리에 보이게 한다(다음 방 것은 A 겹에, 앞 방 것은 B 겹에). 원본의 움직임을 따라가고, 문 너머로 보이던 원본은 정지 자세로 남는다. 그 물건만 비추는 조명이 있으면 조명도 함께 넣는다
  C.only(O,'A'|'B')  C.own(O)(그물망·재질을 따로 갖게)  C.show(O,참거짓)  C.center(o)  C.bounds(o)
  C.grid(이름,k,n,재질,wrap=,layer=)      매 장 점을 다시 쓰는 격자. g.set(P(k,n,3),q=...)  P=None 이면 감춘다. wrap 이면 옆이 이어진다
  C.tubes(이름,m,n,재질,seg=)             관 m 가닥. t.set(길(m,n,3),굵기,cut=(처음,끝)) cut 0..1 로 자라게 한다(가닥마다 배열도 된다)
  C.put(MB,이름)                          MB 로 만든 새 물건. C.act 로 옮긴다
  C.knob(재질N,'이름',정지값) → 노드 출력, C.turn(이름=값)   C.dim(O,'재질','이름') 밝기   C.cut(O,'이름','x'|'y'|'z'|'r'|'a'|'u'|'v',c=(x,y)) 그 좌표가 값보다 작은 데만 보인다(자라기·걷히기)
  C.fallmat() 물막 재질   C.wetmat('재질',..,c=(x,y)) 물이 지나간 바닥(wetR, wetK)   newmat(이름,색,거칠기) 새 재질
움직임 곡선(0..1→0..1): HEAVE 무거운 출발과 묵직한 멈춤, SINK 가라앉음, SOFT 부드럽게, DROP 떨어짐, GLIDE 달려와 길게 멈춤, LAND 닿고 한 번 눌렸다 멎음, LIN. bez(출발무게,멈춤길이) 로 새로. Keys((초,값),(초,값,곡선),..)(t). spring(받침 움직임) 흔들림. pulse(t,때,길이) 한 번의 눌림
경계(모두 m, 양수=바뀐 쪽): spread 점에서 번짐, sweep 면이 지나감, fan 방위각, Path(점들).open 임의 곡선에서 벌어짐, body 물건 하나를 통째로, lag(p,바닥,벽,천장) 면마다 늦는 초, rag 들쭉날쭉, C.hull(p) 창밖·문밖을 방 겉면으로 당김, solid 영역에서 가는 점선 지우기
모양: roll 두루마리(굴러 펴기·감기), bend 둥근 길로 휘기, cloth 내려앉는 천, tent, ripple 물결 고리, Pond 수면, fall 물막, resample·blend 곡선 잇기"""
import sys,os,time,math,json,glob,ast,hashlib,subprocess,traceback,inspect,shutil
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
if __name__=='__main__': sys.modules['morph2']=sys.modules['__main__']
for _k in('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'): os.environ.setdefault(_k,'6')
import importlib; TRY=importlib.import_module('try'); CPU='CPU' in os.environ; XP0=os.environ.get('XP'); os.environ['XP']='numpy'; CPU and os.environ.__setitem__('CUDA_VISIBLE_DEVICES','')      # 장면을 만드는 동안에는 GPU 를 건드리지 않는다. 차례를 잡은 뒤 arrays() 가 켠다
import numpy as np,bpy
from lib import *
import inst as Q,interior as I,world4 as W4,indoor
from PIL import Image,ImageDraw,ImageFilter
OUT=os.environ.get('OUT','/srv/render/morph'); MEDIA='/srv/campus/site/media'; smooth=I.smooth; TR=Matrix.Translation; RX=lambda a,x='Z':Matrix.Rotation(math.radians(a),4,x)
# ================= 움직임 곡선
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,'f8')-a)/(b-a),0,1)); s1=lambda a,b,x:float(S(a,b,x))
def bez(x1,x2,y1=0.,y2=1.):
    """x1 이 클수록 무겁게 떠나고 x2 가 작을수록 길게 멈춘다"""
    t=np.linspace(0,1,400); X=3*t*(1-t)**2*x1+3*t*t*(1-t)*x2+t**3; Y=3*t*(1-t)**2*y1+3*t*t*(1-t)*y2+t**3; return lambda x:np.interp(x,X,Y)
HEAVE=bez(.40,.36); SINK=bez(.55,.62,.02,.90); SOFT=bez(.45,.45); GLIDE=bez(.12,.30,.25,1.); LIN=lambda x:np.clip(x,0,1); DROP=lambda x:np.clip(x,0,1)**2
def LAND(x,at=.74,a=.045):
    """떨어지다 at 에서 닿고, a 만큼 한 번 눌렸다가 제자리에 멎는다"""
    x=np.clip(np.asarray(x,'f8'),0,1); q=np.clip((x-at)/(1-at),0,1); return np.where(x<at,(x/at)**2,1+a*np.sin(math.pi*q)*(1-q)*1.6)
def pulse(t,t0,d=.35):
    """0→1→0 한 번. 빨리 눌리고 천천히 돌아온다"""
    q=np.clip((np.asarray(t,'f8')-t0)/d,0,1); return np.sin(math.pi*q**.6)*(1-q)**.5*1.12
class Keys:
    """시간표. k=Keys((0,0),(.8,1,HEAVE),(2,1.2,SOFT)); k(t). 셋째는 그 값까지 가는 곡선(기본 HEAVE). t 는 숫자나 배열, 값은 숫자나 벡터"""
    def __init__(s,*k):
        k=k[0] if len(k)==1 and isinstance(k[0],(list,tuple)) and isinstance(k[0][0],(list,tuple)) else k; s.k=[(float(q[0]),np.asarray(q[1],'f8'),q[2] if len(q)>2 else HEAVE) for q in k]; T=[q[0] for q in s.k]; assert T==sorted(T),('때가 거꾸로다',T)
    def __call__(s,t):
        t=np.asarray(t,'f8'); d=s.k[0][1].ndim; o=np.broadcast_to(s.k[0][1],t.shape+s.k[0][1].shape).astype('f8')
        for (a,p,_),(b,q,e) in zip(s.k,s.k[1:]): x=np.asarray(e(np.clip((t-a)/max(b-a,1e-9),0,1)))[(...,)+(None,)*d]; o=np.where((t>=a)[(...,)+(None,)*d],p+(q-p)*x,o)
        return float(o) if o.ndim==0 else o
def spring(f,sec,w=18.,z=.45,hz=480):
    """받침이 f(t) 로 움직일 때 용수철에 얹힌 몸의 움직임. w 가 작을수록 무겁고 z 가 작을수록 오래 흔들린다 → 함수(t)"""
    T=np.arange(int(sec*hz)+2)/hz; a=np.asarray(f(T),'f8'); x,v=float(a[0]),0.; o=[]
    for q in a: v+=(w*w*(q-x)-2*z*w*v)/hz; x+=v/hz; o.append(x)
    return lambda t:np.interp(t,T,o)
# ================= 경계: p (...,3) 앞 방 좌표 → m, 양수면 다음 방
def rag(a,seed=0,f=1.):
    """들쭉날쭉 -1..1. a 는 방위각이나 옆으로 잰 거리"""
    s=seed*1.7; a=np.asarray(a)*f; return .42*np.sin(3*a+.6+s)+.26*np.sin(5*a+2.1+2*s)+.2*np.sin(9*a+4.+3*s)+.12*np.sin(17*a+1.+s)
azim=lambda p,c:np.arctan2(p[...,1]-c[1],p[...,0]-c[0])
def spread(p,c,r,ragged=0.,seed=0):
    """점 c 에서 번짐. c 가 (x,y) 면 바닥 거리, (x,y,z) 면 공. r 은 숫자나 배열(lag 를 넣은 시간표), ragged=들쭉날쭉한 정도(반지름의 몫)"""
    d=np.hypot(p[...,0]-c[0],p[...,1]-c[1]) if len(c)==2 else np.sqrt(((p-np.asarray(c))**2).sum(-1)); return r*(1+ragged*rag(azim(p,c),seed))-d if ragged else r-d
def sweep(p,o,n,s,bow=0.,ragged=0.,seed=0):
    """o 를 지나고 n 쪽으로 가는 면이 s m 나아갔을 때. bow>0 이면 가운데가 앞서는 쐐기, ragged(m) 는 가장자리의 들쭉날쭉"""
    n=np.asarray(tuple(n)+(0.,)*(3-len(n)),'f8'); n/=np.linalg.norm(n); o=np.asarray(tuple(o)+(0.,)*(3-len(o)),'f8'); q=p-o; a=q@n; d=s-a
    if bow or ragged: w=np.sqrt(np.maximum((q*q).sum(-1)-a*a,0)) if n[2]==0 and len(p.shape)==0 else np.abs(q[...,0]*-n[1]+q[...,1]*n[0]) if abs(n[2])<.5 else np.hypot(q[...,0],q[...,1]); d=d-bow*(np.sqrt(w*w+.36)-.6)
    return d+ragged*rag(q[...,0]*-n[1]+q[...,1]*n[0],seed) if ragged else d
def fan(p,c,a0,w):
    """c 를 축으로 한 세로 면이 a0 도에서 w 도만큼 돌며 쓸고 간 부채꼴(w<0 이면 시계 방향). 양쪽으로 벌어지는 것은 둘을 np.maximum. 한 바퀴를 다 돌 때는 365 까지 주어야 처음 선이 닫힌다"""
    g=-1. if np.ndim(w)==0 and w<0 else 1.; w=np.abs(w); f=np.degrees(azim(p,c))*g-a0*g; f=f%360.; r=np.maximum(np.hypot(p[...,0]-c[0],p[...,1]-c[1]),.05); i=f<w; return np.where(i,np.radians(w-f),-np.radians(np.minimum(f-w,np.where(w>.01,360.-f,360.))))*r
class Path:
    """바닥 위 임의 곡선(점들, 앞 방 좌표). 모든 자리에서 곡선까지의 거리와 가장 가까운 점까지 온 길이를 미리 셈해 둔다"""
    def __init__(s,pts,box=(-2,56,-1,21),res=.05,z=None):
        s.pts=P=resample(np.asarray(pts,'f8')[:,:2],160); s.b=box; s.r=res; x=np.arange(box[0],box[1]+res,res); y=np.arange(box[2],box[3]+res,res); s.L=float(np.linalg.norm(np.diff(P,axis=0),axis=1).sum()); X,Y=np.meshgrid(x,y); D=np.full(X.shape,1e9); G=np.zeros(X.shape); l=0.
        for a,b in zip(P,P[1:]): e=b-a; n=max(float(np.linalg.norm(e)),1e-9); h=np.clip(((X-a[0])*e[0]+(Y-a[1])*e[1])/n/n,0,1); d=np.hypot(X-a[0]-h*e[0],Y-a[1]-h*e[1]); m=d<D; D[m]=d[m]; G[m]=l+h[m]*n; l+=n
        s.D,s.S=D,G
    def near(s,p): return bilin(s.D,p,s.b,s.r),bilin(s.S,p,s.b,s.r)
    def open(s,p,run,rate=.6,wide=1e3):
        """곡선 위를 run m 까지 달려간 것의 자리에서 양옆으로 벌어진 면. rate=지나간 1 m 마다 벌어지는 폭, wide=가장 넓은 반폭"""
        d,l=s.near(p); return np.minimum((run-l)*rate,wide)-d
def bilin(Z,p,b,r):
    x=np.clip((p[...,0]-b[0])/r,0,Z.shape[1]-1.001); y=np.clip((p[...,1]-b[2])/r,0,Z.shape[0]-1.001); i,j=x.astype(int),y.astype(int); x=x-i; y=y-j; return (Z[j,i]*(1-x)+Z[j,i+1]*x)*(1-y)+(Z[j+1,i]*(1-x)+Z[j+1,i+1]*x)*y
def body(p,c,r,z0=.035,z1=3.):
    """c 에 선 물건 하나(반지름 r, 높이 z0..z1): 안쪽이 양수. np.maximum(d,body(..)-9*(1-드러남)) 처럼 써서 단면이 잘려 보이지 않게 한다"""
    return np.minimum(r-np.hypot(p[...,0]-c[0],p[...,1]-c[1]),np.minimum(p[...,2]-z0,z1-p[...,2]))
def lag(p,floor=0.,wall=0.,ceil=0.,zf=.17,zc=2.87): return np.where(p[...,2]<zf,floor,np.where(p[...,2]>zc,ceil,wall))
soft=lambda d,w=.06:S(-w,w,d)
def solid(m):
    """영역(참거짓)에서 가는 줄(너비 1/400 이하)을 뺀다. 창틀·난간의 가장자리는 앞뒤 거리가 섞여 기록되어, 자리로 고른 영역에 가는 점선이 끼어든다"""
    if m.ndim<2: return m
    n=max(1,round(m.shape[1]/800)); f=lambda a,k,op:op.reduce([np.roll(op.reduce([np.roll(a,i,1) for i in range(-k,k+1)]),j,0) for j in range(-k,k+1)]); return f(f(m,n,np.logical_and),n+1,np.logical_or)&m
def wet(P,p,d,u,dark=.25,shine=.35,behind=1.1,ahead=.10,top=.17,amount=1.):
    """막 지나간 가장자리의 젖은 빛: 뒤쪽은 어둡게 젖었다가 behind m 에 걸쳐 마르고, 끝에는 얇은 물마루가 주변 빛을 되비춘다. 곱하기만 하므로 스스로 빛나지 않는다"""
    f=S(top+.05,top,p[...,2])*amount*s1(0,.06,u)*s1(1,.92,u); g=(1-dark*f*np.where(d>0,np.exp(-np.maximum(d,0)/behind),np.exp(np.minimum(d,0)/ahead)))*(1+shine*f*np.exp(-((d-.04)/.05)**2)); g=g.astype('f4')[...,None]
    for q in P:
        if q.startswith('Combined'): P[q]=P[q]*g
# ================= 모양
def resample(P,n,closed=False):
    """곡선을 길이가 고른 n 점으로"""
    P=np.asarray(P,'f8'); P=np.concatenate([P,P[:1]]) if closed else P; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; x=np.linspace(0,l[-1],n+1)[:-1] if closed else np.linspace(0,l[-1],n); return np.stack([np.interp(x,l,P[:,i]) for i in range(P.shape[1])],-1)
def blend(A,B,w):
    """곡선 A 에서 B 로. w 는 숫자나 점마다의 배열(머리부터 차례로 옮기기)"""
    w=np.asarray(w,'f8'); return A+(B-A)*(w[...,None] if w.ndim else w)
def roll(s,done,r0=.05,th=.012):
    """두루마리. s=종이를 따라 잰 거리(배열), done=바닥에 펴진 길이. 나머지는 앞머리에 감겨 있다 → (앞으로 x, 높이 z). done 을 줄이면 감아 거둔다"""
    s=np.asarray(s,'f8'); L=s.max(); k=th/math.pi; R=math.sqrt(r0*r0+max(L-done,0)*k); q=np.maximum(s-done,0); r=np.sqrt(np.maximum(R*R-q*k,r0*r0*.5)); a=2*(R-r)/k; return np.where(s<=done,s,done+r*np.sin(a)),np.where(s<=done,0.,R-r*np.cos(a))
def lay(x,y,z,o,a=0.):
    """앞으로 x, 옆으로 y, 위로 z 를 o 에서 a 도 쪽으로 놓은 점 (...,3)"""
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); x,y,z=np.broadcast_arrays(x,y,z); return np.stack([o[0]+x*c-y*s,o[1]+x*s+y*c,o[2]+z],-1)
def bend(P,c,R,a0=0.,way=1):
    """곧은 길(x=앞으로, y=옆으로)을 c 둘레의 둥근 길로: x 는 반지름 R 인 호의 길이, y 는 바깥쪽"""
    r=R+P[...,1]; a=math.radians(a0)+way*P[...,0]/R; return np.stack([c[0]+r*np.cos(a),c[1]+r*np.sin(a),P[...,2]],-1)
def tent(H,dx,k):
    """높이 H 위에 팽팽하게 걸린 천: 기울기가 k 를 넘지 않는 가장 낮은 덮개"""
    z=np.asarray(H,'f8').copy(); d=k*dx; e=d*1.41421
    for _ in range(max(H.shape)):
        q=np.pad(z,1,'constant',constant_values=-1e9); n=np.maximum.reduce([z,q[2:,1:-1]-d,q[:-2,1:-1]-d,q[1:-1,2:]-d,q[1:-1,:-2]-d,q[2:,2:]-e,q[:-2,:-2]-e,q[2:,:-2]-e,q[:-2,2:]-e])
        if np.abs(n-z).max()<1e-5: break
        z=n
    return z
def cloth(H,dx,t,z0,fall=.7,hang=.35,settle=.6,k=(.35,2.5),wr=.02,seed=0):
    """z0 에 펴진 천이 fall 초에 떨어져 H 위에 걸리고(hang 초) settle 초에 걸쳐 달라붙는다 → 높이"""
    f=np.clip(t/fall,0,1); z=z0-(z0-H.min())*f*f; q=float(HEAVE(np.clip((t-fall*.6)/(hang+settle),0,1))); T=tent(H,dx,k[0]+(k[1]-k[0])*q); T=T*(1-q**3)+H*q**3; y,x=np.mgrid[:H.shape[0],:H.shape[1]]*dx
    w=wr*(1-q)*np.clip(f*2,0,1)*(rag(x*1.3+.5*np.sin(y*1.7),seed)+rag(y*1.1+.6*np.sin(x*1.3),seed+1)); g=np.maximum(z,T); return np.maximum(g+w*np.clip((g-H)/.05,0,1),H)
def ripple(r,t,v=1.7,lam=.46,amp=.026,tau=.24):
    """한 번 건드린 자리에서 퍼지는 물결 고리의 높이. r=거리, t=건드린 뒤 지난 초(숫자나 배열)"""
    t=np.asarray(t,'f8'); q=np.maximum(t,0); e=r-v*q; return -amp*np.exp(-q/tau)*np.minimum(q/.05,1)*np.cos(2*math.pi*e/lam)*np.exp(-(e/(lam*.91))**2)*(t>0)
class Pond:
    """네모난 못의 수면. cover(t,X,Y)->물체가 수면을 막은 정도 0..1(잠기고 떠오르면 물이 밀린다), kick(t,X,Y)->수면을 흔드는 높이(m). setup 에서 만들면 전 구간을 셈해 둔다. at(t)->높이 (ny,nx)"""
    def __init__(s,x0,x1,y0,y1,sec,cover=None,kick=None,dx=.05,v=2.1,damp=1.1,push=.05,hz=24,lim=.14):
        x=np.linspace(x0,x1,round((x1-x0)/dx)+1); y=np.linspace(y0,y1,round((y1-y0)/dx)+1); s.X,s.Y=np.meshgrid(x,y); sub=max(4,math.ceil(v/dx/hz*1.6)); dt=1/hz/sub; c2=(v/dx)**2; h=np.zeros(s.X.shape); w=h.copy(); c0=cover(0.,s.X,s.Y)*1. if cover else 0; s.H=[h.astype('f4')]; s.hz=hz; s.lim=lim
        lap=lambda a:(lambda g:g[2:,1:-1]+g[:-2,1:-1]+g[1:-1,2:]+g[1:-1,:-2]-4*a)(np.pad(a,1,'edge'))
        for f in range(math.ceil(sec*hz)):
            for q in range(sub):
                t=(f+(q+1)/sub)/hz
                if cover: c=cover(t,s.X,s.Y)*1.; h+=push*(c-c0); c0=c
                if kick: h+=kick(t,s.X,s.Y)*dt
                w+=c2*lap(h)*dt; w*=1-damp*dt; h+=w*dt; w+=.024*lap(w); h-=h.mean()
            s.H.append(h.astype('f4'))
    def at(s,t): f=min(max(t*s.hz,0),len(s.H)-1.001); i=int(f); h=s.H[i]*(1-f+i)+s.H[i+1]*(f-i); return np.tanh(h/s.lim)*s.lim
def fall(rim,out,z1,k=16,reach=.35,g=9.8):
    """물막: 테두리 rim (n,3) 에서 out (n,2)(바깥 방향) 으로 reach m/s 로 밀려 나와 z1 까지 떨어지는 물의 점 (k,n,3)"""
    v=np.linspace(0,1,k)[:,None]; h=np.maximum(rim[:,2]-z1,1e-3); T=np.sqrt(2*h/g); return np.stack([rim[:,0]+out[:,0]*reach*T*v,rim[:,1]+out[:,1]*reach*T*v,rim[:,2]-h*v*v],-1)
# ================= 메시와 장면
ATT={'FLOAT':('value',1,'f4'),'INT':('value',1,'i4'),'BOOLEAN':('value',1,'?'),'INT8':('value',1,'i4'),'FLOAT2':('vector',2,'f4'),'FLOAT_VECTOR':('vector',3,'f4'),'FLOAT_COLOR':('color',4,'f4'),'BYTE_COLOR':('color',4,'f4'),'INT16_2D':('value',2,'i2'),'INT32_2D':('value',2,'i4'),'QUATERNION':('value',4,'f4')}
def get(c,k,n,d,t): a=np.empty(n*d,t); c.foreach_get(k,a); return a.reshape(n,d) if d>1 else a
def submesh(me,keep):
    """면 일부만 남긴 새 메시. 재질 번호, UV, 날카로운 모서리 같은 속성을 그대로 옮긴다"""
    nf,nl,nv,ne=len(me.polygons),len(me.loops),len(me.vertices),len(me.edges); st=get(me.polygons,'loop_start',nf,1,'i4'); tot=np.diff(np.r_[st,nl]); kl=np.repeat(keep,tot); lv=get(me.loops,'vertex_index',nl,1,'i4')[kl]; le=get(me.loops,'edge_index',nl,1,'i4')[kl]
    kv=np.zeros(nv,bool); kv[lv]=True; ke=np.zeros(ne,bool); ke[le]=True; mv=np.cumsum(kv)-1; me_=np.cumsum(ke)-1; ev=get(me.edges,'vertices',ne,2,'i4')[ke]; m=bpy.data.meshes.new(me.name); t=tot[keep]
    m.vertices.add(int(kv.sum())); m.edges.add(int(ke.sum())); m.loops.add(len(lv)); m.polygons.add(len(t)); m.vertices.foreach_set('co',get(me.vertices,'co',nv,3,'f4')[kv].ravel()); m.edges.foreach_set('vertices',mv[ev].astype('i4').ravel()); m.loops.foreach_set('vertex_index',mv[lv].astype('i4')); m.loops.foreach_set('edge_index',me_[le].astype('i4')); m.polygons.foreach_set('loop_start',(np.cumsum(t)-t).astype('i4'))
    for q in me.materials: m.materials.append(q)
    K={'POINT':(kv,nv),'EDGE':(ke,ne),'FACE':(keep,nf),'CORNER':(kl,nl)}
    for a in list(me.attributes):
        if a.name in('position','.edge_verts','.corner_vert','.corner_edge') or a.name.startswith(('.select','.hide')) or a.data_type not in ATT: continue
        k,n=K[a.domain]; f,d,ty=ATT[a.data_type]
        if len(a.data)!=n: continue
        v=get(a.data,f,n,d,ty)[k]; b=m.attributes.get(a.name) or m.attributes.new(a.name,a.data_type,a.domain); b.data.foreach_set(f,v.ravel())
    m.update(); return m
def islands(me):
    """면마다 이어진 조각의 번호"""
    n=len(me.vertices); e=get(me.edges,'vertices',len(me.edges),2,'i4'); l=np.arange(n)
    while True:
        a,b=l[e[:,0]],l[e[:,1]]; m=a!=b
        if not m.any(): break
        np.minimum.at(l,np.maximum(a[m],b[m]),np.minimum(a[m],b[m]))
        while (l[l]!=l).any(): l=l[l]
    return np.unique(l[get(me.loops,'vertex_index',len(me.loops),1,'i4')[get(me.polygons,'loop_start',len(me.polygons),1,'i4')]],return_inverse=True)[1]
def aov(T,fac=None):
    """비치는 재질이 거리를 겹쳐 적지 않게 한다. fac=보이는 정도(노드 출력)를 주면 보이는 만큼만 적는다"""
    [T.nodes.remove(n) for n in list(T.nodes) if n.type=='GROUP' and n.node_tree and n.node_tree.name.startswith('Haze')]
    if fac is None: return
    N=NT(T)
    for k,s in(('dist',N.n('ShaderNodeCameraData').outputs['View Distance']),('alt',N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeNewGeometry').outputs['Position']).outputs[2])): x=N.n('ShaderNodeOutputAOV'); x.aov_name=k; T.links.new(N.math('MULTIPLY',s,fac),x.inputs['Value'])
def haze(m): x=m.node_tree.nodes.new('ShaderNodeGroup'); x.node_tree=bpy.data.node_groups['Haze']; return m
def surf_in(T): o=next(n for n in T.nodes if n.type=='OUTPUT_MATERIAL' and n.inputs[0].links); return o.inputs[0],o.inputs[0].links[0].from_socket
def newmat(name,col='#ffffff',rough=.5,**k):
    """새 재질(거리 기록까지). 나머지 인자는 lib.mat 과 같다"""
    M.pop(name,None); return haze(mat(name,col,rough,**k))
class Grid:
    """매 장 점을 다시 쓰는 격자. 앞 방 좌표로 준다"""
    def __init__(s,C,name,k,n,m,wrap=False,layer='AB',light='int',shadow=True,attrs=('q',),copies=1):
        s.k,s.n,s.c,s.l,s.on=k,n,copies,layer,False; i=np.arange(k*n).reshape(k,n); j=np.concatenate([i,i[:,:1]],1) if wrap else i; f=np.stack([j[:-1,:-1],j[:-1,1:],j[1:,1:],j[1:,:-1]],-1).reshape(-1,4); a,b=np.mgrid[:k-1,:j.shape[1]-1]; W=j.shape[1]-1; uv=np.stack([np.stack([b,a],-1),np.stack([b+1,a],-1),np.stack([b+1,a+1],-1),np.stack([b,a+1],-1)],2).reshape(-1,4,2)/np.array([W,k-1]); f=(f[None]+np.arange(copies)[:,None,None]*k*n).reshape(-1,4); uv=np.tile(uv,(copies,1,1))
        me=bpy.data.meshes.new(name); me.vertices.add(k*n*copies); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel().astype('i4')); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype='i4')); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(f),bool)); me.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.astype('f4').ravel()); me.materials.append(m)
        for q in attrs: me.attributes.new(q,'FLOAT','POINT')
        s.o=o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.lightgroup=light; o.visible_shadow=shadow; o.hide_render=True; C.helpers.append(s)
    def uv(s,sx,sy):
        """UV 를 미터로(흐르는 물 무늬처럼 크기가 중요한 재질에)"""
        d=s.o.data.uv_layers[0].data; a=get(d,'uv',len(d),2,'f4'); d.foreach_set('uv',(a*np.array([sx,sy],'f4')).ravel()); return s
    def set(s,P,**at):
        s.on=P is not None
        if s.on:
            me=s.o.data; P=np.broadcast_to(P,(s.k,s.n,3)) if s.c==1 else np.asarray(P); assert P.size==len(me.vertices)*3,(s.o.name,P.shape); me.vertices.foreach_set('co',P.astype('f4').ravel()); me.update()
            for q,v in at.items(): me.attributes[q].data.foreach_set('value',np.broadcast_to(v,P.shape[:-1]).astype('f4').ravel())
class Tubes(Grid):
    """관 m 가닥(가닥마다 점 n 개). UV: x=둘레, y=길이 0..1"""
    def __init__(s,C,name,m,n,mt,seg=8,**k): s.m,s.N,s.seg=m,n,seg; super().__init__(C,name,n,seg,mt,wrap=True,copies=m,**k)
    def set(s,P,r=.01,cut=(0.,1.),**at):
        if P is None: s.on=False; return
        P=np.asarray(P,'f8').reshape(s.m,s.N,3); a,b=(np.broadcast_to(np.asarray(q,'f8'),(s.m,)) for q in cut); dead=b-a<1e-4; x=(a[:,None]+np.maximum(b-a,1e-4)[:,None]*np.linspace(0,1,s.N))*(s.N-1); i=np.clip(x.astype(int),0,s.N-2); f=(x-i)[...,None]; I_=np.arange(s.m)[:,None]; P=P[I_,i]*(1-f)+P[I_,i+1]*f
        t=np.gradient(P,axis=1); t/=np.maximum(np.linalg.norm(t,axis=-1,keepdims=True),1e-9); u=np.zeros_like(P); z=np.where(np.abs(t[:,0,2:])<.9,[[0,0,1.]],[[1.,0,0]]); v=np.cross(t[:,0],z); u[:,0]=v/np.linalg.norm(v,axis=-1,keepdims=True)
        for j in range(1,s.N): v=u[:,j-1]-(u[:,j-1]*t[:,j]).sum(-1,keepdims=True)*t[:,j]; u[:,j]=v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
        w=np.cross(t,u); r=np.asarray(r,'f8'); r=np.broadcast_to(r[:,None] if r.ndim==1 else r,(s.m,s.N))*~dead[:,None]; q=np.arange(s.seg)*2*math.pi/s.seg; super().set(P[:,:,None]+r[...,None,None]*(u[:,:,None]*np.cos(q)[:,None]+w[:,:,None]*np.sin(q)[:,None]),**at)
class Put: pass
VF=('visible_camera','visible_diffuse','visible_glossy','visible_transmission','visible_shadow','visible_volume_scatter')
deep=lambda o:0 if o.parent is None else 1+deep(o.parent)
class Ctx:
    def __init__(s,m,back=False):
        s.m=m; s.back=back; s.R=Q.room(m.K); s.F=s.R.F.copy(); s.inv=s.F.inverted(); s.off=Vector((*m.OFF,0)); s.sh=s.F@TR(-s.off)@s.inv; s.I=(m.I0,getattr(m,'I1',m.I0+1)); xs=s.R.xs; s.X=[(xs[i],xs[i+1]) for i in s.I]
        s.A,s.B,s.far={},{},{'A':set(),'B':set()}; s.D=[]; s.base={}; s.acts=[]; s.vis={}; s.helpers=[]; s.G={}; s.G0={}; s.t=s.now=0.; s.eye=np.zeros(3); s.clones=set(); s.hid={}; s.live={}; s.rooms=({},{}); s.twins=[]; s.flag={}
    # ---- 찾기와 재기
    def bounds(s,o): return np.array([tuple(s.inv@o.matrix_world@Vector(v)) for v in o.bound_box]) if o.type=='MESH' else np.array([tuple(s.inv@o.matrix_world.translation)])
    def center(s,o): b=s.bounds(o); return (b.min(0)+b.max(0))/2
    def find(s,*n,room=None,kinds=('MESH','LIGHT','EMPTY','CURVE')):
        r=[o for o in bpy.data.objects if o.type in kinds and o not in s.clones and any(o.name.lstrip('0').startswith(q) or o.name.startswith(q) for q in n)]
        if room is not None: a,b=s.X[room]; r=[o for o in r if a<=s.center(o)[0]<=b]
        return r
    def objs(s,x0,x1,names=None,kinds=('MESH','LIGHT','EMPTY')): return [o for o in bpy.data.objects if o.type in kinds and o not in s.clones and(not names or any(o.name.startswith(n) for n in names)) and x0<=s.center(o)[0]<=x1]
    # ---- 떼기
    def _mask(s,o,where,mat_,whole):
        me=o.data; n=len(me.polygons); X=np.array(s.inv@o.matrix_world); c=get(me.polygons,'center',n,3,'f4')@X[:3,:3].T+X[:3,3]; k=np.ones(n,bool)
        if mat_ is not None: L={M[q].name if q in M else q for q in((mat_,) if isinstance(mat_,str) else mat_)}; i=[j for j,q in enumerate(me.materials) if q and q.name in L]; k&=np.isin(get(me.polygons,'material_index',n,1,'i4'),i)
        if where is not None:
            if callable(where): k&=np.asarray(where(c),bool)
            else:
                for a,(lo,hi) in enumerate(zip(where[::2],where[1::2])): k&=(c[:,a]>=(-1e9 if lo is None else lo))&(c[:,a]<=(1e9 if hi is None else hi))
        if whole and k.any() and not k.all(): g=islands(me); n_=np.bincount(g,k*1.); k=n_[g]>0 if whole=='any' else n_[g]>=np.bincount(g)[g]
        return k,c
    def _like(s,o,me,name):
        q=o.copy(); q.data=me; q.name=name; L=s._lit(); [c.objects.link(q) for c in o.users_collection if c not in L]; s._link(o,q,L); o.name in I.ANIM and I.ANIM.__setitem__(q.name,I.ANIM[o.name])
        for a in(s.A,s.B): o in a and a.__setitem__(q,1)
        for L in s.far.values(): o in L and L.add(q)
        return q
    def _lit(s): return {c for q in bpy.data.objects for c in(q.light_linking.receiver_collection,q.light_linking.blocker_collection) if c}
    def _link(s,o,q,L):
        """물건을 골라 비추는 조명(light linking)이 새로 만든 q 도 o 처럼 비추게 한다"""
        for c in L:
            if o.name in c.objects and q.name not in c.objects: k=lambda n:c.collection_objects[c.objects.find(n)].light_linking; z=k(o.name).link_state; c.objects.link(q); k(q.name).link_state=z
    def _rest(s,o,k): old=o.data; o.data=submesh(old,~k); old.users or bpy.data.meshes.remove(old)
    def split(s,o,name=None,where=None,mat=None,whole=None):
        if isinstance(o,str): assert o in bpy.data.objects,(o,'이런 물체가 없다. 비슷한 것',[q.name for q in bpy.data.objects if o[:6] in q.name][:12]); o=bpy.data.objects[o]
        k,_=s._mask(o,where,mat,whole)
        if not k.any(): print('떼어 낼 것이 없다',o.name,where if not callable(where) else '',mat or '',flush=True); return None
        q=s._like(o,submesh(o.data,k),name or 'mo_'+o.name); s._rest(o,k); return q
    def pieces(s,o,name=None,where=None,mat=None,by=None,whole=None,most=600):
        o=s.split(o,name,where,mat,whole); r=[]
        if o is None: return r
        _,c=s._mask(o,None,None,None); g=islands(o.data) if by is None else np.asarray(by(c)).astype(int); L=np.unique(g); assert len(L)<=most,('조각이 너무 많다',len(L))
        for i in L: r.append(s._like(o,submesh(o.data,g==i),f'{o.name}_{i}'))
        me=o.data; I.ANIM.pop(o.name,None); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); bpy.context.view_layer.update(); return r if by else sorted(r,key=lambda q:s.center(q)[0])
    def own(s,O,mat_=None):
        """O 의 메시와 재질을 다른 물체와 나누지 않게 베낀다 → {원래 재질 이름: 베낀 재질}. 이미 이 기관만의 것이면 그대로 두어도 된다"""
        r={}; L=None if mat_ is None else {M[q].name if q in M else q for q in((mat_,) if isinstance(mat_,str) else mat_)}
        for o in O:
            if not hasattr(o.data,'materials'): continue
            if o.data.users>1: o.data=o.data.copy()
            for i,q in enumerate(o.data.materials):
                if q is None or L is not None and q.name not in L: continue
                if q.name not in r:
                    r[q.name]=c=q.copy(); c.name='mo_'+q.name; s.twins+=[(n,c.node_tree.nodes[n.name]) for n in(q.node_tree.nodes if q.node_tree else ()) if n.type=='VALUE']      # 방의 동작이나 C.turn 이 원래 재질의 값을 돌리면 베낀 것도 따라간다
                o.data.materials[i]=r[q.name]
        return r
    # ---- 겹
    def only(s,O,l): (s.A if l=='A' else s.B).update(dict.fromkeys(O,1)); return O
    def show(s,O,on): s.vis.update(dict.fromkeys(O if isinstance(O,(list,tuple)) else [O],bool(on)))
    def copy(s,o,pre='mo_'):
        d=o.copy(); d.name=pre+o.name; bpy.context.scene.collection.objects.link(d); s.clones.add(d); return d
    def dup(s,O,stay=True):
        """상대 겹에도 보이게. 원본은 제 겹에서만 움직이고, 상대 겹에서 원래 자리(문 너머)에 보이던 것은 stay 로 남긴다"""
        r=[]; L=s._lit()
        for o in O:
            x=s.center(o)[0]; nxt=abs(x-sum(s.X[1])/2)<abs(x-sum(s.X[0])/2); X=s.sh if nxt else s.sh.inverted(); a,b=(s.A,s.B) if nxt else (s.B,s.A)
            if stay: e=s.copy(o,'mo_st_'); e.matrix_world=o.matrix_world.copy(); a[e]=1; s._link(o,e,L)
            d=s.copy(o); d.matrix_world=X@o.matrix_world; s.D.append((d,o,X)); a[d]=1; b[o]=1; s._link(o,d,L); r.append(d)
        return r
    def window(s,far=None):
        """정지 화면을 찍을 때(act.py trim)와 같이, 방에서 far m 보다 먼 물체와 조명을 그 겹에서 뺀다. 두 겹 모두에서 먼 것은 지운다(메모리)"""
        far=far or float(os.environ.get('TRIM',30)); xs=s.R.xs; W=[(xs[i]-far,xs[i+1]+far) for i in s.I]
        if Q.INST[s.m.K]['b'] not in 'BCD' and s.m.K not in Q.NBR and 'TRIM' not in os.environ: return
        keep={q for e in bpy.data.objects if e.instance_type=='COLLECTION' and e.instance_collection for q in e.instance_collection.all_objects}
        for e in bpy.data.objects:
            for md in e.modifiers:
                if md.type=='NODES' and md.node_group:
                    for nd in md.node_group.nodes:
                        for sk in nd.inputs:
                            v=getattr(sk,'default_value',None); isinstance(v,bpy.types.Object) and keep.add(v); isinstance(v,bpy.types.Collection) and keep.update(v.all_objects)
        XM={}; cam=bpy.context.scene.camera
        for i in s.I:
            cam.location=s.F@Vector(Q.module(s.m.K).LABS[i][1]); T=float(getattr(Q.module(s.m.K),'ACT',{}).get(i,8))
            for q in range(4):
                I.animate(I.T0+T*q/4); bpy.context.view_layer.update()
                for o in bpy.data.objects:
                    if o.type not in('MESH','LIGHT','EMPTY') or o in keep or o.type=='LIGHT' and o.data.type=='SUN' or (o.type!='MESH' or o.name not in I.ANIM) and o in XM: continue
                    X=s.bounds(o)[:,0]; XM.setdefault(o,[]).extend((X.min(),X.max()))
        n=0; I.animate(I.T0); bpy.context.view_layer.update()
        for o,X in XM.items():
            a,b=min(X),max(X)
            if (s.inv@o.matrix_world.translation).length>400 or b-a>1e4 or o.parent or o.children or o.type=='MESH' and o.name in I.ANIM and len(o.data.polygons)<12: continue
            f=[b<w[0] or a>w[1] for w in W]
            if all(f): I.ANIM.pop(o.name,None); bpy.data.objects.remove(o); n+=1
            else: [s.far[l].add(o) for l,q in zip('AB',f) if q]
        [bpy.data.meshes.remove(q) for q in list(bpy.data.meshes) if not q.users]; print('멀어서 지운 것',n,'앞 방에서만 빠지는 것',len(s.far['A']),'다음 방에서만',len(s.far['B']),flush=True)
    # ---- 움직이기
    def keep(s,O):
        for o in O:
            if o not in s.base: s.base[o]=s.inv@o.matrix_world
        return O
    def move(s,O,L):
        s.keep(O); X=s.F@L
        for o in sorted(O,key=deep): o.matrix_world=X@s.live.get(o,s.base[o])
    def act(s,O,pos=None,rot=None,axis=(0,0,1),size=None,press=None,show=None,pivot='foot',lag=0.,each=False):
        """물체 묶음 O 를 시간표대로. 끝과 처음의 정지 자세는 값 0(크기는 1)이다
          pos   Keys 의 값이 숫자면 위로 m, 셋이면 (x,y,z) m     rot 도(축 axis)     size 배율(숫자나 셋)
          press (때, 얼마나, 길이) 또는 그 목록: 밑면은 붙은 채 한 번 눌렸다 돌아온다. 0.02~0.05 가 무겁고 자연스럽다
          show  (처음, 끝) 이 동안에만 보인다(None 은 끝없음)
          pivot 'foot' 묶음 밑면 가운데 | 'mid' 가운데 | (x,y,z) 그 물건이 있는 방의 층 좌표
          each  True 면 물체마다 제 pivot.  lag=늦는 초: 숫자 | 목록 | 함수(가운데 좌표)->초 (each 일 때 차례로 움직인다)"""
        O=[o for o in O if o is not None]; s.keep(O); K=lambda k:k if k is None or callable(k) else Keys(*k); J=[[o] for o in O] if each else [O]; pr=[] if press is None else [press] if np.ndim(press[0])==0 else list(press); C_=[s.center(q[0]) for q in J] if each else [None]
        for i,(q,c) in enumerate(zip(J,C_)):
            if not q: continue
            b=np.concatenate([s.bounds(o) for o in q]); p=pivot if not isinstance(pivot,str) else (*((b.min(0)+b.max(0))/2)[:2],b[:,2].min() if pivot=='foot' else (b[:,2].min()+b[:,2].max())/2); s.acts.append((q,K(pos),K(rot),Vector(axis),K(size),pr,show,Vector(tuple(float(v) for v in p)),float(lag(c) if callable(lag) else lag[i] if np.ndim(lag) else lag)))
        return O
    def _acts(s):
        N={}
        for q,pos,rot,ax,size,pr,show,p,lg in s.acts:
            t=s.t-lg; L=Matrix.Identity(4)
            if pos: v=pos(t); L=TR((0,0,v) if np.ndim(v)==0 else tuple(v))
            if rot or size or pr:
                L=L@TR(p)
                if rot: L=L@Matrix.Rotation(math.radians(rot(t)),4,ax)
                z=1-sum(a*float(pulse(t,t0,d)) for t0,a,d in pr); k=size(t) if size else 1.; k=np.ones(3)*k; g=1/math.sqrt(max(z,.05)); L=L@Matrix.Diagonal((*(max(float(v),1e-4) for v in k*np.array([g,g,z])),1))@TR(-p)
            if show: s.show(q,(show[0] is None or t>=show[0]) and (show[1] is None or t<=show[1]))
            for o in q: N[o]=L@N[o] if o in N else L
        for o,L in sorted(N.items(),key=lambda q:deep(q[0])): o.matrix_world=s.F@L@s.live.get(o,s.base[o])
    # ---- 새로 만드는 것
    def grid(s,*a,**k): return Grid(s,*a,**k)
    def tubes(s,*a,**k): return Tubes(s,*a,**k)
    def put(s,mb,name,layer='AB',light='int',**k):
        """MB 로 만든 새 물건(앞 방 좌표). 정지 화면에는 나오지 않는다"""
        o=mb.obj(name,**k); s.clones.add(o); o.lightgroup=light; o.hide_render=True; o.matrix_world=s.F; h=Put(); h.o,h.l,h.on=o,layer,True; s.helpers.append(h); bpy.context.view_layer.update(); return o
    # ---- 재질 값
    def knob(s,N,k,v=0.): n=N.n('ShaderNodeValue'); n.outputs[0].default_value=v; s.G.setdefault(k,[]).append(n); s.G0[k]=v; return n.outputs[0]
    def turn(s,**q):
        for k,v in q.items():
            for n in s.G[k]: n.outputs[0].default_value=float(v)
    def dim(s,O,mat_,k):
        """O 의 빛나는 재질의 밝기에 값 k(정지=1)를 곱한다"""
        for m in s.own(O,mat_).values():
            T=m.node_tree; N=NT(T); v=s.knob(N,k,1.)
            for n in list(T.nodes):
                i=n.inputs.get('Emission Strength') if n.type=='BSDF_PRINCIPLED' else n.inputs.get('Strength') if n.type=='EMISSION' else None
                if i is not None: T.links.new(N.math('MULTIPLY',v,i.links[0].from_socket if i.links else i.default_value),i)
    def cut(s,O,k,coord,c=(0,0),rest=1e4,width=.0,over=False):
        """O 를 좌표 coord 가 값 k 보다 작은 데만 보이게(over=True 면 큰 데만). x·y·z·r(c 에서의 거리)·a(c 둘레 방위각 0..360) 는 그 물건이 있는 방의 층 좌표(정지 자세 기준), u·v 는 UV"""
        J={}
        for o in O: X=s.inv@o.matrix_world; J.setdefault(0 if coord in 'uv' else tuple(round(v,4) for r in X for v in r),(X,[]))[1].append(o)      # 자세가 같은 것끼리는 재질 하나를 나눠 쓴다
        for X,O_ in J.values():
            for m in s.own(O_).values():
                T=m.node_tree; N=NT(T); i,src=surf_in(T)
                if coord in 'uv': f=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]).outputs['uv'.index(coord)]
                else:
                    q=N.n('ShaderNodeTexCoord').outputs['Object']; w=lambda a:N.math('ADD',N.n('ShaderNodeVectorMath',{'operation':'DOT_PRODUCT'},i0=q,i1=tuple(X[a][:3])).outputs['Value'],X[a][3])
                    if coord in 'xyz': f=w('xyz'.index(coord))
                    else: x,y=N.math('SUBTRACT',w(0),c[0]),N.math('SUBTRACT',w(1),c[1]); f=N.math('SQRT',N.math('ADD',N.math('MULTIPLY',x,x),N.math('MULTIPLY',y,y))) if coord=='r' else N.math('FLOORED_MODULO',N.math('DEGREES',N.math('ARCTAN2',y,x)),360.)
                v=s.knob(N,k,-rest if over else rest); d=N.math('SUBTRACT',f,v) if over else N.math('SUBTRACT',v,f); a=N.n('ShaderNodeClamp',i0=N.math('ADD',N.math('DIVIDE',d,width),.5)).outputs[0] if width else N.math('GREATER_THAN',d,0.); T.links.new(N.n('ShaderNodeMixShader',i0=a,i1=N.n('ShaderNodeBsdfTransparent').outputs[0],i2=src).outputs[0],i); had=any(n.type=='GROUP' and n.node_tree and n.node_tree.name.startswith('Haze') for n in T.nodes); had and aov(T,a)
    def fallmat(s,name='mo_fall',k='flow'):
        """흘러내리는 얇은 물: UV=(옆으로 m, 아래로 m), 점 속성 q=물의 양 0..1, 값 flow 를 키우면 아래로 흐른다"""
        m=bpy.data.materials.new(name); m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); X=N.math; u=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); q=N.n('ShaderNodeAttribute',{'attribute_type':'GEOMETRY','attribute_name':'q'}).outputs['Fac']; v=X('SUBTRACT',u.outputs[1],s.knob(N,k)); xy=lambda a,b,c=0.:N.n('ShaderNodeCombineXYZ',i0=X('MULTIPLY',u.outputs[0],a),i1=X('MULTIPLY',v,b),i2=c).outputs[0]
        n=N.noise(xy(9.,1.5),1.,3,.55); f=N.noise(xy(42.,4.2,3.),1.,2,.5); h=X('ADD',X('MULTIPLY',n,.7),X('MULTIPLY',f,.3)); a=X('MULTIPLY',N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=h,i1=X('SUBTRACT',.78,X('MULTIPLY',q,.62)),i2=X('SUBTRACT',.86,X('MULTIPLY',q,.56))).outputs[0],X('GREATER_THAN',q,.01))
        b=N.n('ShaderNodeBump',Strength=.5,Distance=.02,Height=h).outputs[0]; fr=N.n('ShaderNodeLayerWeight',Blend=.32,Normal=b).outputs['Fresnel']; gl=N.n('ShaderNodeBsdfGlossy',Color=(.95,1,1,1),Roughness=.06,Normal=b); w=N.n('ShaderNodeMixShader',i0=.5,i1=N.n('ShaderNodeBsdfTranslucent',Color=(.72,.9,.93,1)).outputs[0],i2=N.n('ShaderNodeBsdfDiffuse',Color=(.72,.9,.93,1)).outputs[0]); cl=N.n('ShaderNodeBsdfTransparent',Color=(.93,.99,.99,1))
        bd=N.n('ShaderNodeMixShader',i0=X('MULTIPLY',X('POWER',f,3.),1.2),i1=cl.outputs[0],i2=w.outputs[0]); x=N.n('ShaderNodeMixShader',i0=X('MINIMUM',X('ADD',fr,.05),1),i1=bd.outputs[0],i2=gl.outputs[0]); o=N.n('ShaderNodeMixShader',i0=a,i1=N.n('ShaderNodeBsdfTransparent').outputs[0],i2=x.outputs[0]); N.n('ShaderNodeOutputMaterial',Surface=o.outputs[0]); return m
    def wetmat(s,*names,c=(0,0),dry=4.5,k='wet'):
        """물이 막 지나간 바닥 재질: 값 wetR=물 끝의 반지름, wetK=젖은 정도 0..1. c 는 그 바닥이 있는 방의 층 좌표"""
        w0=tuple(s.F@Vector((*c,0)))
        for nm in names:
            m=M.get(nm) or bpy.data.materials[nm]; T=m.node_tree; N=NT(T); X=N.math; p=T.nodes['Principled BSDF']; g=N.n('ShaderNodeVectorMath',{'operation':'SUBTRACT'},i0=N.n('ShaderNodeNewGeometry').outputs['Position'],i1=w0).outputs[0]; r=N.n('ShaderNodeVectorMath',{'operation':'LENGTH'},i0=N.n('ShaderNodeVectorMath',{'operation':'MULTIPLY'},i0=g,i1=(1,1,0)).outputs[0]).outputs['Value']; d=X('SUBTRACT',s.knob(N,k+'R',-9.),r)
            w=X('MULTIPLY',X('MULTIPLY',s.knob(N,k+'K'),X('GREATER_THAN',d,0.)),N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=d,i1=0.,i2=dry,i3=1.,i4=0.).outputs[0]); b,h=p.inputs['Base Color'],p.inputs['Roughness']
            x=b.links[0].from_socket if b.links else tuple(b.default_value); T.links.new(N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=X('MULTIPLY',w,.8),i6=x,i7=(.26,.30,.32,1)).outputs[2],b); x=h.links[0].from_socket if h.links else h.default_value; T.links.new(N.n('ShaderNodeMix',{'data_type':'FLOAT'},i0=w,i2=x,i3=.03).outputs[0],h)
    # ---- 엔진이 부르는 것
    def hull(s,p,box=None):
        """창밖과 문밖처럼 방 밖에 있는 점을 보는 눈 쪽으로 당겨 앞 방의 겉면(벽·창·천장)에 붙인다. 창틀과 창밖이 같은 순간에 바뀐다"""
        x0,x1,y0,y1,z0,z1=box or (s.X[0][0],s.X[0][1],.1,19.5,0.,3.3); e=s.eye; d=p-e; k=np.ones(p.shape[:-1])
        for a,(lo,hi) in enumerate(((x0,x1),(y0,y1),(z0,z1))): k=np.minimum(k,np.where(d[...,a]>1e-6,(hi-e[a])/np.maximum(d[...,a],1e-6),np.where(d[...,a]<-1e-6,(lo-e[a])/np.minimum(d[...,a],-1e-6),1e9)))
        return e+d*np.maximum(k,.01)[...,None]
    def ready(s):
        bpy.context.view_layer.update(); H_={h.o for h in s.helpers}; O={*s.A,*s.B,*s.far['A'],*s.far['B'],*s.base,*(o for d,o,_ in s.D)}-H_; s.hid={o:o.hide_render for o in O}; s.base=dict(sorted(s.base.items(),key=lambda q:deep(q[0])))
        hasattr(s.m,'clock') and s._rooms()
    def _rooms(s):
        """방에 원래 있는 동작을 두 방으로 가른다. 재질 값만 움직이는 보이지 않는 물체는 그 값을 쓰는 물건이 있는 방으로"""
        cam=bpy.context.scene.camera; loc=cam.location.copy(); Z=I.ANIM; V=[(m.name,n.outputs[0]) for m in bpy.data.materials if m.node_tree and m!=M['flow'] for n in m.node_tree.nodes if n.type=='VALUE']; snap=lambda:np.array([v.default_value for _,v in V]); W={}
        for o in bpy.data.objects:
            if o.type=='MESH' and o not in s.clones: x=s.center(o)[0]; [W.setdefault(q.name,[]).append(x) for q in o.data.materials if q]
        room=lambda X:{i for i,(a,b) in enumerate(s.X) if any(a<=x<=b for x in X)}
        for n in list(Z):
            o=bpy.data.objects[n]; r=room([s.center(o)[0]])
            if o.type!='MESH' or max(np.ptp(s.bounds(o),0))<.05:
                r=set(); I.ANIM={n:Z[n]}
                for i in s.I:
                    cam.location=s.F@Vector(Q.module(s.m.K).LABS[i][1]); bpy.context.view_layer.update(); I.animate(I.T0); a=snap(); d=np.zeros(len(a),bool)
                    for t in(1.3,2.9,4.6): I.animate(I.T0+t); d|=np.abs(snap()-a)>1e-6
                    I.animate(I.T0); r|=room([x for q in {V[j][0] for j in np.nonzero(d)[0]} for x in W.get(q,())])
                I.ANIM=Z; r=r or {0,1}
            for i in r: s.rooms[i][n]=Z[n]
        cam.location=loc; I.animate(I.T0); bpy.context.view_layer.update(); print('방의 동작',[len(q) for q in s.rooms],flush=True)
    def _clock(s,v):
        """방에 원래 있는 동작을 방마다 다른 시각으로 돌린다(정지 화면에서 v 초 지난 모습). 방 코드는 카메라가 그 방에 있을 때만 움직이므로 잠깐 옮겨 놓고 부른다"""
        cam=bpy.context.scene.camera; Z=I.ANIM; f=M['flow'].node_tree.nodes['TIME'].outputs[0]; f0=f.default_value
        try:
            for i,A,t in zip(s.I,s.rooms,v):
                if t: cam.location=s.F@Vector(Q.module(s.m.K).LABS[i][1]); bpy.context.view_layer.update(); I.ANIM=A; I.animate(I.T0+t)
        finally: I.ANIM=Z; f.default_value=f0
        for A,t in zip(s.rooms,v):
            for n in A if t else ():
                o=bpy.data.objects[n]
                if o in s.base: s.live[o]=s.inv@o.matrix_world
    def reset(s):
        for o,b in s.base.items():
            if o not in s.live: o.matrix_world=s.F@b
        s.turn(**s.G0); s.vis.clear()
        for h in s.helpers: h.on=isinstance(h,Put); h.on and setattr(h.o,'matrix_world',s.F)
    def follow(s):
        for a,b in s.twins:
            if b.outputs[0].default_value!=a.outputs[0].default_value: b.outputs[0].default_value=a.outputs[0].default_value
        bpy.context.view_layer.update()
        for d,o,X in s.D: d.matrix_world=X@o.matrix_world; o in s.vis and s.vis.__setitem__(d,s.vis[o])
        for h in s.helpers: h.L=s.inv@h.o.matrix_world if isinstance(h,Put) else Matrix.Identity(4)
    def layer(s,l,rest):
        def hide(o,v):
            """hide_render 를 켰다 껐다 하면 안 된다: 장면을 GPU 에 남겨 둔 채 물체가 빠지면 Cycles 의 조명 표가 어긋나 창으로 드는 빛이 엉뚱한 시간대로 간다(끝 장 바로 앞에서 창가가 어두워졌다). 물체는 두고 모든 광선에 안 보이게만 한다"""
            if s.hid.get(o): return
            if o.hide_render: o.hide_render=False
            f=s.flag.setdefault(o,[getattr(o,k) for k in VF])
            for k,q in zip(VF,f):
                q=q and not v or v and k=='visible_volume_scatter'          # 하나는 켜 두어야 장면에 남는다
                if getattr(o,k)!=q: setattr(o,k,q)
        own={h.o for h in s.helpers}
        for o in {**s.hid,**s.vis}:
            if o in own: continue
            if o in s.clones and rest: hide(o,True); continue
            hide(o,s.hid.get(o,False) or o in s.far[l] or not rest and(o in s.A and l!='A' or o in s.B and l!='B' or not s.vis.get(o,True)))
        X=s.F@TR(s.off) if l=='B' else s.F
        for h in s.helpers:
            v=rest or l not in h.l or not h.on or not s.vis.get(h.o,True); hide(h.o,v)
            if not v: h.o.matrix_world=X@h.L
# ================= 렌더
def arrays():
    """차례를 잡은 뒤에 후처리의 GPU 배열을 켠다"""
    if XP0 is None: os.environ.pop('XP',None)
    else: os.environ['XP']=XP0
    import xp as X,fx; importlib.reload(X); [setattr(q,k,getattr(X,k)) for q in(W4,fx) for k in('xp','ON','to','back')]; W4.LUM=X.to(np.asarray(W4.LUM)); return X
class Turn:
    """GPU 차례. take 는 try.gpu(True) 로 잡고, 같은 프로세스가 놓았다 다시 잡을 때는 처음 받은 GPU 만 기다린다"""
    f=None; g=None
    def take(s):
        if s.f or CPU: return
        t=time.time()
        if s.g is None: f=TRY.gpu(True); getattr(f,'ensure',int)(); s.g=int(os.environ['CUDA_VISIBLE_DEVICES']); s.f=f; arrays()
        else:
            import fcntl; w=f'/dev/shm/kei_want_{os.getpid()}'
            while True:
                if s.g==1 and TRY.final(): sys.exit(75)          # 1 번이 최종 렌더 전용이 되었다: 물러나면 all 이 다시 띄운다
                if not any(time.time()-os.path.getmtime(q)<5 for q in glob.glob('/dev/shm/kei_first_*') if os.path.exists(q)):
                    f=open(f'/dev/shm/kei_gpu{s.g}.lock','w')
                    try: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB); s.f=f; os.path.exists(w) and os.remove(w); break
                    except OSError: f.close()
                open(w,'w').close(); time.sleep(.5)
        s.t0=time.time(); print('GPU',s.g,'기다린 시간',round(s.t0-t),'초',flush=True)
    def give(s):
        if s.f: s.f.close(); s.f=None; W4.ON and W4.xp.get_default_memory_pool().free_all_blocks()
TURN=Turn()
HOOK=('setup','pose','dist','front','clock','late','wipe','layers','ease','cam','light','SOFT_EDGE','WET','DEPTH','FPS','I1','BACK','SHUTTER')          # 안무 파일에서 찾는 이름
def nargs(f): return len(inspect.signature(f).parameters)
class Run:
    def __init__(s,name,back=False,build=True):
        t=time.time(); s.name=name; s.back=back; s.m=m=importlib.import_module(name); [delattr(m,q) for q in HOOK if q in m.__dict__ and q in globals() and m.__dict__[q] is globals()[q]]; build and indoor.scene(m.K); s.C=C=Ctx(m,back); s.sc=bpy.context.scene; s.cam=s.sc.camera; i0,i1=C.I; La,Lb=(Q.module(m.K).LABS[q] for q in(i0,i1)); s.key=f'{m.K}_leg{min(i0,i1)}'+('_r' if back or i0>i1 else ''); s.dir=f'{OUT}/{s.key}'
        print('장면',round(time.time()-t,1),'초',flush=True); C.window(); s.cam.location=C.F@Vector(La[1]); I.animate(I.T0); bpy.context.view_layer.update()
        for q in bpy.data.materials:
            if q.node_tree and not q.name.startswith('dome_'):
                p=[n for n in q.node_tree.nodes if n.type=='BSDF_PRINCIPLED' and n.inputs['Alpha'].links]
                if any(n.type=='BSDF_TRANSPARENT' for n in q.node_tree.nodes): aov(q.node_tree)
                elif p and any(n.type=='GROUP' and n.node_tree and n.node_tree.name=='Haze' for n in q.node_tree.nodes): aov(q.node_tree,p[0].inputs['Alpha'].links[0].from_socket)
        hasattr(m,'setup') and m.setup(C); C.ready(); s.a=(Vector(La[1]),Vector(La[2]),La[3]); s.b=(Vector(Lb[1])-C.off,Vector(Lb[2])-C.off,Lb[3]); s.fps=getattr(m,'FPS',24); s.sec=m.SEC; s.K=None
        if back: s.K=getattr(m,'BACK',None) or Keys((0,0),(m.SEC*.85,1,LIN)); s.sec=s.K.k[-1][0]
        s.N=round(s.sec*s.fps); s.tmp=f'/dev/shm/kei_mo_{os.getpid()}'; s.looks=os.environ.get('LOOK','').split(',') if os.environ.get('LOOK') else None; s.d=getattr(m,'dist',None); s.f=getattr(m,'front',None); s.w=getattr(m,'SOFT_EDGE',.06); print(f'준비 {time.time()-t:.1f}초, {s.key} {s.N+1}장({s.sec:.2f}초), 물체 {len(bpy.data.objects)}, A 겹만 {len(C.A)} B 겹만 {len(C.B)}, 시간표 {len(C.acts)}',flush=True)
    def side(s,p,u,l,pa=None):
        """(0..1, 거리 m 또는 None)"""
        g=s.d or s.f; n=nargs(g); v=np.asarray(g(p,u) if n==2 else g(p,u,l) if n==3 else g(p,u,l,p if pa is None else pa),'f4'); return (soft(v,s.w).astype('f4'),v) if s.d else (np.clip(v,0,1),None)
    def layers(s,u):
        if u<=0 or u>=1: return 'A' if u<=0 else 'B'
        if hasattr(s.m,'layers'): return s.m.layers(u)
        f=s.cam.data.lens/s.cam.data.sensor_width; x,y=np.meshgrid((np.linspace(0,1,65)-.5)/f,(.5-np.linspace(0,1,37))*9/16/f); D=np.stack([x,y,-np.ones_like(x)],-1); D/=np.linalg.norm(D,axis=-1,keepdims=True); X=np.array(s.C.inv@s.cam.matrix_world); D=D@X[:3,:3].T; P=(X[:3,3]+D[None]*np.geomspace(.6,60,40)[:,None,None,None]).astype('f4'); P=P[(P[...,2]>-.05)&(P[...,2]<3.7)&(P[...,1]>-3)][None]
        try: v=s.side(P,u,'B')[0]; return 'A' if v.max()<=0 else 'B' if v.min()>=1 else 'AB'
        except Exception as e: print('겹 가리기 생략',type(e).__name__,e); return 'AB'
    def where(s,P,off,w,h):
        q=np.squeeze(P['dist']).astype('f4'); q=np.where((q<=0)|~np.isfinite(q),60.,np.minimum(q,60.)); f=s.cam.data.lens/s.cam.data.sensor_width; x=((np.arange(w)+.5)/w-.5)/f; y=(.5-(np.arange(h)+.5)/h)*h/w/f; D=np.stack([np.broadcast_to(x,(h,w)),np.broadcast_to(y[:,None],(h,w)),np.full((h,w),-1.)],-1); D/=np.linalg.norm(D,axis=-1,keepdims=True); X=np.array(s.C.inv@s.cam.matrix_world); return (D@X[:3,:3].T*q[...,None]+X[:3,3]-np.array(off)).astype('f4'),q
    def frame(s,j,w,h):
        m,C=s.m,s.C; T=j/s.fps; u=min(max(j/s.N if s.K is None else 1-float(s.K(T)),0.),1.); u=(u if s.K is None else 1-round(j/s.N)) if j in(0,s.N) else min(max(u,1e-5),1-1e-5); rest=u<=0 or u>=1; C.u,C.t,C.now=u,u*m.SEC,T; e=getattr(m,'ease',smooth)(u); a,b=s.a,s.b; L=[a[0].lerp(b[0],e),a[1].lerp(b[1],e),a[2]+(b[2]-a[2])*e]
        if hasattr(m,'cam') and not rest: L=m.cam(C,u,L)
        def aim(off): W4.aim(tuple(C.F@(L[0]+off)),tuple(C.F@(L[1]+off)),L[2],2.2); bpy.context.view_layer.update()
        C.eye=np.array(L[0]); C.live.clear(); I.animate(I.T0); not rest and hasattr(m,'clock') and C._clock(m.clock(C,u)); C.reset(); aim(Vector((0,0,0)))
        if not rest: C._acts(); hasattr(m,'pose') and m.pose(C,u)
        C.follow(); need=s.layers(u); R={}; s.tt=[]; O0=Vector((0,0,0)); X=[o for o in m.late(C,u) if o is not None] if not rest and 'B' in need and hasattr(m,'late') else []; [C.vis.setdefault(o,True) for o in X]
        for l in need.replace('B','NB') if X else need:
            off=O0 if l=='A' else C.off; v=dict(C.vis); l=='N' and C.show(X,False); C.layer('B' if l=='N' else l,rest); C.vis=v; aim(off); f=f'{s.tmp}{l}.exr'; s.sc.render.filepath=f; t=time.time(); bpy.ops.render.render(write_still=True); s.tt.append(round(time.time()-t,1)); P=W4.readexr(f); os.remove(f); R[l]=(P,*s.where(P,off,w,h))
        s.need=''.join(R)
        if len(R)==1: return R[need][0]
        def mix(Pa,Pb,k): return {q:(Pa[q]*(1-g)+v*g if q in Pa else v) for q,v in Pb.items() for g in(k[...,None] if v.ndim==3 else k,)}
        def over(b):
            if 'A' not in R: P,p,_=R[b]; return P,p,p,np.ones(p.shape[:2],'f4'),None,s.side(p,u,'B')[1]
            (Pa,pa,da),(Pb,pb,db)=R['A'],R[b]; (sa,ga),(sb,gb)=s.side(pa,u,'A'),s.side(pb,u,'B',pa); e0,e1=getattr(m,'DEPTH',(.05,.25)); k=(sb*(1-(1-sa)*S(e0,e1,db-da))).astype('f4'); return mix(Pa,Pb,k),pa,pb,k,ga,gb
        P,pa,pb,k,ga,gb=over('B')
        if X: P=mix(over('N')[0],P,np.clip(np.asarray(m.wipe(R['B'][1],u)),0,1).astype('f4'))
        if getattr(m,'WET',None) and ga is not None: z=k>.5; wet(P,np.where(z[...,None],pb,pa),np.where(z,gb,ga),u,**m.WET)
        if hasattr(m,'light'): m.light(P,pa*(1-k[...,None])+pb*k[...,None],k,u)
        return P
    def engine(s,w,spp):
        os.environ['FULL']='1'; W4.engine((w,w*9//16),spp,7 if w>=900 else 5,3); s.sc.cycles.seed=0; s.sc.render.threads_mode='FIXED'; s.sc.render.threads=int(os.environ.get('THREADS','6'))
        if CPU: s.sc.cycles.device='CPU'
        if w<900: s.sc.render.use_simplify=True; s.sc.cycles.texture_limit_render='2048'
    def drop(s):
        """GPU 에 올려 둔 장면을 내린다"""
        r=s.sc.render; r.use_persistent_data=False; r.resolution_x,r.resolution_y=16,16; s.sc.cycles.samples=1; r.filepath=s.tmp+'d.exr'
        try: bpy.ops.render.render(write_still=False)
        except RuntimeError: pass
    def shoot(s,J,w,spp,looks,d,part=0,skip=False):
        """J 장들을 그린다. 색 보정과 저장은 다음 장을 렌더하는 동안 뒤에서 한다. part 장마다 기다리는 작업이 있으면 차례를 비켜 준다. 다른 프로세스가 맡은 장은 건너뛴다"""
        from concurrent.futures import ThreadPoolExecutor
        os.makedirs(d,exist_ok=True); h=w*9//16; ok=lambda j:all(os.path.exists(f'{d}/{j:04d}_{l}.jpg') for l in looks); J=[j for j in J if not(skip and ok(j))]; F=[]; n=full=0; fresh=True
        def save(P,j):
            np.random.seed(7)
            for l in looks: f=f'{d}/{j:04d}_{l}'; W4.develop(P,'in',l).save(f+'.part',format='JPEG',quality=94,subsampling=0); os.replace(f+'.part',f+'.jpg')
            os.path.exists(b_(j)) and os.remove(b_(j))
        b_=lambda j:f'{d}/{j:04d}.busy'
        def busy(j):
            try: q=int(open(b_(j)).read() or 0); return q!=os.getpid() and os.path.exists(f'/proc/{q}') and time.time()-os.path.getmtime(b_(j))<1800
            except (OSError,ValueError): return False
        with ThreadPoolExecutor(1) as ex:
            try:
                while J:
                    j=J.pop(0)
                    if skip and(ok(j) or busy(j)): continue
                    if fresh or not(TURN.f or CPU): TURN.take(); s.engine(w,spp); n=0; fresh=False
                    if skip: open(b_(j),'w').write(str(os.getpid()))
                    n+=1; last=not J or part and n>=part and TRY.wanted(); s.sc.render.use_persistent_data=not last; t=time.time()      # 놓기 직전 장은 장면을 GPU 에 남기지 않는다
                    try: P=s.frame(j,w,h); full=0
                    except RuntimeError as e:
                        if 'memory' not in str(e).lower(): raise
                        full+=1; s.drop(); TURN.give(); fresh=True; J.insert(0,j); os.path.exists(b_(j)) and os.remove(b_(j)); print(s.key,j,'GPU 메모리가 모자라다. 차례를 놓고 기다렸다 다시 한다',full,flush=True)
                        if full>5: [f.result() for f in F]; sys.exit(75)
                        time.sleep(15*full); continue
                    while sum(not f.done() for f in F)>1: time.sleep(.1)
                    F.append(ex.submit(save,P,j)); print(s.key,j,'/',s.N,s.need,round(time.time()-t,1),s.tt,flush=True)
                    if last: [f.result() for f in F]; F=[]; TURN.give(); J and time.sleep(2)
                [f.result() for f in F]
            finally: TURN.give()
def load(f): return Image.open(f).convert('RGB')
def sheet(F,out,c=3,w=None,text=None):
    im=[load(f) if isinstance(f,str) else f for f in F]; W,H_=im[0].size; w=w or W; h=round(H_*w/W); Z=Image.new('RGB',(c*(w+4),(len(im)+c-1)//c*(h+4))); D=ImageDraw.Draw(Z)
    for i,q in enumerate(im):
        x,y=i%c*(w+4),i//c*(h+4); Z.paste(q if q.size==(w,h) else q.resize((w,h),Image.LANCZOS),(x,y))
        if text: D.rectangle([x,y,x+7*len(text[i])+6,y+14],fill='#000'); D.text((x+3,y+2),text[i],fill='#fff')
    Z.save(out,quality=90); print('그림',out,flush=True)
def diffs(F):
    a=None; o=[]
    for f in F: b=np.asarray(load(f).resize((320,180),Image.BOX),'f4'); a is None or o.append(float(np.abs(b-a).mean())); a=b
    return np.array(o)
def chart(v,J,fps,out,title):
    """앞뒤 장의 평균 차이(0..255). 이웃보다 크게 튀는 곳에 표시"""
    n=len(v); med=np.array([np.median(v[max(0,i-3):i+4]) for i in range(n)]); bad=[i for i in range(n) if v[i]>max(2.2*med[i],med[i]+2.5)]; bw=max(6,min(24,1300//n)); W,H_=bw*n+110,320; Z=Image.new('RGB',(W,H_),'#ffffff'); D=ImageDraw.Draw(Z); top=max(float(v.max())*1.15,1); y=lambda q:270-q/top*215
    step=next(q for q in(1,2,5,10,20,50,100) if top/q<=5)
    for q in np.arange(0,top,step): D.line([60,y(q),W-30,y(q)],fill='#e4e4e4'); D.text((28,y(q)-6),f'{q:g}',fill='#666666')
    for i,q in enumerate(v): x=60+i*bw; D.rectangle([x,y(q),x+bw-3,270],fill='#dc3c3d' if i in bad else '#257de0')
    for i in bad: x=60+i*bw; D.text((max(x-8,60),y(v[i])-14),f'! {J[i]}-{J[i+1]}',fill='#191919')
    for i in range(0,n,max(1,round(60/bw))): D.text((60+i*bw,276),f'{J[i]}',fill='#666666'); D.text((60+i*bw,290),f'{J[i]/fps:.2f}s',fill='#666666')
    D.text((60,10),title,fill='#191919'); Z.save(out,quality=92); print('그림',out,'튀는 곳',[f'{J[i]}-{J[i+1]}({v[i]:.1f})' for i in bad] or '없음',flush=True); return bad
def still(K,i,l,size): return np.asarray(load(f'{MEDIA}/{l}/{K}_{i}.jpg').resize(size,Image.LANCZOS),'f4')
def low(a,s):
    """넓은 범위의 밝기만(400 너비에서 s 픽셀로 흐리게)"""
    b=np.stack([np.asarray(Image.fromarray(a[...,c].astype('f4')).resize((400,225),Image.BOX)) for c in range(3)],-1); r=math.ceil(3*s); k=np.exp(-.5*(np.arange(-r,r+1)/s)**2).astype('f4'); k/=k.sum()
    for x in(0,1): q=np.pad(b,[(r,r) if i==x else (0,0) for i in range(3)],'edge'); b=sum(w*np.take(q,range(i,i+b.shape[x]),x) for i,w in enumerate(k))
    return np.stack([np.asarray(Image.fromarray(b[...,c]).resize(a.shape[1::-1],Image.BICUBIC)) for c in range(3)],-1)
def match(a,b):
    """(평균 차이, 밝기 차이, 넓은 범위에서 가장 크게 다른 곳) 0..255"""
    q=np.abs(low(a-b,3)).max(-1); return round(float(np.abs(a-b).mean()),2),round(float(a.mean()-b.mean()),2),round(float(np.percentile(q,99.5)),1)
# ================= 명령
def ends(s): i0,i1=s.C.I; return (i1,i0) if s.back else (i0,i1)
def mode_prev(s,n=9,w=640):
    d=s.dir+'/prev'; f=os.environ.get('FRAMES'); J=sorted({q for a in f.split(',') for q in(range(int(a.split('-')[0]),int(a.split('-')[-1])+1))}) if f else sorted({round(s.N*i/(n-1)) for i in range(n)}); looks=s.looks or ['day']; s.shoot(J,w,int(os.environ.get('SPP',16)),looks,d); [sheet([f'{d}/{j:04d}_{l}.jpg' for j in J],f'{d}/sheet'+('' if l==looks[0] else '_'+l)+'.jpeg',3 if len(J)>4 else 2,text=[f'{j} {j/s.fps:.2f}s' for j in J]) for l in looks]
def mode_strip(s,step=1,_=0):
    d=s.dir+'/strip'; shutil.rmtree(d,ignore_errors=True); J=sorted({*range(0,s.N+1,step),s.N}); l=(s.looks or ['day'])[0]; s.shoot(J,240 if CPU else 480,int(os.environ.get('SPP',10)),[l],d); F=[f'{d}/{j:04d}_{l}.jpg' for j in J]; q=max(1,math.ceil(len(J)/42)); G=J[::q]; sheet([f'{d}/{j:04d}_{l}.jpg' for j in G],d+'/sheet.jpeg',6,320,[f'{j} {j/s.fps:.2f}s' for j in G]); movie(F,d+'/strip.mp4',s.fps/step); len(F)>2 and chart(diffs(F),J,s.fps,d+'/diff.jpeg',f'{s.key}  mean difference between neighbouring frames (0-255)')
def movie(F,out,fps):
    L=out+'.txt'; open(L,'w').write(''.join(f"file '{f}'\nduration {1/fps:.5f}\n" for f in F)+f"file '{F[-1]}'\n"); subprocess.run(['ffmpeg','-y','-loglevel','error','-threads','4','-f','concat','-safe','0','-i',L,'-vf',f'fps={max(fps,12):g},crop=trunc(iw/2)*2:trunc(ih/2)*2','-c:v','libx264','-pix_fmt','yuv420p','-crf','18',out],check=True); os.remove(L); print('영상',out,flush=True)
def mode_check(s,w=960,_=0):
    d=s.dir+'/check'; looks=s.looks or ['day','night']; J=[0,1,s.N-1,s.N]; s.shoot(J,w,int(os.environ.get('SPP',48)),looks,d); r=[]; T=[]
    for l in looks:
        A=[np.asarray(load(f'{d}/{j:04d}_{l}.jpg'),'f4') for j in J]; E_=[still(s.m.K,i,l,(w,w*9//16)) for i in ends(s)]
        for nm,a,b in(('첫 장 : 정지 화면',A[0],E_[0]),('끝 장 : 정지 화면',A[3],E_[1]),('첫 장 : 둘째 장',A[1],A[0]),('끝 장 : 그 앞 장',A[2],A[3])): v=match(a,b); print(f'  {l:5s} {nm}  평균 차이 {v[0]}, 밝기 {v[1]:+}, 가장 다른 곳 {v[2]}','' if v[0]<5 and v[2]<14 else ' ← 눈에 띈다. 그림을 볼 것',flush=True); r+=[Image.fromarray(a.astype('u1')),Image.fromarray(np.clip(np.abs(low(a-b,1))*5,0,255).astype('u1'))]; T+=[l+' '+{'첫 장 : 정':'first','끝 장 : 정':'last','첫 장 : 둘':'second','끝 장 : 그':'before last'}[nm[:7]],'difference x5']
    sheet(r,d+'/sheet.jpeg',4,480,T)
def stamp(s):
    """안무와 엔진 설정이 바뀌면 전에 그린 장을 쓰지 않는다(설명과 빈칸은 따지지 않는다)"""
    h=hashlib.md5()
    for n in sorted({s.name,*(q for q in sys.modules if q.startswith('morph_') and getattr(sys.modules[q],'__file__',None))}): h.update(ast.dump(ast.parse(open(sys.modules[n].__file__).read())).encode())
    h.update(str((s.back,s.N,os.environ.get('SPP'))).encode()); return h.hexdigest()
def mode_seq(s,w=1600,_=0):
    d=s.dir+'/seq'; f=d+'/stamp.txt'; k=stamp(s)
    if os.path.exists(f) and open(f).read()!=k and not os.environ.get('KEEP'): q=f'{s.dir}/old_seq_{time.strftime("%H%M%S")}'; os.rename(d,q); print('안무가 바뀌어 처음부터 그린다. 전 장은',q,flush=True)
    os.makedirs(d,exist_ok=True); open(f,'w').write(k); json.dump(dict(K=s.m.K,ends=ends(s),N=s.N,fps=s.fps,sec=s.sec,key=s.key,shutter=getattr(s.m,'SHUTTER',.5)),open(s.dir+'/info.json','w')); s.shoot(list(range(s.N+1)),w,int(os.environ.get('SPP',28)),W4.LOOKN,d,part=8,skip=True); n=sum(os.path.exists(f'{d}/{j:04d}_{l}.jpg') for j in range(s.N+1) for l in W4.LOOKN)
    if n<4*(s.N+1): print('남은 장이 있다',n,'/',4*(s.N+1),flush=True); sys.exit(75)
def seam(d,o,q):
    """첫 장과 끝 장이 페이지의 정지 화면과 같은 밝기로 이어지게 넓은 범위의 밝기만 맞춘다(가운데로 갈수록 0). 많이 다르면(±25% 넘게) 손대지 않고 알린다"""
    from concurrent.futures import ThreadPoolExecutor
    os.makedirs(o,exist_ok=True); N=q['N']; rd=lambda f:np.asarray(load(f),'f4')
    def look(l):
        G=[]
        for j,i in((0,q['ends'][0]),(N,q['ends'][1])):
            a=rd(f'{d}/{j:04d}_{l}.jpg'); b=still(q['K'],i,l,a.shape[1::-1]); v=match(a,b); g=(low((b/255)**2.2,28)+.006)/(low((a/255)**2.2,28)+.006); z=float(np.percentile(np.abs(np.log(g)),99)); okay=z<math.log(1.35) and v[0]<14; print(f'  {l:5s}','첫 장' if j==0 else '끝 장','정지 화면과 평균 차이',v[0],'밝기',v[1],'가장 다른 곳',v[2],'' if okay else ' ← 너무 달라 맞추지 않았다. check 를 볼 것',flush=True); G.append(np.clip(g,.75,1.33) if okay else None)
        for j in range(N+1):
            f,p=f'{d}/{j:04d}_{l}.jpg',f'{o}/{j:04d}_{l}.jpg'; W=(1-s1(0,.3,j/N),s1(.7,1,j/N)); g=1.
            for k,x in zip(W,G):
                if x is not None and k>.002: g=g*(1+(x-1)*k)
            if np.ndim(g)==0: shutil.copyfile(f,p)
            else: Image.fromarray((np.clip((rd(f)/255)**2.2*g,0,1)**(1/2.2)*255+.5).astype('u1')).save(p,quality=95,subsampling=0)
    with ThreadPoolExecutor(4) as e: list(e.map(look,W4.LOOKN))
def shutter48(d,o,sh,looks,M_=5):
    """이미 48 fps 로 그린 장: 셔터가 열린 동안의 움직임만 겹친다"""
    import between as BT,torch; dev='cuda' if torch.cuda.is_available() else 'cpu'; m=BT.net(dev)
    with torch.inference_mode():
        for l in looks:
            F=sorted(glob.glob(f'{d}/[0-9]*_{l}.jpg')); N=len(F)-1; C={}
            def fr(i):
                if i not in C: [C.pop(q) for q in list(C) if q<i-2]; a=torch.from_numpy(np.asarray(load(F[i])).copy()).to(dev).permute(2,0,1)[None].float()/255; h,w=a.shape[2:]; C[i]=(torch.nn.functional.pad(a,(0,-w%64,0,-h%64),'replicate'),h,w)
                return C[i]
            for k in range(N+1):
                p=f'{o}/{k:04d}_{l}.jpg'
                if k in(0,N): shutil.copyfile(F[k],p); continue
                g=min(1.,k/3,(N-k)/3)*sh; acc=0
                for q in range(M_): t=min(max(k+(q/(M_-1)-.5)*g,0),N); i=min(int(t),N-1); f=t-i; (a,h,w),(b,_,_)=fr(i),fr(i+1); x=a if f<.02 else b if f>.98 else m(torch.cat([a,b],1),f,[16,8,4,2,1]); acc=acc+x.clamp(0,1)[...,:h,:w]**2.2/M_
                Image.fromarray((acc**(1/2.2)*255+.5)[0].permute(1,2,0).byte().cpu().numpy()).save(p,quality=94,subsampling=0)
            print(l,N+1,'장',flush=True)
def finish(D):
    """seq 가 끝난 폴더 D → 밝기 맞춤 → blur → OUT/out/<키>_leg<번호>/ (다 되었을 때 한꺼번에 놓인다)"""
    q=json.load(open(D+'/info.json')); a,b=D+'/seq',D+'/fix'; shutil.rmtree(b,ignore_errors=True); seam(a,b,q); o=f'{OUT}/out/{q["key"]}'; w=f'{OUT}/out/.{q["key"]}.part'; shutil.rmtree(w,ignore_errors=True); os.makedirs(w)
    f=None if CPU else TRY.gpu(True); f and(getattr(f,'ensure',int)(),print('GPU',os.environ['CUDA_VISIBLE_DEVICES'],flush=True))
    if q['fps']==24: import blur; blur.main(b,w,q['shutter'],tuple(W4.LOOKN)); n=2*q['N']+1
    else: shutter48(b,w,q['shutter'],W4.LOOKN); n=q['N']+1
    f and f.close(); z=Image.open(f'{w}/0000_day.jpg').size; least=z[0]*z[1]/160; bad=[p for p in(f'{w}/{k:04d}_{l}.jpg' for k in range(n) for l in W4.LOOKN) if not os.path.exists(p) or os.path.getsize(p)<least or Image.open(p).size!=z]; assert not bad,('빠진 장',len(bad),bad[:3])
    if os.path.exists(o): os.makedirs(OUT+'/out_old',exist_ok=True); os.rename(o,f'{OUT}/out_old/{q["key"]}_{time.strftime("%m%d_%H%M%S")}')
    os.rename(w,o); shutil.rmtree(b,ignore_errors=True); F=[f'{o}/{k:04d}_day.jpg' for k in range(n)]; movie(F,D+'/final_day.mp4',48); chart(diffs(F),list(range(n)),48,D+'/final_diff.jpeg',f'{q["key"]}  final 48 fps, mean difference between neighbouring frames (0-255)'); print('다 됨',o,n,'장 x 4',flush=True)
def go(name,mode,arg,back,build=True):
    s=Run(name,back,build); a=[int(q) for q in arg if q.isdigit()]; dict(prev=mode_prev,strip=mode_strip,check=mode_check,seq=mode_seq)[mode](s,*a[:2]); return s
def clean():
    """다음 프로세스에 넘길 환경(이 프로세스가 바꾼 것은 되돌린다)"""
    e={k:v for k,v in os.environ.items() if k not in('XP','CUDA_VISIBLE_DEVICES')}; XP0 and e.update(XP=XP0); return e
def serve(name,D):
    """장면을 미리 만들어 둔 프로세스 하나가 늘 기다린다. 명령을 받으면 그것이 렌더하고 끝나며(GPU 메모리와 차례가 모두 풀린다), 그동안 다음 것이 장면을 만들어 둔다"""
    os.makedirs(D,exist_ok=True); new=lambda:subprocess.Popen([sys.executable,'-u',__file__,name,'wait',D],env=clean()); t=time.time(); run=None; w=new(); bad=0; print('명령을 기다린다',D,flush=True)
    try:
        while not os.path.exists(D+'/stop') and(run or time.time()-t<600):
            if run and run.poll() is not None: [os.replace(f,f[:-4]+'.done') for f in glob.glob(D+'/*.run')]; run=None; t=time.time()
            if run is None and any(open(f).read().split()[:1]==[str(w.pid)] for f in glob.glob(D+'/*.run')): run,w,bad=w,new(),0
            elif w.poll() is not None:
                bad+=1; w=new() if bad<3 else sys.exit('장면을 만들다 거듭 멈췄다')
            time.sleep(.3)
    finally: [q.poll() is None and q.kill() for q in(w,run) if q]
def wait(name,D):
    K=next(ast.literal_eval(v) for q in ast.parse(open(f'{H}/{name}.py').read()).body if isinstance(q,ast.Assign) for n,v in(zip(q.targets[0].elts,q.value.elts) if isinstance(q.targets[0],ast.Tuple) and isinstance(q.value,ast.Tuple) else [(q.targets[0],q.value)]) if isinstance(n,ast.Name) and n.id=='K'); pp=os.getppid(); t=time.time(); indoor.scene(K); print('장면 준비됨',round(time.time()-t),'초',flush=True)
    while os.getppid()==pp:
        for f in [] if glob.glob(D+'/*.run') else sorted(glob.glob(D+'/*.cmd'))[:1]:
            a=open(f).read().split(); r=f[:-4]+'.run'; open(r,'w').write(' '.join([str(os.getpid()),*a])); os.remove(f); h=os.open(f[:-4]+'.log',os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o644); os.dup2(h,1); os.dup2(h,2); t=time.time()
            try: go(name,a[0],[q for q in a[1:] if q!='back'],'back' in a,False)
            except Exception: traceback.print_exc()
            print('끝',round(time.time()-t),'초',flush=True); return
        time.sleep(.3)
def main():
    a=sys.argv[1:]; back='back' in a; a=[q for q in a if q!='back']; os.nice(max(0,10-os.nice(0)))
    if len(a)<2: print(__doc__); return
    if a[0] in('prev','strip','check','seq','all','serve'): a[0],a[1]=a[1],a[0]
    name,mode=a[0].removesuffix('.py'),a[1]
    if mode in('serve','wait'): return globals()[mode](name,a[2])
    if mode=='finish': return finish(a[2])
    if mode!='all': go(name,mode,a[2:],back); return
    call=lambda *q:subprocess.run([sys.executable,'-u',__file__,name,*q],env=clean()).returncode; bad=0
    while (r:=call('seq',*(['back'] if back else []),*a[2:])):
        bad+=r!=75; print('seq 다시',r,flush=True)
        if bad>15: sys.exit('seq 가 거듭 멈췄다')
        time.sleep(20 if r==75 else 25)
    m=importlib.import_module(name); i0,i1=m.I0,getattr(m,'I1',m.I0+1); D=f'{OUT}/{m.K}_leg{min(i0,i1)}'+('_r' if back or i0>i1 else '')
    for _ in range(12):
        if not(r:=call('finish',D)): return
        print('마무리 다시',r,flush=True); time.sleep(10)
    sys.exit(1)
if __name__=='__main__': main()
