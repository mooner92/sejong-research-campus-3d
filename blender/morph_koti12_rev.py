"""철도·항공우주·물류(KOTI_2) → AI모빌리티(KOTI_1): 위로 되돌아갈 때의 전용 안무. 물건과 도우미는 morph_koti12.py 의 것을 그대로 쓴다
도심항공기가 이착륙장에 내려앉고 날개가 느려진다 → 로봇들이 앞으로 굴러 나가고, 고속열차가 전조등을 켜고 무겁게 출발해 오른쪽 화면 밖으로 달려 나간다. 꼬리 뒤로 벌어지는 쐐기 면이 지나간 자리부터 도로 화면이 켜진다 → 자율주행차가 왼쪽에서 앞으로 들어와 빈 회전대에 오르고, 회전대가 이어서 돌아 정면을 보고 선다
엔진은 morph_core_koti12.py 를 그대로 쓰되 카메라의 처음과 끝만 바꾼다: morph_rev_koti12.py 가 띄운다"""
from morph_core_koti12 import *
import morph_koti12 as Z, bmesh
from morph_koti12 import g3,spring,G,CP,CH,RA,WB,YC,NX,OFF,ED,EVR
K='KOTI'; I0=1; N_=124; SEC=N_/48; HZ=Z.HZ; pi=math.pi
TT=np.arange(int(SEC*HZ)+2)/HZ; at=lambda A,t:float(np.interp(t,TT,A)); cum=lambda a:np.r_[0,np.cumsum((a[1:]+a[:-1])/2)/HZ]
rest=1-g3((TT-SEC+.20)/.18); wake=g3(TT/.08)
# ---- 열차: 무겁게 밀려 나가 점점 빨라진다. 꼬리칸은 앞머리를 뒤집어 단다
XC=5.58; LT=12.4+XC; T0,T1,PW=.05,1.45,2.4; TD=NX+LT-20.6                       # 앞머리에서 자른 자리, 열차 길이, 출발, 꼬리가 화면 오른쪽 끝을 지나는 때
TS=TD*np.clip((TT-T0)/(T1-T0),0,None)**PW; TB=spring(np.where(TT>T0,g3((TT-T0)/.22),0),12,.5)
tail=lambda t:NX+LT-at(TS,t)
def edge(t): return tail(t)+.15
Z.XL=0.; Z.VY=.36; Z.edge=edge; Z.SEC=SEC; shape=Z.shape; RNG=Z._rng()
def wid(t): return float(np.clip(abs(edge(t+.02)-edge(t-.02))/.04/24*.45,.10,.45))
def reach(c,t): return float(S(-.35,.35,edge(t)-shape(np.array([c],float))[0]))
def layers(u):
    if u<=0: return 'B'
    if u>=1: return 'A'
    t=u*SEC; e,w=edge(t),.5; return 'B' if e-w>RNG[1] else 'A' if e+w<RNG[0] else 'AB'
def wipe(p,u): t=u*SEC; w=wid(t); return S(-w,w,edge(t)-shape(Z.inroom(p)))
def front(p,u,l,pa=None):
    """1 = 아직 열차 방. 앞으로 갈 때와 같은 약속이라 엔진의 섞는 식을 그대로 쓴다"""
    t=u*SEC; s=wipe(p,u)
    if l=='B':
        s=np.maximum(s,wipe(pa,u)*((pa[...,0]<36.2)|(pa[...,1]<9.5)))
        for c,q,h,k in G['solid_r'](t):
            if c[2]>-1 and k>0: s=np.maximum(s,k*((np.hypot(p[...,0]-c[0],p[...,1]-c[1])<q)&(p[...,2]>.035)&(p[...,2]<h)))
    return s
def late(u): e=edge(u*SEC); return G['evo'] if 0<u<1 and EVR[0]-.5<e<EVR[1]+.5 else []
def ease(u): return float(smooth(u))
# ---- 도심항공기: 날개가 돌기 시작하며 내려와 앉고, 닿은 뒤 느려진다
E0,E1=.02,.84; et=np.clip((TT-E0)/(E1-E0),0,1); EU=-ED*(1-(1-et)**3*(1+3*et)); OM=11*g3(TT/.20)*(1-.88*g3((TT-.66)/.62)); SP=cum(OM); EP=spring(np.where((TT>E0)&(TT<E1),12*et*(1-et)**2,0),10,.6)
# ---- 차: 왼쪽 밖에서 앞으로 들어와 회전대에 오른다. 길의 휨을 회전대가 이어받아 돈다
H1=math.radians(199); C0,C1,CD,CPW=1.10,2.17,13.0,2.2; ct=np.clip((TT-C0)/(C1-C0),0,1); CR=CD*(1-ct)**CPW
def steer(r): return -.33*float(g3(r/1.0)*(1-g3((r-1.9)/4.4)))
def path():
    """멈출 자리에서 거꾸로 거슬러 푼 뒤축의 길(자전거 모형). r = 남은 거리"""
    x,y,h=CP[0]+RA*math.cos(H1),CP[1]+RA*math.sin(H1),H1; o=[]; ds=.01
    for i in range(1700): o.append((x,y,h)); d=steer(i*ds); x-=math.cos(h)*ds; y-=math.sin(h)*ds; h-=math.tan(d)/WB*ds
    return np.array(o)
PA=path(); pth=lambda r:[float(np.interp(r,np.arange(len(PA))*.01,PA[:,k])) for k in range(3)]
def lift(r,ax): x,y,h=pth(r); q=math.hypot(x+(ax-RA)*math.cos(h)-CP[0],y+(ax-RA)*math.sin(h)-CP[1]); return -.077*float(g3((q-2.93)/.20))
HF,HR=(np.array([lift(r,a) for r in CR]) for a in(1.50,RA)); BF,BR=spring(HF-HF[0],19,.42)+HF[0],spring(HR-HR[0],19,.42)+HR[0]
BK=-spring(np.where((TT>C0)&(TT<C1),(1-ct)**(CPW-2)*g3((TT-C0)/.10),0),13,.50)*rest              # 줄이는 동안 앞이 숙고, 서면서 되돌아온다
R0,R1=1.73,2.53; PH=(CH-H1)*(lambda v:v*v*v*(10-15*v+6*v*v))(np.clip((TT-R0)/(R1-R0),0,1)**.82)  # 회전대
# ---- 앞 로봇: 상자를 싣고 앞으로 굴러 오른쪽 앞을 지나 나간다
A0,A1,APW=.03,1.02,2.0
def agpath(p0,h):
    p0=np.array(p0); d=np.array([math.cos(h),math.sin(h)]); P=[p0,p0+1.5*d,np.array((22.4,8.85)),np.array((18.9,9.35))]; v=np.linspace(0,1,400)[:,None]; X=(1-v)**3*P[0]+3*v*(1-v)**2*P[1]+3*v*v*(1-v)*P[2]+v**3*P[3]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]; g=np.gradient(X,axis=0); return X,L,np.unwrap(np.arctan2(g[:,1],g[:,0]))
RD=(3.2,3.8,4.6,6.0); RT=((.10,1.25),(.14,1.30),(.08,1.30),(.05,1.32))            # 나머지 로봇: 유도선을 따라 앞으로 가는 거리, 때
def fade(m):
    """면이 지나간 만큼 켜지는 재질(앞으로 갈 때의 fade 를 뒤집은 것)"""
    N,p=nt(m); v=N.n('ShaderNodeValue'); v.outputs[0].default_value=-99.; k=N.n('ShaderNodeClamp',i0=N.math('ADD',N.math('DIVIDE',N.math('SUBTRACT',Z.fnode(N),v.outputs[0]),.60),.5)).outputs[0]; N.t.links.new(k,p.inputs['Alpha']); return v.outputs[0]
def gate(o,base):
    """꼬리가 가까워지면 등이 차례로 꺼진다"""
    m=base.copy(); m.name='mo_g_'+o.name; o.data=o.data.copy(); o.data.materials.clear(); o.data.materials.append(m); N,p=nt(m); v=N.n('ShaderNodeValue'); f=Z.fnode(N,OFF[0])
    k=N.n('ShaderNodeClamp',i0=N.math('DIVIDE',N.math('ADD',N.math('SUBTRACT',v.outputs[0],f),.3),1.8)).outputs[0]; e=p.inputs['Emission Strength']; src=e.links[0].from_socket if e.links else e.default_value; N.t.links.new(N.math('MULTIPLY',k,src),e); return v.outputs[0]
def setup(C):
    Z.fade,Z.gate=fade,gate; Z.setup(C)
    # 윤축 전시대는 다음 방 겹에만(쐐기 면이 지나며 사라진다)
    ws={o for q in(1,2) for o,_ in G['ws'][q]}; [bpy.data.objects.remove(d) for d,o in C.D if o in ws]; C.D=[(d,o) for d,o in C.D if o not in ws]; C.A={o for o in C.A if _ok(o)}
    # 꼬리칸: 앞머리 부분을 잘라 뒤집어 붙인다
    tf,B,W=G['train']; ti=tf.inverted(); mir=Matrix.Translation((LT,0,0))@Matrix.Diagonal((-1,1,1,1)); new=[]
    for lst in(B,W):
        for o,b in list(lst):
            if o.type!='MESH': continue
            X=[(ti@b@Vector(v)).x for v in o.bound_box]
            if min(X)>XC-.3: continue
            d=o.copy(); d.data=o.data.copy(); d.name='tr_tail_'+o.name; bpy.context.scene.collection.objects.link(d); L=ti@b
            if max(X)>XC+.3:
                bm=bmesh.new(); bm.from_mesh(d.data); Li=L.inverted(); co=Li@Vector((XC,0,0)); no=(L.to_3x3().transposed()@Vector((1,0,0))).normalized(); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=no,clear_outer=True); bm.to_mesh(d.data); bm.free()
            if o.name.startswith('tr_h') and not o.name.startswith('tr_hb'): d.data.materials.clear(); d.data.materials.append(M['koti_r'])
            mb=tf@mir@L; d.matrix_world=mb; lst.append((d,mb)); new.append(d)
    C.dup(new); C.only(new,'B'); print('꼬리칸',len(new),'물체, 열차 길이',LT)
    q=C.inv@G['agv'][4][1]; G['a4r']=agpath((q.translation.x-OFF[0],q.translation.y),math.atan2(q[1][0],q[0][0])); print('앞 로봇 자리',[round(v,2) for v in G['a4r'][0][0]],'방향',round(math.degrees(G['a4r'][2][0])),'길',round(float(G['a4r'][1][-1]),2))
    A_=[o for o,*_ in G['agv']]; bots=[o for o,_ in G['bot'][0]]; at_=lambda M_:tuple(C.inv@M_.translation-C.off)
    G['solid_r']=lambda t:[(at_(o.matrix_world),.62,1.05,1. if o is A_[4] else reach(at_(o.matrix_world),t)) for o in A_+bots]
    for i,(o,b,u0) in enumerate(G['agv']): p=at_(b); print('로봇',i,[round(v,2) for v in p],'방향',round(math.degrees(math.atan2((C.inv@b)[1][0],(C.inv@b)[0][0]))),'면',round(float(shape(np.array(p))),1))
    p=at_(bots[0].matrix_world); print('상자 받는 로봇',[round(v,2) for v in p],'방향',round(math.degrees(math.atan2((C.inv@bots[0].matrix_world)[1][0],(C.inv@bots[0].matrix_world)[0][0]))),'범위',RNG)
def _ok(o):
    try: o.name; return True
    except ReferenceError: return False
def shade(C,t):
    """도로 화면이 아직 켜지지 않은 동안 노을 해가 앞 방 바닥에 비쳐 번쩍이지 않게, 앞 방 겹에서만 해의 거울 반사를 끈다"""
    sd=bpy.data.objects['sun_dusk']; f=G.setdefault('layer0',C.layer)
    def layer(l): f(l); sd.visible_glossy=not(l=='A' and 0<t and edge(t)>21.5); sd.update_tag()
    C.layer=layer
def pose(C,u):
    T=Matrix.Translation; R=Matrix.Rotation; t=u*SEC; mid=0<u<1; bpy.context.view_layer.update(); shade(C,t); far=T((0,0,-60))
    # 차
    r=at(CR,t); x,y,h=pth(r); cc,B,W=G['car']; ci=cc.inverted(); ph=at(PH,t); tt=T((*CP,0))@R(ph,4,'Z')@T((-CP[0],-CP[1],0)); go=ci@C.F@tt@T((x-RA*math.cos(h),y-RA*math.sin(h),.097))@R(h,4,'Z'); k=float(g3((t-1.85)/.5)); st=steer(r)*(1-k)+.16*k
    sq=at(BK,t); bf,br=at(BF,t),at(BR,t); pit=-.034*sq-(bf-br)/WB; bod=go@T((0,0,(bf+br)/2-.010*abs(sq)))@T((0,0,.45))@R(pit,4,'Y')@T((0,0,-.45)); hid=far if t<C0-1e-6 else Matrix(); Mb=hid@cc@bod@ci
    if u>=1: Mb=Matrix()
    for o,b in B: o.matrix_world=Mb@b
    for o,b,ax,ay,a0 in W: J=T((ax,ay,.385)); o.matrix_world=b if u>=1 else hid@cc@go@T((0,0,at(HF if ax>0 else HR,t)))@J@R(st if a0 else 0,4,'Z')@R(-r/.383,4,'Y')@R(-a0,4,'Z')@J.inverted()@ci@b
    on=float(g3((t-C0)/.08)*(1-g3((t-1.95)/.5))) if mid else 0.
    for q,e in G['cl']: q.default_value=e+15*on
    for o,b in G['cs']: o.matrix_world=Mb@b; o.data.energy=150*on
    # 열차
    s=at(TS,t); tf,B,W=G['train']; ti=tf.inverted(); d=at(TB,t); out=mid and tail(t)<15 or u>=1; Mt=(far if out else Matrix())@tf@T((-s,0,-.010*d))@T((9.,0,.6))@R(.007*d,4,'Y')@T((-9.,0,-.6))@ti
    if u<=0: Mt=Matrix()
    for o,b in B: o.matrix_world=Mt@b
    for o,b in W: o.matrix_world=(far if out else Matrix())@tf@T((-s,0,0))@ti@b
    k=float(g3(t/.16)) if mid and not out else 0.
    for q,e in G['tl']: q.default_value=e+16*k
    for o in G['ts']: o.data.energy=420*k
    # 도심항공기
    ef,B,P,H=G['ev']; ei=ef.inverted(); up=at(EU,t); e=at(EP,t); Me=ef@T((0,0,up))@R(.018*e,4,'Y')@R(-.012*e,4,'X')@ei
    for o,b in B: o.matrix_world=Me@b
    sp=at(SP,t)
    for o,b,sg in P: o.matrix_world=Me@b@R(sg*sp,4,'Z')
    for o,b in H: o.matrix_world=b if abs(up)<1e-5 else b@Matrix.Diagonal((1,1,max(.05,(b.to_scale().z-up)/b.to_scale().z),1))
    if u>0 and edge(t)<=EVR[0]-.5:
        for o in G['evo']: o.matrix_world=far@o.matrix_world
    # 물류 로봇: 모두 앞으로 굴러 나간다
    pos,tot=G['pos']; roll=lambda v:R(-.010*float(g3(v/.25)),4,'Y')
    for i,(o,b,u0) in enumerate(G['agv']):
        if i==4:
            X,Lc,hh=G['a4r']; v=float(np.clip((t-A0)/(A1-A0),0,1)); m=float(Lc[-1])*v**APW; q=[float(np.interp(m,Lc,k)) for k in(X[:,0],X[:,1],hh)]; o.matrix_world=b if u<=0 or v<=0 else far@b if v>=1 or u>=1 else C.F@T((q[0]+OFF[0],q[1],.02))@R(q[2],4,'Z')@roll(v); continue
        a,z=RT[i]; v=max(0.,(t-a)/(z-a)); m=RD[i]*v**2.0; o.matrix_world=b if m<1e-5 else C.F@pos(u0+m/tot)@roll(v)
    for q in(1,2):
        for o,b in G['ws'][q]: o.matrix_world=b
    L,b=G['lift']; v=float(np.clip((t-.04)/1.2,0,1)); L.matrix_world=C.F@T((0,-2.5*v**2.0,0))@C.inv@b
    for v in G['cut']: v.default_value=edge(t)-.1 if mid else (99. if u<=0 else -99.)
    for v in G['gate']: v.default_value=edge(t) if mid else 99.
    bot,cg=G['bot']; k=4.4*max(0.,(t-.05)/1.22)**2                               # 상자 받던 로봇도 유도선에 끼어들어 앞 로봇을 따라간다
    for o,b in bot: o.matrix_world=C.F@T((-k,.55*float(g3(k/2.6)),0))@C.inv@b
    for O,c in [([o],o) for o,*_ in G['agv'][:4]]+[([o for o,_ in bot],bot[0][0])]:
        q=C.inv@c.matrix_world.translation-C.off
        if u>0 and reach(tuple(q),t)<=0:
            for o in O: o.matrix_world=far@o.matrix_world
