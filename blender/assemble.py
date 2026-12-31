"""조립 모션: facade.put() 으로 놓인 부품(b=동, f=층, k=종류, u=층 안 순서)을 진행도 p(0 비어 있음 → 1 완성)에 맞춰 움직인다.
  A=Assembly(); A.pose({'B':.4,'land':1.})     # 말하지 않은 동은 그대로 둔다"""
from lib import *
# 종류별: (시작 기준, 층 비중, 층 안 순서 비중, 걸리는 시간, 날아오는 방식)
KIND={'core':(.00,.30,.00,.16,'rise'),'col':(.02,.42,.03,.10,'grow'),'slab':(.03,.44,.02,.12,'slab'),'room':(.22,.44,.05,.06,'pop'),'light':(.24,.44,.05,.05,'pop'),
      'bay':(.16,.46,.12,.13,'fly'),'fin':(.24,.46,.12,.11,'drop'),'panel':(.20,.46,.12,.13,'fly'),'soffit':(.24,.46,.06,.10,'pop'),'rail':(.40,.44,.06,.08,'drop'),
      'box':(.62,.16,.04,.18,'slide'),'roof':(.74,.0,.10,.14,'drop'),'pv':(.80,.0,.12,.12,'drop'),'land':(.0,.0,.55,.20,'pop'),'tree':(.25,.0,.55,.20,'grow'),'person':(.60,.0,.35,.05,'pop'),'car':(.55,.0,.40,.06,'pop')}
E0=lambda t:1-(1-t)**4                                           # 빠르게 와서 부드럽게 붙는다
BACK=lambda t:1+2.2*(t-1)**3+1.2*(t-1)**2                        # 살짝 지나쳤다가 제자리
TINY=Matrix.Scale(1e-4,4)
class Assembly:
    def __init__(s,floors=12):
        s.G={}
        for o in bpy.data.objects:
            if 'k' in o and 'b' in o: s.G.setdefault(o['b'],[]).append(o)
        for b,L in s.G.items():
            n=len(L); M=np.empty((n,4,4)); T=np.empty((n,2)); W=[]; rs=np.random.RandomState(len(b)*7+n)
            top=max([o.get('f',0) for o in L]+[1])
            for i,o in enumerate(L):
                M[i]=np.array(o.matrix_world); k0,kf,ku,d,w=KIND.get(o['k'],KIND['bay']); T[i]=(k0+kf*o.get('f',0)/max(top,1)+ku*float(o.get('u',0)),d); W.append(w)
            e=T.sum(1).max(); T/=max(e,1.)                       # 마지막 부품이 p=1 에 붙도록
            s.G[b]=dict(o=L,M=M,t=T[:,0],d=T[:,1],w=np.array(W),r=rs.rand(n,3),last=np.full(n,1.))
    def pose(s,P):
        for b,p in P.items():
            g=s.G.get(b)
            if g is None: continue
            x=np.clip((p-g['t'])/g['d'],0,1); ch=np.nonzero(np.abs(x-g['last'])>1e-6)[0]
            for i in ch:
                o,v,w,r,m=g['o'][i],float(x[i]),g['w'][i],g['r'][i],g['M'][i]
                if v<=0: o.matrix_world=Matrix(m)@TINY; continue      # 숨기면 Cycles 가 장면 전체를 다시 읽는다. 접어 두면 위치만 바뀐다
                if v>=1: o.matrix_world=Matrix(m); continue
                q=1-E0(v); L=Matrix.Identity(4)
                if w=='fly': L=Matrix.Translation(((r[0]-.5)*5*q,(9+13*r[1])*q,(r[2]-.35)*9*q))@Matrix.Rotation((r[0]-.5)*1.5*q,4,'Z')@Matrix.Rotation((r[2]-.5)*.9*q,4,'X')
                elif w=='drop': L=Matrix.Translation((0,.8*q,(7+7*r[1])*q))
                elif w=='slide': L=Matrix.Translation((0,(26+10*r[1])*q,0))
                elif w=='slab': L=Matrix.Translation((0,0,-2.2*q))@Matrix.Diagonal((max(E0(v),.01),max(E0(v),.01),1,1))
                elif w=='rise': L=Matrix.Diagonal((1,1,max(E0(v),.01),1))
                elif w=='grow': k=max(BACK(v),.01); L=Matrix.Diagonal((k,k,k,1)) if o['k'] in('tree','land') else Matrix.Diagonal((1,1,max(E0(v),.01),1))
                elif w=='pop': k=max(BACK(v),.01); L=Matrix.Diagonal((k,k,k,1))
                o.matrix_world=Matrix(m)@L
            g['last'][ch]=x[ch]
def blueprint(b,P,nf,fh=4.,z0=0.,col='#9fd8ff',r=.035):
    """먼저 그려지는 빛의 도면선: 층마다 외곽선과 모서리 수직선. draw(q): 0..1 그리기, 1..2 지우기"""
    m=mat('bp_'+b,col,.5,emit=14); C=[]
    def cur(pts,cyc,t):
        c=bpy.data.curves.new('bp','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=1; s=c.splines.new('POLY'); s.points.add(len(pts)-1)
        for q,v in zip(s.points,pts): q.co=(*v,1)
        s.use_cyclic_u=cyc; c.materials.append(m); o=bpy.data.objects.new('bp_'+b,c); o['lg']='glow'; bpy.context.scene.collection.objects.link(o); C.append((o,c,t))
    for f in range(nf+1): cur([(*p,z0+f*fh) for p in P],True,f/nf*.6)
    for i,p in enumerate(P): cur([(*p,z0),(*p,z0+nf*fh)],False,.1+.3*i/len(P))
    def draw(q):
        for o,c,t in C:
            a=min(max((q-t)/.4,0),1); d=min(max((q-1-t)/.4,0),.999)
            if (a,d)!=(c.bevel_factor_end,c.bevel_factor_start): c.bevel_factor_end=max(a,.001); c.bevel_factor_start=min(d,max(a,.001)-.0005)
    return draw
