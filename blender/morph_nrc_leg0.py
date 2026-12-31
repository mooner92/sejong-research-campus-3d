"""협동연구부(NRC_0) → 성과확산부(NRC_1): 스물여섯 기관이 함께 꼬아 올린 나무의 열매가 책이 되어 퍼져 나간다
둘레의 북이 앞에서부터 내려앉고 줄기가 한 번 조인다 → 꼬임이 풀리며 스물여섯 가닥이 뿌리부터 들려 여섯 줄 소용돌이로 감겨 오르고, 벌어진 자리에서 큰 책이 올라와 펼쳐진다
→ 물결 하나가 줄기에서 바깥으로 번진다. 잎은 그 물결에 뒤집혀 보고서 낱장이 되고, 바닥은 황동 테가 밀려 나가며 남색 대리석이 되고, 천창은 어두운 거울 천장이 된다. 나이테 부조는 가운데에서 갈라진 두 짝 문으로 밀려나 서가를 드러낸다
  python morph2.py morph_nrc_leg0 strip"""
from morph2 import *
import inst_nrc as NR
K='NRC'; I0=0; SEC=2.8; OFF=(17.6,-.25); SOFT_EDGE=.12; TAU=2*math.pi
CX,CY=NR.TX_,NR.TY_                                                                                              # 나무의 축 = 책의 축
RW=Keys((.52,0.),(1.12,2.8,bez(.40,.75,.0,.75)),(1.58,5.2,LIN),(2.06,9.4,LIN),(2.42,19.,LIN)); TW=lambda r:float(np.interp(r,_r,_t)); _t=np.linspace(.52,2.42,400); _r=RW(_t)      # 번지는 물결의 반지름과, 반지름 r 에 닿는 때
TURN_=Keys((.05,0.),(.42,-13.,SOFT),(1.50,34.,HEAVE)); DOOR=Keys((1.06,-.15),(1.86,4.4,HEAVE)); RISE=Keys((.82,-2.30),(1.50,0.,bez(.35,.35))); OPEN=Keys((1.10,1.),(2.10,0.,HEAVE)); BASE=Keys((.74,-.13),(1.10,0.,SOFT))
clock=lambda C,u:(u*SEC,u*SEC-SEC)
_d=math.atan2(12.5-NR.BKY,22.5-NR.BKX); _tl=math.radians(17); LB=TR((NR.BKX,NR.BKY,.02))@Matrix.Rotation(_d+math.pi/2,4,'Z')@TR((0,0,.60+.62*math.tan(_tl)+.012))@Matrix.Rotation(_tl,4,'X'); LBi=LB.inverted()      # 책 좌표: x 양옆, y 책등
G={}
def rods():
    """다음 방의 여섯 줄(낱장이 매달린 소용돌이)을 축 둘레의 (반지름, 방위각, 높이) 로"""
    Q=np.linspace(0,1,320); C_,E,be,SC=NR.stream(Q); D=E*np.cos(be)[:,None]+np.array([0,0,1.])*np.sin(be)[:,None]; wd=6*.30*SC*1.08*(.55+.45*np.minimum(1,Q/.35)**.7); o=[]
    for l in range(6): P=C_+D*(((l+.5)/6-.5)*wd)[:,None]; P[:,2]=np.minimum(P[:,2],3.36); o.append(P-(OFF[0],OFF[1],0))
    return o,C_-(OFF[0],OFF[1],0)
cyl=lambda P:(np.hypot(P[...,0]-CX,P[...,1]-CY),np.unwrap(np.arctan2(P[...,1]-CY,P[...,0]-CX),axis=-1),P[...,2])
def setup(C):
    G.clear(); f=lambda r,*n:C.find(*['nrc_'+q for q in n],room=r)
    # ---- 나무: 가닥은 관으로 다시 만들고, 잔가지는 물결이 지나간 데부터 거둔다
    o=bpy.data.objects['nrc_tree']; me=o.data; g=islands(me); lv=get(me.loops,'vertex_index',len(me.loops),1,'i4'); st=get(me.polygons,'loop_start',len(me.polygons),1,'i4'); V=get(me.vertices,'co',len(me.vertices),3,'f4').astype('f8'); uv=get(me.uv_layers[0].data,'uv',len(me.loops),2,'f4'); U=np.zeros(len(V)); U[lv]=uv[:,0]; vi=np.full(len(V),-1); vi[lv]=np.repeat(g,np.diff(np.r_[st,len(lv)])); cnt=np.bincount(vi[vi>=0]); S_=[i for i in np.nonzero(cnt>600)[0]]; K_=cnt[S_[0]]//10; print('가닥',len(S_),'마디',K_,sorted({int(cnt[i]) for i in S_}))
    X=np.array(C.inv@o.matrix_world); V=V@X[:3,:3].T+X[:3,3]; W=np.stack([V[vi==i].reshape(K_,10,3) for i in S_]); P=W.mean(2); G['rad']=np.linalg.norm(W-P[:,:,None],axis=-1).mean(-1); us=np.stack([U[vi==i].reshape(K_,10)[:,0] for i in S_]); G['P']=P
    k=np.isin(g,S_); strand=C.split(o,'mo_strand0',where=lambda c,k=k:k); C.only([strand,o],'A'); G['src']=strand; T=C.tubes('mo_strand',len(S_),K_,M['nrc_tree'],seg=10); T.o.lightgroup='glow'; d=T.o.data.uv_layers[0].data; a=get(d,'uv',len(d),2,'f4').reshape(len(S_),-1,2); y=np.clip(a[...,1]*(K_-1),0,K_-1); a[...,0]=np.stack([np.interp(y[i],np.arange(K_),us[i]) for i in range(len(S_))]); d.foreach_set('uv',a.astype('f4').ravel()); G['T']=T
    R6,C0=rods(); G['C0']=C0; r0,a0,z0=cyl(P); sg=[]                                                          # 가닥마다 제 방위에 가장 가까운 줄의 한 토막으로 간다(크게 돌지 않아 엉키지 않는다)
    for l,L in enumerate(R6):
        ang=cyl(L)[1]; m=5 if l in(0,5) else 4; b=np.linspace(ang[0],ang[-1],m+1)
        for a,c in zip(b,b[1:]): x=np.interp(np.linspace(a,c,K_),ang,np.arange(len(L))); k=np.clip(x.astype(int),0,len(L)-2); sg.append(cyl(L[k]+(L[k+1]-L[k])*(x-k)[:,None]))
    am=a0[:,K_//2]; D_=np.array([[((q[1][K_//2]-a+math.pi+math.radians(-25))%TAU)-math.pi for q in sg] for a in am]); cost=np.abs(D_)**1.5; ix=np.arange(26)
    for _ in range(60):
        ch=False
        for i in range(26):
            for j in range(i):
                if cost[i,ix[j]]+cost[j,ix[i]]<cost[i,ix[i]]+cost[j,ix[j]]-1e-9: ix[i],ix[j]=ix[j],ix[i]; ch=True
        if not ch: break
    tr=[]
    for i in range(26): q=sg[ix[i]]; n=round((a0[i,K_//2]-q[1][K_//2]+math.radians(25))/TAU); tr.append((q[0],q[1]+n*TAU,q[2]))
    G['t0']=(r0,a0,z0); G['t1']=tuple(np.stack(v) for v in zip(*tr)); print('감기는 각',np.degrees((G['t1'][1]-a0)[:,K_//2]).round().astype(int).tolist())
    tw=[o]+f(0,'opal'); C.cut(tw,'tw','r',c=(CX,CY),over=True); C.only(tw,'A'); G['tw']=tw; C.keep(tw)
    # ---- 잎: 물결이 닿으면 뒤집히며 접힌다
    lf=f(0,'lf','fall'); C.only(lf,'A'); C.keep(lf); rs=np.random.RandomState(3); G['lf']=[]
    for o in lf: c=C.center(o) if not o.name.startswith('nrc_fall') else np.array((C.inv@o.matrix_world).translation); r=math.hypot(c[0]-CX,c[1]-CY); G['lf'].append((o,TR(tuple(c)),TR(tuple(-c)),Vector((-(c[1]-CY),c[0]-CX,0.)).normalized(),TW(r)+rs.uniform(-.05,.05)))
    # ---- 북: 앞에서부터 둘레를 따라
    dr=f(0,'drum'); a=lambda c:abs((math.atan2(c[1]-CY,c[0]-CX)-math.atan2(12.5-CY,4.3-CX)+math.pi)%TAU-math.pi)/math.pi; C.act(dr,pos=[(.02,0),(.46,-.52,SINK)],each=True,lag=lambda c:.26*a(c)); C.only(dr,'A'); bn=f(0,'bench1'); C.act(bn,pos=[(.4,0),(.95,-.5,SOFT)]); C.only(bn,'A')
    rm=f(0,'c1rim','c1led'); C.act(rm,pos=[(.95,0),(1.36,.36,SOFT)]); C.only(rm,'A')                              # 천창 테는 물결이 닿기 전에 천장 속으로 들어간다
    # ---- 나이테 부조 두 짝
    rg=bpy.data.objects['nrc_rings']; l=C.split(rg,'mo_rings_l',where=lambda c:c[:,1]>7.7); C.cut([l],'dl','y'); C.cut([rg],'dr','y',over=True); C.act([l],pos=lambda t:(0,max(float(DOOR(t)),0.),0)); C.act([rg],pos=lambda t:(0,-1.62*max(float(DOOR(t)),0.),0)); C.only([l,rg],'A')
    # ---- 책: 좌우로 나눠 책등을 축으로 펼친다
    X=np.array(LBi); lx=lambda c:c@X[0,:3]+X[0,3]; book={1:[],-1:[]}
    for n in('nrc_bigbook','nrc_bkcov'): l=C.split(n,'mo_l_'+n,where=lambda c:lx(c)<0); book[-1].append(l); book[1].append(bpy.data.objects[n])
    tn=f(1,'turn'); G['turn']=tn; G['book']=book; G['mid']=f(1,'gut','ribbon'); G['pl']=f(1,'bkpl'); bs=f(1,'bkbase','bkled'); C.act(bs,pos=BASE); C.keep(book[1]+book[-1]+tn+G['mid']+G['pl']); C.only(book[1]+book[-1]+tn+G['mid']+G['pl']+bs,'B')
    # ---- 낱장: 바깥은 뒤집힌 잎의 자리에서, 책 가까이는 책에서 솟는다
    G['pg']=[]; Q=np.linspace(0,1,len(C0)); G['pgs']=pg=[o for o in f(1,'pg','fl') if o.name.split('.')[0] in('nrc_pg','nrc_fl')]; C.keep(pg); C.only(pg,'B')
    for o in pg:
        p=np.array((C.inv@o.matrix_world).translation)-(OFF[0],OFF[1],0); j=int(np.argmin(np.linalg.norm(C0-p,axis=1))); q0=Q[j]; r=math.hypot(p[0]-CX,p[1]-CY); t0=TW(r)+.10+.10*rs.rand() if q0>.36 else 1.46+.75*q0; back=max(j-int(320*.085),0); G['pg'].append((o,Vector(C0[back]-C0[j]),t0+rs.uniform(-.04,.04),rs.choice([-1,1])))
    rd=f(1,'rods'); C.only(rd,'B'); G['rods']=rd
    # ---- 창가의 의자
    ch=[o for o in bpy.data.objects if o.type=='EMPTY' and any(q in o.name for q in('lounge_chair','side_table_tall','ceramic_vase_04')) and 18<C.center(o)[0]<36 and C.center(o)[1]<4]; C.act(ch,pos=[(0,-1.25),(1.45,-1.25),(2.12,0,bez(.35,.32))],each=True,lag=lambda c:.10*(c[0]-24.05)/1.9); rr=f(1,'rugr'); C.act(rr,size=[(0,(.01,.01,1)),(1.36,(.01,.01,1)),(1.86,(1,1,1),SOFT)]); C.only(ch+rr,'B'); G['ch']=ch; print('잎',len(lf),'낱장',len(pg),'의자',len(ch),'북',len(dr))
    G['lid']=C.grid('mo_lid',2,160,M['nrc_mir'],wrap=True,layer='A')                                           # 앞 방의 하늘도 물결을 따라 어두워진다(잎 가장자리에 하늘빛이 남지 않게)
    G['ring']=C.grid('mo_ring',2,180,M['nrc_ch'],wrap=True)
UNF=bez(.42,.42)
def strands(t):
    r0,a0,z0=G['t0']; r1,a1,z1=G['t1']; s=np.linspace(0,1,r0.shape[1])[None]; i=np.arange(26)[:,None]; w=UNF(np.clip((t-.46-.20*s-.012*(i*7%26)/2.6)/.98,0,1)); tw=math.radians(float(TURN_(t))); h=S(.08,.55,s); sq=1-.16*float(pulse(t,.10,.55))*np.exp(-((z0-.9)/.8)**2)
    r=(r0*sq)*(1-w)+r1*w; r=r+.55*np.sin(math.pi*w)*S(.7,.0,s); a=(a0+tw*h)*(1-w)+a1*w; z=z0*(1-w)+z1*w
    return np.stack([CX+r*np.cos(a),CY+r*np.sin(a),z],-1),G['rad']*(1-w)+.0042*w
def pose(C,u):
    t=C.t; Rw=float(RW(t)); C.show([G['src']],False); C.turn(tw=Rw if t>.52 else -1e4)
    P,r=strands(t); G['T'].set(P,r) if t<SEC-.03 else G['T'].set(None); C.show(G['rods'],t>=SEC-.03)
    D=float(DOOR(t)); D>0 and C.turn(dl=11.14-D,dr=.62+1.62*D)
    ax=TR((CX,CY,0)); tw=ax@Matrix.Rotation(math.radians(float(TURN_(t))),4,'Z')@ax.inverted(); C.move(G['tw'],tw)
    for o,A,B_,v,t0 in G['lf']:
        q=(t-t0)/.30; C.show(o,q<1)
        if q<1: x=float(HEAVE(max(q,0.))); C.move([o],tw@A@Matrix.Rotation(math.radians(92*x),4,v)@Matrix.Diagonal((*(1-.72*x**2,)*3,1))@B_)
    # 책
    dz=TR((0,0,float(RISE(t)))); c=float(OPEN(t))*math.radians(84); sp=TR((0,0,.012)); spi=TR((0,0,-.012)); vis=t>.80; hinge=lambda a:dz@LB@sp@Matrix.Rotation(a,4,'Y')@spi@LBi
    C.move(G['book'][1],hinge(-c)); C.move(G['book'][-1],hinge(c)); C.move(G['mid'],dz); C.move(G['pl'],dz); C.show(G['book'][1]+G['book'][-1]+G['mid']+G['pl'],vis)
    for j,o in enumerate(G['turn']): p=((t-SEC)/NR.LOOP+NR.I.T0/NR.LOOP+(j+.12)/3)%1; w=p*p*(3-2*p); C.move([o],hinge(-c*(1-2*w))); C.show(o,vis)
    for o,v,t0,sg in G['pg']:
        q=(t-t0)/.44; C.show(o,q>0)
        if 0<q<1:
            x=float(GLIDE(q)); m=C.live.get(o,C.base[o]); C.vis.__setitem__(o,True); o.matrix_world=C.F@TR(v*(1-x))@m@Matrix.Rotation(sg*math.radians(96)*(1-x),4,'X')@Matrix.Diagonal((*(.22+.78*x,)*3,1))
    C.show(G['ch'],t>1.40)
    if .60<t<2.3:
        a=np.linspace(0,TAU,160,endpoint=False); e=1/np.hypot(np.cos(a)/6.08,np.sin(a)/4.83); k=lambda q:np.stack([CX+np.minimum(q,e)*np.cos(a),CY+np.minimum(q,e)*np.sin(a),np.full(160,3.494)],-1); G['lid'].set(np.stack([k(Rw),k(1e-3)]))
    if .60<t<2.12:
        a=np.linspace(0,TAU,180,endpoint=False); k=lambda q:np.stack([np.clip(CX+q*np.cos(a),.32,17.72),np.clip(CY+q*np.sin(a),1.0,14.9),np.full(180,.0236)],-1); G['ring'].set(np.stack([k(Rw-.05),k(Rw)]))
def lost(v,l):
    """창밖 건물의 불 켜진 창은 거리가 0 에 가깝게, 창틀 가장자리는 그 사이 값으로 기록되어 자리가 눈앞이나 방 한가운데 허공에 찍힌다(hull 은 안으로만 당긴다).
    그런 화소는 믿지 않는다: 앞 방 겹에서는 다음 방의 판단을 따르고, 다음 방 겹에서는 같은 화소의 앞 방 자리를 빌린다"""
    x,y,z=v[...,0],v[...,1],v[...,2]; r=np.hypot(x-CX,y-CY); near=np.linalg.norm(v-C_.eye,axis=-1)<.4
    real=(r<5.5)&((z>1.95)|(r<2.3)|(z<.6)) if l=='A' else (r<2.3)|(r<5.5)&(z>1.3+.25*r)|(z<.6)|(z<1.25)&(y<4.4)
    return near|((y>1.1)&(y<10.95)&(x>.6)&(x<17.1)&(z>.2)&(z<3.)&~real)
def dist(p,u,l,pa):
    bad=lost(p,l)
    if l=='A': return np.where(bad,1.,dist_(p,u,l))
    return np.where(bad&lost(pa,'A'),1. if RW(u*SEC)>9. else -1.,dist_(np.where(bad[...,None],pa,p),u,l))
def dist_(p,u,l):
    t=u*SEC; q=C_.hull(p) if C_ else p; x,y,z=q[...,0],q[...,1],q[...,2]; r=np.hypot(x-CX,y-CY); d=float(RW(t))-r; d=np.where((x>17.2)&(y<11.15)&(z>.03)&(z<3.46),float(DOOR(t))-np.where(y>7.7,y-7.7,(7.7-y)/1.62),d)
    X,Y,Z=p[...,0],p[...,1],p[...,2]; rr=np.hypot(X-CX,Y-CY); vol=(rr<5.45)&(np.hypot((X-CX)/6.,(Y-CY)/4.75)<np.where(Z>3.1,.90,.965))&(Z>.14)&(Z<3.44)&(X<17.6)&(Y>1.0)      # 바닥과 천장 사이의 물건(잎, 책, 낱장)은 제 겹의 것이 그대로 보인다
    if l=='A': return np.where(vol,float(RW(t-.42))-rr if t>.95 else -1.,d)
    return np.where((vol&(rr<4.)|solid(vol&(rr>=4.)))&(t>.6),1.,d)
C_=None
_s=setup
def setup(C):
    global C_; C_=C; _s(C)
