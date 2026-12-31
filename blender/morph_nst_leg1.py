"""원자 23개(NST_1) → 로켓엔진 시험(NST_2): 연구한 소재를 말아 시험대에 올린다. 벌집 천장(그래핀 한 장)이 양 끝부터 말려 내려와 관이 되고, 그 관이 엔진의 시험관이 된다
붉은 이음봉과 결합이 풀리고 원자가 줄에 감겨 벌집 칸 속으로 올라간다 → 천장판의 두 변이 떨어져 큰 호를 그리며 내려와 밑에서 맞물린다. 칸 여덟을 말면 둘레가 유리관과 꼭 같다. 지나간 자리에 다음 방이 있다
→ 오른쪽에서 엔진이 시험대째 들어와 관 입에 맞물린다 → 쇠고리 다섯이 관을 왼쪽으로 훑어 벌집 껍데기를 접어 밀고, 유리관 속에 불꽃 마디가 엔진 쪽부터 이어진다
  python morph2.py morph_nst_leg1 strip"""
from morph2 import *
from morph_nst_kit import *
K='NST'; I0=1; SEC=2.8; OFF=(18.9,0.); SOFT_EDGE=.05; pi=math.pi
E3=np.array(Z.EB); EB=E3-np.array([*OFF,0]); EH=Z.EH; AXV=np.array([math.cos(EH),math.sin(EH),0]); LN=6.40                      # 엔진 입의 가운데(다음 방, 앞 방 좌표), 관의 방향과 길이
clock=lambda C,u:(min(u*SEC,1.2),0.)
# ================= 말리는 천장
R0=8*RH*math.sqrt(3)/(2*pi); YF=6.0; DEL=2.2; SG=np.linspace(0,4.7,471); T_R=.60
def curve(e):
    """펴진 판(e=0)에서 관(e=1)으로: 판을 따라 잰 거리 SG 에서의 (옆, 아래로, 기운 각). 끝부터 굽고 가운데는 나중에 굽는다"""
    m=4.7-(4.7+DEL)*e; k=S(0,1,(SG-m)/DEL)/R0; c=lambda f:np.r_[0,np.cumsum((f[1:]+f[:-1])/2*np.diff(SG))]; th=c(k); return c(np.cos(th)),-c(np.sin(th)),th
_e=np.linspace(0,1,101); _y=np.array([np.abs(curve(q)[0][:425]).max() for q in _e]); YOUT=lambda e:float(np.interp(e,_e,_y))+.13
ZC=lambda e:3.26+(EB[2]+R0-3.26)*e
_c=np.array([(q[0][416],q[1][416]+ZC(k)) for k in _e for q in [curve(k)]]); _l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(_c,axis=0),axis=1))]; _l/=_l[-1]
def EE(t): return float(np.interp(float(bez(.40,.40)(np.clip((t-T_R)/1.04,0,1))),_l,_e))                # 판의 끝이 지나는 길을 고르게 나눈다(무겁게 떠나 길게 멎는다)
def insheet(X,Y):
    i=np.round((X-18.66)/.9).astype(int); o=np.where(i%2==0,6.2655,5.7459); return (i>=9)&(i<=16)&(np.abs(Y-o)<3.75)
YS=Keys((.08,15.),(.80,4.25,bez(.35,.75)),(1.05,0.,LIN)); _z=np.array([ZC(q)+curve(q)[1][416] for q in _e]); ZW=lambda t:(float(np.interp(EE(t),_e,_z))-_z[-1])/(_z[0]-_z[-1])*3.45-.10+1.*(1-float(S(T_R-.02,T_R+.14,t))); YT=lambda t:max(float(YS(t)),YOUT(EE(t)))-2.75*float(S(1.34,1.76,t))
# ================= 원자와 결합
ZT_=P2[:,2]; T_UP=.15+.05*(ZT_.max()-ZT_)+.055*(3.4-np.abs(P2[:,1]-YF))+.008*(np.arange(23)%4); DUR=.50;                       # 판의 변에 가까운 것부터
TB=np.array([.0 if k=='fus' else .05+.014*(n%5) for n,(i,j,k) in enumerate(BD)]); DB=.24
# ================= 엔진이 들어오고 고리가 훑는다
T_D=1.98; DE=Keys((1.24,4.7),(1.98,0.,bez(.30,.34))); FS=Keys((T_D,.50),(2.55,6.44,bez(.45,.45))); FJ=Keys((2.10,-1.6),(2.77,8.2,bez(.30,.60))); EXH=Keys((1.46,2.5),(2.06,0,HEAVE)); ZR=[1.28*k for k in range(1,6)]; ZS=(.64,3.2,5.76)
front_=lambda t:max(.04,.50-float(DE(t))) if t<T_D else float(FS(t))
G={}
def setup(C):
    global C_; C_=C; G.clear(); L=lattice(C,0); G['L']=L; [C.only(v,'A') for q in('atom','wire','bond') for v in L[q].values()]; C.act(L['rail'],pos=[(.18,0),(.62,-.56,SOFT)]); G['hw']=C.tubes('mo_wire',23,2,M['nst_steel'],seg=6); G['hg']=C.tubes('mo_hang',10,2,M['nst_steel'],seg=6)
    small=lambda a,b,c,d:[o for o in C.objs(a,b,None,('MESH','LIGHT')) if c<C.center(o)[1]<d and C.center(o)[2]<1.3 and np.ptp(C.bounds(o),0).max()<1.3]
    C.act(list({*C.find('nst_lec',room=0),*small(30.3,31.5,9.2,10.2)}),pos=[(.10,0),(.60,-1.25,SOFT)]); tr=C.find('nst_track',room=0); C.act(tr,pos=[(.30,0),(.80,.45,SOFT)])
    # ---- 벌집 천장판
    w=lambda c:insheet(*cells(c[:,0],c[:,1],18.36)[:2]); sh=[C.split(n,n+'_sh',where=w) for n in('nst_honey','nst_honeyg','nst_honeye')]; sh=[o for o in sh if o]; C.only(sh,'A'); G['sh']=[Rig(C,o,'AB') for o in sh]; C.dim([g.o for g in G['sh']],'nst_lcell','lk'); print('천장판',[len(g.L0) for g in G['sh']],[g.P0.min(0).round(2).tolist()+g.P0.max(0).round(2).tolist() for g in G['sh']])
    for g in G['sh']: g.s=g.P0[:,1]-YF; g.lx=g.P0[:,0]-26.16; g.h=g.P0[:,2]-3.26
    zmin=min((ZC(q)+curve(q)[1][:425]).min() for q in _e); print('판의 가장 낮은 곳',round(float(zmin),2))
    # ---- 시험관: 고리, 봉, 받침, 원판, 배기부
    T={}
    for o in C.find('nst_cham',room=1):
        g=islands(o.data); n=g.max()+1
        def by(c,g=g,n=n):
            v=c-E3; lz=v@AXV; lo=np.full(n,9e9); hi=-lo; zh=hi.copy(); np.minimum.at(lo,g,lz); np.maximum.at(hi,g,lz); np.maximum.at(zh,g,c[:,2]); rr=np.full(n,-9.); np.maximum.at(rr,g,np.hypot(v[:,2],-v[:,0]*AXV[1]+v[:,1]*AXV[0])); m=(lo+hi)/2; k=np.clip(np.round(m/1.28),1,5).astype(int); j=np.abs(m[:,None]-np.array(ZS)).argmin(1)
            return np.where(zh<.06,0,np.where(hi-lo>4,1,np.where(hi<.2,2,np.where(lo>6.42,3,np.where((np.abs(m-1.28*k)<.10)&(rr>1.36),10+k,20+j)))))[g]
        for q in C.pieces(o,by=by): T.setdefault(int(q.name.split('_')[-1].split('.')[0]),[]).append(q)
    print('시험관',{k:len(v) for k,v in sorted(T.items())}); G['T']=T; G['cyl']=C.find('nst_cyl',room=1); T.setdefault(1,[]).extend(G['cyl']); lt=[o for o in bpy.data.objects if o.type=='LIGHT' and o.name.split('.')[0]=='fl']
    G['eng']=[o for o in C.find('nst_eng','nst_noz','nst_fl','nst_tank',room=1)]+lt+T[2]; G['jl']=sorted([o for o in bpy.data.objects if o.type=='LIGHT' and o.name.split('.')[0]=='jl'],key=lambda o:o.name); G['fl']=lt; print('엔진',[o.name for o in G['eng']]); C.only(G['eng']+[o for v in T.values() for o in v],'B'); G['M0']=C.inv@G['cyl'][0].matrix_world
    # ---- 앞의 부품 진열대, 안내대, 난간
    pl=C.split('nst_part','nst_plinth',where=lambda c:c[:,2]<.345,whole=True); lx=lambda c:np.clip(np.round((((c-np.array([46.05,9.25,0]))@AXV)+1.38)/.92),0,3).astype(int); CL={}
    for o in C.find('nst_part',room=1):
        for q in C.pieces(o,by=lx): CL.setdefault(int(q.name.split('_')[-1].split('.')[0]),[]).append(q)
    pa=[o for v in CL.values() for o in v]; C.act([pl]+pa,pos=[(0,-.36),(1.22,-.36),(1.66,0,SOFT)]); [C.act(v,pos=[(0,-.58),(1.46+.08*(3-k),-.58),(1.98+.08*(3-k),0,bez(.40,.36))]) for k,v in CL.items()]; print('진열대',pl.name,{k:[o.name for o in v] for k,v in CL.items()})       # 단이 먼저 바닥에서 올라오고 그 위로 부품이 하나씩
    C.act(list({*C.find('nst_lec',room=1),*small(50.0,51.2,9.6,10.6)}),pos=[(0,-1.25),(1.40,-1.25),(1.98,0,SOFT)])
    rl=C.split('nst_r3s','nst_r3s_rl',where=lambda c:c[:,2]>.03,whole='any'); rl and C.act([rl],pos=[(0,-.56),(1.50,-.56),(2.0,0,SOFT)])
    G['fr']=[(q,M[q].node_tree.nodes['FRONT'].outputs[0]) for q in M if q.startswith('nst_j') and M[q].node_tree and 'FRONT' in M[q].node_tree.nodes]; print('불꽃',[q for q,_ in G['fr']])
def pose(C,u):
    t=C.t; L=G['L']; T=G['T']
    # 원자가 줄에 감겨 올라간다
    H=[]; cut=[]; dz={}
    for i in range(23):
        q=float(np.clip((t-T_UP[i])/DUR,0,1)); dz[i]=(3.70-(P2[i,2]-RAD[i]))*float(bez(.50,.72)(q)); O=L['atom'][i]+L['wire'][i]; seen(C,O,q<1); q<1 and C.move(O,TR((0,0,dz[i])))
        z=P2[i,2]+RAD[i]+dz[i]; H.append([(P2[i,0],P2[i,1],3.60),(P2[i,0],P2[i,1],min(z,3.59))]); cut.append(float(SOFT(np.clip((t-.02-.012*(i%6))/.20,0,1))) if not L['wire'][i] and z<3.55 else 0.)
    G['hw'].set(np.array(H),.0062,(np.zeros(23),np.array(cut))) if max(cut)>0 else G['hw'].set(None)
    for k,O in L['bond'].items():
        s=1-float(bez(.40,.50)(np.clip((t-TB[k])/DB,0,1))); C.show(O,s>.004)
        if .004<s: C.move(O,grow(k,s,(0,0,dz[BD[k][0]])))
    # 천장판
    e=EE(t); F=front_(t); on=t>T_R and F<6.40; C.show([g.src for g in G['sh']],t<=T_R)
    if on:
        y_,z_,th=curve(e); a=EH*e; yc=YF+(EB[1]-YF)*e; kd=1-.81*e
        for g in G['sh']:
            s=np.abs(g.s); sg=np.sign(g.s); Y,Zz,A=(np.interp(s,SG,q) for q in(y_,z_,th)); h=g.h*kd; lat=sg*(Y+h*np.sin(A)); zz=ZC(e)+Zz+h*np.cos(A); l1=.06+g.lx; f=np.clip(g.lx/7.5,0,1); l2=F+f*(6.44-F); l=l1+(l2-l1)*e; ca,sa=math.cos(a),math.sin(a); g.set(np.stack([EB[0]+l*ca-lat*sa,yc+l*sa+lat*ca,zz],-1))
        # 판을 내리는 강선 다섯 쌍: 등마루를 잡고 있다가, 받침과 고리가 지나가면 풀려 감긴다
        hs=.46; Y,Zz=(float(np.interp(hs,SG,q)) for q in(y_,z_)); hp=[]; hc=[]; ca,sa=math.cos(a),math.sin(a)
        for v in(.45,2.05,3.75,5.45,6.95):
            f=v/7.5; l=(.06+v)+(F+f*(6.44-F)-.06-v)*e; w=1-float(S(F+.10,F-.35,l)) if t>=T_D else 1.; free=float(S(T_D-.02+.07*v,T_D+.22+.07*v,t))
            for sg in(-1,1): x=EB[0]+l*ca-sg*Y*sa; q=(x,yc+l*sa+sg*Y*ca); zt=ZC(e)+Zz+.285*kd; hp.append([(*q,3.60),(*q,zt)]); hc.append(max((1-free)*w,0.) if e>.002 else 0.)
        G['hg'].set(np.array(hp),.0065,(np.zeros(10),np.array(hc)))
        C.turn(lk=1-.82*float(S(0,.55,e)))
    # 엔진과 시험관
    D=float(DE(t)); mv=lambda s:TR(tuple(AXV*s)); C.move(G['eng'],mv(-D)); C.show(G['eng'],t>1.23)
    ax=lambda k:G['M0']@TR((0,0,.07))@Matrix.Diagonal((1,1,max(k,1e-3),1))@TR((0,0,-.07))@G['M0'].inverted(); C.move(T[1],mv(-D if t<T_D else 0)@ax((max(F if t>=T_D else .5,.08)-.07)/(LN-.07))); C.show(T[1],t>1.23)
    for k in range(1,6): f=min((F if t>=T_D else .5-D)-.095*(5-k),ZR[k-1]); C.move(T[10+k],mv(f-ZR[k-1])); C.show(T[10+k],t>1.23)
    for j in range(3): f=min((F if t>=T_D else .5-D)-.16-.28*(2-j),ZS[j]); C.move(T[20+j],mv(f-ZS[j])); C.show(T[20+j],t>1.23)
    C.move(T[3],mv(float(EXH(t))))
    # 불꽃: 연소실의 불씨에서 유리관 끝으로
    [Z.setv(q,'TIME',(I.T0-(SEC-t))*.4) for q,_ in G['fr'] if 'TIME' in M[q].node_tree.nodes]; fj=float(FJ(t)); [setattr(v,'default_value',fj) for _,v in G['fr']]; on_=lambda z:Z.ease((fj-z)/Z.FW)
    for k,o in enumerate(G['jl']): o.data.energy=22*.86**k*(.02+.98*on_(k*1.06+.55*1.06))
    for o in G['fl']: o.data.energy=26*(.18+.82*on_(-1.6))
def dist(p,u,l,pa):
    t=u*SEC; e=EE(t); q=C_.hull(p); z=p[...,2]; x,y=q[...,0],q[...,1]; ax_=lambda x:YF+(EB[1]+np.clip(x-EB[0],-6,9)*math.tan(EH)-YF)*e; Y=YT(t); d=np.abs(y-ax_(x))-Y
    px,py=plane(p,C_.eye); X,Yc,h=cells(px,py,18.36); g=SOFT(np.clip((np.abs(Yc-ax_(X))-Y+.30)/.95,0,1)); ce=g*.62-.04-h; ce=np.where(insheet(X,Yc),np.abs(py-ax_(px))-Y,ce); d=np.where((z>3.14)&(z<4.)&(y<11.)&(x<34.8)&(px>18.36)&(py<10.9),ce,d)
    d=np.where((p[...,1]<1.78)&(z>.145)&(z<4.),z-ZW(t),d)                                       # 창 쪽 벽은 그 앞으로 내려오는 천장판의 끝을 따라 위에서 아래로 바뀐다
    if l=='A':
        if t<.95: c=P2.mean(0); d=np.where((np.hypot(p[...,0]-c[0],p[...,1]-c[1])<3.3)&(z>.19)&(z<3.2),np.minimum(d,-1.),d)
    elif t>1.23:
        v=p-EB; lz=v[...,0]*AXV[0]+v[...,1]*AXV[1]; r=np.hypot(-v[...,0]*AXV[1]+v[...,1]*AXV[0],v[...,2]); d=np.where((lz<.6)&(p[...,0]>17.6)&(np.abs(p[...,1]-EB[1])<1.7)&(z>.03)&(z<3.3)|(p[...,0]<26.6)&(p[...,0]>17.6)&(p[...,1]>.95)&(p[...,1]<2.35)&(z>.06)&(z<3.12)|(r<1.6)&(lz>0)&(lz<6.7)&(z>.16),np.maximum(d,1.),d)
    return d
