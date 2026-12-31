"""입법조사평가센터(KLRI_0) → 규제혁신법제팀(KLRI_1): 새 법이 일으킨 물결이 담을 세우고, 길을 막던 담이 그대로 누워 길이 된다
금빛 추가 살짝 들렸다가 막대 들판 속으로 가라앉는다 → 밀려난 만큼 큰 물결 한 겹이 일어나 돌테를 넘고 바닥을 달린다. 마루가 지나간 자리마다 흰 돌담이 바닥에서 올라와 길까지 모두 막힌다
→ 앞의 담부터 저쪽으로 하나씩 누워 곧은 흰 길이 되고, 천장의 빛줄이 길을 따라 켜지며 끝의 옥빛 문이 밝아진다. 킥보드가 돌아 들어와 길 어귀에 선다
  python morph2.py morph_klri_leg0 strip"""
from morph2 import *
from morph_klri_kit import *
K='KLRI'; I0=0; SEC=2.90; OFF=(16.8,0.); SOFT_EDGE=.07
cx,cy=C0; SH=Z.SH0; NS,HS_=16,.92; SA=-1.90                                                        # 눕는 담의 수, 높이(=길이), 첫 담의 자리
# ================= 물결: 마루의 반지름. 바뀐 자리는 들판 안에서는 막대가 다 잠긴 뒤로 물러난다
HIT=.38; CR=lambda t:14*np.maximum((np.asarray(t,'f8')-HIT)/1.32,0)**1.30; _t=np.linspace(HIT,2.4,1200); TR_=lambda r:float(np.interp(r,CR(_t),_t))
FR=lambda t:CR(t)-2.50*(1-S(6.2,9.6,CR(t)))-.02 if np.ndim(t) or t>HIT else -1.
TF=lambda r:float(np.interp(r,np.maximum.accumulate(FR(_t)),_t))
PL=Keys((TR_(3.5),0),(TR_(4.1),.05,SOFT),(TR_(6.6),-.36,SOFT))                                   # 돌테는 물결을 타고 살짝 들렸다가 잠긴다
BALL=Keys((0,0),(.20,.24,SOFT),(.54,-1.75,DROP))
def crest(r,t):
    """막대 끝에 얹히는 물결, 가라앉은 깊이"""
    R=float(CR(t)) if t>HIT else -9.; q=r-R; w=.50+.42*s1(1.5,3.8,R); return .33*math.exp(-(q/w)**2)*s1(HIT,HIT+.10,t),1.05*s1(.35,2.45,-q)
# ================= 담이 눕는 때
RIDE=Keys((2.02,-SB),(2.84,0,bez(.20,.36))); OUT_=lambda t:DEND*float(np.clip((SEC-.02-t)/.95,0,1))**1.7
PASS=lambda s:SEC-.02-.95*(max(s,0)/DEND)**(1/1.7)                                                 # 거꾸로 넘길 때 킥보드가 s 를 지나는 때
def fall(k,back):
    d=.46; a=1.55+.040*k
    if back: a=PASS(SA+HS_*k+1.35)-.03-d
    return a,d
def dist(p,u):
    t=u*SEC; q=C_.hull(p); r=np.hypot(q[...,0]-cx,q[...,1]-cy); z=q[...,2]; f=float(FR(t)); c=float(CR(t))-.35 if t>HIT else -1.; return np.where(z>.9,c,f)-r
G={}
def setup(C):
    global C_; C_=C; G.clear(); A=C.find('klri_rod','klri_pend','klri_cord','klri_plinth','klri_jfloor','klri_bench','klri_ring','klri_dome',room=0); C.only(A,'A'); G['rod']=[]
    for o in C.find('klri_rod',room=0): k=int(o.name[8:10]); G['rod'].append((o,(k+.5)*Z.DR))
    G['ball']=C.find('klri_pend',room=0); G['cord']=C.find('klri_cord',room=0); G['jf']=C.find('klri_jfloor',room=0); G['pl']=C.find('klri_plinth',room=0); G['be']=C.find('klri_bench',room=0)
    C.act(G['pl'],pos=PL); C.act(G['be'],pos=[(TR_(4.4),0),(TR_(6.6),-.50,SOFT)])
    G['pool']=C.grid('mo_pool',44,128,M['klri_jfloor'],wrap=True,layer='A',light='glow'); G['sw']=C.grid('mo_swell',30,200,M['klri_fi'],wrap=True)
    # ---- 미로
    mz=G['mz']=Isl(C,bpy.data.objects['klri_maze'],'B',OFF); G['mt']=np.array([TF(math.hypot(x-OFF[0]-cx,y-cy))-.03 for x,y in mz.c]); print('담',mz.n)
    b=NB(); b.L=None; G['sl']=[]
    for k in range(NS):
        s0,s1_=SA+HS_*k,SA+HS_*(k+1); b=NB(); a=.0217; q=[W1(s0,-LW+.03),W1(s1_,-LW+.03),W1(s1_,LW-.03),W1(s0,LW-.03)]; b.prism([tuple(v) for v in q],a-.10,a,'klri_lane'); G['sl'].append((nb_put(C,b,f'mo_slab{k}','B'),W1(s0,0),TF(math.hypot(W1(s0,0)[0]-OFF[0]-cx,W1(s0,0)[1]-cy))-.04))
    C.cut(C.find('klri_lane',room=1),'lane','r',c=ND); C.cut(C.find('klri_lcl',room=1),'lcl','r',c=ND)
    lo=C.pieces('klri_low')+C.pieces('klri_lowb'); C.only(lo,'B'); G['lo']=[(o,float((C.center(o)[0]-M0.x)*DV.x+(C.center(o)[1]-M0.y)*DV.y)) for o in lo]
    C.dim(C.find('klri_portg',room=1),'klri_jport','port'); G['sc']=C.find('klri_scooter','klri_wheel',room=1); C.only(G['sc'],'B'); print('킥보드',len(G['sc']),'막대',len(G['rod']))
def pose(C,u):
    t=C.t; B=bool(C.back); R=float(CR(t)) if t>HIT else -9.; bz=float(BALL(t)); zb=Z.BL+bz
    # 추와 막대
    C.move(G['ball'],TR((0,0,bz))); C.move(G['cord'],TR((0,0,min(bz,0)*1.9-(0 if t<.45 else 9*(t-.45)))))
    for o,r in G['rod']:
        x=SH+t; w=Z.wave(r,x)*(1-s1(.25,.7,t)); a,d=crest(r,t); z=Z.tip0(r)+w+a-d+float(PL(t))
        if r<Z.RB and t<HIT+.12: z=min(z,zb-math.sqrt(Z.RB**2-r*r)-.003)
        z0=Z.tip(r,SH); v=min(1.,max(0.,max(w,a*.62)/.18))**1.3; o.color=(v,v,v,1); C.move([o],TR((0,0,z))@Matrix.Diagonal((1,1,1.75,1))@TR((0,0,-z0)) if a>.02 else TR((0,0,z-z0)))
    # 들판의 바닥은 물결 뒤에서 방바닥 높이로 가라앉는다
    if t>HIT:
        C.show(G['jf'],False); rr=np.linspace(.002,3.86,44)[:,None]; th=np.linspace(0,2*pi,128,endpoint=False); z=np.maximum(Z.ZP+float(PL(t))-.238*S(1.45,2.48,R-rr),.032+max(float(PL(t)),0)); G['pool'].set(np.stack(np.broadcast_arrays(cx+rr*np.cos(th),cy+rr*np.sin(th),z),-1))
    if R>3.3:
        w=1.05; x=np.linspace(-1,1,30)[:,None]*w; rr=np.maximum(R+x,.01); th=np.linspace(0,2*pi,200,endpoint=False); X,Y=cx+rr*np.cos(th),cy+rr*np.sin(th); m=S(17.5,16.3,X)*S(.45,1.5,Y)*S(11.05,10.0,Y)*S(.1,1.,X); am=.32*s1(3.5,5.6,R)*(1-.45*s1(5,11,R)); G['sw'].set(np.stack(np.broadcast_arrays(np.clip(X,.02,17.5),np.clip(Y,.4,11.1),.016+am*m*np.cos(pi/2*x/w)**2-.02*(1-S(0,.05,m))),-1))
    G['mz'].set(C,-.99*(1-bez(.25,.40)(np.clip((t-G['mt'])/.44,0,1))))
    # 길: 섰다가 눕는다
    X=TR((-OFF[0],-OFF[1],0)); done=t>=max(sum(fall(k,B)) for k in range(NS))
    for k,(o,h,t0) in enumerate(G['sl']):
        a,d=fall(k,B); up=-(1-float(bez(.25,.40)(np.clip((t-t0)/.42,0,1))))*(HS_+.05); g=90*(1-float(bez(.50,.72)(np.clip((t-a)/d,0,1)))); H_=TR((h[0],h[1],.0212)); C.show(o,not done and t>t0-.02); C.move([o],X@TR((0,0,up))@H_@Matrix.Rotation(math.radians(-g),4,Vector((NV.x,NV.y,0)))@H_.inverted())
    C.turn(lane=1e4 if done else 40+SA)
    f=lambda s:sum(fall(max(0,min(NS-1,(s-SA)/HS_)),B)) if not B else sum(fall(int(max(0,min(NS-1,(s-SA)/HS_))),B))
    for o,s in G['lo']: C.move([o],TR((0,0,-.36*(1-float(SOFT(np.clip((t-f(s)+.16)/.36,0,1)))))))
    C.turn(lcl=40-2+16*s1(1.42,2.45,t),port=.02+.98*s1(1.75,2.55,t))
    d=OUT_(t) if B else float(RIDE(t)); C.show(G['sc'],-SB+.01<d<DEND-.01); C.move(G['sc'],scoot(d)@SC0)
