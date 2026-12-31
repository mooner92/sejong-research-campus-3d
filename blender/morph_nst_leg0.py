"""핵융합 토카막(NST_0) → 원자 23개(NST_1): 식은 플라스마가 은빛 고리로 굳고, 고리가 스스로 아홉 방울로 끊어져 격자의 크롬 원자 아홉이 된다
플라스마가 겹겹이 오므라들어 자기축 자리의 액체 금속 고리로 맺힌다 → 빔 탱크는 이음을 풀고 물러나고 가운데 기둥은 천장 구멍으로 올라간다 → 붉은 단면 두 짝이 축을 돌아 뒤로 열리며 몸통을 거두고, 지나간 자리에 다음 방이 있다
→ 고리가 아홉 군데 잘록해지다 끊겨 방울이 되고 저마다 제 자리로 간다 → 나머지 원자 열넷이 벌집 천장에서 줄에 매달려 내려온다 → 결합관이 뻗어 잇고 붉은 이음봉이 물린다
  python morph2.py morph_nst_leg0 strip"""
from morph2 import *
from morph_nst_kit import *
K='NST'; I0=0; SEC=2.8; OFF=(17.1,0.); SOFT_EDGE=.05; pi=math.pi
TC=np.array(Z.TC); W0=123.75; AB=318.; RM=1.72; N9=9; SEG=2*pi*RM/N9; RS=.28; A0=math.sqrt(4/3*RS**3/SEG)       # 토카막 축, 단면이 열린 반각, 닫히는 방위, 고리의 반지름, 방울 하나의 길이, 원자 반지름, 부피가 같은 고리 굵기
clock=lambda C,u:(min(u*SEC,1.2),0.)
FOLD=Keys((.52,W0),(1.34,-6.6,bez(.42,.86,0.,.80)))                                                        # 단면이 뒤로 열리는 반각
RF=Keys((1.02,-.4),(1.50,3.3,SOFT),(2.32,15.,bez(.22,.78))); RW=Keys((.50,-1.),(1.05,14.,LIN))      # 바닥의 육각이 번지는 크기, 벽
CEIL=lambda R,t:SOFT(np.clip((t-.98-.085*R)/.34,0,1))                                              # 천장 칸이 열린 정도
PA=P2-np.array([OFF[0],OFF[1],0]); C0=HC-np.array(OFF)
# ================= 고리 → 방울
MQ=(1-np.cos(np.linspace(0,pi,45)))/2; sx=np.linspace(-.5,.5,4001)*SEG
def prof(eps): v=sx/SEG+.5+eps*np.sin(2*pi*sx/SEG)/(2*pi); s=np.interp(MQ,v,sx); return s,A0*np.sqrt(np.maximum(1+eps*np.cos(2*pi*s/SEG),0))
_x=np.linspace(-1,1,4001); S2=np.interp(MQ,(3*_x-_x**3+2)/4,_x)*RS; R2=np.sqrt(np.maximum(RS*RS-S2*S2,0)); S1,R1=prof(1.)
PH0=138-20; ANG=np.radians(PH0+40*np.arange(N9)); PR=np.stack([TC[0]+RM*np.cos(ANG),TC[1]+RM*np.sin(ANG),np.full(N9,TC[2])],-1)
def assign():
    """방울마다 갈 원자: 길의 합이 가장 짧고 서로 덜 엇갈리게"""
    D=((PR[:,None]-PA[CHR][None])**2).sum(-1); best=list(range(9)); go=True
    while go:
        go=False
        for a in range(9):
            for b in range(a):
                if D[a,best[b]]+D[b,best[a]]<D[a,best[a]]+D[b,best[b]]-1e-9: best[a],best[b]=best[b],best[a]; go=True
    return best
TO=assign(); DL=np.linalg.norm(PR-PA[[CHR[k] for k in TO]],axis=1); RK=np.argsort(np.argsort(DL)); T_GO=1.45+.03*RK; T_AR=T_GO+.68
PIN=Keys((.92,0.),(1.34,1.,bez(.55,.75))); RND=Keys((1.34,0),(1.56,1,bez(.2,.4)))                   # 잘록해짐, 동그랗게 여묾
# ================= 줄에 매달려 내려오는 원자
LOW=[i for i in range(23) if i not in CHR]; T_DN={i:1.35+.27*(PA[i,2]-.5)/2.4+.025*(k%4) for k,i in enumerate(LOW)}; DUR=.80; UP={i:3.70-(PA[i,2]-RAD[i]) for i in LOW}
arrive=lambda i:T_DN[i]+DUR*.93 if i in T_DN else T_AR[TO.index(CHR.index(i))]-.05
TB=[max(2.02,max(arrive(i),arrive(j))-.10)+(.10 if k=='fus' else 0) for i,j,k in BD]; DB=.34
G={}
def setup(C):
    global C_; C_=C; G.clear(); r=lambda c:np.hypot(c[:,0]-TC[0],c[:,1]-TC[1]); az=lambda c:np.degrees(np.arctan2(c[:,1]-TC[1],c[:,0]-TC[0]))%360
    # ---- 플라스마
    G['pl']=[Rig(C,o) for o in sorted(C.find('nst_pl',room=0),key=lambda o:o.name)]; G['line']=Rig(C,C.find('nst_line',room=0)[0]); G['lt']=[o for o in bpy.data.objects if o.type=='LIGHT' and o.name.split('.')[0]=='pl']; C.only([g.src for g in G['pl']]+[G['line'].src]+C.find('nst_leg',room=0),'A')
    # ---- 가운데 기둥, 받침 고리, 단면, 몸통
    sol=[]; base=[]; ca=[]; cb=[]; near=lambda a:(lambda c:(np.abs((az(c)-a+180)%360-180)<4)&(r(c)*np.abs(np.sin(np.radians(az(c)-a)))<.034)&(r(c)>.9)&(c[:,2]>.1))
    bel=[C.split(n,n+'_bel',where=lambda c:(np.abs((az(c)-217+180)%360-180)<8)&(r(c)>3.735)&(np.abs(c[:,2]-TC[2])<.45),whole=True) for n in('nst_tok','nst_toks')]      # 빔 탱크의 주름관은 탱크를 따라 물러난다
    for n in('nst_tok','nst_toks'):
        sol.append(C.split(n,n+'_sol',where=lambda c:r(c)<.56)); base.append(C.split(n,n+'_bs',where=lambda c:(c[:,2]<.235)&(r(c)>2.2)))
        ca.append(C.split(n,n+'_ca',where=near(194.5))); cb.append(C.split(n,n+'_cb',where=near(82.)))
    ok=lambda L:[o for o in L if o]; sol,base,ca,cb=map(ok,(sol,base,ca,cb)); tf=C.find('nst_tf0','nst_tf1',room=0); ca+=C.find('nst_tfa',room=0); cb+=C.find('nst_tfb',room=0); body=C.find('nst_tok',room=0); body=[o for o in body if o not in sol+base+ca+cb+bel]; dg=lambda c:np.abs((az(c)-AB+540)%360-180); G['bin']=[(o,float(dg(C.center(o)[None])[0])-6.) for o in tf]
    pz=lambda c:np.abs((az(c)-217+11.25)%22.5-11.25)<7.5; dz_=lambda c:np.abs(c[:,2]-TC[2]); duct=ok([C.split(o,o.name+'_pt',where=lambda c:pz(c)&((r(c)>2.42)&(dz_(c)<.47)|(r(c)>3.4)|(r(c)>1.8)&(r(c)<2.42)&(dz_(c)>.98)),whole=True) for o in body]); duct_=[]
    for o in duct: Q_=C.pieces(o,by=lambda c:dg(c)//11.25); duct_+=Q_; G['bin']+=[(q,11.25*int(q.name.split('_')[-1].split('.')[0])-8.) for q in Q_]      # 네모난 창과 코일이 잘린 채 단면 코일 앞에 나서지 않게 7도 뒤에서 거둔다
    for o in body: G['bin']+=[(q,11.25*int(q.name.split('_')[-1].split('.')[0])-8.) for q in C.pieces(o,by=lambda c:dg(c)//11.25)]                      # 다 거둔 조각은 아주 뺀다: 잘려 안 보이는 면이 수십 겹이면 빛이 못 지나가 검은 점이 남는다
    late_=tf+duct_; body=[o for o,_ in G['bin'] if o not in late_]
    C.only(sol+base+ca+cb+body+late_,'A'); foldcut(C,late_,'foldp',TC,AB,0); foldcut(C,body,'fold',TC,AB,0); foldcut(C,ca,'capa',TC,AB,-1); foldcut(C,cb,'capb',TC,AB,1); C.act(sol,pos=[(.10,0),(.92,3.45,bez(.5,.7))]); G['ca'],G['cb'],G['body']=ca,cb,body; print('몸통',len(body),'창과 코일',len(late_),'단면',len(ca),len(cb),'기둥',len(sol))
    # ---- 기단, 난간, 안내대, 빔 탱크
    b1=[C.split('nst_r1','nst_r1_bs',where=lambda c:(r(c)<4.4)&(c[:,2]<.2)),C.split('nst_r1s','nst_r1s_bs',where=lambda c:(r(c)<4.4)&(c[:,2]>.0198)&(c[:,2]<.2),whole=True)]; b1=ok(b1); C.only(base+b1,'A'); C.act(b1,pos=[(1.12,0),(1.48,-.094,SOFT)])
    zt=[max(float(C.bounds(o)[:,2].max())-.026,.05) for o in base]; [C.act([o],pos=[(1.12,0),(1.48,-min(q,.21),SOFT)]) for o,q in zip(base,zt)]; print('기단 높이',[round(q,3) for q in zt])                 # 기단은 바닥 높이까지 내려앉아 납작해지고, 가운데서 번지는 거울 육각이 덮어 간다
    rl=ok([C.split('nst_r1s','nst_r1s_rl',where=lambda c:(r(c)>4.5)&(r(c)<5.)&(c[:,2]>.03),whole='any')]); C.only(rl,'A'); C.act(rl,pos=[(.42,0),(.98,-.56,SOFT)])
    lec=[o for o in C.find('nst_lec','led_nst_ui','nst_ui',room=0)]; x=C.objs(4.6,5.7,None,('MESH','LIGHT')); lec=list({*lec,*[o for o in x if 6.5<C.center(o)[1]<7.7 and C.center(o)[2]<1.3 and np.ptp(C.bounds(o),0).max()<1.3]}); C.only(lec,'A'); C.act(lec,pos=[(.08,0),(.74,-1.25,SOFT)]); st=C.find('nst_stub',room=0); C.only(st,'A'); C.act(st,pos=[(.20,0),(.86,-1.35,SOFT)])
    a=math.radians(217); nb=C.find('nst_nbi',room=0)+ok(bel); C.only(nb,'A'); G['nbv']=np.array([math.cos(a),math.sin(a)]); G['nbk']=Keys((.06,0),(.94,5.2,bez(.55,.80))); C.act(nb,pos=lambda t:(*(G['nbv']*float(G['nbk'](t))),0.)); print('안내대',[o.name for o in lec])
    # ---- 액체 금속
    m=newmat('mo_liq','#f0f2f3',.035,metal=1); N=NT(m.node_tree); p=m.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value=hexc('#ff9fc0'); m.node_tree.links.new(C.knob(N,'hot',0.),p.inputs['Emission Strength']); G['liq']=C.grid('mo_drop',len(MQ),28,m,wrap=True,copies=N9)
    # ---- 다음 방의 원자와 결합
    L=lattice(C); G['L']=L; [C.only(v,'B') for q in('atom','wire','bond') for v in L[q].values()]; C.act(L['rail'],pos=[(0,-.56),(1.72,-.56),(2.22,0,SOFT)])
    lb=C.find('nst_lec',room=1); y=[o for o in C.objs(30.3,31.5,None,('MESH','LIGHT')) if 9.2<C.center(o)[1]<10.2 and C.center(o)[2]<1.3 and np.ptp(C.bounds(o),0).max()<1.3]; C.act(list({*lb,*y}),pos=[(0,-1.25),(1.62,-1.25),(2.28,0,SOFT)])
    G['hw']=C.tubes('mo_wire',23,2,M['nst_steel'],seg=6)
def drops(t):
    """(9, 자리, 둘레, 3)"""
    e=float(PIN(t)); w=float(RND(t)); s,r=prof(min(e,1.)) if e<1 else (S1+(S2-S1)*w,R1+(R2-R1)*w); g=float(Keys((.16,0.),(.84,1.,SOFT))(t)); r=r*g; o=[]
    for k in range(N9):
        f=float(bez(.38,.34)(np.clip((t-T_GO[k])/(T_AR[k]-T_GO[k]),0,1))); q=max(t-1.36,0); v=1+.13*math.exp(-q/.17)*math.cos(2*pi*q/.30)*min(q/.05,1)*w; ss=s*v; rr=r/math.sqrt(v); th=ANG[k]+ss/RM*(1-w); R_=RM; er=np.stack([np.cos(th),np.sin(th),0*th],-1); et=np.array([-math.sin(ANG[k]),math.cos(ANG[k]),0]); c=np.array([TC[0],TC[1],TC[2]])+er*R_ if w<=0 else (np.array([TC[0],TC[1],TC[2]])+er*R_)*(1-w)+(PR[k]+et*ss[:,None])*w
        c=c+(PA[CHR[TO[k]]]-PR[k])*f; ph=np.arange(28)*2*pi/28; er=er*(1-w)+np.array([math.cos(ANG[k]),math.sin(ANG[k]),0])*w; er/=np.linalg.norm(er,axis=1)[:,None]; o.append(c[:,None]+rr[:,None,None]*(er[:,None]*np.cos(ph)[:,None]+np.array([0,0,1.])*np.sin(ph)[:,None]))
    return np.stack(o)
def pose(C,u):
    t=C.t
    # 플라스마가 오므라든다: 바깥 겹부터, 자기축의 고리로
    am=[]
    for i,g in enumerate(G['pl']+[G['line']]):
        f=(1.,.95,.87,.76,.62,.46,.28,1.012)[i]; q=float(bez(.45,.50)(np.clip((t-.04-.025*i)/(.74),0,1))); src=g.src; C.show(src,False); a=1-float(S(.55,1.,q)) if i<7 else 1-float(S(.25,.80,q)); am.append(a)
        if a<.004: g.on=False; continue
        X=np.array(C.inv@src.matrix_world); p=g.L0; r=np.hypot(p[:,0],p[:,1]); k=.17/(.52*f); R0=RM+.03*(1-f) if i<7 else RM; rr=(R0+(RM-R0)*q)+(r-R0)*(1+(k-1)*q); zz=p[:,2]*(1+(k/1.45-1)*q); P=np.stack([p[:,0]*rr/r,p[:,1]*rr/r,zz],-1); g.set(P@X[:3,:3].T+X[:3,3]); Z.setv('nst_p%d'%i if i<7 else 'nst_line','AMP',a)
    Z.setv('nst_px','AMP',1-float(S(.02,.30,t)))
    for o in G['lt']: o.data.energy=9*(.12+.88*am[2])*(1-float(S(.45,.95,t)))
    # 고리와 방울
    if t>.17: G['liq'].set(drops(t)); C.turn(hot=1.6*(1-float(S(.35,1.05,t))))
    Z.setv('nst_flow','TIME',(I.T0-(SEC-t))*.4)                                                       # 결합 속을 흐르는 빛: 흐르다가 정지 화면의 무늬에서 만난다
    # 단면 두 짝
    w=float(FOLD(t)); C.turn(fold=w+1.6*float(S(95,W0,w)),foldp=w-7.,capa=1.,capb=1.)
    if w<=-4.5: C.show(G['ca']+G['cb'],False)                                                        # 다 거둔 뒤에는 아주 뺀다(잘린 면이 겹겹이 남으면 점이 끼어든다)
    for o,lo in G['bin']: C.show(o,w>max(lo,.6))
    for O,s in((G['ca'],1),(G['cb'],-1)): C.move(O,TR(tuple(TC))@Matrix.Rotation(math.radians(s*(W0-w)),4,'Z')@TR(tuple(-TC)))
    # 원자: 크롬 아홉은 방울이 대신한다
    L=G['L']; [C.show(L['atom'][i],False) for i in CHR]; off={}
    for i in LOW:
        q=(t-T_DN[i])/DUR; dz=UP[i]*(1-float(bez(.42,.22)(np.clip(q,0,1)))); off[i]=dz; vis=q>0; seen(C,L['atom'][i]+L['wire'][i],vis); vis and C.move(L['atom'][i]+L['wire'][i],TR((0,0,dz)))
    for n,k in enumerate(TO):
        i=CHR[k]; off[i]=0.; O=L['wire'][i]
        if O: dz=(3.62-(PA[i,2]+RAD[i]))*(1-float(SOFT(np.clip((t-T_AR[n]+.10)/.36,0,1)))); C.show(O,t>T_AR[n]-.10); C.move(O,TR((0,0,dz)))
    # 낮은 원자를 내리는 줄: 결합이 물리고 나면 천장으로 감긴다
    H=[]; cut=[]
    for i in range(23):
        on=i in LOW and not L['wire'][i] and t>T_DN[i]; z=PA[i,2]+RAD[i]+off.get(i,0); q=float(SOFT(np.clip((t-2.24-.02*(i%5))/.36,0,1))); H.append([(PA[i,0],PA[i,1],3.60),(PA[i,0],PA[i,1],min(z,3.59))]); cut.append(1-q if on and z<3.55 else 0.)
    G['hw'].set(np.array(H),.0062,(np.zeros(23),np.array(cut))) if max(cut)>0 else G['hw'].set(None)
    # 결합
    for k,O in L['bond'].items():
        s=float(bez(.30,.45)(np.clip((t-TB[k])/DB,0,1))); C.show(O,s>.004)
        if .004<s<1: C.move(O,grow(k,s,(0,0,off[BD[k][0]])))
def dist(p,u,l,pa):
    t=u*SEC; q=C_.hull(p); z=p[...,2]; x,y=q[...,0],q[...,1]; dx,dy=x-TC[0],y-TC[1]; r=np.hypot(dx,dy); ad=np.abs((np.degrees(np.arctan2(dy,dx))-AB+540)%360-180); fan_=np.radians(ad-float(FOLD(t)))*np.maximum(r,.05)
    fl=float(RF(t))-hexd(x-C0[0],y-C0[1],.35); wa=float(RW(t))-r
    px,py=plane(p,C_.eye); X,Y,h=cells(px,py,18.36-OFF[0]); g=CEIL(np.hypot(X-TC[0],Y-TC[1]),t); ce=g*.62-.04-h; ce=np.where((py>10.9)|(px<1.26)|(X<1.2),float(Keys((1.15,-1.),(2.2,16.,LIN))(t))-r,ce)
    up=(z>3.12)&(z<4.)&(y<11.2)&(y>1.72)&(x<17.66); d=np.where((z<.145)|(z<.24)&(r<4.4),fl,np.where(up,ce,wa)); d=np.minimum(d,fan_)
    if l=='A':
        rr=np.hypot(p[...,0]-TC[0],p[...,1]-TC[1]); bd=((rr<3.74)&(z>.24)&(z<3.27))|((rr<3.3)&(z<3.52)&(z>.24)); n=G['nbv']; k=float(G['nbk'](t)); a=(p[...,0]-TC[0])*n[0]+(p[...,1]-TC[1])*n[1]-k; b=-(p[...,0]-TC[0])*n[1]+(p[...,1]-TC[1])*n[0]; nb=(a>3.73)&(a<8.3)&(np.abs(b)<1.05)&(z>.03)&(z<3.3); d=np.where(bd|nb&(t<1.),np.minimum(d,-1.),d)
    elif t>1.2: c=PA.mean(0); d=np.maximum(d,np.where((np.hypot(p[...,0]-c[0],p[...,1]-c[1])<3.2)&(z>.17)&(z<3.2),1.,-9.))
    return d
