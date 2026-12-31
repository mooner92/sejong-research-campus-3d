"""morph2.py 의 기능을 한 번씩 써 보는 시험 안무(국토연구원 도시재생 → 주거). 실제 전환이 아니다
  OUT=/srv/render/morph/eng_test python morph2.py morph_demo2 strip"""
from morph2 import *
K='KRIHS'; I0=1; SEC=2.0; OFF=(18.,0.); SOFT_EDGE=.07; WET=dict(dark=.3,shine=.4)
CX,CY=25.6,7.5; BACK=Keys((0,0),(1.6,1,LIN))
R_=Keys((.45,-.6),(1.0,3.2,SINK),(1.75,21.,LIN))                      # 번지는 원의 반지름
def dist(p,u):
    """바닥은 점에서 번지고, 벽은 .12초 천장은 .22초 늦게. 창밖은 창면에서 함께 바뀐다. 빗겨 들어오는 면과 부채꼴도 더해 본다"""
    q=C_.hull(p); t=u*SEC-lag(q,0.,.12,.22); d=spread(q,(CX,CY),R_(t),ragged=.05)
    d=np.maximum(d,sweep(q,(36.,10.),(-1,0),Keys((1.2,-.5),(1.8,18.,LIN))(u*SEC),bow=.3,ragged=.1)); d=np.maximum(d,np.where(u*SEC>1.3,fan(q,(CX,CY),0.,Keys((1.3,0.),(1.8,-365.,LIN))(u*SEC)),-9.)); return np.maximum(d,PATH.open(q,Keys((.6,-1.),(1.6,16.,LIN))(u*SEC),rate=.25,wide=1.2))
def clock(C,u): return 1.5*s1(0,.7,u),-1.2*(1-s1(.3,1,u))            # 방에 원래 있는 동작: 앞 방은 조금 나아가고, 다음 방은 1.2초 전 모습에서 정지 화면으로 이어진다
def late(C,u): return C.pc if .3<u<.95 else []                       # 화분처럼 큰 것 하나는 제 때에 통째로 드러난다
def wipe(p,u): return S(.62,.72,u*np.ones(p.shape[:-1]))
PATH=Path([(27.,5.),(24.5,9.5),(21.5,11.),(18.5,11.5)])
def setup(C):
    global C_; C_=C
    # 떼기: 재질로, 영역과 이어진 조각으로
    pave=C.split('krihs_bld',mat=('krihs_pave','krihs_curb')); post=C.pieces('krihs_r2','mo_col',where=(18.1,35.9,None,1.2,None,None),whole=True); print('보도',pave and len(pave.data.polygons),'창가 조각',len(post))
    house=C.find('krihs_bld','krihs_bgl','krihs_bulbs','krihs_clamp','krihs_curtain','krihs_door','krihs_flex','krihs_inn','krihs_mortar','krihs_new','krihs_shelf','krihs_string',room=0); green=[o for o in C.objs(18.1,35.9,['i_'])]+C.find('krihs_r2s',room=0); C.only(house+green+[pave],'A')
    C.act(house,pos=[(.10,0),(1.0,-6.7,SINK)],press=(.0,.02,.3)); C.act(green,pos=[(.2,0),(.6,-1.2,SINK)]); C.act([pave],pos=[(.6,0),(1.0,-.4,SOFT)])
    # 다음 방 집들: 가운데에서 바깥으로 차례로
    hs=C.find('krihs_house',room=1); C.dup(hs); C.act(hs,pos=[(.7,-4.),(1.55,0,HEAVE)],size=[(.7,.6),(1.4,1.,SOFT)],press=(1.5,.04,.3),each=True,lag=lambda c:.028*math.hypot(c[0]-CX-18,c[1]-CY)); print('집',len(hs))
    C.dim(C.find('krihs_down',room=0) or C.find('krihs_dl'),'krihs_down','down')
    C.pc=[max(hs,key=lambda o:C.center(o)[0])]
    # 새로 만든 것: 관, 두루마리, 천, 물막, 못, 자르기
    s=newmat('mo_steel','#c8ccd0',.25,metal=1); pa=newmat('mo_paper','#e8e2d2',.7); cl=newmat('mo_cloth','#8a2f2a',.8); C.tb=C.tubes('mo_tb',12,40,s); C.rl=C.grid('mo_roll',160,8,pa); C.cl=C.grid('mo_cl',60,60,cl); C.fa=C.grid('mo_fall_g',16,120,C.fallmat(),wrap=True,shadow=False).uv(2*math.pi*1.2,1.5); wm=newmat('mo_water','#0b2f36',.03); C.pd=Pond(20.,24.,2.,6.,SEC,cover=lambda t,X,Y:(np.hypot(X-22,Y-4)<.6*min(t/.5,1))*1.,kick=lambda t,X,Y:.3*np.exp(-((X-21)**2+(Y-3)**2)/.02)*(t<.2)); C.wa=C.grid('mo_pond',*C.pd.X.shape,wm)
    b=MB(); b.b(30.,31.,9.2,9.9,.02,.8,cl); C.box_=C.put(b,'mo_box'); C.act([C.box_],rot=[(.2,0),(1.4,90,HEAVE)],show=(.2,1.6)); C.cut([C.box_],'grow','z'); C.wetmat('krihs_floor0',c=(CX+18,CY))
    C.A0=np.array([[(26+.7*i,7.1,5.6-5*v) for v in np.linspace(0,1,40)] for i in range(12)]); an=np.linspace(0,math.pi,40); C.B0=np.array([np.stack([CX+(1+.3*i)*np.cos(an),CY+1.5+0*an,.1+(1+.3*i)*np.sin(an)],-1) for i in range(12)]); y,x=np.mgrid[:60,:60]*.06; C.HH=.9*(np.hypot(x-1.8,y-1.8)<.7)+.5*((abs(x-2.8)<.3)&(abs(y-.9)<.3)); C.cx,C.cy=x,y
def pose(C,u):
    t=C.t; on=lambda a,b:a<t<b
    C.tb.set(blend(C.A0,C.B0,Keys((.3,0),(1.3,1,HEAVE))(t-.02*np.arange(12)[:,None]*np.ones(40))) if on(.05,1.7) else None,.02,cut=(0,Keys((.05,0),(.5,1,SOFT))(t+.02*np.arange(12))))
    s=np.linspace(0,5,160)[:,None]; x,z=roll(s,Keys((.1,.2),(1.3,5.,SOFT))(t)); C.rl.set(bend(lay(x,np.linspace(0,.9,8),z+.025,(0,0,0)),(24.,12.),3.,-90.,-1) if on(.05,1.8) else None)
    C.cl.set(np.stack([29.+C.cx,8.8+C.cy*.8,.03+cloth(C.HH,.06,t-.1,2.6)],-1) if on(.05,1.7) else None)
    a=np.arange(120)*2*math.pi/120; rim=np.stack([22+1.2*np.cos(a),9.4+1.2*np.sin(a),np.full(120,1.6)],-1); C.fa.set(fall(rim,np.stack([np.cos(a),np.sin(a)],-1),.02) if on(.3,1.6) else None,q=.7*s1(.3,.5,t)*(1-s1(1.3,1.6,t)))
    C.wa.set(np.stack([C.pd.X,C.pd.Y,.12+C.pd.at(t)+ripple(np.hypot(C.pd.X-22,C.pd.Y-4),t-.6)],-1) if on(.02,1.7) else None)
    C.turn(flow=2.4*C.now,down=1-.6*float(pulse(t,.6,.8)),grow=.02+.8*s1(.2,.6,t),wetR=float(R_(t)),wetK=s1(.5,.7,t)*(1-s1(1.6,1.95,t)))
