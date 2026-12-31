"""광역·도시교통(KOTI_0) → AI모빌리티(KOTI_1): 도시를 잇던 길이 내 앞의 차로가 되고, 그 길로 스스로 달리는 차가 온다
도시 탁자가 바닥 속으로 내려가고 검은 덮개 두 쪽이 닫힌다 → 머리 위의 흰 도로가 먼 끝부터 줄이 풀려 한 번 뒤집히며 내려와 눕고, 가운데가 열려 두 쪽이 새 차선 둘이 된다(그 사이가 다음 방의 바닥)
→ 벽의 도시 화면이 벽에서 떨어져 휘며 거리 화면이 되어 뒤를 감싼다 → 고리 도로는 올라가 둥글게 닫혀 빛고리가 된다 → 자율주행차가 왼쪽 안쪽에서 들어와 회전대에 서고, 회전대가 돌아 정면을 보인다
  python morph2.py morph_koti_leg0 strip"""
from morph2 import *
import inst_koti as KO
from inst_koti import spl
K='KOTI'; I0=0; SEC=2.7; OFF=(18.,0.); SOFT_EDGE=.07; pi=math.pi
CP=np.array([9.3,6.75]); CA=np.array([10.2,5.9]); RAD=5.15                                       # 회전대, 화면 호의 중심(앞 방 좌표)
clock=lambda C,u:(3.6*min(u*SEC,1.1),0.)
# ================= 길: 머리 위 흰 도로 → 바닥 차로. 둘 다 가까운 끝 → 먼 끝
A0=spl([(-.2,11.1,3.02),(3.0,10.9,3.02),(6.2,9.0,2.98),(8.6,6.0,2.86),(11.6,3.6,2.92),(17.85,2.6,3.02)],.10); LA=float(np.linalg.norm(np.diff(A0,axis=0),axis=1).sum()); NP=190; PA=resample(A0,NP)
MID=spl([(12.21,1.27,.0225),(11.0,3.4,.0225),(9.6,6.2,.0225),(6.6,8.6,.0225),(3.2,10.2,.0225),(.2,11.2,.0225)],.08); e_=MID[-1]-MID[-6]; e_/=np.linalg.norm(e_); MX=np.concatenate([MID,MID[-1]+e_*np.linspace(.1,12,60)[:,None]])
ms=np.r_[0,np.cumsum(np.linalg.norm(np.diff(MX,axis=0),axis=1))]; SF=LA*np.linspace(1,0,NP); PB=np.stack([np.interp(SF,ms,MX[:,k]) for k in range(3)],-1)       # SF=먼 끝에서 잰 거리
REL,LAGM,FALL,OPEN=.30,.026,.56,.44                                                              # 먼 끝이 풀리는 때, 1 m 마다 늦는 초, 떨어지는 초, 벌어지는 초
tland=lambda l:REL+l*LAGM+FALL*.80                                                                # 길의 자리 l(먼 끝에서)이 바닥에 닿는 때
half=lambda l,t:HEAVE((t-tland(l)-.03)/OPEN)                                                      # 두 쪽으로 벌어진 정도
BENDK=np.exp(-.5*(np.arange(-18,19)/6.)**2); BENDK/=BENDK.sum()
PATHB=Path(MX[:len(MID)+20,:2],box=(-3,20,-1,16)); PATHC=Path(A0[:,:2],box=(-3,20,-1,16))
def wide(l,t): x=np.maximum(t-tland(l)-.03-OPEN*.80,0); h=half(l,t); return 1.734*h-.12+.09*np.minimum(h*6,1)+(5.*x+26.*x*x)      # 열리기 전에는 경계 폭보다 넉넉히 닫아 둔다(다음 방의 점선이 비치지 않게)
# ================= 화면: 벽의 평면 → 차를 감싸는 호. u 0=보는 사람 왼쪽
NU=120; U=np.linspace(0,1,NU); WY=(10.95-10.2*U)-CA[1]; TB=25-183*U
EDGE=Keys((.96,-.1),(1.56,1.1,SOFT))                                                             # 도시 → 거리: 화면 속 그림이 바뀌는 선이 앞서가는 오른쪽 끝에서 왼쪽으로
SCR=.72; PULL=Keys((.36,0),(.74,.46,HEAVE))                                                       # 휘기 전에 벽에서 앞으로 나온다(그 뒤에서 벽이 바뀐다)
def curl(t):
    """화면의 자리(NU,2), 바뀐 정도(NU)"""
    WX=17.85-float(PULL(t))-CA[0]; RA_,TA=np.hypot(WX,WY),np.degrees(np.arctan2(WY,WX)); q=t-SCR-.26*(1-U); r=SOFT(np.clip(q/.62,0,1)); a=HEAVE(np.clip((q-.10)/1.12,0,1)); R_=RA_+(RAD-RA_)*r; th=np.radians(TA+(TB-TA)*a); return np.stack([CA[0]+R_*np.cos(th),CA[1]+R_*np.sin(th)],-1),r,a
# ================= 차: 왼쪽 안쪽 통로에서 들어와 회전대에 선다
RA=-1.46; WB=2.96; H1=225.; HEND=166.; T0,T1,DC,PW=1.32,2.08,10.5,2.3; TT=np.arange(int(SEC*480)+2)/480
def _path(H,g):
    """뒤축이 지나는 길. H=회전대에 섰을 때의 방향, g=-1 들어오는 차(뒤로 거슬러 셈) | 1 나가는 차"""
    x,y=CP+RA*np.array([math.cos(math.radians(H)),math.sin(math.radians(H))]); o=[]; ds=.01
    for i in range(1500): s=i*ds; h=math.radians(H-(34*float(S(2.2,8.,s)) if g<0 else 25*float(S(5.2,10.5,s)))); o.append((x,y,h)); x+=g*math.cos(h)*ds; y+=g*math.sin(h)*ds
    return np.array(o)
rem=lambda t:DC*(1-np.clip((np.asarray(t)-T0)/(T1-T0),0,1))**PW                                    # 회전대까지 남은(나가는 차는 지나온) 거리
BRK=spring(lambda t:np.where((t>T0)&(t<T1),(1-np.clip((t-T0)/(T1-T0),0,1))**(PW-2),0.)*(t<T1),SEC,15,.5); EN=lambda t:1-s1(SEC-.26,SEC-.05,t)
class Drive:
    """들어오는 차(g=-1)와, 거꾸로 넘길 때 앞을 보고 나가는 차(g=1)"""
    def __init__(s,H,g,turn):
        s.H,s.g,s.P=H,g,_path(H,g); s.x=np.arange(len(s.P))*.01; s.k=np.gradient(s.P[:,2],.01); s.turn=turn; q=[[s.ground(float(rem(t)),a) for t in TT] for a in(1.50,RA)]; f=lambda A:(lambda t:np.interp(t,TT,A)); s.hf,s.hr=f(q[0]),f(q[1]); s.bf,s.br=spring(s.hf,SEC,21,.42),spring(s.hr,SEC,21,.42)
    def at(s,q): return [float(np.interp(q,s.x,s.P[:,k])) for k in range(3)]
    def ground(s,q,ax):
        """회전대(높이 75 mm) 밖에서는 그만큼 낮다"""
        x,y,h=s.at(q); r=math.hypot(x+(ax-RA)*math.cos(h)-CP[0],y+(ax-RA)*math.sin(h)-CP[1]); return -.075*float(S(2.86,3.04,r))
    def steer(s,q): return s.g*math.atan(WB*float(np.interp(q,s.x,s.k)))
IN=Drive(H1,-1,Keys((1.90,0),(2.58,HEND-H1,HEAVE))); OUT_=Drive(H1-180,1,Keys((1.84,0),(2.64,HEND-H1+180,SOFT)))
RING0=-.4+pi*.6; RINGV=Keys((1.68,0),(2.30,1.,SOFT)); LEDK=Keys((.50,3.2),(2.20,2.9,SOFT))                                              # 고리의 길이 시작하는 방위, 바깥 고리가 채워진 정도
G={}
def dist(p,u):
    t=u*SEC; q=C_.hull(p); z=p[...,2]; x,y=q[...,0],q[...,1]; eye=C_.eye
    d,l=PATHB.near(p); fl=wide(l,t)-d                                                       # 바닥: 누운 길이 양옆으로 벌어진다
    dc,_=PATHC.near(q); ce=Keys((.92,-.3),(1.22,1.9,DROP),(1.72,17.,LIN))(t)-dc              # 천장: 길이 떨어져 나간 자리부터
    E=curl(t)[0][-1]; az=lambda a,b:np.arctan2(b-eye[1],a-eye[0]); aS=min(float(az(E[0],E[1]))+.02,math.radians(Keys((1.35,-40.),(2.25,-108.,SOFT))(t))) if t>SCR+.1 else 1.; ap=az(q[...,0],q[...,1]); w=(ap-aS)*np.hypot(q[...,0]-eye[0],q[...,1]-eye[1])      # 창 쪽: 지나가는 화면 뒤에서
    far=Keys((.74,-1.),(.96,12.5,LIN))(t)-y                                                  # 끝벽: 화면이 아직 벽을 덮고 있는 동안
    pas=Keys((1.0,-1.),(1.35,12.,LIN))(t)-(18.5-np.minimum(p[...,0],18.5))*.5-np.where(p[...,0]>18.2,1.,0.)
    # 창틀의 가장자리는 앞뒤 거리가 섞여 눈앞의 점처럼 적힌다: 통로 쪽(ap)이 아니면 창의 규칙을 따른다
    r=np.where(z<.13,fl,np.where(z>3.30,ce,np.where((x>16.6)&(y<11.45),far,np.where((y>11.45)&(ap>-.6),pas,w)))); return np.where(z<.13,np.where(p[...,0]>17.4,np.maximum(fl,far),r),r)
# ================= 준비
class Rig:
    """원래 물체의 점을 매 장 다시 놓는다(재질과 무늬는 그대로)"""
    def __init__(s,C,o,layer='A'):
        s.src=o; s.o=q=o.copy(); q.data=o.data.copy(); q.name='mo_rig_'+o.name; bpy.context.scene.collection.objects.link(q); q.hide_render=True; s.l=layer; s.on=False; C.clones.add(q); C.helpers.append(s); n=len(q.data.vertices); s.P0=get(q.data.vertices,'co',n,3,'f4').astype('f8')
    def set(s,P): s.on=True; s.o.data.vertices.foreach_set('co',P.astype('f4').ravel()); s.o.data.update()
def slide_rig(C,o,p):
    """길 p 를 따라 미끄러지게: 점마다 (길이, 옆, 위)"""
    g=Rig(C,o); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; i=np.concatenate([np.argmin(((g.P0[a:a+2000,None,:2]-p[None,:,:2])**2).sum(-1),1) for a in range(0,len(g.P0),2000)]); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.stack([-t[:,1],t[:,0],0*t[:,0]],-1); n/=np.linalg.norm(n,axis=1)[:,None]; v=g.P0-p[i]; g.s=L[i]+(v*t[i]).sum(1); g.d=(v*n[i]).sum(1); g.z=v[:,2]-(v*t[i]).sum(1)*t[i][:,2]; g.p,g.n,g.L=p,n,L; g.LL=L; return g
def slide(g,S_):
    s=np.minimum(g.s+S_,g.LL[-1]); f=lambda A:np.stack([np.interp(s,g.LL,A[:,k]) for k in range(3)],-1); P=f(g.p)+f(g.n)*g.d[:,None]; P[:,2]+=g.z; P[g.s+S_>g.LL[-1],0]+=.03; g.set(P)
def fluv(g,L,ph,rev=False):
    """관의 UV 를 흐름 재질에 맞춘다: u=길이(m), v=위상"""
    d=g.o.data.uv_layers[0].data; a=get(d,'uv',len(d),2,'f4'); m=getattr(g,'m',1); v=np.repeat(np.asarray(ph),len(a)//m); d.foreach_set('uv',np.stack([(1-a[:,1] if rev else a[:,1])*L,v],-1).astype('f4').ravel()); return g
SEC_H=np.array([(0,-.5),(.23,-.5),(.23,-.5),(.26,.35),(.26,.35),(.21,.5),(.21,.5),(0,.5),(0,.5),(0,-.5)])       # 길 반쪽의 단면 (옆 m, 두께의 몫). 모서리는 점을 겹쳐 날을 세운다
SEC_W=np.array([(-1,.35),(-.92,-.5),(-.92,-.5),(.92,-.5),(.92,-.5),(1,.35),(1,.35),(.8,.5),(.8,.5),(-.8,.5),(-.8,.5),(-1,.35)])
AX=np.array([-.655,.756]); NX=np.array([.756,.655]); SEAM=np.array([9.72,5.98]); HA,HB=4.77,2.91; CX,CY=9.9,5.7      # 덮개가 만나는 선: 길이 누울 자리
sink=lambda t:-1.80*float(Keys((0.02,0),(.78,1,HEAVE))(t)); GAP=Keys((.34,4.6),(.92,.0,HEAVE))
inside=lambda x,y,a=HA,b=HB:(np.abs(x-CX)/a)**4+(np.abs(y-CY)/b)**4<1
def setup(C):
    global C_; C_=C; G.clear(); F=C.F
    # ---- 도시 탁자
    no=('k1bar','k1ctl','k1fd','k1fl','k1hang','k1loop','k1rb'); tb=[o for o in C.find('k1','koti_rt','koti_rb',room=0) if o.name not in('k1','k1s') and not o.name.startswith(no)]; C.only(tb,'A'); C.act(tb,pos=sink); G['tab']=tb
    dig(C,bpy.data.objects['RB_floor'],'koti_floor'); dig(C,bpy.data.objects['B_OPEN2'],None)                    # 바닥과 그 밑의 층 판
    th=np.linspace(0,2*pi,160,endpoint=False); sg=lambda v:np.sign(v)*np.abs(v)**.5; G['rim']=np.stack([CX+(HA-.004)*sg(np.cos(th)),CY+(HB-.004)*sg(np.sin(th))],-1); pit=newmat('mo_pit','#17191c',.35); lin=M['koti_wdim']
    G['pit']=C.grid('mo_pit',2,160,pit,wrap=True,layer='A'); G['pitb']=C.grid('mo_pitb',2,160,M['koti_dk'],wrap=True,layer='A'); G['pitl']=tube1(C.tubes('mo_pitl',1,160,M['koti_t'],layer='A',light='glow')); G['lide']=[C.grid(f'mo_lid{k}',2,40,pit,layer='A') for k in(0,1)]; G['lidl']=C.tubes('mo_lidl',2,40,lin,layer='A',light='glow')
    # ---- 창가 선반의 축소 모형 줄, 안내대
    sh=[C.split('k1',where=(3.1,16.7,.5,1.45,None,.9),whole=True)]+C.find('k1ctl','co_','car_',room=0); C.only(sh,'A'); C.act(sh,pos=[(.12,0),(.82,-1.40,SINK)])
    cn=C.find('cons',room=0)+[bpy.data.objects['scr.011']]; C.only(cn,'A'); C.act(cn,pos=[(.30,0),(.86,-1.35,SINK)])
    # ---- 천장 길 넷과 줄
    P=[A0]+[spl(p,.10) for p in([(-.2,10.0,3.20),(3.6,9.2,3.20),(7.0,6.4,3.16),(10.2,6.6,3.12),(13.2,8.6,3.10),(17.85,9.2,3.05)],[(1.2,.8,3.08),(4.0,3.2,3.04),(7.6,4.2,2.72),(11.2,6.2,2.72),(14.2,6.2,2.92),(17.85,5.6,3.04)],[(-.2,8.6,3.30),(3.0,6.6,3.32),(6.8,3.0,3.28),(11.0,1.6,3.24),(17.85,1.2,3.16)])]
    G['slide']=[(slide_rig(C,o,P[i]),i) for i in(1,2,3) for o in C.find(f'k1rb{i}',room=0)]; G['rb0']=C.find('k1rb0',room=0); G['loop']=C.find('k1loop',room=0); C.only(G['rb0']+G['loop']+[g.src for g,_ in G['slide']],'A')
    v=np.linspace(-.4,2*pi*.88,90); G['lp']=np.stack([10.1+1.75*np.cos(v),5.8+1.35*np.sin(v),2.62+.30*np.linspace(0,1,90)],-1); hg=C.pieces('k1hang'); C.only(hg,'A')
    def when(c):
        D=[np.hypot(p[:,0]-c[0],p[:,1]-c[1]) for p in P+[G['lp']]]; k=int(np.argmin([d.min() for d in D]))
        return float(np.interp(D[0].argmin()/len(A0),[0,1],[LA,0]))*LAGM+REL-.06 if k==0 else .16+.05*k if k<4 else .44
    C.act(hg,pos=[(0,0),(.26,.95,HEAVE)],each=True,lag=when); print('줄',len(hg),'탁자',len(tb),'선반',len(sh))
    white=M['koti_wh'].copy(); white.name='mo_lane'; N,p_=NT(white.node_tree),white.node_tree.nodes['Principled BSDF']; z=M['koti_wdim'].node_tree.nodes['Principled BSDF']; p_.inputs['Emission Color'].default_value=z.inputs['Emission Color'].default_value; G['we']=float(z.inputs['Emission Strength'].default_value); white.node_tree.links.new(N.math('MULTIPLY',C.knob(N,'lane',0.),N.n('ShaderNodeAttribute',{'attribute_type':'GEOMETRY','attribute_name':'q'}).outputs['Fac']),p_.inputs['Emission Strength'])
    G['road']=[C.grid(f'mo_road{h}',NP,len(SEC_H),white,layer='A') for h in(0,1)]; [flat_(g) for g in G['road']]
    G['rl']=[(fluv(C.tubes(f'mo_rl_{m}',2,NP,M[m],seg=6,layer='A',light='glow'),LA,(0.,.618),rv),d) for m,d,rv in(('koti_ft',(-.17,-.06),False),('koti_fa',(.06,.17),True))]
    # ---- 고리 도로 → 빛고리
    bd=M['koti_wh'].copy(); bd.name='mo_loop'; N,p_=NT(bd.node_tree),bd.node_tree.nodes['Principled BSDF']; b=p_.inputs['Base Color']; c0=b.links[0].from_socket if b.links else tuple(b.default_value); dk=tuple(M['koti_dk'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value); bd.node_tree.links.new(N.mix(C.knob(N,'loopk',0.),c0,dk),b); LLP=float(np.linalg.norm(np.diff(G['lp'],axis=0),axis=1).sum())
    G['ring']=flat_(C.grid('mo_ring',181,len(SEC_W),bd)); G['r1']=fluv(tube1(C.tubes('mo_r1',1,181,M['koti_ft'],seg=6,light='glow')),LLP,(0.,)); G['r3']=fluv(tube1(C.tubes('mo_r3',1,181,M['koti_fa'],seg=6,light='glow')),LLP,(0.,),True); G['r2']=C.grid('mo_r2',181,2,M['koti_w'],light='glow')
    nr=lambda c:np.hypot(c[:,0]-27.3,c[:,1]-6.75); hal=C.find('k2halo',room=1)+[C.split('k2s',name='mo_halo_b',where=lambda c:(nr(c)<3.3)&(c[:,2]>2.9),mat='koti_dk',whole=True)]; rod=C.split('k2s',name='mo_halo_r',where=lambda c:(nr(c)<3.3)&(c[:,2]>2.9),whole=True); G['halo']=hal; C.only(hal+[rod],'B'); C.act([rod],pos=[(1.75,.50),(2.15,0,HEAVE)])
    # 바깥 고리는 흐르는 점선에서 다음 방의 이어진 빛과 그 위의 검은 틀로: 한 바퀴 돌며 채워진다(값 ringv 0..1. 점선은 그만큼 걷힌다)
    G['teal']=[o for o in C.find('k2halo',room=1) if any(q and q.name=='koti_t' for q in o.data.materials)]+[o for o in hal if o.name.startswith('mo_halo_b')]; e1,e2=((C.F.to_3x3()@Vector((math.cos(q),math.sin(q),0)))[:] for q in(RING0,RING0+pi/2)); wc=(C.F@Vector((27.3,6.75,0)))[:]
    for m,op in [(m,'LESS_THAN') for m in C.own(G['teal']).values()]+[(m,'GREATER_THAN') for m in C.own([G['r1'].o]).values()]:
        T=m.node_tree; N=NT(T); i,src=surf_in(T); q=N.n('ShaderNodeVectorMath',{'operation':'SUBTRACT'},i0=N.n('ShaderNodeNewGeometry').outputs['Position'],i1=wc).outputs[0]; dt=lambda e:N.n('ShaderNodeVectorMath',{'operation':'DOT_PRODUCT'},i0=q,i1=e).outputs['Value']; a=N.math('FRACT',N.math('ADD',N.math('DIVIDE',N.math('ARCTAN2',dt(e2),dt(e1)),2*pi),1.)); T.links.new(N.n('ShaderNodeMixShader',i0=N.math(op,a,C.knob(N,'ringv',2.)),i1=N.n('ShaderNodeBsdfTransparent').outputs[0],i2=src).outputs[0],i)
    print('바깥 고리',len(G['teal']))
    # ---- 천장의 흰 격자: 두 방의 검은 천장은 같으므로, 격자 살이 천장 속에서 빛고리 둘레부터 바깥으로 차례로 내려온다
    lat=C.pieces(C.find('k2grid',room=1)[0]) if C.find('k2grid',room=1) else []; bar=C.find('k2bar',room=1); wave=lambda c:.028*(abs(c[1]-6.75) if abs(c[0]-27.0)<.1 else abs(c[0]-27.3)); C.act(lat,pos=[(1.02,.26),(1.42,0,HEAVE)],each=True,lag=wave); C.act(bar,pos=[(1.16,.27),(1.60,0,HEAVE)]); C.dup(lat+bar); print('천장 격자',len(lat),len(bar))
    # ---- 화면
    lm=newmat('mo_led','#050505',.28); N,p_=NT(lm.node_tree),lm.node_tree.nodes['Principled BSDF']; uv=N.n('ShaderNodeUVMap').outputs[0]; tx=[]
    for f in('koti_city.jpg','koti_drive.jpg'): t=N.n('ShaderNodeTexImage',Vector=uv); t.image=bpy.data.images.load(I.TX+f,check_existing=True); tx.append(t.outputs[0])
    lm.node_tree.links.new(N.mix(N.n('ShaderNodeAttribute',{'attribute_type':'GEOMETRY','attribute_name':'q'}).outputs['Fac'],*tx),p_.inputs['Emission Color']); lm.node_tree.links.new(C.knob(N,'ledk',3.05),p_.inputs['Emission Strength'])                       # 도시 화면 3.2 → 거리 화면 2.9 (두 방의 원래 밝기)
    G['led']=C.grid('mo_ledg',2,NU,lm,light='glow'); G['back']=C.grid('mo_ledb',NU,4,M['koti_dk'],wrap=True); flat_(G['back']); G['fr']=C.tubes('mo_ledf',2,NU,M['koti_dk']); G['ft']=tube1(C.tubes('mo_ledt',1,NU,M['koti_t'],light='glow')); G['city']=[bpy.data.objects['led_koti_city']]; C.only(G['city'],'A')
    ar=C.find('led_arc','k2fr','k2ft',room=1)+[C.split('k2',name='mo_arcb',where=lambda c:np.abs(np.hypot(c[:,0]-28.2,c[:,1]-5.9)-RAD-.09)<.13,whole=True)]; G['arc']=ar; C.only(ar,'B'); print('호',len(ar),'고리',len(hal))
    ch=[o for o in C.objs(34.6,36.2,['ch_','car_w']) if o.name not in I.ANIM]+C.find('k2wl',room=1)+[C.split('k2',name='mo_wl',where=(35.5,35.7,8.9,11.0,None,None),whole=True)]; C.act(ch,pos=[(1.12,(1.05,0,0)),(1.66,(0,0,0),HEAVE)]); print('끝벽 부품',len(ch))          # 벽에 걸린 실험차 부품은 화면이 비켜난 뒤에 앞으로 나온다
    # ---- 차
    car=[o for o in C.objs(24,31,['car_']) if o.name in I.ANIM]; w=[o for o in car if o.name.startswith('car_w')]; c0=TR((27.3,6.75,.097))@Matrix.Rotation(math.radians(HEND),4,'Z'); G['c0']=c0; G['body']=[o for o in car if o not in w]; G['wh']=[]
    for o in w: k=c0.inverted()@Vector(C.center(o)); G['wh'].append((o,1.50 if k.x>0 else RA,math.copysign(.86 if k.x>0 else .875,k.y))); 
    assert len(w)==4; C.dup(car)
def tube1(g): g.c=2; return g                                                                    # 한 가닥짜리 관(점 배열의 차원을 엔진이 그대로 받게 한다)
def dig(C,o,mt):
    """o 에 탁자 모양의 구멍을 낸다: 값 ha·hb=구멍의 반폭, gap=덮개 두 쪽 사이의 반폭(0 이면 닫힘)"""
    A_=C.inv@o.matrix_world
    for m in C.own([o],mt).values():
        T=m.node_tree; N=NT(T); X=N.math; i,src=surf_in(T); q=N.n('ShaderNodeTexCoord').outputs['Object']; had=any(n.type=='GROUP' and n.node_tree and n.node_tree.name.startswith('Haze') for n in T.nodes)
        x,y=(X('ADD',N.n('ShaderNodeVectorMath',{'operation':'DOT_PRODUCT'},i0=q,i1=tuple(A_[k][:3])).outputs['Value'],A_[k][3]) for k in(0,1)); pw=lambda v,c,k:X('POWER',X('ABSOLUTE',X('DIVIDE',X('SUBTRACT',v,c),C.knob(N,k,1e-3))),4.)
        s_=X('ADD',X('MULTIPLY',X('SUBTRACT',x,SEAM[0]),NX[0]),X('MULTIPLY',X('SUBTRACT',y,SEAM[1]),NX[1])); a=X('SUBTRACT',1.,X('MULTIPLY',X('LESS_THAN',X('ADD',pw(x,CX,'ha'),pw(y,CY,'hb')),1.),X('LESS_THAN',X('ABSOLUTE',s_),C.knob(N,'gap',0.))))
        T.links.new(N.n('ShaderNodeMixShader',i0=a,i1=N.n('ShaderNodeBsdfTransparent').outputs[0],i2=src).outputs[0],i); had and aov(T,a)
def flat_(g): g.o.data.polygons.foreach_set('use_smooth',np.zeros(len(g.o.data.polygons),bool)); return g
def frames(P):
    t=np.gradient(P,axis=0); t/=np.maximum(np.linalg.norm(t,axis=1),1e-9)[:,None]; n=np.stack([-t[:,1],t[:,0],0*t[:,0]],-1); n/=np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None]; return t,n,np.cross(t,n)
def pose(C,u):
    t=C.t
    # 구덩이와 덮개
    dn=-sink(t); ins=.56-.56*float(S(0,.27,dn)); g=float(GAP(t))
    if g>.004:
        C.turn(ha=HA-ins,hb=HB-ins,gap=g); r=G['rim']; G['pit'].set(np.stack([np.c_[r,np.full(160,-.0)],np.c_[r,np.full(160,-1.95)]])); G['pitb'].set(np.stack([np.c_[r,np.full(160,-1.94)],np.broadcast_to((CX,CY,-1.94),(160,3))])); rr=np.array([CX,CY])+(r-np.array([CX,CY]))*.997; G['pitl'].set(np.c_[rr,np.full(160,-.16)][None],.014)
        LN=[]
        for k,sd in((0,-1),(1,1)):
            v=np.linspace(-6,6,1201)[:,None]*AX+SEAM+sd*g*NX; ok=inside(v[:,0],v[:,1],HA-.01,HB-.01)
            if ok.sum()<3: G['lide'][k].set(None); LN.append(np.broadcast_to((CX,CY,-1.9),(40,3))); continue
            v=v[ok]; v=v[np.linspace(0,len(v)-1,40).astype(int)]; G['lide'][k].set(np.stack([np.c_[v,np.full(40,.0195)],np.c_[v,np.full(40,-.42)]])); LN.append(np.c_[v+sd*.012*NX,np.full(40,.021)])
        G['lidl'].set(np.stack(LN),.011*float(S(4.5,3.6,g)))
    # 벽 화면 속으로 빠져나가는 길 셋
    for r,i in G['slide']:
        q=float(np.clip((t-.10-.07*{3:0,1:1,2:2}[i])/.92,0,1)); C.show(r.src,False)
        if q<1: slide(r,(r.LL[-1]+.6)*q**2.3)
        else: r.on=False
    # 내려와 눕는 길
    if t>REL-.12:
        C.show(G['rb0'],False); q=t-REL-SF*LAGM; f=np.clip(q/FALL,0,1); xy=SOFT(np.clip((q+.06)/(FALL*1.15),0,1)); k=half(SF,t); th=.055*(1-.86*k); z=PA[:,2]+(PB[:,2]*0+.021+th/2-PA[:,2])*np.where(f<.8,(f/.8)**2,1+.0*f)+.10*np.sin(pi*np.clip((q+.12)/.24,0,1)); hop=.05*np.sin(pi*np.clip((q-FALL*.8)/.16,0,1))*(q>FALL*.8); z=np.convolve(np.pad(z+hop,18,'edge'),BENDK,'valid')           # 닿는 자리는 꺾이지 않고 둥글게 눕는다
        c=np.stack([PA[:,0]+(PB[:,0]-PA[:,0])*xy,PA[:,1]+(PB[:,1]-PA[:,1])*xy,z],-1); T_,n,b=frames(c); a=pi*SOFT(np.clip((q+.02)/(FALL*.80),0,1)); n1=n*np.cos(a)[:,None]+b*np.sin(a)[:,None]; b1=-n*np.sin(a)[:,None]+b*np.cos(a)[:,None]
        at=lambda d,h:c+n1*np.asarray(d)[:,None]+b1*np.asarray(h)[:,None]; em=np.repeat(k[:,None]**2,len(SEC_H),1)
        for g_,h in zip(G['road'],(-1,1)): d=SEC_H[:,0]; g_.set(np.stack([at(h*(dd*(1-k)+(1.734+dd/.26*.032)*k),zz*th) for dd,zz in SEC_H],1),q=em)
        C.turn(lane=G['we'])
        for g_,D in G['rl']: g_.set(np.stack([at(np.sign(d)*(abs(d)*(1-k)+1.75*k),-(th/2+.002)*np.ones(NP)) for d in D]),.012*np.clip(1-(k-.55)/.4,.02,1)[None].repeat(2,0))
    # 고리 도로 → 빛고리
    if t>.40 and t<SEC-.30:
        w=float(Keys((.46,0),(1.62,1,HEAVE))(t)); C.show(G['loop'],False); C.show(G['halo'],False); v=np.linspace(0,1,181); a0=-.4+(2*pi*.88+.4)*v; a1=RING0+2*pi*v; al=a0+(a1-a0)*w; cx,cy=10.1+(CP[0]-10.1)*w,5.8+(CP[1]-5.8)*w; rx,ry=1.75+.60*w,1.35+1.0*w; P=np.stack([cx+rx*np.cos(al),cy+ry*np.sin(al),(2.62+.30*v)*(1-w)+3.0465*w+.10*math.sin(pi*w)],-1); T_,n,b=frames(P); wd,th=.18*(1-w)+.0395*w,.055+.002*w
        if w>.999: n=np.stack([-np.cos(al),-np.sin(al),0*al],-1); b=np.broadcast_to((0,0,1.),n.shape)
        at=lambda d,h:P+n*d+b*h; G['ring'].set(np.stack([at(x*wd,z*th) for x,z in SEC_W],1)); hw=.008*(1-w)+.0275*w; G['r2'].set(np.stack([at(-hw,-th/2-.004),at(hw,-th/2-.004)],1)); C.turn(loopk=float(S(.5,1.,w)))
        s_=float(S(.35,1.,w)); d1=-.11*(1-s_)-.70*s_; e1=P+n*d1+b*(-th/2-.002); e1[:,2]+=(3.116-(3.0465-.0305))*s_; rv=float(RINGV(t)); C.turn(ringv=rv*1.0001); rv>0 and C.show(G['teal'],True); G['r1'].set(e1[None] if rv<.999 else None,.012-.001*s_); G['r3'].set((P+n*.11*(1-s_)+b*(-th/2-.002))[None],.012*(1-.95*float(S(.4,.9,w))))
    elif t<=.40: pass
    # 화면: 벽에서 떨어져 휘어 감싼다
    if t>.35 and t<SEC-.30:
        C.show(G['city'],False); C.show(G['arc'],False); xy,r,a=curl(t); d=np.gradient(xy,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.stack([d[:,1],-d[:,0]],-1); n=np.where((((CA-xy)*n).sum(1)<0)[:,None],-n,n); z0,z1=.42-.14*r,3.15+.13*r; col=lambda o,z:np.c_[xy+n*np.broadcast_to(o,(NU,))[:,None],z]
        C.turn(ledk=float(LEDK(t))); G['led'].set(np.stack([col(0,z0),col(0,z1)]),q=np.stack([S(-.06,.06,EDGE(t)-(1-U))]*2)); b0,b1=.37-.35*r,3.2+.16*r; G['back'].set(np.stack([col(-.02,b0),col(-.02,b1),col(-.05-.11*r,b1),col(-.05-.11*r,b0)],1)); G['fr'].set(np.stack([col(.03*r-.01,z0-.03),col(.03*r-.01,z1+.03)]),.008+.027*np.stack([r,r])); G['ft'].set(col(.05,np.full(NU,.05))[None],np.maximum(.012*S(.6,1,r),1e-4)[None])
    # 차
    if t<T0-.02: C.show(G['body']+[o for o,_,_ in G['wh']],False)
    else:
        v=OUT_ if C.back else IN; s=float(rem(t)); x,y,h=v.at(s); e=float(EN(t)); zf,zr=float(v.hf(t)),float(v.hr(t)); bf,br=float(v.bf(t))*e+zf*(1-e),float(v.br(t))*e+zr*(1-e); spin=TR((27.3,6.75,0))@Matrix.Rotation(math.radians(v.turn(t)),4,'Z')@TR((-27.3,-6.75,0)); ci=G['c0'].inverted()
        fr=lambda zr,zf:spin@TR((x+18,y,.097+zr))@Matrix.Rotation(h,4,'Z')@Matrix.Rotation(-math.atan2(zf-zr,WB),4,'Y')@TR((-RA,0,0)); W=fr(zr,zf); C.move(G['body'],fr(br,bf)@TR((0,0,.5))@Matrix.Rotation(-v.g*.020*float(BRK(t))*e,4,'Y')@TR((0,0,-.5))@ci); st=.16*s1(1.94,2.54,t)+v.steer(s)*(1-s1(T1-.25,T1,t))
        for o,ax,ay in G['wh']: J=TR((ax,ay,.385)); C.move([o],W@J@Matrix.Rotation(st if ax>0 else 0.,4,'Z')@Matrix.Rotation(v.g*s/.383,4,'Y')@Matrix.Rotation(-.16 if ax>0 else 0.,4,'Z')@J.inverted()@ci)
