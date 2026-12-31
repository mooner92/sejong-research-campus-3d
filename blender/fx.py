"""후처리: 공기 중 빛(높이 안개·해 쪽 산란·빛줄기), 발광 번짐, 색보정. 모두 해상도와 무관하게 같은 모양"""
import numpy as np, math, bpy
from xp import xp,ON,to,back
A3=lambda *a:np.array(a,'f4')
X3=lambda *a:xp.array(a,'f4')
_R={}
def rays(sh):
    """화소별 시선 방향(월드). 같은 카메라면 다시 계산하지 않는다"""
    h,w=sh; c=bpy.context.scene.camera; mw=np.array(c.matrix_world.to_3x3(),'f4'); key=(h,w,c.data.type,c.data.lens,mw.tobytes())
    if _R.get('k')==key: return _R['v']
    m=xp.asarray(mw)
    if c.data.type=='PANO':
        A,E=xp.meshgrid(-((xp.arange(w)+.5)/w-.5)*2*math.pi,(.5-(xp.arange(h)+.5)/h)*math.pi); v=xp.stack([xp.cos(A)*xp.cos(E),xp.sin(A)*xp.cos(E),xp.sin(E)],-1).astype('f4')
    else:
        t=18/c.data.lens; X,Y=xp.meshgrid(((xp.arange(w,dtype='f4')+.5)/w*2-1)*t,(1-(xp.arange(h,dtype='f4')+.5)/h*2)*t*h/w); d=X[...,None]*m[:,0]+Y[...,None]*m[:,1]-m[:,2]; v=(d/xp.linalg.norm(d,axis=-1,keepdims=True)).astype('f4')
    _R.update(k=key,v=v); return v
def sundir(el,az): e,a=math.radians(el),math.radians(az); return A3(math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e))
def sm(x,a,b): t=xp.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def air(c,P,g,k,hc,sun):
    """hc: 화소 방위의 지평선 색(조명 가중치 포함)"""
    if 'dist' not in P: return c
    d=xp.squeeze(P['dist']); z=xp.squeeze(P['alt']); d3=xp.max(xp.stack([xp.roll(d,i,0) for i in(-2,-1,0,1,2)]),0); d=xp.where((d<10500)&(d3>16000),d3,d); geo=(d>.5); zc=float(bpy.context.scene.camera.location.z); z0=-20.; H=g.get('fogh',40.)
    dz=xp.where(xp.abs(z-zc)<.5,.5,z-zc); tau=d*H*(xp.exp(-(zc-z0)/H)-xp.exp(-xp.maximum(z-z0,0)/H))/dz; f=(1-xp.exp(-xp.clip(tau,0,None)*g.get('fog',0)/1000.))*geo
    if k=='night': L=c.max(-1,keepdims=True); q=xp.squeeze(P['dist']); e=xp.min(xp.stack([xp.roll(q,(i,j),(0,1)) for i in(-2,-1,0,1,2) for j in(-2,0,2)]),0)<=.5; c=xp.where(e[...,None],c/(1+L/.30),c)      # 달무리가 해처럼 타지 않게
    col=hc
    if sun is not None: ph=xp.clip(rays(d.shape)@to(sun),0,1)**10; col=hc*(1+.9*ph[...,None])+to(np.asarray(g['w'].get('sun_'+k,0),'f4'))*(ph*g.get('sca',0))[...,None]
    c=c*(1-f[...,None])+col*f[...,None]
    e=(sm(d,3800,10500)*geo*g.get('far',0))[...,None]; c=c*(1-e)+hc*e
    el=xp.arcsin(xp.clip(rays(d.shape)[...,2],-1,1)); e=((1-sm(el,-.004,.045))*(~geo)*g.get('far',0))[...,None]; return c*(1-e)+hc*e      # 하늘 아래쪽도 같은 색으로 이어 지평선 이음선을 없앤다
def box(a,r,ax):
    n=a.shape[ax]; p=xp.concatenate([xp.repeat(a.take([0],ax),r,ax),a,xp.repeat(a.take([n-1],ax),r,ax)],ax); c=xp.concatenate([xp.zeros_like(a.take([0],ax)),xp.cumsum(p,ax,dtype='f4' if not ON else 'f8')],ax); return ((c.take(range(2*r+1,2*r+1+n),ax)-c.take(range(n),ax))/(2*r+1)).astype('f4')
def soft(a,r):
    for _ in range(3): a=box(box(a,r,0),r,1)
    return a
def down(c,W=400):
    h,w,_=c.shape; q=max(1,w//W); hh,ww=h//q,w//q; return c[:hh*q,:ww*q].reshape(hh,q,ww,q,3).mean((1,3))
def _cub(n,m):
    """길이 n → m 으로 늘리는 4점 보간 계수"""
    p=(np.arange(m)+.5)*n/m-.5; i=np.floor(p).astype(int); t=(p-i).astype('f4'); a=-.5
    W=np.stack([a*(t**3-2*t**2+t),(a+2)*t**3-(a+3)*t**2+1,-(a+2)*t**3+(2*a+3)*t**2-a*t,-a*(t**3-t**2)],-1); return to(np.clip(i[:,None]+np.arange(-1,3),0,n-1)),to(W.astype('f4'))
def up(s,h,w):
    i,W=_cub(s.shape[0],h); s=sum(s[i[:,q]]*W[:,q,None,None] for q in range(4)); i,W=_cub(s.shape[1],w); return sum(s[:,i[:,q]]*W[:,q,None] for q in range(4))
def bloom(c,g):
    """밝은 곳만 네 가지 크기로 번지게. 넓게 번질수록 살짝 따뜻하게"""
    h,w,_=c.shape; L=c.max(-1,keepdims=True); s=down(xp.minimum(c*xp.clip((L-.9)/xp.maximum(L,1e-4),0,1),14)); k=s.shape[1]/400; o=0; l=s.mean(-1,keepdims=True); s=(s*.62+l*.38)*X3(1.12,.96,.86)
    for r,a,t in((1,.42,X3(1,1,1)),(3,.30,X3(1.02,1,.97)),(9,.20,X3(1.06,.99,.92)),(24,.14,X3(1.1,.97,.88))): o=o+soft(s,max(1,int(round(r*k))))*a*t
    return c+up(o,h,w)*g.get('bloom',.25)
def shafts(c,P,g,k,sun):
    """해 쪽으로 뻗는 빛줄기: 하늘이 보이는 부분을 해 방향으로 끌어 흐린다"""
    a=g.get('ray',0); cam=bpy.context.scene.camera
    if not a or sun is None or 'dist' not in P or cam.data.type=='PANO': return c
    m=np.array(cam.matrix_world.to_3x3(),'f4'); fw=float(-m[:,2]@sun); v=min(max((fw-.25)/.35,0.),1.)
    if v<=0: return c
    h,w,_=c.shape; t=18/cam.data.lens; sx=(float(m[:,0]@sun)/fw/t+1)/2; sy=(1-float(m[:,1]@sun)/fw/(t*h/w))/2
    sky=(xp.squeeze(P['dist'])<=.5).astype('f4')[...,None]; s=down(xp.minimum(c,3)*sky,320); hh,ww,_=s.shape; Y,X=xp.mgrid[0:hh,0:ww].astype('f4'); u,q=(X+.5)/ww,(Y+.5)/hh; o=0; N=36; W=0
    for i in range(N):
        f=i/N*.8; b=.965**i; xi=xp.clip(((u+(sx-u)*f)*ww).astype(int),0,ww-1); yi=xp.clip(((q+(sy-q)*f)*hh).astype(int),0,hh-1); o=o+s[yi,xi]*b; W+=b
    r=xp.hypot((u-sx)*w/h,q-sy); o=soft(o/W,1)*xp.exp(-(r/1.15)**2)[...,None]; return c+up(o,h,w)*a*v
def grade(x,g):
    """출력 직전(0..1): 초록을 자연스러운 올리브로, 그림자·밝은 곳 색 분리"""
    q=g.get('olive',0)
    if q: n=xp.clip(x[...,1]-xp.maximum(x[...,0],x[...,2]),0,1); x=x.copy(); x[...,0]+=n*.42*q; x[...,1]-=n*.20*q; x[...,2]+=n*.10*q
    t=g.get('tone')
    if t is not None: l=(x@X3(.2126,.7152,.0722))[...,None]; t=to(t); x=x+(1-l)**2*t[0]*xp.minimum(l*6,1)+l**2*t[1]*(1-l)*2
    return x
