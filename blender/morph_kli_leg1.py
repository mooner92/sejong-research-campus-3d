"""노동연 사회정책 → 노사관계: 한 줄로 일하던 여섯 사람이 손을 맞잡고, 이어진 선이 세 고리가 되어 원탁 위에 걸린다
  0.0~0.55 사람들이 상자를 내려놓고 허리를 펴 손을 맞잡는다. 로봇은 접히고 작업대가 내려간다. 눈금판은 뒤로 물러나 자리를 내주고, 선이 떠오를 때 내려간다
  0.4~1.1 줄이 휘어 둥글게 돈다(강강술래). 같은 박자로 긴 단과 머리 위의 레일도 둥글어지고, 단 둘레에서 나무가 자라 원탁이 된다
  1.0~1.7 머리와 팔과 다리의 선이 저마다 이어져 세 고리가 되어 떠오른다. 천장에는 동심원 테가 안쪽부터 내려온다
  1.6~2.7 원탁에서 바닥과 벽이 바뀌어 나가고, 고리가 저마다 기울며 자리를 잡고, 의자가 다가와 돌아앉는다"""
from morph_kli_kit import *
K='KLI'; I0=1; SEC=2.7; OFF=(18.1,0.); SOFT_EDGE=.05; OX=18.1; CX,CY=42.5-OX,6.25; TT=1.70
RF=Keys((1.70,-.2),(1.90,3.5,LIN),(2.06,5.2,LIN),(2.22,8.3,bez(.40,.60)),(2.30,8.75,LIN),(2.46,10.6,LIN),(2.61,17.5,bez(.40,.70))); RC=Keys((.98,-.1),(1.66,4.76,bez(.35,.6)))              # 바닥과 벽 / 천장이 바뀐 반지름. 흰 화면이 걸린 끝벽(8.6~10.6 m)은 천천히 지난다: 빠르면 밤에 두 장 만에 꺼져 번쩍인다
ROUND=Keys((.52,0),(1.34,1,HEAVE)); OPEN=bez(.42,.45); FLAT=bez(.40,.40); RISE=Keys((1.02,0),(1.69,1,bez(.4,.4))); VT=Keys((1.46,-3.35),(2.68,0,bez(.42,.45)))
def dist(p,u):
    t=u*SEC; p=mend(C_,p); q=behind(C_,p,(np.hypot(p[...,0]-CX,p[...,1]-CY)>5.6)&(p[...,2]>.17)&(p[...,2]<2.9)); r=np.hypot(q[...,0]-CX,q[...,1]-CY); return np.where(q[...,2]>2.72,np.maximum(RC(t),RF(t)),RF(t))-r
def clock(C,u): return 0.,float(VT(C.t))
def halo(i,g):
    """세 고리의 자세(다음 방 층 좌표). g=1 이면 포개진 자리, 0 이면 펼친 자리"""
    a=i*2.094+2.32; cx,cy=KL().C3; c=Vector((cx+.42*math.cos(a),cy+.42*math.sin(a),2.35+.11*i)); l=(.10*math.cos(a)+.09*math.cos(2.32),.10*math.sin(a)+.09*math.sin(2.32)); return TR(c.lerp(Vector((cx,cy,2.10+.11*i)),g))@Matrix.Rotation(math.hypot(*l)*(1-g),4,Vector((l[1],-l[0],0)).normalized())
SINKB=[(.38,0),(.92,-1.85,bez(.55,.93))]; NP=97; BEND=Keys((.40,0),(1.12,1,bez(.42,.42))); SPIN=Keys((.46,0),(1.80,1,bez(.42,.38))); TURNS=math.radians(-95)
def ring6(C,t):
    """손잡은 여섯 사람의 자리와 나아가는 쪽 (6,2),(6,2)와 이웃과 손이 만나는 자리 (7,2). 한 줄이 오른쪽으로 휘어 둥글게 닫힌다"""
    ln=C.lane; b=float(BEND(t)); ph=-math.radians(60)*b; c=(ln.L-.75)/5*(1-b)+1.48*b; h0=math.atan2(ln.d[1],ln.d[0]); i=np.arange(7); D=lambda a:np.stack([np.cos(a),np.sin(a)],-1); st=c*D(h0+(i-1-2)*ph); P=np.cumsum(st[1:],0); P=np.concatenate([np.zeros((1,2)),P[:-1]]) ; T=D(h0+(np.arange(6)-2.5)*ph); H_=np.concatenate([P[:1]-st[:1]/2,P+c*D(h0+(np.arange(6)-2)*ph)/2])
    m=P.mean(0); a=TURNS*float(SPIN(t)); R=np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]]); mid=ln.xyz([float(ln.at(.5)),0,0])[:2]; k=mid+(np.array([CX,CY])-mid)*b; return (P-m)@R+k,T@R,(H_-m)@R+k
def strokes(J,T):
    """한 사람 → 이어 그은 세 획 (3,NP,3). 등은 골반에서 올라가 머리를 한 바퀴 돌고 다시 골반으로 내려온다. 세 획 모두 두 끝이 같은 높이라, 옆으로 벌리면 이웃의 획과 끝이 만난다"""
    a=np.linspace(-math.pi/2,1.5*math.pi,40); ring=J['head']+np.stack([np.cos(a)*.118*KS*T[0],np.cos(a)*.118*KS*T[1],np.sin(a)*.118*KS*1.12],-1); L=[np.concatenate([[J['pelv'],J['neck'],ring[0]],ring,[J['neck'],J['pelv']]]),np.array([J[k] for k in('wrL','elL','shL','shR','elR','wrR')]),np.array([J[k] for k in('toL','anL','knL','hpL','hpR','knR','anR','toR')])]; return np.stack([resample(q,NP) for q in L])
def setup(C):
    global C_; C_=C; C.lane=ln=Lane(); m=KL(); n=256; near=lambda c:np.hypot(c[:,0]-m.C3[0],c[:,1]-m.C3[1])
    # 앞 방: 눈금판, 매달린 것, 작업대, 단
    fins=C.pieces('k2','mo_fin',where=(None,None,None,11.2,2.8,None),mat=[f'kli_felt{i}' for i in range(6)]); B=ln.region(-1.3,ln.L+.9,-1.75,-1.3,0,2.93); board=[C.split('k2','mo_board',where=B),C.split('k2g','mo_boardg',where=B)]
    plat=[C.split('k2','mo_plat',where=ln.region(-1.4,ln.L+1.4,-1.1,1.1,.0,.18)),C.split('k2g','mo_platg',where=ln.region(-1.4,ln.L+1.4,-1.15,1.15,.0,.08))]
    strip=[C.split('k2','mo_strip',where=(19.7,25.1,9.4,10.6,0,.05)),C.split('k2g','mo_stripg',where=(19.7,25.1,9.4,10.6,0,.05))]+C.find('kli_feet'); rail=C.split('k2s','mo_rail',where=(None,None,None,11.,2.812,2.868),mat='r_blk',whole=True)
    hang=[C.split('k2s','mo_hs',where=(None,None,None,11.,2.3,None)),C.split('k2g','mo_hg',where=(None,None,None,11.,2.3,None)),C.split('k2','mo_hk',where=(26.,32.4,8.6,9.95,2.7,2.93))]
    W=(26.3,32.1,8.3,10.2,.037,1.6); bench=[C.split(q,'mo_bench_'+q,where=W) for q in('k2','k2s','k2g')]+[o for o in C.objs(26.3,32.1,['i_'],('EMPTY',)) if 8.3<C.center(o)[1]<10.2 and .5<C.center(o)[2]<1.5]; C.rb=Robots(C,0)
    figs=C.find('kli_figs'); C.paths=C.find('kli_paths'); C.gone=C.only([o for o in figs+C.paths+plat+[rail] if o],'A'); print('천장 판',len(fins),'작업대',len(bench),flush=True)
    C.act(board,pos=[(.30,(0,0,0)),(1.02,(1.52,-1.99,0),HEAVE),(1.62,(1.52,-1.99,-2.97),bez(.5,.5))]); C.act(hang,pos=[(.10,0),(.62,.85,HEAVE)]); C.act(bench,pos=SINKB); C.cut(strip,'foot','x',over=True); C.strip=strip; C.act(strip,pos=[(0,0),(.02,.002,LIN)])
    tt=np.linspace(0,SEC,2000); X=np.array([abs(C.center(o)[0]-CX) for o in fins]); C.act(fins,pos=[(0,0),(.26,.42,bez(.35,.6))],each=True,lag=list(np.interp(np.maximum(X,4.8),np.maximum(RC(tt),RF(tt))+np.arange(2000)*1e-6,tt)-.10))
    # 다음 방: 원탁, 의자, 계단 좌석, 천장 테
    rg=lambda r0,r1,z0,z1:(lambda c:(near(c)>r0)&(near(c)<r1)&(c[:,2]>z0)&(c[:,2]<z1)); C.slat=C.split('k3','mo_slat',where=rg(0,2.45,.03,.72)); C.table=[C.split('k3s','mo_table',where=rg(0,3.1,.0,.8)),C.split('k3g','mo_tableg',where=rg(0,3.1,.0,.2))]
    rings=C.pieces('k3s','mo_ring',where=rg(0,4.8,2.75,3.3),mat='kli_ash'); rr=[float(np.ptp(C.bounds(o)[:,0]))/2 for o in rings]; C.act(rings,pos=[(0,.42),(.34,0,bez(.3,.45))],show=(0.,None),each=True,lag=list(np.interp(np.array(rr),RC(tt)+np.arange(2000)*1e-6,tt)-.06))
    ang=lambda c:np.degrees(np.arctan2(c[:,1]-m.C3[1],c[:,0]-m.C3[0])); low=lambda c:(near(c)<5.0)&(np.abs(ang(c)+43)>7.2); tier=[[C.split(q,f'mo_t{j}_{q}',where=(lambda c,j=j:rg(4.25,5.8,.0,1.)(c)&(low(c) if j==0 else ~low(c)))) for q in('k3','k3s','k3g')] for j in(0,1)]
    top=lambda o:float((get(o.data.vertices,'co',len(o.data.vertices),3,'f4')@np.array(C.inv@o.matrix_world)[:3,:3].T+np.array(C.inv@o.matrix_world)[:3,3])[:,2].max()); dp=[max(top(o) for o in q if o)+.02 for q in tier]; print('계단 좌석 높이',dp,flush=True); C.act(tier[0],pos=[(1.80,-dp[0]),(2.20,0,bez(.3,.42))],show=(1.80,None)); C.act(tier[1],pos=[(1.86,-dp[1]),(2.36,0,bez(.3,.42))],show=(1.86,None))          # 바닥 밑에 다 들어가는 깊이에서 떠난다
    ch=C.find('kli_chair'); fo=C.find('i_kli_tubb'); C.set=C.find('i_kli_set'); C.near=[]
    for o in ch+fo:                                      # 보이는 쪽 의자는 화면 밖에서 차례로 미끄러져 들어와 멎고, 원탁 뒤의 의자는 계단 좌석과 함께 올라온다
        c=C.center(o)-np.array([*m.C3,0]); a=math.degrees(math.atan2(c[1],c[0])); k=4.5/math.hypot(c[0],c[1]); g=(a-133+180)%360-180; near_=-85<g<92; s=1.36+.0022*(g+85)
        if near_: C.act([o],pos=[(s,(c[0]*k,c[1]*k,0)),(s+.80,(0,0,0),bez(.16,.30,.12,1.))],rot=[(s+.1,150 if g>0 else -150),(s+.92,0,bez(.3,.4))] if o in ch else None,pivot=tuple(C.center(o)),show=(s,None)); C.near+=[o]
        else: h_=max(.95,float(C.bounds(o)[:,2].max())+.02); C.act([o],pos=[(1.74,-h_),(2.16,0,bez(.3,.42))],show=(1.74,None))
    C.act(C.set,size=[(1.74,(.3,.3,.02)),(2.06,(1,1,1),bez(.25,.45))],each=True,lag=lambda c:.012*((math.degrees(math.atan2(c[1]-m.C3[1],c[0]-m.C3[0]))+230)%360)/20); vs=[o for o in C.find('i_ceramic_vase','i_brass_vase',room=1) if np.hypot(*(C.center(o)[:2]-np.array(m.C3)))<1]; C.act(vs,pos=[(1.70,-.62),(2.08,0,bez(.25,.42))],each=True,lag=[0,.04,.08][:len(vs)])
    C.halo=[C.find('kli_hb'+q,'kli_hg'+q) for q in'abc']; C.wire=C.find('kli_hca','kli_hcb','kli_hcc')
    for q,O,i in zip('abc',C.halo,range(3)): C.cut(O,'sh'+q,'a',c=tuple(halo(i,0).translation[:2]))
    C.cut(C.wire,'wz','z',over=True); C.dup([q for O in C.halo for q in O]+C.wire+C.table+[C.slat]+rings+C.near+[o for q in tier for o in q if o])
    # 새로 만드는 것: 판(검은 유리와 나무 테), 받침, 테두리 불빛, 레일
    circ=lambda r:ring_pts(np.stack([CX+r*np.cos(np.linspace(0,2*math.pi,721)[:-1]),CY+r*np.sin(np.linspace(0,2*math.pi,721)[:-1])],-1),-143.,n); cap=lambda r,a=.1:capsule_pts(ln,r,n,-143.,-a,a)
    C.E=[(cap(a),circ(b)) for a,b in((1.02,1.97),(1.02,3.0),(.92,2.27),(.965,2.36))]; C.RL=(cap(1.35,.2),circ(4.70)); ash=moved('kli_ash','mo_ash',(OX,0,0)); C.pl=C.grid('mo_plate',PLATE,n,discmat(C),wrap=True); C.wd=C.grid('mo_wood',PLATE,n,ash,wrap=True); C.ft=C.grid('mo_foot',2,n,M['kli_char'],wrap=True); C.rim=C.grid('mo_rim',2,n,rimmat(C),wrap=True,light='glow'); C.rail=C.tubes('mo_railt',2,n+1,M['r_blk'],seg=12)
    # 사람의 선 → 고리
    m1=bpy.data.materials.new('mo_line'); m1.use_nodes=True; N=NT(m1.node_tree); p=m1.node_tree.nodes['Principled BSDF']; at=lambda k:N.n('ShaderNodeAttribute',{'attribute_type':'GEOMETRY','attribute_name':k}); st=[(0,'#ff2a10'),(.3,'#ff4c24'),(.6,'#ff8a4a'),(.82,'#ffbe86'),(1,'#ffeedd')]; p.inputs['Base Color'].default_value=hexc('#1a0f0c'); p.inputs['Roughness'].default_value=.4; haze(m1)
    hx=at('h').outputs['Fac']; hc=N.mix(N.math('GREATER_THAN',hx,1.5),N.mix(N.math('GREATER_THAN',hx,.5),hexc('#ff5a30'),hexc('#ffa860')),hexc('#fff0dc')); m1.node_tree.links.new(N.mix(at('q').outputs['Fac'],N.ramp(at('c').outputs['Fac'],st),hc),p.inputs['Emission Color']); m1.node_tree.links.new(at('g').outputs['Fac'],p.inputs['Emission Strength'])
    C.ln=C.tubes('mo_man',18,NP,m1,seg=12,light='glow',attrs=('q','c','g','h')); C.dot=C.tubes('mo_dot',6*len(MK),9,M['kli_mk'],seg=16,light='glow'); C.bx=C.tubes('mo_box',72,2,M['kli_skel'],seg=6,light='glow'); C.tr=C.tubes('mo_trace',6,91,M['kli_trace'],seg=8,light='glow')
    C.J0=[joints(ln,u) for u in U5]; C.J1=[{k:np.array([float(ln.at(u))+v[0]*KS,v[1]*KS,.17+v[2]*KS]) for k,v in upright().items()} for u in U5]; C.PL=ln.xyz(np.array([[joints(ln,i/90)[k] for i in range(91)] for k in('wrL','wrR','head','hpL','knL','elL')]))
    P,_,_=ring6(C,9.); C.az=np.arctan2(P[:,1]-CY,P[:,0]-CX)-TURNS; C.ri=np.tile([2,1,0],6); C.col=np.repeat(ln.at(U5)/ln.L,3); C.dl=np.tile([.0,.05,.11],6)      # 머리 → 상아색 고리, 팔 → 주황 고리, 다리 → 붉은 고리
def ring_at(C,g,t):
    """획마다 제 고리에서 차지하는 호(한 사람에 60도) → (점, 방위각)"""
    s=np.linspace(0,1,NP); th=np.repeat(C.az,3)[:,None]+TURNS*float(SPIN(t))-math.radians(60)*(.5-s); P=np.zeros((18,NP,3))
    for i in range(3): T=np.array(halo(i,g)); k=C.ri==i; a=th[k]; q=np.stack([2.35*np.cos(a),2.35*np.sin(a),np.full(a.shape,-.012)],-1); P[k]=q@T[:3,:3].T+T[:3,3]
    P[...,0]-=OX; return P,th
def lines(C,t):
    """여섯 사람의 선 18가닥. 먼저 옆으로 벌어져 이웃과 끝이 이어지고(물결 고리 셋), 그다음 떠오르며 판판한 고리로 펴진다 → 점 (18,NP,3), (원래 자리, 뼈대, 벌어진 정도, 펴진 정도, 방위각)"""
    ln=C.lane; st=[float(HEAVE(np.clip((t-.015*(5-i))/.46,0,1))) for i in range(6)]; P6,T6,H6=ring6(C,t); J=[]; up=.59*float(RISE(t))
    for i,(a,b,w) in enumerate(zip(C.J0,C.J1,st)):
        f=float(ln.at(U5[i])); n_=np.array([-T6[i][1],T6[i][0]]); q={}
        for k in a: v=a[k]+(b[k]-a[k])*w; q[k]=np.array([*(P6[i]+T6[i]*(v[0]-f)+n_*v[1]),v[2]])
        for k,h in(('wrL',H6[i+1]),('wrR',H6[i])): e0=(h-(P6[i]+T6[i]*(b[k][0]-f)))*w; q[k][:2]+=e0; q['el'+k[2]][:2]+=e0*.5
        for k in q: q[k][2]+=up          # 올라오는 원탁을 딛고 서 있다
        J.append(q)
    sg=np.sign(ring6(C,1.)[1]@ln.d); w=s1(.80,1.08,t); D=ln.d*sg[:,None]*(1-w)+T6*w; A=np.concatenate([strokes(q,D[i]/np.linalg.norm(D[i])) for i,q in enumerate(J)]);          # 머리 테는 보는 쪽을 향하다가 벌어질 때 제 방향으로 돌아선다
    s=np.abs(2*np.linspace(0,1,NP)-1); B,th=ring_at(C,KL().union(I.T0+float(VT(t))),t)
    h=OPEN(np.clip((t-.92-C.dl[:,None])/.44,0,1))+0*s; v=FLAT(np.clip((t-1.10-C.dl[:,None]+.05*(1-s))/.52,0,1)); x,y=A[...,0]-CX,A[...,1]-CY; ra,aa=np.hypot(x,y),np.arctan2(y,x); aa=th+(aa-th+math.pi)%(2*math.pi)-math.pi; bx,by=B[...,0]-CX,B[...,1]-CY; rb,ab=np.hypot(bx,by),np.arctan2(by,bx); ab=th+(ab-th+math.pi)%(2*math.pi)-math.pi
    a_=aa+(ab-aa)*h; r_=ra+(rb-ra)*h; P=np.stack([CX+r_*np.cos(a_),CY+r_*np.sin(a_),A[...,2]+(B[...,2]-A[...,2])*v],-1); return P,(A,J,h,v,th)
def pose(C,u):
    t=C.t; ln=C.lane; C.show(C.gone,False)
    # 사람: 상자를 놓고 일어나 손을 맞잡고, 이웃과 이어져 고리로
    P,(A,J,h,e,a)=lines(C,t); s=np.linspace(0,1,NP); hot=2.4+2.88*np.maximum(.5+.5*np.sin(a-3.5),0)**6; on=t<2.24
    k=lambda v:np.asarray(v)[...,None]; glow=s1(.45,.85,t); rad=.0165+.006*glow+(.0065)*e; rad=rad-.003*(1-e)*(np.tile([1,0,0],6)[:,None]*(np.abs(s-.5)<.17))
    C.ln.set(P if on else None,rad,q=k(e),c=k(np.repeat(C.col[:,None],NP,1)),g=k((.5+1.5*glow)+(hot-.5-1.5*glow)*e**1.5),h=k(np.repeat(C.ri[:,None]*1.,NP,1)))
    if t<1.5:
        o=[]; r=[]
        for f in range(6):
            G=J[f]
            for k_,r_ in zip(MK,MR):
                q=G[k_]; j=f*3+(0 if k_ in('neck','head') else 1 if k_[:2] in('sh','el','wr') else 2); d=np.linalg.norm(A[j]-q,axis=-1); i_=int(np.argmin(d)); o.append(q+P[j,i_]-A[j,i_]); r.append(r_*(1-min(1.,float(h[j,i_])*1.8)))
        C.dot.set(*balls(np.array(o),np.array(r)))
    else: C.dot.set(None)
    if t<.62:                                           # 상자: 단 위에 내려놓고 납작하게 접힌다
        V=[]
        for f in range(6):
            b=boxat(C.J0[f]); t0=.03+.012*(5-f); z0=b[2]-.1445; x=np.clip((t-t0)/(.07+.24*math.sqrt(max(z0-.18,0)/1.1)),0,1); z=z0+(.180-z0)*float(x)**2; h=.003+.286*(1-s1(.36,.56,t)); c=b+BE; c[:,2]=z+(BE[:,2]+.1445)/.289*h; V+=[[c[a],c[b_]] for a,b_ in BX]
        C.bx.set(ln.xyz(np.array(V)),.0075*(1-s1(.50,.61,t)))
    else: C.bx.set(None)
    v=float(Keys((.04,0),(.52,1,bez(.4,.6)))(t)); C.tr.set(C.PL if v<1 else None,.0062,cut=(v,1))
    # 단 → 원탁. 나무 테는 검은 단의 가장자리에서 얇게 자라 나와 두꺼워진다
    r=float(ROUND(t)); h=float(RISE(t)); b=t<TT; C.show(C.table,not b); C.show(C.slat,t>1.30); top=.16+.59*h; E=[x+(y-x)*r for x,y in C.E]; c=E[1].mean(0)
    if b:
        C.pl.set(plate(E[0],E[0]*.98+c*.02,[top-.003*r,.06+.62*h,.06+.62*h],c)); th=.0015+.0485*s1(.02,.45,r); C.wd.set(plate(E[1],E[0],[top-.0005,top-th,top-th],c,hole=E[0])) ; f=lambda p,z:np.concatenate([p,np.full((len(p),1),z)],-1); C.ft.set(np.stack([f(E[2],top-.09+.04*h),f(E[2],.021)])[:,::-1]); C.rim.set(np.stack([f(E[3],.030),f(E[3],.058-.008*r)]))
    else: C.pl.set(None); C.wd.set(None); C.ft.set(None); C.rim.set(None)
    C.move([C.slat],Matrix.Diagonal((1,1,1,1)) if not b else TR((0,0,.02))@Matrix.Diagonal((1,1,max((top-.07)/.68,.05),1))@TR((0,0,-.02)))
    q=float(Keys((.50,0),(1.42,1,HEAVE))(t)); L=C.RL[0]+(C.RL[1]-C.RL[0])*q; C.rail.set(np.repeat(np.concatenate([np.concatenate([L,L[:1]]),np.full((len(L)+1,1),2.84+.03*q)],-1)[None],2,0) if t<1.86 else None,np.array([.024-.012*s1(1.4,1.7,t),1e-5]))
    C.show(C.strip,t<.76); C.turn(dk=1-r,foot=19.8+5.3*float(HEAVE(np.clip((t-.12)/.62,0,1))) if t>.1 else 19.,wz=3.4-2.*s1(1.42,1.80,t))
    for i,c_ in enumerate('abc'): x=s1(1.60+.06*i,2.12+.06*i,t); C.show(C.halo[i],x>0); C.turn(**{'sh'+c_:-1+362*x})
    # 로봇: 접히고 작업대와 함께 내려간다
    for i in range(3): w=float(HEAVE(np.clip((t-.02-.04*i)/.50,0,1))); C.rb.pose(i,mixq(C.rb.q0[i],C.rb.fold[i],w),float(Keys(*SINKB)(t)+Keys((.46,0),(.74,-.72,bez(.45,.7)))(t)))
