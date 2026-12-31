"""청년농지원(EPIS_1) → 반려문화(EPIS_2): 꽃이 지고 땅의 단면이 내려앉아 잔디 언덕이 되고, 그 앞을 두른 나무 띠가 떨어져 나와 개와 사람의 윤곽으로 휜다
알뿌리가 뿌리와 줄기를 거두고(방에 원래 있는 동작), 흙의 켜가 바닥으로 내려간다. 위에 있던 풀밭이 낮은 언덕으로 내려앉으며 앞으로 흘러 둥근 테두리까지 퍼진다
→ 데크 앞을 두르던 나무 띠 두 가닥이 떨어져, 납작하게 붙어 있던 두 겹이 벌어지며 하나는 사람, 하나는 개의 윤곽으로 휘고 일어선다 → 개가 앞발을 들어 손바닥에 얹고 붉은 줄이 이어진다
→ 하늘막은 온 길로 걷히고 그 뒤의 구릉 벽이 드러난다. 바닥은 벽돌이 한 줄씩 거두어지며 바뀌고, 발자국이 언덕까지 찍힌다
  python morph2.py morph_epis_leg1 strip"""
from morph2 import *
import inst_epis as EP
K='EPIS'; I0=1; SEC=2.7; OFF=(18.,0.); SOFT_EDGE=.05; pi=math.pi
HC=np.array(EP.HC); HR=EP.HR; HS0,HS1,HB0=EP.HS0,EP.HS1,EP.HB0; SWAP=2.58
KA=Keys((0,0),(1.02,3.74,bez(.34,.62))); KD=Keys((1.55,8.75),(2.56,11.85,bez(.40,.45)),(2.7,12.))
clock=lambda C,u:(float(KA(u*SEC)),float(KD(u*SEC))-12.)
LG=.14
SK=Keys((.16,0),(1.12,1,bez(.46,.42)))                                                                 # 땅이 내려앉은 정도
EG=Keys((.62,0),(1.56,1,bez(.42,.36)))                                                                 # 풀밭의 앞선이 새 테두리로
PHI=Keys((.86,326),(2.14,236,bez(.40,.55)))                                                           # 하늘막이 걷히는 방위각
RF=Keys((.42,-.1),(1.75,13.5,bez(.42,.60)))                                                           # 바닥: 단면이 있던 줄에서 방 쪽으로 온 거리
L_=lambda s:np.clip((np.asarray(s,'f8')-HS0)/(HS1-HS0),0,1); ls=lambda s,t:SK(t-LG*(1-L_(s)))
htop=lambda s:np.asarray(EP.htop(s)); arc=lambda s,y:np.stack([HC[0]+(HR-y)*np.sin(np.asarray(s)/HR),HC[1]-(HR-y)*np.cos(np.asarray(s)/HR)],-1)
def unbend(v): dx,dy=v[:,0]-HC[0],HC[1]-v[:,1]; return np.arctan2(dx,dy)*HR,HR-np.hypot(dx,dy)
# ================= 앞선: 단면의 줄 → 새 테두리. 둘 다 안쪽 끝에서 앞으로, 화면 밖을 돌아 닫힌다
def _edge():
    B=EP.dg_edge()-np.array([18.,0]); n=len(B); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(B,axis=0),axis=1))]; i=int(np.argmin(np.hypot(B[:,0]-21.95,B[:,1]-6.10)))
    a=arc(np.linspace(HS1,HS0,200),0*np.linspace(0,1,200)-.02); A1=np.concatenate([[(36.2,11.05)],a]); A2=np.array([a[-1],(18.4,7.2),(18.3,3.0),(20.5,.6),(36.2,.4)]); la=lambda P:np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    def at(P,q): s=la(P); return np.stack([np.interp(q*s[-1],s,P[:,k]) for k in(0,1)],-1)
    return B,np.concatenate([at(A1,l[:i]/l[i]),at(A2,(l[i:]-l[i])/(l[-1]-l[i]))])
EB,EA=_edge(); DE=EA-EB
def ground(x,y): return EP.dg_ground(x+18.,y,np.maximum(sdist(x,y),0))
def sdist(x,y): return EP.dg_sd(x+18.,y,EP.dg_edge()[::2])
def near(x,y,E=EB):
    i=np.zeros(len(x),int); d=np.full(len(x),1e9)
    for k,(a,b) in enumerate(E): q=(x-a)**2+(y-b)**2; m=q<d; d[m]=q[m]; i[m]=k
    return i,np.sqrt(d)
def hA(P):
    """앞 방 풀밭의 높이"""
    s,y=unbend(P); return htop(s)+EP.hrise(np.minimum(y,0)),s
# ================= 경계
def wedge(p,t):
    """하늘막과 천 살이 걷히고 난 쪽(m): 언덕 중심 둘레로 안쪽 끝부터"""
    dx,dy=p[...,0]-HC[0],p[...,1]-HC[1]; r=np.hypot(dx,dy); a=np.degrees(np.arctan2(dy,dx))%360; w=np.radians(a-float(PHI(t))-np.clip((r-10.)*8,0,5.65))*np.maximum(r,1.); return np.where((a<20)|(a>345),9.,w)
def side(p,t):
    x,y,z=p[...,0],p[...,1],p[...,2]; r=np.hypot(x-HC[0],y-HC[1]); R=float(RF(t)); R=np.floor(R/.122)*.122+.122*np.clip((R/.122%1)*2.2,0,1) if R>0 else R; return np.where(z<.16,R-np.abs(HR-.02-r),wedge(p,t))
def same(p,t):
    """두 겹에 똑같이 있는 것(풀밭, 나무 띠, 나무): 빛만 옮겨 간다"""
    x,y,z=p[...,0],p[...,1],p[...,2]; r=np.hypot(x-HC[0],y-HC[1]); m=(z>.025)&(z<1.75)&(y<11.2)&(r<14.9)&(r>10.); i=np.nonzero(m); o=np.zeros(x.shape,bool)
    if len(i[0]): q=np.stack([x[i],y[i]],-1); E=(EB+DE*(1-float(EG(t))))[::3]; h,s=hA(q); d=ls(s,t); g=np.where(unbend(q)[1]<.05,h*(1-d),0.)+.95*d; o[i]=(EP.dg_sd(q[:,0],q[:,1],E)>-.06)&(z[i]<g+.22)
    q=np.stack([x-OD[0],y-OD[1]],-1); a,b=q@EX,q@VW; o|=(t>1.0)&(r<14.85)&(np.abs(b)<.34)&(np.abs(a)<2.75)&(z>.05)&(z<2.75); return o|((r<14.85)&(np.hypot(x-C_.trb.x+18,y-C_.trb.y)<1.5)&(z>.3)&(z<3.9)&(t>.9))
def front(p,u,l,pa):
    t=u*SEC; hall=s1(.9,2.2,t); k=soft(side(p,t),SOFT_EDGE)
    if l=='B': k=np.maximum(k,soft(side(pa,t),SOFT_EDGE))
    if t>2.45: k=np.ones(k.shape)
    q=p if l=='A' else pa; k=np.where(same(q,t),np.maximum(s1(.50,1.30,t),k*(t>1.3)),k); return np.where(p[...,1]>11.32,hall,k)
def layers(u): t=u*SEC; return 'A' if t<.42 else 'B' if t>2.45 else 'AB'
# ================= 나무 띠: 두 겹으로 붙은 줄 → 닫힌 윤곽
DS=EP.DG_S; OD=np.array([24.95,7.45]); EX=np.array([math.cos(EP.DG_A),math.sin(EP.DG_A)]); VW=np.array([math.sin(EP.DG_A),-math.cos(EP.DG_A)])      # 개와 사람이 선 면: 가로, 보는 쪽
def loop2(P): L=EP.dg_cr(P,9)*DS; return np.stack([L[:,0]-.85*DS,L[:,1]],1)
class Band:
    """P0: 정지 화면의 윤곽(점), W: 너비·두께 표, s0..s1: 데크 띠에서 차지하는 자리, i0,i1: 접힌 두 끝이 되는 점"""
    def __init__(b,P0,W,s0,s1,i0,i1):
        L=loop2(P0); n=len(L); b.n=n; b.K=EP.dg_cr(np.concatenate([P0,W],1),9)[:,2:]; i0,i1=i0*9,i1*9; k=np.arange(n); m1=(i1-i0)%n; q=(k-i0)%n; out=q<=m1; b.f=np.where(out,q/m1,1-(q-m1)/(n-m1)); b.side=np.where(out,1.,-1.); s=s0+(s1-s0)*b.f; e=np.minimum(b.f,1-b.f)*abs(s1-s0); g=np.minimum(1,np.sqrt(np.clip(e/.02,0,1)))*.0085
        A=arc(s,.615+0*s); T=np.stack([np.cos(s/HR),np.sin(s/HR)],-1); N=np.stack([-np.sin(s/HR),np.cos(s/HR)],-1); c=L-L.mean(0); area=np.sum(L[:,0]*np.roll(L[:,1],-1)-np.roll(L[:,0],-1)*L[:,1]); q=A-OD; A2=np.stack([q@EX,q@VW],-1); N2=np.stack([N@EX,N@VW],-1); a2=lambda o:np.sum(o[:,0]*np.roll(o[:,1],-1)-np.roll(o[:,0],-1)*o[:,1]); S0=A2+N2*(b.side*g)[:,None]; S0=S0 if a2(S0)*area>0 else A2-N2*(b.side*g)[:,None]; b.S0=S0
        b.th0,b.l0=b.tan(S0); th1,_=b.tan(L); b.d=2*pi*round(float(np.mean(b.th0-th1))/2/pi)
    def tan(b,S): d=np.roll(S,-1,0)-S; l=np.linalg.norm(d,axis=1); a=np.unwrap(np.arctan2(d[:,1],d[:,0])); return a,l
    def verts(b,P,e,w,ph,zg):
        """w: 휜 정도, ph: 일어선 정도(0..1), zg(x,y): 땅의 높이"""
        L=loop2(P); th1,l1=b.tan(L); th1=th1+b.d; th1=th1+2*pi*np.round((b.th0.mean()-th1.mean())/2/pi)*(abs(b.th0.mean()-th1.mean())>pi*1.2); a=b.th0+(th1-b.th0)*w; l=b.l0+(l1-b.l0)*w; d=np.stack([np.cos(a),np.sin(a)],-1)*l[:,None]; d-=d.sum(0)*(l/l.sum())[:,None]; C=np.concatenate([[(0.,0.)],np.cumsum(d,0)[:-1]]); C+=(b.S0.mean(0)*(1-w)+L.mean(0)*w)-C.mean(0)
        d=np.roll(C,-1,0)-np.roll(C,1,0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; d=d+.5*(np.roll(d,1,0)+np.roll(d,-1,0)); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; nr=np.stack([-d[:,1],d[:,0]],1)
        W,o,h=b.K.T; o=o+EP.dg_cr(np.concatenate([P,e[:,None]],1),9)[:,2]; k=min(1.,w*1.25); W=.0245+(W-.0245)*k; h=.0085+(h-.0085)*k; o=o*S(.35,1.,ph); f=ph*pi/2; up=np.array([VW[0]*math.cos(f),VW[1]*math.cos(f),math.sin(f)]); nn=np.array([VW[0]*math.sin(f),VW[1]*math.sin(f),-math.cos(f)]); ex=np.array([*EX,0.])
        V=np.empty((b.n,8,3)); zm=float(C[:,1].min())*(1-w)                                          # 일어서는 동안에도 가장 낮은 자리가 풀밭에 닿아 있다
        for j,(p,q) in enumerate(EP.DGBand.CS): c=C+nr*(h*q)[:,None]; V[:,j]=np.array([*OD,-zm*math.sin(f)])+c[:,:1]*ex+(c[:,1:]+.030*w)*up+(o+W*p)[:,None]*nn
        base=C[:,:1]*EX[None]+C[:,1:]*VW[None]*math.cos(f)+OD; g=zg(base[:,0],base[:,1]); g=g*(1-ph)+EP.DG_Z*ph; V[:,:,2]+=(g+(W+.004)*math.cos(f))[:,None]; return V.reshape(-1,3)
BW=[Keys((.50,0),(1.62,1,bez(.40,.36))),Keys((.60,0),(1.72,1,bez(.38,.36)))]; BPH=[Keys((.86,0),(1.74,1,bez(.46,.36))),Keys((1.02,0),(1.92,1,bez(.46,.36)))]          # 사람, 개: 휘기와 일어서기
# ================= 사본
def follow_(C,o,room,layer='AB'):
    q=o.copy(); q.data=o.data.copy(); q.name='mo_w_'+o.name; q.modifiers.clear(); bpy.context.scene.collection.objects.link(q); C.clones.add(q); q.hide_render=True; h=Put(); h.o,h.l,h.on=q,layer,True; C.helpers.append(h); C._link(o,q,C._lit()); q.matrix_world=C.F; X=np.array(C.inv@o.matrix_world); return q,get(q.data.vertices,'co',len(q.data.vertices),3,'f4').astype('f8')@X[:3,:3].T+X[:3,3]-np.array([18.*room,0,0]),h
def put(q,P): q.data.vertices.foreach_set('co',np.asarray(P,'f4').ravel()); q.data.update()
class Lawn:
    """새 잔디의 점: 심긴 자리마다 앞선을 따라 밀리고 땅을 따라 내려앉는다"""
    def __init__(b,v,k):
        r=v.reshape(-1,k,3)[:,:2].mean(1) if k>1 else v; x,y=r[:,0],r[:,1]; b.v=v; b.k=k; b.r=r[:,:2]; b.i,d=near(x,y); b.w=np.exp(-d/np.maximum(1.6,1.5*np.linalg.norm(DE[b.i],axis=1))); b.g=ground(x,y)
    def at(b,t,gz=1.,dz=0.):
        e=1-float(EG(t)); D=DE[b.i]*(b.w*e)[:,None]; P=b.r+D; h,s=hA(P); q=ls(s,t); G=h*(1-q)+b.g*q; rp=lambda a:np.repeat(a,b.k,0) if b.k>1 else a; return np.stack([b.v[:,0]+rp(D[:,0]),b.v[:,1]+rp(D[:,1]),rp(G)+dz+(b.v[:,2]-rp(b.g))*gz],-1)
def setup(C):
    global C_; C_=C; D=bpy.data.objects; f0=lambda *n:C.find(*n,room=0); f1=lambda *n:C.find(*n,room=1)
    # ---- 앞 방: 흙과 풀이 내려앉는다
    C.w=[]; C.hide0=[]
    for n in('epis_soil','epis_pebble','epis_field','epis_lawn','epis_wild'):
        o=D[n]; q,v,h=follow_(C,o,0); s,y=unbend(v); g=D_=None; C.hide0.append(o)
        if n not in('epis_soil','epis_pebble'): i,d=near(v[:,0],v[:,1],EA); D_=-DE[i]*np.exp(-d/np.maximum(1.6,1.5*np.linalg.norm(DE[i],axis=1)))[:,None]; g=ground(v[:,0]+D_[:,0],v[:,1]+D_[:,1])
        C.w.append((q,h,n,v,s,y,EP.hrise(np.minimum(y,0)),g,D_))
    C.it=[]
    for o in f0('epis_bulb','epis_root','epis_leaf','epis_stem','epis_fl'):
        if o.type!='MESH': continue
        c=C.center(o); n=o.name[5:].rstrip('0123456789'); i=int(o.name[5+len(n):].split('.')[0] or 0); C.it.append((o,n,i))
    ST={i:C.inv@o.matrix_world.translation for o,n,i in C.it if n=='stem'}; C.it=[(o,n,i,ST[i],float(unbend(np.array([ST[i][:]]))[0][0])) for o,n,i in C.it]; C.keep([q[0] for q in C.it]); print('꽃',len(C.it),flush=True)
    trim=C.split('epis_deck','mo_trim',mat='epis_ash'); C.hide0+=[trim]; C.dkl=f0('epis_deckl'); C.dim(C.dkl,'epis_edge','dk'); C.keep(C.dkl)
    post=C.split(D['epis_endcap'],'mo_post',where=lambda c:c[:,0]<30.25); C.act([post],pos=[(.98,0),(1.42,-5.05,bez(.5,.7))],show=(None,1.42)); C.act([D['epis_endcap']],pos=[(.16,0),(1.12,-2.1,bez(.46,.42))],show=(None,1.12))
    b=MB(); b.b(-.022,.022,15.06,15.11,.03,4.96,M['epis_ash']); C.hem=C.put(b,'mo_hem',layer='AB')                                # 하늘막의 앞머리: 막대에 감겨 끌려간다
    # ---- 다음 방: 잔디, 테두리, 띠
    C.lawn=[]; C.hide1=[]
    for n,k in(('epis_dgsoil',1),('epis_dgturf',7),('epis_dgdaisy',1),('epis_dgcurb',1),('epis_dgcurbl',1),('epis_dgcurbb',1)):
        o=D[n]; q,v,h=follow_(C,o,1); C.lawn.append((q,h,n,Lawn(v,k),v)); C.hide1.append(o)
    C.band=[]
    for n,P,W,s0,s1,i0,i1 in(('epis_dgman',EP.DG_MAN[::-1],EP.DG_KM[::-1],-1.0,3.15,16,44-19),('epis_dgdog',EP.dg_pose(0.),EP.DG_KD,3.25,7.45,27,48)):
        o=D[n] if n in D else D['0'+n]; q,v,h=follow_(C,o,1); C.band.append((q,h,Band(P,W,s0,s1,i0,i1),P)); C.hide1.append(o); print(n,'띠',np.abs(v-C.band[-1][2].verts(P,EP.dg_side(0.) if 'dog' in n else np.zeros(len(P)),1.,1.,lambda x,y:0*x)).max().round(4),flush=True)
    C.acc=f1('epis_dgcollar','epis_dgtag','epis_dgcuff'); C.cord=f1('epis_dgcord'); C.cut(C.cord,'cord','u',over=True); C.keep(C.acc+C.cord)
    tx,ty,ts,tr=EP.DG_TREE; C.tree=[o for o in bpy.data.objects if o.type in('EMPTY','MESH') and o not in C.clones and np.hypot(*(np.array((C.inv@o.matrix_world).translation[:2])-np.array([tx,ty])))<.05 and o.parent is None]; print('나무',[o.name for o in C.tree],flush=True); C.dup(C.tree); C.trb=Vector((tx,ty,0.))
    C.cut(f1('epis_dgtrail'),'trail','r',c=(40.0,10.45)); C.keep([o for o in C.hide0+C.hide1 if o]+C.tree)
def zland(x,y,t): P=np.stack([x,y],-1); h,s=hA(P); q=ls(s,t); sd=sdist(x,y); r=np.hypot(x-HC[0],y-HC[1]); g=np.where(sd>0,EP.dg_ground(x+18.,y,np.maximum(sd,0)),.02); e=float(EG(t)); g=np.where(sd>0,.02+(g-.02)*S(.0,1.,e*1.6-np.clip(HR-r,0,3)*.2),.02); a=np.where(r>HR-.02,h,.02); a=np.where(r<HR-.02,.0505,a); return np.where(r>HR-.02,a*(1-q)+np.maximum(g,.03)*q,np.maximum(g,.0505*(1-e)))
def pose(C,u):
    t=C.t; C.show([o for o in C.hide0 if o],False); end=t>=SWAP; C.show(C.dkl,t<.56); C.turn(dk=1-s1(.10,.54,t)); C.show(C.hide1,end)
    for q,h,n,v,s,y,hr,g,D_ in C.w:
        d=ls(s,t); H_=htop(s); face=g is None; h.on=t<(1.36 if not face else 1.34)
        if not h.on: continue
        if face: z=v[:,2]-(H_+.06)*d; X=v
        else: G=H_+hr; gz=1-.86*S(.30,1.05,t); z=G*(1-d)+g*d+(v[:,2]-G)*gz-.05*S(1.0,1.3,t); z=z-(.16*S(.45,1.0,t) if n=='epis_wild' else 0); X=v[:,:2]+D_*float(EG(t))
        put(q,np.stack([X[:,0],X[:,1],z],-1))
    for o,n,i,b,s in C.it:
        d=float(ls(s,t)); dz=-(float(htop(s))-.06)*d; k=1.
        if i>=EP.NFL and n in('leaf','stem','fl'): k=1-s1(.10,.80,t-.1*(i%3))
        C.show(o,k>.02 and t<1.25)
        if k>.02 and t<1.25: C.move([o],TR((0,0,dz))@TR(b)@Matrix.Diagonal((.3+.7*k,.3+.7*k,k,1))@TR(-b))
    a=math.radians(float(PHI(t))+5.55); C.show(C.hem,.9<t<2.2 and math.degrees(a)<308); C.hem.matrix_world=C.F@TR((HC[0],HC[1],0))@Matrix.Rotation(a-pi/2,4,'Z')
    e=float(EG(t)); gr=float(S(.34,1.05,t))
    for q,h,n,L,v in C.lawn:
        h.on=t>.30 and not end
        if not h.on: continue
        if n.startswith('epis_dgcurb'):
            P=v.copy(); D_=DE[L.i]*(1-e); P[:,:2]+=D_; P[:,2]-=.20*(1-float(HEAVE(np.clip((t-.42)/.60,0,1)))); put(q,P)
        else: put(q,L.at(t,max(gr,.02) if n!='epis_dgsoil' else 1.,-.035*(1-gr)))
    k=float(KD(t)); P=[EP.DG_MAN[::-1],EP.dg_pose(k%12)]; E=[np.zeros(len(P[0])),EP.dg_side(k%12)]
    for j,(q,h,b,_) in enumerate(C.band): h.on=not end; h.on and put(q,b.verts(P[j],E[j],float(BW[j](t)),float(BPH[j](t)),lambda x,y:zland(x,y,t)))
    a=float(HEAVE(np.clip((t-1.84)/.34,0,1))); C.show(C.acc,a>.01)
    for o in C.acc: c=C.live.get(o,C.base[o]).translation if o.name.find('cuff')<0 else Vector(C.center(o)); 0<a<1 and C.move([o],TR(c)@Matrix.Scale(max(a,1e-3),4)@TR(-c))
    Lc=EP.dg_len()*DS; c=float(Keys((1.98,0),(2.36,1,SOFT))(t)); C.show(C.cord,c>0); C.turn(cord=Lc*(1-c)-.01,trail=float(Keys((1.35,-.1),(2.45,2.8,bez(.3,.6)))(t)))
    g=float(Keys((.80,0),(1.94,1,bez(.44,.30)))(t)); C.show(C.tree,g>.01)
    if g>.01: x,y=np.array([C.trb.x-18]),np.array([C.trb.y]); z0=float(ground(x,y)[0]); h,s=hA(np.stack([x,y],-1)); q=ls(s,t); z=float((h*(1-q)+z0*q)[0]); c=Vector((C.trb.x,C.trb.y,z0)); C.move(C.tree,TR((0,0,z-z0))@TR(c)@Matrix.Diagonal((max(g,.02)**1.25,max(g,.02)**1.25,max(g,.02),1))@TR(-c))
