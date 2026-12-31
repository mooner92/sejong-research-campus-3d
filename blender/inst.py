"""기관 목록과 층 배치. 한 건물에 기관이 층별로 나뉜다. 새 기관은 여기에 한 줄 + inst_<키>.py 하나로 추가한다
층 좌표계(모든 기관 공통): x=0 이 건물 끝면(들어오는 유리), +x 로 걸어 들어간다. y=0 이 오른쪽 창, y=19.6 이 왼쪽 내벽, 동선은 y≈13"""
from lib import *
import os
import exterior as X, interior as I
FH=X.FH
def _edge(P,i,j,z):
    o,q=Vector(P[i]),Vector(P[j]); e=(q-o).normalized(); return I.frame(o,e,Vector((-e.y,e.x)),z),(q-o).length
_fp=None
# ---- 단지 밖 연구원: 건물 하나를 통째로 쓴다. 내부 층판은 건물 한가운데에 놓은 54 x 19.6 m 네모(창작)이고, x 는 긴 변 방향이다
NBR={'KDI':dict(f=3,fh=4.4),'KRIHS':dict(f=4,fh=4.2),'KIPF':dict(f=5,fh=4.4),'KLRI':dict(f=2,fh=3.8),'EPIS':dict(f=2,fh=4.0)}
def nbr(k):
    """(원점, x 방향, y 방향, 바닥 높이)"""
    import area
    s=next(q for q in area.SITES if q['id']==k); P=np.array([p for r in s['footprint'] for p in r],float); best=None
    for a in np.linspace(0,math.pi/2,181):
        e=np.array([math.cos(a),math.sin(a)]); n=np.array([-e[1],e[0]]); u,v=P@e,P@n; A=(u.max()-u.min())*(v.max()-v.min())
        if best is None or A<best[0]: best=(A,e,n,u,v)
    _,e,n,u,v=best
    if np.ptp(v)>np.ptp(u): e,n,u,v=n,-e,v,-u
    c=e*(u.max()+u.min())/2+n*(v.max()+v.min())/2; o=c-e*27-n*9.8; return Vector((*o,0)),Vector((*e,0)),Vector((*n,0)),float(s.get('z',0))+NBR[k]['f']*NBR[k]['fh']+.35
def foot(b):
    global _fp
    if b in('A','K'): F=frame(b,7 if b=='A' else 4); return [tuple((F@Vector((x,y,0)))[:2]) for x,y in((0,0),(54,0),(54,21.1),(0,21.1))]
    if b in NBR: o,e,n,_=nbr(b); return [tuple((o+e*x+n*y)[:2]) for x,y in((0,0),(54,0),(54,19.6),(0,19.6))]
    _fp=_fp or X.footprints(); return _fp[b]
# 동별: 벽선(꼭짓점 번호), 방 칸막이, 끝, 들어오는 지점(로컬 x,y), 동 색
APP=[((-24,47,5.5),(1,16,1.2),24),((-15.5,21,2.4),(8,12.3,1.5),21)]      # 건물 사이로 날아와 끝면으로 돌아 들어가는 경로(층 로컬)
BLD={'B':dict(PX=[18,35,52,69],END=87.0,gate=(-5.4,13.2),dir=(1,0),app=APP,color='#4a90c2'),
     'C':dict(PX=[17,33],END=49.5,gate=(-6.7,13.6),dir=(1,0),app=APP,color='#3fa66a'),
     'D':dict(PX=[18,36],END=52.6,gate=(-26,30),dir=(.79,-.613),app=[((-62,12,5.5),(-20,24,1.4),24),((-43,39.5,2.4),(-13,20,1.5),21)],color='#e08a2c')}
for _k in NBR: BLD[_k]=dict(PX=[18,36],END=54.0,gate=(-6,13),dir=(1,0),app=APP,color='#8f7fd6')
BLD['A']=dict(PX=[18,36],END=54.0,gate=(-6,13.2),dir=(1,0),app=[],color='#c8443a'); BLD['K']=dict(PX=[18],END=36.0,gate=(-6,13),dir=(1,0),app=[],color='#4a90c2')
def frame(b,f):
    if b=='A': import importlib; return importlib.import_module('inst_lobby').FRAME() if f=='lobby' else importlib.import_module('bld_a').frame(f+1)
    if b=='K': import importlib; return importlib.import_module('annex').F5()
    if b in NBR: o,e,n,z=nbr(b); return I.frame(o,e,n,z)
    z=f*FH+.35
    if b=='B': return I.frame(I.BO,I.BE1,I.BE2,z)
    return _edge(foot(b),4,5,z)[0] if b=='C' else _edge(foot(b),3,4,z)[0]
# 키: 이름, 동, 층(사람이 부르는 층수), 들어가 보는 층(0부터), 층 정보 근거
# src: 확인=공식 주소나 사용자 확인(2026-12-29: 교통연 G~4층, 산업연이 C동 맨 위, 나머지는 G~4/5~7/8~11 구분), 임시=확인 대기
INST={
 'KOTI':dict(PX=[18,36],END=54.0,ko='한국교통연구원',b='B',fl=(1,4),ft='G~4층',f=2,src='확인'),
 'STEPI':dict(PX=[18,36],END=54.0,ko='과학기술정책연구원',b='B',fl=(5,7),f=5,src='확인'),
 'KEI':dict(ko='한국환경연구원',b='B',fl=(8,11),f=8,src='확인'),
 'KIEP':dict(ko='대외경제정책연구원',b='C',fl=(1,4),ft='G~4층',f=2,src='확인'),
 'KLI':dict(ko='한국노동연구원',b='C',fl=(5,7),f=5,src='확인'),
 'KIET':dict(ko='산업연구원',b='C',fl=(8,11),ft='8~11층',f=7,src='확인'),
 'KIHASA':dict(ko='한국보건사회연구원',b='D',fl=(1,5),f=2,src='확인'),
 'NYPI':dict(ko='한국청소년정책연구원',b='D',fl=(6,7),f=6,src='확인'),
 'KRIVET':dict(ko='한국직업능력연구원',b='D',fl=(8,12),f=7,src='확인'),
 # A동(연구지원동): 두 연구회와 공용 공간. 별관은 단지 밖(한누리대로 411)이라 워프로 간다
 'NRC':dict(ko='경제·인문사회연구회',b='A',fl=(8,9),ft='3, 4, 8, 9층',f=7,src='확인'),
 'NST':dict(ko='국가과학기술연구회',b='A',fl=(5,7),f=5,src='확인'),
 'LOBBY':dict(ko='로비와 대강당',b='A',fl=(1,2),ft='공용 공간',f='lobby',src='확인'),
 'KACCC':dict(ko='국가기후위기적응센터',b='K',fl=(5,5),ft='별관 5층',f=4,src='확인'),
 # 단지 밖(층 정보 없음: ft 를 비운다)
 'KDI':dict(ko='한국개발연구원',b='KDI',fl=(1,1),ft='',f=0,src='확인'),
 'KRIHS':dict(ko='국토연구원',b='KRIHS',fl=(1,1),ft='',f=0,src='확인'),
 'KIPF':dict(ko='한국조세재정연구원',b='KIPF',fl=(1,1),ft='',f=0,src='확인'),
 'KLRI':dict(ko='한국법제연구원',b='KLRI',fl=(1,1),ft='',f=0,src='확인'),
 'EPIS':dict(ko='농림수산식품교육문화정보원',b='EPIS',fl=(1,1),ft='',f=0,src='확인'),
}
def ready():
    """내부가 완성된 기관(파일이 있고 정상적으로 읽히며 LABS·build 가 있는 것)"""
    o=[]
    for k in INST:
        if not os.path.exists(f'{ROOT}/blender/inst_{k.lower()}.py'): continue
        try: m=module(k); assert m.LABS and m.build; o.append(k)
        except Exception as e: print('건너뜀',k,type(e).__name__,e)
    return o
def module(k):
    import importlib; return importlib.import_module('inst_'+k.lower())
def room(k):
    import real; q=INST[k]
    if k=='LOBBY': return module(k).room()
    B=BLD[q['b']]; F=frame(q['b'],q['f']); inv=F.inverted()
    return real.Room(F,q.get('PX',B['PX']),q.get('END',B['END']),[tuple((inv@Vector((*p,0)))[:2]) for p in foot(q['b'])],(0,0) if k=='KEI' or q['b'] in('A','K') else (0,1),k)
