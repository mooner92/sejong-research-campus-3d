"""사회보장(KIHASA_0) → 사회서비스(KIHASA_1): 평생을 감싸던 리본이 둘러서서 집이 되고, 둥근 문이 열리면 돌봄이 맞이한다
천장에 떠 있던 생애 리본의 윗바퀴가 감겨 내려오고, 바닥에 누워 있던 아랫바퀴는 바깥 모서리부터 일어선다. 두 바퀴가 위아래로 맞닿아 둥근 벽이 된다(사람들은 그 안쪽에 있다)
→ 좌대의 살구색 빛 테가 밖으로 넓어지며 마루가 깔리고, 참나무 기둥 하나가 창을 쓸고 지나가면 창가에서 목재 늑골이 자라 머리 위를 덮는다. 소파는 마루 끝에 밀려 나가고 살림은 집 뒤에서 돌아 나온다
→ 벽의 앞쪽이 양옆으로 갈라져 벽 속으로 들어가며 문이 열린다. 안에 침대와 둥근 등이 보이고 로봇이 쟁반을 들고 문 앞으로 나온다
거꾸로: 같은 장을 1.15배로 되돌린다(문이 닫히고 벽이 두 바퀴로 풀려 리본이 되며 사람들이 드러난다)
엔진은 morph2.py: python morph2.py morph_kihasa_leg0 strip"""
from morph2 import *
import inst_kihasa as KH
from morph_kiep_edge import mend,clean
K='KIHASA'; I0=0; S0=2.6; OFF=(18.1,-.3); SOFT_EDGE=.05; pi=math.pi; rad=math.radians
CX,CY=9.2,6.2; RW,TH,HH=3.585,.17,2.5; RB0,KB=3.637,.126; A0,A1=-172.,58.; MID=123.                                # 둥근 집: 벽 가운데 반지름, 두께, 높이, 벽의 두 끝, 문이 갈라지는 자리(도)
TC=.80; TD=.22                                                                                     # 닫힌 벽의 안쪽과 그 뒤가 다음 방으로 바뀌기 시작하는 때, 걸리는 초
# ================= 빠르기: 아래 시간표는 모두 안무 시각(0..S0)이다. 벽이 닫혀 서 있는 동안과 끝의 잔 움직임은 빨리 지나간다
_o=np.linspace(0,S0,1041); _v=1+.12*(1-S(.10,.30,_o))+.55*S(.50,.66,_o)*(1-S(.98,1.14,_o))+.16*S(1.70,2.0,_o); _w=np.r_[0,np.cumsum((1/_v[1:]+1/_v[:-1])/2*np.diff(_o))]; SEC=round(float(_w[-1])*24)/24; _w*=SEC/_w[-1]
tm=lambda u:float(np.interp(u*SEC,_w,_o))
def cam(C,u,L): C.t=tm(u); return L                                                                # 카메라는 그대로 두고 시각만 바꾼다(엔진이 시간표를 돌리기 전에 부른다)
# ================= 리본: 방위(도), 반지름, 높이, 눕는 각, 폭, 색 자리
ss=np.vectorize(KH.ss,otypes=[float])
def _ribbon():
    A=np.linspace(50,722,420); z=.118+2.74*ss((A-208)/300); q=2.92+.42*ss((A-205)/110)-.72*ss((A-330)/170)-.25*ss((A-520)/120); f=90-78*ss((A-206)/75)-62*ss((A-330)/150)-40*ss((A-560)/120); w=1.12-.5*ss((A-205)/90)-.24*ss((A-500)/200); U=(A-50)/672*.93
    P=np.stack([CX+q*np.cos(np.radians(A)),CY+q*np.sin(np.radians(A)),z],-1); p0=P[-1]; d=(P[-1]-P[-2])/np.linalg.norm(P[-1]-P[-2]); p3=np.array((18.3,13.,2.93)); t=np.linspace(0,1,60)[1:,None]; u=1-t; B=u**3*p0+3*u*u*t*(p0+d*4.2)+3*u*t*t*(p3-np.array((4.6,0,0)))+t**3*p3
    P=np.concatenate([P,B]); a=np.degrees(np.arctan2(B[:,1]-CY,B[:,0]-CX)); a=720+a; f=np.r_[f,np.full(59,-90.)]; w=np.r_[w,np.full(59,.38)]; U=np.r_[U,.93+.07*np.arange(59)/59]
    return np.r_[A,a],np.hypot(P[:,0]-CX,P[:,1]-CY),P[:,2],f,w,U,np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
TA,RA_,ZA,FA,WA,UA_,LA=_ribbon(); NB=len(TA); _l=float(np.interp(410,TA,LA)); TB=np.where(TA<410,TA,410+(LA-_l)*min(360/(LA[-1]-_l),1.1*180/pi/RB0)); up=S(262,352,TB); ZB=.625+1.25*up; RB=np.where(TB>680,RB0-.03,RB0); SS=np.linspace(0,1,NB)
E_=lambda t:HEAVE(np.clip((t-.04-.27*SS)/.64,0,1))
LIP=.018
def section(P,N,w,k,qc,T=None):
    """띠의 단면을 길 P 를 따라: 바깥면 격자와 그 색(0 황동 테, 1 회벽), 안쪽 면. 면의 앞뒤는 원래 리본과 같게 안쪽을 본다(뒤집으면 황동이 어둡게 나온다)"""
    n=len(P); T=np.gradient(P,axis=0) if T is None else T; T=T/np.linalg.norm(T,axis=1)[:,None]; W=np.cross(T,N); W/=np.linalg.norm(W,axis=1)[:,None]; N=np.cross(W,T); at=lambda a,b:P+W*np.broadcast_to(a,(n,))[:,None]+N*np.broadcast_to(b,(n,))[:,None]; h=w/2; l=LIP; e=.005; z=np.zeros(n); qc=np.broadcast_to(qc,(n,))
    G=np.stack([at(-h+l,k/2),at(-h,k/2),at(-h,k/2),at(-h,-k/2-e),at(-h,-k/2-e),at(-h+l,-k/2-e),at(-h+l,-k/2-e),at(-h+l,-k/2),at(-h+l,-k/2),at(h-l,-k/2),at(h-l,-k/2),at(h-l,-k/2-e),at(h-l,-k/2-e),at(h,-k/2-e),at(h,-k/2-e),at(h,k/2),at(h,k/2),at(h-l,k/2)],1)
    return G[:,::-1],np.stack([z]*8+[qc]*2+[z]*8,1),np.stack([at(-h+l+(w-2*l)*j/6,k/2-.005) for j in range(7)],1)
def band(t):
    e=E_(t); th=np.radians(TA+(TB-TA)*e); r=RA_+(RB-RA_)*e; z=ZA+(ZB-ZA)*e; f=np.radians(FA*(1-e)); w=WA+(1.25-WA)*S(.30+.52*S(.86,.90,SS),1,e); k=.035+(KB-.035)*S(.6,1,e); return section(np.stack([CX+r*np.cos(th),CY+r*np.sin(th),z],-1),np.stack([-np.cos(th)*np.cos(f),-np.sin(th)*np.cos(f),np.sin(f)],-1),w,k,S(.02,.20,e)*(1-up)+S(.30,.9,e)*up)
# ================= 마루: 좌대의 빛 테에서 큰 타원으로
EX,EY,EA,EB=9.1,6.05,7.39,4.99
def _ell(p):
    """C1 에서 방위 p 쪽으로 타원까지의 거리"""
    c,s=np.cos(p),np.sin(p); dx,dy=CX-EX,CY-EY; a=(c/EA)**2+(s/EB)**2; b=dx*c/EA**2+dy*s/EB**2; q=(dx/EA)**2+(dy/EB)**2-1; return (-b+np.sqrt(b*b-a*q))/a
GD=Keys((.80,0),(1.52,1,bez(.42,.40))); OUT_=Keys((1.40,0),(2.05,13.,DROP))
def rim(p,t): e=_ell(p); return 3.71+(e-3.71)*float(GD(t))
def deckz(d): return np.where(d<.54,.021+np.clip(d-.04,0,.5)*.158,.1)                               # 타원 끝에서 안쪽으로 d m 들어온 자리의 마루 높이
# ================= 늑골 지붕: 창가 발치에서 벽을 타고 올라 통로 쪽으로 (다음 방의 y, z)
def vault(y,z): a=np.arctan2(np.maximum(z-1.75,0),np.maximum(2.17-y,1e-3)); return np.where(y<2.17,np.where(z<1.75,z,1.75+1.45*a),1.75+1.45*pi/2+y-2.17)
TIP=Keys((.68,-.15),(1.10,4.0,bez(.5,.75)),(1.66,12.7,bez(.22,.45)),(1.86,16.5,LIN))
# ================= 창벽: 참나무 기둥 하나가 집 뒤에서 나와 창을 따라 오른쪽으로 지나가면 다음 방의 창벽이다(가로로 잘라 올리면 기둥이 토막 나 보인다)
XW=Keys((.60,8.1),(.92,3.3,bez(.36,.55)))
# ================= 끝벽: 하루 리듬 화면이 집 뒤에서 벽을 따라 미끄러져 나온다
PAN=Keys((.80,-5.2),(1.52,0,bez(.40,.36))); PIN=Keys((1.38,-.62),(1.72,0,SOFT)); YP=lambda t:10.60+float(PAN(t))+float(Keys((1.46,0),(1.90,4.,DROP))(t))
def behind(p,e):
    """눈에서 보아 닫힌 벽에 가려지는 자리"""
    d=p-e; a=d[...,0]**2+d[...,1]**2; ex,ey=e[0]-CX,e[1]-CY; b=ex*d[...,0]+ey*d[...,1]; q=b*b-a*(ex*ex+ey*ey-3.66**2); s=(-b-np.sqrt(np.maximum(q,0)))/np.maximum(a,1e-9); return (q>0)&(s>0)&(s<1.02)&(e[2]+d[...,2]*s<HH-.02)
def dist(p,u,l):
    t=tm(u); e=C_.eye; p,_,_=mend(p,e); q=C_.hull(p,(-.1,18.1,.45,19.5,0,3.62)); x,y,z=q[...,0],q[...,1],q[...,2]; r=np.hypot(x-CX,y-CY); a=np.arctan2(y-CY,x-CX); tc=(t-TC)/TD
    fl=rim(a,t)+float(OUT_(t))-r; va=float(TIP(t))-vault(y-.3,z); wa=YP(t)-y; ring=np.full(r.shape,np.clip(tc,-1,1)*9. if not 0<tc<1 else (2*tc-1)*SOFT_EDGE)
    win=(z>.13)&((y<1.3)&(z<=2.62)|(y<.72)); top=(z>2.62)&~win; xw=np.where(x>8.05,ring,x-float(XW(t)) if t<.92 else 9.); end=(x>16.6)&(z>.13); air=(z>1.3)&(y<10.9)
    d=np.where(top,va,np.where(win,xw,np.where(end,wa,np.where(air,ring if l=='A' else va,fl)))); inn=(np.hypot(p[...,0]-CX,p[...,1]-CY)<3.70)&(p[...,2]<2.60)|behind(p,e); return np.where(inn,ring,d)
# ================= 준비
def shifted(name,new):
    """다음 방 자리의 무늬가 나오게 물체 좌표를 OFF 만큼 민 재질"""
    m=M[name].copy(); m.name=new; T=m.node_tree; N=NT(T)
    for n in [n for n in T.nodes if n.type=='TEX_COORD']:
        L=[k.to_socket for k in n.outputs['Object'].links]; a=N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=n.outputs['Object'],i1=(*OFF,0)).outputs[0]; [T.links.new(a,k) for k in L]
    return m
def uvs(g,U): d=g.o.data.uv_layers[0].data; a=get(d,'uv',len(d),2,'f4'); i=np.rint(a[:,1]*(g.k-1)).astype(int); d.foreach_set('uv',np.stack([U[i],a[:,0]],-1).astype('f4').ravel())
def one(g): g.c=2; return g
def flat(g): g.o.data.polygons.foreach_set('use_smooth',np.zeros(len(g.o.data.polygons),bool)); return g      # 원래 리본의 황동과 같은 결로 비치게 한다
def near(C,x,y,r,z0=-1,z1=1.9,kinds=('EMPTY','MESH'),ex=()):
    """그 자리에 놓인 물건들(다음 방의 층 좌표)"""
    o_=[]
    for o in bpy.data.objects:
        if o.type in kinds and o not in C.clones and not o.name.startswith(('RB_','D_','cm','kh2','kh_ribw','i_kh_ribw','kh_home','kh_hled','kh_deck','kh_dled','kh_rug2','kh_inl','kh_inb','mo_',*ex)) and o.name not in I.ANIM:
            b=C.bounds(o); c=(b.min(0)+b.max(0))/2
            if math.hypot(c[0]-x,c[1]-y)<r and z0<c[2]<z1 and np.ptp(b[:,0])<5: o_.append(o)
    return o_
def stay(C,O):
    """다음 방에서 움직이는 물건의 정지한 짝: 앞 방에서 문 너머로 보이던 것이 그대로 남는다"""
    L=C._lit()
    for o in O:
        if o: e=C.copy(o,'mo_st_'); e.matrix_world=o.matrix_world.copy(); C.A[e]=1; C._link(o,e,L)
G={}
def setup(C):
    global C_; C_=C; G.clear(); D=bpy.data.objects
    # ---- 리본
    G['life']=C.find('kh_life_g','kh_life_m',room=0); C.only(G['life'],'A'); assert len(G['life'])==2
    m=shifted('kh_pink','mo_band'); N,p=nt(m); q=N.n('ShaderNodeAttribute',{'attribute_type':'GEOMETRY','attribute_name':'q'}).outputs['Fac']; br=M['kh_brass'].node_tree.nodes['Principled BSDF']; m2=N.n('ShaderNodeBsdfPrincipled'); [setattr(m2.inputs[k],'default_value',br.inputs[k].default_value) for k in('Base Color','Metallic','Roughness')]; p.inputs['Emission Color'].default_value=hexc('#ffb39a'); p.inputs['Emission Strength'].default_value=.20      # q 0=원래 황동, 1=분홍 회벽. 리본은 빛을 머금은 띠라 회벽이 되어도 옅게 밝다
    o,src=surf_in(m.node_tree); m.node_tree.links.new(N.n('ShaderNodeMixShader',i0=q,i1=m2.outputs[0],i2=src).outputs[0],o)
    G['out']=flat(C.grid('mo_band',NB,18,m,layer='A')); mg=M['kh_rib1'].copy(); mg.name='mo_bandg'; N,p=nt(mg); m3=N.n('ShaderNodeBsdfPrincipled'); m3.inputs['Base Color'].default_value=hexc('#edccbf'); m3.inputs['Roughness'].default_value=.8; m3.inputs['Emission Color'].default_value=hexc('#ffb39a'); m3.inputs['Emission Strength'].default_value=.20; o,src=surf_in(mg.node_tree); mg.node_tree.links.new(N.n('ShaderNodeMixShader',i0=N.n('ShaderNodeAttribute',{'attribute_type':'GEOMETRY','attribute_name':'q'}).outputs['Fac'],i1=src,i2=m3.outputs[0]).outputs[0],o)      # 통로로 뻗은 꼬리의 안쪽 빛은 감겨 들어오며 회벽 색으로 가라앉는다
    G['in']=C.grid('mo_bandg',NB,7,mg,layer='A',light='glow'); uvs(G['in'],UA_)
    # ---- 매단 줄은 천장으로, 받침대는 바닥으로, 유리 구슬은 천창 위로
    rr=lambda c:np.hypot(c[:,0]-CX,c[:,1]-CY); sup=C.split('kh1s','mo_sup',where=lambda c:(rr(c)>2.6)&(rr(c)<3.69)&(c[:,2]<2.9)&(c[:,2]>.0),mat='kh_brass',whole=True); C.only([sup],'A'); C.act([sup],pos=[(.02,0),(.34,-2.9,DROP)])
    cane=C.split(sup,'mo_cane',where=(6.0,7.2,4.0,5.6,None,1.),whole=True); print('지팡이',cane and len(cane.data.polygons)); C.only([cane],'A')
    rod=C.pieces('kh1s','mo_hang',where=lambda c:(c[:,2]>1.8)&(c[:,1]<14.),mat='kh_chr',whole=True); hang=[o for o in rod if np.ptp(C.bounds(o)[:,0])>.0045]; bw=[o for o in rod if o not in hang]
    C.only(rod,'A'); C.act(hang,pos=[(0,0),(.26,1.6,DROP)]); bead=[C.split('kh1s','mo_bead',where=lambda c:(rr(c)<2.1)&(c[:,2]>.5),mat='kh_bead',whole=True),C.split('kh1g','mo_beadg',where=lambda c:(rr(c)<2.1)&(c[:,2]>.5),mat='kh_core',whole=True)]
    st=C.split('kh1s','mo_bstr',where=lambda c:(rr(c)<2.1)&(c[:,2]>.5),mat='kh_chr'); C.only(bead,'A'); C.act([q for q in(*bead,st,*bw) if q],pos=[(.03,0),(.62,2.95,bez(.5,.75))]); print('줄',len(hang),len(bw),'구슬',[q and len(q.data.polygons) for q in bead])
    # ---- 천장의 얇은 살은 지붕이 오기 전에 천장 속으로 걷힌다
    fin=C.find('kh_fin',room=0); C.only(fin,'A'); when=lambda y:float(np.interp(1.75+1.45*pi/2+y-2.17,[float(TIP(q)) for q in np.linspace(.7,1.86,200)],np.linspace(.7,1.86,200))); C.act(fin,pos=[(0,0),(.26,.13,SOFT)],each=True,lag=lambda c:when(max(c[1],2.2))-.34)
    # ---- 앞 방 소파: 마루 끝에 밀려 나간다
    so=C.find('kh_sof','kh_pouf',room=0)+[C.split('kh1s','mo_tab',where=(2.7,3.4,6.25,6.95,None,1.),whole=True)]+[o for o in near(C,3.05,6.6,.5) if o.type=='EMPTY']; C.only(so,'A'); push=lambda t:(-max(float(rim(np.array(pi),t))+float(OUT_(t))*.5-4.9+.35*math.exp(-((t-1.2)/.14)**2)*0,0.)*1.12,0,0); C.act(so,pos=push); print('소파',len(so))
    # ---- 바닥의 상감 띠: 다음 방의 자리로 흘러간다
    G['inl']=C.find('kh_inl','kh_inb',room=0); C.only(G['inl'],'A'); f=lambda P:np.array([tuple(q)[:2] for q in KH.smoothp([(*q,0) for q in P],90)]); o_=np.array(OFF); v=np.linspace(0,1,91)
    G['bands']=[(C.grid(f'mo_{m}',91,2,M[m],layer='A'),[C.grid(f'mo_{m}e{k}',91,2,M['kh_brass'],layer='A') for k in(0,1)],f(a),f(b)-o_,wa[0]+(wa[1]-wa[0])*v,wb[0]+(wb[1]-wb[0])*v) for m,a,wa,b,wb in(('kh_in1',[(0,12.6),(3.5,12.2),(6.2,10.9),(9.6,11.0),(13.0,12.4),(18,13.0)],(.55,1.5),[(18,13.0),(21.5,12.4),(25,11.75),(30,11.75),(33,12.4),(36,13)],(1.5,1.5)),('kh_in2',[(0,14.0),(4,13.6),(7.0,12.3),(10.2,12.3),(13.6,13.6),(18,14.1)],(.3,.5),[(18,14.1),(22,13.8),(27,13.3),(31,13.4),(36,14.1)],(.5,.5)))]
    G['rings']=[o for o in G['inl'] if np.ptp(C.bounds(o)[:,0])<10]                             # 좌대 둘레의 고리는 그대로 두고 마루가 덮는다
    # ---- 마루의 끝
    G['led']=one(C.tubes('mo_dled',1,200,M['kh_ledp'],seg=8,light='glow')); G['lip']=C.grid('mo_dlip',200,4,shifted('kh_deck','mo_deck'))
    # ---- 문짝: 벽과 같은 두께로 벽 속으로 들어간다
    G['leaf']=[([flat(C.grid(f'mo_lo{k}{b}',60,18,m,layer='B')) for b in(0,1)],[C.grid(f'mo_li{k}{b}',60,7,pk,layer='B') for b in(0,1)],C.grid(f'mo_le{k}',2,2,ok_,layer='B'),one(C.tubes(f'mo_ll{k}',1,60,M['kh_ledp'],seg=8,layer='B',light='glow'))) for pk,ok_ in((shifted('kh_pink','mo_pink'),shifted('kh_oak','mo_oak')),) for k in(0,1)]
    # ---- 늑골: 발치에서 자란다
    src=next(o for o in D if o.name.startswith('p_kh_ribw')); me=src.data.copy(); n=len(me.vertices); v=get(me.vertices,'co',n,3,'f4'); uv=me.uv_layers.new(name='UVMap'); s=vault(v[:,1],v[:,2]+.02); li=get(me.loops,'vertex_index',len(me.loops),1,'i4'); uv.data.foreach_set('uv',np.stack([s[li],0*s[li]],-1).astype('f4').ravel()); G['ribe']=C.find('i_kh_ribw'); ribs=[]
    for e in G['ribe']: o=src.copy(); o.data=me; o.name='mo_rib'; bpy.context.scene.collection.objects.link(o); o.matrix_world=e.matrix_world.copy(); o.hide_render=False; ribs.append(o)
    bpy.context.view_layer.update(); C.own(ribs[:1]); [setattr(o,'data',ribs[0].data) for o in ribs]; C.cut(ribs[:1],'rib','u'); [setattr(o,'data',ribs[0].data) for o in ribs]; [C.clones.add(o) for o in ribs]; C.only(ribs,'B'); stay(C,G['ribe']); C.only(G['ribe'],'B'); print('늑골',len(ribs))
    b=MB(); b.b(-.045,.045,.36,.62,0,2.98,M['kh_oak']); G['post']=C.put(b,'mo_post')
    G['edge']=C.split('kh2','mo_edge',where=lambda c:(c[:,1]>10.69)&(c[:,1]<10.79)&(c[:,2]>3.0),whole=False); C.dup([G['edge']])
    # ---- 끝벽의 화면과 긴 의자
    pan=[D['led_kihasa_day'],C.split('kh2','mo_frame',where=(35.88,35.92,1.2,10.4,.6,3.05)),C.split('kh2','mo_bench',where=(35.45,35.89,.95,10.65,.05,.56))]; C.act(pan,show=(.78,None),pos=lambda t:(float(PIN(t)),float(PAN(t)),0)); C.dup(pan)
    lo=near(C,33.6,8.0,1.75); rk=[o for o in lo if 'Rocking' in o.name]; a=2.5; C.act(rk,rot=lambda t:7.*math.exp(-max(t-1.55,0)/.32)*math.sin((t-1.55)*2*pi/.62)*s1(1.35,1.6,t)*(1-s1(2.35,2.56,t)),axis=(math.cos(a),math.sin(a),0),pivot=(33.0,9.0,.02)); C.act(lo,show=(.90,None),pos=[(.98,(-.6,-4.8,0)),(1.80,(0,0,0),bez(.30,.34))]); C.dup(lo); print('거실',[o.name for o in lo])
    pl=near(C,35.2,10.9,.6); C.act(pl,show=(.78,None),pos=[(.82,(-.9,-5.0,0)),(1.46,(-.9,.0,0),bez(.40,.40)),(1.80,(0,0,0),SOFT)]); C.dup(pl); print('화분',[o.name for o in pl])
    # ---- 식탁: 집을 끼고 돌아 나온다
    bx,by=22.75,8.0; tb=[C.split('kh2s','mo_table',where=lambda c:(np.hypot(c[:,0]-bx,c[:,1]-by)<.72)&(c[:,2]<1.2)&(c[:,2]>.05))]+[o for o in near(C,bx,by,.62,.5,1.3)]; ch=[o for o in near(C,bx,by,1.1,-1,.4) if 'chair' in o.name]; print('식탁',[o.name for o in tb],'의자',len(ch))
    def round_(t,lag=0.):
        q=float(bez(.34,.34)(np.clip((t-.98-lag)/.92,0,1))); c=np.array((CX+OFF[0],CY+OFF[1])); v0=np.array((bx,by))-c; a1=math.atan2(v0[1],v0[0]); a=a1+(1-q)*rad(112); r=np.hypot(*v0)-.30*math.sin(pi*q)*0-.25*(1-q); w=c+r*np.array((math.cos(a),math.sin(a))); return (*(w-np.array((bx,by))),0.)
    C.act(tb,show=(.95,None),pos=round_); [C.act([o],show=(.95,None),pos=lambda t,k=k:round_(t,.05+.05*k)) for k,o in enumerate(sorted(ch,key=lambda o:-C.center(o)[1]))]; C.dup(tb+ch)
    # ---- 부엌: 창가를 따라 나온다
    kx,ky=21.7,2.2; kt=[C.split('kh2s','mo_isls',where=lambda c:(np.hypot(c[:,0]-kx,c[:,1]-ky)<2.05)&(c[:,2]<1.3)&(c[:,2]>.05)&(c[:,1]>2.3)),C.split('kh2','mo_counter',where=(18.9,24.3,.70,1.36,.05,1.0))]+C.find('kh_isl','kh_tap',room=1)+[D['kh_arm0']]+near(C,kx,2.6,2.6,-1,1.6,ex=('kh_isl','kh_tap','kh_arm0','kh_pot','i_part')); tp=[o for o in near(C,kx,2.6,2.6,.8,1.6) if o.name.startswith('i_part')]; kt=list(dict.fromkeys(o for o in kt+tp if o)); C.act(kt,show=(.97,None),pos=[(1.02,(6.6,0,0)),(1.98,(0,0,0),bez(.36,.30))]); C.dup(kt); print('부엌',len(kt),[o.name for o in kt][:30])
    # ---- 초록 소파
    gs=near(C,27.5,9.6,2.2,ex=('i_part','kh_sprd','kh_sling','kh_rail','i_wheel')); gs=[o for o in gs if C.center(o)[1]>9.0]; c0=(CX+OFF[0],CY+OFF[1],0); far_=lambda t:.42*math.sin(pi*float(np.clip((t-1.22)/.98,0,1))**1.0); C.act(gs,show=(1.0,None),rot=[(1.20,-86),(2.16,0,bez(.34,.32))],pivot=c0); sf=lambda t:far_(t); C.act(gs,pos=lambda t:(0,sf(t),0)); C.dup(gs); print('소파',[o.name for o in gs])
    # ---- 등: 천장에서 내려온다
    lam=lambda x,y,nm:[C.split('kh2s',nm,where=lambda c:(np.hypot(c[:,0]-x,c[:,1]-y)<.35)&(c[:,2]>1.9)),C.split('kh2g',nm+'g',where=lambda c:(np.hypot(c[:,0]-x,c[:,1]-y)<.2)&(c[:,2]>1.9)&(c[:,2]<2.2)),*near(C,x,y,.06,1.9,2.1,kinds=('LIGHT',))]
    L=[(1.58,lam(bx,by,'mo_lam'))]+[(1.62+.07*i,lam(kx+1.5*math.cos(rad(a)),ky+1.5*math.sin(rad(a)),f'mo_lamk{i}')) for i,a in enumerate((130,90,50))]
    for t0,o in L: C.act(o,pos=[(t0,1.62),(t0+.62,0,bez(.30,.34))])
    G['pl']=[(q.data,q.data.energy,t0) for t0,o in L for q in o if q and q.type=='LIGHT']; print('등 빛',len(G['pl']),len({q[0] for q in G['pl']}))      # 천장을 막 지나는 순간 빛이 한꺼번에 켜지지 않게, 내려오면서 밝아진다
    # ---- 천장 레일의 이동 리프트: 침대 위에서 레일을 따라 문 앞으로
    am=rad(-20); cx,cy=KH.C2; b0=(cx+1.05*math.cos(am),cy+1.05*math.sin(am)); o=lambda u,w:(b0[0]+u*math.cos(am)-w*math.sin(am),b0[1]+u*math.sin(am)+w*math.cos(am)); P=np.array([tuple(q) for q in KH.smoothp([(*o(1.5,0),2.86),(*o(.2,.2),2.86),(26.9,6.9,2.86),(25.2,7.2,2.86),(23.7,6.2,2.86),(22.9,4.6,2.86)],90)]); G['rail']=P; p=P[69]
    at=lambda lo,hi,nm:C.split('kh2s',nm,where=lambda c:(np.hypot(c[:,0]-p[0],c[:,1]-p[1])<.24)&(c[:,2]>lo)&(c[:,2]<hi),mat=('kh_wht','kh_visor','kh_rub')); strap=at(1.9,2.6599,'mo_strap'); lift=[at(1.9,2.83,'mo_lift')]; sl=[D['kh_sprd'],D['kh_sling']]; LK=Keys((1.42,90),(2.22,69,bez(.34,.32))); UPL=Keys((1.72,.50),(2.40,0,bez(.36,.34))); fp=lambda t:np.array([np.interp(float(LK(t)),np.arange(91),P[:,k]) for k in(0,1,2)])
    C.act([strap],size=lambda t:(1,1,(.61-float(UPL(t)))/.61),pivot=(p[0],p[1],2.66)); C.act(sl,pos=lambda t:(0,0,float(UPL(t)))); sw=spring(lambda t:np.array([float(LK(q)) for q in np.atleast_1d(t)])*.075,S0,8.,.28); d_=P[70]-P[66]; d_=d_/np.linalg.norm(d_); C.act(sl+[strap],rot=lambda t:float(np.clip((float(sw(t))-float(LK(t))*.075)*30,-10,10))*(1-s1(2.38,2.58,t)),axis=(-d_[1],d_[0],0),pivot=(p[0],p[1],2.66)); C.act(lift+sl+[strap],pos=lambda t:tuple(fp(t)-p)); C.act(lift+sl+[strap],pos=[(1.24,1.62),(1.72,0,bez(.30,.34))]);      # 천장이 바뀐 뒤에 내려온다
    print('리프트',lift[0] and len(lift[0].data.polygons),strap and len(strap.data.polygons))
    # ---- 로봇: 문이 열리면 안에서 나와 고개를 든다
    rb=[o for o in D if o.name.startswith('kh_robot_')]; h=KH.HOME[2]; fw=np.array((-math.sin(h),math.cos(h))); RK=Keys((1.38,1.55),(2.24,0,bez(.30,.32))); hd_=[o for o in rb if o.name.startswith('kh_robot_head')]; C.act(hd_,rot=[(1.95,-15),(2.45,0,SOFT)],axis=(math.cos(h),math.sin(h),0),pivot=(KH.HOME[0],KH.HOME[1],1.15)); C.act(rb,pos=lambda t:(*(-fw*float(RK(t))),0)); print('로봇',len(rb),len(hd_))
def leaf(g,a,b,lead):
    """문짝 하나: 방위 a..b 의 띠 두 바퀴. lead 쪽 끝에 참나무 문설주"""
    o,i,e,ll=g; q=np.radians(np.linspace(a,b,60)); T=np.stack([-np.sin(q),np.cos(q),0*q],-1); N=np.stack([-np.cos(q),-np.sin(q),0*q],-1)
    for k in(0,1): x,c,n=section(np.stack([CX+RB0*np.cos(q),CY+RB0*np.sin(q),np.full(60,.625+1.25*k)],-1),N,np.full(60,1.25),KB,1.,T); o[k].set(x,q=c); i[k].set(n)
    w=rad(b if lead>0 else a)+lead*.0005; f=lambda r,z:(CX+r*math.cos(w),CY+r*math.sin(w),z); ro,ri=RB0+KB/2+.004,RB0-KB/2; e.set(np.array([[f(ro,0),f(ri,0)],[f(ro,HH),f(ri,HH)]])); ll.set(np.stack([CX+RW*np.cos(q),CY+RW*np.sin(q),np.full(60,HH+.008)],-1)[None],.011)
E0,E1=63.,208.                                                                                     # 문짝이 숨는 자리: 눈에서 보이는 벽의 옆선 바로 뒤
OPEN=Keys((1.01,0),(1.86,1,bez(.44,.34)))
def pose(C,u):
    t=C.t
    C.show(G['life'],False); a,q,g=band(min(t,1.)); G['out'].set(a,q=q); G['in'].set(g,q=np.broadcast_to((S(.85,.89,SS)*S(.0,.22,E_(min(t,1.))))[:,None],(NB,7)))      # 앞 방 겹에서는 닫힌 채 끝까지 둔다(치우면 앞 방 천장의 밝기가 튄다)
    C.show([o for o in G['inl'] if o not in G['rings']],False)
    for g,e,a,b,wa,wb in G['bands']:
        k=HEAVE(np.clip((t-.42-.30*np.linspace(1,0,91))/.72,0,1)); P=a+(b-a)*k[:,None]; w=(wa+(wb-wa)*k)/2; d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.stack([-d[:,1],d[:,0]],-1); f=lambda h,z:np.c_[P+n*np.asarray(h)[:,None],np.full(91,z)]; g.set(np.stack([f(-w,.0211),f(w,.0211)],1)); [r.set(np.stack([f(s*w-.012,.0217),f(s*w+.012,.0217)],1)) for r,s in zip(e,(-1,1))]
    # 마루 끝
    if .78<t<S0-.06:
        q=np.linspace(0,2*pi,200); R=rim(q,t); c=lambda r,z:np.stack([CX+r*np.cos(q),CY+r*np.sin(q),np.broadcast_to(z,r.shape)],-1); G['led'].set(c(R,.024+.012*(1-float(GD(t))))[None],.012+.002*math.sin(pi*float(GD(t))));  gap=_ell(q)-R; z=deckz(gap+.10); G['lip'].set(np.stack([c(R-.015,.02),c(R-.03,z+.001),c(R-.03,z+.001),c(R-.10,deckz(gap+.13)+.001)],1) if t<1.5 else None)
    for q,e,t0 in G['pl']: q.energy=e*(.02+.98*float(S(t0+.03,t0+.60,t)))
    # 문
    o=float(OPEN(t)); t>TC-.03 and(leaf(G['leaf'][0],E0,MID-(MID-E0-.6)*o,1),leaf(G['leaf'][1],MID+(E1-MID-.6)*o,E1,-1)) if o<.9999 else [q.set(None) for g in G['leaf'] for q in(*g[0],*g[1],g[2],g[3])]
    C.move([G['post']],TR((float(XW(t)),0 if .60<t<.92 else -60,0)))
    # 늑골과 앞선 테두리
    C.show(G['ribe'],False); v=float(TIP(t)); C.turn(rib=v if v<12.9 else 1e4); y=v-(1.75+1.45*pi/2)+2.17; a=(v-1.75)/1.45; y=2.17-1.33/math.tan(min(max(a,.3),pi/2)) if v<4.03 else y; C.show([G['edge']],y>.25); C.move([G['edge']],TR((0,min(y,10.70)-10.70,0)))
