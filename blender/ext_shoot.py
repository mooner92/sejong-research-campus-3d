"""새 바깥 장면(campus.py) 렌더. 장면을 한 번만 만들고 여러 일을 이어서 한다
  python ext_shoot.py cams <카메라 목록 파일> <출력>              구도 후보를 작게(한 줄에 이름|카메라)
  python ext_shoot.py still home,A,B,C,D,city                    멈춤 화면 2560x1440, 네 시간대 → final2/<이름>/still_*.jpg
  python ext_shoot.py fly home_A,A_B,..                          사이를 나는 영상 1600x900 24fps → final2/<이름>/0000_*.jpg
  python ext_shoot.py rev home_A,..                              거꾸로 갈 때의 영상 → final2/<이름>_rev. 카메라는 뒤로 가도 사람·차·새는 앞으로 간다(fly 를 먼저 뽑아야 한다)
  여러 일을 이어서: python ext_shoot.py still home,A fly=home_A,A_B
[움직임] 시각은 sur_birds.clock() 하나로 이어진다: home 0초, A 2.58초, .. city 13.42초. 정지 화면도 그 시각의 모습이라 비행 영상의 처음·끝과 똑같다(사람·차는 8초마다 되풀이).
  비행 중에는 그 비행의 화면에 한 번이라도 들어오는 사람·차·새만 움직인다(cast). NOMOVE=1 이면 새 없이 멈춘 채로 찍는다. 이미 있는 장은 건너뛰므로 다시 뽑을 때는 옛 장을 먼저 옮겨 둔다
[한 장 시간] 카드가 붐빌 때 같은 자리에서 이어 잰 것(480x270, 후처리 포함): 카메라만 17.1초, 지금 방식(사람·차·새) 15.5~17.8초, 예전처럼 life·sur_road 의 animate 를 매 장 부르면 25.4초.
  느린 것은 메시의 정점을 고치는 일이다(하나만 고쳐도 장면 전체의 정점을 카드로 다시 보낸다). 물체의 자리를 옮기는 것은 몇 개든 1~3초다.
  그래서 걷는 사람과 새는 단계마다의 모양을 비행 앞에 미리 만들어 접어 두고(Flip), 장마다 자리만 옮겨 바꿔 세운다. 서서 몸짓하는 사람은 바깥 화면에서 멈춰 둔다"""
import sys,os,time,json; sys.path.insert(0,'/srv/campus/blender')
from importlib import import_module; TRY=import_module('try')
if os.environ.get('GPU'): os.environ['CUDA_VISIBLE_DEVICES']=os.environ['GPU']
else: LOCK=TRY.gpu(True)
import numpy as np, campus, world4 as W4, clips as C
from lib import *
from PIL import Image
OUT='/srv/render/final2'; LIFE=[m for m in('life','sur_road') if campus.have(m)]
BIRD=import_module('sur_birds') if campus.have('sur_birds') and os.environ.get('NOMOVE')!='1' else None; CLK=BIRD.clock() if BIRD else {}
FOLD=Matrix.Translation((0,0,-400))@Matrix.Scale(1e-4,4)
def acts():
    """(다니는 사람, 제자리 사람, 왔다 갔다 하는 사람, 차로)"""
    o=([],[],[],[])
    for m in LIFE:
        for a in import_module(m).ACT: o[0 if hasattr(a,'g') and hasattr(a,'O') else 3 if isinstance(getattr(a,'C',None),list) else 1 if hasattr(a,'off') else 2].append(a)
    return o
def tint(a,i,t):
    """걷는 사람의 옷과 머리 색. 8초마다 앞자리로 옮겨 앉아도 같은 사람은 같은 색이다"""
    j=i-int(t//8.); L=__import__('life').lerpc; o={}
    for k,v in a.base.items(): c=a.cols.get(k); v=c[j%len(c)] if c else v; o[k]=L(v,v,0)
    return o
def animate(t,bird=True):
    """이어진 시각 t 초의 모습(정지 화면과 비행의 처음). 사람과 차는 8초마다 되풀이된다"""
    W,S,P,T=acts(); [a.pose(t%8.) for a in W+P+T]; [a.pose(0.) for a in S]
    for a in W:
        for i,o in enumerate(a.O): [o.__setitem__(k,v) for k,v in tint(a,i,t).items()]; o.update_tag()
    if BIRD: BIRD.animate(t if bird else None)
class Flip:
    """모양이 바뀌는 배우 하나. 비행 동안 쓸 모양을 모두 만들어 접어 두고 장마다 하나만 편다. S: 장마다의 (모양 이름, 자리 행렬), mesh: 모양 이름 → 메시, src: 색과 조명 그룹을 본뜰 원래 물체"""
    def __init__(s,S,mesh,src,name):
        s.S,s.src,s.o,s.on=S,src,{},None; sc=bpy.context.scene.collection
        for k,_ in S:
            if k in s.o: continue
            o=bpy.data.objects.new(f'flip_{name}_{len(s.o)}',mesh(k)); sc.objects.link(o); o.lightgroup=src.lightgroup; o['lg']=src.get('lg','int'); o.matrix_world=FOLD; s.o[k]=o
            for q,v in src.items():
                if q.startswith('c_'): o[q]=v
    def go(s,i):
        k,m=s.S[i]; o=s.o[k]
        if s.on not in(None,k): s.o[s.on].matrix_world=FOLD
        o.matrix_world=m; s.on=k
    def color(s,c):
        for o in s.o.values(): [o.__setitem__(k,v) for k,v in c.items()]; o.update_tag()
BOOK={}; SLIM={}                                                                                 # 걷는 단계의 메시. 비행이 바뀌어도 다시 쓴다
def slim(key,src,V0):
    """사람 메시의 면을 THIN(.2) 배로 줄인 것과, 줄인 정점마다 가장 가까운 원래 정점의 번호. 사람마다 한 번만 줄이고 걷는 단계마다 그 번호로 정점을 옮긴다.
    비행 화면에서 사람 키가 40 화소 남짓이라 차이가 보이지 않고 카드 메모리를 아낀다"""
    if key in SLIM: return SLIM[key]
    from mathutils.kdtree import KDTree
    k=float(os.environ.get('THIN',.2)); V=V0().astype('f4'); m=src.copy(); m.vertices.foreach_set('co',V.ravel()); m.update(); T=bpy.data.scenes.new('slim'); o=bpy.data.objects.new('slim',m); T.collection.objects.link(o); d=o.modifiers.new('d','DECIMATE'); d.ratio=k
    with bpy.context.temp_override(scene=T,view_layer=T.view_layers[0]): dg=bpy.context.evaluated_depsgraph_get(); dg.update(); e=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
    bpy.data.objects.remove(o); bpy.data.scenes.remove(T); bpy.data.meshes.remove(m); t=KDTree(len(V)); [t.insert(p,i) for i,p in enumerate(V.tolist())]; t.balance(); SLIM[key]=(e,np.array([t.find(v.co)[1] for v in e.vertices])); return SLIM[key]
class cast:
    """with cast(클립): 그 비행의 화면에 들어오는 배우만 움직인다. 나머지는 앞의 자리에 그대로 서 있다"""
    def __init__(s,n,rev=False): s.n,s.rev=n,rev
    def __enter__(s):
        t_=time.time(); q=C.CLIPS[s.n]; N=int(round(q['T']*24)); t0=CLK.get((s.n.split('_')+[''])[1 if s.rev else 0],0.); s.F=[]; s.old=[]; s.flip=[]; s.wrap=[]; s.hid=[]; s.me=[]; W,S,P,T=acts(); s.T=[]; tot=len(S); keep=0
        for i in range(N+1): j=N-i if s.rev else i; c=C.cam(s.n,j/N); p,d=np.array(c[:3]),np.array(c[3:6])-np.array(c[:3]); d/=np.linalg.norm(d); r=np.cross(d,[0,0,1.]); r/=np.linalg.norm(r); s.F.append((t0+i/24,p,np.stack([r,np.cross(r,d),d]),c[6]/36))
        def seen(P,far=1500):
            """장마다의 자리 P 가 한 번이라도 화면(여유 포함) 안이고 너무 멀지 않은가"""
            for (_,p,R,k),x in list(zip(s.F,P))[::2]+[(s.F[-1],P[-1])]:
                y=R@(np.asarray(x)-p)
                if -12<y[2]<far and(y[2]<14 or(abs(y[0])*k-6*k<y[2]*.52 and abs(y[1])*k-6*k<y[2]*.30)): return True
            return False
        for a in T:                                                                          # 차: 보이는 것만 남긴다
            K=[]
            for i,fr,c in a.C: tot+=1; seen([a.p(((i+(t/8.)%1.+fr)*a.D)%a.u[-1]) for t,*_ in s.F]) and K.append((i,fr,c))
            s.old.append((a,a.C)); a.C=K; keep+=len(K); K and s.T.append(a)
        def body(src,V,key,V0,topo):
            """걷는 단계 하나의 메시"""
            if key not in BOOK: t,ix=slim(topo,src,V0); me=BOOK[key]=t.copy(); me.vertices.foreach_set('co',V()[ix].astype('f4').ravel()); me.update()
            s.me.append(BOOK[key]); return BOOK[key]
        for wi,a in enumerate(W):                                                            # 걷는 사람: 24(또는 32) 단계 × 계단 비중
            g=a.g; M_=2*g.cad; own=dict(a.own); NP=24 if g.cad==8 else 32
            for i,o in enumerate(a.O):
                tot+=1; Q=[g.at(i*M_+(t/8.)%1.*M_) for t,*_ in s.F]
                if not seen([np.array([*st(*q[:2]),q[2]]) for q in Q],700): continue
                keep+=1; R=[]
                for (t,*_),q in zip(s.F,Q): R.append(((wi,round(((t/8.)%1.*M_/2%1.)*NP)%NP,round(q[4]*3) if i in own else 0),Matrix.Translation((*st(q[0],q[1]),q[2]))@Matrix.Rotation(q[3],4,'Z')@Matrix.Scale(max(min(max(q[5]/.8,0),1)*a.fs,1e-4),4)))
                me=own.get(i) or a.sh; f=Flip(R,lambda k,a=a,me=me,NP=NP,wi=wi:body(me,lambda:a.vert(k[1]/NP,k[2]/3),k,lambda:a.vert(0,0),wi),o,f'w{wi}_{i}'); s.flip.append(f); s.hid.append(o); s.wrap.append((f,a,i,int(t0//8.)))
        for wi,a in enumerate(P):                                                            # 전화하며 도는 사람
            tot+=1; keep+=1; R=[]
            for t,*_ in s.F: a.pose(t%8.); R.append((('p',wi,round(((t/8.)%1.*a.cad%1.)*32)%32),a.o.matrix_world.copy()))
            def V(k,a=a): u=k[2]/32*len(a.C); i=int(u); f=u-i; n=len(a.C); return a.C[i%n]*(1-f)+a.C[(i+1)%n]*f
            s.flip.append(Flip(R,lambda k,a=a:body(a.me,lambda:V(k),k,lambda:V(('p',0,0)),k[:2]),a.o,f'p{wi}')); s.hid.append(a.o)
        if BIRD: B=BIRD.cards([f[0] for f in s.F]); s.flip+=[Flip(R,mesh,o,o.name) for R,mesh,o in B]; s.hid+=[o for *_,o in B]; keep+=len(B); tot+=len(B)
        for o in s.hid: o.matrix_world=FOLD
        print('배우',s.n,keep,'/',tot,'접어 둔 모양',sum(len(f.o) for f in s.flip),'메시',len({m.name for m in s.me}),'면',sum(len(m.polygons) for m in {m.name:m for m in s.me}.values()),round(time.time()-t_,1),'초',flush=True); return s
    def pose(s,i):
        """비행의 i 번째 장"""
        t=s.F[i][0]; [a.pose(t%8.) for a in s.T]; [f.go(i) for f in s.flip]
        for k,(f,a,j,w) in enumerate(s.wrap):
            if int(t//8.)!=w: f.color(tint(a,j,t)); s.wrap[k]=(f,a,j,int(t//8.))
    def __exit__(s,*_):
        for a,L in s.old: a.C=L
        bpy.data.batch_remove([o for f in s.flip for o in f.o.values()])
def aim(c): W4.aim(tuple(c[:3]),tuple(c[3:6]),float(c[6])); bpy.context.view_layer.update()
def shot(p,looks=W4.LOOKN): np.random.seed(7); W4.render4(p,'ext',looks=looks)
def cams(f,out):
    os.makedirs(out,exist_ok=True); W4.engine((800,450),14,7,3)
    for l in open(f):
        n,c=l.strip().split('|'); a,b,z=campus.cam(c); aim((*a,*b,z)); t=time.time(); shot(f'{out}/{n}',['day','dusk']); print('시점',n,round(time.time()-t,1),flush=True)
def path(L,out,k=5):
    """비행 경로 미리보기: 구간마다 k 장을 작게"""
    os.makedirs(out,exist_ok=True); W4.engine((640,360),14,6,3)
    for n in L:
        for i in range(k): aim(C.cam(n,i/(k-1))); shot(f'{out}/{n}_{i}',['day']); print('경로',n,i,flush=True)
def stop(n): return C.STOP[n] if n in C.STOP else import_module('bld_'+n.lower()).STOP
def still(L):
    W4.engine((2560,1440),int(os.environ.get('SPP',140)),8,4); bpy.context.scene.cycles.seed=0
    for n in L: d=f'{OUT}/{n}'; os.makedirs(d,exist_ok=True); s=stop(n); aim((*s[0],*s[1],s[2])); animate(CLK.get(n,0.),n in CLK); t=time.time(); shot(f'{d}/still'); print('정지',n,round(time.time()-t),'초',flush=True)
def fly(L,rev=False):
    W4.engine(tuple(map(int,os.environ.get('FRES','1920x1080').split('x'))),int(os.environ.get('SPP',30)),6,3); bpy.context.scene.cycles.seed=0; st_=int(os.environ.get('STEP',1))
    for n in L:
        q=C.CLIPS[n]; N=int(round(q['T']*24)); d=f'{OUT}/{n}'+('_rev' if rev else ''); os.makedirs(d,exist_ok=True); a_,b_=(n.split('_')+[''])[:2]; t0=CLK.get(b_ if rev else a_,0.); animate(t0)
        with cast(n,rev) as K:
            for i in [*range(0,N,st_),N]:
                j=N-i if rev else i                                                          # j: 카메라 자리, i: 흘러간 장 수
                if os.path.exists(f'{d}/{i:04d}_night.jpg'): continue
                t=time.time(); aim(C.cam(n,j/N)); BIRD and K.pose(i); a=time.time()-t; shot(f'{d}/{i:04d}'); rev and join(n,d,i,j,N); print(n,'거꾸로' if rev else '',i,round(time.time()-t,1),'자리 옮김',round(a,2),flush=True)
def join(n,d,i,j,N,k=9):
    """거꾸로 가는 영상의 마지막 k 장: 카메라 자리가 똑같은 정방향 장으로 천천히 섞어, 도착해서 정지 화면으로 바뀔 때 차와 사람이 튀지 않게 한다"""
    if j>=k: return
    w=1-j/k; w=w*w*(3-2*w)
    for l in W4.LOOKN:
        a,b=f'{d}/{i:04d}_{l}.jpg',f'{OUT}/{n}/{j:04d}_{l}.jpg'
        if os.path.exists(b): Image.blend(Image.open(a),Image.open(b),w).save(a,quality=93,subsampling=0)
def rev(L): fly(L,True)
if __name__=='__main__':
    m=sys.argv[1]; campus.build(); BIRD and BIRD.build(); animate(0)
    if m=='cams': cams(*sys.argv[2:4])
    if m=='path': path(sys.argv[2].split(','),sys.argv[3])
    for q in ([] if m in('cams','path') else [m]): dict(still=still,fly=fly,rev=rev)[q](sys.argv[2].split(','))
    for a in sys.argv[3:] if m not in('cams','path') else []: k,v=a.split('='); dict(still=still,fly=fly,rev=rev)[k](v.split(','))
