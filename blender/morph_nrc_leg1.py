"""성과확산부(NRC_1) → 전략기획부(NRC_2): 쌓은 성과를 거두어 앞날의 시간을 잰다
소용돌이치던 낱장이 여섯 줄을 타고 되감겨 책 속으로 모두 빨려 든다 → 책장이 둥글게 말려 오르며 뒤로 젖혀져 오목한 해시계가 된다. 글줄이 걷히며 시각선과 다섯 상감이 가운데에서 바깥으로 드러난다
→ 천장에서는 가운데 받침에 접혀 있던 서까래가 합죽선처럼 양쪽으로 펼쳐지고, 그 살이 지나간 각도부터 바닥이 남색에서 상아빛으로 바뀐다. 서가는 두 짝 문처럼 밀려나 그 너머 일월오봉이 보인다
→ 해 조명이 레일을 돌며 그림자가 다섯 의제를 차례로 짚고, 금속선이 뻗어 나간 끝에서 표석이 하나씩 올라와 켜진다
  python morph2.py morph_nrc_leg1 strip"""
from morph2 import *
import inst_nrc as NR
from morph_nrc_leg0 import LB,LBi
K='NRC'; I0=1; SEC=2.9; OFF=(16.6,0.); SOFT_EDGE=.12; TAU=2*math.pi
BX,BY=NR.BKX,NR.BKY; DX_,DY_=NR.SX-OFF[0],NR.SY-OFF[1]; FA,EL=NR.FA,NR.EL; BK=FA+math.pi                          # 책과 해시계의 자리(앞 방 좌표), 해시계가 바라보는 방위, 부채가 펴지기 시작하는 뒤쪽 방위
# ---- 시간표
T_IN=.94; RUN=Keys((.04,0.),(T_IN,1.,bez(.52,.80)))                                                               # 낱장이 되감긴 정도
T_M=.96; T_S=1.84; FAN=Keys((1.02,0.),(1.98,math.pi+.12,bez(.42,.45))); DOOR=Keys((1.14,-.2),(2.02,5.5,HEAVE)); HUB=Keys((.70,.30),(1.02,0.,SOFT)); BASE=Keys((.98,-.24),(1.34,0.,SOFT)); PLIN=Keys((1.02,0.),(1.36,-1.0,SOFT))
DISS=Keys((T_S,-.4),(2.30,1.5,bez(.35,.65))); LEGS=Keys((1.46,.001),(1.86,1.,HEAVE)); GNO=Keys((1.40,.001),(1.92,1.,HEAVE)); STORY=Keys((1.84,4.05),(2.82,12.,bez(.22,.42)))
clock=lambda C,u:(0.,float(STORY(u*SEC))-12.-1e-5)
G={}
Cc=np.array([DX_,DY_,NR.SZ]); nn=np.array([math.cos(EL)*math.cos(FA),math.cos(EL)*math.sin(FA),math.sin(EL)]); uu=np.array([-math.sin(FA),math.cos(FA),0]); vv=np.cross(nn,uu); SR=NR.SR; W_,D_=1.22,.82
hp=lambda u:.035+.17*(1-np.exp(-u*11))*(1-.42*u**1.2)                                                             # 펼친 책장의 단면(방과 같은 식)
def melt(name,out):
    """속성 q 가 .5 보다 큰 데만 보이는 재질(가운데에서 바깥으로 걷힌다)"""
    m=M[name].copy(); m.name=out; T=m.node_tree; N=NT(T); i,src=surf_in(T); q=N.n('ShaderNodeAttribute',{'attribute_type':'GEOMETRY','attribute_name':'q'}).outputs['Fac']; f=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=q,From_Min=.40,From_Max=.60).outputs[0]; T.links.new(N.n('ShaderNodeMixShader',i0=f,i1=N.n('ShaderNodeBsdfTransparent').outputs[0],i2=src).outputs[0],i); aov(T,f); return m
def side(n=46):
    """네모 둘레를 따라 고른 점(네 모서리 포함) → (n*4,2), -1..1"""
    q=np.linspace(-1,1,n,endpoint=False); o=np.ones(n); return np.concatenate([np.stack([o,q],-1),np.stack([-q,o],-1),np.stack([-o,-q],-1),np.stack([q,-o],-1)])
def setup(C):
    global C_; C_=C; G.clear(); f=lambda r,*n:C.find(*['nrc_'+q for q in n],room=r); one=lambda o,*k:o.name.split('.')[0] in ['nrc_'+q for q in k]
    # ---- 앞 방: 낱장은 제 줄의 길이로 자리를 잰다
    Q=np.linspace(0,1,900); C0,_,_,SC=NR.stream(Q); S_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C0,axis=0),axis=1))]; r=np.hypot(C0[:,0]-BX,C0[:,1]-BY); a=np.unwrap(np.arctan2(C0[:,1]-BY,C0[:,0]-BX)); G['rail']=(S_,r,a,C0[:,2],SC); pg=[o for o in f(0,'pg','fl') if one(o,'pg','fl')]; C.keep(pg); C.only(pg,'A'); G['pg']=[]
    for o in pg: p=np.array((C.inv@o.matrix_world).translation); j=int(np.argmin(((C0-p)**2).sum(1))); G['pg'].append((o,j,float(S_[j])))
    rd=f(0,'rods'); C.only(rd,'A'); C.cut(rd,'rod','r',c=(BX,BY)); C.keep(rd); G['rods']=rd
    ch=[o for o in bpy.data.objects if o.type=='EMPTY' and any(q in o.name for q in('lounge_chair','side_table_tall','ceramic_vase_04')) and 18<C.center(o)[0]<36 and C.center(o)[1]<4]; C.act(ch,pos=[(.10,0),(.62,-1.25,SINK)],each=True,lag=lambda c:.10*(c[0]-24.05)/1.9); rr=f(0,'rugr'); C.act(rr,size=[(.30,(1,1,1)),(.80,(.01,.01,1),SOFT)],show=(None,.80)); C.only(ch+rr,'A')
    bk=f(0,'bigbook','bkcov'); tn=f(0,'turn'); gt=f(0,'gut','ribbon'); C.only(bk+tn+gt,'A'); C.act(bk,show=(None,T_M)); C.act(gt,pos=[(.55,0),(.92,-.5,SOFT)],show=(None,.92)); G['turn']=tn; C.keep(tn); pl=f(0,'bkpl'); C.act(pl,pos=PLIN); C.only(pl,'A')
    sh=f(0,'shelf','shtrim','shglow','books','jars','covers'); L=[]
    for o in sh: l=C.split(o,'mo_l_'+o.name,where=lambda c:c[:,1]>5.88,whole='any' if one(o,'jars','books','covers') else None); L.append(l) if l else 0
    C.cut(L,'dl','y'); C.cut(sh,'dr','y',over=True); C.act(L,pos=lambda t:(0,max(float(DOOR(t)),0.),0)); C.act(sh,pos=lambda t:(0,-max(float(DOOR(t)),0.),0)); C.only(L+sh,'A'); print('낱장',len(pg),'서가',len(sh),len(L))
    # ---- 책장 → 오목한 안면, 표지 → 바깥 껍질과 테두리
    b=side(); th=np.arctan2(b[:,1],b[:,0]); G['b']=b; G['th']=th; ro=np.r_[np.linspace(1e-3,1,34),1.]; G['ro']=ro; n=len(b); uvp=np.stack([.5+ro[:,None]*b[None,:,0]*.5,(ro[:,None]*b[None,:,1]+1)/2],-1)
    def grid(name,k,m,uv=None):
        g=C.grid(name,k,n,m,wrap=True)
        if uv is not None: uw=np.concatenate([uv,uv[:,:1]],1); i,j=np.mgrid[:k-1,:n]; q=np.stack([uw[i,j],uw[i,j+1],uw[i+1,j+1],uw[i+1,j]],2); g.o.data.uv_layers[0].data.foreach_set('uv',q.astype('f4').ravel())
        return g
    G['page']=grid('mo_page',len(ro),melt('nrc_big','mo_big'),uvp); G['ro2']=np.r_[np.linspace(1e-3,1,26),1.03,1.03,1.]; G['cov']=grid('mo_cover',len(G['ro2']),melt('nrc_rlac','mo_red'))
    # ---- 다음 방: 해시계
    dl=[bpy.data.objects['nrc_dial']]; go=C.split('nrc_dial','mo_gnomon',mat='nrc_gold'); C.act([go],size=lambda t:np.array([1,1,float(GNO(t))]),pivot=(NR.SX,NR.SY,NR.SZ-SR),show=(1.40,None)); lg=f(1,'legs'); C.act(lg,size=lambda t:np.array([1,1,float(LEGS(t))]),pivot=(NR.SX,NR.SY,.2),show=(1.46,None)); C.act(dl,show=(T_S-.03,None)); bs=f(1,'dialbase','dialled'); C.act(bs,pos=BASE); C.only(dl+[go]+lg+bs,'B')
    # 서까래: 살마다 뒤에서 양쪽으로 펴진다
    hb=f(1,'hub','raftl'); C.act(hb,pos=HUB); ang=lambda c:np.floor(np.degrees(np.arctan2(c[:,1]-NR.SY,c[:,0]-NR.SX))%360/6).astype(int); G['raf']=[]
    for nm in('nrc_raft','nrc_raftc'):
        o=bpy.data.objects[nm]; g=islands(o.data); n_=len(o.data.polygons); c=get(o.data.polygons,'center',n_,3,'f4').astype('f8'); X=np.array(C.inv@o.matrix_world); c=c@X[:3,:3].T+X[:3,3]; cnt=np.bincount(g); ce=np.stack([np.bincount(g,c[:,i])/cnt for i in range(3)],1); idx=ang(ce)[g]
        for q in C.pieces(o,by=lambda c,idx=idx:idx): i=int(q.name.split('_')[-1].split('.')[0]); be=(math.radians(i*6+3)-BK+math.pi)%TAU-math.pi; G['raf'].append((q,be))
    C.keep([q for q,_ in G['raf']]); C.only([q for q,_ in G['raf']]+hb,'B')
    rl=f(1,'rail','sun','sunh'); rl=[o for o in rl if one(o,'rail','sun','sunh')]; C.act(rl,pos=[(0,1.6),(1.42,1.6),(1.92,0,HEAVE)]); C.only(rl,'B')
    # 다섯 줄과 표석
    ln=f(1,'agline'); C.cut(ln,'ag','r',c=(NR.SX,NR.SY)); st=bpy.data.objects['nrc_agstone']; an=lambda c:(np.degrees(np.arctan2(c[:,1]-NR.SY,c[:,0]-NR.SX)-FA)+180)%360-180; P=C.pieces(st,by=lambda c:np.abs(an(c)[:,None]-np.array(NR.FANG)).argmin(1)); _t=np.linspace(1.84,2.82,300); _x=STORY(_t)
    for q in P: i=int(q.name.split('_')[-1].split('.')[0]); t0=float(np.interp(NR.HIT[i]-.1,_x,_t)); C.act([q],pos=[(t0-.06,-.40),(t0+.30,0,bez(.30,.30))],show=(t0-.06,None))
    C.only(ln+P,'B'); rp=f(1,'rpb','rpbook','rpe','rpg','rpk','rpt'); C.act(rp,pos=[(0,-1.62),(1.86,-1.62),(2.46,0,HEAVE)],show=(1.8,None)); be=f(1,'seat','seatt','cush'); C.act(be,pos=[(0,-.55),(1.70,-.55),(2.15,0,SOFT)]); C.only(rp+be,'B'); print('살',len(G['raf']),'표석',len(P),'안내대',len(rp),'의자',len(be),'가운데',len(hb),'레일',len(rl))
    q0=np.column_stack([np.array(LB)[:3,:3],np.array(LB)[:3,3]]); G['F0']=Matrix(q0[:,:3].tolist()).to_quaternion(); G['O0']=q0[:,3]; G['F1']=Matrix(np.stack([uu,vv,nn],1).tolist()).to_quaternion(); G['O1']=Cc-nn*SR
def shape(t,cover):
    """책 좌표의 펼친 책장 → 해시계 좌표의 반구. 가장자리부터 말려 오른다"""
    b=G['b']; th=G['th'][None]; ro=(G['ro2'] if cover else G['ro'])[:,None]; r1=np.minimum(ro,1.); w=UN(np.clip((t-T_M-.22*(1-r1))/.72,0,1)); e=.035 if cover else 0.
    x0=ro*b[None,:,0]*(W_+e); y0=ro*b[None,:,1]*(D_+e); z0=np.full(x0.shape,-.012) if cover else hp(np.abs(x0)/W_)
    R=SR+.082 if cover else SR-.016; al=r1*math.pi/2; rr=R*np.sin(al); zz=SR-R*np.cos(al)
    if cover: z0[-2:]=.012; rr=np.broadcast_to(rr,x0.shape).copy(); zz=np.broadcast_to(zz,x0.shape).copy(); rr[-3],zz[-3]=SR+.240,SR-.085; rr[-2],zz[-2]=SR+.240,SR+.016; rr[-1],zz[-1]=SR-.004,SR+.018
    else: z0=z0.copy(); z0[-1]=.0; rr=np.broadcast_to(rr,x0.shape).copy(); zz=np.broadcast_to(zz,x0.shape).copy(); rr[-1],zz[-1]=SR+.01,SR+.004
    P=np.stack([x0*(1-w)+rr*np.cos(th)*w,y0*(1-w)+rr*np.sin(th)*w,z0*(1-w)+zz*w+.10*np.sin(math.pi*w)*r1**2],-1); k=float(HEAVE(np.clip((t-T_M-.06)/.80,0,1))); q=G['F0'].slerp(G['F1'],k); O=G['O0']*(1-k)+G['O1']*k+np.array([0,0,.16*math.sin(math.pi*k)]); return P@np.array(q.to_matrix()).T+O,ro
UN=bez(.42,.40)
def pose(C,u):
    t=C.t; S_,r,a,z,SC=G['rail']; run=float(RUN(t)); D=run*(S_[-1]+.6); top=C.F
    if t<T_IN+.02:
        for o,j,s0 in G['pg']:
            s=s0-D; C.show(o,s>-.35)
            if s<=-.35: continue
            q=max(s,0.); r1,a1,z1,k1=(float(np.interp(q,S_,v)) for v in(r,a,z,SC)); f=float(S(-.35,.75,s)); m=C.live.get(o,C.base[o]); p=m.translation; r0=math.hypot(p.x-BX,p.y-BY); da=a1-a[j]; h=math.atan2(p.y-BY,p.x-BX)+da; R_=r0*r1/r[j]*f; Z=p.z+(z1-z[j]); Z=Z*f+(1-f)*.95; o.matrix_world=C.F@TR((BX+R_*math.cos(h),BY+R_*math.sin(h),Z))@Matrix.Rotation(da,4,'Z')@TR(-p)@m@Matrix.Scale(max(k1/SC[j]*(.12+.88*f),1e-3),4)
        C.turn(rod=float(np.interp(max(S_[-1]+.4-D,0),S_,r))*1.10+.12 if t>.04 else 1e4)
    else: C.show([o for o,*_ in G['pg']]+G['rods'],False)
    for j,o in enumerate(G['turn']):                                                                            # 넘어가던 책장은 마저 넘어가 눕는다
        p=(NR.I.T0/NR.LOOP+(j+.12)/3)%1; I.ANIM[o.name][2][0](NR.I.T0+(1-p)*.985*NR.LOOP*float(SOFT(np.clip((t-.02)/.80,0,1)))); C.show(o,t<T_M)
    D=float(DOOR(t)); D>0 and C.turn(dl=11.16-D,dr=.56+D)
    if T_M<=t<2.32:
        dq=float(DISS(t)); P,ro=shape(t,False); G['page'].set(P,q=np.clip(.5+(ro-dq)/.30,0,1) if t>T_S else 1.); P,ro=shape(t,True); G['cov'].set(P,q=np.clip(.5+(ro-dq)/.30,0,1) if t>T_S else 1.)
    w=float(FAN(t)); ax=TR((NR.SX,NR.SY,0)); ai=ax.inverted()
    for i,(o,be) in enumerate(G['raf']): v=min(abs(be),max(w-.05,0.))*(1 if be>=0 else -1); C.move([o],ax@Matrix.Rotation(v-be,4,'Z')@ai@TR((0,0,.0006*(i%60)*(abs(v)<abs(be)-1e-4)))); C.show(o,t>1.0)
    C.turn(ag=1.0+4.0*float(S(1.84,2.72,t)))
def lost(v,t,l):
    """창밖 건물의 불 켜진 창은 거리가 0 에 가깝게, 창틀 가장자리는 그 사이 값으로 기록되어 자리가 눈앞이나 방 한가운데 허공에 찍힌다(hull 은 안으로만 당긴다).
    그런 화소는 믿지 않는다: 앞 방 겹에서는 다음 방의 판단을 따르고, 다음 방 겹에서는 같은 화소의 앞 방 자리를 빌린다"""
    x,y,z=v[...,0],v[...,1],v[...,2]; r=np.hypot(x-BX,y-BY); near=np.linalg.norm(v-C_.eye,axis=-1)<.4
    if l=='B': return near
    real=(r<5.5)&((z>1.2)|(r<2.3)|(z<.6))|(z<1.25)&(y<4.3) if t<T_IN+.06 else r<2.5
    return near|((y>1.1)&(y<10.95)&(x>18.8)&(x<35.1)&(z>.2)&(z<3.)&~real)
def dist(p,u,l,pa):
    t=u*SEC; bad=lost(p,t,l)
    if l=='A': return np.where(bad,1.,dist_(p,u,l))
    return np.where(bad&lost(pa,t,'A'),-1.,dist_(np.where(bad[...,None],pa,p),u,l))
def dist_(p,u,l):
    t=u*SEC; q=C_.hull(p,(18.,35.42,.1,19.5,0.,3.3)); x,y,z=q[...,0],q[...,1],q[...,2]; r=np.hypot(x-DX_,y-DY_); b=np.abs((np.arctan2(y-DY_,x-DX_)-BK+math.pi)%TAU-math.pi); w=float(FAN(t)); d=(w-b)*np.maximum(r,.6)+np.where(p[...,2]>3.3,.14,0.)-.1 if w>1e-3 else np.full(r.shape,-1.)
    d=np.where((x>35.2)&(y<11.18)&(z>.03)&(z<3.46),float(DOOR(t))-np.abs(y-5.88),d)
    X,Y,Z=p[...,0],p[...,1],p[...,2]; R=np.hypot(X-DX_,Y-DY_)
    if l=='A': return np.where((np.hypot(X-BX,Y-BY)<(5.4 if t<T_IN+.06 else 1.5))&(Z>.14)&(Z<(3.44 if t<T_IN+.06 else 1.1))&(Y>1.),-1. if t<1.36 else d,d)      # 낱장, 이어서 독서대
    if t>.68: d=np.where((R<1.2)&(Z>3.3)&(Z<3.6),1.,d)
    if t>.98: d=np.where((R<2.80)&(Z>.024)&(Z<3.42),1.,d)
    return d
