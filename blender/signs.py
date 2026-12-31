"""동 글자(붉은 A·B·C·D)와 A동 광장 쪽 벽의 두 연구회 간판. 모양과 자리는 2025~2026년 사진(ref2/ext_00, ext_01, ext_02)의 패널 줄눈에 맞춰 읽었다
  letter('B')            글자 높이 2.3 m. 원점은 밑변 가운데, 벽 바깥면이 y=0. 벽(Edge)의 mx(a,z,y) 에 그대로 얹는다
  nrc(put) · nst(put)    put(메시, s, z, y) 로 조각을 하나씩 놓는다. s 는 A동 앞뒤 좌표(lib.st), 조각의 원점은 왼쪽 아래"""
from lib import *
import facade as K
from mathutils.geometry import tessellate_polygon
def mats():
    K.mats()
    try: 'sg_red' in M and M['sg_red'].name
    except ReferenceError: [M.pop(q) for q in list(M) if q[:3]=='sg_']
    m=lambda n,c,r=.42,t=.15:K.metal(n,c,r,t,jit=.01,tilt=.003,wave=0,streak=0)
    m('sg_red','#c4473a'); m('sg_white','#e3e4ea'); m('sg_rail','#8f959c',.4,.5); m('sg_dark','#3b4045'); m('sg_orange','#dc9c78'); m('sg_green','#5fa88b'); m('sg_blue','#0c5cb4'); m('sg_wine','#961338'); m('sg_navy','#101a40')
def arc(cx,cy,rx,ry,a,b,n=14): return [(cx+rx*math.cos(math.radians(a+(b-a)*i/n)),cy+ry*math.sin(math.radians(a+(b-a)*i/n))) for i in range(n+1)]
def ribbon(P,h):
    """꺾은선을 따라 폭 2h 의 띠(이어진 외곽선 하나)"""
    P=[Vector(p) for p in P]; L,R=[],[]
    for i,p in enumerate(P): d=((p-P[i-1]).normalized() if i else Vector((0,0)))+((P[i+1]-p).normalized() if i<len(P)-1 else Vector((0,0))); d.normalize(); n=Vector((-d.y,d.x))*h; L.append(tuple(p+n)); R.append(tuple(p-n))
    return L+R[::-1]
_mir=lambda P,w:[(w-x,y) for x,y in P]
# 높이 1 기준의 외곽선 [바깥, 구멍..]. n·s·t 는 소문자 높이가 1
_a=[(.165+.3525*y,y) for y in(.21,.33)]
GL={'A':(.83,[[(0,0),(.165,0),_a[0],*_mir([_a[0]],.83),(.665,0),(.83,0),(.4775,1),(.3525,1)],[_a[1],*_mir([_a[1]],.83),(.415,.709)]]),
    'B':(.76,[[(0,0),*arc(.49,.27,.27,.27,-90,70),*arc(.46,.76,.24,.24,-70,90),(0,1)],[(.15,.135),*arc(.441,.299,.164,.164,-90,90),(.15,.463)],[(.15,.597),*arc(.411,.731,.134,.134,-90,90),(.15,.865)]]),
    'C':(.76,[[*arc(.38,.62,.38,.38,18,180),*arc(.38,.38,.38,.38,180,342),*arc(.38,.38,.23,.24,342,180),*arc(.38,.62,.23,.24,180,18)]]),
    'D':(.78,[[(0,0),*arc(.40,.38,.38,.38,-90,0),*arc(.40,.62,.38,.38,0,90),(0,1)],[(.15,.14),*arc(.385,.38,.24,.24,-90,0),*arc(.385,.62,.24,.24,0,90),(.15,.86)]]),
    'N':(.97,[[(0,0),(.15,0),(.15,.765),(.82,0),(.97,0),(.97,1),(.82,1),(.82,.235),(.15,1),(0,1)]]),
    'R':(.93,[[(0,0),(.145,0),(.145,.38),(.532,.38),(.755,0),(.93,0),*arc(.54,.69,.31,.31,-62,90),(0,1)],[(.145,.525),*arc(.54,.69,.165,.165,-90,90),(.145,.855)]]),
    'Cr':(.86,[[*arc(.5,.5,.5,.5,45,315,36),*arc(.5,.5,.355,.355,315,45,36)]]),
    'n':(.81,[[(0,0),(.23,0),(.23,.79),*arc(.41,.60,.17,.20,90,0,8),(.58,0),(.81,0),*arc(.42,.61,.39,.39,0,90),(0,.97)]]),
    's':(.69,[ribbon([(.64,.893),*arc(.30,.715,.18,.178,90,244),*arc(.39,.285,.18,.178,64,-90),(.04,.107)],.107)]),
    't':(.62,[[(0,.86),(.15,.86),*arc(.42,.27,.27,.27,180,270),(.62,0),(.62,.185),*arc(.47,.285,.10,.10,270,180,8),(.37,.86),(.62,.86),(.62,1.04),(.37,1.04),(.37,1.26),(.15,1.26),(.15,1.04),(0,1.04)]]),
    # 두 연구회 마크(m)
    'dome':(0,[arc(.90,0,.90,.74,0,180,40)]),'half':(0,[arc(.48,0,.42,.44,0,180,28)]),'bowl':(0,[arc(1.34,0,.42,.44,180,360,28)]),
    'pill':(0,[arc(.41,0,.41,.41,90,270,24)+arc(1.57,0,.41,.41,-90,90,24)]),'disc':(0,[arc(2.07,0,.40,.40,0,360,40)[:-1]]),'lens':(0,[arc(1.57,0,.41,.41,-51,51,14)+arc(2.07,0,.40,.40,127.2,232.8,14)])}
def area2(P): return sum(P[i-1][0]*P[i][1]-P[i][0]*P[i-1][1] for i in range(len(P)))
def plate(g,h,y0,y1,mt,mid=False):
    """외곽선을 y0..y1 두께의 판으로. 밖에서 보아 바로 읽히도록 가로를 뒤집어 놓는다(Edge 의 로컬 +x 는 왼쪽)"""
    def fn(k):
        w,C=GL[g]; P=[]
        for i,c in enumerate(C):
            c=[(x*h-(w*h/2 if mid else 0),y*h) for x,y in c]; c=[p for j,p in enumerate(c) if math.dist(p,c[j-1])>1e-5]; P.append(c if (area2(c)>0)==(i==0) else c[::-1])
        A=[p for c in P for p in c]; T=[t if area2([A[j] for j in t])>0 else t[::-1] for t in map(tuple,tessellate_polygon([[Vector((*p,0)) for p in c] for c in P]))]
        k.add([(-x,y1,z) for x,z in A],[t for t in T if abs(area2([A[j] for j in t]))>1e-9],mt)
        for c in P: n=len(c); k.add([(-x,y0,z) for x,z in c]+[(-x,y1,z) for x,z in c],[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)],mt)
    return K.cached(('sg',g,h,y0,y1,mt,mid),fn,origin='')
def letter(g,h=2.3,d=.12): mats(); return plate(g,h,.004,d,'sg_red',True)
def rail(w,h): return K.cached(('sgr',w,h),lambda k:k.cb(-w,0,.002,.09,0,h,'sg_rail',.004),origin='')
def nrc(put):
    """마크와 NRC. 창과 날개벽 사이의 민벽, 9층 창 윗선 높이"""
    mats(); put(rail(5.8,.33),6.9,42.95,0)
    for g,s in(('N',4.75),('R',3.43),('Cr',2.31)): put(plate(g,1.17,.09,.20,'sg_white'),s,42.58,0)
    for g,m,y in(('dome','sg_dark',.19),('half','sg_orange',.202),('bowl','sg_green',.19)): put(plate(g,1.,.09,y,m),6.85,43.02,0)
def nst(put):
    """알약 모양 마크와 nst. 7층 높이"""
    mats(); put(rail(2.65,.39),6.,33.56,0)
    for g,s in(('n',6.27),('s',5.),('t',3.92)): put(plate(g,1.33,.09,.21,'sg_white'),s,33.12,0)
    for g,m,y in(('disc','sg_wine',.19),('pill','sg_blue',.20),('lens','sg_navy',.208)): put(plate(g,1.,.02,y,m),5.,35.52,0)
