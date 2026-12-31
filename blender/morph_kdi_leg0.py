"""공공투자관리센터(KDI_0) → 경제전망실(KDI_1): 공공투자는 경제의 마중물이다
마지막 추가 내려앉는다 → 저울대가 펌프 손잡이처럼 깊이 끄덕이고, 추 접시가 받침에 닿은 자리부터 돌이 마중물로 바뀌어 번진다. 저울 전체가 그 물속으로 가라앉는다
→ 같은 물에서 유리 원통과 나선관이 솟고, 받침의 물이 오른쪽부터 빨려 올라가 가운데 탱크, 나선관, 왼쪽 탱크로 차오른다 → 물 뒤로 새벽 수평선이 해 뜨듯 올라온다. 천장의 타원 빛은 세 줄로 갈라져 다음 방의 긴 등이 된다
  python morph2.py morph_kdi_leg0 strip"""
from morph2 import *
import inst_kdi as KD
K='KDI'; I0=0; SEC=2.7; OFF=(18.,0.); SOFT_EDGE=.3
RZ=lambda x,y,a:TR((x,y,0))@Matrix.Rotation(math.radians(a),4,'Z')
L0=RZ(6.20,7.74,44); L1=RZ(6.55,7.95,50); ARM,PIV=KD.ARM,KD.PIV; TH0=2.1                      # 저울 좌표, 물 모형 좌표(앞 방 기준), 저울대 길이와 축 높이, 정지 화면의 기울기
ca,sa=math.cos(math.radians(50)),math.sin(math.radians(50))
loc=lambda p:((p[...,0]-6.55)*ca+(p[...,1]-7.95)*sa,-(p[...,0]-6.55)*sa+(p[...,1]-7.95)*ca)      # 물 모형 좌표의 (긴 쪽, 보는 쪽)
put3=lambda L,P:np.asarray(P,'f8')@np.array(L)[:3,:3].T+np.array(L)[:3,3]
# ---- 시간표
LANDT=.30
TILT=Keys((0,TH0),(LANDT,TH0),(.70,-9.5,HEAVE),(1.25,-3.,SOFT)); DOWN=Keys((.60,0),(1.22,-3.05,SINK))                       # 저울대 기울기(도), 저울이 눌려 들어간 깊이
BASE=Keys((.42,0),(.92,1,HEAVE)); TOP=lambda t:.2285+(.46-.2285)*float(BASE(t))                                        # 받침: 둥근 두 단 → 높은 네모
LC=Keys((1.16,.02),(1.72,1.22,SOFT),(2.52,.42,SOFT)); LS=Keys((1.60,.02),(2.56,2.10,SOFT))                                # 가운데, 왼쪽 탱크의 물 높이
TAIL=Keys((1.58,1.02),(2.12,.0606,SOFT)); HEAD=Keys((2.04,1.02),(2.58,.5606,SOFT))                                       # 나선관 속 물의 앞머리와 꼬리
DAWN=Keys((1.06,-3.40),(2.28,0,HEAVE)); BAR=Keys((.42,0),(1.50,1,HEAVE))
RISE=Keys((1.02,-.5),(2.28,3.30,HEAVE),(2.52,4.6,LIN))                                                                 # 벽의 경계 높이
RUN=Keys((1.05,-16.),(1.36,-5.4,LIN),(1.96,5.4,LIN),(2.18,14.,LIN),(2.44,70.,LIN))                                                       # 바닥의 경계가 받침의 긴 쪽을 따라 간 자리
SHEEN=Keys((1.60,.08),(2.40,1.,SOFT))
POOL=Keys((.60,0),(1.02,7.6,bez(.30,.55))); SUCK=Keys((1.14,-4.7),(1.80,4.8,SOFT))                                       # 받침의 물: 추 접시가 닿은 자리에서 번진 반지름, 빨려 올라간 끝(긴 쪽 x)
G={}
def front(p,u):
    t=u*SEC; x,y=loc(p); z=p[...,2]; a=S(-.45,.45,RUN(t)-x)
    w=S(-.35,.35,RISE(t)-z)                                                     # 벽: 떠오르는 수평선의 윗변과 같은 높이로 아래에서부터
    c=S(-.5,.5,Keys((1.30,-16.),(1.50,-6.,LIN),(2.05,7.,LIN),(2.35,60.,LIN))(t)-x)
    wall=(y<-1.75)&(z>.06)&(p[...,1]<11.1); ceil=(z>3.3)&(p[...,1]<11.15); return np.where(ceil,c,np.where(wall,w,a))
def outline(w,inset=0.):
    """받침의 테두리: 둥근 끝(w=0) → 네모(w=1). (n,2) 앞 방 좌표"""
    n=(12,18,12,40); r=1.16-inset; o=np.concatenate([[(2.7+r*math.cos(v),r*math.sin(v)) for v in np.linspace(-math.pi/2,math.pi/2,42,endpoint=False)],np.stack([np.linspace(2.7,-2.7,40,endpoint=False),np.full(40,r)],-1)]); o=np.concatenate([o,-o])
    X,Y=3.95-inset,.98-inset; e=lambda a,b,k:np.linspace(a,b,k,endpoint=False); q=np.concatenate([e((2.7,-Y),(X,-Y),12),e((X,-Y),(X,Y),18),e((X,Y),(2.7,Y),12),e((2.7,Y),(-2.7,Y),40)]); q=np.concatenate([q,-q]); z=np.zeros((len(o),1))
    return blend(put3(L0,np.concatenate([o,z],-1)),put3(L1,np.concatenate([q,z],-1)),w)[:,:2]
KW,KN=22,164                                                                                # 받침 윗면의 격자(가장자리 → 가운데)
def capgrid(w,top):
    """받침 윗면의 점 (KW,KN,3) 과 물 모형 좌표의 (x,y)"""
    O=outline(w); x,y=loc(O); M_=np.stack([np.clip(x,-2.75,2.75),np.zeros(KN)],-1); O2=np.stack([x,y],-1); v=np.linspace(0,1,KW)[:,None,None]; q=O2[None]*(1-v)+M_[None]*v; P=put3(L1,np.concatenate([q,np.zeros((KW,KN,1))],-1)); P[...,2]=top; return P,q
def poolmat():
    """검은 화강석 위에 물: 점 속성 q=물가까지의 거리(m, 양수가 물), h=물결 높이(마루가 빛을 받아 밝다)"""
    m=M['kdi_gr'].copy(); m.name='mo_poolm'; T=m.node_tree; N=NT(T); i,src=surf_in(T); q=N.n('ShaderNodeAttribute',{'attribute_type':'GEOMETRY','attribute_name':'q'}).outputs['Fac']; k=lambda a,b:N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=q,From_Min=a,From_Max=b).outputs[0]
    hq=N.n('ShaderNodeAttribute',{'attribute_type':'GEOMETRY','attribute_name':'h'}).outputs['Fac']; crest=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=hq,From_Min=.0006,From_Max=.0085).outputs[0]
    e=N.math('ADD',N.math('ADD',N.math('MULTIPLY',N.math('SUBTRACT',1.,k(.0,.10)),.18),N.math('MULTIPLY',crest,.270)),.055); p=N.n('ShaderNodeBsdfPrincipled',{},**{}); p.inputs['Base Color'].default_value=hexc('#01040a'); p.inputs['Roughness'].default_value=.07; p.inputs['IOR'].default_value=1.33; p.inputs['Emission Color'].default_value=hexc('#4a90f5'); T.links.new(e,p.inputs['Emission Strength'])
    T.links.new(N.n('ShaderNodeMixShader',i0=k(-.005,.03),i1=src,i2=p.outputs[0]).outputs[0],i); return m
def calm(b,s_=2.3):
    """잔물결을 덜어 넓고 느린 물결만 남긴다(잘면 물이 아니라 모래알처럼 보인다)"""
    k=np.exp(-.5*(np.arange(-7,8)/s_)**2); k/=k.sum()
    for i,h in enumerate(b.H):
        for ax in(0,1): h=np.apply_along_axis(lambda a:np.convolve(np.pad(a,7,'edge'),k,'valid'),ax,h)
        b.H[i]=h.astype('f4')
def disc(X,Y,x,y,r): return S(r+.05,r-.05,np.hypot(X-x,Y-y))
def cover(t,X,Y):
    """물 위에 떠 있거나 물을 뚫고 있는 것의 자리: 두 접시, 기둥, 솟는 탱크들. 물이 밀리고 채워지며 물결이 인다"""
    th=math.radians(TILT(t)); dz=float(DOWN(t)); a=np.concatenate([put3(L0,(ARM*math.cos(th)*s,0,0))[None] for s in(1,-1)]); a=np.stack(loc(a),-1); z=lambda s:KD.PANZ+dz-s*ARM*math.sin(th)-TOP(t); c=np.zeros(X.shape)
    for s,(x,y) in zip((1,-1),a): h=z(s); c=np.maximum(c,disc(X,Y,x,y,.50)*float(S(.05,-.05,h))*float(S(-.55,-.30,h)))
    x,y=loc(np.array([6.20,7.74])); c=np.maximum(c,disc(X,Y,x,y,.22)*float(S(.62,.68,t))*float(S(-2.45,-2.0,dz)))
    for k,x,r_,h in(('V',KD.XV,.30,1.0),('V',KD.XO,KD.RO,.95),('C',KD.XC,KD.RC,2.35),('K',KD.XK,.48,2.45),('S',KD.XS,KD.RS_,2.75)): c=np.maximum(c,disc(X,Y,x,0.,r_)*float(S(-h-.02,-h+.12,UP[k](t))))
    return c
UP={k:Keys((a,-d),(b,0,HEAVE)) for k,a,b,d in(('V',.80,1.24,1.75),('C',.84,1.42,2.80),('K',.88,1.48,2.80),('S',.92,1.56,3.15))}                                    # 솟는 때와 깊이: 밸브와 드럼, 가운데 탱크, 나선관, 왼쪽 탱크
def lift(P,*z): return np.stack([np.concatenate([p,np.full((len(p),1),h)],-1) for p,h in zip(P,z)])
def setup(C):
    G.clear(); f=lambda r,*n:C.find(*['kdi_'+q for q in n],room=r)
    # ---- 저울: 접시는 줄에서 떼어 왼쪽 것은 받침에 내려앉아 탱크의 밑테가 된다
    G['beam']=f(0,'beam'); G['post']=f(0,'column','cheek','dial','drum'); G['dish']=C.split('kdi_pl',where=(None,None,None,None,None,.935),whole=True); G['pl']=f(0,'pl'); G['pl']=[o for o in G['pl'] if not o.name.startswith('kdi_plinth')]; G['pr']=f(0,'pr'); G['train']=f(0,'train'); G['wt']=[f(0,f'wt{i}') for i in range(3)]; G['plinth']=f(0,'plinth')
    print('저울',[len(v) if isinstance(v,list) else v and v.name for v in G.values()]); C.only(G['beam']+G['post']+[G['dish']]+G['pl']+G['pr']+G['train']+sum(G['wt'],[])+G['plinth'],'A')
    can=f(0,'canopy'); can=[C.split(can[0].name,name='mo_canopy',mat='kdi_lip',whole=True)]+can; C.only(can,'A'); a0=L0@Vector((-ARM,0,0)); C.act(can[:1],size=[(.04,(1,1,1)),(.40,(.02,.02,1),SOFT)],pivot=(a0.x,a0.y,3.4)); C.act(can[1:],pos=[(.34,0),(1.0,1.25,HEAVE)]); cup=f(0,'cup0','cup1','cupr0','cupr1');      # 추가 매달린 둥근 판은 조리개처럼 오므라든다
    c2=f(0,'cup2','cupr2'); C.only(cup+c2,'A'); C.act(cup,pos=[(.34,0),(1.0,1.25,HEAVE)]); C.act(c2,pos=[(.34,0),(1.0,1.75,HEAVE)])
    q=f(0,'queue','mq'); C.only(q,'A'); C.act(q,pos=[(.44,0),(.98,-1.55,SINK)],each=True,lag=lambda c:.035*(c[0]-11.35))
    # ---- 물 모형: 탱크, 나선관, 밸브로 나눈다
    lx=lambda c:(c[:,0]-24.55)*ca+(c[:,1]-7.95)*sa; cut=lambda n,k,a,b:C.split(n,name=f'mo_{k}_{n}',where=lambda c:(lx(c)>a)&(lx(c)<b),whole=True); one=lambda n:[bpy.data.objects[n]]
    T={'S':[],'K':[],'C':[],'V':[]}
    for n in('kdi_mbrass0','kdi_mglass'): T['S']+=[cut(n,'S',2.24,9)]; T['C']+=[cut(n,'C',-1.16,.8)]; T['K']+=[cut(n,'K',.2,9)]; T['V']+=one(n)
    T['S']+=[cut('kdi_under','S',2.,9)]+one('kdi_chip'); T['C']+=one('kdi_under')+one('kdi_gauge'); T['K']+=one('kdi_flow'); T['V']+=f(1,'wheel','fatw','drum1','og')
    w=dict(ws=one('kdi_ws'),wsm=one('kdi_wsm'),wc=one('kdi_wc'),wcm=one('kdi_wcm'),fl=one('kdi_float')); T['S']+=w['ws']+w['wsm']; T['C']+=w['wc']+w['wcm']+w['fl']
    P=lambda x:tuple((TR((18,0,0))@L1@Vector((x,0,KD.Z0+.002)))[:3])
    C.act(w['wc'],size=lambda t:np.array([1,1,LC(t)/.42]),pivot=P(KD.XC)); C.act(w['ws'],size=lambda t:np.array([1,1,LS(t)/2.10]),pivot=P(KD.XS)); C.act(w['wcm'],pos=lambda t:LC(t)-.42); C.act(w['wsm'],pos=lambda t:LS(t)-2.10)
    bob=lambda t:.045*math.sin(2*math.pi*(t-1.3)/.62)*s1(1.3,1.5,t)*(1-s1(2.0,2.6,t)); C.act(w['fl'],pos=lambda t:LC(t)-.42+bob(t)*.5,rot=lambda t:60*bob(t),axis=(.7,.7,0),pivot='mid')
    C.act(f(1,'wheel'),rot=[(1.05,-230),(1.85,0,HEAVE)],pivot='mid')
    for k in UP: C.act(T[k],pos=lambda t,k=k:float(UP[k](t)))
    dawn=f(1,'dawn'); C.act(dawn,pos=DAWN)
    for m in C.own([o for v in T.values() for o in v if o and 'mglass' in o.name],('kdi_glass','kdi_glassw')).values():       # 유리에 비친 창빛: 뒤에 수평선이 뜨기 전에는 어두운 벽 앞에서 탁한 초록으로 도드라지므로 눌러 두었다가 돌려놓는다
        N=NT(m.node_tree); x=next(n for n in m.node_tree.nodes if n.type=='MIX_SHADER'); m.node_tree.links.new(N.math('MULTIPLY',x.inputs[0].links[0].from_socket,C.knob(N,'sheen',1.)),x.inputs[0])
    rim=[o for o in bpy.data.objects if o.type=='LIGHT' and o.light_linking.receiver_collection and any(q in o.light_linking.receiver_collection.name for q in('mbrass0','mglass'))]; print('물 모형',{k:len(v) for k,v in T.items()},'수평선',len(dawn),'조명',len(rim)); C.dup([o for v in T.values() for o in v if o]+dawn+rim)
    # ---- 받침과 천장 빛
    dark=M['kdi_dk']; g=lambda n,k,m,**q:C.grid(n,k,164,m,wrap=True,layer='A',**q); flat=lambda x:(x.o.data.polygons.foreach_set('use_smooth',np.zeros(len(x.o.data.polygons),bool)),x)[1]
    G['side']=flat(g('mo_base_s',2,M['kdi_gr'])); G['cap']=C.grid('mo_base_t',KW,KN,poolmat(),wrap=True,layer='A',attrs=('q','h')); G['pond']=Pond(-4.0,4.0,-1.0,1.0,2.0,cover=cover,v=2.9,damp=1.6,push=.024,lim=.018); calm(G['pond']); G['foot']=flat(g('mo_base_f',2,dark)); G['line']=flat(g('mo_base_l',2,M['kdi_bs'])); G['led']=g('mo_base_g',2,M['kdi_led2'],light='glow')
    m=M['kdi_opal'].copy(); m.name='mo_opal'; N=NT(m.node_tree); e=m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; m.node_tree.links.new(N.math('MULTIPLY',e.links[0].from_socket,C.knob(N,'glow',1.)),e); G['bar']=[C.grid(f'mo_bar{i}',14,64,m,layer='A',light='glow',shadow=False) for i in range(3)]
    G['lay']=f(0,'laylight'); G['rib']=C.pieces('kdi_layrim')
    def fold(c):
        """살은 추가 있는 오른쪽부터 양쪽으로 차례로 천장 속에 접히고, 두 테가 마지막이다"""
        v=np.array(L0.inverted()@Vector(c)); return .30 if math.hypot(v[0],v[1])<.4 else .28*(1-abs(math.atan2(v[1]/2.05,v[0]/3.35))/math.pi)
    C.only(G['lay']+G['rib'],'A'); C.act(G['rib'],pos=[(.02,0),(.17,.14,SOFT)],each=True,lag=fold); print('천창 살',len(G['rib']))
def pool(t,w,top):
    """받침 윗면: (점, 물가까지의 거리). 물인 곳만 물결만큼 오르내린다"""
    P,q=capgrid(w,top); x,y=q[...,0],q[...,1]; p0=loc(put3(L0,(-ARM*math.cos(math.radians(9.5)),0,0))); a=np.arctan2(y-p0[1],x-p0[0]); d=np.hypot(x-p0[0],y-p0[1]); r=float(POOL(t)); d=np.minimum(r*(1+.05*rag(a,1))-d if r>0 else -1.-d,x-float(SUCK(t))+.10*rag(y*1.7,2))
    b=G['pond']; h=b.at(t); hh=bilin(h,np.stack([x,y],-1),(-4.,4.,-1.,1.),b.X[0,1]-b.X[0,0]); m=S(.0,.12,d); P[...,2]+=(hh-.004)*m; return P,d,hh*m
def pose(C,u):
    t=C.t; th=math.radians(TILT(t)); t0=math.radians(TH0); dz=float(DOWN(t)); ax=(-math.sin(math.radians(44)),math.cos(math.radians(44)),0.); R=Matrix.Rotation; pv=TR((6.20,7.74,PIV)); ds,dc=ARM*(math.sin(th)-math.sin(t0)),ARM*(math.cos(th)-math.cos(t0)); e=(math.cos(math.radians(44)),math.sin(math.radians(44)))
    w=float(BASE(t)); AL=RZ(6.20+.35*w,7.74+.21*w,44+6*w)@L0.inverted()                                      # 받침이 네모로 바뀌는 동안 저울도 함께 조금 돌아 받침 한가운데로 온다
    C.move(G['beam'],AL@TR((0,0,dz))@pv@R(th-t0,4,Vector(ax))@pv.inverted()); C.move(G['post'],AL@TR((0,0,dz)))
    left=AL@TR((dc*e[0],dc*e[1],dz-ds)); right=AL@TR((-dc*e[0],-dc*e[1],dz+ds)); C.move(G['pl']+G['train']+[G['dish']],left); C.move(G['pr'],right)
    # 추: 놓이면 스스로 떨어져 접시에 닿고, 그 다음은 접시와 함께
    pan=.93+ARM*math.sin(t0); z=max(1.42-.5*9.8*max(t-.03,0)**2,pan) if t<LANDT else pan; C.move(G['wt'][0]+G['wt'][1],right); C.move(G['wt'][2],right@TR((0,0,z-1.42)))
    # 받침
    if t>.40:
        w=float(BASE(t)); top=TOP(t); C.show(G['plinth'],False); O=outline(w); I_=outline(w,.05); fz=.05+.04*w; G['side'].set(lift((O,O),fz,top)); P,d,h=pool(t,w,top); G['cap'].set(P,q=d,h=h); G['foot'].set(lift((I_,I_),.02,fz))
        J=outline(w,.075*(1-w)-.004*w); G['line'].set(lift((J,J),.2292*(1-w)+.41*w,.2296*(1-w)+.424*w) if w>.02 else None); V=outline(w,.045); G['led'].set(lift((V,V),.028+.002*w,.046+.002*w))
    # 천장: 타원 빛이 세 줄로 갈라져 가늘고 길어진다
    if t>.40:
        w=float(BAR(t)); C.show(G['lay'],False); C.turn(glow=.0+(1-w)+9.5*w*w)
        for i,(g,yb,l) in enumerate(zip(G['bar'],(1.6,2.3,3.0),(4.6,3.8,3.0))):
            v,s=np.meshgrid(np.linspace(0,1,14),np.linspace(1,-1,64),indexing='ij'); y=-2.05+4.10*(i+v)/3; x=3.35*np.sqrt(np.maximum(1-(y/2.05)**2,0))*s; z=np.full(x.shape,3.47); g.set(blend(put3(L0,np.stack([x,y,z],-1)),put3(L1,np.stack([l*s,yb+(v-.5)*.036,z+.004],-1)),w))
    C.turn(sheen=float(SHEEN(t))); KD.setv('TAIL',float(TAIL(t))); KD.setv('HEAD',float(HEAD(t)))
