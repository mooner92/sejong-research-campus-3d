"""A동 로비(LOBBY_0) → 대강당(LOBBY_1): 건물에 들어서는 첫 전환이라 방을 바꾸지 않고 진짜 문으로 들어간다
매달린 '펼친 쪽의 고리'에서 쪽이 꼭대기부터 차례로 넘어가고, 떠오른 눈이 그 고리 안을 지나 2층 구릿빛 문으로 들어선다
→ 쪽을 넘기던 물결이 객석으로 이어져, 책처럼 엎어져 있던 등받이가 뒷줄에서 무대 쪽으로 한 줄씩 일어서고 무대 화면에서 해가 떠오른다. 두 방이 한 건물이라 겹을 나누지 않는다(OFF 0)
  python morph2.py morph_lobby_leg0 strip"""
from morph2 import *
import inst_lobby as LB
K='LOBBY'; I0=0; SEC=3.3; OFF=(0.,0.); FPS=48; SHUTTER=.6
layers=lambda u:'A'
clock=lambda C,u:(3.2*float(HEAVE(min(u*SEC/2.0,1.))),-6.6*(1-float(S(1.7,3.25,u*SEC))) if u*SEC<3.25 else 0.)
# ---- 눈이 지나는 길: 고리 한가운데 → 문 한가운데 → 객석 맨 뒤
_W=np.array([(.7,9.9,1.7),(3.2,9.86,2.35),(7.6,9.75,4.45),(12.75,9.55,5.95),(18.5,9.0,6.02),(24.5,8.45,5.86),(28.7,7.75,5.90),(31.0,7.05,6.10),(32.4,6.5,6.2)])
def spline(W,n=600):
    P=np.concatenate([2*W[:1]-W[1:2],W,2*W[-1:]-W[-2:-1]]); o=[]
    for a,b,c,d in zip(P,P[1:],P[2:],P[3:]):
        t0,t1,t2,t3=np.cumsum([0,*(np.linalg.norm(q-p)**.5 for p,q in((a,b),(b,c),(c,d)))]); t=np.linspace(t1,t2,n//(len(W)-1))[:,None]; A=(t1-t)/(t1-t0)*a+(t-t0)/(t1-t0)*b; B=(t2-t)/(t2-t1)*b+(t-t1)/(t2-t1)*c; D=(t3-t)/(t3-t2)*c+(t-t2)/(t3-t2)*d; E=(t2-t)/(t2-t0)*A+(t-t0)/(t2-t0)*B; F=(t3-t)/(t3-t1)*B+(t-t1)/(t3-t1)*D; o.append((t2-t)/(t2-t1)*E+(t-t1)/(t2-t1)*F)
    return resample(np.concatenate(o),900)
PATH=spline(_W); GO=bez(.42,.30)
un=lambda a,b:(np.array(b,'f8')-np.array(a,'f8'))/np.linalg.norm(np.array(b,'f8')-np.array(a,'f8'))
D0=un(LB.LABS[0][1],LB.LABS[0][2]); D1=un(LB.LABS[1][1],LB.LABS[1][2]); DIR_=Keys((0,D0),(1.22,un((0,0,0),(1,-.045,.085)),SOFT),(2.05,un((0,0,0),(1,-.02,-.03)),SOFT),(SEC,D1,SOFT)); LENS=Keys((0,19.5),(1.3,18.,SOFT),(SEC,21.5,SOFT))
def cam(C,u,L):
    t=u*SEC; s=float(GO(u)); i=s*(len(PATH)-1); k=min(int(i),len(PATH)-2); p=PATH[k]+(PATH[k+1]-PATH[k])*(i-k); d=DIR_(t); d=d/np.linalg.norm(d); return [Vector(p),Vector(p+d*18),float(LENS(t))]
G={}
FLIP=lambda i:.06+.62*((i/120-.25)%1.)                                                                          # 꼭대기(u=.25)에서 시작해 한 바퀴
FD=(-1.22,-1.13,-1.29,-.98); BP=(-.10,0,.40); ROW=lambda r,y:1.90+.052*r+.014*abs(y-8.5)                      # 앉는판이 접힌 각, 등받이 축, 줄마다 일어서는 때
def setup(C):
    G.clear(); R_=sorted([o for o in bpy.data.objects if o.name.split('.')[0]=='lb_ring'],key=lambda o:o.color[0]); C.keep(R_); G['ring']=R_; print('쪽',len(R_))
    # 앉는판과 등받이를 의자에서 떼어 줄마다 따로 움직인다
    part=[]
    for q in range(4):
        o=bpy.data.objects[f'lb_seatp{q}']; me=o.data; n=len(me.polygons); g=islands(me); c=get(me.polygons,'center',n,3,'f4'); cnt=np.bincount(g); ce=np.stack([np.bincount(g,c[:,i])/cnt for i in range(3)],1); X=np.array((TR((.06,0,.56))@Matrix.Rotation(FD[q],4,'Y')).inverted()); s_=ce@X[:3,:3].T+X[:3,3]
        pan=(np.abs(s_[:,0]-.015)<.03)&(np.abs(ce[:,1])<.02)&(s_[:,2]>-.09)&(s_[:,2]<.03); back=~pan&(np.abs(ce[:,1])<.02)&(ce[:,2]>.55); r=[]
        for nm,k in(('pan',pan[g]),('back',back[g])): p=o.copy(); p.data=submesh(me,k); p.name=f'mo_{nm}{q}'; r.append(p)
        o.data=submesh(me,~(pan|back)[g]); part.append(r); print('의자',q,'앉는판',int(pan[g].sum()),'등받이',int(back[g].sum()),'남은 것',len(o.data.polygons))
    G['seat']=[]
    for e in [o for o in bpy.data.objects if o.name.split('.')[0]=='lb_seat' and o.type=='EMPTY']:
        q=int(e.instance_collection.name.split('lb_seat')[-1][0]); r=[]; x=C.inv@e.matrix_world.translation; d=math.hypot(LB.HC[0]-x.x,x.y-LB.HC[1])
        for p in part[q]: p=p.copy(); bpy.context.scene.collection.objects.link(p); p.matrix_world=e.matrix_world.copy(); r.append(p)
        G['seat'].append((*r,ROW(round((LB.HC[0]-LB.RX0-d)/LB.PIT),x.y),-FD[q]))
    bpy.context.view_layer.update(); C.keep([p for a,b,*_ in G['seat'] for p in(a,b)]); print('좌석',len(G['seat']))
UP=bez(.34,.42); A1,A1i=TR((.06,0,.56)),TR((-.06,0,-.56)); A2,A2i=TR(BP),TR(tuple(-v for v in BP)); RY=lambda a:Matrix.Rotation(a,4,'Y')
def pose(C,u):
    t=C.t
    for i,o in enumerate(G['ring']):                                                                            # 넘어가는 동안 쪽이 바깥으로 활짝 펴졌다 돌아온다
        x=float(np.clip((t-FLIP(i))/.60,0,1)); q=float(bez(.40,.40)(x)); k=1+.42*math.sin(math.pi*x)**2; o.matrix_world=C.F@C.live.get(o,C.base[o])@Matrix.Rotation(-q*4*math.pi/5,4,'X')@Matrix.Diagonal((1+.25*(k-1),k,k,1))
    for pan,back,t0,f in G['seat']:
        q=float(np.clip((t-t0)/.42,0,1)); a=1.50*(1-float(UP(q)))-.06*math.sin(math.pi*float(np.clip((q-.72)/.28,0,1))); back.matrix_world=C.F@C.base[back]@A2@RY(a)@A2i
        q=float(np.clip((t-t0-.10)/.38,0,1)); pan.matrix_world=C.F@C.base[pan]@A1@RY(f*(1-float(UP(q))))@A1i
