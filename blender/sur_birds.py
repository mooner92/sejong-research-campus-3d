"""날아가는 새.  build() 로 놓고 animate(t) 로 움직인다
===============================================================================
[쓰는 법]
  import sur_birds; sur_birds.build()    # campus.build() 뒤에 부른다(조명 그룹과 안개 노드를 스스로 붙인다). ext_shoot.py 만 부른다
  sur_birds.animate(t)                   # t: clips.CLOCK 의 이어진 시각(초). home=0 에서 시작해 비행 다섯 개를 지나 city 까지 한 번에 흐른다
  sur_birds.animate(None)                # 모두 접어 둔다(이웃 연구원 정지 화면 등)
[무리] FLOCKS: 비행마다 한 무리. 시작과 끝 시각, 길(월드 좌표 점들), 마릿수, 종. 그 시각 밖에서는 접혀 있다
[종] egret 중대백로(날개 편 길이 1.5 m, 1초에 두 번 남짓 날갯짓. 금강가에서 초여름에 흔하다), magpie 까치(57 cm, 까만 머리와 흰 배, 긴 꼬리)
[모양] 몸은 관 하나, 날개는 깃털을 한 장씩 놓는다: 첫째날개깃 10, 둘째날개깃과 셋째날개깃, 그 위아래 덮깃. 어깨·팔꿈치·손목 세 마디가 접히고 펴지며,
  내려칠 때는 활짝 펴고 끝이 위로 휘고, 올릴 때는 손목을 접어 끝이 늦게 따라온다. 마리마다 박자와 활공하는 때가 다르다
[자리 맞추기] show.py 처럼 clips.cam 으로 화면에 비춰 보고 정한다. where(t) 가 마리마다의 월드 자리와 방향을 준다
==============================================================================="""
from lib import *
D2=math.radians; sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)); mixf=lambda a,b,u:a+(b-a)*u
# ---------------------------------------------------------------- 종. 길이 m, 각도 도
SP={
 'egret':dict(sh=(.03,.052,.030),bone=(.150,.185,.135),prim=[.235,.250,.264,.278,.290,.300,.306,.303,.288,.255],pw=(.034,.023),sec=[.232,.232,.234,.236,.238,.240,.243,.246,.248,.248,.246,.243],sw=.030,ter=[.240,.236,.228,.216,.200],arm=(.105,.050),hz=2.35,amp=37.,mid=9.,speed=11.5,
   body=[(-.250,.004,.010,.008),(-.215,.003,.026,.022),(-.150,.000,.047,.046),(-.070,-.004,.062,.066),(.010,-.008,.066,.074),(.070,-.016,.058,.078),(.115,-.024,.045,.074),(.152,-.024,.034,.060),(.185,-.010,.027,.042),(.215,.008,.0225,.029),(.248,.017,.0225,.0235),(.278,.018,.0180,.0185),(.300,.015,.0110,.0115),(.312,.0135,.0085,.0090),(.360,.010,.0058,.0062),(.415,.005,.0016,.0018)],
   bill=.300,tail=[(-.205,.118,a,.021) for a in(-17,-11,-5.5,0,5.5,11,17)],legs=(-.190,-.575)),
 'magpie':dict(sh=(.015,.026,.014),bone=(.048,.058,.046),prim=[.098,.104,.110,.116,.121,.124,.124,.119,.106,.080],pw=(.0165,.0105),sec=[.094]*9,sw=.0145,ter=[.092,.088,.082,.074],arm=(.042,.020),hz=4.6,amp=40.,mid=8.,speed=9.,
   body=[(-.105,.004,.006,.006),(-.090,.003,.016,.015),(-.055,.000,.030,.031),(-.015,-.002,.036,.040),(.025,-.002,.034,.038),(.055,.002,.027,.030),(.078,.008,.0215,.0235),(.098,.012,.0205,.0215),(.116,.011,.0150,.0155),(.126,.008,.0080,.0088),(.140,.006,.0052,.0062),(.160,.002,.0012,.0014)],
   bill=.118,tail=[(-.085,L,a,.0125) for L,a in((.150,-9),(.185,-6),(.215,-3.5),(.240,-1.2),(.240,1.2),(.215,3.5),(.185,6),(.150,9))],legs=None)}
UU=np.array([0,.18,.42,.66,.86,1.]); WU=np.array([.42,.80,1.,.98,.70,.16])         # 깃털 한 장의 마디와 폭
def feather(P,d,w,n,L,W,cur,tw=.012,wu=WU):
    """깃털들: P 붙는 곳, d 뻗는 쪽, w 옆, n 위(모두 k×3), 길이 L, 반폭 W, 휨 cur → (k,18,3)"""
    k=len(P); L=np.broadcast_to(L,(k,))[:,None]; W=np.broadcast_to(W,(k,))[:,None]; cur=np.broadcast_to(cur,(k,))[:,None]; c=P[:,None]+d[:,None]*(L*UU)[...,None]+n[:,None]*(cur*L*UU**2)[...,None]; h=(W*wu)[...,None]
    return np.stack([c-w[:,None]*h+n[:,None]*h*tw,c,c+w[:,None]*h-n[:,None]*h*tw],2).reshape(k,18,3)
FF=np.array([(3*i+j,3*i+j+1,3*i+j+4,3*i+j+3) for i in range(5) for j in(0,1)])
def tube(S,n=14):
    """몸: (x, z, 옆 반지름, 위아래 반지름) 마디를 이은 관"""
    from numpy import interp
    S=np.array(S); u=np.linspace(0,len(S)-1,(len(S)-1)*3+1); q=np.arange(len(S)); C_=[]
    for j in range(4):                                                     # 마디 사이를 부드럽게
        y=S[:,j]; g=np.gradient(y); i=np.minimum(u.astype(int),len(S)-2); x=u-i; C_.append((2*x**3-3*x*x+1)*y[i]+(x**3-2*x*x+x)*g[i]+(3*x*x-2*x**3)*y[i+1]+(x**3-x*x)*g[i+1])
    X,Z,A,B=C_; A,B=np.maximum(A,.0008),np.maximum(B,.0008); a=np.linspace(0,2*np.pi,n,False); V=np.stack([np.repeat(X[:,None],n,1),A[:,None]*np.cos(a),Z[:,None]+B[:,None]*np.sin(a)],2); m=len(X)
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m-1) for j in range(n)]; return V.reshape(-1,3),np.array(F),np.repeat(X,n),np.tile(np.sin(a),m)
def pose(sp,p,g):
    """날갯짓 단계 p(0 맨 위, .5 맨 아래), 활공 비중 g → 마디의 각도"""
    A=sp['amp']*(1-g); q=2*math.pi*p; up=max(0.,-math.sin(q-.12))**1.2*(1-g); dn=max(0.,math.sin(q-.05))*(1-g); m=sp['mid']*(1-.35*g)
    f1=m+A*math.cos(q); f2=m*.6+A*math.cos(q-.25)-20*up+2*dn; f3=m*.35+A*1.06*math.cos(q-.62)-30*up+7*dn; e=.10+.66*up+.05*g
    return dict(f=(f1,f2,f3),a=(mixf(12,36,e),mixf(-13,-40,e),mixf(6,40,e)),tw=(3*dn-3*up+2,9*dn-8*up+2,17*dn-15*up+2),cur=.035+.11*dn-.05*up+.045*g,e=e)
def wing(sp,p,g):
    """왼쪽 날개의 정점들. 순서는 언제나 같다"""
    q=pose(sp,p,g); R=np.radians; S=np.array(sp['sh']); f,a,tw=(R(np.array(q[k])) for k in('f','a','tw')); lat=lambda x:np.stack([0*x,np.cos(x),np.sin(x)],-1); nor=lambda x:np.stack([0*x,-np.sin(x),np.cos(x)],-1); X=np.array([1.,0,0])
    J=[S]
    for L,al,fi in zip(sp['bone'],a,f): J.append(J[-1]+L*(math.cos(al)*lat(fi)-math.sin(al)*X))
    J=np.array(J)
    def fr(fi,t,th):                                                       # 깃털마다의 틀: 뻗는 쪽, 옆, 위
        l,n=lat(fi),nor(fi); b=-X*np.cos(t)[:,None]+n*np.sin(t)[:,None]; c,s=np.cos(th)[:,None],np.sin(th)[:,None]; d=l*c+b*s; w=-l*s+b*c; return d,-w,np.cross(d,-w)*-1
    O=[]; np_,ns,nt_=len(sp['prim']),len(sp['sec']),len(sp['ter']); u=(np.arange(np_)+.6)/np_
    Pp=J[2]+(J[3]-J[2])*u[:,None]; tp=mixf(R(82.),a[2]+R(7.),(np.arange(np_)/(np_-1))**.86); fp=mixf(.5*f[1]+.5*f[2],f[2],np.minimum(u*2.2,1)); wp=mixf(tw[1],tw[2],u)
    v=(np.arange(ns)+.5)/ns; Ps=J[2]+(J[1]-J[2])*v[:,None]; ts=mixf(R(83.),R(91.),v); fs=mixf(.5*f[1]+.5*f[2],.5*f[0]+.5*f[1],v); ws=mixf(tw[1],tw[0],v)
    x=(np.arange(nt_)+.5)/nt_; Pt=J[1]+(J[0]-J[1])*x[:,None]; tt=mixf(R(91.),R(97.),x); ft=mixf(.5*f[0]+.5*f[1],f[0],x); wt=mixf(tw[0],0,x)
    P=np.concatenate([Pp,Ps,Pt]); th,fi,t=np.concatenate([tp,ts,tt]),np.concatenate([fp,fs,ft]),np.concatenate([wp,ws,wt]); L=np.array([*sp['prim'],*sp['sec'],*sp['ter']]); W=np.concatenate([mixf(sp['pw'][0],sp['pw'][1],np.arange(np_)/(np_-1)),np.full(ns+nt_,sp['sw'])]); cur=np.concatenate([q['cur']*mixf(.55,1.,u),np.full(ns,.03+q['cur']*.35),np.full(nt_,.0)])-.045*np.r_[np.zeros(np_),np.ones(ns+nt_)]
    d,w,n=fr(fi,t,th); e=sp['sw']*.075; O.append(feather(P,d,w,n,L,W,cur))
    for k,z,s in((.52,1,1.05),(.30,2,1.1),(.46,-1,1.05)): O.append(feather(P+n*e*z*(1.6 if z>0 else 1.2),d,w,n,L*k,W*s,cur*.4-.03*np.sign(z)))      # 큰덮깃, 가운데덮깃, 아래덮깃
    # 앞쪽 팔: 어깨에서 손끝까지 두께가 있는 면(날개 앞막)
    c0,c1=sp['arm']; m=13; s_=np.linspace(0,1,m); K=np.array([J[0]+X*c0*.10,.5*(J[0]+J[2])+.0*X+(.5*(J[0]+J[2])-J[1])*.0,J[2]+X*c0*.12,J[3]+X*c1*.02]); uK=np.array([0,.45,.72,1.]); Lp=np.stack([np.interp(s_,uK,K[:,i]) for i in range(3)],1); Lp[1:-1]=.25*Lp[:-2]+.5*Lp[1:-1]+.25*Lp[2:]
    fa=np.interp(s_,(0,.36,.72,1),(f[0],.5*f[0]+.5*f[1],.5*f[1]+.5*f[2],f[2])); ta=np.interp(s_,(0,.4,.8,1),(0,tw[0],tw[1],tw[2])); l,nn=lat(fa),nor(fa); bk=-X*np.cos(ta)[:,None]+nn*np.sin(ta)[:,None]; bk=bk*.96+l*np.interp(s_,(0,.72,1),(0,.10,.55))[:,None]
    ch=np.interp(s_,(0,.35,.72,.9,1),(c0*1.5,c0*1.35,c0*.95,c1*1.1,c1*.35))[:,None]; th_=ch*np.interp(s_,(0,.7,1),(.15,.12,.07))[:,None]; xs=(0,.06,.20,.45,.75,1.); hu=(0,.42,.80,1.,.72,.35); hl=(0,-.30,-.42,-.30,-.10,.12)
    G=np.stack([Lp+bk*ch*a_+nn*th_*b_ for a_,b_ in zip(xs,hu)]+[Lp+bk*ch*a_+nn*th_*b_ for a_,b_ in zip(xs[1:],hl[1:])],1); O=[q_.reshape(-1,3) for q_ in O]+[G.reshape(-1,3)]; return np.concatenate(O)
def grid(m,kk): return [(i*kk+a,(i+1)*kk+a,(i+1)*kk+b,i*kk+b) for i in range(m-1) for a,b in((0,1),(1,2),(2,3),(3,4),(4,5),(0,6),(6,7),(7,8),(8,9),(9,10))]
class Shape:
    """종마다 한 번 만드는 변하지 않는 것: 면, 색, 얇은 정도, 몸통 정점"""
    def __init__(s,k):
        sp=s.sp=SP[k]; s.k=k; n=len(sp['prim'])+len(sp['sec'])+len(sp['ter']); np_=len(sp['prim']); ns=len(sp['sec']); B,BF,bx,bs=tube(sp['body']); V=[B]; F=[BF.tolist()]; C_=[]; T=[]; eg=k=='egret'
        wh=np.array([.86,.86,.835]); bk=np.array([.013,.013,.016]); c=np.tile(wh,(len(B),1)) if eg else np.tile(bk,(len(B),1)); b0=sp['bill']
        if eg: m=bx>b0; c[m]=(.62,.36,.05); m=(bx>b0+.075); c[m]=(.22,.13,.04); e=(np.abs(bx-(b0-.030))<.0065)&(np.abs(bs-.22)<.2); c[e]=(.10,.09,.04)
        else: m=(bx<.030)&(bx>-.075)&(bs<.30); c[m]=(.80,.80,.78); m=bx>b0; c[m]=(.02,.02,.022)
        C_.append(c); T.append(np.zeros(len(B)))
        def strips(Q,col,thin):
            o=sum(map(len,V)); q=Q.reshape(-1,3); V.append(q); F.append([tuple(int(i) for i in f+o+18*j) for j in range(len(Q)) for f in FF]); C_.append(np.repeat(np.reshape(col,(-1,3)) if np.size(col)>3 else np.tile(col,(len(Q),1)),18,0)); T.append(np.full(len(q),thin))
        X=np.array([1.,0,0]); Y=np.array([0,1.,0]); Z=np.array([0,0,1.]); t=sp['tail']; an=np.radians([q[2] for q in t]); d=np.stack([-np.cos(an),np.sin(an),0*an],1); w=np.stack([np.sin(an),np.cos(an),0*an],1); P=np.stack([[q[0] for q in t],[q[2]*.0004 for q in t],[.004-abs(q[2])*.0002 for q in t]],1)
        strips(feather(P,d,w,np.tile(Z,(len(t),1)),np.array([q[1] for q in t]),np.array([q[3] for q in t]),-.03),wh if eg else np.array([.012,.020,.030]),.30 if eg else .02)
        if sp['legs']:                                                     # 뒤로 뻗은 다리와 모은 발가락
            for y in(-.017,.019):
                x0,x1=sp['legs']; L=[(x0,-.012,.0085,.0085),(x0-.09,-.014,.0062,.0062),(x0-.20,-.012,.0060,.0062),(x0-.205,-.012,.0072,.0074),(x0-.215,-.012,.0052,.0054),(x1+.09,-.022,.0046,.0050),(x1+.07,-.024,.0080,.0056),(x1,-.034,.0030,.0022)]; v,f,_,_=tube([q for q in L[::-1]],7); v=v+Y*y*(1.+.6*(v[:,:1]<x1+.07)); o=sum(map(len,V)); V.append(v); F.append((f+o).tolist()); C_.append(np.tile((.020,.019,.017),(len(v),1))); T.append(np.zeros(len(v)))
        s.B=np.concatenate(V); s.nb=len(s.B); w0=wing(sp,.25,0); nf=n*4; s.nw=len(w0); f1=[f+18*j for j in range(nf) for f in FF]; f2=np.array(grid(13,11))+18*nf; WF=np.concatenate([np.array(f1),f2])
        F.append((WF+s.nb).tolist()); F.append((WF[:,::-1]+s.nb+s.nw).tolist()); s.F=np.concatenate([np.array(f) for f in F])
        r=np.random.RandomState(5); cw=np.zeros((s.nw,3)); tw=np.zeros(s.nw)
        def fc(layer,j):                                                   # 깃털 색: 백로는 흰색에 아주 옅은 차이, 까치는 푸른 광택의 검은색과 첫째날개깃·어깨의 흰색
            if eg: return wh*(1-.05*r.rand())*(1,.996,.985)
            if layer==0 and j<np_: return np.array([.74,.74,.72]) if 1<=j<=8 else bk
            if layer in(1,2) and j>=np_+ns-1: return np.array([.78,.78,.76])
            return np.array([.012,.022,.045])
        for l in range(4):
            for j in range(n):
                a=(l*n+j)*18; cw[a:a+18]=fc(l,j); tw[a:a+18]=.42 if eg and l==0 else .22 if eg else .10
                if not eg and l==0 and 1<=j<=8: cw[a+15:a+18]=bk; cw[a:a+3]=bk
                if eg and l==0: cw[a+1:a+18:3]*=.90                       # 깃대
        cw[nf*18:]=wh if eg else bk; tw[nf*18:]=.04; s.C=np.concatenate([*C_,cw,cw]); s.T=np.concatenate([*T,tw,tw])
    def verts(s,p,g):
        w=wing(s.sp,p,g); m=w*np.array([1,-1,1]); return np.concatenate([s.B,w,m])
def material(k):
    n='bird_'+k
    if n in M: return M[n]
    m=mat(n,'#ffffff',.62,spec=.28); N,p=nt(m); L=N.t.links.new; a=lambda q,t='GEOMETRY':N.n('ShaderNodeAttribute',{'attribute_type':t,'attribute_name':q}); c=a('bcol').outputs[0]; L(c,p.inputs['Base Color']); p.inputs['Sheen Weight'].default_value=.08; p.inputs['Sheen Roughness'].default_value=.5
    if k=='magpie': p.inputs['Roughness'].default_value=.36; p.inputs['Specular IOR Level'].default_value=.6
    tr=N.n('ShaderNodeBsdfTranslucent',Color=c); x=N.n('ShaderNodeMixShader',i0=a('thin').outputs[2],i1=p.outputs[0],i2=tr.outputs[0]); o=[q for q in N.t.nodes if q.type=='OUTPUT_MATERIAL'][0]; L(x.outputs[0],o.inputs[0]); return m
# ---------------------------------------------------------------- 무리의 길
S3=lambda s,t,z:np.array([*st(s,t),z])
# 시각은 clips.CLOCK(비행을 이어 붙인 초). path: 고르게 나는 길의 점들, 앞에서 뒤로. spread: 대형의 (앞뒤, 옆, 위아래) 간격 m
FLOCKS=[]
class Flock:
    def __init__(s,sp,n,t0,t1,path,ref,seed,spread=(2.6,1.9,.75),speed=None,vee=.55,size=1.):
        s.sp,s.n,s.t0,s.t1=sp,n,t0,t1; P=np.array(path,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; s.u=np.linspace(0,L[-1],400); X=np.stack([np.interp(s.u,L,P[:,i]) for i in range(3)],1); k=np.exp(-np.arange(-60,61)**2/(2*26.**2)); k/=k.sum(); s.X=np.stack([np.convolve(np.pad(X[:,i],60,'reflect',reflect_type='odd'),k,'valid') for i in range(3)],1)
        s.u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.X,axis=0),axis=1))]; s.v=speed or SP[sp]['speed']; s.at=s.u[int(np.argmin(np.linalg.norm(s.X-P[ref[1]],axis=1)))]-(ref[0]-t0)*s.v; r=s.r=np.random.RandomState(seed); a,b,c=spread; O=[]; i=0
        while len(O)<n:                                                    # 느슨한 빗금 대형: 앞 새의 비스듬한 뒤쪽에 선다. 한쪽 줄이 더 길고 자리마다 흐트러진다
            sd=1 if (i%3) else -1; row=sum(1 for q in O if q[3]==sd)+1; O.append((0,0,0,0) if not i else (-a*row*(1+r.uniform(-.28,.34)),sd*row*b*vee*(1+r.uniform(-.3,.3))*(1.25 if sd>0 else 1.)+r.uniform(-.5,.5)*b,r.uniform(-1,1)*c+.10*row*c,sd)); i+=1
        s.O=np.array(O)[:,:3]; sp_=SP[sp]; gap=2.75*sp_['bone'][1]/.185
        for _ in range(200):                                               # 날개가 서로 닿지 않게 벌린다(흔들리며 날아도 날개 편 길이보다 멀다)
            d=s.O[:,None]-s.O[None]; q=np.linalg.norm(d,axis=2)+np.eye(n)*99; m=np.maximum(gap-q,0)
            if m.max()<.01: break
            s.O+=(d/q[...,None]*m[...,None]*.25).sum(1)
        s.O-=s.O.mean(0); s.hz=sp_['hz']*(1+r.uniform(-.09,.09,n)); s.ph=r.rand(n)+np.arange(n)*.13; s.gp=r.rand(n)*2*math.pi; s.gw=2*math.pi/r.uniform(2.6,4.4,n); s.sz=size*r.uniform(.94,1.05,n); s.w=r.uniform(.5,1.25,(n,3)); s.wp=r.rand(n,3)*6.28
    def center(s,t):
        d=s.at+(t-s.t0)*s.v; f=lambda x:np.array([np.interp(x,s.u,s.X[:,i]) for i in range(3)]); e=s.u[-1]; p=f(np.clip(d,0,e)); h=f(np.clip(d+1.5,1.5,e))-f(np.clip(d-1.5,0,e-1.5)); h/=np.linalg.norm(h)+1e-9; return p+h*(d-np.clip(d,0,e)),h
    def loc(s,i,t):
        c,h=s.center(t+s.O[i,0]/s.v); y=np.array([-h[1],h[0],0.]); y/=np.linalg.norm(y); w=np.sin(t*s.w[i]*1.1+s.wp[i])*np.array([.35,.45,.22])*SP[s.sp]['bone'][1]/.185; return c+y*(s.O[i,1]+w[1])+np.array([0,0,1.])*(s.O[i,2]+w[2])+h*w[0]
    def state(s,i,t):
        """마리 i 의 자리, 방향 행렬, 날갯짓 단계, 활공 비중"""
        e=.04; a,b,c=s.loc(i,t-e),s.loc(i,t),s.loc(i,t+e); v=(c-a)/(2*e); acc=(c-2*b+a)/(e*e); f=v/np.linalg.norm(v); side=np.array([-f[1],f[0],0]); side/=np.linalg.norm(side); la=float(acc@side); roll=-math.atan2(la,9.8)*1.0
        g=float(sm((math.sin(t*s.gw[i]+s.gp[i])-.30)/.40)); p=(t*s.hz[i]+s.ph[i])%1.; b=b+np.array([0,0,1.])*(.030*s.sz[i]*SP[s.sp]['bone'][1]/.185*-math.cos(2*math.pi*(p-.14))*(1-g))
        X=Vector(f); Y=Vector(side); Z=X.cross(Y); R=Matrix((X,Y,Z)).transposed().to_4x4()@Matrix.Rotation(roll,4,'X')@Matrix.Rotation(math.radians(-2.5*(1-g)-1.),4,'Y'); return b,R,p,g
def clock():
    """멈춤 지점마다의 시각(초). 비행 다섯 개를 이어 붙인 것이라 정지 화면과 앞뒤 비행의 새·사람·차가 끊기지 않는다"""
    import clips as C; o={}; t=0.
    for a,b,T in C.TOUR: o.setdefault(a,t); t+=int(round(T*24))/24; o[b]=t
    return o
def flocks():
    """비행마다 보이는 무리. (s,t,z) 길과, 몇 초에 몇 번째 점을 지나는지(ref)"""
    k=clock(); A,B_,C_,D_,E=(k[q] for q in('A','B','C','D','city')); P=lambda *q:[S3(*x) for x in q]; F=[]
    # 1) home → A: 카메라 앞 45 m 를 가로질러 강 쪽으로. 카메라가 밑으로 지나가며 화면 위로 빠진다
    F.append(Flock('egret',13,-1.,2.2,P((-141,8,51),(-129,39,51.8),(-114,64,53),(-88,100,56)),(0.,1),3,spread=(2.5,2.4,.8)))
    # 2) A → B 와 B → C 의 앞부분: A동 앞에서 잔디 위를 지나 B동 앞으로
    F.append(Flock('egret',13,-1.,6.6,P((-66,-14,24),(-54,12,24),(-41,37,24),(-32,54.5,24.5),(-20,71,26.5),(6,79,30),(45,78,34)),(A,2),11,spread=(2.5,2.1,.8)))
    # 3) B → C 의 뒷부분과 C → D, D → city 의 앞부분: A동 옆벽을 따라 인공 지반 위로 와서 정원을 건너간다
    F.append(Flock('egret',13,B_-.2,D_+2.2,P((20,27,31),(64,29,30.5),(88,34,30),(102,43,29.5),(112,61,30.5),(125,74,32),(146,81,35),(176,96,40),(205,118,45)),(C_,3),23,spread=(2.6,2.2,.85)))
    # 4) D → city: 높은 하늘에서 카메라 아래를 지나간다
    F.append(Flock('egret',13,D_+1.6,E+1.5,P((-444,494,328),(-456,452,329.5),(-460,438.5,330),(-466,422,331),(-481,381,333)),(E-.6,2),37,spread=(3.,2.5,1.)))
    return F
_SH={}; ACT=[]; FOLD=Matrix.Translation((0,0,-400))@Matrix.Scale(1e-4,4)
def build():
    """무리마다 새 물체를 만든다. 조명 그룹이 이미 정해진 장면이면 그에 맞춰 붙인다"""
    ACT.clear(); _SH.clear(); _CARD.clear(); vl=bpy.context.view_layer; hz=bpy.data.node_groups.get('Haze'); F=flocks()
    for i,f in enumerate(F):
        if f.sp not in _SH: _SH[f.sp]=Shape(f.sp)
        s=_SH[f.sp]; m=material(f.sp); B=[]
        if hz and not any(n.type=='GROUP' and n.node_tree==hz for n in m.node_tree.nodes): m.node_tree.nodes.new('ShaderNodeGroup').node_tree=hz
        for j in range(f.n):
            me=bpy.data.meshes.new(f'bird_{i}_{j}'); me.from_pydata(s.verts(.25,0).tolist(),[],s.F.tolist()); me.materials.append(m); me.polygons.foreach_set('use_smooth',np.ones(len(s.F),bool)); c=me.attributes.new('bcol','FLOAT_COLOR','POINT'); q=np.ones((len(s.C),4),'f4'); q[:,:3]=s.C; c.data.foreach_set('color',q.ravel()); a=me.attributes.new('thin','FLOAT','POINT'); a.data.foreach_set('value',s.T.astype('f4'))
            o=bpy.data.objects.new(me.name,me); bpy.context.scene.collection.objects.link(o); o['b']='birds'; o['k']='bird'; o['lg']='int'
            if len(vl.lightgroups): o.lightgroup='int'
            o.matrix_world=FOLD; B.append(o)
        ACT.append((f,s,B))
    print('새',sum(len(b) for _,_,b in ACT),'마리, 무리',len(ACT),'면',sum(len(s.F)*len(b) for _,s,b in ACT),flush=True)
def where(t):
    """시각 t 에 나와 있는 새들: (무리 번호, 마리 번호, 자리, 방향 행렬, 단계, 활공)"""
    return [(i,j,*f.state(j,t)) for i,(f,_,B) in enumerate(ACT) if t is not None and f.t0<=t<=f.t1 for j in range(f.n)]
_CARD={}
def cards(T,NP=32,NG=4):
    """비행용: 장마다의 시각 T → 나와 있는 새마다 (장마다의 (모양 이름, 자리), 모양 이름 → 메시, 물체). 날갯짓은 NP 단계, 활공 비중은 NG 단계로 나눠 새들이 메시를 함께 쓴다"""
    out=[]
    for i,(f,s,B) in enumerate(ACT):
        if not any(f.t0<=t<=f.t1 for t in T): continue
        def mesh(k,s=s,src=B[0].data):
            if k not in _CARD: me=_CARD[k]=src.copy(); me.vertices.foreach_set('co',s.verts(k[1]/NP,k[2]/NG).astype('f4').ravel()); me.update()
            return _CARD[k]
        for j,o in enumerate(B):
            R=[]
            for t in T:
                if not f.t0<=t<=f.t1: R.append(((f.sp,0,NG),FOLD)); continue
                p,Rm,ph,g=f.state(j,t); g=round(g*NG); R.append(((f.sp,0 if g==NG else round(ph*NP)%NP,g),Matrix.Translation(p)@Rm@Matrix.Scale(float(f.sz[j]),4)))
            out.append((R,mesh,o))
    return out
_LAST={}
def animate(t):
    """이어진 시각 t 초의 모습. 나와 있지 않은 무리는 한 번만 접는다"""
    on=set()
    for i,j,p,R,ph,g in where(t):
        f,s,B=ACT[i]; o=B[j]; on.add(o.name); o.data.vertices.foreach_set('co',s.verts(ph,g).astype('f4').ravel()); o.data.update(); o.matrix_world=Matrix.Translation(p)@R@Matrix.Scale(float(f.sz[j]),4); _LAST[o.name]=1
    for _,_,B in ACT:
        for o in B:
            if o.name not in on and _LAST.pop(o.name,0): o.matrix_world=FOLD
