"""AI 자율제조(KIET_0) → 반도체와 이차전지(KIET_1): 차 바닥에서 배터리를 뽑아내면, 유리문이 돌아 호박색 클린룸이 열린다
로봇이 물러나고 차체가 들리며 배터리 팩이 대차에 실려 왼쪽 안으로 미끄러져 나온다 → 오른쪽에서 흰 문설주를 앞세운 호박색 유리문이 무대를 돌아 닫힌다. 유리 너머가 다음 방이다. 문설주를 따라 벽의 화면이 웨이퍼로 뒤집힌다
→ 천장의 동심원 조명이 바깥부터 한 겹씩 조여들며 내려와 전지의 층이 되어 쌓인다. 무대는 줄어 전지의 받침이 되고, 유리는 물러나 클린룸의 외곽이 된다. 팩의 모듈이 눌려 들어간 자리에서 원통 전지가 줄지어 올라온다
  python morph2.py morph_kiet_leg0 strip"""
from morph2 import *
import inst_kiet as KT
from morph_kiep_edge import mend
from morph_kiet_kit import *
K='KIET'; I0=0; SEC=2.6; OFF=(16.,0.); pi=math.pi
CC=np.array([8.,6.55]); HD=104.; RG=4.2; C0=TR((8.,6.55,.32))@RX(HD); C0I=C0.inverted()
eyeat=lambda t:np.array([2.2,12.95,1.62])+(np.array([2.9,12.9,1.6])-np.array([2.2,12.95,1.62]))*smooth(float(np.clip(t/SEC,0,1)))
azd=lambda x,y,e:np.degrees(np.arctan2(np.asarray(y)-e[1],np.asarray(x)-e[0]))
circ=lambda th,r=RG,c=CC:np.stack([c[0]+r*np.cos(np.radians(th)),c[1]+r*np.sin(np.radians(th))],-1)
# ================= 유리문: 길 위의 자리 q(m). q<0 은 화면 밖 오른쪽의 곧은 길, q>0 은 무대를 도는 호(180도 → 66도)
QE=math.radians(180-66)*RG; QL=Keys((.42,-4.6),(1.36,QE,bez(.34,.42))); FL=15.0
def track(q): q=np.asarray(q,'f8'); return np.where((q<0)[...,None],np.stack([np.full(q.shape,3.8),6.55+q],-1),circ(180-np.degrees(np.maximum(q,0)/RG)))
X0,X1,Y0,Y1,RC=7.6,16.86,.5,7.3,2.5                                                              # 클린룸 외곽(앞 방 좌표)
_A=np.array([(X1,Y1)]+[(X0+RC+RC*math.cos(a),Y1-RC+RC*math.sin(a)) for a in np.linspace(pi/2,pi,33)]+[(X0,Y0)]); _D=np.r_[0,np.cumsum(np.linalg.norm(np.diff(_A,axis=0),axis=1))]; FT=_D[-1]
fac=lambda s:np.stack([np.interp(np.asarray(s)*FT,_D,_A[:,k]) for k in(0,1)],-1)
WK=Keys((1.34,0),(2.08,1,HEAVE)); NP=12                                                           # 유리가 물러나 클린룸 외곽이 되는 정도, 유리판 수
def recede(P0,P1,s,w):
    """물러나는 길: 왼쪽 끝은 전지 탁자 뒤로 돌아 들어간다"""
    g=np.clip(1-s/.42,0,1)[...,None]; Pc=(P0+P1)/2*(1-g)+(CC+(P0-CC)*.28)*g; return (1-w)**2*P0+2*w*(1-w)*Pc+w*w*P1
def curtain(s,t): s=np.asarray(s,'f8'); return recede(track(float(QL(t))-s*FL),fac(s),s,float(WK(t)))
AEND=Keys((1.22,-60.),(1.36,-19.),(1.72,16.,SOFT))
def line(t,e):
    """보는 눈에서 문설주까지의 방위(도). 문이 다 돌면 벽의 물결이 왼쪽 끝까지 이어 간다"""
    p=curtain(0.,t) if t<1.36 else circ(66.); return max(float(azd(p[0],p[1],e)) if t<1.36 else -90.,float(AEND(t)) if t>1.22 else -90.)
XC=Keys((.62,36.),(.98,17.2,LIN),(1.62,-2.,SOFT))                                                 # 복도(문 앞까지): 먼 끝부터 이쪽으로
# ================= 천장 고리 → 전지 층
NL=21; AX=np.array([5.467,6.841]); LZ=lambda k:.35+.074*k; LW=.4816; RR=(3.5,2.3,1.15); S0=lambda k:1.00+.034*k; DU=.60
def ring(k,t):
    """층 k 가 되는 고리: (가운데 xy, 안 반지름, 바깥 반지름, 아랫면 z, 빛의 높이, 간 정도)"""
    i=k//7; q=float(np.clip((t-S0(k))/DU,0,1)); a=float(SOFT(np.clip(q/.72,0,1))); b=float(np.clip((q-.34)/.66,0,1)); r=RR[i]+(LW-RR[i])*a; hw=.035 if i==0 else .025; c=CC+(AX-CC)*a; z=3.30+(LZ(k)-3.30)*float(DROP(b)); return c,r-(2*hw)*(1-a)-(LW-.05)*a if a>0 else r-2*hw,r,z,a,q
def rb(t):
    c,_,r,_,a,q=ring(6,t); return c,r+.14-1.4*float(S(1.7,.6,r)) if q>0 else RR[0]+.62-.50*float(S(.8,1.18,t))
STG=Keys((1.44,0),(2.10,1,HEAVE))                                                                 # 무대가 줄어 전지 받침이 되는 정도
def foot(P,t):
    """유리와 기둥이 딛는 높이: 무대 위에 있는 동안은 무대 윗면, 무대 밖으로 나가면 바닥의 틀 → (높이, 바닥에 내려온 정도)"""
    w=float(STG(t)); c=CC+(AX-CC+np.array([-.017,.159]))*w; P=np.asarray(P,'f8'); k=(1-S(-.15,.10,4.45+(1.095-4.45)*w-np.hypot(P[...,0]-c[0],P[...,1]-c[1])))*float(S(0,.12,float(WK(t)))); return .322-.202*k,k
# ================= 배터리 팩과 대차
PQ=Keys((.10,0),(1.12,1,bez(.36,.34))); _b=np.array([(8.,6.55),(9.7,6.97),(10.9,8.5),(12.2,9.35)]); _u=np.linspace(0,1,200)[:,None]; PATH=resample((1-_u)**3*_b[0]+3*_u*(1-_u)**2*_b[1]+3*_u*_u*(1-_u)*_b[2]+_u**3*_b[3],200)
def pack(t):
    """(x,y, 방위 도, 대차 윗면, 대차 밑면, 길이 배율, 폭 배율)"""
    f=float(PQ(t)); x,y=(float(np.interp(f,np.linspace(0,1,200),PATH[:,k])) for k in(0,1)); r=math.hypot(x-8,y-6.55); off=float(S(3.0,4.9,r)); return x,y,HD+76*float(S(.42,1.,f)),.545+.255*float(S(.5,1.,f)),(.545-.215*float(S(0,.16,t)))*(1-off)+.02*off,.87+.30*float(S(.45,1.,f)),1-.13*float(S(.45,1.,f))
TSW=1.13; SINKT=lambda i:1.10+.055*i                                                              # 대차가 전지 탁자가 되는 때, 모듈 줄이 눌려 들어가는 때
G={}
def front(p,u,l,pa):
    t=u*SEC; e=C_.eye; x0,y0,z0=p[...,0],p[...,1],p[...,2]; p,_,_=mend(p,e); x,y,z=p[...,0],p[...,1],p[...,2]; a=line(t,e); az=azd(x,y,e); rr=np.hypot(x-e[0],y-e[1]); d=np.radians(a-az)*np.minimum(rr,9.); s=soft(d,.035)
    s=np.where((z<.07)&(np.hypot(x-CC[0],y-CC[1])>4.3),soft(d-.8,.8),s)
    c,r=rb(t); s=np.where((z>3.17)&(y<11.42),np.minimum(soft(d-.5,.5),soft(np.hypot(x-c[0],y-c[1])-r,.05)),s)
    def hall(x,y,z):
        """왼쪽 복도(값이 참인 곳)와 바뀐 정도: 천장의 등은 먼 끝부터 차례로, 문 너머 먼 방과 바닥에 비친 모습은 벽의 화면과 함께 문설주의 방위를 따라"""
        q=np.radians(a-azd(x,y,e))*9.; return np.where(x>17.,e[1]+(y-e[1])*(17-e[0])/np.maximum(x-e[0],1e-3),y)>11.42,np.where(z<.07,soft(q-.4,.4),np.where(x>17.,soft(q,.035),soft(x-float(XC(t)),.05)))
    h,v=hall(x0,y0,z0); s=np.where(h,v,s)                                                        # 복도의 등은 손질하지 않은 자리로 가른다
    if l=='B': h,v=hall(pa[...,0],pa[...,1],pa[...,2]); s=np.where(h,np.maximum(s,v),s)          # 앞 방의 복도 등이 걷힌 자리에서는 그 뒤의 천장도 다음 방 것
    return s
def setup(C):
    global C_; C_=C; D=bpy.data.objects; G.clear(); sh=np.array([16.,0,0]); loc=lambda c:(np.c_[c,np.ones(len(c))]@np.array(C0I).T)[:,:3]
    # ---- 로봇: 팔을 거두며 돌아선다
    num=lambda o:int(o.name.split('.')[-1]) if '.' in o.name else 0; rb_=sorted([o for o in C.find('kiet_rb',room=0) if not o.name.startswith(('kiet_rbs','kiet_rb_base')) and not o.hide_render],key=num); rs_=sorted([o for o in C.find('kiet_rbs',room=0) if not o.hide_render],key=num); print('로봇',len(rb_),len(rs_))
    RBT=[(rb_[:4]+C.find('kiet_doorg'),(6.08,4.18),42),(rb_[4:]+C.find('kiet_hoodg'),(9.27,9.40),112),(rs_[:4],(11.07,6.12),-58),(rs_[4:],(8.60,3.15),-62)]
    for (O,c,a),lg in zip(RBT,(.0,.02,.05,.08)): C.only(O,'A'); C.act(O,rot=[(.02,0),(.78,a,HEAVE)],pivot=(*c,.4),lag=lg)
    # ---- 차체가 기둥을 따라 들린다
    C.act(C.find('kiet_carbody','kiet_carled',room=0),pos=[(.0,0),(.42,.13,HEAVE)]); C.act([D['kiet_posts']],size=[(0,(1,1,1)),(.42,(1,1,1.146),HEAVE)])
    # ---- 팩: 바닥판에서 떼어 낸 모듈 여섯 줄
    pk=C.split('kiet_chassis','mo_pack',where=lambda c:(np.abs(loc(c)[:,0])<1.262)&(np.abs(loc(c)[:,1])<.80)&(loc(c)[:,2]<.42),whole=True); col=lambda c:np.clip(np.floor((loc(c)[:,0]+1.176)/.392),0,5); G['pack']=[]
    for o in C.pieces(pk,by=col)+C.pieces('kiet_chassis_led',by=col): G['pack'].append((o,int(o.name.rsplit('_',1)[1])))
    C.dup([o for o,_ in G['pack']],stay=False); print('팩',len(G['pack']))
    G['car']=[flat(C.grid(f'mo_car{i}',k,80,M[m],wrap=True)) for i,(k,m) in enumerate(((2,'kiet_dark'),(4,'kiet_steelb'),(4,'kiet_dark')))]; G['carl']=C.grid('mo_carl',2,80,M['kiet_led_a'],wrap=True,light='glow')
    # ---- 전지 탁자(다음 방): 몸체, 구리띠, 유리, 전지
    P_=lambda *q:[o for o in q if o]; cu=C.split('kiet_pk','mo_pkcu',mat='kiet_copper'); po=C.split('kiet_pk','mo_pkpo',mat='kiet_chrome'); ln=C.split('kiet_pkg','mo_pkln',where=lambda c:c[:,2]>.6); G['pk']=P_(D['kiet_pk'],D['kiet_pkg']); G['pkup']=P_(cu,po,ln,D['kiet_pkh']); cells=[o for o in C.find('kiet_celli',room=1) if not o.hide_render]; G['cells']=cells
    C.act(cells,pos=[(0,-.16),(.24,0,bez(.3,.4))],each=True,lag=lambda c:SINKT(np.clip((13.56-(c[0]-16))/.46,0,5.9))+.09+.02*math.sin(c[1]*9)); C.act(G['pkup'],pos=[(1.52,-.26),(1.86,0,HEAVE)]); C.dup(cells+G['pk']+G['pkup'],stay=False); print('전지',len(cells))
    # ---- 앞쪽 안내대는 오른쪽으로 비켜나고 안쪽 것은 바닥으로
    ki=lambda x,y:[o for o in D if o.name.startswith(('kiet_kiosk','scr')) and math.hypot(C.center(o)[0]-x,C.center(o)[1]-y)<.8]; k0,k1=ki(3.2,8.),ki(14.2,9.7); C.only(k0+k1,'A'); C.act(k0,pos=[(.04,(0,0,0)),(.66,(-.55,-2.9,0),bez(.5,.6))]); C.act(k1,pos=[(.04,0),(.60,-1.30,SINK)]); print('안내대',len(k0),len(k1))
    # ---- 천장 고리의 빛(앞 방)
    rad=lambda c:np.hypot(c[:,0]-CC[0],c[:,1]-CC[1]); G['rl']=[C.split('kiet_r1g',f'mo_rl{i}',where=lambda c,q=q:(np.abs(rad(c)-q)<.06)&(c[:,2]>3.29)) for i,q in enumerate(RR)]; C.only(G['rl'],'A')
    st,cp=metal2('mo_lay_al','#cfd4d8'),metal2('mo_lay_cu','#d98a5c'); G['lay']=[C.grid(f'mo_lay{j}',7,144,m,wrap=True,copies=n) for j,(m,n) in enumerate(((st,11),(cp,10)))]
    G['lled']=[C.grid(f'mo_lled{j}',5,144,ledmix(f'mo_lled{j}',a,b,ea,eb),wrap=True,copies=len(I_),light='glow') for j,(a,ea,b,eb,I_) in enumerate(LEDJ)]
    # ---- 전지 탑(다음 방)
    ax=lambda c:np.hypot(c[:,0]-16-AX[0],c[:,1]-AX[1]); by=lambda z0:(lambda c:np.floor((c[:,2]-z0)/.074)); real=[[] for _ in range(NL)]
    for o in C.pieces('kiet_bat','mo_bl',where=lambda c:(ax(c)<.49)&(ax(c)>.045)&(c[:,2]>.345)&(c[:,2]<1.2371),mat=('kiet_t_steel','kiet_t_cu2'),by=by(.349)): real[int(o.name.rsplit('_',1)[1])].append(o)
    for o in C.pieces('kiet_batg','mo_blg',where=lambda c:(ax(c)<.49)&(c[:,2]>.40)&(c[:,2]<1.31),by=by(.405)): real[int(o.name.rsplit('_',1)[1])].append(o)
    for o in C.find('kiet_layer'): z=C.bounds(o)[:,2].min(); real[int(round((z-(.4105 if o.data.materials[0].name.startswith('kiet_led') else .35))/.074))].append(o)
    G['real']=real; print('층',[len(q) for q in real]); rod=C.split('kiet_bat','mo_rod',where=lambda c:(ax(c)<.056)&(c[:,2]>.245),mat='kiet_chrome'); G['rod']=rod; C.only([rod]+[o for q in real for o in q],'B'); C.act([rod],pos=[(.92,3.1),(1.40,0,HEAVE)],show=(.92,None))
    L=TR((21.45,7.,0))@RX(KT.BR); cc=[(L@Vector((a,b,0)))[:2] for a,b in((.46,.60),(.52,-.58))]
    for i,q in enumerate(cc):
        w=lambda c,q=q:(np.hypot(c[:,0]-q[0],c[:,1]-q[1])<.31)&(c[:,2]>.2405); O=P_(C.split('kiet_bat',f'mo_cell{i}',where=w,whole=True),C.split('kiet_batg',f'mo_cellg{i}',where=w)); C.only(O,'B'); C.act(O,pos=[(1.62+.12*i,-1.36),(2.22+.12*i,0,HEAVE)],show=(1.62,None))
    top=C.find('kiet_batcap','kiet_batglass','kiet_batring'); C.only(top,'B'); C.act(top,pos=[(1.90,1.40),(2.44,0,HEAVE)],show=(1.90,None)); G['dais']=P_(D['kiet_bat'],D['kiet_batg']); C.only(G['dais'],'B')
    # ---- 무대(다음 방 겹에서 쓰는 것): 줄어들어 전지의 받침이 된다
    lw=ledmix('mo_stw','#a8cbff','#1f7dff',7,7); G['st']=[(C.grid(f'mo_st{i}',len(a),160,m,wrap=True,layer='B',light=lg),np.array(a),np.array(b)) for i,(m,lg,a,b) in enumerate((
        (M['kiet_plate'],'int',[(.001,.32),(3.86,.32)],[(.001,.24),(1.0,.24)]),(M['kiet_led_b'],'glow',[(3.86,.321),(3.90,.321)],[(1.0,.241),(1.015,.241)]),
        (M['kiet_steelb'],'int',[(3.90,.32),(4.43,.32),(4.44,.32),(4.45,.31),(4.45,.30),(4.45,.13),(4.42,.115),(4.26,.115)],[(1.015,.24),(1.05,.24),(1.06,.24),(1.08,.22),(1.082,.205),(1.095,.20),(1.095,.095),(1.08,.09)]),
        (M['kiet_dark'],'int',[(4.25,.115),(4.25,.02)],[(1.08,.09),(1.08,.02)]),(lw,'glow',[(4.27,.06),(4.37,.06),(4.37,.10),(4.27,.10),(4.27,.06)],[(1.085,.035),(1.12,.035),(1.12,.05),(1.085,.05),(1.085,.035)])))]
    G['spk']=C.grid('mo_spk',2,2,M['kiet_dark'],layer='B',copies=24); G['spc']=[C.grid(f'mo_spc{i}',2,128,M['kiet_dark'],wrap=True,layer='B') for i in(0,1)]
    # ---- 유리와 테(다음 방 겹). 원래 것은 다 물러난 뒤에 보인다
    A16=_A+np.array([16.,0]); G['fac']=P_(C.split('kiet_r2','mo_fpost',where=lambda c:(near(c,A16)<.03)&(c[:,2]<2.93)&(c[:,2]>.119),mat='kiet_white'),C.split('kiet_r2g','mo_fglass',mat='kiet_agl2'),C.split('kiet_r2s','mo_fband',mat='kiet_white'),C.split('kiet_r2g','mo_fled',where=lambda c:near(c,A16)<.12,mat='kiet_led_a')); C.only(G['fac'],'B'); print('외곽',len(G['fac']))
    G['gl']=C.grid('mo_gl',2,NP*6+1,M['kiet_agl2'],layer='B',light='glow'); G['po']=C.tubes('mo_po',NP-1,2,M['kiet_white'],seg=12,layer='B'); G['stile']=flat(C.grid('mo_stile',2,8,M['kiet_white'],wrap=True,layer='AB')); G['stl']=C.grid('mo_stl',2,2,M['kiet_led_a'],layer='AB',light='glow')
    G['cor']=flat(C.grid('mo_cor',210,8,M['kiet_white'],wrap=True,layer='B')); G['corl']=[C.grid(f'mo_corl{i}',210,2,M['kiet_led_a'],layer='B',light='glow') for i in(0,1)]; G['bas']=flat(C.grid('mo_bas',150,8,M['kiet_white'],wrap=True,layer='B')); G['basl']=C.grid('mo_basl',150,2,M['kiet_led_a'],layer='B',light='glow')
    # ---- 천장 반송 레일과 점조명, 멈춰 있는 반송차: 안쪽에서 뻗어 나온다
    ra=lambda c:(c[:,2]>3.15)&(c[:,1]>8.2)&(c[:,1]<10.5)&(c[:,0]>17.1)&(c[:,0]<32.85); R_=P_(C.split('kiet_r2','mo_rail',where=lambda c:ra(c),mat=('kiet_steelb','kiet_dark')),C.split('kiet_r2g','mo_dots',where=ra)); CA=[o for o in C.find('kiet_oht') if not o.hide_render]; C.act(R_,pos=[(.70,(16.6,0,0)),(1.44,(0,0,0),bez(.30,.30))]); C.act(CA,pos=[(1.00,(17.5,0,0)),(1.80,(0,0,0),bez(.30,.26))]); R_=R_+CA; C.dup(R_); print('레일',len(R_))
    # ---- 웨이퍼 벽
    G['wf']=[]; T_=np.linspace(0,SEC,521); A_=np.maximum.accumulate(np.array([line(t,eyeat(t)) for t in T_])); wf=C.find('kiet_wf',room=1)
    for o in wf: c=C.center(o); e=eyeat(1.2); a=float(azd(c[0]-16,c[1],e)); G['wf'].append((o,c,a,float(np.interp(a,A_,T_))-.07+.016*round((c[2]-.52)/.455)))
    C.keep(wf); C.dup(wf)
    unshare(C)
LEDJ=[('#a8cbff',7,'#ff8f1a',6,(0,1)),('#a8cbff',7,'#1f7dff',7,(2,3,4,5,6)),('#1f7dff',7,'#1f7dff',7,tuple(range(7,14))),('#a8cbff',7,'#1f7dff',7,(14,15,16,17,18)),('#a8cbff',7,'#ff8f1a',6,(19,20))]
def pose(C,u):
    t=C.t
    # ---- 팩과 대차
    x,y,h,zt,zb,sx,sy=pack(t)
    for o,i in G['pack']:
        q=float(SINK(np.clip((t-SINKT(i))/.20,0,1))); C.show(o,q<1); C.move([o],TR((x,y,zt-.225-.25*q))@RX(h)@Matrix.Diagonal((sx,sy,1,1))@C0I)
    C.show(G['pk'],t>=TSW); C.show(G['pkup'],t>1.52); [C.show(o,t>=SINKT(0)) for o in G['cells']]
    if .02<t<TSW:
        f=float(S(.45,1.,float(PQ(t)))); W_,D_=2.02+.88*f,1.38-.08*f; R3=np.array(TR((x,y,0))@RX(h-180)); at=lambda P,z:np.c_[P,np.full(len(P),z)]@R3[:3,:3].T+R3[:3,3]; b,m,k=rrect(W_-.2,D_-.2,.10),rrect(W_,D_,.10),rrect(W_+.06,D_+.06,.12); e=min(.08,(zt-zb)*.3); e2=min(.06,(zt-zb)*.35)
        G['car'][0].set(np.stack([at(b,zb),at(b,zb+e)])); G['car'][1].set(np.stack([at(b,zb+e),at(m,zb+e+.004),at(m,zt-e2-.004),at(b,zt-e2)])); G['car'][2].set(np.stack([at(m,zt-e2),at(k,zt-e2),at(k,zt),at(k*.001,zt)])); l=rrect(W_-.02,D_-.02,.10); G['carl'].set(np.stack([at(l,zb+e*.8),at(l,zb+e*(.8+.22*float(S(.05,.42,t))))]))
    # ---- 고리 → 층
    on=t>S0(0)-.02; C.show(G['rl'],not on); Q=[ring(k,t) for k in range(NL)]
    vis=lambda k:Q[k][5]>0 or k%7==6; done=lambda k:Q[k][5]>=1
    for k in range(NL): C.show(G['real'][k],done(k))
    if on and not done(NL-1):
        off=np.zeros((7,144,3))+np.array([*AX,.36]); AA=[]
        for j in(0,1):
            P=[]
            for k in range(j,NL,2):
                c,r0,r1,z,a,q=Q[k]; h_=.012+.048*a; e=.012*a; P.append(lathe([(r0,z),(r1-e,z),(r1,z+e),(r1,z+h_-e),(r1-e,z+h_),(r0,z+h_),(r0,z)],c,144) if vis(k) and not done(k) else off)
            G['lay'][j].set(np.stack(P))
        for g,(_,_,_,_,I_) in zip(G['lled'],LEDJ):
            P=[];A=[]
            for k in I_:
                c,r0,r1,z,a,q=Q[k]; hw=(.035 if k<7 else .025); i0,i1=(r1-2*hw)*(1-a)+(LW*.955-.002)*a,r1*(1-a)+(LW*.955)*a; z0,z1=z+(-.004)*(1-a)+.0605*a,z+.012*(1-a)+.0735*a; P.append(lathe([(i0,z0),(i1,z0),(i1,z1),(i0,z1),(i0,z0)],c,144) if vis(k) and not done(k) else off[:5]); A.append(np.full((5,144),a))
            g.set(np.stack(P),q=np.stack(A))
    # ---- 무대
    if t<2.12:
        w=float(STG(t)); c=CC+(AX-CC+np.array([-.017,.159]))*w; C.show(G['dais'],False); 
        for g,a,b in G['st']: g.set(lathe(a+(b-a)*w,c,160),q=w)
        R_=(4.45+(1.095-4.45)*w)/4.45; zz=.3222+(.2412-.3222)*w; hw=.003*(1-w)
        if w<.98:
            an=np.arange(24)*pi/12; u_=np.stack([np.cos(an),np.sin(an)],-1); n_=np.stack([-u_[:,1],u_[:,0]],-1); f=lambda r,s:np.c_[c+u_*r*R_+n_*s*hw,np.full(24,zz)]; G['spk'].set(np.stack([np.stack([f(.6,-1),f(.6,1)],1),np.stack([f(4.0,-1),f(4.0,1)],1)],1))
            for g,q in zip(G['spc'],(1.6,3.0)): g.set(lathe([(q*R_-.004*(1-w),zz),(q*R_+.004*(1-w),zz)],c,128))
        else: G['spk'].set(None); [g.set(None) for g in G['spc']]
    # ---- 유리문과 테
    w=float(WK(t)); fin=t>=2.10; C.show(G['fac'],fin)
    if not fin:
        z1=2.98-.06*w; s=np.linspace(0,1,NP*6+1); P=curtain(s,t); G['gl'].set(np.stack([np.c_[P,foot(P,t)[0]],np.c_[P,np.full(len(P),z1)]])); q=curtain(np.arange(1,NP)/NP,t); G['po'].set(np.stack([np.c_[q,foot(q,t)[0]],np.c_[q,np.full(NP-1,z1)]],1),.017)
        a,b=curtain(np.array([0.,.004]),t); z0=float(foot(a,t)[0]); T=(b-a)/np.linalg.norm(b-a); N_=np.array([T[1],-T[0]]); hw,hd=.055-.038*w,.035-.018*w; co=[a+T*i*hw+N_*j*hd for i,j in((-1,-1),(1,-1),(1,-1),(1,1),(1,1),(-1,1),(-1,1),(-1,-1))]
        if t>.42: G['stile'].set(np.stack([np.array([[*v,z] for v in co]) for z in(z0,z1)])); v=[a-T*(hw+.002)+N_*j*hd*.55 for j in(-1,1)]; v2=[a-T*hw*.9+N_*(hd+.003),a-T*hw*.45+N_*(hd+.003)]; G['stl'].set(np.array([[[*q_,z] for q_ in v2] for z in(z0+.02,z1-.02)]))
        sf=np.linspace(0,1,150); sb=np.linspace(0,1,62)[1:-1]; back=np.array([(X0,Y0),(X1,Y0),(X1,Y1)]); lb=np.r_[0,np.cumsum(np.linalg.norm(np.diff(back,axis=0),axis=1))]; Fb=np.stack([np.interp(sb*lb[-1],lb,back[:,k]) for k in(0,1)],-1)
        P=np.concatenate([recede(circ(66+204*sf),fac(sf),sf,w),circ(270+156*sb)*(1-w)+Fb*w]); P=np.concatenate([P,P[:1]])[:210] if len(P)<210 else P[:210]; Pc=np.concatenate([P[-1:],P,P[:1]]); T=(Pc[2:]-Pc[:-2]); T/=np.maximum(np.linalg.norm(T,axis=1),1e-9)[:,None]; Nn=np.stack([T[:,1],-T[:,0]],-1); L_=lambda sec:np.stack([np.c_[P+Nn*o,np.full(len(P),z)] for o,z in sec],1); cl=lambda Z:np.concatenate([Z[:-1],Z[:1]])
        o0,o1,c0,c1=-.05-.01*w,.05+.05*w,2.98-.06*w,3.14+.22*w; G['cor'].set(cl(L_(box8(o0,o1,c0,c1)))); G['corl'][0].set(cl(L_([(-.03+.05*w,c0-.003),(.03+.06*w,c0-.003)]))); G['corl'][1].set(cl(L_([(o1+.002,c0+.05),(o1+.002,c0+.075)])))
        P=curtain(sf,t); zf,kf=foot(P,t); lift=lambda Q,dz:Q+(zf[:,None]+kf[:,None]*np.array(dz))[...,None]*np.array([0,0,1.]); G['bas'].set(lift(loops(P,box8(-.03-.02*w,.03+.03*w,0.,.03-.01*w)),[-.10,-.10,-.10,0,0,0,0,-.10])); G['basl'].set(lift(loops(P,[(.032+.035*w,.008),(.032+.035*w,.018)]),[-.093,-.078]))
    # ---- 웨이퍼: 옆날로 섰다가 문설주가 지나며 얼굴을 돌린다
    for o,c,a,t0 in G['wf']:
        q=(t-t0)/.36; C.show(o,q>0)
        if q<1: C.move([o],TR(Vector(c))@RX((92+a)*(1-float(HEAVE(np.clip(q,0,1)))))@TR(-Vector(c)))
