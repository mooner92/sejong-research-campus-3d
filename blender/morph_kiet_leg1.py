"""반도체와 이차전지(KIET_1) → 산업 공급망(KIET_2): 만든 전지와 웨이퍼가 상자에 실려 컨테이너로 쌓이고, 배가 되어 바다로 나간다
전지 탑이 받침 속으로 내려앉으며 층마다 둥근 물결이 번져 받침이 검은 물판이 된다. 전지 탁자는 벽이 올라오고 지붕이 닫혀 컨테이너가 된다
→ 왼쪽에서 컨테이너가 세 단으로 줄지어 밀려와 웨이퍼 벽을 덮고, 클린룸의 유리는 접이문처럼 오른쪽으로 접혀 물러난다. 전지를 실은 컨테이너가 비어 있던 칸으로 들어간다
→ 물판이 넓어지며 떠올라 바다 탁자가 되고, 천장 반송 레일은 고리로 오므라들어 그 위의 등이 된다. 섬과 부두가 떠오르고 배가 돌아와 닿는다
  python morph2.py morph_kiet_leg1 strip"""
from morph2 import *
import inst_kiet as KT
from morph_kiep_edge import mend
from morph_kiet_kit import *
K='KIET'; I0=1; SEC=2.5; OFF=(16.,0.)
eyeat=lambda t:np.array([18.9,12.9,1.6])+np.array([0,0,.08])*smooth(float(np.clip(t/SEC,0,1)))
azd=lambda x,y,e:np.degrees(np.arctan2(np.asarray(y)-e[1],np.asarray(x)-e[0]))
clock=lambda C,u:(0.,min(.33+C.now*3.,5.) if C.back else -3.7*(1-float(SOFT(np.clip((C.t-1.08)/1.36,0,1)))))      # 배가 먼바다에서 돌아와 새 항구에 닿고 부두에 불이 켜진다. 거꾸로일 때는 뱃머리를 앞세워 수문 쪽으로 떠난다
BACK=Keys((0,0),(2.2,1,bez(.17,.58)))
_B=np.linspace(0,2.2,1101); _BT=SEC*(1-BACK(_B))
def since(C,te):
    """안무 시각 te 의 일이 일어난 뒤 실제로 지난 초. 거꾸로 넘길 때도 물결은 안에서 밖으로 번진다"""
    return C.now-np.interp(-np.asarray(te,'f8'),-_BT,_B) if C.back else C.t-np.asarray(te,'f8')
# ================= 컨테이너 벽: 세 단이 왼쪽에서 밀려온다
XP=31.18; Y1=KT.GY+.05; TIER=lambda z:np.clip(np.floor((z-.12)/1.102),0,2).astype(int); T0,T1=.26,1.40; ROW=[Keys((T0+q,14.9),(T1+q,0,bez(.42,.34))) for q in(0.,.09,.18)]; YE=Y1-14.3
lead=lambda j,t:YE+float(ROW[j](t))
_T=np.linspace(0,SEC,2601); TF=float(np.interp(-7.9,[-lead(0,q) for q in _T],_T))                 # 첫 줄의 머리가 클린룸 왼쪽 끝을 지나는 때
# ================= 클린룸 유리: 접이문
CX0,CX1,CY0,CY1,RC=23.6,32.86,.5,7.3,2.5
_A=np.array([(CX1,CY1)]+[(CX0+RC+RC*math.cos(a),CY1-RC+RC*math.sin(a)) for a in np.linspace(pi/2,pi,33)]+[(CX0,CY0)]); _D=np.r_[0,np.cumsum(np.linalg.norm(np.diff(_A,axis=0),axis=1))]; FT=_D[-1]
def fac(s): s=np.asarray(s,'f8'); q=np.stack([np.interp(s*FT,_D,_A[:,k]) for k in(0,1)],-1); q[...,0]-=np.maximum(s-1,0)*FT; return q      # s>1 은 창을 따라 화면 밖으로
NP=12; SX=1+4.6/FT; FOLD=Keys((TF,0),(TF+.86,SX,bez(.34,.55)))
def line(t,e):
    """바뀐 쪽(왼쪽)의 끝 방위: 처음에는 컨테이너 첫 줄의 머리, 다음에는 접히는 유리의 문설주"""
    if t<TF: return float(azd(XP,lead(0,t),e))
    p=fac(float(FOLD(t))); return float(azd(p[0],p[1],e))-(30. if t>TF+.86 else 0.)
# ================= 바다 탁자
S16=TR((-16,0,0))@KT.seaframe(); S16A=np.array(S16); S16I=np.array(S16.inverted()); RT,VD,TC=KT._rt,KT._vd,KT.TC; DW,DD=KT.DW,KT.DD; NT_=480; BC=np.array([21.45,7.]); TX=np.array([21.467,6.841])
def even(P,n=NT_):
    q=resample(np.asarray(P,'f8'),n*4,closed=True); a=np.arctan2(q[:,1]/DD,q[:,0]/DW); i=int(np.argmin(np.abs(a))); return np.roll(q,-i,0)[::4]
sea=lambda P,z:np.c_[P,np.full(len(P),z)]@S16A[:3,:3].T+S16A[:3,3]
r1,r2,r3,r4,r5=(even(rrect(DW-a,DD-b,r)) for a,b,r in((0,0,.35),(.10,.10,.30),(.06,.06,.33),(.7,.6,.3),(.72,.62,.26))); PHI=np.arctan2(r2[:,1]/DD,r2[:,0]/DW)
down=lambda P,z,k=0.:(lambda w:np.c_[w[:,:2]*(1+k)-w[:,:2].mean(0)*k,np.full(len(w),z)])(sea(P,-.115))
def disc(r,z): return np.stack([BC[0]+r*(np.cos(PHI)*RT.x+np.sin(PHI)*VD.x),BC[1]+r*(np.cos(PHI)*RT.y+np.sin(PHI)*VD.y),np.full(NT_,z)],-1)
WW=Keys((.58,0),(1.38,1,bez(.40,.34))); TSW=1.40; UP0=1.00                                       # 물판이 커지는 정도, 진짜 탁자로 바뀌는 때, 섬이 떠오르기 시작하는 때
RISE=lambda w:float(S(0,.55,w))                                                                   # 먼저 떠오르고 넓어진다
def morph(A,B,w): h=RISE(w); o=A+(B-A)*w; o[:,2]=A[:,2]+(B[:,2]-A[:,2])*(h*.35+w*.65); return o
def passed(az):
    """보는 눈에서 방위 az(도)인 곳을 접히는 유리의 문설주가 지나간 때"""
    A=np.minimum.accumulate(np.array([line(q,eyeat(q)) for q in _T])); return float(np.interp(-az,-A,_T))
SINKB=Keys((.04,0),(.86,-2.02,bez(.46,.62)))                                                      # 전지 탑이 가라앉는다
NL=21; LZ=lambda k:.35+.074*k; _S=np.array([SINKB(q) for q in _T]); TX_=[float(np.interp(-(.241-LZ(k)-.066),-_S[:1500],_T[:1500])) if LZ(k)+.066>.241 else 0. for k in range(NL)]   # 층마다 물에 잠기는 때
WET_=Keys((.10,.50),(.74,1.,SOFT))                                                                # 물이 받침 위로 번진 정도(가장자리까지의 몫)
# ================= 천장 레일 → 고리등
HK=Keys((.66,0),(1.66,1,bez(.42,.34))); THH=1.68
rail0,halo1=(lambda q:np.roll(q,-int(np.argmin(np.abs(np.arctan2(q[:,1],q[:,0])))),0))(resample(rrect(15.6,2.,.12),240,closed=True)),(lambda q:np.roll(q,-int(np.argmin(np.abs(np.arctan2(q[:,1],q[:,0])))),0))(resample(rrect(4.1,1.75,.42),240,closed=True))
def loop(t):
    w=float(HK(t)); a=math.radians(54.0*w); q=rail0+(halo1-rail0)*w; c=np.array([25.,9.35])+(np.array([TC.x-16,TC.y])-np.array([25.,9.35]))*w; return c+np.stack([q[:,0]*math.cos(a)-q[:,1]*math.sin(a),q[:,0]*math.sin(a)+q[:,1]*math.cos(a)],-1),w
def inloop(p,e,t):
    """보는 눈에서 천장의 점까지의 선이 레일 고리의 안쪽을 지나는 깊이(m, 밖이면 음수)"""
    w=float(HK(t)); z=3.2+(2.75-3.2)*w; k=(z-e[2])/np.maximum(p[...,2]-e[2],.2); a=math.radians(54.*w); c=np.array([25.,9.35])+(np.array([TC.x-16,TC.y])-np.array([25.,9.35]))*w; x,y=e[0]+(p[...,0]-e[0])*k-c[0],e[1]+(p[...,1]-e[1])*k-c[1]; u,v=np.abs(x*math.cos(a)+y*math.sin(a)),np.abs(-x*math.sin(a)+y*math.cos(a)); r=.12+.30*w; qx,qy=u-(15.6-11.5*w)/2+r,v-(2.-.25*w)/2+r; return -(np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r)
# ================= 전지를 실은 컨테이너
GO=Keys((.585,0),(1.46,1,bez(.42,.34))); SLOT=np.array([XP+.71,8.795]); CT=np.array([28.2,9.35])
G={}
def front(p,u,l,pa):
    t=u*SEC; e=C_.eye; p,_,_=mend(p,e); x,y,z=p[...,0],p[...,1],p[...,2]; a=line(t,e); az=azd(x,y,e); rr=np.hypot(x-e[0],y-e[1]); d=np.radians(az-a)*np.minimum(rr,9.); s=soft(d,.035)
    s=np.where((z<.07)&(x<XP-.2),soft(d-.8,.8),s)
    up=(z>3.12)&(y<11.42)&(x<XP-.2)&~((x>23.4)&(y<7.6)&(z<3.42)); s=np.where(up,soft(d-.5,.5),s); i=inloop(p,e,t); s=np.where(up&(y>8.0),soft(1.15*float(S(1.08,1.36,t))-1.3*(1-float(S(.60,.90,t)))-i,.05),s)
    k=(XP-e[0])/np.maximum(x-e[0],1e-3); yh=e[1]+(y-e[1])*k; zh=e[2]+(z-e[2])*k; L=np.array([lead(j,t) for j in range(3)])[TIER(zh)]; w=soft(yh-L,.03); return np.where((x>XP-.25)&(yh>7.9),w,s)
def setup(C):
    global C_; C_=C; D=bpy.data.objects; G.clear(); P_=lambda *q:[o for o in q if o]
    # ---- 전지 탑: 받침 위의 것을 떼어 가라앉힌다
    rod=C.split('kiet_bat','mo_rod',where=lambda c:(np.hypot(c[:,0]-TX[0],c[:,1]-TX[1])<.056)&(c[:,2]>.245),mat='kiet_chrome'); tw=P_(C.split('kiet_bat','mo_tw',where=lambda c:c[:,2]>.2415),C.split('kiet_batg','mo_twg',where=lambda c:c[:,2]>.2425))+C.find('kiet_layer','kiet_batcap','kiet_batglass','kiet_batring'); C.only(tw+[rod],'A'); C.act(tw,pos=SINKB); C.act([rod],pos=[(.0,0),(.66,3.1,bez(.5,.5))]); G['dais']=P_(D['kiet_bat'],D['kiet_batg']); C.only(G['dais'],'A'); G['tw']=tw+[rod]
    # ---- 받침대와 집게차
    po=C.find('kiet_port',room=0); sc=P_(C.split('kiet_port','mo_kp',mat='kiet_panel'),C.split('kiet_portg','mo_kpg',where=lambda c:c[:,2]>1.2)); C.only(po+sc,'A'); C.act(sc,pos=[(.05,0),(.38,-.545,SOFT),(.90,-1.46,HEAVE)],show=(None,1.02)); C.act(po,pos=[(.38,0),(.90,-.915,HEAVE)],show=(None,1.02)); print('받침대',[o.name for o in po+sc])
    ca=[o for o in C.find('kiet_oht') if not o.hide_render]; l8=[o for o in ca if abs(C.center(o)[1]-8.35)<.3 and C.center(o)[0]<25.5]; l10=[o for o in ca if o not in l8]; C.act(l8,pos=[(.06,(0,0,0)),(.80,(-9.6,0,0),bez(.5,.7))]); C.act(l10,pos=[(.06,(0,0,0)),(.80,(10.2,0,0),bez(.5,.7))]); C.dup(ca); G['ca']=ca; print('반송차',len(l8),len(l10))
    # ---- 레일
    ra=C.split('kiet_r2','mo_rail',where=lambda c:(c[:,2]>3.155)&(c[:,2]<3.245)&((np.abs(c[:,1]-8.35)<.1)|(np.abs(c[:,1]-10.35)<.1)),mat='kiet_steelb'); hg=C.split('kiet_r2','mo_hang',where=lambda c:(c[:,2]>3.235)&((np.abs(c[:,1]-8.35)<.12)|(np.abs(c[:,1]-10.35)<.12)),mat='kiet_dark'); G['rail']=[ra]; C.only([ra,hg],'A'); C.act([hg],pos=[(.30,0),(.62,.30,HEAVE)])
    G['ra']=[flat(C.grid(f'mo_ra{i}',241,8,M['kiet_steelb'],wrap=True)) for i in(0,1)]; hl=ledmix('mo_halo','#ffd6a0','#ffd6a0',1.7,1.7); G['hl']=C.grid('mo_hl',241,2,M['kiet_halo'],light='glow'); G['halo']=C.find('kiet_halo',room=None); C.only(G['halo'],'B')
    # ---- 전지 탁자 → 컨테이너
    cells=[o for o in C.find('kiet_celli') if not o.hide_render]; G['pk']=[D['kiet_pk'],D['kiet_pkg'],D['kiet_pkh']]+cells; C.only(G['pk'],'A'); D_=[C.dup(G['pk'],stay=False)]
    wall=C.pieces('kiet_cw','mo_cw',where=lambda c:(c[:,0]>47.16)&(c[:,0]<47.284)&(c[:,2]>.125)&(c[:,2]<3.425)&(c[:,1]<Y1+.0),mat=('kiet_w0','kiet_w1','kiet_w2','kiet_w3','kiet_gun'),by=lambda c:TIER(c[:,2])*6+np.clip(np.floor((Y1-c[:,1])/2.39),0,5).astype(int)); G['wall']=[(o,int(o.name.rsplit('_',1)[1])) for o in wall]; print('컨테이너',len(wall)); C.only(wall,'B')
    for o in wall: e=C.copy(o,'mo_st_'); e.matrix_world=o.matrix_world.copy(); C.A[e]=1                 # 문 너머로 보이던 끝벽은 그대로 있다
    sl=[o for o,i in G['wall'] if i==2][0]; me=sl.data; n=np.bincount(get(me.polygons,'material_index',len(me.polygons),1,'i4'),minlength=len(me.materials)); names=[m.name if m else '' for m in me.materials]; mt=max((q for q in range(len(names)) if 'kiet_w' in names[q]),key=lambda q:n[q]); G['slot']=sl; mt=me.materials[mt]; print('칸 재질',mt.name)
    W_,H_,L_=1.42,1.08,2.36; b=MB(); g=M['kiet_gun']; hx,hy=L_/2,W_/2
    def side(o,ux,n_):                                                                            # 골판 한 면: o=왼쪽 아래 모서리, ux=옆 방향, n_=바깥
        l=L_ if abs(ux[0])>.5 else W_; q=round((l-.15)/.118); p=(l-.15)/q; at=lambda s,d:(o[0]+ux[0]*s-n_[0]*d,o[1]+ux[1]*s-n_[1]*d); P=[]
        for j in range(q): s=.075+j*p; P+=[(s,.018),(s+p*.36,.018),(s+p*.5,.052),(s+p*.86,.052)]
        P+=[(l-.075,.018)]; k=len(P); b.add([(*at(s,d),z) for z in(.07,H_-.06) for s,d in P],[(j,j+1,k+j+1,k+j) for j in range(k-1)],mt)
        for s0,s1_ in((0,.075),(l-.075,l)): b.add([(*at(s,d),z) for z in(0,H_) for s,d in((s0,0),(s1_,0),(s1_,.075),(s0,.075))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],mt)
        for z0,z1 in((0,.075),(H_-.065,H_)): b.add([(*at(s,d),z) for z in(z0,z1) for s,d in((0,0),(l,0),(l,.075),(0,.075))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],mt)
        for s in(-.002,l-.098):
            for z in(-.002,H_-.073): b.add([(*at(s+i,-.006 if d else .02),z+q_) for q_ in(0,.075) for i,d in((0,1),(.10,1),(.10,0),(0,0))],[(0,1,5,4),(1,2,6,5),(3,0,4,7),(4,5,6,7)],g)
    side((-hx,-hy),(1,0),(0,-1)); side((hx,-hy),(0,1),(1,0)); side((hx,hy),(-1,0),(0,1)); side((-hx,hy),(0,-1),(-1,0)); G['box']=C.put(b,'mo_box',bevel=.003)
    b=MB(); b.b(-hx+.02,hx-.02,-hy+.02,hy-.02,-.05,-.012,mt); [b.b(-hx+.08+j*.118,-hx+.13+j*.118,-hy+.06,hy-.06,-.014,-.002,mt) for j in range(19)]; G['roof']=C.put(b,'mo_roof',bevel=.003)
    # ---- 웨이퍼: 컨테이너가 덮기 직전에 옆날로 돌아선다
    G['wf']=[]
    for o in C.find('kiet_wf',room=0):
        c=C.center(o); e=eyeat(.8); k=(XP-e[0])/(c[0]-e[0]); yh=e[1]+(c[1]-e[1])*k; zh=e[2]+(c[2]-e[2])*k; j=int(TIER(np.array(zh)))
        if yh<7.7: continue
        tc=float(np.interp(-yh,[-lead(j,q) for q in _T],_T)); G['wf'].append((o,c,float(azd(c[0],c[1],e)),tc))
    C.keep([q[0] for q in G['wf']]); C.only([q[0] for q in G['wf']],'A'); print('웨이퍼',len(G['wf']))
    # ---- 클린룸 유리와 기둥
    G['fac']=P_(C.split('kiet_r2','mo_fpost',where=lambda c:(near(c,_A)<.03)&(c[:,2]<2.93)&(c[:,2]>.119),mat='kiet_white'),C.split('kiet_r2g','mo_fglass',mat='kiet_agl2')); C.only(G['fac'],'A'); G['gl']=C.grid('mo_gl',2,NP*6+1,M['kiet_agl2'],layer='A',light='glow'); G['po']=C.tubes('mo_po',NP,2,M['kiet_white'],seg=12,layer='A'); G['stile']=flat(C.grid('mo_stile',2,8,M['kiet_white'],wrap=True)); G['stl']=C.grid('mo_stl',2,2,M['kiet_led_a'],light='glow')
    # ---- 천장의 강철 날개: 앞 방에 없던 자리의 것이 천장에서 내려온다
    lo=C.pieces('kiet_dr','mo_lv',where=lambda c:(c[:,0]>39.6)&(c[:,0]<47.)&(c[:,1]<11.5)&(c[:,2]>3.14)&(c[:,2]<3.275),mat='kiet_blade',by=lambda c:np.round((c[:,0]-.4)/.30)); C.act(lo,pos=[(0,.42),(.36,0,HEAVE)],each=True,show=(0.,None),lag=lambda c:.62+(47.-c[0])*.055); C.dup(lo); print('날개',len(lo))
    # ---- 물판
    mk=lambda n,k,m,lg='int',ln='AB',**q:C.grid(n,k,NT_,m,wrap=True,light=lg,layer=ln,**q); sg=mk('mo_sea',44,M['kiet_sea'],attrs=('q','shore')); C.helpers.remove(sg); h=Put(); h.o,h.l,h.on=sg.o,'AB',True; C.helpers.append(h); C.clones.add(sg.o); G['sea']=(sg,h)
    me=D['kiet_sea'].data; v=get(me.vertices,'co',len(me.vertices),3,'f4'); sh=get(me.attributes['shore'].data,'value',len(me.vertices),1,'f4'); nx=int(np.sum(np.abs(v[:,1]-v[0,1])<1e-5)); G['shore']=(sh.reshape(-1,nx),float(v[:,0].min()),float(v[:,1].min()),.025)
    led=ledmix('mo_seal','#1f7dff','#ffb45e',7,1.5); led2=ledmix('mo_seal2','#1f7dff','#ff8f1a',7,6)
    G['pl']=mk('mo_pl',2,M['kiet_plate']); G['ln']=mk('mo_ln',2,led,'glow'); G['rim']=mk('mo_rim',7,M['kiet_steelb']); flat(G['rim']); G['bs']=mk('mo_bs',2,M['kiet_dark']); G['rb']=mk('mo_rb',2,M['kiet_rub']); G['un']=mk('mo_un',4,led2,'glow'); G['bl']=C.grid('mo_bl',2,2,M['kiet_blade'],copies=230)
    G['tab']=[D[n] for n in('kiet_seabox','kiet_seaboxg','kiet_seabase','kiet_seabaseg')]; G['rsea']=[D['kiet_sea']]
    G['rip']=[C.tubes(f'mo_rip{i}',len(q),241,M[m],seg=5,light='glow') for i,(q,m) in enumerate(RIP)]
    z_=np.array(KT._rt.cross(VD*math.cos(KT.TA)+Vector((0,0,1))*math.sin(KT.TA))); D2=[o for o in bpy.data.objects if o.type=='MESH' and o not in C.clones]; S0I=np.array(KT.seaframe().inverted()); loc=lambda c:np.c_[c,np.ones(len(c))]@S0I.T
    LC=np.array([l[3] for l in KT.LANDS]); QC=np.array([q[1] for q in KT.QUAY]); near_=lambda P:(lambda c:np.argmin(np.hypot(*(loc(c)[:,None,:2]-P[None]).transpose(2,0,1)),axis=1)); gt=[o for o in D2 if o.name.startswith(('kiet_gt','kiet_leaf','kiet_cable'))]; shp=[o for o in D2 if o.name.startswith(('kiet_ship','kiet_wake'))]; rt_=[D['kiet_route']]; gm=[o for o in D2 if o.name.startswith('kiet_portgm')]
    J=[[o] for o in C.pieces('kiet_land',by=near_(LC))]; pt=[o for n in('kiet_port.001','kiet_portg.001') for o in C.pieces(n,by=near_(QC))]; no=lambda o:int(o.name.rsplit('_',1)[1]); J+=[q for q in([o for o in pt if no(o)==k] for k in range(5)) if q]+[gt]; isl=[o for q in J for o in q]; C.only(isl+gm+shp+rt_+G['tab']+G['rsea'],'B'); G['isl']=[]
    for q in J:
        b=np.concatenate([C.bounds(o) for o in q]); l=loc(b); h=float(l[:,2].max())+.012; e=eyeat(1.1); t0=max(UP0,passed(float(azd(b[:,0]-16,b[:,1],e).min()))-.05); d=.50 if h<.3 else .66; C.act(q,pos=[(0,tuple(float(v)*-h for v in z_)),(d,(0,0,0),bez(.22,.30))],show=(0.,None),lag=t0); G['isl'].append(((l[:,0].min()+l[:,0].max())/2,(l[:,1].min()+l[:,1].max())/2,float(np.ptp(l[:,0])+np.ptp(l[:,1]))/4,t0,h)); print('떠오름',[o.name for o in q],'%.2f초 높이 %.2f'%(t0,h))
        if any(o in pt and no(o)==4 for o in q): G['gmt']=t0+d*float(np.interp(1-.045/h,[float(bez(.22,.30)(x)) for x in np.linspace(0,1,101)],np.linspace(0,1,101)))
    under(C,isl,z_); G['gm']=gm; G['shp']=C.keep(shp); c_=(TC.x,TC.y); C.cut(rt_,'route','r',c=c_)
    for o in G['tw']+G['dais']+[q[0] for q in G['wf']]: e=C.copy(o,'mo_sb_'); e.matrix_world=o.matrix_world.copy(); C.B[e]=1        # 다음 방 겹에서 앞 방의 빛이 새어 드는 정도를 정지 화면과 같게
    unshare(C)
def under(C,O,n):
    """바다판의 면 아래로 내려간 부분을 감춘다"""
    w0=C.F@Vector(KT.seaframe().translation); n=(C.F.to_3x3()@Vector(n)).normalized()
    for m in C.own(O).values():
        T=m.node_tree; N=NT(T); i,src=surf_in(T); had=any(q.type=='GROUP' and q.node_tree and q.node_tree.name.startswith('Haze') for q in T.nodes); d=N.n('ShaderNodeVectorMath',{'operation':'DOT_PRODUCT'},i0=N.n('ShaderNodeVectorMath',{'operation':'SUBTRACT'},i0=N.n('ShaderNodeNewGeometry').outputs['Position'],i1=tuple(w0)).outputs[0],i1=tuple(n)).outputs['Value']; a=N.math('GREATER_THAN',d,-.004); T.links.new(N.n('ShaderNodeMixShader',i0=a,i1=N.n('ShaderNodeBsdfTransparent').outputs[0],i2=src).outputs[0],i); had and aov(T,a)
RIP=(((4,7,10,13,16),'kiet_led_b'),((1,19),'kiet_led_a'))
def bil(A,x0,y0,h,x,y): i=np.clip((x-x0)/h,0,A.shape[1]-1.001); j=np.clip((y-y0)/h,0,A.shape[0]-1.001); a,b=i.astype(int),j.astype(int); i,j=i-a,j-b; return (A[b,a]*(1-i)+A[b,a+1]*i)*(1-j)+(A[b+1,a]*(1-i)+A[b+1,a+1]*i)*j
def pose(C,u):
    t=C.t
    # ---- 컨테이너 줄
    for o,i in G['wall']: C.move([o],TR((0,float(ROW[i//6](t)),0)))
    C.show(G['slot'],t>1.47); C.show(G['ca'],t<.84)
    # ---- 전지 탁자가 컨테이너가 되어 물러난다
    g=float(GO(t)); up=float(HEAVE(np.clip((t-.10)/.40,0,1))); rf=float(SOFT(np.clip((t-.34)/.23,0,1))); C.show(G['pk'],t<.575); on=.09<t<=1.47; C.show([G['box'],G['roof']],on)
    if on:
        c=CT+(SLOT-CT)*g; sx=1.285+(1-1.285)*g; z=.018+(.13-.018)*float(S(.3,.9,g)); L=TR((c[0],c[1],z))@RX(-90*float(SOFT(np.clip((t-.62)/.66,0,1))))@Matrix.Diagonal((sx,1,1,1)); C.move([G['box']],L@Matrix.Diagonal((1,1,max(up,.01),1))); C.show(G['roof'],rf>0); C.move([G['roof']],L@TR((1.18*(1-rf),0,1.08))@Matrix.Diagonal((max(rf,.01),1,1,1)))
    # ---- 웨이퍼
    for o,c,a,tc in G['wf']:
        q=float(HEAVE(np.clip((t-tc+.34)/.34,0,1))); q and C.move([o],TR(Vector(c))@RX((92+a)*q)@TR(-Vector(c)))
    # ---- 유리문
    s0=float(FOLD(t)); C.show(G['fac'],t<=TF)
    if TF<t<TF+.90:
        s=np.maximum(np.linspace(0,1,NP*6+1),s0); P=fac(s); G['gl'].set(np.stack([np.c_[P,np.full(len(P),.12)],np.c_[P,np.full(len(P),2.92)]])); q=fac(np.maximum(np.arange(NP)/NP,s0+.0035*np.arange(NP))); G['po'].set(np.stack([np.c_[q,np.full(NP,.12)],np.c_[q,np.full(NP,2.92)]],1),.017)
        a,b=fac(np.array([s0,s0+.004])); T=(b-a)/np.linalg.norm(b-a); N_=np.array([T[1],-T[0]]); a=fac(s0); hw,hd=.055*min(1,(t-TF)/.08+.3),.12; co=[a+T*i*hw+N_*j for i,j in((-1,-.07),(1,-.07),(1,-.07),(1,hd),(1,hd),(-1,hd),(-1,hd),(-1,-.07))]; G['stile'].set(np.stack([np.array([[*v,z] for v in co]) for z in(.02,3.365)])); G['stl'].set(np.array([[[*(a+T*i*hw+N_*(hd+.003)),z] for i in(.25,.6)] for z in(.05,3.33)]))
    # ---- 레일 → 고리등
    on=t>.64; C.show(G['rail'],not on); C.show(G['halo'],t>=THH)
    if on and t<THH:
        P,w=loop(t); P=np.concatenate([P,P[:1]]); z0,z1=3.16+(2.72-3.16)*w,3.24+(2.775-3.24)*w; k=1-float(S(.55,1.,w))
        for g_,sg in zip(G['ra'],(1,-1)): o=sg*.07*k-.0225*(1-k); h=.02*k+.0225*(1-k); g_.set(loopsc(P,box8(o-h,o+h,z0,z1)))
        f=float(S(.40,.97,w)); q=-.07*k-.0225*(1-k)-(.02*k+.0225*(1-k))-.0006; G['hl'].set(loopsc(P,[(q,z0+.008),(q,z0+.008+.028*f)]) if f>0 else None)
    # ---- 물판
    w=float(WW(t)); C.show(G['dais'],t<.03); fin=t>=TSW; C.show(G['tab'],fin); sg,h=G['sea']; C.show(G['rsea'],t>=2.12); h.on=t<2.12 and t>=.03; C.turn(route=float(Keys((UP0+.18,.0),(2.18,3.2,SOFT))(t)))
    E=morph(disc(1.0,.24),sea(r2,0.),w); fs=float(WET_(t))
    cen=lambda f:(BC if f is None else f); C0_=np.array([*BC,.24])*(1-w)+S16A[:3,3]*w; C0_[2]=.24+(S16A[2,3]-.24)*(RISE(w)*.35+w*.65)
    if h.on:
        f=np.linspace(0,1,44)[:,None,None]**.8*fs; P=C0_+(E-C0_)[None]*f; R_=np.linalg.norm(E-C0_,axis=1)[None]*f[...,0]; z=np.zeros(R_.shape); amp=(1-float(S(1.75,2.1,t)))*(float(S(.03,.35,t)) if C.back else 1.)
        for k in range(0,NL,2): z+=ripple(R_-.40,since(C,TX_[k]),v=1.9,lam=.34,amp=.016,tau=.42)
        for tq in(1.48,1.62): z+=ripple(R_-.2,since(C,tq),v=2.3,lam=.5,amp=.007,tau=.40)
        nrm=S16A[:3,2]*w+np.array([0,0,1.])*(1-w); P=P+(z*amp*np.minimum((1-f[...,0])*8,1))[...,None]*nrm; X=np.concatenate([P,np.ones((*P.shape[:2],1))],-1)@S16I.T; A,x0,y0,q_=G['shore']; sg.on=True
        L_=np.array([i for i in G['isl'] if i[4]<.3]); T_=L_[np.argmin(np.hypot(X[...,0,None]-L_[:,0],X[...,1,None]-L_[:,1]),-1),3]; glow=S(-.04,.46,t-T_)                                             # 얕은 바다는 섬마다 떠오르는 때에 맞춰 옅어진다
        for cu,cv,cr,t0,h_ in G['isl']:
            if 0<since(C,t0)<1.: X[...,2]+=ripple(np.maximum(np.hypot(X[...,0]-cu,X[...,1]-cv)-min(cr,.30)*.6,0),since(C,t0)-.03,v=1.25,lam=.30,amp=.0075,tau=.34)*amp*float(S(.40,.85,w))*np.minimum((1-f[...,0])*8,1)
        sg.set(X[...,:3],shore=bil(A,x0,y0,q_,X[...,0],X[...,1])*glow); sg.o.matrix_world=C.F@S16
    if .03<=t and not fin:
        A=[disc(r,z) for r,z in((1.015,.24),(1.05,.24),(1.06,.24),(1.08,.22),(1.095,.20),(1.095,.095),(1.08,.09))]; B=[sea(r2,0.),sea(r2,.015),sea(r2,.030),sea(r1,.030),sea(r1,.028),sea(r1,-.10),sea(r4,-.115)]; mm=lambda a,b:morph(a,b,w)
        G['pl'].set(np.stack([C0_+(E-C0_)*fs,E]) if fs<.995 else None); G['rim'].set(np.stack([mm(a,b) for a,b in zip(A,B)])); G['ln'].set(np.stack([mm(disc(1.0,.2412),sea(r1*1.0012,-.058)),mm(disc(1.015,.2412),sea(r1*1.0012,-.052))]),q=S(.0,.7,w))
        G['bs'].set(np.stack([mm(disc(1.08,.092),sea(r5,-.115)),mm(disc(1.08,.03),down(r5,.10))])); G['rb'].set(np.stack([mm(disc(1.08,.03),down(r5,.10,-.015)),mm(disc(1.08,.02),down(r5,.02,-.015))])); G['un'].set(np.stack([mm(disc(a,z),down(r5,.098,k)) for a,z,k in((1.085,.05,.0),(1.119,.05,.0118),(1.12,.049,.012),(1.12,.035,.0121))]),q=S(.0,.8,w))
        if w>.03:
            i=np.arange(230)*NT_/230; j=i.astype(int); f_=(i-j)[:,None]; at=lambda P:P[j]*(1-f_)+P[(j+1)%NT_]*f_; tp,bt=(at(mm(a,b)) for a,b in((disc(1.08,.092),sea(r5,-.12)),(disc(1.08,.03),down(r5,.11)))); nx=np.roll(tp,-1,0)-tp; nx[:,2]=0; nx/=np.maximum(np.linalg.norm(nx,axis=1),1e-9)[:,None]; o_=np.stack([nx[:,1],-nx[:,0],0*nx[:,0]],-1); q=.009*float(S(.03,.5,w)); G['bl'].set(np.stack([np.stack([v+o_*.034-nx*q,v+o_*.034+nx*q],1) for v in(tp,bt)],1))
        else: G['bl'].set(None)
    # ---- 배: 먼바다의 점에서 다가온다
    k=float(Keys((1.13,.02),(1.94,1,bez(.30,.40)))(t)); C.show(G['shp'],t>1.13); C.show(G['gm'],t>G['gmt'])
    if k<1:
        p=C.live.get(G['shp'][0],C.base[G['shp'][0]]).translation; [C.move([o],TR(p)@Matrix.Scale(k,4)@TR(-p)) for o in G['shp']]
    # ---- 층이 잠긴 자리에서 번지는 빛의 고리
    if t<1.5 and t>.03:
        for g_,(I_,_) in zip(G['rip'],RIP):
            Q=[];R_=[]
            for k in I_: a=float(since(C,TX_[k]))/.42; f=.46+.54*float(np.clip(a,0,1))**.8; q=np.concatenate([E,E[:1]])[np.linspace(0,NT_,241).astype(int)]; Q.append(C0_+(q-C0_)*f+np.array([0,0,.004])); R_.append(.0055*max(1-a,0)**1.2*min(a/.12,1) if a>0 else 0.)
            g_.set(np.stack(Q),np.maximum(np.array(R_),1e-5))
def loopsc(P,sec):
    """닫힌 곡선(첫 점=끝 점)"""
    q=P[:-1]; T=np.roll(q,-1,0)-np.roll(q,1,0); T/=np.maximum(np.linalg.norm(T,axis=1),1e-9)[:,None]; N_=np.stack([T[:,1],-T[:,0]],-1); Z=np.stack([np.c_[q+N_*o,np.full(len(q),z)] for o,z in sec],1); return np.concatenate([Z,Z[:1]])
