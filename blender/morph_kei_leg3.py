"""순환경제(KEI_3) → 환경평가(KEI_4): 다 쓴 병이 화분이 되고, 그 화분의 어린나무를 옮겨 심자 숲이 번진다
띠가 돌며 병이 목부터 눌려 내려앉아 화분으로 벌어지고 그 속에서 어린나무가 올라온다. 로봇이 화분 하나를 들어 고리 가운데에 옮겨 심고 몸을 접어 내려간다
→ 심은 자리에서 땅이 차올라 띠를 넘고, 띠 위의 화분은 그 땅에 묻혀 나무만 남아 숲이 된다 → 둥근 띠의 참나무 살이 둘레를 따라 미끄러져 네모난 모형의 나무 테로 맞물린다
→ 바닥의 동심원 상감이 밀려나며 등고선으로 휘고, 그 선이 지나간 안쪽부터 마루가 깔린다. 벽의 둥근 순환 화면은 테가 넓어지며 숲과 유리 지도를 보여 준다
  python morph2.py morph_kei_leg3 strip"""
from morph2 import *
import inst_kei as KI
from morph_kiep_edge import mend,clean
K='KEI'; I0=3; SEC=2.56; OFF=(17.,0.); SOFT_EDGE=.06; pi=math.pi
CA=np.array([60.6,6.0]); CB=np.array([60.4,6.6]); LX,LY=8.4,4.532; WC=(68.6,5.9,1.6)              # 고리 가운데, 모형 가운데, 벽의 둥근 화면(앞 방 좌표)
SWAP=2.40                                                                                         # 새로 만든 땅과 테를 진짜 모형으로 바꿔 끼우는 때(모양이 이미 같다)
clock=lambda C,u:(0.,min((u-1)*SEC,0.))
# ================= 둘레: 원 → 네모
SQ=Keys((1.02,0),(1.86,1,bez(.42,.34)))
def dims(t): f=float(SQ(t)); return CA+(CB-CA)*f,3.0+(LX/2-3.0)*f,3.0+(LY/2-3.0)*f,2+400*f**7 if f<1 else 400.
def outline(t,m,off=0.,ph=0.,grow=0.):
    """둘레를 길이로 고르게 나눈 m 점과 바깥 방향. 첫 점은 +x 쪽. off 는 바깥 방향으로, grow 는 반폭을 키워서"""
    c,A,B,n=dims(t); A,B=A+grow,B+grow; a=np.linspace(0,2*pi,2881); x,y=np.cos(a)/A,np.sin(a)/B; q=np.maximum(np.abs(x),np.abs(y)); r=1/(q*((np.abs(x)/q)**n+(np.abs(y)/q)**n)**(1/n)); P=np.stack([r*np.cos(a),r*np.sin(a)],-1); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; s=((np.arange(m)+ph)/m%1)*l[-1]; p=np.stack([np.interp(s,l,P[:,i]) for i in(0,1)],-1)
    g=np.stack([np.sign(p[:,0])*np.abs(p[:,0]/A)**(n-1)/A,np.sign(p[:,1])*np.abs(p[:,1]/B)**(n-1)/B],-1); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9); return p+g*off+c,g
# ================= 땅: 심은 자리에서 번진다. 모형의 마지막 자리 (x,y) → t 의 자리
RF=Keys((.60,.0),(1.12,.92,bez(.30,.75)),(1.62,1.50,bez(.20,.5)))                                   # 번진 끝(가운데 0, 둘레 1)
def place(x,y,t,ragged=True):
    c,A,B,n=dims(t); U,V=(x-CB[0])/(LX/2),(y-CB[1])/(LY/2); m=np.maximum(np.maximum(np.abs(U),np.abs(V)),1e-6); g=((np.abs(U)/m)**n+(np.abs(V)/m)**n)**(-1/n); r=float(RF(t)); r=r*(1+.10*rag(np.arctan2(V,U),2)*(1-s1(.8,1.2,r))) if ragged else r
    k=np.minimum(1,r/m); q=S(0,.30,r-m); return c[0]+A*U*g*k,c[1]+B*V*g*k,q,m
ZB=Keys((.60,.30),(1.10,.585,SOFT))                                                               # 아직 오르지 않은 땅의 높이: 띠 위에서는 띠보다 조금 위
SINK_=Keys((.72,0),(1.22,-.345,bez(.45,.45)))                                                      # 띠가 내려앉는다
def ffl(p):
    """바닥 등고선 상감의 식: 모형에서 번지는 거리"""
    x,y=p[...,0]+17.,p[...,1]; return np.hypot(np.maximum(np.abs(x-77.4)-LX/2+.3,0),np.maximum(np.abs(y-6.6)-LY/2+.3,0))+.28*np.sin(x*.9+y*.5)+.20*np.sin(y*1.7-x*.6)
def fce(p):
    """천장 등고선 판의 식(가운데 .95, 가장자리 0 아래)"""
    gx,gy=(p[...,0]+17.-69.5)/16.8,(p[...,1]-.4)/10.8; B=lambda u,v,a,b:np.exp(-((gx-u)/a)**2-((gy-v)/b)**2); return .95*B(.44,.50,.22,.30)+.8*B(.78,.66,.14,.26)+.62*B(.14,.72,.12,.22)+.5*B(.70,.12,.13,.16)+.35*B(.2,.15,.12,.14)+.05*np.sin(gx*17+gy*5)+.05*np.cos(gy*13-gx*8)-1.2*np.maximum(np.maximum(-gx,gx-1),0)-1.2*np.maximum(np.maximum(-gy,gy-1),0)
def contour(p,t):
    """처음에는 테에서 잰 거리, 갈수록 등고선: 떨어진 자리에서 따로 시작하지 않게"""
    f=ffl(p); c,A,B,n=dims(t); e=1-s1(1.45,1.95,t); return f if e<=0 else f*(1-e)+((lambda a,b,m:(m*((a/m)**min(n,8.)+(b/m)**min(n,8.))**(1/min(n,8.))-1))(np.abs(p[...,0]-c[0])/A,np.abs(p[...,1]-c[1])/B,np.maximum(np.maximum(np.abs(p[...,0]-c[0])/A,np.abs(p[...,1]-c[1])/B),1e-6))*2.8-.35)*e
RG=Keys((1.10,-.6),(1.62,2.4,bez(.40,.8)),(2.32,11.5,bez(.25,.5)))                                 # 바닥 경계
RC=Keys((1.05,1.12),(1.75,.10,bez(.45,.7)),(2.26,-1.4,bez(.25,.5)))                                 # 천장 경계(식의 값)
RW=Keys((1.12,1.20),(2.28,9.2,bez(.55,.5)))
WX=Keys((1.30,70.),(2.12,49.,SOFT))                                                       # 벽의 둥근 테
def foot(p,t,e=.10):
    c,A,B,n=dims(t); a,b=np.abs(p[...,0]-c[0])/(A+e),np.abs(p[...,1]-c[1])/(B+e); q=np.maximum(np.maximum(a,b),1e-6); return q*((a/q)**n+(b/q)**n)**(1/n)<1
def side(p,t):
    q=C_.hull(p); z=q[...,2]; fl=float(RG(t))-contour(q,t)-.35*np.maximum(z-.1,0); w=float(RW(t)); wa=w-np.hypot(q[...,1]-WC[1],q[...,2]-WC[2]); ce=3.2*(fce(q)-float(RC(t)))
    d=np.where((z>2.62)&(q[...,0]<68.2),ce,np.where(q[...,0]>66.0,wa if w>1.21 else -9.+0*wa,fl)); d=np.where((q[...,0]>66.0)&(z<.05),np.maximum(fl,wa if w>1.21 else -9.),d)
    d=np.where((q[...,1]<.9)&(z>.05),(q[...,0]-float(WX(t)))*1.,d)                                                    # 창 쪽은 안쪽 끝에서 앞으로 곧게 지나간다: 기둥이 조각나지 않게
    if t>2.33: d=d*0+9.
    k=soft(d,SOFT_EDGE); m=d>0; y=clean(m); return np.where(y==m,k,y.astype('f4'))
def front(p,u,l,pa):
    t=u*SEC; e=C_.eye; pa,da,oa=mend(pa,e); k=side(pa,t); own=foot(pa,t)&(pa[...,2]>.03)&(pa[...,2]<1.75); k=np.where(own,s1(1.88,2.36,t),k); hall=(pa[...,1]>11.42)&(pa[...,0]<67.6)&(pa[...,2]<3.4); return np.where(hall,s1(1.35,2.30,t),k)      # 통로는 두 방이 같다: 빛만 옮긴다
def layers(u): t=u*SEC; return 'A' if t<1.06 else 'B' if t>=SWAP else 'AB'
# ================= 로봇: 손끝 자리와 집게 → 마디의 자세(inst_kei.robot 과 같은 식)
RX_=lambda a:Matrix.Rotation(-a,4,'X'); RZ=lambda a:Matrix.Rotation(a,4,'Z')
def fk(b,p,op,yaw=None,s=1.32):
    x,y,z=b; dx,dy=p[0]-x,p[1]-y; G=TR((x,y,z))@RZ((math.atan2(dy,dx) if yaw is None else yaw)-pi/2)@Matrix.Scale(s,4); r1,r2=KI.RL1,KI.RL2; fy,fz=math.hypot(dx,dy)/s-.06,(p[2]-z)/s+KI.RG-.52; D=min(math.hypot(fy,fz),r1+r2-.002); q1=math.atan2(fy,fz)-math.acos(max(-1,min(1,(r1**2+D*D-r2**2)/(2*r1*D)))); ey,ez=r1*math.sin(q1),r1*math.cos(q1); q2=math.atan2(fy-ey,fz-ez); A=G@TR((0,.06,.52)); W=A@TR((0,ey+r2*math.sin(q2),ez+r2*math.cos(q2)))@RX_(pi); return [G,A@RX_(q1),A@TR((0,ey,ez))@RX_(q2),W,W@TR((op/s,0,0)),W@TR((-op/s,0,0))]
O_=lambda a,r,z=0.:Vector((CA[0]+r*math.cos(a),CA[1]+r*math.sin(a),z)); BP,BQ,SLOT,BR,BZ=KI.BP,KI.BQ,KI.SLOT,KI.BR,KI.BZ
BASE=[(*O_(1.45,1.18)[:2],.32),(*O_(2.75,1.18)[:2],.32),(*O_(4.35,1.18)[:2],.32)]
REST=[O_(BP,BR,BZ+.200*KI.BS)+Vector((0,0,.30)),O_(BQ,BR,BZ+.165)+Vector((0,0,.26)),O_(4.42,2.45,1.42)]; GRIP=[.062,.060,.05]
PSI=Keys((.24,0),(1.06,26,bez(.35,.45)))                                                             # 띠가 도는 각(도)
A1=BQ+SLOT                                                                                         # 옮겨 심을 화분
DROPZ=.40                                                                                          # 가운데 화단 위
def hand1(t):
    """가운데 로봇: 집어 → 들어 → 제 몸 둘레로 돌려 → 가운데에 내려놓고 → 손을 뗀다. (손끝, 집게, 화분이 손에 있는가)"""
    p0=O_(A1,BR,BZ+.165); c=np.array(BASE[1][:2]); a0=math.atan2(p0.y-c[1],p0.x-c[0]); a1=math.atan2(CA[1]-c[1],CA[0]-c[0]); a1=a0+(a1-a0)%(2*pi); w=float(Keys((.27,0),(.64,1,SOFT))(t)); a=a0+(a1-a0)*w; r=math.hypot(p0.x-c[0],p0.y-c[1])*(1-w)+1.18*w
    z=float(Keys((.20,0),(.37,.42,SOFT),(.52,.42),(.70,DROPZ-BZ,bez(.45,.4)),(.92,.55,SOFT))(t)); q=float(Keys((.0,0),(.20,1,SOFT))(t)); p=Vector((c[0]+r*math.cos(a),c[1]+r*math.sin(a),BZ+.165+z)); p=REST[1].lerp(p,q); return p,.060+.0385*s1(.12,.20,t)*(1-s1(.70,.76,t)),.20<t<.71,a-a0
# ================= 병 → 화분: 목이 몸속으로 눌려 들어가며 화분의 안벽이 된다
s_=KI.BS; PB_=np.array([(.001,0),(.030,0),(.034,.008),(.034,.05),(.031,.06),(.034,.07),(.034,.125),(.028,.155),(.014,.185),(.013,.205),(.0155,.2051),(.0155,.223),(.001,.223)])*s_
PP_=np.array([(.001,0),(.094,0),(.100,.006),(.109,.06),(.112,.08),(.115,.10),(.126,.150),(.145,.158),(.145,.192),(.128,.197),(.124,.190),(.095,.03),(.001,.026)])
PROF=np.linspace(0,1,13); NR_=49; FB=np.stack([np.interp(np.linspace(0,1,NR_),PROF,PB_[:,i]) for i in(0,1)],-1); FP=np.stack([np.interp(np.linspace(0,1,NR_),PROF,PP_[:,i]) for i in(0,1)],-1); CAP=(np.linspace(0,1,NR_)>.80)*1.
def follow_(C,o,name=None,layer='AB',room=1):
    """원본과 같은 사본(매 장 점을 다시 쓴다). 앞 방 좌표의 점과 함께"""
    q=o.copy(); q.data=o.data.copy(); q.name='mo_w_'+o.name; bpy.context.scene.collection.objects.link(q); C.clones.add(q); q.hide_render=True; h=Put(); h.o,h.l,h.on=q,layer,True; C.helpers.append(h); q.matrix_world=C.F; X=np.array(C.inv@o.matrix_world); v=get(q.data.vertices,'co',len(q.data.vertices),3,'f4').astype('f8')@X[:3,:3].T+X[:3,3]-np.array([17.*room,0,0]); return q,v
def put(q,P): q.data.vertices.foreach_set('co',np.asarray(P,'f4').ravel()); q.data.update()
def vis_labels(me):
    n=len(me.vertices); e=get(me.edges,'vertices',len(me.edges),2,'i4'); l=np.arange(n)
    while True:
        a,b=l[e[:,0]],l[e[:,1]]; m=a!=b
        if not m.any(): return np.unique(l,return_inverse=True)[1]
        np.minimum.at(l,np.maximum(a[m],b[m]),np.minimum(a[m],b[m]))
        while (l[l]!=l).any(): l=l[l]
def setup(C):
    global C_; C_=C; D=bpy.data.objects; ra=lambda c:np.hypot(c[:,0]-CA[0],c[:,1]-CA[1]); fr=lambda *n:C.find(*n,room=0)
    # ---- 앞 방: 고리를 뗀다
    C.hoop0=C.split('r4s','mo_hoop0',where=lambda c:(ra(c)>2.985)&(ra(c)<3.07)&(c[:,2]>.7)&(c[:,2]<1.0),mat='kei_steel'); belt=[C.split('r4s','mo_belt',where=lambda c:(ra(c)<3.07)&(c[:,2]>.1)&(c[:,2]<1.0)&~((ra(c)<.5)&(c[:,2]<.4))&~((ra(c)>2.88)&(c[:,2]<.785)&(ra(c)<2.96)))]; gun=C.split('r4s','mo_gun',where=lambda c:(ra(c)<3.07)&(ra(c)>2.8)&(c[:,2]>.05)&(c[:,2]<.8)); low=C.split('r4s','mo_low',where=lambda c:(ra(c)<3.07)&(ra(c)>2.2)&(c[:,2]<.12)&(c[:,2]>.03))
    slat=C.split('r4','mo_slat0',where=lambda c:(ra(c)<3.05)&(ra(c)>2.85)&(c[:,2]<.8)&(c[:,2]>.1)); led=[C.split('r4g','mo_led0',where=lambda c:(ra(c)<3.05)&(ra(c)>2.8)&(c[:,2]<.8)),C.split('r4g','mo_ledi',where=lambda c:(ra(c)<2.4)&(c[:,2]<.8))]
    inl=[C.split('r4s','mo_inl',where=lambda c:(ra(c)>3.45)&(ra(c)<4.7)&(c[:,2]<.03),mat='kei_brass'),C.split('r4g','mo_inlg',where=lambda c:(ra(c)>4.2)&(ra(c)<4.4)&(c[:,2]<.04))]; C.band=[C.split('r4s','mo_band',where=lambda c:(ra(c)>3.45)&(ra(c)<4.1)&(c[:,2]<.03))]
    gate=fr('kei_gate'); mach=fr('kei_mach','kei_flk','kei_tray'); ped=fr('kei_ped'); C.rob=[[o for o in fr(f'kei_rob{i}') if '_l' in o.name] for i in range(3)]; C.robb=[[o for o in fr(f'kei_rob{i}') if '_l' not in o.name] for i in range(3)]
    ix_=('_l0','_l1','_l2','_l3','_l4','_l5'); C.rob=[sorted(q,key=lambda o:next(i for i,k in enumerate(ix_) if k in o.name)) for q in C.rob]; print('로봇',[[o.name for o in q] for q in C.rob],len(ped),[o.name for o in gate+mach],flush=True)
    C.ped=[[min(ped,key=lambda o:np.hypot(*(C.center(o)[:2]-np.array(b[:2]))))]+C.robb[i] for i,b in enumerate(BASE)]
    fern=[o for o in bpy.data.objects if o.type=='EMPTY' and np.hypot(*(C.center(o)[:2]-CA))<.6]; plan=C.split('r4s','mo_plan',where=lambda c:(ra(c)<.5)&(c[:,2]<.4)); C.act(fern,size=[(.62,1),(.98,.02,SOFT)],show=(None,.98),each=True); C.act([plan],pos=[(.66,0),(.95,-.4,SINK)],show=(None,.95))
    down=lambda O,a,b,z,**k:C.act(O,pos=[(a,0),(b,z,bez(.42,.7))],show=(None,b),**k)
    for i,o in enumerate(sorted(gate,key=lambda o:C.center(o)[0])): down([o],.02+.03*(i//2),.62+.03*(i//2),-1.72)
    down(mach,.04,.56,-1.55); C.act(belt+[o for o in(led[1],) if o],pos=[(.72,0),(1.22,-.345,bez(.45,.45))],show=(None,1.40)); C.act([low],show=(None,1.0)); C.belt=belt
    C.hid0=[slat,gun,C.hoop0,led[0]]+inl; C.act(C.band,show=(None,None))
    C.puck=fr('kei_pucks'); C.act(C.puck,pos=[(.72,0),(1.22,-.345,bez(.45,.45))],rot=[(.24,0),(1.06,26,bez(.35,.45))],pivot=(CA[0],CA[1],0),show=(None,1.40)); C.hid0+=fr('kei_bt','kei_pt','kei_hero')
    # 천장: 모비우스 띠는 줄에 당겨져 천장에 납작하게 붙고, 양모 고리는 판 속으로 들어간다
    mob=fr('kei_mobius','kei_mobl'); C.mob=[]; [C.mob.append(follow_(C,o,layer='A',room=0)) for o in mob]; C.hid0+=mob; cab=C.split('r4s','mo_cab',where=lambda c:(np.abs(ra(c)-2.72)<.4)&(c[:,2]>2.0),mat='kei_steel'); C.act([cab],pos=[(.10,0),(.80,.95,SOFT)],show=(None,.80))
    felt=C.pieces('r4s','mo_felt',where=lambda c:(ra(c)>3.5)&(ra(c)<4.85)&(c[:,2]>2.85)&(c[:,2]<3.4),mat='kei_felt'); felt.sort(key=lambda o:np.ptp(C.bounds(o)[:,0]))
    for i,o in enumerate(felt): C.act([o],pos=[(.28+.055*i,0),(.86+.055*i,.40,HEAVE)],show=(None,.87+.055*i))
    # 창가의 원료 기둥이 바닥으로 들어간다
    col=lambda i:(lambda c:(np.abs(c[:,0]-(54.2+1.46*i))<.30)&(np.abs(c[:,1]-1.45)<.30)&(c[:,2]>.015)&(c[:,2]<2.58))
    for i in range(10): down([q for q in(C.split('r4s',f'mo_col{i}',where=col(i)),C.split('r4g',f'mo_colg{i}',where=col(i))) if q],.36+.045*(9-i),1.02+.045*(9-i),-2.62)
    # 벽의 둥근 화면: 테가 넓어진다
    wr=lambda c:(np.hypot(c[:,1]-5.9,c[:,2]-1.6)<1.34)&(c[:,0]>68.2); C.ring=[o for o in fr('kei_lx') if np.hypot(*(C.center(o)[1:]-np.array([5.9,1.6])))<.4]; print('테',[o.name for o in C.ring],flush=True); C.ring.sort(key=lambda o:np.ptp(C.bounds(o)[:,1])); C.act([C.ring[-1]],pos=[(.96,(0,0,0)),(1.14,(.32,0,0),SOFT)],show=(None,1.14)); C.rg=follow_(C,C.ring[0],room=0); C.hid0+=[C.ring[0]]          # 초록 빛 테는 벽 속으로, 쇠 테만 넓어진다
    # ---- 고리의 살, 속, 쇠 테, 빛: 본디 물건의 점을 둘레를 따라 옮긴다
    C.drum=[]
    for k,o in (('slat',slat),('gun',gun),('hoop',C.hoop0),('led',led[0])):
        q,v=follow_(C,o,room=0); dx,dy=v[:,0]-CA[0],v[:,1]-CA[1]; a=np.arctan2(dy,dx)%(2*pi); r=np.hypot(dx,dy)
        if k=='slat': i=np.round(a/(2*pi/220)).astype(int); b=i*2*pi/220; C.drum.append((q,k,i%220,dx*np.cos(b)+dy*np.sin(b)-3.,-dx*np.sin(b)+dy*np.cos(b),v[:,2]))
        else: C.drum.append((q,k,a/(2*pi),r-3.,None,v[:,2]))
    C.dim([C.drum[-1][0]],'kei_lg','green'); C.gun=C.grid('mo_gun1',2,240,M['kei_basalt'],wrap=True)
    # ---- 다음 방의 모형
    d1=lambda *n:C.find(*n,room=1); mod=lambda c:(np.abs(c[:,0]-77.4)<4.30)&(np.abs(c[:,1]-6.6)<2.36)
    C.base2=base=[C.split(n,'mo_base',where=lambda c:mod(c)&(c[:,2]<.62)&(c[:,2]>.015)) for n in('r5','r5g')]; land,sk,bld,wood=D['kei_land'],D['kei_lskirt'],D['kei_bld'],D['kei_wood']; C.base2=[base[0]]; C.dim([base[1]],'kei_lwarm','warm'); C.keep([base[1]]); C.warm=[base[1]]; C.late_=[land,sk,bld,wood]
    C.land,v=follow_(C,land); C.lv=v; X=v.reshape(604,1120,3); C.gx=X[0,:,0][::-1]; C.gy=X[:,0,1]; C.gz=X[:,::-1,2]; assert C.gx[1]>C.gx[0] and C.gy[1]>C.gy[0]
    C.sk,C.skv=follow_(C,sk); C.bld,C.bv=follow_(C,bld); L=vis_labels(C.bld.data); n=np.bincount(L); C.bc=np.stack([np.bincount(L,C.bv[:,i])/n for i in(0,1)],-1)[L]; C.wd,C.wv=follow_(C,wood); C.ws=get(C.wd.data.attributes['s'].data,'value',len(C.wv),1,'f4').copy()
    pole=C.pieces('r5s','mo_pole',where=lambda c:mod(c)&(c[:,2]>.60)&(c[:,2]<2.2),mat='kei_lac'); C.item=[o for o in d1('kei_road','kei_plan','kei_eco','k4_hab','kei_blade')]+pole; C.dup(C.item); C.keep(C.item); C.ic=[C.center(o)-np.array([17.,0,0]) for o in C.item]; print('모형 위의 것',len(C.item),flush=True)
    # 창가 화단: 기둥이 들어간 자리에서 풀이 자란다
    bedo=[o for o in d1('bed') if C.center(o)[1]<1.6 and C.bounds(o)[:,0].ptp()>8] if hasattr(np.ndarray,'ptp') else [o for o in d1('bed') if C.center(o)[1]<1.6 and np.ptp(C.bounds(o)[:,0])>8]; gr=[o for o in bpy.data.objects if o.type=='EMPTY' and 70.9<C.center(o)[0]<84.7 and .7<C.center(o)[1]<1.5]; C.dup(bedo+gr); lagx=lambda c:.62+.05*(84.6-c[0])*.6
    C.act(bedo,pos=[(.70,-.46),(1.20,0,HEAVE)],show=(.70,None)); C.act(gr,size=[(.36,.02),(.92,1,HEAVE)],each=True,lag=lagx,show=(.36,None)); C.act(gr,pos=[(.08,-.46),(.58,0,HEAVE)],each=True,lag=lagx)
    # 바닥 상감: 원 넷이 등고선 여섯으로
    fl=d1('kei_floorc'); C.floorc=fl; th=np.linspace(0,2*pi,361); rr=np.linspace(0,14,2801); ray=np.stack([CB[0]+rr[:,None]*np.cos(th),CB[1]+rr[:,None]*np.sin(th)],-1); f=ffl(ray); C.cont=[]
    for lv in(.75,1.15,1.55,1.95,2.35,2.75):
        i=np.argmax((f>lv)&(rr[:,None]>1.8),0); q=ray[i,np.arange(361)]; q=np.stack([np.clip(q[:,0],52.25,69.),np.clip(q[:,1],1.55,11.35),np.full(361,.021)],-1); C.cont.append(q)
    C.circ=[np.stack([CA[0]+r*np.cos(th),CA[1]+r*np.sin(th),np.full(361,.0215)],-1) for r in(3.53,4.309,4.01,4.63,4.64,4.65)]
    C.inb=C.tubes('mo_inb',5,361,M['kei_brass'],seg=6); gm=M['k4_floorl'] if 'k4_floorl' in M else M['kei_lg']; C.ing=C.tubes('mo_ing',2,361,M['kei_lg'],seg=6,light='glow'); C.ing2=C.tubes('mo_ing2',2,361,gm,seg=6,light='glow')
    C.keep([o for o in C.hid0+C.late_+C.floorc+C.base2 if o])
    # ---- 병과 화분, 어린나무
    m=M['kei_potm'].copy() if 'kei_potm' in M else bpy.data.materials['kei_potm'].copy(); m.name='mo_b2p'; N,p=nt(m); X_=N.math; at=lambda k:N.n('ShaderNodeAttribute',{'attribute_type':'GEOMETRY','attribute_name':k}).outputs['Fac']; q,cp=at('q'),at('cap'); T=m.node_tree
    b=p.inputs['Base Color']; x=b.links[0].from_socket if b.links else tuple(b.default_value); g=N.n('ShaderNodeMix',{'data_type':'RGBA'},i0=cp,i6=hexc('#46b57c'),i7=(.9,.9,.88,1)).outputs[2]; T.links.new(N.n('ShaderNodeMix',{'data_type':'RGBA'},i0=q,i6=g,i7=x).outputs[2],b); T.links.new(X_('MULTIPLY',X_('MULTIPLY',X_('SUBTRACT',1.,q),X_('SUBTRACT',1.,cp)),.86),p.inputs['Transmission Weight']); h=p.inputs['Roughness']; x=h.links[0].from_socket if h.links else h.default_value; T.links.new(N.n('ShaderNodeMix',{'data_type':'FLOAT'},i0=q,i2=.05,i3=x).outputs[0],h)
    C.bang=np.array([BP-j*SLOT for j in range(0,16)]); C.b2p=C.grid('mo_b2p',NR_,32,m,wrap=True,copies=16,attrs=('q','cap'),light='int'); C.pang=np.array([BQ+j*SLOT for j in range(1,12)]); potm=M.get('kei_potm') or bpy.data.materials['kei_potm']; C.pots=C.grid('mo_pots',NR_,32,potm,wrap=True,copies=11)
    pr=bpy.data.collections['k4_trees'].objects; C.sap=[]; r=np.random.default_rng(5)
    for i in range(27): o=pr[[0,1,2,3,4,5,6][i%7]].copy(); o.name=f'mo_sap{i}'; bpy.context.scene.collection.objects.link(o); C.clones.add(o); o.hide_render=True; h=Put(); h.o,h.l,h.on=o,'AB',True; C.helpers.append(h); C.sap.append((o,float(r.uniform(.40,.62)),float(r.uniform(0,6.28))))
    C.soil=C.grid('mo_soil',2,24,M['kei_soil'],wrap=True,copies=27)
def one(T,P,r): T.set(np.stack([P,P]),np.array([r,1e-5]))      # 한 가닥
def zf(C,x,y):
    i=np.clip((x-C.gx[0])/(C.gx[-1]-C.gx[0])*(len(C.gx)-1),0,len(C.gx)-1.001); j=np.clip((y-C.gy[0])/(C.gy[-1]-C.gy[0])*(len(C.gy)-1),0,len(C.gy)-1.001); a,b=i.astype(int),j.astype(int); i=i-a; j=j-b; Z=C.gz; return (Z[b,a]*(1-i)+Z[b,a+1]*i)*(1-j)+(Z[b+1,a]*(1-i)+Z[b+1,a+1]*i)*j
def lift(C,v,t,xy=None):
    """모형 위의 점들 v → t 의 자리. xy 를 주면 그 자리(건물 가운데)를 따라 통째로 옮긴다"""
    x,y=(v[:,0],v[:,1]) if xy is None else (xy[:,0],xy[:,1]); X,Y,q,m=place(x,y,t); g=zf(C,x,y); zb=float(ZB(t)); k=q if xy is not None else 1.; return np.stack([X+(v[:,0]-x)*k,Y+(v[:,1]-y)*k,zb+(g-zb)*q+(v[:,2]-g)*q],-1),q,m
def pose(C,u):
    t=C.t; end=t>=SWAP; C.show([o for o in C.hid0 if o],False); C.show(C.late_+C.floorc,end); c,A,B,n=dims(t); f=float(SQ(t)); sk=float(SINK_(t))
    # 땅
    on=t>.60 and not end; [setattr(h,'on',on) for h in C.helpers if h.o in(C.land,C.sk,C.bld,C.wd)]
    if on:
        P,_,_=lift(C,C.lv,t); put(C.land,P); P,q,_=lift(C,C.bv,t,C.bc); put(C.bld,P); P,q,m=lift(C,C.wv,t); C.wd.data.attributes['s'].data.foreach_set('value',(C.ws*S(.03,.36,float(RF(t))-m)).astype('f4')); put(C.wd,P)
        v=C.skv; x,y=v[:,0],v[:,1]; X,Y,q,m=place(x,y,t,False); g=zf(C,x,y); zb=float(ZB(t)); top=zb+(g-zb)*q; put(C.sk,np.stack([X,Y,np.where(v[:,2]<.601,np.minimum(.60,top-.001),top)],-1))
    vis=t>.75; cc=C.ic
    for o,p in zip(C.item,cc):
        X,Y,q,m=place(np.array([p[0]]),np.array([p[1]]),t); g=float(zf(C,np.array([p[0]]),np.array([p[1]]))[0]); zb=float(ZB(t)); k=float(S(.12,.42,float(RF(t))-m)[0]); w=Vector((p[0]+17,p[1],g)); C.show(o,vis and k>.01)
        if vis and k>.01 and not end: C.move([o],TR((float(X[0])-p[0],float(Y[0])-p[1],zb+(g-zb)*float(q[0])-g))@TR(w)@Matrix.Scale(k,4)@TR(-w))
    # 고리 → 네모 테
    new=t>.0 and not end; h=f
    C.turn(warm=s1(1.78,2.28,t),green=1-s1(1.35,1.95,t)); C.show(C.base2,t>=1.88); C.show(C.warm,t>=1.78); hs={h.o:h for h in C.helpers}
    for q,*_ in C.drum: hs[q].on=new; hs[q].l='AB' if t<1.88 else 'A'                                 # 네모로 닫힌 뒤에는 다음 방 겹에 진짜 테가 있다: 빛과 결이 함께 옮겨 간다
    C.gun.l='AB' if t<1.88 else 'A'; g_=t-.0; hs[C.rg[0]].on=new and t<2.05
    if hs[C.rg[0]].on: v=C.rg[1]; y,z=v[:,1]-WC[1],v[:,2]-WC[2]; r=np.hypot(y,z); w=float(RW(t)); k=(w+(r-1.2)*(1+.35*s1(1.2,3.,w)))/r; put(C.rg[0],np.stack([v[:,0]+.55*s1(4.3,5.3,w),WC[1]+y*k,WC[2]+z*k],-1))
    if new:
        m_=220; o_=.0575*f; p,g=outline(t,m_,0.,0.,.0025+o_); per=np.linalg.norm(np.diff(np.r_[p,p[:1]],axis=0),axis=1).sum(); ax=s1(.90,.97,f); g=g*(1-ax)+np.where(np.abs(g)>=np.abs(g[:,::-1]),np.sign(g),0.)*ax; T=np.stack([-g[:,1],g[:,0]],-1); wk=1+(per/m_/.032*1.02-1)*s1(.45,1.,f)+1.2*s1(.92,1.,f); e=float(Keys((.72,0),(1.28,1,SOFT))(t)); e1=float(Keys((.72,0),(1.30,1,SOFT))(t)); z0=.37*float(Keys((.80,0),(1.60,1,SOFT))(t)); q_=float(Keys((.95,0),(1.60,1,SOFT))(t)); c_,A_,B_,_n=dims(t); lim=np.array([A_+.0025+o_,B_+.0025+o_])
        for q,k,i,ro,ta,z in C.drum:
            if k=='slat':
                P=p[i]+g[i]*((ro-.0025)*(1+1.2*f))[:,None]+T[i]*(ta*wk)[:,None]; f>.88 and (P:=c_+np.clip(P-c_,-lim,lim)) is None; h_=(z-.13)/.62; put(q,np.concatenate([P,((.13+z0)*(1-h_)+(.75-.15*e1)*h_)[:,None]],1))
            else:
                off=ro if k!='led' else np.where(z>.4,ro-.075*e,ro-.10*q_); u_=(i*960).astype(int); P_=np.zeros((len(i),2)); 
                for lo in np.unique(off.round(4)): m=np.abs(off-lo)<6e-5; w_=outline(t,960,0.,0.,lo)[0]; w_=np.r_[w_,w_[:1]]; x=i[m]*960; a_=np.minimum(x.astype(int),959); P_[m]=w_[a_]*(1-x+a_)[:,None]+w_[a_+1]*(x-a_)[:,None]
                z_=.592+(z-.78)*(.013/.14)*1. if k=='hoop' else z
                zz=z*(1-e)+z_*e if k=='hoop' else z-.30*e1 if k=='gun' else np.where(z>.4,z-.252*e,z-.05*s1(.85,1.25,t)); put(q,np.concatenate([P_,zz[:,None]],1))
            hs[q].on=new and not(k=='hoop' and e>.999) and not(k=='gun' and t>.95)
        rim=lambda off,z:(lambda P:np.concatenate([P,np.full((240,1),z)],-1))(outline(t,240,0.,0.,off)[0]); ins=-.082-.33*q_; C.gun.set(np.stack([rim(ins,.10-.08*s1(.8,1.2,t)),rim(ins,.78-.28*e1)])) if t>.85 else C.gun.set(None)
        # 바닥 상감
        P=[]
        for i in range(6):
            a=.70+.10*i; k=float(Keys((a,0),(a+.95,1,bez(.42,.42)))(t)); P.append(blend(C.circ[i],C.cont[i],k))
        r=np.array([.009,.0085,.0072,.0088,.0072]); P=np.stack(P); C.inb.set(P[[0,2,3,4,5]],r); G=float(S(1.4,1.9,t)); one(C.ing,P[1]+[0,0,-.03*(G>.5)],.0088-.0018*G); one(C.ing2,P[1]+[0,0,-.03*(G<=.5)],.0088-.0018*G)
    else: [h.set(None) for h in(C.gun,C.inb,C.ing,C.ing2)]
    C.show(C.band,t<1.25); dn=float(SINK_(t))
    # 모비우스 띠: 위로 당겨지며 납작해진다
    k=float(Keys((.10,0),(.84,1,bez(.42,.42)))(t))
    for q,v in C.mob: C.show(q,t<.86); t<.86 and put(q,np.stack([v[:,0],v[:,1],2.63+(3.222-2.63)*k+(v[:,2]-2.63)*(1-.985*k)],-1))
    # 로봇
    a=[float(Keys((.03,0),(.60,1,bez(.42,.7)))(t)),float(Keys((.80,0),(1.16,1,bez(.42,.7)))(t)),float(Keys((.08,0),(.66,1,bez(.42,.7)))(t))]; gone=(.60,1.16,.66)
    for i in range(3):
        b=Vector(BASE[i]); yaw=None
        if i==1:
            p,op,held,wa=hand1(t); fo=O_(2.75,.42,1.05)
            if t>.76: p=p.lerp(Vector((BASE[1][0]+.35,BASE[1][1]-.35,1.75)),s1(.78,1.12,t))
        else: p,op=REST[i].copy(),GRIP[i]; d=(p-b); d.z=0; p=p.lerp(b+d*.55+Vector((0,0,1.15)),s1(.0,.42,t))
        s=Vector((0,0,-1.75*a[i])); F=fk(BASE[i],p,op); C.show(C.rob[i]+C.ped[i],t<gone[i]); C.move(C.ped[i],TR(s))
        if t<gone[i]:
            for o,G in zip(C.rob[i],F): o.matrix_world=C.F@TR(s)@G
    # 병 → 화분
    if t<1.5 and new:
        ps=math.radians(float(PSI(t))); ph=np.linspace(0,2*pi,32,endpoint=False); V=[];Q=[]; W=[]; ang=np.r_[C.bang,C.pang]+ps; rk=np.array([3.0])
        T0=.02+.026*np.arange(16); T0=T0[np.argsort(np.argsort(np.abs(np.arange(16)-3)))]                        # 앞쪽 병부터 차례로
        for i in range(27):
            k=1. if i>=16 else float(HEAVE(np.clip((t-T0[i])/.42,0,1))); pf=FB+(FP-FB)*k; pf=pf*np.array([1.,1-.05*pulse(t,T0[i]+.30,.3)]) if i<16 else pf; al=ang[i]; q=O_(al,BR,BZ+dn); w=0.
            if i==16:
                h1=hand1(t); q=h1[0]-Vector((0,0,.165)) if .20<t<.71 else q; q=Vector((CA[0],CA[1],DROPZ)) if t>=.71 else q
                if t<=.20: q=O_(C.pang[0],BR,BZ)
            V.append(np.stack([q[0]+pf[:,:1]*np.cos(ph),q[1]+pf[:,:1]*np.sin(ph),np.broadcast_to(q[2]+pf[:,1:],(NR_,32))],-1)); Q.append(np.full((NR_,32),k)); W.append((q,k))
        C.b2p.set(np.stack(V[:16]),q=np.stack(Q[:16]),cap=np.broadcast_to((CAP[:,None]),(16,NR_,32))); C.pots.set(np.stack(V[16:])); C.W=W
        so=[]
        for i,(q,k) in enumerate(W): e=s1(.75,1.,k); r=.112*max(e,.001); z=q[2]+.03+.115*e; so.append(np.stack([np.stack([q[0]+R*np.cos(ph[:24]*32/24),q[1]+R*np.sin(ph[:24]*32/24),np.full(24,z)],-1) for R in(r,.0005)]))
        C.soil.set(np.stack(so))
    else: C.b2p.set(None); C.pots.set(None); C.soil.set(None)
    # 어린나무: 화분에서 자라, 땅이 덮으면 땅을 따라가며 숲의 나무 크기가 된다
    for i,(o,H_,ro) in enumerate(C.sap):
        q,_=C.W[i]; g0=.10+.012*i if i<16 else .02+.012*(i-16); e=float(HEAVE(np.clip((t-g0-(.24 if i<16 else 0))/.42,0,1))); hd=next(h for h in C.helpers if h.o is o); hd.on=not end and t>0 and e>.01
        if not hd.on: continue
        base=Vector((q[0],q[1],q[2]+.14)); al=(np.r_[C.bang,C.pang][i]+math.radians(float(PSI(t)))) if i!=16 else 0.; rh=BR/3. if i!=16 else .01; cs,sn=math.cos(al),math.sin(al); mm=max(abs(cs),abs(sn)); U,V=rh*cs/mm,rh*sn/mm; x,y=np.array([CB[0]+U*LX/2]),np.array([CB[1]+V*LY/2]); X,Y,qq,_m=place(x,y,t,False); g=float(zf(C,x,y)[0]); zb=float(ZB(t)); zl=zb+(g-zb)*float(qq[0]); w=s1(.0,.5,float(qq[0])); p=Vector((float(X[0]) if w>0 else base.x,float(Y[0]) if w>0 else base.y,max(base.z*(1-w)+zl*w,zl) if w>0 else base.z)); k=H_*e*(1-(1-.085/H_)*s1(.95,1.85,t)); C.sap[i][0].matrix_world=C.F@TR(p)@RZ(ro)@Matrix.Scale(max(k,1e-4),4)
