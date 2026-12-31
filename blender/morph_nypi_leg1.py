"""활동(NYPI_1) → 보호(NYPI_2): 아이들이 놀던 아지트가 세 우산으로 펴지고, 줄 서 있던 도미노가 둥글게 이어져 푹신한 자리가 된다
둥근 문의 고리 무늬가 창으로 모이고 색 갈비 열 개가 파랑, 빨강, 노랑 세 고리로 모인다 → 고리가 앞으로 넘어오며 떠올라 천을 오므리고 우산이 된다. 문은 뒤로 누워 둥근 깔개로 넓어진다
→ 도미노 줄이 안쪽으로 미끄러져 원을 닫고, 블록 하나하나가 부풀어 골이 진 크림색 소파로 이어진다. 우산 위로 구름 천장이 번지고 빗방울이 내려와 우산 위에서 멎는다
  python morph2.py morph_nypi_leg1 strip"""
from morph2 import *
import inst_nypi as Z
K='NYPI'; I0=1; DT=.075; SEC=2.7-DT; OFF=(17.0,0.); SOFT_EDGE=.07; pi=math.pi; O3=np.array([*OFF,0.]); rad=math.radians
v3=lambda v:np.array(tuple(v),'f8'); DF,DX,DH_=v3(Z.DF),v3(Z.DX),v3(Z.DH_); DN=-DH_; ZV=np.array([0,0,1.]); ang=lambda v:math.atan2(v[1],v[0]); Rz=lambda a:Matrix.Rotation(a,4,'Z')
D4=Matrix(((DX[0],DH_[0],0,DF[0]),(DX[1],DH_[1],0,DF[1]),(0,0,1,0),(0,0,0,1))); Di=D4.inverted(); loc=lambda c:np.stack([(c-DF)@DX,(c-DF)@DH_,c[...,2]],-1)
# ================= 때. 정지 화면에서 문은 이미 닫혀 있으니 시간표의 첫 DT 초는 건너뛰고 바로 움직인다
FF=Keys((.10,4.175),(.48,.13,bez(.40,.40))); GA=Keys((.10,0),(.50,1,bez(.42,.42)))
GRP=[(0,1,2,3),(4,5,6),(7,8,9)]; YG=[1.036,2.475,3.708]; T_H=[.50,.505,.585]; D_H=.80; T_S=1.42                       # 파랑·빨강·노랑: 고리로 모이는 자리, 떠나는 때, 우산이 되는 데 걸리는 초
T_D=.47; FA=Keys((T_D,0),(.86,1,DROP),(.93,.972,SOFT),(1.0,1,SOFT)); T_R=.84; RG=Keys((.80,0),(1.46,1,bez(.36,.40)))
SC=np.array([28.4,6.1,0]); CM=Keys((.52,0),(1.42,1,bez(.42,.40))); SW=lambda i:.98+.022*(23-i); T_E=1.98
RF=Keys((.62,-.2),(1.52,13.5,bez(.45,.75))); RW=Keys((.80,-.2),(1.72,13.5,bez(.45,.75))); RC=lambda t:9.2*np.maximum(np.asarray(t)-.70,0)**1.6-.1; C0=np.array([23.97,8.76,0])
# ================= 도미노 자리와 소파
_at,_L=Z.way(); E_=v3(Z.DF+Z.DX*Z.PUSH); _s0=1.02+Z.GAP; DC=v3(Z.DF+Z.DX*Z.PUSH+Z.DN*_s0+Z.DX*1.6); DC[2]=0
A2,A1=(312,476),(150,284); _a=np.r_[np.linspace(A1[1],A1[0],13),np.linspace(A2[1],A2[0],13)]                   # i=0 → 23: 뒤쪽 끝에서 앞으로, 다시 앞에서 뒤로
SEG=[(A1[1]-(A1[1]-A1[0])*(i+1)/12,A1[1]-(A1[1]-A1[0])*i/12) if i<12 else (A2[1]-(A2[1]-A2[0])*(i-11)/12-360,A2[1]-(A2[1]-A2[0])*(i-12)/12-360) for i in range(24)]
PR=np.array([(1.56,.10),(1.53,.16),(1.53,.35),(1.54,.39),(1.56,.42),(1.60,.437),(1.66,.455),(1.98,.455),(2.07,.50),(2.11,.68),(2.16,.80),(2.27,.85),(2.36,.82),(2.38,.80),(2.42,.70),(2.42,.14),(2.38,.10)])
BX=np.array([(0,0),(0,.1),(0,.6),(0,.96),(.0,1),(.05,1),(.12,1),(.35,1),(.5,1),(.65,1),(.80,1),(.95,1),(1,1),(1,.96),(1,.6),(1,.1),(1,0)])
NT_=27
def sofa(i,s):
    """소파 한 토막: s 0..1(문 쪽이 1) → 반지름, 각(도), 높이"""
    lo,hi=SEG[i]; a=np.radians(hi+(lo-hi)*s); a0,a1=(rad(150),rad(284)) if i<12 else (rad(312-360),rad(476-360)); pt=(a1-a0)/round((a1-a0)*2/.21); u=np.abs(np.sin((a-a0)/pt*pi))**.5; n=int((a1-a0)*2/.016); j=(a-a0)/(a1-a0)*n; e=np.minimum(1,np.minimum(j,n-j)/14).clip(0)**.5
    q,z=PR[:,:1],PR[:,1:]; kk=(z>.12); q2=q-(.040*(u-1))*np.where(q<2.2,-1,1)*kk; z2=z+.030*(u-1)*(z>.4); return (q2-1.95)*(.92+.08*e)+1.95,np.broadcast_to(a,q2.shape),(z2-.1)*(.95+.05*e)+.1+.02
G={}
def setup(C):
    global C_; C_=C; G.clear(); acts=C._acts; C._acts=lambda:(setattr(C,'t',C.t+DT),acts())
    # ---- 아지트를 가른다
    G['rib_']={i:[] for i in range(10)}; G['long']=[]; G['in']=[]; G['ring']=[]; G['back']=[bpy.data.objects['nypi_back']]
    for o in bpy.data.objects:
        if o.name.startswith('nypi_ribl'): G['rib_'][int(o.name[9:])].append(o)
    for nm in('nypi_den','nypi_dens','nypi_denv'):
        o=bpy.data.objects[nm]; g=islands(o.data); n=g.max()+1
        def by(c,g=g,n=n):
            q=loc(c); lo=np.full(n,9e9); hi=-lo; rr=np.zeros(n); np.minimum.at(lo,g,q[:,1]); np.maximum.at(hi,g,q[:,1]); np.maximum.at(rr,g,np.hypot(q[:,0],q[:,2]-Z.DZ)); m=(lo+hi)/2; i=np.clip(np.round((m-.42)/(3.7/9)),0,9).astype(int); return np.where(hi-lo>2.5,20,np.where(rr<1.55,21,np.where(hi<.2,22,np.where((np.abs(m-.42-i*3.7/9)<.09)&(rr>1.7)&(hi-lo<.2),i,21))))[g]
        for q in C.pieces(o,by=by): j=int(q.name.split('_')[-1].split('.')[0]); (G['rib_'][j] if j<10 else G['long'] if j==20 else G['ring'] if j==22 else G['in']).append(q)
    used={q for v in G['rib_'].values() for q in v}|{*G['long'],*G['in'],*G['ring'],*G['back']}; G['stuff']=[o for o in bpy.data.objects if o.type in('MESH','EMPTY') and o not in C.clones and o not in used and not o.parent and not o.name.startswith(('nypi_door','nypi_way','nypi_track','nypi_dom','nypi_fix','i_nypi_fix')) and (lambda b:.2<b[1]<4.2 and abs(b[0])<1.6 and .02<b[2]<2.4)(loc(C.center(o)))]; print('속 물건',[o.name for o in G['stuff']])
    G['door']=C.find('nypi_door',room=0); G['dg']={}; o=bpy.data.objects['nypi_doorb']; g=islands(o.data); n=g.max()+1
    def byd(c,g=g,n=n): q=c-DF; r=np.hypot(np.hypot(q[:,0],q[:,1]),c[:,2]-1.52); m=np.bincount(g,r)/np.bincount(g); return np.digitize(m,[.42,.53,.63,.73,.82])[g]
    G['door'].remove(o)
    for q in C.pieces(o,by=byd): G['dg'].setdefault(int(q.name.split('_')[-1].split('.')[0]),[]).append(q)
    G['door']+=G['dg'].pop(5,[]); G['dg'][0]=G['dg'].get(0,[])+[q for q in G['door'] if q.name.startswith('nypi_doorg')]; G['door']=[q for q in G['door'] if not q.name.startswith('nypi_doorg')]; bx=lambda o:loc(C.center(o)); print('문',[q.name for q in G['door']],{k:len(v) for k,v in G['dg'].items()},'갈비',{k:len(v) for k,v in G['rib_'].items()})
    G['dl']=[o for o in bpy.data.objects if o.type=='LIGHT' and 0<bx(o)[1]<4.3 and abs(bx(o)[0])<1.6 and bx(o)[2]<2.8]; print('아지트 조명',[(o.name,round(o.data.energy)) for o in G['dl']])
    G['den']=[*used,*G['stuff'],*G['door'],*(q for v in G['dg'].values() for q in v)]; C.only(G['den'],'A')
    # ---- 고리 → 우산
    G['um']=[]
    for i,(nm,a,mt) in enumerate((('nypi_umb0',.95,'nypi_silkb'),('nypi_umb1',.95,'nypi_silkr'),('nypi_umb2',1.,'nypi_silky'))):
        o=bpy.data.objects[nm]; X=np.array(C.inv@o.matrix_world); V=np.array(Z.umbv(a if i<2 else Z.opened(I.T0)[0]))[:8*17*11].reshape(8,17,11,3)[:,:,:10].transpose(1,0,2,3).reshape(17,80,3)@X[:3,:3].T+X[:3,3]-O3; of=X[:3,3]-O3; of[2]=V[-1,:,2].mean(); q=V-of; L=np.stack([q@DX,q@DN,q[...,2]],-1); al=np.arctan2(L[-1,:,1],L[-1,:,0]); kr=np.r_[np.full(11,1.905),np.linspace(1.905,1.74,7)[1:]][:,None]; kc=np.r_[np.linspace((.21,.16,.16)[i],-(.21,.16,.16)[i],11),np.full(6,-(.21,.16,.16)[i])][:,None]; ho=np.stack([kr*np.cos(al),kr*np.sin(al),np.broadcast_to(kc,(17,80))],-1); G['um'].append((C.grid(f'mo_umb{i}',17,80,M[mt],wrap=True),ho,L,DF+DH_*YG[i]+ZV*Z.DZ,of))
        P=bpy.data.objects[nm+'p']; C.act([P],size=[(0,(1,1,.01)),(T_S-.10,(1,1,.01)),(T_S+.28,(1,1,1),bez(.3,.35))],pivot=tuple(X[:3,3]+[0,0,.08]),show=(T_S-.04,None)); C.only([o,P],'B'); G.setdefault('real',[]).append(o)
    # ---- 문 → 깔개
    o=C.find('nypi_rug3',room=1)[0]; X=np.array(C.inv@o.matrix_world); co=get(o.data.vertices,'co',len(o.data.vertices),3,'f4')@X[:3,:3].T+X[:3,3]-O3; G['rc']=rc=np.array([*((co.min(0)+co.max(0))/2)[:2],0]); q=co-rc; a=np.arctan2(q@DH_,q@DX); r=np.hypot(q[:,0],q[:,1]); ph=np.linspace(-pi,pi,120,endpoint=False); rr=np.array([r[np.abs((a-p+pi)%(2*pi)-pi)<.06].max() for p in ph]); G['rug']=np.stack([rr*np.cos(ph),rr*np.sin(ph)],-1); G['rtop']=co[:,2].max(); R=Z.DR+.22; d=np.stack([R*np.cos(ph),R*np.sin(ph)],-1); cut=.02-Z.DZ; f=np.where(d[:,1]<cut,cut/np.minimum(d[:,1],-1e-6),1.); G['disc']=d*f[:,None]; print('깔개',rc.round(2),rr.min().round(2),rr.max().round(2),'윗면',G['rtop'].round(3))
    m=M['nypi_ash'].copy(); m.name='mo_ashrug'; N,p=nt(m); b=p.inputs['Base Color'].links[0].from_socket; N.t.links.new(N.mix(C.knob(N,'rugc'),b,tuple(q_*.92 for q_ in hexc('#e6dccb')[:3])+(1,)),p.inputs['Base Color']); G['dk']=C.grid('mo_disc',10,120,m,wrap=True); G['r3']=[o]; C.only([o],'B')
    # ---- 도미노 → 소파
    D=sorted([o for o in bpy.data.objects if o.name.startswith('nypi_dom')],key=lambda o:int(o.name[8:])); G['D']=D; G['DB']=[]; C.only(D,'A'); cr=hexc('#e6dccb')
    for i,o in enumerate(D):
        b=np.array(o.bound_box); X=C.inv@o.matrix_world; p=v3(X.translation); d,w,h=-b[:,0].min(),np.ptp(b[:,1]),b[:,2].max(); hd=math.atan2(X[1][0],X[0][0]); c=p-np.array([math.cos(hd),math.sin(hd),0])*d/2-DC; ps=ang(c); lo,hi=SEG[i]; p1=rad((lo+hi)/2); p1=ps+(p1-ps+pi)%(2*pi)-pi; m=newmat(f'mo_sf{i}',Z.ghex(1-i/23,.8),.28,coat=.35); N,p_=nt(m); k=C.knob(N,f'sf{i}'); v=N.n('ShaderNodeTexCoord').outputs['Object']; t=N.t
        t.links.new(N.mix(k,hexc(Z.ghex(1-i/23,.8)),cr),p_.inputs['Base Color']); t.links.new(N.math('ADD',.28,N.math('MULTIPLY',k,.62)),p_.inputs['Roughness']); t.links.new(N.math('MULTIPLY',N.math('SUBTRACT',1.,k),.35),p_.inputs['Coat Weight']); t.links.new(N.n('ShaderNodeBump',Strength=N.math('MULTIPLY',k,.5),Distance=.006,Height=N.noise(v,95,3)).outputs[0],p_.inputs['Normal'])
        G['DB'].append(dict(d=d,w=w,h=h,c=c,ps=ps,rho=math.hypot(c[0],c[1]),hd=hd,p1=p1,seg=rad((lo+hi)/2),g=C.grid(f'mo_sofa{i}',18,NT_+2,m)))
    print('줄의 각',round(math.degrees(G['DB'][23]['ps'])),round(math.degrees(G['DB'][12]['ps'])),round(math.degrees(G['DB'][11]['ps'])),round(math.degrees(G['DB'][0]['ps'])),'소파',round(math.degrees(G['DB'][23]['p1'])),round(math.degrees(G['DB'][0]['p1'])))
    so=C.find('nypi_sofa',room=1); C.act(so,show=(T_E,None)); C.only(so,'B')
    pil=[o for o in C.find('i_nypi_pil',room=1) if np.hypot(*(C.center(o)-O3-SC)[:2])<2.6]; C.act(pil,pos=[(0,-.42),(T_E+.02,-.42),(T_E+.40,0,LAND)],show=(T_E+.02,None),each=True,lag=lambda c:.02*(math.degrees(ang(c-O3-SC))%360)/45)
    s3=bpy.data.objects['nypi_r3s']; tb=C.split('nypi_r3s','mo_tbl',where=lambda c:np.hypot(c[:,0]-45.4,c[:,1]-6.1)<.8); on=[o for o in bpy.data.objects if o.type=='EMPTY' and o.name.startswith(('i_ceramic_vase','i_decorative')) and np.hypot(*(C.center(o)-O3-SC)[:2])<.7]; C.act([tb],size=[(0,(1,1,.02)),(1.46,(1,1,.02)),(1.86,(1,1,1),LAND)],pivot=(45.4,6.1,.04)); C.act(on,pos=[(0,-.42),(1.46,-.42),(1.86,0,LAND)],show=(1.6,None)); print('소파 위',len(pil),'탁자',tb and tb.name,[o.name for o in on])
    # ---- 다른 깔개, 의자와 가방, 곁탁자, 알 의자, 빗방울
    r4=bpy.data.objects['nypi_rug4']; sd=C.split('nypi_rug4','mo_sand',mat='nypi_sand'); C.act([sd],size=[(0,(.03,.03,1)),(1.02,(.03,.03,1)),(1.52,(1,1,1),bez(.3,.36))],pivot='mid',show=(1.02,None)); C.act([r4],size=[(0,(.03,.03,1)),(1.30,(.03,.03,1)),(1.86,(1,1,1),bez(.3,.36))],pivot='mid',show=(1.30,None))
    C.act(C.find('nypi_kchair',room=1),size=[(0,(1,1,.03)),(1.20,(1,1,.03)),(1.62,(1,1,1),LAND)],show=(1.20,None)); C.act(C.find('nypi_bag',room=1),size=[(0,(1,1,.03)),(1.38,(1,1,.03)),(1.76,(1,1,1),LAND)],show=(1.38,None))
    sdt=[s3]+[o for o in bpy.data.objects if o.name=='i_potted_plant_04.003']; C.act(sdt[:1],show=(1.30,None),size=[(0,(1,1,.03)),(1.30,(1,1,.03)),(1.72,(1,1,1),LAND)],pivot=(39.55,7.35,.04)); C.act(sdt[1:],show=(1.30,None),pos=[(0,-.48),(1.30,-.48),(1.72,0,LAND)],size=[(0,.3),(1.30,.3),(1.75,1,LAND)])
    for (x,y),t0 in zip(((48.9,9.5),(50.2,7.2),(49.6,2.9)),(1.58,1.66,1.74)):
        O=[o for o in bpy.data.objects if o.type in('MESH','EMPTY','LIGHT') and o not in C.clones and not o.parent and o.name.lstrip('i_').startswith(('nypi_egg','nypi_pil','rs')) and np.hypot(*(C.center(o)-[x,y,0])[:2])<.75]; C.act(O,pos=[(0,2.45),(t0,2.45),(t0+.62,0,LAND)])
    dr=C.find('nypi_dr','nypi_ds','nypi_dline','nypi_umb2w',room=1); mv=[o for o in dr if o.name.startswith(('nypi_dr','nypi_ds'))]; C.only(dr,'B'); C.act([o for o in dr if o not in mv],pos=[(0,2.0),(1.66,2.0),(2.36,0,LAND)]); C.act(mv,pos=[(0,2.4),(1.72,2.4),(2.34,0,LAND)],each=True,lag=lambda c:.16*((c[0]*7.31+c[1]*3.17)%1))
    G['sp']=[o for o in bpy.data.objects if o.type=='LIGHT' and np.hypot(*(C.center(o)-O3-C0)[:2])<.12]; G['sun']=[o for o in bpy.data.objects if o.type=='LIGHT' and np.hypot(*(C.center(o)-[48.3,.8,2.62])[:2])<.1]; print('우산 조명',[o.name for o in G['sp']],[o.name for o in G['sun']]); G['e0']={o:o.data.energy for o in G['sun']}
    # ---- 앞 방: 탁구대는 접히고 트랙은 오른쪽으로 빠진다
    C.act(C.find('nypi_tt',room=0),size=[(.10,(1,1,1)),(.62,(1,1,.03),bez(.40,.5))]); G['tr']=C.find('nypi_track',room=0); C.only(G['tr'],'A'); wh=M['nypi_white']; G['tg']=[(C.grid('mo_tr',2,200,M['nypi_track'],layer='A'),-.52,.52,.030),(C.grid('mo_tl',2,200,wh,layer='A'),-.478,-.442,.0312),(C.grid('mo_tl2',2,200,wh,layer='A'),.442,.478,.0312)]
def hoop(i,t):
    """고리에서 우산으로: 앞으로 넘어오며 떠오른다"""
    _,ho,L,o0,o1=G['um'][i]; x=float(np.clip((t-T_H[i])/D_H,0,1)); e=float(bez(.36,.36)(x)); th=pi/2*float(bez(.38,.40)(np.clip(x*1.12,0,1))); w=float(S(.12,.96,x)); q=ho+(L-ho)*w; s=1-.10*math.sin(pi*x); o=o0+(o1-o0)*e+ZV*((.55,.38,.70)[i]*math.sin(pi*min(1,x*1.02))*(1-x*.35)); e2=ZV*math.cos(th)+DN*math.sin(th); e3=DH_*math.cos(th)+ZV*math.sin(th); P=o+q[...,:1]*DX+q[...,1:2]*e2+q[...,2:]*e3; P[...,2]=np.maximum(P[...,2],.024); return P
def pose(C,u):
    t=C.t; F=float(FF(t)); g=float(GA(t)); f=(F-.0)/4.175; lt=1-float(S(.06,.34,t))
    # 고리 무늬가 창으로 모이고 문이 뒤로 눕는다
    fall=D4@TR((0,0,.02))@Matrix.Rotation(-pi/2*float(FA(t)),4,'X')@TR((0,0,-.02))@Di; on=t<T_R; C.move(G['door']+G['ring'],fall); C.show(G['door']+G['ring'],on)
    for j,O in G['dg'].items(): k=1-float(bez(.4,.5)(np.clip((t-.10-.05*(4-j))/.17,0,1))); C.move(O,fall@TR((DF[0],DF[1],1.52))@Matrix.Scale(max(k,1e-3),4)@TR((-DF[0],-DF[1],-1.52))); C.show(O,on and k>.01)
    for i in range(3):
        O_=GRP[i]; n=len(O_)
        for j,r in enumerate(O_): y=.42+r*3.7/9; q=y+(YG[i]+(j-(n-1)/2)*.112-y)*g; C.move(G['rib_'][r],D4@TR((0,q-y,0))@Di); C.show(G['rib_'][r],t<T_H[i])
        gr=G['um'][i][0]; gr.set(hoop(i,t) if T_H[i]<=t<T_S else None); C.show([G['real'][i]],t>=T_S)
    ins=t<.475; C.move(G['long']+G['in'],D4@Matrix.Diagonal((1,f,1,1))@Di); C.move(G['back'],D4@TR((0,F-4.175,0))@Di); C.show(G['long']+G['in']+G['back'],ins); C.show(G['stuff'],ins and f>.12)
    for o in G['stuff']: b=loc(C_.center(o)) if o not in G.setdefault('sb',{}) else G['sb'][o]; G['sb'][o]=b; k=max(f,.05); C.move([o],D4@TR((b[0],.25+(b[1]-.25)*f,.03))@Matrix.Scale(k,4)@TR((-b[0],-b[1],-.03))@Di)
    for m in(M['nypi_moon'],M['nypi_frost'],*(M[f'nypi_rl{i}'] for i in range(10))): q=m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; q.default_value=q.default_value*(.05+.95*lt)
    for o in G['dl']: o.data.energy=o.data.energy*(.02+.98*lt)
    for o in G['sp']: o.data.energy=o.data.energy*(1-float(S(.08,.55,t))+float(S(1.42,2.05,t)))
    for o in G['sun']: o.data.energy=G['e0'][o]*(1-.88*float(S(.25,.7,t))*(1-float(S(1.25,2.15,t))))
    # 문이 뒤로 눕고 깔개로 넓어진다
    w=float(RG(t)); on=T_R<=t<1.47; C.show(G['r3'],t>=1.47)
    if on:
        th=pi/2*float(FA(t)); L=G['disc']+(G['rug']-G['disc'])*w; h=.10*(1-w)+(G['rtop']-.0215)*w; e2=ZV*math.cos(th)+DH_*math.sin(th); e3=DN*math.cos(th)+ZV*math.sin(th); hg=DF+ZV*.02; ce=hg+e2*(Z.DZ-.02); ce=ce+(G['rc']+ZV*.0215-ce)*w; b=.004+.002*w; Rr_=[(0,h),(.5,h),(.93,h),(.985,h),(1.,h-b),(1.,b),(.985,0),(.93,0),(.5,0),(0,0)]; G['dk'].set(np.stack([ce+(L[:,:1]*a)*DX+(L[:,1:]*a)*e2+e3*y for a,y in Rr_])); C.turn(rugc=float(S(.0,.75,w)))
    else: G['dk'].set(None)
    # 도미노 줄 → 둥근 소파
    on=.50<=t<T_E; C.show(G['D'],t<.50); cc=DC+(SC-DC)*float(CM(t)); s=np.linspace(0,1,NT_)
    for i,b in enumerate(G['DB']):
        if not on: b['g'].set(None); continue
        dl=.010*abs(i-11.5); e=float(bez(.40,.38)(np.clip((t-.52-dl)/(1.05-dl),0,1))); m=float(bez(.36,.40)(np.clip((t-SW(i))/.44,0,1))); ps=b['ps']+(b['p1']-b['ps'])*e; rh=b['rho']+(1.95-b['rho'])*e; be=(b['hd']-(b['ps']-pi/2)+pi)%(2*pi)-pi; hd=ps-pi/2+be*(1-e); x=(s-.5)*b['d']; y=(BX[:,:1]-.5)*b['w']; z=BX[:,1:]*b['h']+.0302*(1-e)+.036*e; ch,sh=math.cos(hd),math.sin(hd); Pb=np.stack([cc[0]+rh*math.cos(ps)+x*ch-y*sh,cc[1]+rh*math.sin(ps)+x*sh+y*ch,np.broadcast_to(z,(17,NT_))],-1)
        if m>0: q,a,z1=sofa(i,s); a=a+(ps-b['seg']); q=q+rh-1.95; Pw=np.stack([cc[0]+q*np.cos(a),cc[1]+q*np.sin(a),z1],-1); sw=1+.05*math.sin(pi*m); Pb=Pb+(Pw-Pb)*m; Pb[...,2]=.03+(Pb[...,2]-.03)*sw
        P=np.concatenate([Pb,Pb[:1]]); ca=[np.broadcast_to(Pb[:,j].mean(0),(18,1,3)) for j in(0,-1)]; b['g'].set(np.concatenate([ca[0],P,ca[1]],1)); C.turn(**{f'sf{i}':float(S(.05,.85,m))})
    # 트랙이 오른쪽으로 빠진다
    k=float(bez(.42,.60,0,.9)(np.clip((t-.44)/.62,0,1))); C.show(G['tr'],k<=0); LT=_L+6.2
    for gr,a,b,z in G['tg']:
        if 0<k<1: q=np.linspace(-.02+k*LT,LT,200); PD=[_at(v) for v in q]; p=np.array([v3(p) for p,_ in PD]); d=np.array([v3(d) for _,d in PD]); nn=np.stack([d[:,1],-d[:,0],0*d[:,0]],-1); P=np.stack([p+nn*a,p+nn*b]); P[...,2]=z; P[...,0]=P[...,0].clip(18.3,35.6); P[...,1]=np.maximum(P[...,1],.62); gr.set(P[::-1])
        else: gr.set(None)
def dist(p,u,l):
    t=u*SEC+DT; q=C_.hull(p); x,y=np.minimum(q[...,0],32.9),q[...,1]; z=p[...,2]; r=np.hypot(x-C0[0],y-C0[1]); wl=(x>32.4)|(y<.95); ce=(z>(2.82 if l=='A' else 2.5))&~wl; e=C_.eye; k=(2.95-e[2])/np.maximum(z-e[2],.3); rc=np.hypot(e[0]+(p[...,0]-e[0])*k-C0[0],e[1]+(p[...,1]-e[1])*k-C0[1]); d=np.where(ce,float(RC(t))-rc,np.where(z>.17,float(RW(t)),float(RF(t)))-r)
    if d.ndim==2: m=d>0; d=np.where(m&~solid(m),-1.,d)                       # 나뭇잎과 창틀 가장자리의 가는 점선
    return d
