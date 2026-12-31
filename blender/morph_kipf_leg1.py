"""재정지출분석센터(KIPF_1) → 국가회계재정통계센터(KIPF_2): 쓴 돈이 장부의 두 기둥으로 남는다
나와 있던 열두 서랍이 한꺼번에 밀려 들어가 벽이 된다 → 닫힌 앞판이 옆으로 비켜나고, 같은 자리에서 유리 덩이가 한 층씩 두 줄로 미끄러져 나와 왼쪽은 자산, 오른쪽은 부채와 순자산으로 똑같은 높이에 쌓인다
→ 호두나무 살 벽이 오른쪽에서 둥근 길을 따라 돌아 들어와 서랍벽을 덮고, 붉은 기준선이 두 탑을 타고 올라 윗모서리에 함께 닿는다. 새로 얹힐 한 쌍이 천장에서 내려와 멈춘다
  python morph2.py morph_kipf_leg1 strip"""
from morph2 import *
import inst_kipf as Z
K='KIPF'; I0=1; SEC=2.75; OFF=(18.4,0.); SOFT_EDGE=.05; pi=math.pi
C0=np.array(Z.stage(0,-1.3).translation[:2]); RW,LEAD=4.15,math.degrees(Z.A2)+62.                    # 살 벽: 중심(다음 방), 반지름, 왼쪽 끝의 방위
TURN_=Keys((1.10,-150.),(2.02,17.5,bez(.38,.42)),(2.68,0,bez(.42,.40)))                            # 끝까지 갔다가 제자리로 돌아온다
CLOSE,T0,LAG,DUR=.62,.74,.072,.66; GO=bez(.34,.26)
XL,XR=(np.array(Z.stage(q,0).translation[:2]) for q in(-Z.GAP,Z.GAP)); DX,DYL,DYR=5.3,-.95,-.15
def clock(C,u): t=u*SEC; return min(4.05,.6+3.45*t/CLOSE) if t>0 else 0.,0.
def slot(t,i,dy):
    """i 번째 층이 벽 속에서 제자리까지 미끄러지는 동안의 어긋남"""
    p=float(GO(np.clip((t-T0-LAG*(i+1))/DUR,0,1))); return TR((DX*(1-p),dy*(1-float(S(.60,1.,p))),0)),p
def lead(t): a=math.radians(LEAD+float(TURN_(t))); return C0-np.array(OFF)+RW*np.array([math.cos(a),math.sin(a)])
_T=np.linspace(1.10,2.02,93); AZ=lambda e,t:max(math.atan2(*(lead(q)-e[:2])[::-1]) for q in _T[_T<=t+1e-6]) if t>=1.10 else -9.
def dist(p,u):
    t=u*SEC; e=C_.eye
    if t<1.10: return np.full(p.shape[:-1],-9.)
    q=C_.hull(p); d=q-e; a=np.arctan2(d[...,1],d[...,0]); x=AZ(e,t)+6.*max(t-1.90,0)**1.5; return (x-a)*np.maximum(np.hypot(d[...,0],d[...,1]),.3)
G={}
def setup(C):
    global C_; C_=C; G.clear(); near=lambda o,c,r:math.hypot(*(C.center(o)[:2]-c))<r
    # ---- 앞 방: 서랍 앞판, 칸막이 판
    G['dr']=C.find('kipf_dr',room=0); y0,y1=Z.YC-Z.DW/2,Z.YC+Z.DW/2; G['sh']=C.split('kipf_r2d','mo_shelf',where=lambda c:(c[:,0]>Z.XF-.05)&(c[:,0]<Z.XF+4.4)&(np.abs(c[:,1]-Z.YC)<Z.DW/2+.012),mat='kipf_wad'); C.only(G['dr']+[G['sh']],'A'); C.keep(G['dr'])
    # ---- 다음 방: 층마다 한 묶음. 앞 방 겹에도 보이게 한다
    A=C.find('kipf_',room=1); nm=lambda o,*n:o.name.startswith(tuple('kipf_'+q for q in n)); lay=[[],[]]; h=Z.HT/5; hd=Z.HT*Z.DEBT; J=[]
    lt=[o for o in bpy.data.objects if o.type=='LIGHT' and near(o,XL,.35) and Z.ZB<C.center(o)[2]<Z.ZB+Z.HT]
    for o in A+lt:
        z=C.center(o)[2]
        if nm(o,'base'): k=int(near(o,XR,.5)); J.append((o,-1,k))
        elif nm(o,'glassL','in_','trayL','car') or o in lt: J.append((o,int(np.clip((z-Z.ZB+(.03 if nm(o,'trayL') else 0))/h,0,4)),0))
        elif nm(o,'glassR','trayR','glassO'): J.append((o,4 if nm(o,'glassO') else int(np.clip((z-Z.ZB-(.03 if nm(o,'trayR') else 0))/(hd/4),0,3)),1))
        elif nm(o,'back'): J.append((o,5.6,int(near(o,XR,1.25))))
    C.dim([o for o in A if nm(o,'baseg')],'kipf_base','lit'); bk=[o for o in A if o.name.startswith(('kipf_back.','kipf_backa')) or o.name=='kipf_back']; C.dim(bk,('kipf_back','kipf_backa'),'lamp'); print('뒤 빛판',[o.name for o in bk]); G['J']=J; O=[q[0] for q in J]; C.dup(O); C.keep(O); print('층',len(J),'층 안의 빛',len(lt),{k:sum(1 for q in J if q[2]==k) for k in(0,1)})
    tb=C.find('kipf_tamb',room=1); up=[o for o in C.objs(C0[0]-4.2,C0[0]+4.2,kinds=('LIGHT',)) if C.center(o)[2]<.12 and abs(math.hypot(*(C.center(o)[:2]-C0))-RW+.28)<.05]; G['tb']=tb+up; C.only(G['tb'],'B'); print('살 벽',len(tb),'벽 밑의 빛',len(up))
    li=[o for o in A if nm(o,'lift','claw','new')]; C.only(li,'B'); C.act(li,pos=[(1.86,1.42),(2.58,0,bez(.20,.30))]); lv=[o for o in A if nm(o,'level')]; C.only(lv,'B'); C.act(lv,pos=[(1.72,-2.52),(2.46,0,bez(.36,.32))]); po=[o for o in A if nm(o,'post')]; C.only(po,'B'); C.act(po,pos=[(1.55,3.65),(2.02,0,bez(.30,.34))]); print('들보',len(li),'기준선',len(lv),'기둥',len(po))
def pose(C,u):
    t=C.t; C.turn(lit=.06+.94*s1(1.25,1.75,t),lamp=.004+.996*s1(1.72,2.25,t)); a=float(Keys((CLOSE-.02,0),(CLOSE+.07,.075,SOFT))(t)); b=float(Keys((CLOSE+.03,0),(CLOSE+.36,-2.62,bez(.36,.40)))(t)); C.move(G['dr'],TR((a,b,0))); C.show([G['sh']],t<CLOSE); C.show(G['dr'],b>-2.61)
    for o,i,k in G['J']: L,p=slot(t,i,DYR if k else DYL); C.move([o],L); C.show([o],p>0)
    C.move(G['tb'],TR((*C0,0))@Matrix.Rotation(math.radians(float(TURN_(t))),4,'Z')@TR((-C0[0],-C0[1],0)))
