"""막아 선 바다(KACCC_0) → 그늘 아래(KACCC_1): 녹은 얼음과 바닷물을 나무가 빨아올려 그늘을 펼친다
얼음 넷이 주저앉아 얇은 물로 바닥에 번지고, 부딪히던 파도가 꺾여 떨어지며 수조의 바다가 빠진다. 천장의 기온 막대 147줄은 더운 해부터 달아올라 저마다 돌아 방을 덮는 난방등이 된다
→ 할 일을 마친 수문이 제 호를 따라 내려앉은 자리에서 참나무 갈비 13쌍이 솟는다. 빈 수조는 틀째 바닥으로 내려가고, 그 안에 있던 화단과 긴 의자가 드러난다
→ 바닥의 물이 나무 밑동으로 빨려 들며 물러난 데부터 달궈진 바닥이 드러나고, 남은 물이 그늘 밑 청록 자리에서 멎는다. 갈비 끝까지 자란 나무가 합죽선처럼 천을 펴고 의자가 휘어 나무를 두른다
  python morph2.py morph_kaccc_leg0 strip"""
from morph2 import *
import inst_kaccc as Z
K='KACCC'; I0=0; SEC=2.7; FPS=48; OFF=(16.5,0.); pi=math.pi; rad=math.radians; TAU=2*pi; C_=None; G={}
TC=np.array(Z.TC); TA=TC-OFF[0]*np.array([1,0]); CC=np.array(Z.C); NP=Z.NP                         # 나무 밑동(다음 방, 앞 방 좌표), 둥근 수조의 중심
clock=lambda C,u:(max(1.5*u*SEC,.003),min(u*SEC-SEC,-1e-3))                                         # 파도는 꼭대기에서 꺾여 떨어지고, 나무와 바닥은 되풀이 동작의 끝에서 이어져 멎는다
def ease(u):
    if C_ is not None and(u<=0 or u>=1): [m.rest() for m in G.get('mesh',())]
    return smooth(min(max((u-.05)/.9,0),1))
# ================= 시간표
ICE=Keys((.02,(1,1,1)),(.60,(1.22,1.22,.03),bez(.35,.6))); IL=(.06,.0,.10,.14); FRONT=Keys((.04,0),(.34,1.5,bez(.4,.8)),(1.0,6.4,bez(.3,.6,.15,.95)),(1.2,16,LIN)); BED=Keys((1.06,-.47),(1.50,0,bez(.36,.46)))
DRAIN=Keys((.22,1),(.92,0,bez(.42,.72))); SINK_=Keys((.78,0),(1.74,3.2,bez(.40,.62))); TOP=lambda t:3.085-float(SINK_(t)); GATE=Keys((.60,0),(.96,-93,bez(.4,.5))); RAM=Keys((.64,0),(.98,1,bez(.4,.6)))
GROW=lambda t,i:float(Keys((.78,.02),(2.16,1.,bez(.30,.52)))(t-.012*((i*5)%NP))); OPEN=lambda t,i:float(Keys((1.78,.03),(2.58,1.,bez(.34,.36)))(t-.016*((i*5)%NP)))
CURL=Keys((1.34,0),(2.42,1,bez(.36,.42))); SAP=Keys((1.0,1),(1.5,2.6,SOFT),(2.55,1,SOFT)); CITY=lambda t,k:float(Keys((.62,0),(1.04,1,bez(.4,.6)))(t-.10*k)); RW=Keys((1.10,10.2),(2.02,5.0,bez(.36,.80)),(2.62,.6,bez(.25,.45))); CEIL=Keys((.36,-2.),(1.16,-23.,bez(.4,.6)))
class Mesh:
    """이미 있는 메시를 매 장 고쳐 쓴다. f(정점(층 좌표나 물체 좌표), t) → 정점"""
    def __init__(s,o): s.o=o; s.me=o.data; s.co=get(s.me.vertices,'co',len(s.me.vertices),3,'f4').astype('f8'); s.dirty=False
    def set(s,P): s.me.vertices.foreach_set('co',np.asarray(P,'f4').ravel()); s.me.update(); s.dirty=True
    def rest(s):
        if s.dirty: s.set(s.co); s.dirty=False
# ================= 갈비의 곡선: 끝만 앞으로 나아간다
LS=lambda i:1+.13*math.cos(TAU*i/NP-2.35)+.05*math.sin(i*2.4); _T=np.linspace(0,1,501); _RZ=np.array([Z.bez5(t) for t in _T])
def rib(i,t):
    """갈비 i 의 t 자리 (…,3) (다음 방 좌표)와 틀(옆, 길이, 위)"""
    t=np.clip(np.asarray(t,'f8'),0,1); f=lambda q:np.interp(q,_T,_RZ[:,0])*(1+(LS(i)-1)*q); a=TAU*i/NP; P=np.stack([TC[0]+f(t)*math.cos(a),TC[1]+f(t)*math.sin(a),np.interp(t,_T,_RZ[:,1])],-1); hi,lo=np.minimum(t+.008,1),np.maximum(t-.008,0); dr=f(hi)-f(lo); dz=np.interp(hi,_T,_RZ[:,1])-np.interp(lo,_T,_RZ[:,1]); l=np.hypot(dr,dz); dr,dz=dr/l,dz/l
    X=np.broadcast_to([-math.sin(a),math.cos(a),0.],P.shape); T=np.stack([dr*math.cos(a),dr*math.sin(a),dz],-1); return P,np.stack([X,T,np.cross(X,T)],-2)
class Ribs(Mesh):
    def __init__(s,o): super().__init__(o); s.V=s.co.reshape(NP,2,61,8,3)
    def at(s,t):
        P=s.V.copy()
        for i in range(NP): g=min(GROW(t,i)*60,59.999); j=int(g); P[i,:,j+1:]=(s.V[i,:,j]*(1-g+j)+s.V[i,:,j+1]*(g-j))[:,None]
        s.set(P.reshape(-1,3))
class Trim(Mesh):
    """갈비에 붙은 철물과 선조명: 끝이 지나간 데만 있고, 끝마개와 둘레 줄은 자라는 끝에 실려 간다"""
    def __init__(s,o):
        super().__init__(o); a=np.arctan2(s.co[:,1]-TC[1],s.co[:,0]-TC[0]); s.i=np.round(a/TAU*NP).astype(int)%NP; s.t=np.zeros(len(a)); s.q=np.zeros_like(s.co); tt=np.linspace(0,1,241)
        for i in range(NP):
            m=s.i==i; P,F=rib(i,tt); k=((s.co[m][:,None]-P[None])**2).sum(-1).argmin(1); s.t[m]=tt[k]; s.q[m]=np.einsum('nkj,nj->nk',F[k],s.co[m]-P[k])
        s.t[s.co[:,2]<.25]=0.
    def at(s,t):
        P=s.co.copy()
        for i in range(NP):
            g=GROW(t,i); m=(s.i==i)&(s.t>g); p,F=rib(i,g); e=(s.t[m]>.985)[:,None]; P[m]=p+(s.q[m]@F)*e
        s.set(P)
class Leaf(Mesh):
    """주름진 천과 살: 접힌 부채가 갈비를 따라 자라 나와 펴진다"""
    def __init__(s,o,i):
        super().__init__(o); s.i=i; x,y=s.co[:,0],s.co[:,1]; s.r=np.hypot(x,y); s.a=TAU*i/NP; s.d=(np.arctan2(y,x)-s.a+pi)%TAU-pi; u=np.linspace(.2,1.12,400); q=_RZ[np.clip((np.minimum(u,1)*500).astype(int),0,500)]; r=np.where(u>1,Z.TR+(u-1)*2.2,q[:,0]); z=np.where(u>1,2.72-(u-1)*1.5,q[:,1]); r=r*(1+(LS(i)-1)*np.minimum(u,1)); s.u,s.R,s.Z=u,r,z
    def at(s,t):
        g=GROW(t,s.i)*1.10; o=OPEN(t,s.i); rt=np.interp(g,s.u,s.R); c=np.minimum(s.r,rt); z=s.co[:,2]+np.where(s.r>rt,np.interp(rt,s.R,s.Z)-np.interp(s.r,s.R,s.Z),0.)-.09*(1-o)*np.sin(np.clip(s.d*3,-1,1))*0; a=s.a+s.d*o; s.set(np.stack([c*np.cos(a),c*np.sin(a),z],-1)); return g>.44
# ================= 긴 의자: 수조 뒤에 거의 곧게 서 있던 호가 나무를 두르는 고리로 휜다
L0,AM=2.45,rad(312); K0=1/9.; F0=rad(305); M0=np.array([6.6+10.15*math.cos(rad(-57))+OFF[0],12.9+10.15*math.sin(rad(-57))]); M1=TC+L0*np.array([math.cos(AM),math.sin(AM)])
def curl(s,n,e):
    k=K0+(1/L0-K0)*e; f=F0+(AM-F0)*e; M_=M0+(M1-M0)*e; r=1/k; c=M_-r*np.array([math.cos(f),math.sin(f)]); a=f+s*k; return c[0]+(r+n)*np.cos(a),c[1]+(r+n)*np.sin(a),a
class Bench(Mesh):
    def __init__(s,o): super().__init__(o); x,y=s.co[:,0]-TC[0],s.co[:,1]-TC[1]; s.n=np.hypot(x,y)-L0; s.s=L0*((np.arctan2(y,x)-AM+pi)%TAU-pi); s.m=s.n>-.85; s.z=s.n<-.85
    def at(s,t): e=float(CURL(t)); P=s.co.copy(); x,y,_=curl(s.s[s.m],s.n[s.m],e); P[s.m,0]=x; P[s.m,1]=y; P[s.z,2]+=float(BED(t)); s.set(P)      # 화단은 수조가 다 내려간 뒤 줄기 둘레로 올라온다
# ================= 천장: 기온 막대 → 난방등
def sticks():
    Y=Z.DATA['temp']; n=len(Y); P=[];c=[]
    for i,(y,v) in enumerate(Y):
        a=Z.A1+6-(Z.A1+6-Z.A0+8)*i/(n-1); w=max(0,v); p0,p1=np.array(Z.A(5.9-2.1*w,a,3.20-.07*w)),np.array(Z.A(9.3,a,3.215)); d=(p1-p0)/np.linalg.norm(p1-p0); P.append((p0+d*.03,p1-d*.03)); f=(i/n*.8+.35-.625)%1; c.append(((v+.45)/1.75,1.15*(.92+.55*f**9)))
    H=[(x+.05-OFF[0],y) for iy,y in enumerate(np.arange(1.0,11.3,.62)) for x in np.arange(18.75+(iy%2)*.9,34.7,1.8) if math.hypot(x+.6-TC[0],y-TC[1])>=Z.TR+.62]; H=np.array(H); m=len(H); w=np.arctan2(H[:,1]-CC[1],H[:,0]+.55-CC[0]); w=np.where(w>rad(60),w-TAU,w); H=H[np.argsort(-w)]      # 둘 다 왼쪽(옛날)에서 오른쪽(요즘)으로
    j=(np.arange(n)*m/n).astype(int); k=np.bincount(j,minlength=m); Q=[]; seen={}
    for q in j: h=seen.get(q,0); seen[q]=h+1; x,y=H[q]; Q.append(((x+1.1*h/k[q],y,3.215),(x+1.1*(h+1)/k[q],y,3.215)))
    P=np.array(P); Q=np.array(Q); f=((P[:,1]-P[:,0])*(Q[:,1]-Q[:,0])).sum(1)<0; Q[f]=Q[f][:,::-1]; return P,np.array(c),Q
def fly(t):
    P,c,Q=G['sticks']; n=len(P); q=np.arange(n)/(n-1); e=HEAVE(np.clip((t-.10-.42*(1-q))/.92,0,1)); h=S(.0,.34,t-.03-.42*(1-q)); h2=S(.22,.60,t-.03-.42*(1-q)); m0,m1=P.mean(1),Q.mean(1); v0,v1=P[:,1]-P[:,0],Q[:,1]-Q[:,0]; l=np.linalg.norm(v0,axis=1)*(1-e)+np.linalg.norm(v1,axis=1)*e; a0,a1=np.arctan2(v0[:,1],v0[:,0]),np.arctan2(v1[:,1],v1[:,0]); a=a0+((a1-a0+pi)%TAU-pi)*e; tl=(v0[:,2]/np.linalg.norm(v0,axis=1))*(1-e)
    m=m0+(m1-m0)*e[:,None]; d=np.stack([np.cos(a),np.sin(a),tl],-1)*l[:,None]/2; hot=np.array(hexc('#ff4e14')[:3])*7.; v=np.clip(c[:,0],0,1); col=Z.ramp(Z.ANO,v+(np.maximum(v,.74)-v)*h)[:,:3]*(c[:,1]*(1+1.2*h))[:,None]*(1-h2[:,None])+hot*h2[:,None]; r=.0135-.001*e; at={k:np.repeat(col[:,i],2*G['tube'].seg).reshape(n,2,-1) for i,k in enumerate(('cr','cg','cb'))}; G['tube'].set(np.stack([m-d,m+d],1),r,**at)
# ================= 준비
ring_=lambda x,y:(6.95<np.hypot(x-CC[0],y-CC[1])) & (np.hypot(x-CC[0],y-CC[1])<9.6)
def setup(C):
    global C_; C_=C; D=bpy.data.objects; a,b=C.X[0]; T=[D[q] for q in('kaccc_apron','kaccc_back','kaccc_bankm','kaccc_bed','kaccc_buoy','kaccc_card','kaccc_drops','kaccc_sea','kaccc_joint','kaccc_land','kaccc_pebs','kaccc_reeds','kaccc_tank','kaccc_tankg','kaccc_tankl','kaccc_ug','kaccc_ugl','cm_sea') if q in D]
    for o in C.objs(a,b,kinds=('EMPTY','LIGHT')):
        x,y,z=C.center(o); n=o.name
        if any(n.startswith('i_kaccc_'+k) for k in('civic','fins','green','office','shop','slab','tower','villa')): k=min(max((math.degrees(math.atan2(y-CC[1],x-CC[0]))+58)/43,0),1); C.act([o],pos=lambda t,k=k:-1.02*CITY(t,k))      # 도시 모형은 물에 닿기 전에 제 땅 밑으로 거두어진다
        if ring_(x,y) and .4<z<3.0 and y<11.3 or o.name.startswith('kaccc_drive'): T.append(o)
    ram=[o for o in D if o.name.startswith('kaccc_ram')]; gate=D['kaccc_gate']; ax=(math.cos(Z.G),math.sin(Z.G),0); pv=lambda s,z:tuple(float(v) for v in Z.Pn(s,z,Z.RM))
    C.act([gate],rot=GATE,axis=ax,pivot=pv(Z.SC,Z.ZC)); C.act(ram,pos=lambda t:(0,0,-.85*float(RAM(t))),rot=lambda t:40*float(RAM(t)),axis=ax,pivot=pv(1.42,1.13)); T+=[gate,*ram]
    lo=C.split('kaccc_tankl','mo_lo',(None,None,None,None,None,.2)); C.dim([lo],'kaccc_lcy','lo'); T.append(lo)      # 받침 아래 빛줄은 물에 잠기기 전에 먼저 꺼진다
    bu=D['kaccc_buoy']; C.act([bu],pos=lambda t:-1.24*(1-float(DRAIN(t-.03))),rot=lambda t:-38*s1(.72,.98,t),axis=ax,pivot='foot')      # 부표는 수위를 따라 내려와 모래에 기운다
    C.act(T,pos=lambda t:-float(SINK_(t)),show=(None,1.75)); C.dup(T,stay=False); G['sea']=[D['kaccc_sea'],D['kaccc_drops']]
    m=M['kaccc_sky']; t_=m.node_tree; N=NT(t_); q=next(n for n in t_.nodes if n.type=='SEPXYZ'); L=[l.to_socket for l in t_.links if l.from_socket==q.outputs[1]]; v=N.math('ADD',q.outputs[1],N.math('MULTIPLY',C.knob(N,'drain'),N.math('GREATER_THAN',q.outputs[0],.4435))); [t_.links.new(v,s) for s in L if s.node!=v.node]; im=next(n for n in t_.nodes if n.type=='TEX_IMAGE'); t_.links.new(N.n('ShaderNodeCombineXYZ',i0=q.outputs[0],i1=v).outputs[0],im.inputs[0])      # 뒤 그림의 물도 함께 빠진다
    I_=[D[f'kaccc_ice{i}'] for i in range(4)]; [C.act([o],size=lambda t,l=l:ICE(t-l),show=(None,.60+l)) for o,l in zip(I_,IL)]; C.dup(I_,stay=False); G['ice']=np.array([C.center(o)[:2] for o in I_])
    C.act([D['kaccc_fins']],pos=((.04,0),(.46,.27,HEAVE))); C.act([D[q] for q in('kaccc_track','kaccc_trackl')],pos=((.02,0),(.50,.58,HEAVE))); C.act([D['kaccc_tempcap']],pos=((.02,0),(.40,.52,bez(.4,.6)))); C.only([D['kaccc_temp']],'A'); C.only([D['kaccc_heatl']],'B'); C.dim([D['kaccc_ribl']],'kaccc_lmint','sap')
    # 천장의 막대
    G['sticks']=sticks(); m=newmat('mo_stick','#050505',.2,coat=.35); N=NT(m.node_tree); p=m.node_tree.nodes['Principled BSDF']; at=lambda k:N.n('ShaderNodeAttribute',{'attribute_type':'GEOMETRY','attribute_name':k}).outputs['Fac']; cl=N.n('ShaderNodeCombineColor',i0=at('cr'),i1=at('cg'),i2=at('cb')).outputs[0]; N.t.links.new(cl,p.inputs['Emission Color']); N.t.links.new(N.n('ShaderNodeHueSaturation',Value=.17,Color=cl).outputs[0],p.inputs['Base Color']); lp=N.n('ShaderNodeLightPath'); X=N.math; N.t.links.new(X('SUBTRACT',1,X('MULTIPLY',X('MULTIPLY',X('MAXIMUM',lp.outputs['Is Glossy Ray'],lp.outputs['Is Transmission Ray']),X('LESS_THAN',lp.outputs['Ray Length'],2.4)),C.knob(N,'near',.95))),p.inputs['Emission Strength'])      # 원래 막대와 같이 가까운 물건에는 덜 비친다
    G['tube']=C.tubes('mo_sticks',len(G['sticks'][0]),2,m,seg=10,attrs=('cr','cg','cb'),light='glow'); G['tube'].o.visible_transmission=False
    H=C.pieces('kaccc_heatb','mo_heat',by=lambda c:np.round((c[:,1]-1.0)/.62)); C.act(H,pos=((.86,.44),(1.36,0,bez(.3,.4))),each=True,lag=lambda c:.035*abs(c[1]-1)/.62*.6)
    # 바닥의 물: 덮인 데는 차갑고, 반지름 Rw 로 오므라든다
    m=M['kaccc_thermo']; t_=m.node_tree; N=NT(t_); X=N.math; rp=next(n for n in t_.nodes if n.type=='VALTORGB'); k=rp.inputs[0].links[0].from_socket; L=[l.to_socket for l in t_.links if l.from_socket==k]; cc=N.n('ShaderNodeTexCoord').outputs['Object']; q=N.n('ShaderNodeSeparateXYZ',i0=cc); dx,dy=X('SUBTRACT',q.outputs[0],TC[0]+.25),X('SUBTRACT',q.outputs[1],TC[1]+.15); d=X('SQRT',X('ADD',X('MULTIPLY',dx,dx),X('MULTIPLY',dy,dy))); an=X('ARCTAN2',dy,dx); ph=C.knob(N,'ph')
    arm=X('MULTIPLY',X('SINE',X('ADD',X('ADD',X('MULTIPLY',an,3.),X('MULTIPLY',d,1.1)),ph)),.34); ns=N.n('ShaderNodeTexNoise',Vector=cc,Scale=.9,Detail=3.).outputs[0]; e=X('ADD',X('SUBTRACT',d,C.knob(N,'Rw',-60.)),X('ADD',arm,X('MULTIPLY',X('SUBTRACT',ns,.5),1.5)))
    w=X('MAXIMUM',X('ADD',.44,X('MULTIPLY',e,.20)),X('ADD',.21,X('MULTIPLY',ns,.20))); k2=X('MINIMUM',k,w); [t_.links.new(k2,s) for s in L if s.node!=k2.node]
    rn=N.n('ShaderNodeTexNoise',{'noise_dimensions':'4D'},Vector=cc,W=X('MULTIPLY',ph,.12),Scale=2.6,Detail=3.).outputs[0]; h=X('ADD',X('MULTIPLY',X('SINE',X('ADD',X('ADD',X('MULTIPLY',d,7.),X('MULTIPLY',an,3.)),X('ADD',X('MULTIPLY',ph,2.2),X('MULTIPLY',rn,7.)))),.35),rn); bp=N.n('ShaderNodeBump',Strength=C.knob(N,'rip'),Distance=.05,Height=h).outputs[0]; p=t_.nodes['Principled BSDF']; t_.links.new(bp,p.inputs['Normal']); t_.links.new(bp,p.inputs['Coat Normal'])
    # 나무와 의자
    G['ribs']=Ribs(D['kaccc_ribs']); G['trim']=[Trim(D[q]) for q in('kaccc_ribst','kaccc_ribl')]; G['leaf']=[Leaf(D[f'kaccc_{n}{i}'],i) for i in range(NP) for n in('leaf','hem')]; G['bench']=[Bench(D[q]) for q in('kaccc_seat','kaccc_seatl','kaccc_props','kaccc_propg')]; G['mesh']=[G['ribs'],*G['trim'],*G['leaf'],*G['bench']]
    G['ride']=[]
    for o in C.objs(*C.X[1],kinds=('EMPTY',)):
        x,y,z=C.center(o); n=math.hypot(x-TC[0],y-TC[1])
        if 2.0<n<4.0 and z<1.2 and o.name!='kaccc_clock': C.keep([o]); G['ride'].append((o,L0*((math.atan2(y-TC[1],x-TC[0])-AM+(pi if 'wheel' not in o.name else 1e-6))%TAU-(pi if 'wheel' not in o.name else 1e-6)),n-L0,x,y))
    C.act([o for o in C.objs(*C.X[1],kinds=('EMPTY',)) for x,y,z in[C.center(o)] if math.hypot(x-TC[0],y-TC[1])<1.4 and .3<z<.6],pos=BED)
    C.only([q.o for q in G['leaf']],'B')                          # 정지 장에서 다시 보이게
    print('수조',len(T),'의자에 실린 것',[q[0].name for q in G['ride']],flush=True)
def pose(C,u):
    t=u*SEC; f=float(DRAIN(t)); C.show(bpy.data.objects['kaccc_temp'],False); C.show(bpy.data.objects['kaccc_heatl'],False); fly(t)
    # 바다: 물기둥이 바닥 쪽으로 눌리며 빠진다
    me=G['sea'][0].data; co=get(me.vertices,'co',len(me.vertices),3,'f4'); s=(np.arctan2(co[:,1]-CC[1],co[:,0]-CC[0])-Z.G)*Z.RM; b=Z.bed(s)-.03; co[:,2]=b+(co[:,2]-b)*(.004+.996*f); me.vertices.foreach_set('co',co.ravel()); me.update(); C.show(G['sea'][0],t<1.0); C.show(G['sea'][1],t<.60); C.turn(drain=.63*(1-f))
    C.turn(lo=1-s1(.46,.84,t),near=.95*(1-s1(.1,.5,t)),sap=float(SAP(t)),Rw=float(RW(t)),ph=2.6*t+1.2*t*t,rip=.55*s1(.1,.5,t)*(1-s1(1.9,2.6,t)))
    G['ribs'].at(t); [q.at(t) for q in G['trim']]; [C.show(q.o,q.at(t)) for q in G['leaf']]; [q.at(t) for q in G['bench']]; e=float(CURL(t))
    for o,s_,n,x,y in G['ride']: X,Y,a=curl(s_,n,e); X1,Y1,a1=curl(s_,n,1.); C.move([o],TR((float(X),float(Y),0))@RX(math.degrees(float(a-a1)))@TR((-x,-y,0)))
# ================= 경계
def spreadw(p,t): return np.maximum.reduce([spread(p,c,float(FRONT(t-l)),.10,i) for i,(c,l) in enumerate(zip(G['ice'],IL))])
def front(p,u,l):
    t=u*SEC; e=C_.eye; d=p-e; D=np.maximum(np.linalg.norm(d,axis=-1),1e-6); d=d/D[...,None]; ex=e[:2]-CC; a=np.maximum(d[...,0]**2+d[...,1]**2,1e-9); b=ex[0]*d[...,0]+ex[1]*d[...,1]; h=(-b+np.sqrt(np.maximum(b*b-a*(ex@ex-7.02**2),0)))/a; ze=e[2]+h*d[...,2]; w=np.degrees(np.arctan2(e[1]+h*d[...,1]-CC[1],e[0]+h*d[...,0]-CC[0]))
    tank=(w>-104.9)&(w<-14.1)&(ze>.02)&(ze<TOP(t))&(D>h-.07); q=C_.hull(p); m=-(.64*q[...,0]+.77*q[...,1]); cr=(q[...,0]>16.8)&(q[...,2]<3.2); kb=np.where(cr,S(-.05,.05,m-float(CEIL(t))),S(-1.1,1.1,m-float(CEIL(t)))); fl=(q[...,2]<.06)|(D<h-.07)
    return np.where(tank,s1(.30,.86,t),np.where(fl,S(-.05,.05,spreadw(q,t)),kb))
def layers(u): return 'AB' if u*SEC<1.25 else 'B'
def light(P,p,s,u):
    """번져 나가는 물의 도톰한 가장자리"""
    t=u*SEC; d=spreadw(p,t); f=S(.10,.05,p[...,2])*s1(0,.1,t)*s1(1.1,.8,t); g=(1+f*(.9*np.exp(-((d-.035)/.035)**2)-.35*np.exp(-((d+.05)/.06)**2))).astype('f4')[...,None]
    for q in P:
        if q.startswith('Combined'): P[q]=P[q]*g
