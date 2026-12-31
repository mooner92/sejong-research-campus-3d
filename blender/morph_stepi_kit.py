"""STEPI 안무 둘이 함께 쓰는 것: 양자컴퓨터(희석냉동기)의 단 높이와 배선 길, 앞 방 연결망의 별과 선(방 코드의 식을 그대로 옮겨 센다), 점을 직접 움직이는 사본"""
from morph2 import *
import inst_stepi as ST
QC=np.array([27.2,6.1]); ZW=lambda z:3.16+1.2*(np.asarray(z,'f8')-3.02)                          # 냉동기의 축(1번 방 층 좌표), 제 좌표의 높이 → 층 높이
HZ=ZW([3.02,2.6,2.14,1.74,1.42,1.1]); QR=1.42*np.array([.86,.8,.74,.66,.59,.53]); ZL=[3.02,2.6,2.14,1.74,1.42,1.1]
def wires(n=20):
    """단 사이의 배선 390 가닥과 칩으로 내려가는 선 156 가닥. 방 코드(quantum)의 난수를 같은 차례로 뽑는다 → [(단 번호 0..4|5, 금인가, 점(n,3): xy 는 축에서 잰 m, z 는 층 높이)]. 앞 점이 아래쪽"""
    r=ST.R_(21); Z=ZL; q_=[.86,.8,.74,.66,.59,.53]; o=[]; c0=Vector((0,0,0)); TAU=2*math.pi
    f_=lambda P:np.stack([1.42*np.array([p[0] for p in P]),1.42*np.array([p[1] for p in P]),ZW([p[2] for p in P])],-1)
    for i in range(5):
        z0,z1,q0,q1=Z[i],Z[i+1],q_[i],q_[i+1]
        for k in range(6):
            a=k*TAU/6+.26; cx0,cy0=q1*.62*math.cos(a),q1*.62*math.sin(a); f=q0/q1
            for j in range(13):
                t=j*2.4; e=.028*math.sqrt(j); p1=Vector((cx0+e*math.cos(t),cy0+e*math.sin(t),z1+.03)); p0=Vector((p1.x*f,p1.y*f,z0)); m=r.choice([0,0,0,1]); h=r.uniform(.35,.62); l=r.uniform(.018,.034); th=r.random()*6; P=[p1,p1.lerp(p0,h*.5),p1.lerp(p0,h)]
                if j%3==0: c=p1.lerp(p0,h); P+=[c+Vector((math.cos(th)*l*(1-math.cos(u)),math.sin(th)*l*(1-math.cos(u)),l*math.sin(u)+.004*u)) for u in np.linspace(.5,TAU*1.0,14)]
                P+=[p1.lerp(p0,min(h+.16,.86)),p0]; o.append((i,m,resample(f_(P),n)))
    for k in range(6):
        a=k*TAU/6+.26; c=Vector((.33*math.cos(a),.33*math.sin(a),1.1))
        for j in range(26): t=j*2.4; e=.011*math.sqrt(j); p=c+Vector((e*math.cos(t),e*math.sin(t),-.23)); v=Vector((math.cos(a+r.uniform(-.9,.9)),math.sin(a+r.uniform(-.9,.9)),0))*r.uniform(.05,.3); d=r.uniform(.12,.3); P=ST.bez(p,p+Vector((v.x*.6,v.y*.6,-d)),(.12*math.cos(a)+v.x*.4,.12*math.sin(a)+v.y*.4,.86-d),(.07*math.cos(t),.07*math.sin(t),.84),16); o.append((5,0 if j%4 else 1,resample(f_(P),n)[::-1]))
    return o
class Rig:
    """물체의 점을 매 장 다시 놓는 사본(재질과 무늬는 그대로). P0=층 좌표의 처음 자리"""
    def __init__(s,C,o,layer='AB'):
        s.src=o; s.o=q=o.copy(); q.data=o.data.copy(); q.name='mo_rig_'+o.name; q.modifiers.clear(); bpy.context.scene.collection.objects.link(q); q.hide_render=True; s.l=layer; s.on=False; C.clones.add(q); C.helpers.append(s); n=len(q.data.vertices); X=np.array(C.inv@o.matrix_world); s.P0=get(q.data.vertices,'co',n,3,'f4').astype('f8')@X[:3,:3].T+X[:3,3]
    def set(s,P):
        s.on=P is not None
        if s.on: s.o.data.vertices.foreach_set('co',P.astype('f4').ravel()); s.o.data.update()
def near(C,x,y,r=.62,z=2.5,names=None):
    """(x,y) 둘레 r 안에 선 물건과 조명 모두"""
    o=[]
    for q in bpy.data.objects:
        if q.type not in('MESH','LIGHT') or q in C.clones: continue
        b=C.bounds(q); c=(b.min(0)+b.max(0))/2
        if abs(c[0]-x)<r and abs(c[1]-y)<r and c[2]<z and np.ptp(b[:,0])<2.5 and np.ptp(b[:,1])<2.5 and(names is None or q.name.startswith(names)): o.append(q)
    return o
def wrap(a): return (np.asarray(a)+180)%360-180
def _nb(a,n,op):
    for x in(0,1): q=np.pad(a,[(n,n) if i==x else (0,0) for i in(0,1)],'edge'); a=op.reduce([np.take(q,range(i,i+a.shape[x]),x) for i in range(2*n+1)])
    return a
def snap(p,e,keep=None):
    """가장자리 화소에는 앞뒤 거리가 섞여 적힌다. ① 창틀 둘레의 가는 줄은 눈앞의 점처럼 적히므로 둘레의 거리로 민다(keep(p) 가 참인 자리의 물건은 둔다) ② 물건 테두리의 섞인 화소는 앞에 있는 물건의 자리로 본다(뒤 방의 밝은 창이 흰 테두리로 새지 않는다)"""
    if p.ndim<3 or min(p.shape[:2])<100: return p
    e=np.asarray(e,'f4'); d0=np.linalg.norm(p-e,axis=-1).astype('f4'); n=max(1,round(p.shape[1]/400)); f=_nb(_nb(d0,n,np.maximum),n,np.minimum); o=f-d0>np.maximum(.3,.04*d0)
    if keep is not None: o&=~keep(p)
    d=np.where(o,f,d0); n=max(1,round(p.shape[1]/1200)); a,b=_nb(d,n,np.minimum),_nb(d,n,np.maximum); d=np.where((b>1.12*a+.1)&(d<b*.985),a,d); return e+(p-e)*(d/np.maximum(d0,1e-3))[...,None]
def only(C,O,l):
    """C.only 와 같되, 상대 겹에서 원래 자리(문 너머)에 보이던 것은 그대로 남긴다"""
    C.only(O,l); L=C._lit(); a=C.A if l=='B' else C.B
    for o in O: e=C.copy(o,'mo_st_'); e.matrix_world=o.matrix_world.copy(); a[e]=1; C._link(o,e,L)
    return O
def glim(x):
    """밝기는 0 으로 만들지 않는다: 0 이 된 조명은 Cycles 의 조명 표에서 빠져, 남은 조명의 색이 서로 어긋난다"""
    return max(float(x),1e-3)
def underglow(C,O,c,dark):
    """전시대 밑의 보랏빛 띠는 받침 옆면과 같은 면에 겹쳐 있어, 전시대가 움직이면 장마다 보였다 말았다 한다. 정지 화면에서 보이는 것은 0.6 mm 내밀고, 안 보이는 것은 들여 놓는다"""
    for o in O:
        if o.type!='MESH' or not o.name.startswith('vitl'): continue
        o.data=o.data.copy() if o.data.users>1 else o.data; n=len(o.data.vertices); X=np.array(C.inv@o.matrix_world); v=get(o.data.vertices,'co',n,3,'f4').astype('f8')@X[:3,:3].T+X[:3,3]; k=v[:,2]<.2; v[k,:2]+=np.sign(v[k,:2]-np.array(c))*(-.0006 if dark else .0006); Y=np.linalg.inv(X); o.data.vertices.foreach_set('co',(v@Y[:3,:3].T+Y[:3,3]).astype('f4').ravel()); o.data.update()

def cutf(C,O,k,fn,rest=1e4):
    """C.cut 과 같되 좌표를 마음대로: fn(N,w) 가 만든 값이 k 보다 작은 데만 보인다. w(0|1|2) = 그 물건이 있는 방의 층 좌표 x, y, z(정지 자세)"""
    J={}
    for o in O: X=C.inv@o.matrix_world; J.setdefault(tuple(round(v,4) for r in X for v in r),(X,[]))[1].append(o)
    for X,O_ in J.values():
        for m in C.own(O_).values():
            T=m.node_tree; N=NT(T); i,src=surf_in(T); q=N.n('ShaderNodeTexCoord').outputs['Object']; w=lambda a:N.math('ADD',N.n('ShaderNodeVectorMath',{'operation':'DOT_PRODUCT'},i0=q,i1=tuple(X[a][:3])).outputs['Value'],X[a][3]); a=N.math('GREATER_THAN',C.knob(N,k,rest),fn(N,w)); T.links.new(N.n('ShaderNodeMixShader',i0=a,i1=N.n('ShaderNodeBsdfTransparent').outputs[0],i2=src).outputs[0],i); had=any(n.type=='GROUP' and n.node_tree and n.node_tree.name.startswith('Haze') for n in T.nodes); had and aov(T,a)
