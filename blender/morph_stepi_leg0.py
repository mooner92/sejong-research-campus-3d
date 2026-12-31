"""시스템혁신(STEPI_0, 기술 별자리) → 혁신성장(STEPI_1, 양자컴퓨터): 얽힌 관계를 당겨 줄을 세우면 기술이 된다
돋보기가 고리 레일을 타고 비켜 천장으로 걷힌다 → 금판이 겹친 채 내려오며 위 단부터 제 높이에 하나씩 남는다. 판이 지나간 높이의 얽힌 선이 한 가닥씩 곧은 배선이 되어 두 판 사이에 걸리고, 별은 판 테두리의 볼트가 된다. 구 한가운데의 등은 눌려 내려가 칩 속으로 들어간다
→ 기계 뒤로 막이 드리우고, 천장의 빛살과 바닥의 황동 살이 기계에서 뻗어 나가며 방이 바뀐다. 은하 벽은 한 장의 미닫이가 되어 왼쪽 문틀 속으로 들어가고 뒤에 있던 원형창 벽이 열린다 → 전시대가 미끄러져 와 선다 → 칩과 받침에 불이 들어온다
거꾸로: 같은 장을 1.2배로 되돌린다(금판이 접혀 오르며 배선이 풀려 구가 되고, 돋보기가 내려와 앞에 선다)
  python morph2.py morph_stepi_leg0 strip"""
from morph2 import *
from morph_stepi_kit import *
pi=math.pi; K='STEPI'; I0=0; SEC=2.4; OFF=(17.7,.1); SOFT_EDGE=.06
C0=np.array([9.5,6.0]); CZ=1.93; EYE=(3.0,12.85); A0=math.degrees(math.atan2(EYE[1]-C0[1],EYE[0]-C0[0]))
# ---- 앞 방의 연결망(inst_stepi.room1 의 식)
_r=ST.R_(7); CORE=np.array([tuple(p) for p in ST.fib(170,1.32,(9.5,6.0,1.93),1,.035)]); _E=sorted(ST.knn([Vector(p) for p in CORE],5)); _r.shuffle(_E); NE=len(_E); KF=NE*2//5; EDG=np.array(_E)
# ---- 시간표
H=Keys((.18,3.95),(1.30,HZ[5],bez(.30,.42))); GAP=.05; _t=np.linspace(0,3,3001); _h=np.array([H(q) for q in _t])
def hs(t):
    """단마다의 높이: 겹친 채 내려오다 제 높이에서 남는다"""
    w=.055; q=np.array([float(H(t))+(5-i)*GAP for i in range(6)])-HZ; q[5]=float(H(t))-HZ[5]; o=HZ+np.where(q/w>30,q,w*np.log1p(np.exp(np.minimum(q/w,30)))); o[5]=HZ[5]+q[5]; return o
hit=lambda z:np.interp(-np.asarray(z),-_h[180:1301],_t[180:1301])                                 # 맨 아래 판이 높이 z 를 지나는 때
GAL=Keys((1.22,0),(2.04,11.0,HEAVE))                                                              # 은하 벽이 왼쪽 문틀 속으로 미끄러져 들어가는 길
SWAP=1.98                                                                                         # 진짜 배선으로 바꿔 끼우는 때(모양이 이미 같다)
G={}
def setup(C):
    global C_; C_=C; G.clear(); D=bpy.data.objects; c0=np.array([*C0,CZ])
    # ---- 연결망에서 가운데 구만 떼기
    mid=(CORE[EDG[:,0]]+CORE[EDG[:,1]])/2
    def nearp(P,r): return lambda c:np.concatenate([(((c[i:i+4000,None]-P[None])**2).sum(-1).min(1)<r*r) for i in range(0,len(c),4000)]) if len(c) else np.zeros(0,bool)
    rad=lambda c:np.sqrt(((c-c0)**2).sum(1)); core=[]; beads=[]; kern=[]
    for o in('s1s','s1g'):
        n1=nearp(mid,.021); n2=nearp(CORE,.036); zone=lambda c:rad(c)<1.6
        def sel(f):
            def g(c): k=np.zeros(len(c),bool); z=np.nonzero(zone(c))[0]; k[z]=f(c[z]); return k
            return g
        core.append(C.split(o,'mo_core_'+o,where=sel(n1),mat=('stepi_lfil','stepi_brass'))); beads.append(C.split(o,'mo_bead_'+o,where=sel(n2),mat=('stepi_hw','stepi_hv','stepi_brass')))
    kern=[C.split('s1s','mo_kw',where=lambda c:rad(c)<.86)]; ball=C.split('stepi_core_gl','mo_ball',where=lambda c:rad(c)<.2); kern.append(D['stepi_core_gl']); G['kern'],G['ball']=[o for o in kern if o],[ball]; C.dup(G['kern']+G['ball']); C.keep(G['kern']+G['ball'])
    C.only(core+beads,'A'); G['hide']=core+beads; print('선',NE,'떼어 낸 면',[len(o.data.polygons) for o in core+beads+G['kern']+G['ball']],flush=True)
    # ---- 선 하나하나가 배선 한 가닥이 된다: 높은 선은 위 단으로, 낮은 선은 칩으로
    # 선은 464 가닥, 배선은 546 가닥: 맨 아래 선들은 두 가닥이 겹쳐 있다가 갈라진다
    W=wires(); NW=len(W); no=np.argsort(-mid[:,2],kind='stable'); k=0; pe=np.zeros(NW,int); st=np.array([w[0] for w in W])
    for s in range(6):
        n=78 if s<5 else NE-390; e=no[k:k+n]; k+=n; w=np.nonzero(st==s)[0]; aw=np.array([math.atan2(*W[i][2].mean(0)[[1,0]]) for i in w]); w=w[np.argsort(aw)]; e=e[np.argsort(np.arctan2(mid[e,1]-C0[1],mid[e,0]-C0[0]))]; pe[w]=e[(np.arange(len(w))*len(e)/len(w)).astype(int)]
    ed=EDG[pe]; mz=mid[pe,2]; a,b=CORE[ed[:,0]],CORE[ed[:,1]]; up=a[:,2]>b[:,2]; lo=np.where(up[:,None],b,a); hi=np.where(up[:,None],a,b); v=np.linspace(0,1,20)[None,:,None]; G['seg']=lo[:,None]*(1-v)+hi[:,None]*v
    P=np.stack([w[2] for w in W]); P[...,0]+=C0[0]; P[...,1]+=C0[1]; G['path']=P; G['st']=st; G['line']=P[:,:1]*(1-v)+P[:,-1:]*v; G['t0']=hit(np.clip(mz+.10,HZ[5]+.12,3.3)); G['t0']=np.where(st==5,np.minimum(G['t0'],1.02+.10*np.random.RandomState(1).rand(NW)),G['t0'])
    fil=pe<KF; gold=np.array([w[1] for w in W])>0; G['r0']=np.where(fil,.0055,.0085); twin=np.ones(NW,bool); twin[np.unique(pe,return_index=True)[1]]=False; G['r0'][twin]=.001; G['r1']=np.where(st==5,.0050,.0058); G['tb']=[]
    for nm,f,g in(('fs',True,False),('fg',True,True),('bs',False,False),('bg',False,True)):
        j=np.nonzero((fil==f)&(gold==g))[0]; m=newmat('mo_w'+nm,'#ffffff',.22,metal=.85,emit=1.); N,p=nt(m); q=N.n('ShaderNodeAttribute',{'attribute_type':'GEOMETRY','attribute_name':'q'}).outputs['Fac']; m.node_tree.links.new(N.mix(q,hexc('#ffc27a' if f else '#ecca90'),hexc('#ffc850' if g else '#e2e5ea')),p.inputs['Base Color']); p.inputs['Emission Color'].default_value=hexc('#ffc27a'); m.node_tree.links.new(N.math('MULTIPLY',N.math('SUBTRACT',1.,q),1.9 if f else 0.),p.inputs['Emission Strength'])
        G['tb'].append((C.tubes('mo_wire'+nm,len(j),20,m,seg=6,light='glow'),j))
    # ---- 별 → 판 테두리의 볼트
    no=np.argsort(-CORE[:,2],kind='stable'); G['bt']=np.zeros((170,3)); G['bp']=np.zeros(170,int)
    for s in range(5): e=no[34*s:34*(s+1)]; aa=np.sort(np.arange(34)*2*pi/36)-pi; e=e[np.argsort(np.arctan2(CORE[e,1]-C0[1],CORE[e,0]-C0[0]))]; G['bt'][e]=np.stack([C0[0]+(QR[s+1]-.05)*np.cos(aa),C0[1]+(QR[s+1]-.05)*np.sin(aa),0*aa],-1); G['bp'][e]=s+1
    G['b0']=hit(np.clip(CORE[:,2]+.05,HZ[5]+.12,3.3)); G['bead']=[]
    for o in beads:
        if o: g=Rig(C,o); g.i=np.concatenate([((g.P0[i:i+4000,None]-CORE[None])**2).sum(-1).argmin(1) for i in range(0,len(g.P0),4000)]); g.d=g.P0-CORE[g.i]; G['bead'].append(g)
    # ---- 돋보기: 레일을 타고 비켜 천장으로
    G['loupe']=[D[n] for n in('stepi_lens','stepi_lens_rim','stepi_lens_yoke')]; G['rail']=[D['loupe_rail'],D['stepi_field'],D['stepi_reveal'],D['stepi_revealg']]; C.only(G['loupe']+G['rail'],'A'); C.keep(G['loupe']+G['rail'])
    # ---- 나머지 별자리(세 무리와 다리, 낱별)는 매단 줄이 감겨 올라가 천장으로 든다
    zone=lambda c:(c[:,2]>1.15)&(c[:,2]<3.55)&(c[:,0]>2)&(c[:,0]<17.5)&(c[:,1]<10.9)&(c[:,1]>.9); S_=np.array([(5.6,8.5),(13.2,8.6),(10.6,2.3)])
    def by(c): d=np.hypot(c[:,None,0]-S_[None,:,0],c[:,None,1]-S_[None,:,1]); k=d.argmin(1); return np.where(d.min(1)<.75,k,3+np.where(np.hypot(c[:,0]-C0[0],c[:,1]-C0[1])<1.7,0,1+k))
    rise=C.pieces('s1s','mo_rs',where=zone,mat=('stepi_brass','stepi_steel','stepi_copper'),by=by)+C.pieces('s1g','mo_rg',where=zone,mat=('stepi_lfil','stepi_hw','stepi_hv','stepi_hopal'),by=by); C.only(rise,'A'); print('걷히는 무리',len(rise))
    for o in rise: i=int(o.name.rsplit('_',1)[1]); C.act([o],pos=[(0,0),(.80,2.7,bez(.45,.55))],lag=(.12,.02,.16,.0,.10,.08,.18)[i])
    # ---- 앞의 둥근 의자는 바닥으로, 망원경과 안내대는 옆으로
    an=lambda c:np.degrees(np.arctan2(c[:,1]-C0[1],c[:,0]-C0[0])); ben=lambda c:(lambda r,a:(r>4.72)&(r<5.32)&(a>94)&(a<148)&(c[:,2]>.03)&(c[:,2]<.62))(np.hypot(c[:,0]-C0[0],c[:,1]-C0[1]),an(c)); O=[C.split(o,'mo_ben',where=ben) for o in('s1_cush','s1','s1s','s1g')]; C.only([o for o in O if o],'A'); C.act(O,pos=[(.10,0),(.70,-.62,SINK)])
    tel=[o for o in C.find('scope',room=0) if np.hypot(*(C.center(o)[:2]-(5.6,2.35)))<1.8]; C.only(tel,'A'); C.act(tel,pos=[(.12,(0,0,0)),(.82,(-3.4,-.4,0),bez(.5,.6))])
    l0=near(C,9.4,.95,.6,1.6,('lec','scr')); C.only(l0,'A'); C.act(l0,pos=[(1.02,(0,0,0)),(1.55,(2.4,0,0),SOFT)]); l1=near(C,14.9,10.2,.6,1.6,('lec','scr')); l2=near(C,31.3,10.75,.6,1.6,('lec','scr')); d=np.array([31.3-17.7-14.9,10.65-10.2,0]); C.only(l1,'A'); only(C,l2,'B'); C.act(l1,pos=[(1.35,(0,0,0)),(2.2,tuple(d),HEAVE)]); C.act(l2,pos=[(1.35,tuple(-d)),(2.2,(0,0,0),HEAVE)]); print('망원경',len(tel),'안내대',len(l0),len(l1),len(l2))
    # ---- 은하 벽은 한 장의 미닫이다: 왼쪽 문틀 속으로 밀려 들어가며 뒤의 원형창 벽을 연다. 통로의 선은 두 방이 0.1 m 어긋나 있어 미리 옮겨 둔다
    O=[C.split(o,'mo_gal_'+o,where=lambda c:(c[:,0]>17.8)&(c[:,0]<17.96)&(c[:,1]>.4)&(c[:,1]<11.3)&(c[:,2]>.09)) for o in('s1','s1g')]; print('은하 벽',[len(o.data.polygons) for o in O]); C.cut(O,'gal','y'); C.dup(O); G['gal']=C.keep(O)
    O=[C.split(o,'mo_lane_'+o,where=lambda c:c[:,1]>10.9) for o in('lane','laneg')]; only(C,O,'A'); C.act(O,pos=[(.10,(0,0,0)),(1.0,(0,-OFF[1],0),SOFT)])
    # ---- 양자컴퓨터
    G['p']=[D[f'q_p{i}'] for i in range(6)]; G['s']=[D[f'q_s{i}'] for i in range(5)]; G['w']=[D[f'q_w{i}'] for i in range(5)]+[D['q_bw']]; L=[o for o in D if o.type=='LIGHT' and o.light_linking.receiver_collection and o.light_linking.receiver_collection.name.startswith('stepi_quantum')]; rr=lambda c:np.hypot(c[:,0]-QC[0],c[:,1]-QC[1])
    # 배선 묶음 속의 구리 관과 코일은 배선이 아니므로 처음부터 단과 함께 내려온다. 새로 만든 배선도 기계만 비추는 조명을 받는다(기계가 내려오는 만큼 켠다)
    ck=np.array([(QC[0]+1.42*.27*math.cos(k*2*pi/3+.9),QC[1]+1.42*.27*math.sin(k*2*pi/3+.9)) for k in range(3)]); G['xs']=[(C.split('q_w0','mo_cop',mat='stepi_copper'),0),(C.split('q_w1','mo_coil',where=lambda c:np.hypot(c[:,None,0]-ck[None,:,0],c[:,None,1]-ck[None,:,1]).min(1)<1.42*.088,whole=True),1)]; print('관과 코일',[o and len(o.data.polygons) for o,_ in G['xs']])
    kq=bpy.data.collections['stepi_quantum']; [kq.objects.link(o) for o in [g.o for g,_ in G['tb']]+[g.o for g in G['bead']]]; G['el']=[(o.data,o.data.energy) for o in L]
    for o in [g.o for g,_ in G['tb']]+[g.o for g in G['bead']]: o.visible_transmission=False                                 # 방의 연결망처럼 돋보기 유리에는 비치지 않는다
    can=[C.split(o,'mo_can',where=lambda c:(rr(c)<1.93)&(c[:,2]>3.0)) for o in('q_base','q_g')]; base=[C.split(o,'mo_base',where=lambda c:(rr(c)<1.75)&(c[:,2]<.3)) for o in('q_base','q_g')]+[D['q_ring']]; rail=[C.split('q_base','mo_rail',where=lambda c:(rr(c)<2.0)&(c[:,2]<.8))]; C.dim([can[1]],('stepi_lsoft','stepi_lw'),'canlit'); C.dim([base[1]],('stepi_lv',),'baselit')
    C.act(can,pos=[(.02,.46),(.46,0,HEAVE)]); C.act(base,pos=[(.98,-.24),(1.46,0,HEAVE)]); C.act(rail,pos=[(1.18,-.78),(1.72,0,HEAVE)]); print('조명',len(L))
    # ---- 막: 금판이 내려오는 높이에 맞춰 기계 뒤로 드리운다(가운데가 앞서고 양옆이 따른다)
    bn=lambda c:np.floor((wrap(np.degrees(np.arctan2(c[:,1]-QC[1],c[:,0]-QC[0]))+45)+64)/3.9); cur=[q for o in('q_base','q_g') for q in C.pieces(o,'mo_cur_'+o,where=lambda c:(rr(c)>2.46)&(rr(c)<2.74),by=bn)]; G['cur']=[(o,(int(o.name.rsplit('_',1)[1])+.5)*3.9-64) for o in cur]; C.keep(cur); C.dim(cur,('stepi_ldim','stepi_lv'),'curlit'); print('막',len(cur))
    C.dup(G['p']+G['s']+G['w']+[o for o,_ in G['xs']]+can+base+rail+cur+L); C.keep(G['p']+G['s']+G['w']+[o for o,_ in G['xs']])
    # ---- 전시대: 창가 셋은 오른쪽에서, 안쪽 둘은 막 뒤에서 미끄러져 나와 선다
    for (x,y),d,t0,t1 in(((22.9,5.5),(-2.9,.2),1.46,2.24),((24.5,4.0),(-4.4,.2),1.40,2.16),((26.0,2.55),(-5.4,0.),1.34,2.08),((32.3,8.9),(0,-5.4),1.42,2.20),((33.3,5.9),(0,-3.2),1.50,2.14)):
        O=near(C,x,y,.55,2.3); underglow(C,O,(x,y),x==22.9); C.dim([o for o in O if o.type=='MESH'],('stepi_lv','stepi_lsoft','stepi_lw','stepi_lplasma'),'vitlit'); C.dup(O); C.act(O,pos=[(t0,(*d,0)),(t1,(0,0,0),bez(.30,.34))],show=(t0,None)); print('전시대',x,[o.name for o in O],flush=True)
FALLC=Keys((.34,3.56),(1.24,0,bez(.36,.42)))
def pose(C,u):
    t=C.t; C.show(G['hide'],False); h=hs(t); c=(*QC,)
    # 돋보기
    f=math.radians(float(Keys((.0,0),(.62,98,bez(.40,.55)))(t))); z=float(Keys((.30,0),(.98,2.5,bez(.45,.6)))(t)); C.move(G['loupe'],TR((*C0,z))@Matrix.Rotation(f,4,'Z')@TR((-C0[0],-C0[1],0))); C.move(G['rail'][:1],TR((0,0,.5*s1(.30,.72,t)))); C.show(G['loupe'],t<1.0); C.show(G['rail'][1:],t<.8)
    # 단, 기둥, 배선
    for i,o in enumerate(G['p']): C.move([o],TR((0,0,h[i]-HZ[i])))
    for i,o in enumerate(G['s']): k=max(h[i]-h[i+1],.02)/(HZ[i]-HZ[i+1]); C.move([o],TR((*c,h[i]))@Matrix.Diagonal((1,1,k,1))@TR((-c[0],-c[1],-HZ[i])))
    for o,i in G['xs']: k=max(h[i]-h[i+1],.02)/(HZ[i]-HZ[i+1]); C.move([o],TR((*c,h[i]))@Matrix.Diagonal((1,1,k,1))@TR((-c[0],-c[1],-HZ[i])))
    for d,e in G['el']: d.energy=e*glim(s1(.35,1.35,t))
    C.show(G['w'],t>=SWAP); off=t>=SWAP
    w=HEAVE(np.clip((t-G['t0'])/np.where(G['st']==5,.46,.42),0,1)); s=G['st']; hx=np.r_[h,h[5]-1.]; lo,hi=np.where(s<5,HZ[np.minimum(s+1,5)],HZ[5]-1.),HZ[s]; l1,h1=hx[s+1],hx[s]; k=(h1-l1)/(hi-lo); slack=S(.66,1.,w)[:,None,None]; T=G['line']+(G['path']-G['line'])*slack; T[...,2]=l1[:,None]+(T[...,2]-lo[:,None])*k[:,None]; P=G['seg']+(T-G['seg'])*w[:,None,None]; r=G['r0']+(G['r1']-G['r0'])*w; q=S(.35,1.,w)
    for g,j in G['tb']: g.set(None if off else P[j],r[j],q=q[j][:,None,None])
    wb=HEAVE(np.clip((t-G['b0'])/.44,0,1)); B=G['bt'].copy(); B[:,2]=h[G['bp']]+.024; B=CORE+(B-CORE)*wb[:,None]; kb=1-.62*S(.4,1,wb)
    for g in G['bead']: g.set(None if t>2.3 else B[g.i]+g.d*(kb if t<1.9 else kb*(1-s1(1.9,2.28,t)))[g.i][:,None])
    # 가운데 등은 판에 눌려 내려가 칩 속으로
    zb=min(CZ,h[5]-.372); kk=1-.86*float(HEAVE(np.clip((t-.50)/.62,0,1))); m=lambda k,z:TR((*C0,zb))@Matrix.Diagonal((k,k,k*z,1))@TR((-C0[0],-C0[1],-CZ)); C.move(G['kern'],m(kk,1)); C.show(G['kern'],t<1.16); kb=1-.36*s1(.85,1.25,t); C.move(G['ball'],m(kb,1-.35*s1(1.0,1.3,t))); C.show(G['ball'],t<SWAP)
    # 은하 벽
    y=float(GAL(t)); C.move(G['gal'],TR((0,y,0))); C.turn(gal=11.25-y); C.show(G['gal'],t<2.03)
    # 막
    C.show([o for o,_ in G['cur']],t>.34)
    for o,a in G['cur']: C.move([o],TR((0,0,float(FALLC(t-.0032*abs(a))))))
    # 불빛
    v=s1(1.70,2.20,t); M['stepi_chip'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=17*glim(.25*s1(1.2,1.4,t)+.75*v); M['stepi_lring'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=5.5*glim(v); C.turn(canlit=glim(s1(.42,.95,t)),baselit=glim(s1(1.3,1.8,t)))
def arrive(p):
    """그 자리가 다음 방으로 바뀌는 때(초)"""
    q=C_.hull(p); x,y,z=q[...,0],q[...,1],q[...,2]; r=np.hypot(x-C0[0],y-C0[1]); da=np.abs(wrap(np.degrees(np.arctan2(y-C0[1],x-C0[0]))+45)); fl=1.18+np.maximum(r-1.9,0)/9.5+.30*da/180; ce=1.04+np.maximum(r-1.9,0)/8.5+.32*da/180
    far=1.56+.52*np.clip((y-5.)/6.5,0,1.3); win=1.52+.55*np.clip((12.-x)/8.5,0,1.2); cor=2.34-.034*np.clip(x,0,18)
    return np.where(z<.13,fl,np.where((x>17.3)&(y<11.24),far,np.where((x>17.3)&(z<3.2),1.76+.55*np.clip(y-11.3,0,1),np.where((y<1.3)&(z<3.25),win,np.where(y>11.35,cor,np.where(z>2.9,ce,np.minimum(fl,ce)+.05))))))      # 문 너머는 화면 밖으로 나가는 동안 오른쪽부터 바뀐다
def front(p,u,l,pa):
    t=u*SEC; q=snap(p,C_.eye,lambda p:np.hypot(p[...,0]-C0[0],p[...,1]-C0[1])<2.05); k=soft((t-arrive(q))*9.,SOFT_EDGE); r=np.hypot(q[...,0]-C0[0],q[...,1]-C0[1]); a=wrap(np.degrees(np.arctan2(q[...,1]-C0[1],q[...,0]-C0[0]))+45); own=((r<2.02)|((r>2.44)&(r<2.76)&(np.abs(a)<64)))&(q[...,2]>.034)&(q[...,2]<3.36)
    g=C_.hull(q); k=np.where((g[...,0]>17.3)&(g[...,1]<11.24)&(g[...,2]>.05),s1(1.0,1.22,t),k); return np.where(own,s1(1.0,1.8,t),k)      # 은하 벽은 두 겹에 똑같이 있어 빛만 바꾼다
def ease(u):
    """첫 장에는 다음 방에서 베껴 온 기계가 감춰져 있지만 빛나는 면의 빛은 새어 나온다. 그때만 꺼 둔다"""
    v=1e-3 if u<=0 else 1.; C_.G0.update(canlit=v,baselit=v,curlit=v,vitlit=v,gal=-99. if u>=1 else 1e4); return smooth(u)
def layers(u): t=u*SEC; return 'A' if t<1.0 else 'B' if t>2.40 else 'AB'
