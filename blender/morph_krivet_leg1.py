"""첨단 산업의 훈련(KRIVET_1) → 저마다의 진로(KRIVET_2): 함께 배우던 엔진 한 대가 넷으로 나뉘어 네 직업의 진열장이 된다
엔진이 한 축에서 네 덩어리로 벌어지고, 저마다 곧게 일어서며 앞으로 나온다. 바닥에서 올라온 나무 받침이 덩어리를 하나씩 받아 품는다 → 둥근 화면은 양끝에서 가운데로 접히고 합판 단이 한 단씩 올라와 언덕이 된다
→ 받침 속에서 유리 덮개와 함께 사진가·요리사·의사·건설 기술자의 물건이 올라오고, 바닥의 선이 네 갈래로 자라는 위로 주황 구슬이 굴러와 길을 고른다
  python morph2.py morph_krivet_leg1 strip"""
from morph2 import *
import inst_krivet as Z
K='KRIVET'; I0=1; SEC=2.8; OFF=(16.6,0.); SOFT_EDGE=.06; pi=math.pi; O3=np.array([*OFF,0.]); rad=math.radians
v3=lambda v:np.array(tuple(v),'f8'); EC=np.array([28.5,5.9,1.72]); SCL=.84; AXD=np.array([math.cos(.10),math.sin(.10),0]); R1=Matrix.Rotation(.10,4,'Z')
ax=lambda m:EC+AXD*(m-.72)*SCL                                                                     # 모형의 축 자리 → 앞 방의 점
CS=[v3(Z.sp_(u,D))-O3 for u,D in Z.CASE_]                                                           # 유리장 넷(왼쪽부터), 앞 방 좌표
# 덩어리: 배기 E, 연소·터빈 T, 압축 C, 팬 F → 왼쪽 유리장부터. 가운데(모형), 벌어지는 거리, 떠나는 때, 끝 크기
SG=[('E',3.30,1.02,.40,.60),('T',2.15,.50,.34,.60),('C',.45,.02,.42,.78),('F',-.85,-.50,.48,.34)]
EXP=Keys((.02,0),(.50,1,bez(.36,.36))); DF_=.66; IN=lambda i:SG[i][3]+DF_                            # 받침 위에 이르는 때
TB=lambda i:.62+.05*i; TR0=lambda i:1.46+.07*i
RF=Keys((.36,-.2),(1.44,13.5,bez(.42,.75))); RC=lambda t:9.2*max(t-.44,0)**1.6-.1; AR=Keys((.80,0),(1.36,1,bez(.42,.45))); C0=np.array([28.5,6.0,0])
CK=bez(.2,.6,.3,.8)
def clock(C,u):
    t=u*SEC
    if t<1.06: return 0.,-3.6*float(S(0,1.0,t))-.0001                     # 왼쪽 문 너머로 보이는 불빛이 툭 바뀌지 않게
    return 0.,-3.6*(1-float(CK(np.clip((t-1.06)/(SEC-1.06),0,1))))-.0001
G={}
def stay(C,O):
    """왼쪽 문 너머로 보이는 다음 방은 그대로 있어야 한다: 움직이는 것은 다음 방 겹에만, 앞 방 겹에는 제자리의 베낌을 둔다"""
    for o in O:
        if o.type in('MESH','EMPTY'): e=C.copy(o,'mo_st_'); e.matrix_world=o.matrix_world.copy(); C.A[e]=1
    return C.only(O,'B')
def setup(C):
    global C_; C_=C; G.clear()
    # ---- 엔진을 네 덩어리로
    en=C.find('kv_eng','kv_pipe','kv_holo','kv_lpc','kv_hp','kv_lpt','kv_fan',room=0); S_={k:[] for k in 'ETCF'}
    for o in en:
        n=o.name; x=C.center(o)[0]
        if n.startswith('kv_pipe'): i=int((n.split('.')+['0'])[1]); k='F' if i<16 else 'C' if x<28.93 else 'T'
        else: k='F' if n.startswith(('kv_engF','kv_engdF','kv_fan','kv_holo')) else 'E' if n.startswith('kv_engE') else 'T' if n.startswith(('kv_engT','kv_lpt','kv_hpt','kv_engK','kv_engg')) else 'C'
        S_[k].append(o)
    G['S']=[S_[q[0]] for q in SG]; C.only(en,'A'); C.dup(en,stay=False); print('덩어리',{k:len(v) for k,v in S_.items()}); G['fl']=[bpy.data.objects['kv_fl']]
    yk=C.find('kv_yoke','kv_cradle',room=0); C.act(yk,pos=[(.22,0),(.74,-1.7,bez(.45,.65))]); C.act(C.find('kv_h0','kv_h1',room=0),size=[(0,1.),(.28,.01,bez(.4,.6))],pivot='mid',show=(None,.28),each=True)
    P=[(28.5+q*math.cos(rad(a)),6.0+q*math.sin(rad(a))) for a,q in((98,4.75),(114,4.75),(171,4.7),(187,4.7),(203,4.75))]
    for i,(x,y) in enumerate(P):
        O=[C.split(n,f'mo_post{i}_{n}',where=lambda c,x=x,y=y:(np.hypot(c[:,0]-x,c[:,1]-y)<.42)&(c[:,2]>.0195)&(c[:,2]<1.5)) for n in('kv_r2','kv_r2s','kv_r2g')]; C.act([o for o in O if o],pos=[(.04+.04*i,0),(.48+.04*i,-1.35,bez(.45,.65))])
    # ---- 유리장: 받침이 먼저, 덮개와 물건은 그 속에서
    for i in range(4):
        q=bpy.data.objects[f'kv_cq{i}']; kn=C.split(q.name,f'mo_knob{i}',where=(None,None,None,None,1.55,None)); base=[bpy.data.objects[n+str(i)] for n in('kv_cb','kv_cq','kv_cl','kv_hole')]; up=[kn]+[bpy.data.objects[n+str(i)] for n in('kv_cg','kv_cj','kv_cjs','kv_bp','kv_bpr') if n+str(i) in bpy.data.objects]; a,b=TB(i),TR0(i); C.act(base,pos=[(0,-.66),(a,-.66),(a+.42,0,bez(.40,.36))],show=(a-.02,None)); C.act(up,pos=[(0,-1.34),(b,-1.34),(b+.58,0,bez(.34,.32))],show=(a+.42,None)); stay(C,base+up)
    G['cl']=[[o for o in bpy.data.objects if o.type=='LIGHT' and np.hypot(*(C.center(o)-O3-CS[i])[:2])<.80 and C.center(o)[2]<2.0] for i in range(4)]; print('유리장 조명',[len(q) for q in G['cl']])
    # ---- 합판 언덕: 한 단씩
    H={}
    def grp(c,g):
        n=g.max()+1; N=np.bincount(g); m=np.stack([np.bincount(g,c[:,k])/N for k in range(3)],-1); lo=np.full((n,3),9e9); hi=-lo; [(np.minimum.at(lo[:,k],g,c[:,k]),np.maximum.at(hi[:,k],g,c[:,k])) for k in range(3)]; r=np.full(n,-1)
        for i in range(n):
            x,y,z=m[i]; big=(hi[i]-lo[i])[:2].min()>2.2
            if y>11.05 or z>2.75 or x<39.5 or lo[i,0]>52.2 or z<.021: continue
            k=(z-.02)/Z.DH
            if big and z<1.86: r[i]=int(k)
            elif not big: L=Z.lvl(x,y); r[i]=int(k) if k<7 and k%1<.10 and abs(L-k)<1.6 else L-1 if L and z>.02+L*Z.DH-.03 else -1
        return r[g]
    for nm in('kv_r3','kv_r3s','kv_r3g'):
        o=bpy.data.objects[nm]; g=islands(o.data)
        for q in C.pieces(o,by=lambda c,g=g:grp(c,g)):
            k=int(q.name.rsplit('_',1)[1].split('.')[0]); k>=0 and H.setdefault(k,[]).append(q)
    for o in bpy.data.objects:
        if o.type=='EMPTY' and o not in C.clones and not o.parent:
            c=C.center(o)
            if 39.5<c[0]<52.2 and c[1]<11 and .25<c[2]<2.8 and (L:=Z.lvl(c[0],c[1])): H.setdefault(L-1,[]).append(o)
    print('언덕',{k:len(v) for k,v in sorted(H.items())})
    for k,O in H.items(): a=.84+.075*k; stay(C,O); C.act(O,pos=[(0,-(k+1)*Z.DH-.75),(a,-(k+1)*Z.DH-.75),(a+.62,0,bez(.36,.32))],show=(a,None))
    # ---- 바닥의 선
    pf=[bpy.data.objects[n] for n in('kv_paths_f','kv_way1','kv_way3')]; tr=v3(Z.sp_(.565,1.9)); stay(C,pf); C.cut(pf,'pf','r',c=tuple(tr[:2])); pa=bpy.data.objects['kv_paths']; ce=C.split(pa,'mo_pc',where=(None,None,None,None,3.2,None)); wa=C.split(pa,'mo_pw',where=(52.25,None,None,None,None,None)); stay(C,[o for o in(pa,ce,wa) if o]); C.cut([pa],'px','x'); wa and C.cut([wa],'pz','z'); ce and C.cut([ce],'pc','x',over=True)
def seg(i,t):
    """i 번 덩어리의 자세: 축을 따라 벌어졌다가 곧게 일어서며 유리장 자리로 가서 받침 속으로 내려앉는다"""
    _,m,ex,t0,k1=SG[i]; c=ax(m); x=float(np.clip((t-t0)/DF_,0,1)); e=float(bez(.40,.36)(x)); th=float(bez(.36,.36)(np.clip(x*1.1,0,1))); s=1+(k1-1)*float(S(.05,.95,x)); d=float(bez(.45,.60)(np.clip((t-IN(i)+.06)/.40,0,1))); a=c+AXD*ex*float(EXP(t)); b=CS[i].copy(); b[2]=1.30; p=a+(b-a)*e; p[2]+=.34*math.sin(pi*e)*(1-.4*e)-2.05*d; return TR(tuple(p))@R1@Matrix.Rotation(pi/2*th,4,'Y')@R1.inverted()@Matrix.Scale(s,4)@TR(tuple(-c)),d<.98
def pose(C,u):
    t=C.t; C.show(C.find('kv_ball',room=1) or [bpy.data.objects['kv_ball']],t>1.07)
    for i,O in enumerate(G['S']): L,on=seg(i,t); C.move(O,L); C.show(O,on)
    al=1-float(S(0,.30,t)); h=M['kv_holoc'].node_tree.nodes['Principled BSDF'].inputs; h['Alpha'].default_value=al; h['Emission Strength'].default_value=3*al
    if al<=.002: C.show([o for o in G['S'][3] if o.name.startswith('kv_holo')],False)
    for o in G['fl']: o.data.energy=22*(1-float(S(.1,.5,t)))
    for i,O in enumerate(G['cl']): [setattr(o.data,'energy',o.data.energy*(.02+.98*float(S(TR0(i),TR0(i)+.6,t)))) for o in O]
    C.turn(pf=7.*float(S(.78,1.62,t)) if t<1.62 else 1e4,px=float(np.interp(t,[.85,2.1],[37.,52.7])) if t<2.1 else 1e4,pz=float(np.interp(t,[1.95,2.5],[0,3.6])) if t<2.5 else 1e4,pc=float(np.interp(t,[2.25,2.72],[52.6,42.])) if t<2.72 else -1e4)
def dist(p,u,l):
    t=u*SEC; q=C_.hull(p); x,y=np.minimum(q[...,0],35.2),q[...,1]; z=p[...,2]; wl=(x>35.)|(y<.95); ce_=(z>2.85)&~wl; e=C_.eye; k=(2.95-e[2])/np.maximum(z-e[2],.3); rc=np.hypot(e[0]+(p[...,0]-e[0])*k-C0[0],e[1]+(p[...,1]-e[1])*k-C0[1]); r=np.hypot(x-C0[0],y-C0[1]); d=np.where(ce_,RC(t)-rc,np.where(z>.31,float(RF(t-.05)),float(RF(t)))-r)
    if l=='A':
        v=p-np.array([28.6,6.1,0]); ra=np.hypot(v[...,0],v[...,1]); a=(np.degrees(np.arctan2(v[...,1],v[...,0]))+36+180)%360-180; m=(ra>5.2)&(ra<5.78)&(np.abs(a)<77.5)&(z<3.24)&(z>.021); d=np.where(m,np.radians(np.abs(a)-78.5*(1-float(AR(t))))*5.45,d)
    if d.ndim==2: m=d>0; d=np.where(m&~solid(m),-1.,d)
    return d
