"""규제혁신법제팀(KLRI_1) → 지속가능·기후변화법제팀(KLRI_2): 규제를 푼 길로 킥보드가 달려 나가면 바닥이 뒤집혀, 그 전기를 만드는 햇빛 마을이 나온다
킥보드가 길을 따라 달려 문 안으로 사라지고, 지나간 자리의 담이 바닥으로 내려간다 → 문이 닫히고 그 벽이 떨어져 나와 앞으로 다가선다. 먹빛 바닥은 킥보드를 따라 뒤로 물러나고 길 어귀의 둥근 자리 하나만 남는다
→ 그 둥근 바닥이 앞에서 들리며 통째로 뒤집힌다. 뒷면이 마을이다 → 굴뚝 뒤로 해가 떠오르고, 굴뚝 속에서 태양광 판이 올라와 부채로 펼쳐지면 집집이 불이 켜진다
거꾸로(back): 킥보드는 문에서 뒷걸음치지 않고 오른쪽 밖에서 돌아 들어와 선다
  python morph2.py morph_klri_leg1 strip"""
from morph2 import *
from morph_klri_kit import *
K='KLRI'; I0=1; SEC=2.9; OFF=(18.,0.); SOFT_EDGE=.07; O3=Vector((*OFF,0))
CX,CY=Z.C2; RS,AX=2.80,.021; _c=Vector(Z.LABS[2][1]); VD=Vector((CX-_c.x,CY-_c.y,0)).normalized(); RZ=math.atan2(-VD.y,-VD.x)-pi/2; F2=TR((CX,CY,0))@Matrix.Rotation(RZ,4,'Z')      # 무대의 틀: +y 가 보는 쪽, +x 가 화면 왼쪽
XA=(F2.to_3x3()@Vector((1,0,0))).normalized(); PC=np.array([CX-OFF[0],CY])
# ================= 킥보드: 앞으로 넘길 때는 문으로, 거꾸로 넘길 때는 오른쪽 밖에서 돌아 들어온다
T_S,T_E,PW=.04,.96,1.75
OUT_=lambda t:DEND*float(np.clip((t-T_S)/(T_E-T_S),0,1))**PW
PASS=lambda s:T_S+(T_E-T_S)*(max(s,0)/DEND)**(1/PW)
RIDE=Keys((0,0),(.86,-SB,bez(.42,.90,0,.80)))
FRONT=Keys((.42,-6.),(1.28,16.5,bez(.50,.85,.10,.80)),(1.40,22,LIN))                               # 먹빛 바닥이 물러나는 선: 길을 따라 잰 자리
FLIP=Keys((1.10,-180.),(1.92,0,bez(.36,.34)))
WALL=Keys((1.18,0),(1.98,1,bez(.36,.36))); SUN=Keys((1.80,-2.90),(2.62,0,bez(.25,.30))); LIFT=Keys((1.92,-1.62),(2.30,0,bez(.30,.45))); DOOR=Keys((.96,2.02),(1.16,0,SOFT))
def clock(C,u): return 0.,float(Keys((0,-3.55),(2.10,-3.55),(2.87,0,bez(.22,.80)))(u*SEC))          # 다음 방의 동작: 부채가 접힌 채로 기다리다가 펼쳐진다(음수 = 정지 화면 조금 전)
def dist(p,u):
    t=u*SEC; q=C_.hull(p); s,_=along(q,(0.,0.)); return float(FRONT(t))-s
W0=TR((XP+OFF[0]+.17,5.75,0)); LW1=F2@TR((.25,-3.45,0))
def screen(k):
    a=W0.translation; b=LW1.translation; return TR(a.lerp(b,k))@Matrix.Rotation(pi/2+(RZ-pi/2)*k,4,'Z')@LW1.inverted()
G={}
def setup(C):
    global C_; C_=C; G.clear()
    # ---- 앞 방: 담과 길
    mz=G['mz']=Isl(C,bpy.data.objects['klri_maze'],'A',(0,0)); lo=C.pieces('klri_low')+C.pieces('klri_lowb'); ga=C.find('klri_gate',room=0); la=C.find('klri_lane',room=0); G['sc']=C.find('klri_scooter','klri_wheel',room=0); C.only(lo+ga+la+G['sc'],'A'); print('담',mz.n,'유리벽',len(lo),'문턱',len(ga),'킥보드',len(G['sc']))
    fl_=lambda s:PASS(s)+.03; G['ma']=np.array([fl_(q) for q in mz.s])
    for o in lo: b=C.bounds(o); s=min(float((x-M0.x)*DV.x+(y-M0.y)*DV.y) for x,y in b[:,:2]); a=fl_(s); C.act([o],pos=[(a,0),(a+.38,-.40,bez(.40,.60))])
    b=NB(); b.box(XP+.012,XP+.10,3.40,5.38,0,2.44,'klri_si'); G['door']=nb_put(C,b,'mo_door','A'); j=C.split('klri_port','mo_jamb',mat='klri_sw'); C.only([j],'A'); C.act([j],pos=[(1.06,(0,0,0)),(1.17,(.07,0,0),SOFT)])      # 문을 닫는 먹빛 판. 닫히면 흰 문틀도 벽 속으로 들어간다
    # ---- 다음 방: 무대에 실린 것과 해, 뒤의 석벽
    st=C.find('klri_',room=1); r=lambda o:(lambda c:math.hypot(c[0]-CX,c[1]-CY))(C.center(o)); G['sun']=[o for o in st if o.name.startswith('klri_sun')]; G['scr']=[o for o in st if o.name.startswith(('klri_screen','klri_horizon'))]; no=('klri_sun','klri_screen','klri_horizon','klri_ceil','klri_bat','klri_floor','klri_wall','klri_line.','klri_lines','klri_sheen','klri_trim','klri_g','klri_wi.','klri_c')
    G['set']=[o for o in st if o.type=='MESH' and r(o)<2.78 and not o.name.startswith(no) and np.ptp(C.bounds(o)[:,0])<6.3 and C.center(o)[2]<3.3]; G['fan']=[o for o in G['set'] if o.name.startswith(('klri_pv','klri_hub'))]
    print('무대에 실린 것',len(G['set']),sorted({o.name.rstrip('0123456789.') for o in G['set']}),'부채',len(G['fan']),'해',len(G['sun']),'벽',len(G['scr'])); C.only(G['set']+G['sun']+G['scr'],'B'); C.keep(G['set']+G['sun']+G['scr']+G['sc'])
    # ---- 무대 밑면: 앞 방의 바닥 그대로(먹빛 돌과 흰 길). 앞 방 좌표로 만들어 무늬가 이어진다
    th=np.linspace(0,2*pi,160,endpoint=False); ring=lambda r_,z:np.stack([PC[0]+r_*np.cos(th),PC[1]+r_*np.sin(th),np.full(160,z)],-1); b=NB(); b.grid(np.stack([ring(RS,.0235),ring(1e-3,.0235)],1),'klri_fi',wu=True); b.grid(np.stack([ring(RS,.008),ring(RS,.0235)],1),'klri_stage',wu=True); seg=[]
    for s in np.linspace(-8,14,1101):
        a,e=(np.array(W1(s,sg*(LW-.03))) for sg in(-1,1)); L=a+(e-a)*np.linspace(0,1,81)[:,None]; i=np.nonzero(np.hypot(*(L-PC).T)<RS-.002)[0]
        if len(i)>1: seg.append((L[i[0]],L[i[-1]]))
    seg=np.array(seg); b.grid(np.concatenate([seg,np.full((*seg.shape[:2],1),.0247)],-1),'klri_lane',flip=True); G['pl']=nb_put(C,b,'mo_plate','B')
    # ---- 뒤집히는 동안의 구덩이
    m=newmat('mo_pit','#0c0e11',.6); G['pit']=C.grid('mo_pit',2,128,m,wrap=True,layer='B'); G['pitb']=C.grid('mo_pitb',2,128,m,wrap=True,layer='B'); D=bpy.data.objects; fl=[D['klri_floor']]; q=C.split('klri_wink',mat='r_dark'); C.cut(fl+([q] if q else []),'hole','r',c=(CX,CY),over=True)
def pose(C,u):
    t=C.t; B=bool(C.back); d=float(RIDE(t)) if B else OUT_(t); C.show(G['sc'],-SB+.01<d<DEND-.01); C.move(G['sc'],scoot(d)@SC0); C.move([G['door']],TR((0,float(DOOR(t)),0)))
    G['mz'].set(C,-1.*bez(.40,.60)(np.clip((t-G['ma'])/.38,0,1)))
    a=float(FLIP(t)); a=0. if a>-.5 else a; R=TR((CX,CY,AX))@Matrix.Rotation(math.radians(a),4,XA)@TR((-CX,-CY,-AX)); up=a>-55; C.show(G['set'],a>-179.9); C.show(G['fan'],up)
    C.move([o for o in G['set'] if o not in G['fan']],R); C.move(G['fan'],R@TR((0,0,float(LIFT(t)))))
    P=TR(-O3)@TR((CX,CY,AX))@Matrix.Rotation(math.radians(a+180),4,XA)@TR((-CX,-CY,-AX))@TR(O3); C.move([G['pl']],P); C.show(G['pl'],a<-1.)
    if -179.9<a<-.05:
        C.turn(hole=RS+.004); th=np.linspace(0,2*pi,128,endpoint=False); c=lambda r,z:np.stack([PC[0]+r*np.cos(th),PC[1]+r*np.sin(th),np.full(128,z)],-1); G['pit'].set(np.stack([c(RS+.006,.0195),c(RS+.006,-3.1)])); G['pitb'].set(np.stack([c(RS+.006,-3.1),c(.001,-3.1)]))
    k=float(WALL(t)); C.move(G['scr'],screen(k)); s=float(SUN(t)); C.move(G['sun'],TR((0,0,s))); C.show(G['sun'],a==0 and s>-2.89)
