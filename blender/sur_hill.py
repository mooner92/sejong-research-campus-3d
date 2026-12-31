"""정자 언덕: 단지 북서쪽 건널목 앞 공원의 물방울 모양 언덕과 꼭대기의 팔각정
===============================================================================
build()          언덕(솟은 땅), 감아 오르는 흙길 두 줄, 나무 계단, 꼭대기 마당과 정자, 둘레 산책로, 풀밭의 S자 줄 심기 둘, 남쪽 작은 정원, 나무와 사람
lift(X,Y,B,z)    [sur_land 가 부른다] 바닥 높이 B 위에 언덕을 얹은 높이. 언덕 안에서는 땅을 .35 m 낮춰 두고(EMB) 여기서 만든 촘촘한 겉면(칸 .3 m)이 덮는다
tone(X,Y,C,L,n)  [sur_land 가 부른다] 땅 색 지도의 언덕과 둘레 풀밭 색      zone()  [sur_wood 가 부른다] 배경 나무와 풀이 비켜 갈 다각형들
reach()          찻길 쪽 자락은 build() 가 길 부품의 보도 가장자리까지 밀어 붙인다(길을 옮기면 저절로 따라간다). 그래서 sur_road 뒤에 불러야 한다
rim·bank·tuck    땅 메시의 칸이 성겨(1.7 m) 둘레 길, 보도와의 사이에 생기는 틈을 막는다: 겉면 끝의 테두리, 둘레 길 바깥의 풀 둑, 길 밑의 땅 누르기
WAYS             지도에 있는 이 언덕의 보행로 번호. sur_land 의 납작한 산책로에서 뺀다(여기서 언덕에 맞춰 만든다)
[근거]  평면: OpenStreetMap 의 보행로와 위성사진 계측. 흙길과 둘레 길은 위성사진의 직각 단면에 맞춰 가운뎃선을 옮겼다(2026-12-30, 많게는 2 m). 흙길·계단·둘레 길의 밝기도 옆 풀과의 비를 위성사진에 가깝게 맞췄다
        계단: 건널목 옆 보도 (-220.7,-17.3) 에서 흙길과 만나는 참 셋을 지나 마당까지, 수평 거리 14.1 + 12.1 + 6.7 + 6.9 m, 단 수는 stairs() 가 높이 차에서 센다(한 단 .15 m 안팎)
        높이: 공개 고도 자료(Copernicus GLO-30, 30 m 칸)에서 언덕 자리의 가장 높은 값이 46.6 m, 단지 바닥이 약 32 m 라 꼭대기는 적어도 14.6 m 위. 30 m 칸으로 뭉개진 값이라 실제는 이보다 낮지 않다
              북서쪽은 마당에서 둘레 길까지 26 m 뿐이라, 풀이 버티는 비탈(1:1.7 안팎)로는 16 m 를 넘기 어렵다. 둘 사이에서 ZT=15.0(단지 바닥 기준)으로 잡았다
              그러면 건널목 쪽 보도(약 1 m, area.RZ 로 다시 정한 높이)에서 14 m, 북서쪽 둘레 길에서 15 m 남짓 솟는다
        정자: 위성사진의 지붕과 그림자가 여덟 모, 지름 약 7.2 m, 잿빛 지붕. 기둥·난간·기와의 생김새는 확인하지 못해 단지의 정자(land.jeongja)를 따랐다
===============================================================================
"""
from lib import *
import os
from PIL import Image,ImageDraw
F4='f4'; rng=np.random.RandomState; WAYS=(456150577,456150578,456150579,456150580,456150581,1241030740)
ZT=15.0; EMB=.35
PA=[(-303.8,-45.1),(-300.6,-46.9),(-298.8,-50.2),(-298.5,-53.8),(-297.9,-57.5),(-296.9,-61.2),(-295.6,-64.8),(-293.7,-67.9),(-291.6,-70.7),(-289.0,-73.2),(-285.9,-75.4),(-282.7,-76.6),(-278.9,-76.4),(-275.7,-74.7),(-273.1,-72.1),(-270.9,-69.3),(-268.9,-66.4),(-266.9,-63.4),(-264.7,-60.6),(-262.4,-57.8),(-260.3,-55.0),(-258.2,-52.1),(-256.2,-49.2),(-254.2,-46.2),(-252.5,-43.0),(-250.9,-39.8),(-249.3,-36.5),(-247.5,-33.5),(-245.6,-30.5),(-243.6,-27.6),(-241.4,-24.7),(-239.3,-21.8),(-237.2,-18.9),(-235.2,-15.9),(-233.5,-12.6),(-233.2,-8.9),(-235.0,-5.8),(-238.0,-3.9),(-241.4,-3.0),(-245.0,-2.5),(-248.6,-2.4),(-252.4,-2.6),(-256.2,-3.4),(-259.8,-4.6),(-263.2,-6.4),(-266.4,-8.4),(-269.3,-10.5),(-272.0,-13.0),(-274.4,-15.6),(-276.8,-18.5),(-279.0,-21.5),(-281.1,-24.7),(-283.0,-28.1),(-284.5,-31.7),(-285.6,-35.3),(-286.2,-39.0),(-286.3,-42.6),(-286.0,-46.2),(-285.5,-49.7),(-284.6,-53.1),(-282.4,-55.9),(-279.0,-57.3),(-275.3,-56.1),(-272.7,-53.3),(-270.7,-50.3),(-268.9,-47.2),(-266.9,-44.2),(-264.5,-41.4),(-262.3,-38.6),(-260.3,-35.5),(-258.3,-32.5),(-256.4,-29.5),(-254.3,-26.6),(-252.4,-23.7),(-251.6,-20.4),(-253.8,-18.3),(-257.3,-19.4),(-260.3,-21.7),(-262.7,-24.5),(-263.0,-25.0)]      # 흙길 1: 둘레 길 서쪽 → 두 바퀴 가까이 → 마당 북쪽
PB=[(-287.3,-8.5),(-287.2,-12.4),(-288.4,-15.9),(-289.7,-19.3),(-291.1,-22.8),(-292.3,-26.3),(-293.3,-29.9),(-294.1,-33.5),(-294.5,-37.2),(-294.6,-40.9),(-294.4,-44.5),(-294.2,-48.1),(-293.8,-51.7),(-293.1,-55.3),(-292.1,-58.9),(-291.0,-62.5),(-289.3,-65.9),(-286.8,-68.9),(-283.5,-70.7),(-279.7,-70.7),(-276.4,-69.1),(-273.6,-66.5),(-271.4,-63.6),(-269.4,-60.6),(-267.5,-57.6),(-265.6,-54.6),(-263.4,-51.8),(-261.0,-49.1),(-259.0,-46.1),(-257.2,-43.1),(-255.4,-40.1),(-253.8,-36.9),(-252.3,-33.7),(-250.8,-30.5),(-249.3,-27.3),(-247.5,-24.3),(-245.3,-21.5),(-243.8,-18.1),(-244.0,-14.7),(-246.4,-12.1),(-249.9,-11.5),(-253.4,-12.2),(-256.7,-13.7),(-259.7,-15.9),(-262.5,-18.2),(-265.3,-20.6),(-267.7,-23.4),(-269.9,-26.2),(-272.0,-29.2),(-273.9,-32.2),(-275.4,-35.6),(-276.0,-39.2),(-274.8,-42.4),(-271.7,-42.6),(-269.7,-39.8),(-268.7,-36.1),(-268.3,-34.5)]      # 흙길 2: 둘레 길 북서쪽 → 마당 남쪽
FOOT=[(-239.0,-33.0),(-237.5,-30.4),(-235.3,-27.3),(-231.8,-23.2),(-227.3,-17.5),(-221.3,-9.5),(-215.6,0.7),(-219.0,5.7),(-224.3,8.9),(-230.4,10.4),(-236.6,11.0),(-242.2,11.5),(-247.6,11.4),(-252.7,10.9),(-257.5,10.2),(-262.0,9.0),(-266.2,7.2),(-270.1,5.2),(-273.7,3.1),(-277.0,0.7),(-280.1,-1.6),(-283.0,-4.1),(-285.7,-6.7),(-288.2,-9.4),(-290.5,-12.3),(-292.5,-15.4),(-294.2,-18.6),(-295.8,-22.0),(-297.2,-25.5),(-298.2,-29.2),(-299.2,-33.0),(-300.0,-37.0),(-300.7,-41.2),(-301.5,-45.8),(-301.5,-50.6),(-301.2,-55.6),(-300.7,-61.1),(-299.5,-66.7),(-297.3,-72.2),(-294.2,-77.3),(-290.2,-81.9),(-285.0,-84.7),(-278.1,-82.5),(-270.4,-72.4),(-265.4,-65.7),(-262.0,-62.0),(-259.3,-59.2),(-257.3,-55.3),(-255.3,-53.7),(-253.7,-51.7),(-252.1,-50.2),(-250.8,-48.5),(-249.6,-46.8),(-248.8,-44.9),(-247.3,-43.7),(-246.1,-42.2),(-244.8,-40.6),(-243.5,-39.0),(-243.0,-37.0),(-241.0,-35.2)]      # 언덕 자락
RING=[(-271.8,-88.6),(-275.6,-89.1),(-279.3,-89.3),(-282.9,-89.0),(-286.7,-88.1),(-290.1,-86.5),(-293.2,-84.2),(-295.8,-81.3),(-298.0,-78.0),(-299.7,-74.5),(-300.9,-70.9),(-301.9,-67.3),(-302.6,-63.6),(-303.1,-59.9),(-303.4,-56.1),(-303.6,-52.4),(-303.7,-48.6),(-303.5,-44.8),(-303.0,-41.0),(-302.2,-37.2),(-301.2,-33.5),(-300.2,-29.9),(-299.0,-26.3),(-297.5,-22.9),(-295.9,-19.6),(-294.1,-16.5),(-292.0,-13.5),(-289.7,-10.7),(-287.3,-8.0),(-284.6,-5.4),(-281.8,-2.9),(-279.0,-0.6),(-276.1,1.7),(-273.0,3.8),(-269.8,5.6),(-266.5,7.1),(-263.2,8.4),(-259.9,9.6),(-256.4,10.7),(-252.7,11.5),(-249.2,12.1),(-245.6,12.5),(-241.9,12.6),(-238.2,12.5),(-234.5,12.3),(-230.8,12.0),(-227.2,11.4),(-223.8,10.4),(-220.5,8.9),(-217.5,6.7),(-214.9,4.0),(-212.9,0.9),(-211.5,-2.5),(-210.7,-6.1),(-210.0,-9.7),(-209.9,-10.2)]      # 둘레 산책로 가운뎃선(길 쪽 끝 → 서쪽 → 북쪽 → 건널목 쪽 끝)
RING0=[(-271.9,-87.4),(-275.7,-87.8),(-279.2,-88.0),(-282.6,-87.5),(-286.0,-86.5),(-289.1,-84.9),(-292.0,-82.8),(-294.5,-80.2),(-296.8,-77.2),(-298.6,-74.0),(-300.1,-70.6),(-301.3,-67.1),(-302.1,-63.5),(-302.8,-59.9),(-303.2,-56.1),(-303.5,-52.4),(-303.5,-48.6),(-303.2,-44.8),(-302.7,-41.0),(-302.0,-37.3),(-301.2,-33.5),(-300.4,-29.8),(-299.4,-26.2),(-298.1,-22.7),(-296.6,-19.3),(-295.0,-15.9),(-293.0,-12.8),(-290.8,-9.8),(-288.5,-6.9),(-285.8,-4.2),(-282.9,-1.6),(-280.0,0.8),(-277.0,3.0),(-273.8,5.1),(-270.6,7.0),(-267.3,8.7),(-263.9,10.2),(-260.5,11.5),(-256.7,12.4),(-252.8,12.9),(-248.8,13.3),(-245.0,13.4),(-241.3,13.2),(-237.6,13.0),(-233.9,12.7),(-230.2,12.4),(-226.6,11.7),(-223.2,10.5),(-219.9,8.8),(-217.1,6.3),(-214.7,3.5),(-212.9,0.3),(-211.7,-3.1),(-210.7,-6.6),(-209.9,-10.2)]      # 배경 나무 자리(zone)와 구워 둔 땅 색이 쓰는 앞선 계측값. 바꾸면 나무를 다시 심는다
YARD=[(-265.2,-23.2),(-260.0,-23.75),(-258.4,-26.25),(-263.0,-34.2),(-266.4,-38.4),(-271.6,-42.2),(-274.6,-39.3),(-273.2,-34.0),(-269.4,-27.6)]      # 꼭대기 마당
PAV=(-268.2,-33.4,3.42)                                                                      # 정자 가운데와 처마까지(변의 가운데) 거리
FL=[(-220.7,-17.3),(-232.8,-9.9),(-234.7,-9.4),(-244.9,-15.9),(-246.3,-16.8),(-252.0,-20.4),(-253.4,-21.3),(-259.2,-25.0)]      # 계단: 밑·끝이 번갈아(네 줄)
PX=lambda L:[(-343+.17*a,53-.17*b) for a,b in L]                                             # 위성사진 조각(sat_hill, 1000 화소 = 170 m)에서 읽은 점
NE=[(-273.0,3.8),(-269.8,7.4),(-266.8,9.5),(-264.0,11.7),(-261.3,14.1),(-258.8,16.6),(-256.4,19.5),(-254.1,22.3),(-252.0,25.2),(-249.8,28.1),(-247.6,31.1),(-245.4,34.1),(-243.6,37.1),(-241.8,40.3),(-239.8,43.6),(-237.8,46.6),(-236.1,49.7),(-234.5,52.9),(-232.9,56.0),(-231.6,59.3),(-230.4,62.6),(-229.4,65.8),(-228.5,69.2),(-227.5,72.7),(-225.8,75.7),(-224.7,79.0),(-223.9,82.5),(-223.1,86.0),(-222.6,89.6),(-223.2,93.1),(-223.9,96.6),(-225.2,100.1),(-226.0,102.0)]      # 둘레 길에서 북동으로 가서 강변길과 만난다
NE0=PX([(430,267),(455,250),(490,222),(520,190),(556,145),(585,108),(606,70),(622,46)])+[(-232.,55.),(-227.9,63.7),(-224.6,75.),(-223.8,86.),(-224.6,97.),(-226.,102.)]      # 배경 나무 자리(zone)와 구워 둔 땅 색이 쓰는 앞선 계측값. 바꾸면 나무를 다시 심는다
SW=[(-303.5,-44.8),(-305.6,-48.3),(-306.9,-51.7),(-308.2,-54.9),(-309.9,-57.8),(-311.7,-60.8),(-313.7,-63.7),(-315.8,-66.6),(-317.8,-69.5),(-320.0,-72.4),(-322.3,-75.2),(-324.6,-78.0),(-327.1,-80.4),(-329.8,-82.7),(-332.6,-85.0),(-335.2,-87.6),(-337.6,-90.2),(-340.0,-92.3),(-343.2,-93.8),(-346.4,-95.3),(-349.7,-96.8),(-353.1,-98.3),(-356.2,-99.3),(-359.2,-100.8),(-362.4,-101.5),(-366.0,-102.0),(-367.0,-102.0)]      # 둘레 길에서 남서로 가서 강변길과 만난다
SW0=PX([(231,600),(215,640),(195,670),(160,715),(110,772),(60,815)])+[(-338.5,-92.8),(-346.,-97.),(-353.,-100.8),(-359.,-102.6),(-367.,-102.)]      # 배경 나무 자리(zone)와 구워 둔 땅 색이 쓰는 앞선 계측값. 바꾸면 나무를 다시 심는다
LINK=PX([(178,299),(196,312),(225,332),(262,358),(300,381)])                                           # 강변길에서 들어오는 잿빛 포장
G1=PX([(72,815),(84,842),(100,870),(118,898),(135,916)])+[(-316.5,-107.5),(-311.5,-112.6),(-306.,-117.5),(-301.,-121.8)]; G2=PX([(133,917),(165,903),(205,876),(240,846),(272,812)])      # 정원 둘레의 밝은 길
S1=PX([(488,24),(505,48),(513,78),(505,104),(480,124),(440,133),(400,138),(370,152),(356,178),(362,206),(376,222)]); S2=PX([(46,700),(86,692),(118,674),(136,644),(145,604),(138,572),(120,540),(117,516),(134,503),(160,506),(180,524),(186,552)])      # S자 줄 심기 둘의 가운뎃선
GARD=PX([(212,676),(226,712),(246,760),(264,800),(256,816),(222,848),(186,876),(140,902),(122,884),(100,850),(92,822),(130,786),(168,740),(196,702)])      # 정원
# ================================================================ 모양
def sm(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def smooth(p,st_=.5,it=10,close=False):
    """꺾은선을 st_ m 간격으로 나누고 it 번 둥글린다"""
    p=np.array(p,float); q=[p[0]]
    for a,b in zip(p,p[1:]): k=max(1,int(math.ceil(math.dist(a,b)/st_))); q+=[a+(b-a)*(i+1)/k for i in range(k)]
    q=np.array(q)
    for _ in range(it): q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
    return q
def arcs(p): return np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
def pdist(x,y,p,close=True,R=None):
    """꺾은선(다각형)까지의 거리와 선 위 자리. R 을 주면 그 안쪽만 재고 나머지는 1e9 로 둔다(빠르다)"""
    if R is not None:
        q=np.array(list(p)+([p[0]] if close else []),float); l=arcs(q); D=np.full(x.size,1e9); A=np.zeros(x.size); X_,Y_=x.ravel(),y.ravel()
        for i in range(0,len(q)-1,14):
            c=q[i:i+15]; j=np.nonzero((X_>c[:,0].min()-R)&(X_<c[:,0].max()+R)&(Y_>c[:,1].min()-R)&(Y_<c[:,1].max()+R))[0]
            if len(j): d,a=pdist(X_[j],Y_[j],c.tolist(),False); m=(d<D[j])&(d<R); D[j[m]]=d[m]; A[j[m]]=a[m]+l[i]
        return D.reshape(x.shape),A.reshape(x.shape)
    D=np.full(x.shape,1e9); A=np.zeros(x.shape); q=list(p)+([p[0]] if close else []); L=0.
    for a,b in zip(q,q[1:]):
        a,b=np.array(a,float),np.array(b,float); d=b-a; l=float(np.hypot(*d))
        if l<1e-9: continue
        t=np.clip(((x-a[0])*d[0]+(y-a[1])*d[1])/l/l,0,1); r=np.hypot(x-a[0]-d[0]*t,y-a[1]-d[1]*t); m=r<D; D=np.where(m,r,D); A=np.where(m,L+t*l,A); L+=l
    return D,A
def pip(x,y,p):
    o=np.zeros(x.shape,bool)
    for a,b in zip(p,list(p[1:])+[p[0]]):
        if a[1]!=b[1]: o^=((a[1]>y)!=(b[1]>y))&(x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])
    return o
def foot(): 
    if not hasattr(foot,'p'): q=smooth(FOOT+FOOT[:3],.8,8); foot.p=[tuple(v) for v in q[2:-4]]; foot.p=foot.p[:max(i for i,v in enumerate(foot.p) if math.dist(v,foot.p[0])>.5)]
    return foot.p
_T={}
def tracks(B0):
    """흙길 두 줄과 계단의 높이. B0(x,y): 언덕을 얹기 전 땅 높이. 계단은 네 줄의 기울기가 같고, 흙길은 계단과 만나는 참에서 그 높이를 지난다"""
    if _T: return _T
    at=lambda q:float(B0(np.array([q[0]]),np.array([q[1]]))[0]); l=[math.dist(FL[i],FL[i+1]) for i in range(0,8,2)]; z0=at(FL[0])+.02; r=(ZT-z0)/sum(l); zs=[]; z=z0
    for i in range(4): zs+=[z,z+r*l[i]]; z=zs[-1]
    mid=lambda i:(np.array(FL[i])+np.array(FL[i+1]))/2
    for k,P,cr in(('a',PA,((1,.0),(5,.0))),('b',PB,((3,.0),))):
        p=smooth(P,.5,8); L=arcs(p); B=B0(p[:,0],p[:,1]); xs,fs=[0.],[0.]
        for i,_ in cr: j=np.hypot(*(p-mid(i)).T).argmin(); xs.append(L[j]); fs.append((zs[i]-B[j])/(ZT-B[j]))
        end=L[np.nonzero(np.hypot(*(p-np.array([(-262.6,-24.2) if k=='a' else (-271.4,-42.6)])).T)<1.4)[0][0]]; xs.append(end); fs.append(1.)
        if k=='a': xs.insert(2,L[np.hypot(*(p-(-285.6,-46.)).T).argmin()]); fs.insert(2,fs[1]+.12)
        else: xs.insert(1,L[np.hypot(*(p-(-294.,-41.)).T).argmin()]); fs.insert(1,.25)
        F=np.interp(L,xs,fs); w=np.hanning(27)[1:-1]; w/=w.sum(); F=np.convolve(np.pad(F,12,'edge'),w,'valid'); F=np.clip(F,0,1); z=B+(ZT-B)*F; z=np.maximum.accumulate(z); _T[k]=(p,L,z)
    _T['s']=zs; return _T
def near(x,y,k):
    """흙길 k 까지의 거리와 그 자리 길 높이"""
    p,L,z=_T[k]; q=p[::2].tolist()+[p[-1].tolist()]; d,A=pdist(x,y,q,False,5.); l=arcs(np.array(q)); return d,np.interp(A*L[-1]/l[-1],L,z)
def ramps(x,y):
    """계단 네 줄: (앞뒤로 벗어난 거리, 옆 거리, 그 자리 계단 높이)"""
    for i in range(0,8,2): p,q=np.array(FL[i]),np.array(FL[i+1]); l=math.dist(p,q); u=(q-p)/l; t=(x-p[0])*u[0]+(y-p[1])*u[1]; yield np.maximum(-t,t-l),np.abs(-(x-p[0])*u[1]+(y-p[1])*u[0]),_T['s'][i]+(_T['s'][i+1]-_T['s'][i])*np.clip(t/l,0,1)
def body(B0):
    """길, 계단, 자락, 마당의 높이를 못 박고 그 사이를 팽팽한 막처럼 잇는다(성긴 칸에서 촘촘한 칸으로 풀어 내려간다) → .5 m 격자"""
    tracks(B0); x0,y0,x1,y1=BOX; U=None
    for d in(4.,2.,1.,.5):
        X,Y=np.meshgrid(np.arange(x0,x1+.01,d),np.arange(y0,y1+.01,d)); B=B0(X,Y); F=pip(X,Y,foot()); Q=pip(X,Y,YARD)|(pdist(X,Y,YARD)[0]<max(.6,d*.4)); fix=~F; V=B.copy(); r=max(.55,d*.5)
        for e,v,z in ramps(X,Y): m=F&(e<0)&(v<max(1.3,d*.5)); V[m]=z[m]; fix|=m
        for k in 'ab': g,z=near(X,Y,k); m=F&(g<r); V[m]=z[m]; fix|=m
        V[Q]=ZT; fix|=Q; q=V.copy() if U is None else grid(U,X,Y); q[fix]=V[fix]
        for _ in range(260):
            n=q.copy(); n[1:-1,1:-1]=(q[:-2,1:-1]+q[2:,1:-1]+q[1:-1,:-2]+q[1:-1,2:])/4; n[fix]=V[fix]; q=n
        U=(q,x0,y0,d)
    q=U[0]
    for _ in range(9): n=q.copy(); n[1:-1,1:-1]=q[1:-1,1:-1]*.4+(q[:-2,1:-1]+q[2:,1:-1]+q[1:-1,:-2]+q[1:-1,2:])*.15; q=np.where(F,n,q)
    return (q,x0,y0,.5)
def grid(U,x,y):
    A,x0,y0,d=U; fx=np.clip((x-x0)/d,0,A.shape[1]-1.001); fy=np.clip((y-y0)/d,0,A.shape[0]-1.001); p,q=fx.astype(int),fy.astype(int); e,f=fx-p,fy-q; return A[q,p]*(1-e)*(1-f)+A[q,p+1]*e*(1-f)+A[q+1,p]*(1-e)*f+A[q+1,p+1]*e*f
def shape(x,y,B0):
    """→ 높이, 흙길 정도(0..1), 자락에서 거리(언덕 밖은 0), 마당에서 거리, 계단까지 거리"""
    B=B0(x,y); U=body(B0); F=pip(x,y,foot()); a=np.where(F,pdist(x,y,foot(),True,9.)[0],0.); Q=pip(x,y,YARD); b=np.where(Q,0,pdist(x,y,YARD)[0]); Z=grid(U,x,y); k=sm(a,0,.8); Z=B*(1-k)+Z*k; pt=np.zeros(x.shape); ds=np.full(x.shape,99.)
    for q in 'ab': d,zp=near(x,y,q); k=(1-sm(d,.75,1.7))*sm(a,0,1.); Z=Z*(1-k)+zp*k; pt=np.maximum(pt,1-sm(d,.38,.92))                  # 길은 비탈을 깎고 돋워 평평하다
    for i in(1,3,5): pt=np.maximum(pt,1-sm(pdist(x,y,FL[i:i+2],False,3.)[0],.8,1.3))                                       # 계단 사이의 참은 밟혀 풀이 없다
    for e,v,z in ramps(x,y): ds=np.minimum(ds,np.hypot(np.maximum(e,0),v)); k=(1-sm(v,1.35,2.5))*(1-sm(e,-.3,.5))*sm(a,0,.6); Z=Z*(1-k)+(z-.20)*k
    k=(1-sm(b,.25,1.1))*np.where(b>0,sm(ds,1.2,1.9),1.); Z=np.where(F,Z*(1-k)+ZT*k,Z); return Z,pt*(b>.1)*(a>0),a,b,ds
BOX=(-306.,-90.,-208.,18.)                                                                   # x0 y0 x1 y1
def lift(X,Y,B):
    """격자(가로세로 배열)의 바닥 높이에 언덕을 얹는다. 겉면은 build() 가 만들므로 그 밑으로 EMB 만큼 낮춘다"""
    s=inbox(X,Y)
    if s is None: return B
    x,y=X[s].astype(float),Y[s].astype(float); b=B[s].astype(float); x0,y0,dx=x[0,0],y[0,0],x[0,1]-x[0,0]
    _T.clear(); Z,_,a,_,_=shape(x,y,lambda u,v:grid((b,x0,y0,dx),u,v)); _T.clear(); o=B.copy(); o[s]=np.where(a>0,Z-EMB*sm(a,.3,1.6),b); return o
def zone():
    """배경 나무와 풀이 비켜 갈 자리: 언덕과 둘레 길, 길가, 정원, S자 줄 심기"""
    band=lambda p,w:(lambda q,n:[tuple(v) for v in np.r_[q+n*w,(q-n*w)[::-1]]])(*(lambda q:(q,(lambda t:np.stack([-t[:,1],t[:,0]],1)/np.hypot(*t.T)[:,None])(np.gradient(q,axis=0))))(smooth(p,2.,3)))
    c=np.mean(RING0,0); return [[tuple(c+(np.array(p)-c)*1.07) for p in RING0],foot(),GARD]+[band(p,w) for p,w in((NE0,4.),(SW0,4.),(LINK[1:],3.),(G1,3.),(G2,3.),(S1,5.),(S2,5.))]
def trails(): return [(RING,1.2),(NE,1.2),(SW,1.2),(LINK,1.4),(G1,.9),(G2,.9)]               # (가운뎃선, 반폭)
def tone(X,Y,C,n1,n2,st_):
    """땅 색(선형): 짧게 깎은 풀. 북서쪽 비탈은 짙고 촉촉하며 남동쪽과 어깨는 볕에 바랬다. n1 큰 얼룩, n2 잔 얼룩, st_ 마른 풀 색"""
    s=inbox(X,Y)
    if s is None: return C
    X,Y,n1,n2=X[s].astype(float),Y[s].astype(float),n1[s],n2[s]; F=pip(X,Y,foot()); a=np.where(F,pdist(X,Y,foot())[0],0); b=pdist(X,Y,YARD)[0]; u=((X+264)*.777-(Y+33)*.629)/26; k=np.maximum(sm(a,0,2.),lawn(X,Y)); g=np.array((.050,.076,.026)); o=np.array((.088,.100,.037)); dry=np.clip(sm(u+n1*.35+n2*.18,-.35,1.1)*.75+.45*(1-sm(b,0,9))*sm(n1+n2*.6,-.6,.7),0,1)
    c=g+(o-g)*sm(u+n1*.5+n2*.3,-1.,.4)[...,None]; c=c+(np.asarray(st_)*.86-c)*(dry*.62)[...,None]; w_=sm(u,-.1,.35); c=c*(1+.05*n1+.05*n2+.045*np.sign(np.sin(a*2*math.pi/3.2))*(1-w_)+.075*np.sin(u*26*2*math.pi/2.9+n1*1.4)*w_)[...,None]; C=C.copy(); C[s]=(C[s]*(1-k[...,None])+c*k[...,None]).astype(C.dtype); return C
def lawn(X,Y):
    """둘레 길과 찻길 옆 보도로 둘러싸인 안쪽은 언덕 발치까지 모두 깎은 풀이다: 안 1, 밖 0"""
    return np.where(pip(X,Y,RING0),sm(pdist(X,Y,RING0,False)[0],0,1.5),0.)
def inbox(X,Y):
    i=np.nonzero((X[0]>BOX[0])&(X[0]<BOX[2]))[0]; j=np.nonzero((Y[:,0]>BOX[1])&(Y[:,0]<BOX[3]))[0]; return (slice(j[0],j[-1]+1),slice(i[0],i[-1]+1)) if len(i) and len(j) else None
def mask(X,Y):
    """언덕 안 1, 밖 0(자락 2 m 에서 섞인다)"""
    o=np.zeros(X.shape,F4); s=inbox(X,Y)
    if s is not None: x,y=X[s].astype(float),Y[s].astype(float); o[s]=np.maximum(np.where(pip(x,y,foot()),sm(pdist(x,y,foot())[0],0,2.),0.),lawn(x,y))
    return o
# ================================================================ 놓기
def put(me,x,y,z,a=0.,k='land',sc=1.,lg=None,mx=None):
    import facade as K
    m=Matrix.Translation((float(x),float(y),float(z)))@Matrix.Rotation(a,4,'Z')
    if mx is not None: m=m@mx
    if sc!=1: m=m@Matrix.Scale(sc,4)
    if lg is None and any(q and q.name.split('.')[0] in('l_lens','l_lampw','l_upl') for q in me.materials): lg='city'
    return K.put(me,m,'land',0,k,.9,lg=lg)
def ribbon(name,P,cols,H,lift=.05,step=1.2,deep=.16,cut='mask',gaps=(),gd=None):
    """땅에 붙는 길. cols [(왼쪽, 오른쪽, 재질, 더 높이)..] 가운뎃선에서 잰 거리(왼쪽 +). 가로로는 평평하게 기울고 가장자리는 땅에 묻힌다. cut='walk' 면 찻길 옆 보도에 닿는 데까지, gaps [(가운뎃선, 반폭)..] 에서는 가장자리 띠를 끊는다. gd: 풀 어깨가 내려앉을 땅(H 와 다를 때)"""
    import sur_land as SL; rm=SL.roadmask()
    q=smooth(P,step,6 if step>1 else 14); d=np.gradient(q,axis=0); d/=np.hypot(*d.T)[:,None]; n=np.stack([-d[:,1],d[:,0]],1); s=arcs(q); w=max(abs(c) for a,b,_,_ in cols for c in(a,b)); off=np.linspace(-w,w,7); h=H(q[:,:1]+n[:,:1]*off,q[:,1:]+n[:,1:]*off); sl=(h[:,-1]-h[:,0])/(2*w); av=lambda a,m:np.convolve(np.pad(a,m//2,'edge'),np.ones(m)/m,'valid'); J=2*int(3.6/step)+1; sl=av(sl,J); top=(h-sl[:,None]*off).max(1); top=np.maximum(av(top,J-2),top-.03)+lift
    ok=np.ones(len(q),bool)
    if cut=='walk': ok=hits('w',q[:,0],q[:,1])<-50; e=np.nonzero(ok)[0]; ok[max(e[0]-max(1,int(.8/step)),0):e[0]]=True; ok[e[-1]:e[-1]+max(2,int(.8/step)+1)]=True      # 보도 밑으로 조금 들어간다
    elif rm is not None: i,j=((q[:,0]+2400)/2).astype(int),((q[:,1]+2400)/2).astype(int); ok=rm[j,i]<130
    V=[];F=[];UV=[];MI=[]; mats=[]
    for a,b,m,e in cols:
        if m not in mats: mats.append(m)
        o=[(a,-deep),(a,e),(b,e),(b,-deep)]; mid=q+n*(a+b)/2; sk=np.zeros(len(q),bool)
        for g,r in gaps if abs(a+b)>1 else (): sk|=pdist(mid[:,0],mid[:,1],smooth(g,1.,4),False)[0]<r
        o=o; b0=len(V); V+=[(q[i,0]+n[i,0]*c,q[i,1]+n[i,1]*c,top[i]+sl[i]*c+z) for i in range(len(q)) for c,z in o]; u=(-1.02,-1.,1.,1.02)
        for i in np.nonzero(ok[:-1]&ok[1:]&~sk[:-1])[0]:
            for c in range(3): k=b0+i*4+c; F.append((k,k+1,k+5,k+4)); UV+=[(s[i],u[c]),(s[i],u[c+1]),(s[i+1],u[c+1]),(s[i+1],u[c])]; MI.append(mats.index(m))
    me=SL.mesh(name,V,np.array(F),np.zeros((0,3),'i4'),[M[m] if isinstance(m,str) else m for m in mats],False,mi=MI); me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.array(UV,F4).ravel()); V=[];F=[]      # 땅보다 뜬 옆은 풀 어깨로 잇는다
    for sg in(-1,1):
        e=q+n*w*sg; z=top+sl*w*sg-.02; gd=gd or H; g=gd(e[:,0],e[:,1]); r=np.clip((z-g)*2.+.2,.2,2.6); f=e+n*(r*sg)[:,None]; m=e+n*(r*sg*.45)[:,None]; zf=gd(f[:,0],f[:,1])-.08; b0=len(V)
        for i in range(len(q)): V+=[(*e[i],z[i]),(*m[i],z[i]*.62+zf[i]*.38),(*f[i],zf[i])]
        for i in np.nonzero(ok[:-1]&ok[1:]&(((z-g)[:-1]>.10)|((z-g)[1:]>.10)))[0]:
            for c in(0,1): k=b0+i*3+c; F.append((k,k+1,k+4,k+3)[::-sg])
    if F: SL.link(name+'Side',SL.mesh(name+'Side',V,np.array(F),np.zeros((0,3),'i4'),[M['sh_skin']],True))
    return SL.link(name,me)
_R={}
def roadhit():
    """찻길 부품의 이 언저리 면: s 풀 비탈, w 단단한 면(보도, 자전거길, 경계석, 차도)"""
    from mathutils.bvhtree import BVHTree
    if _R: return _R
    q={'s':([],[]),'w':([],[])}
    for ob in bpy.data.objects:
        if ob.type!='MESH' or ob.get('b')!='sroad' or not any(m and m.name.split('.')[0] in('r_slope','r_verge','sl_ground') for m in ob.data.materials): continue
        me=ob.data; T_=np.array(ob.matrix_world.translation); v=np.empty(len(me.vertices)*3,F4); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)+T_; c=np.empty(len(me.polygons)*3,F4); me.polygons.foreach_get('center',c); c=c.reshape(-1,3)+T_; mi=np.empty(len(me.polygons),'i4'); me.polygons.foreach_get('material_index',mi); nm=[m.name.split('.')[0] if m else '' for m in me.materials]; box=(c[:,0]>-372)&(c[:,0]<-190)&(c[:,1]>-140)&(c[:,1]<110)
        for k,ok in(('s',np.isin(mi,[i for i,m in enumerate(nm) if m in('r_slope','r_verge','sl_ground')])),('w',np.isin(mi,[i for i,m in enumerate(nm) if m in('r_walk','r_bike','r_kerb','r_tactile','r_gutter','r_conc','r_red') or m.startswith('asphalt')]))):
            V,F=q[k]
            for i in np.nonzero(ok&box)[0]: p=v[list(me.polygons[i].vertices)].tolist(); F.append(tuple(range(len(V),len(V)+len(p)))); V+=p
    for k,(V,F) in q.items(): _R[k]=BVHTree.FromPolygons(V,F) if F else None
    return _R
def hits(k,x,y):
    """그 자리 찻길 면(k)의 높이. 없으면 -99"""
    B=roadhit()[k]; x=np.asarray(x,float); o=np.full(x.size,-99.)
    if B is None: return o.reshape(x.shape)
    for i,(a,b) in enumerate(zip(x.ravel(),np.ravel(y))):
        h=B.ray_cast(Vector((a,b,80.)),Vector((0,0,-1)))[0]
        if h: o[i]=h.z
    return o.reshape(x.shape)
def reach():
    """언덕 자락의 찻길 쪽 변을 보도 가장자리까지(둘레 길이 가로막으면 그 앞까지) 민 다각형. 길 부품이 놓인 뒤에만 알 수 있어 build() 에서만 쓴다"""
    p=np.array(foot()); p=p[:len(p)-20+int(np.hypot(*(p[-20:]-p[0]).T).argmin())]; d=np.array((.777,-.629)); t=np.arange(0,17,.15); n=np.roll(p,-1,0)-np.roll(p,1,0); ar=np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1]); n=np.stack([n[:,1],-n[:,0]],1)*np.sign(ar); up=(n@d)/np.hypot(*n.T)>.12; o=np.zeros(len(p)); rg=smooth(RING,1.,4)
    i=np.nonzero(up)[0]; x,y=p[i,:1]+d[0]*t,p[i,1:]+d[1]*t; st=(hits('w',x,y)>-50)|(pdist(x,y,rg,False,4.)[0]<2.0); o[i]=np.where(st.any(1),t[np.argmax(st,1)],0.)
    o=np.where(o>0,o,0); o3=np.minimum(o,np.minimum(np.roll(o,1),np.roll(o,-1))); u=n/np.hypot(*n.T)[:,None]; D=pdist(p[:,0],p[:,1],rg,False)[0]; k=np.where(up,0,np.clip(2.2-D,0,2.5)); w_=np.hanning(9)[1:-1]; w_/=w_.sum(); k=np.convolve(np.r_[k[-3:],k,k[:3]],w_,'valid'); p=p-u*k[:,None]; return [tuple(v) for v in p+d*np.where(np.abs(o-(np.roll(o,2)+np.roll(o,-2))/2)>1.5,o3,o)[:,None]]
def onroad(H):
    """땅과 길 팀의 보도·비탈 가운데 높은 쪽(둘레 길 끝이 찻길 옆 비탈에 묻히지 않게)"""
    return lambda x,y:np.maximum(np.maximum(np.array(H(x,y),float),hits('s',x,y)),hits('w',x,y))
def bank(o,gl):
    """둘레 길(o)의 바깥 모서리에서 땅까지 1.5 m 의 풀 둑. gl: 땅 메시의 높이"""
    import sur_land as SL; me=o.data; v=np.array([q.co for q in me.vertices]); m=len(v)//12; u=set(np.array([list(p.vertices) for p in me.polygons]).ravel().tolist()); e,a=v[m*4+2::4][:m],v[m*4+1::4][:m]; ok=np.array([m*4+2+4*i in u for i in range(m)]); n=(e-a)[:,:2]; n/=np.hypot(*n.T)[:,None]
    for p,w in((NE,2.3),(SW,2.3),(LINK,1.7),(G1,1.2),(G2,1.2)): ok&=pdist(e[:,0]+n[:,0]*.4,e[:,1]+n[:,1]*.4,smooth(p,1.,4),False)[0]>w
    f=e[:,:2]+n*1.5; zf=np.array([gl(*p,z-.3) for p,z in zip(f,e[:,2])])-.07; row=lambda d,z:np.c_[e[:,:2]+n*d,z]; z=e[:,2]; W=np.concatenate([row(-.08,z-.035),row(.35,z*.86+(zf+.07)*.14-.02),row(.9,z*.38+(zf+.07)*.62),row(1.5,zf)]); en=np.nonzero(ok&~(np.r_[False,ok[:-1]]&np.r_[ok[1:],False]))[0]                       # 끊기는 자리에서는 땅으로 내려앉는다
    for k in range(3):
        for j in en+k*m: W[j,2]=min(W[j,2],gl(*W[j,:2],W[j,2])-.06)
    i=np.nonzero(ok[:-1]&ok[1:])[0]; F=np.concatenate([np.stack([k*m+i,k*m+i+1,(k+1)*m+i+1,(k+1)*m+i],1) for k in range(3)]); d1,d2=W[F[:,2]]-W[F[:,0]],W[F[:,3]]-W[F[:,1]]; fl=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]<0; F[fl]=F[fl][:,::-1]; SL.link('HillBank',SL.mesh('HillBank',W,F,np.zeros((0,3),'i4'),[M['sh_skin']],True))
def meet(o,H):
    """둘레 길(o)에 닿는 길의 바닥: 닿는 자리에서 둘레 길 모서리 높이로 올라간다"""
    v=np.array([q.co for q in o.data.vertices]); m=len(v)//12; e=v[m*4+2::4][:m]
    def f(x,y): x,y=np.asarray(x,float),np.asarray(y,float); d=np.hypot(x.ravel()[:,None]-e[:,0],y.ravel()[:,None]-e[:,1]); z=(e[d.argmin(1),2]-.04-.11*d.min(1)).reshape(x.shape); h=H(x,y); return np.where(d.min(1).reshape(x.shape)<5,np.maximum(h,z),h)
    return f
def patt(x,y):
    """흙길 정도와 들머리 정도(점 자료). 테두리와 겉면이 같이 쓴다"""
    p=np.max([1-sm(near(x,y,k)[0],.38,.92) for k in 'ab'],0); d=np.min([pdist(x,y,P,False)[0] for P in doors()],0); return p,1-sm(d,.7,1.25)
def rim(V,Q,Hr):
    """겉면 끝(톱니처럼 끝나는 칸)에서 둘레 길과 보도 밑으로 .8 m 파고드는 테두리. 땅의 칸이 성겨 생기는 틈을 막는다"""
    import sur_land as SL; from mathutils.kdtree import KDTree
    e=np.sort(np.concatenate([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]]),1); u,c=np.unique(e,axis=0,return_counts=True); e=u[c==1]; b,inv=np.unique(e,return_inverse=True); e=inv.reshape(-1,2); n=len(b)
    p=np.array(foot()); p=smooth(np.r_[p[-3:],p,p[:4]],.12,6); t=np.gradient(p,axis=0); t/=np.hypot(*t.T)[:,None]; k=KDTree(len(p)); [k.insert((*q,0),i) for i,q in enumerate(p)]; k.balance(); i=np.array([k.find((V[j,0],V[j,1],0))[1] for j in b]); o=np.stack([t[i,1],-t[i,0]],1); c0=p[i]+o*.05; o*=np.where(pip(c0[:,0],c0[:,1],foot()),-1.,1.)[:,None]; q=p[i]+o*.8
    W=np.r_[V[b],np.c_[q,Hr(q[:,0],q[:,1])-.07]]; F=np.c_[e[:,0],e[:,1],e[:,1]+n,e[:,0]+n]; d1,d2=W[F[:,2]]-W[F[:,0]],W[F[:,3]]-W[F[:,1]]; fl=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]<0; F[fl]=F[fl][:,::-1]; pt,pl=patt(W[:,0],W[:,1]); SL.link('HillRim',SL.mesh('HillRim',W,F,np.zeros((0,3),'i4'),[M['sh_skin']],True,dict(pth=('POINT',pt),pal=('POINT',pl))))
def tuck(o):
    """땅 메시를 둘레 길(o)에 맞춘다: 길 밑과 길가의 점을 눌러 비치지 않게 한다. → 땅 높이를 재는 함수"""
    from mathutils.bvhtree import BVHTree
    from mathutils.kdtree import KDTree
    w=np.array([v.co for v in o.data.vertices]); w=w[np.unique(np.array([list(p.vertices) for p in o.data.polygons if abs(p.normal.z)>.7]).ravel())]; k=KDTree(len(w)); [k.insert((a,b,0),i) for i,(a,b,_) in enumerate(w)]; k.balance(); me=bpy.data.objects['Land'].data; v=np.empty(len(me.vertices)*3,F4); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); j=np.nonzero((v[:,0]>-312)&(v[:,0]<-205)&(v[:,1]>-96)&(v[:,1]<20))[0]; j=j[pdist(v[j,0].astype(float),v[j,1].astype(float),smooth(RING,1.,4),False)[0]<4.3]; x,y=v[j,0].astype(float),v[j,1].astype(float); D=pdist(x,y,smooth(RING,1.,4),False)[0]; n=0
    for a,d in zip(j,D):
        z=min(w[i][2] for _,i,_ in k.find_n((v[a,0],v[a,1],0),4)); t=z-(.12 if d<2.9 else .06)
        if d<3.8 and v[a,2]>t: v[a,2]=t; n+=1
    me.vertices.foreach_set('co',v.ravel()); me.update(); print('  둘레 길 언저리의 땅 점',len(j),'누름',n); q=v[np.array([list(p.vertices)[0] for p in me.polygons])]; ok=(q[:,0]>-318)&(q[:,0]<-199)&(q[:,1]>-102)&(q[:,1]<26); t=BVHTree.FromPolygons([tuple(p) for p in v],[list(me.polygons[i].vertices) for i in np.nonzero(ok)[0]]); return lambda x,y,z:(lambda h:h.z if h else z)(t.ray_cast(Vector((x,y,80)),Vector((0,0,-1)))[0])
def skin(B0,H,Hr):
    """언덕의 겉면: .3 m 칸. 재질은 둘레 땅과 같은 것에 흙길을 얹어 이음매가 없다"""
    import sur_land as SL
    d=.3; X,Y=np.meshgrid(np.arange(BOX[0],BOX[2],d),np.arange(BOX[1],BOX[3],d)); Z,pt,a,b,ds=shape(X,Y,B0); F=a>0; e=np.pad(F,1); F2=np.any([e[1+i:e.shape[0]-1+i,1+j:e.shape[1]-1+j] for i in(-1,0,1) for j in(-1,0,1)],0)
    r=rng(4); nz=SL.nz(X.shape,1.6/d,81,2)*.010+SL.nz(X.shape,7/d,82,2)*.045; Z=Z+nz*sm(a,.4,2)*(1-pt)*sm(b,.8,2)*sm(ds,1.6,2.4)-.05*pt*(1-sm(np.abs(SL.nz(X.shape,.8/d,83,2)),0,1)*.4); E=np.array(H(X,Y),float); j,i=np.nonzero(F2&(a<8.)); x,y=X[j,i],Y[j,i]; E[j,i]=np.maximum(E[j,i],np.maximum(hits('s',x,y),hits('w',x,y))); Z=np.where(a>0,Z+.03,E); Z=np.where((a>.55)&(a<8.)&F2,np.maximum(Z,E+.05*sm(a,.55,.9)+.0),Z); Z=np.where(a<.55,np.minimum(Z,E-.10+.13*sm(a,0,.55)),Z)
    q=F2[:-1,:-1]&F2[1:,:-1]&F2[:-1,1:]&F2[1:,1:]; j,i=np.nonzero(q); n=X.shape[1]; I=np.stack([j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i],1); u,inv=np.unique(I,return_inverse=True); V=np.stack([X.ravel()[u],Y.ravel()[u],Z.ravel()[u]],1)
    m=SL.ground_mat().copy(); m.name='sh_skin'; M['sh_skin']=m; N,p=nt(m); L=N.t.links; src=p.inputs['Base Color'].links[0].from_socket; g=N.n('ShaderNodeNewGeometry').outputs['Position']; at=N.n('ShaderNodeAttribute',{'attribute_name':'pth'}).outputs['Fac']; n1,n2,n3=N.noise(g,1.1,4,.65),N.noise(g,9.,3,.7),N.noise(g,.22,3)
    soil=N.mix(N.ramp(n1,[(.32,0.),(.68,1.)]),hexc('#5d4b3d'),hexc('#735e4e')); soil=N.mix(N.math('MULTIPLY',N.ramp(n3,[(.45,0.),(.65,1.)]),.45),soil,hexc('#806c57')); v=N.math('ADD',.80,N.math('MULTIPLY',n2,.38)); soil=N.mix(N.n('ShaderNodeAttribute',{'attribute_name':'pal'}).outputs['Fac'],soil,hexc('#8f8778')); soil=N.n('ShaderNodeHueSaturation',Value=v,Color=soil).outputs[0]
    k=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=N.math('ADD',at,N.math('MULTIPLY',N.math('SUBTRACT',N.math('ADD',N.math('MULTIPLY',n1,.55),N.math('MULTIPLY',n2,.45)),.5),1.1)),From_Min=.30,From_Max=.86).outputs[0]; dk=N.n('ShaderNodeHueSaturation',Value=.80,Color=src).outputs[0]; L.new(N.mix(k,dk,soil),p.inputs['Base Color'])      # 잎 사이로 비치는 바닥은 조금 어둡다
    for q in m.node_tree.nodes:
        if q.type=='BUMP': q.inputs['Strength'].default_value*=.28                                  # 잔디 잎은 형태로 심으니 결의 요철은 줄인다
    me=SL.mesh('HillSkin',V,inv.reshape(-1,4),np.zeros((0,3),'i4'),[m],True,dict(pth=('POINT',np.maximum(pt.ravel()[u],np.where(V[:,2]>-99,patt(V[:,0],V[:,1])[0]*(a.ravel()[u]<1.),0))),pal=('POINT',patt(V[:,0],V[:,1])[1]))); SL.link('HillSkin',me); rim(V,inv.reshape(-1,4),Hr); print('  언덕 겉면',len(I),'꼭대기',ZT,'비탈(가운데값, 90%)',np.round(np.percentile(np.hypot(*np.gradient(Z,d))[(a>1)&(b>1)],[50,90]),2)); return (Z,X[0,0],Y[0,0],d),(pt,X[0,0],Y[0,0],d),(a,X[0,0],Y[0,0],d),(b,X[0,0],Y[0,0],d),(ds,X[0,0],Y[0,0],d)
def doors():
    """흙길 두 줄이 둘레 길에서 갈라지는 들머리의 가운뎃선(위성사진에서 밝은 포장이 4 m 남짓 이어진다. 겉면의 색으로 나타낸다)"""
    o=[]
    for P in(PA,PB): p=smooth(P,.5,8); D=pdist(p[:,0],p[:,1],smooth(RING,1.,4),False)[0]; i=int(np.argmax(D>1.35)); o.append(p[i:i+11].tolist())                    # 첫머리는 둘레 길 밑으로 들어간다
    return o
def stairs():
    """나무 계단 네 줄: 디딤널, 챌판, 옆 받침, 기둥과 손잡이, 두 줄 밧줄"""
    import facade as K,land as Ld; W=1.12; rs=rng(7); tot=0
    for i in range(0,8,2):
        p,q=np.array(FL[i]),np.array(FL[i+1]); l=math.dist(p,q); z0,z1=_T['s'][i],_T['s'][i+1]; n=max(1,round((z1-z0)/.15)); r=(z1-z0)/n; t=l/n; tot+=n; k=K.Kit(); b=max(2,round(t/.145)); w=t/b
        for a in range(n):
            z=(a+1)*r; [k.cb(a*t+c*w+.004-(.03 if c==0 else 0),a*t+(c+1)*w-.004,-W,W,z-.04+rs.uniform(-.002,.002),z+rs.uniform(-.002,.002),'sh_wood',.004) for c in range(b)]; k.cb(a*t,a*t+.03,-W+.02,W-.02,z-r-.02,z-.042,'sh_wood2',.003); [k.b(a*t+.005,a*t+.055,y-.006,y+.006,z+.0005,z+.003,'l_dgr') for y in(-W+.2,W-.2)]; k.b(a*t-.028,a*t+.022,-W+.06,W-.06,z+.0008,z+.0035,'sh_grip')
        for y in(-W-.03,W+.03): k.add([(x,y+o,z+h) for x,z in((-.05,r*.6),(l+.02,z1-z0+.0)) for h in(-.30,.03) for o in(-.03,.03)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],'sh_wood2')
        m=max(1,round(l/1.6)); zz=lambda x:x/l*(z1-z0)+r*.5
        for y in(-W-.06,W+.06):
            for a in range(m+1): x=min(max(l*a/m,.06),l-.06); k.cb(x-.05,x+.05,y-.05,y+.05,zz(x)-.75,zz(x)+1.06,'sh_wood2',.007); k.cb(x-.058,x+.058,y-.058,y+.058,zz(x)+1.06,zz(x)+1.085,'sh_wood',.006)
            k.add([(x,y+o,zz(x)+h) for x in(-.02,l+.02) for h in(.93,1.01) for o in(-.035,.035)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],'sh_wood')
            for h in(.34,.64):
                for a in range(m):
                    x0,x1=l*a/m,l*(a+1)/m; pt=[(x0+(x1-x0)*u,y,zz(x0+(x1-x0)*u)+h-.05*4*u*(1-u)) for u in np.linspace(0,1,5)]; [k.rod(e,f,.014,M['sh_rope'],6) for e,f in zip(pt,pt[1:])]
        put(k.mesh('HillStair',True,''),*p,z0,math.atan2(q[1]-p[1],q[0]-p[0]))
    p,q=np.array(FL[0]),np.array(FL[1]); u=(p-q)/math.dist(p,q); t=np.arange(.2,14,.1); w=hits('w',p[0]+u[0]*t,p[1]+u[1]*t); j=int(np.argmax(w>-50)) if (w>-50).any() else 22; L=t[j]; _T['pad']=(p,p+u*L); z0=_T['s'][0]+.03; z1=(w[j] if w[j]>-50 else z0-.0)+.012; k=K.Kit(); n=max(2,round(L/.6))      # 계단 밑에서 보도까지 이어지는 판석 바닥
    for a in range(n if L>.6 else 0):
        x0,x1=L*a/n,L*(a+1)/n; f=lambda x:(z1-z0)*x/L
        for y0,y1 in zip(np.linspace(-1.9,1.9,5),np.linspace(-1.9,1.9,5)[1:]): k.add([(x+(0 if a==0 and x==0 else .004),y+e,f(x)+h) for x in(x0,x1-.004) for y,e in((y0,.004),(y1,-.004)) for h in(-.5,0)],[(1,5,7,3),(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6)],'l_gb')
    if L>.6: put(k.mesh('HillPad',False,''),*p,z0,math.atan2(u[1],u[0]))
    print('  계단 밑에서 보도까지',round(L,1),'m, 높이차',round(z1-z0,2)); print('  계단',tot,'단, 높이차',round(_T['s'][-1]-_T['s'][0],2)); return tot
def palgak():
    """팔각정: 단지의 육각 정자(land.jeongja)와 같은 짜임으로 여덟 모, 처마 지름 7.3 m. 돌 기단, 둥근 기둥, 계자난간, 겹처마, 기와골과 추녀마루"""
    import facade as K; A=PAV[2]; H=1.95; Z=3.16; n_=8; h_=math.pi/n_; c_,s_=math.cos(h_),math.sin(h_); tn=math.tan(h_); R=2.42; RZ=lambda a:Matrix.Rotation(a,4,'Z'); ap=lambda v:A*(1-v)+.14*v; zf=lambda v,q:Z+H*(.46*v+.54*v*v)+.26*abs(q)**3*(1-v)**2; OP=(0,4)
    def base(k):
        for r0,z0,z1 in((3.05,-.15,.12),(2.85,.12,.24)): v=[(r0/c_*math.cos(h_+i*2*h_),r0/c_*math.sin(h_+i*2*h_)) for i in range(n_)]; k.prism(v,z0,z1,'l_gb','l_gl')
        for i in range(n_):
            a=i*2*h_+h_; k.at(RZ(a)); k.lathe((R,0,.24),[(.24,0),(.23,.05),(.18,.24),(.16,.26),(.0,.26)],M['l_gl'],16); k.lathe((R,0,.24),[(.12,.25),(.125,1.4),(.115,2.62)],M['l_wood2'],16)
            k.at(RZ(i*2*h_)); q=R*c_; w=R*s_; k.cb(q-.06,q+.06,-w,w,2.60,2.84,'l_wood2',.006); k.cb(q-.05,q+.05,-w,w,.60,.74,'l_wood2',.006); k.cb(q-.045,q+.045,-w,w,2.42,2.52,'l_wood2',.005); k.cb(q-.13,q+.13,-w-.1,w+.1,2.84,3.02,'l_wood2',.006); [k.cb(q-.05,q+.05,y-.05,y+.05,2.52,2.60,'l_wood2',.004) for y in(-.45,0,.45)]
            if i not in OP:
                k.cb(q-.03,q+.03,-w+.1,w-.1,.78,.86,'l_wood2',.004); k.cb(q-.02,q+.02,-w+.1,w-.1,.86,1.06,'l_wood',.003); k.cb(q-.03,q+.05,-w+.1,w-.1,1.06,1.11,'l_wood2',.004)
                for y in np.linspace(-w+.2,w-.2,5): k.rod((q+.03,y,1.09),(q+.12,y,1.21),.024,M['l_wood2'],6); k.rod((q+.12,y,1.21),(q+.16,y,1.32),.022,M['l_wood2'],6)
                k.rod((q+.17,-w-.02,1.34),(q+.17,w+.02,1.34),.036,M['l_wood2'],10); k.cb(q-.46,q-.08,-w+.2,w-.2,1.06,1.10,'l_wood',.005); [k.cb(q-.42,q-.12,y-.04,y+.04,.74,1.06,'l_wood2',.004) for y in(-w+.35,w-.35)]
            else: k.cb(q+.05,q+.42,-.62,.62,.24,.44,'l_gl',.008); k.cb(q+.02,q+.12,-.62,.62,.44,.6,'l_wood2',.006)
        k.at(); n=26; r=2.24
        for j in range(n): y0=-r*.985+2*r*.985*j/n; y1=y0+2*r*.985/n-.006; ym=abs(y0+y1)/2; x=r if ym<r*tn else r-(ym-r*tn); k.cb(-x,x,y0,y1,.70,.74,'l_wood',.003)
        k.lathe((0,0,2.85),[(.0,0),(.16,.02),(.18,.2),(.12,.35),(.0,.4)],M['l_wood2'],12); [(k.at(RZ(i*2*h_+h_)),k.rod((R,0,2.92),(.1,0,3.05),.075,M['l_wood2'],8)) for i in range(n_)]; k.at()
    def eave(k):
        for i in range(n_):
            k.at(RZ(i*2*h_))
            for q in np.linspace(-.92,.92,11): y=q*tn*(A-.16); x0=A-.16; z0=zf(.04,q)-.17; y1=q*tn*1.7; k.rod((x0,y,z0),(1.7,y1,zf(.5,0)-.30),.046,M['l_wood2'],7); k.rod((x0+.003,y,z0),(x0-.03,y,z0),.047,M['l_cream'],9)
            m=10
            for j in range(m):
                a,b=-1+2*j/m,-1+2*(j+1)/m; k.add([(A-.06,a*tn*(A-.06),zf(0,a)-.10),(A-.06,b*tn*(A-.06),zf(0,b)-.10),(A-.06,b*tn*(A-.06),zf(0,b)-.02),(A-.06,a*tn*(A-.06),zf(0,a)-.02)],[(0,1,2,3)],'l_wood2')
                for v0,v1 in((.02,.3),(.3,.62),(.62,.97)): k.add([(ap(v0),a*tn*ap(v0),zf(v0,a)-.09),(ap(v1),a*tn*ap(v1),zf(v1,a)-.12),(ap(v1),b*tn*ap(v1),zf(v1,b)-.12),(ap(v0),b*tn*ap(v0),zf(v0,b)-.09)],[(0,1,2,3)],'l_wood')
        k.at()
    def tiles(k):
        for i in range(n_):
            k.at(RZ(i*2*h_)); m,nv=10,9
            for j in range(m):
                for g in range(nv): a,b=-1+2*j/m,-1+2*(j+1)/m; v0,v1=g/nv,(g+1)/nv; k.add([(ap(v0),a*tn*ap(v0),zf(v0,a)),(ap(v0),b*tn*ap(v0),zf(v0,b)),(ap(v1),b*tn*ap(v1),zf(v1,b)),(ap(v1),a*tn*ap(v1),zf(v1,a))],[(0,1,2,3)],'sh_giwa')
            sp=.235; J=int(tn*A/sp)
            for j in range(-J,J+1):
                y=j*sp; vm=1-(max(abs(y)/tn,.14)-.14)/(A-.14)-.02; L=(A*vm)/.30; n=max(1,int(L*1.12))
                for g in range(n):
                    v0,v1=vm*g/n,vm*(g+1)/n; p=[(ap(v),y,zf(v,min(1,abs(y)/tn/ap(v)))) for v in(v0,v1)]; ang=np.linspace(-.25,math.pi+.25,6); vs=[(p[0][0],p[0][1]+.070*math.cos(q),p[0][2]+.070*math.sin(q)) for q in ang]+[(p[1][0],p[1][1]+.058*math.cos(q),p[1][2]+.058*math.sin(q)) for q in ang]; k.add(vs,[(q,q+1,q+7,q+6) for q in range(5)]+[(5,4,3,2,1,0)],'sh_giwa')
                z=zf(0,min(1,abs(y)/tn/A)); k.cyl((A,y,z+.012),.066,.022,M['l_gm'],12,axis=Vector((1,0,-.12)))
                if j<J: y2=y+sp/2; z2=zf(0,min(1,abs(y2)/tn/A)); k.add([(A+.02,y2-.075,z2),(A+.02,y2-.05,z2-.05),(A+.02,y2+.05,z2-.05),(A+.02,y2+.075,z2)],[(0,1,2,3)],'l_gm')
            k.at(RZ(i*2*h_+h_)); n=11; pt=[(ap(v)/c_,0,zf(v,1)) for v in np.linspace(-.01,.97,n+1)]
            for g in range(n):
                p,q=pt[g],pt[g+1]
                for w,z0,z1 in((.10,.0,.06),(.085,.065,.12),(.075,.125,.17)): k.add([(x,y*w,z+h) for x,_,z in(p,q) for h in(z0,z1) for y in(-1,1)],[(0,2,6,4),(1,5,7,3),(2,3,7,6),(0,1,3,2)],'sh_giwa')
                vs=[(x,.062*math.cos(a),z+.17+.062*math.sin(a)) for x,_,z in(p,q) for a in np.linspace(0,math.pi,6)]; k.add(vs,[(a,a+1,a+7,a+6) for a in range(5)],'sh_giwa')
            p=pt[0]; k.lathe((p[0],0,p[2]+.05),[(.0,0),(.10,.02),(.10,.18),(.06,.28),(.0,.31)],M['sh_giwa'],10)
        k.at(); k.lathe((0,0,zf(1,0)-.02),[(.34,0),(.30,.12),(.20,.16),(.24,.28),(.27,.40),(.20,.55),(.10,.66),(.05,.80),(.0,.86)],M['sh_giwa'],20)
    return [K.cached(('sh_pal',n),f,True,'') for n,f in(('b',base),('e',eave),('t',tiles))]
def board(k):
    """안내판: 두 기둥에 비스듬한 판"""
    [k.cb(x-.045,x+.045,-.045,.045,-.3,1.02,'sh_wood2',.006) for x in(-.55,.55)]; k.at(Matrix.Translation((0,-.05,1.12))@Matrix.Rotation(.75,4,'X')); k.cb(-.75,.75,-.42,.42,-.03,.0,'l_dgr',.006); k.quad([(-.70,-.37,.002),(.70,-.37,.002),(.70,.37,.002),(-.70,.37,.002)],'sh_paper'); [k.b(-.62,-.62+w,.24-i*.085,.262-i*.085,.0025,.0035,'l_dgr') for i,w in enumerate((.5,.62,.6,.63,.4,.61,.55))]; k.b(.08,.62,-.28,.26,.0025,.0035,'sh_map'); k.at()
def mats():
    import facade as K,land as Ld,sur_land as SL
    if 'k_dark' not in M: K.mats()
    if 'l_leaf' not in M: Ld.plantmats()
    if 'l_giwa' not in M: Ld.hardmats()
    SL.pathmats(); Ld.woodmat('sh_wood','#5e5348','#72675a',.8,(1.4,26.,26.)); Ld.woodmat('sh_wood2','#4c4137','#5d5044',.8,(20.,20.,1.4)); mat('sh_grip','#4a4640',.9); mat('sh_rope','#b5a382',.95); mat('sh_paper','#d9dcd6',.4); mat('sh_map','#8fae86',.4); Ld.granite('sh_giwa','#3f454a','#565c60',60.,.6,dirt=.3); Ld.PCOL.update(R=np.array(hexc('#94685a')[:3]),Q=np.array(hexc('#835a4d')[:3]),S=np.array(hexc('#a37c6c')[:3])); Ld.leafmat('sh_pink','#7a4148','#a0646a','#c79a9c',.4,.5); Ld.leafmat('sh_row','#567535','#76964a','#a0b562',.36,.45); SL.pathmat('sh_asph',('#4e4f50','#5a5a58'),'plain')
    SL.pathmat('sh_cream',('#b5a78e','#a2957e'),'plain'); SL.pathmat('sh_side',('#989386','#868278'),'plain')
    if 'sh_gard' not in M: m=mat('sh_gard','#888888',.95,spec=.15); N,p=nt(m); g=N.n('ShaderNodeNewGeometry').outputs['Position']; c=N.n('ShaderNodeAttribute',{'attribute_name':'gc'}).outputs['Color']; v=N.math('ADD',.66,N.math('ADD',N.math('MULTIPLY',N.noise(g,14.,4,.75),.44),N.math('MULTIPLY',N.noise(g,1.4,4,.6),.26))); N.t.links.new(N.n('ShaderNodeHueSaturation',Value=v,Color=c).outputs[0],p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=.6,Distance=.03,Height=N.noise(g,30.,3,.7)).outputs[0],p.inputs['Normal'])
def thin(x,y,d):
    """서로 d m 보다 가까운 점을 솎는다"""
    C={}; o=[]
    for i,(a,b) in enumerate(zip(x,y)):
        u,v=int(a//d),int(b//d)
        if all(math.hypot(a-x[j],b-y[j])>d for p in(-1,0,1) for q in(-1,0,1) for j in C.get((u+p,v+q),())): C.setdefault((u,v),[]).append(i); o.append(i)
    return np.array(o,int)
def grad(H,x,y,h=.8): return (H(x+h,y)-H(x-h,y))/(2*h),(H(x,y+h)-H(x,y-h))/(2*h)
def rows(H,W):
    """S자 띠: 낮게 다듬은 풀빛 이랑 네 줄. 양 끝은 줄마다 어긋나 물결처럼 가늘어진다"""
    import land as Ld; rs=rng(12); X_=[];Y_=[];A_=[]
    for P,sd in((S1,1),(S2,-1)):
        q=smooth(P,.5,14); t=np.gradient(q,axis=0); t/=np.hypot(*t.T)[:,None]; n=np.stack([-t[:,1],t[:,0]],1); L=arcs(q)
        for i,o in enumerate((-2.55,-.85,.85,2.55)):
            r=q+n*o; l=arcs(r); a0,a1=(3.5*i,l[-1]-3.*(3-i)) if sd>0 else (3.*(3-i),l[-1]-3.5*i); u=np.arange(a0,a1,1.06); X_.append(np.interp(u,l,r[:,0])); Y_.append(np.interp(u,l,r[:,1])); A_.append(np.interp(u,l,np.unwrap(np.arctan2(t[:,1],t[:,0]))))
    x,y,a=map(np.concatenate,(X_,Y_,A_)); m=len(x); gx,gy=grad(H,x,y); pr=[Ld.plant('hedge',v,1.2,.85,.42).copy() for v in range(3)]; [q.materials.__setitem__(0,M['sh_row']) for q in pr]; W.inst('hillrow',pr,W.mx(x,y,H(x,y)-.03,a,np.full(m,1.02),rs.uniform(.78,1.05,m),gx,gy),rs.randint(3,size=m),rs.uniform(.4,.8,m)); print('  S자 이랑',m)
def garden(H,W):
    """남쪽 작은 정원: 둥근 마당과 세 갈래 길, 돌로 두른 화단, 가장자리의 붉은 지피식물"""
    import land as Ld,sur_land as SL
    C0=(-315.6,-86.2); G_=[[(-306.4,-69.5),(-310.,-74.),(-313.4,-78.),C0],[C0,(-308.,-87.4),(-300.5,-87.2)],[C0,(-321.,-90.),(-327.,-92.4)]]; d=.3; P=np.array(GARD); X,Y=np.meshgrid(np.arange(P[:,0].min()-1,P[:,0].max()+1,d),np.arange(P[:,1].min()-1,P[:,1].max()+1,d)); rs=rng(9); n1,n2=SL.nz(X.shape,2.6/d,91,3),SL.nz(X.shape,.8/d,92,2)
    f=lambda x,y:np.minimum.reduce([np.hypot(x-C0[0],y-C0[1])-5.0]+[pdist(x,y,g,False)[0]-1.15 for g in G_])+.35*np.sin(x*1.7)*np.sin(y*1.9); g=f(X,Y); e=np.where(pip(X,Y,GARD),1.,-1.)*pdist(X,Y,GARD)[0]; lin=lambda c:np.array(hexc(c)[:3]); c=np.zeros(X.shape+(3,))+lin('#5f5443'); mixc=lambda c,k,w:c*(1-w[...,None])+lin(k)*w[...,None]
    c=mixc(c,'#525c38',sm(n1+n2*.4,-.3,.5)); c=mixc(c,'#85775d',sm(n1*.6-n2*.6,.35,.8)*.7); red=sm(2.6-e+n1*.9,0,1.4)*sm(g,.3,1.); c=mixc(c,'#75544f',red*sm(n1+n2*.5+.35,0,.8)*.75); c=mixc(c,'#857d6e',1-sm(g+n2*.12,-.12,.12)); lw=1-sm(np.hypot(X-C0[0]+.6,Y-C0[1]+1.)-2.4+n1*.5,-.3,.5); c=mixc(c,'#4f602f',lw*.9)
    F=e>0; z=H(X,Y)+.05+.10*sm(g,0,.8)*sm(e,0,.6)+.05*n2*sm(g,.2,.9); z=np.where(e<.4,H(X,Y)-.16+.21*sm(e,-.5,.4),z); q=(e[:-1,:-1]>-1.)&(e[1:,1:]>-1.)&(e[1:,:-1]>-1.)&(e[:-1,1:]>-1.); j,i=np.nonzero(q); n=X.shape[1]; I=np.stack([j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i],1); u,inv=np.unique(I,return_inverse=True); me=SL.mesh('HillGarden',np.stack([X.ravel()[u],Y.ravel()[u],z.ravel()[u]],1),inv.reshape(-1,4),np.zeros((0,3),'i4'),[M['sh_gard']]); me.attributes.new('gc','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[c.reshape(-1,3)[u],np.ones(len(u))].astype(F4).ravel()); SL.link('HillGarden',me)
    x,y=rs.uniform(P[:,0].min(),P[:,0].max(),16000),rs.uniform(P[:,1].min(),P[:,1].max(),16000); ed=np.where(pip(x,y,GARD),pdist(x,y,GARD)[0],-1); gv=f(x,y); k=(ed>.1)&(np.abs(gv-.15)<.16); a,b=x[k],y[k]; t=thin(a,b,.46); a,b=a[t],b[t]; m=len(a); W.inst('hillrock',[Ld.rock(v,3,(1.,.75,.6),.34) for v in range(4)],W.mx(a,b,H(a,b)-.02,rs.rand(m)*6.28,rs.uniform(.20,.40,m),rs.uniform(.16,.34,m)),rs.randint(4,size=m),np.full(m,.5))
    k=(ed>.5)&(gv>.55); a,b,h=x[k],y[k],ed[k]; t=thin(a,b,.66)[:900]; a,b,h=a[t],b[t],h[t]; m=len(a); pk=[]
    for v in range(2): q=Ld.plant('azaler',v,.42,.46); w=q.copy(); w.materials[0]=M['sh_pink']; pk.append(w)
    pr=[Ld.plant('azalea',v,.42,.46) for v in range(2)]+[Ld.plant('azaler',v,.42,.46) for v in range(2)]+pk+[Ld.plant('lirio',v,.4) for v in range(2)]; r=rs.rand(m); ix=np.where((h<2.2)&(r<.45),4,np.where(r<.40,0,np.where(r<.52,2,6)))+rs.randint(2,size=m); W.inst('hillshrub',pr,W.mx(a,b,H(a,b)+.10,rs.rand(m)*6.28,rs.uniform(.8,1.35,m),rs.uniform(.6,1.2,m)),ix,rs.rand(m)); k=(ed>.3)&(gv>.45)|(np.hypot(x-C0[0]+.6,y-C0[1]+1.)<2.3); a,b=x[k],y[k]; t=thin(a,b,.36); a,b=a[t],b[t]; q=len(a); W.inst('hillturf3',[bpy.data.meshes[f'sh_turf{i}'] for i in range(5)],W.mx(a,b,H(a,b)+.10,rs.rand(q)*6.28,np.full(q,.5),rs.uniform(.6,1.1,q)),rs.randint(5,size=q),rs.rand(q)); print('  정원 떨기나무',m,'풀',q)
def raised(H,old):
    """구운 땅은 앞선 자락(old) 안에서 EMB 만큼 낮다. 그만큼 되돌린 높이. 새 자락과 둘레 길 사이가 도랑처럼 꺼지지 않는다"""
    def f(x,y): x,y=np.asarray(x,float),np.asarray(y,float); return np.asarray(H(x,y),float)+EMB*sm(np.where(pip(x,y,old),pdist(x,y,old,True,3.)[0],0.),.3,1.6)
    return f
def press(U,A,old):
    """땅 메시가 언덕 겉면을 뚫지 않게 그 자리 점을 겉면 밑으로 누른다(구운 땅 높이는 앞선 계측값이라 길 자리가 1~2 m 다르다)"""
    me=bpy.data.objects['Land'].data; v=np.empty(len(me.vertices)*3,F4); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); i=np.nonzero((v[:,0]>BOX[0]+1.5)&(v[:,0]<BOX[2]-1.5)&(v[:,1]>BOX[1]+1.5)&(v[:,1]<BOX[3]-1.5))[0]; x,y=v[i,0].astype(float),v[i,1].astype(float); a=grid(A,x,y); k=a>.45; up=~k&pip(x,y,old)&(not me.get('hill_up')); me['hill_up']=1; v[i[up],2]+=EMB*sm(pdist(x[up],y[up],old)[0],.3,1.6); i,x,y,a=i[k],x[k],y[k],a[k]; m=np.min([grid(U,x+p,y+q) for p,q in((0,0),(1,0),(-1,0),(0,1),(0,-1),(.7,.7),(-.7,-.7),(.7,-.7),(-.7,.7))],0)-.12-.2*sm(a,.45,1.6); n=int((v[i,2]>m).sum()); v[i,2]=np.minimum(v[i,2],m); me.vertices.foreach_set('co',v.ravel()); me.update(); print('  언덕 자리의 땅 점',len(i),'누름',n,'되돌림',int(up.sum()))
def turfmat():
    """잔디 잎: 색은 땅 색 지도에서 자리마다 읽고, 음영은 비탈의 방향을 따른다(멀리서도 언덕의 볼록한 모양이 남는다)"""
    if 'sh_turf' in M: return M['sh_turf']
    import sur_land as SL
    m=mat('sh_turf','#5d7034',.62,spec=.25); T=m.node_tree; N=SL.NN(T); p=T.nodes['Principled BSDF']; G=N.n('ShaderNodeNewGeometry'); g=SL.CN; w=g.n*g.d; c=N.tex(SL.img('c_near','sRGB'),N.v('MULTIPLY',N.v('SUBTRACT',G.outputs['Position'],(g.x0-g.d/2,g.x0-g.d/2,0)),(1/w,1/w,0)),'EXTEND').outputs[0]
    k=N.n('ShaderNodeAttribute',{'attribute_name':'g'}).outputs['Fac']; r=G.outputs['Random Per Island']; c=N.sc(c,N.add(1.22,N.mul(k,.85),N.mul(r,.40))); c=N.mix(N.math('MULTIPLY',N.math('GREATER_THAN',r,.80),.55),c,(.30,.25,.13,1)); T.links.new(c,p.inputs['Base Color'])
    up=N.n('ShaderNodeVectorTransform',{'vector_type':'NORMAL','convert_from':'OBJECT','convert_to':'WORLD'},Vector=(0,0,1)).outputs[0]; T.links.new(N.v('NORMALIZE',N.v('ADD',N.sc(up,1.6),G.outputs['Normal'])),p.inputs['Normal'])
    tl=N.n('ShaderNodeBsdfTranslucent',Color=N.sc(c,1.2)); o=[q for q in T.nodes if q.type=='OUTPUT_MATERIAL'][0]; T.links.new(N.n('ShaderNodeMixShader',i0=.22,i1=p.outputs[0],i2=tl.outputs[0]).outputs[0],o.inputs[0]); return m
def turf(U,PT,A,Bq,DS,W,Hr):
    """깎은 풀: 지름 1 m 짜리 둥근 잔디 조각을 겹쳐 비탈에 맞춰 기울여 언덕 전체에 심는다. 흙길, 계단, 마당은 비운다"""
    import land as Ld; rs=rng(31); pr=[]; turfmat(); R=.50
    for i in range(5): n=1150; rr=R*rs.rand(n)**.56; a=rs.rand(n)*6.283; P=np.c_[rr*np.cos(a),rr*np.sin(a),np.zeros(n)]; v,f,g=Ld.blades(P,rs.rand(n)*6.283,rs.uniform(.05,.115,n)*(1.+.7*(rs.rand(n)<.05)),np.full(n,.0085),rs,2,.55,.8,.25); pr.append(Ld.npmesh(f'sh_turf{i}',v,f,np.zeros(len(f),int),['sh_turf'],None,dict(g=np.clip(g*.5+np.tile([0,.45],n),0,1))))
    q=lambda F,x,y,o=((0,0),):np.stack([grid(F,x+a,y+b) for a,b in o]); tot=0
    for tag,d,sc,lo in(('hillturf',.45,1.,1.42),('hillturf2',.27,.46,1.30)):                       # 큰 조각으로 덮고, 흙길 둑과 가장자리는 작은 조각으로 메운다
        x,y=np.meshgrid(np.arange(BOX[0],BOX[2],d),np.arange(BOX[1],BOX[3],d)); x=(x+rs.uniform(-.54,.54,x.shape)*d).ravel(); y=(y+rs.uniform(-.54,.54,y.shape)*d).ravel(); s=.27*sc; e=((0,0),(s,s),(-s,s),(s,-s),(-s,-s)); k=(q(A,x,y)[0]>.55*sc+.1)&(q(Bq,x,y).min(0)>.35*sc+.05)&(q(DS,x,y)[0]>lo); p=q(PT,x,y,e).max(0); k&=p<(.55 if sc==1 else .60)
        for P in doors(): k&=pdist(x,y,P,False,3.)[0]>.85+.38*sc
        if sc<1: far=q(PT,x,y,[(1.9*math.cos(a),1.9*math.sin(a)) for a in np.arange(8)*math.pi/4]+[(1.2*math.cos(a+.4),1.2*math.sin(a+.4)) for a in np.arange(8)*math.pi/4]).max(0); k&=(far>.3)|(q(DS,x,y)[0]<2.6)|(q(Bq,x,y)[0]<1.4)
        x,y=x[k],y[k]; m=len(x); h=.45*max(sc,.6); gx,gy=(grid(U,x+h,y)-grid(U,x-h,y))/(2*h),(grid(U,x,y+h)-grid(U,x,y-h))/(2*h); W.inst(tag,pr,W.mx(x,y,grid(U,x,y)-.012,rs.rand(m)*6.283,np.full(m,sc),rs.uniform(.75,1.35,m)*(1 if sc==1 else .72),gx,gy),rs.randint(5,size=m),rs.rand(m)); tot+=m
    d=.42; x,y=np.meshgrid(np.arange(BOX[0],BOX[2],d),np.arange(BOX[1],BOX[3],d)); x=(x+rs.uniform(-.54,.54,x.shape)*d).ravel(); y=(y+rs.uniform(-.54,.54,y.shape)*d).ravel(); k=pip(x,y,RING)&(q(A,x,y)[0]<=.66); x,y=x[k],y[k]; k=(pdist(x,y,smooth(RING,1.,4),False)[0]>2.35)&(pdist(x,y,_T['pad'],False)[0]>2.4)&(q(DS,x,y)[0]>1.5)
    for P in doors(): k&=pdist(x,y,P,False)[0]>1.15
    x,y=x[k],y[k]      # 언덕 자락에서 둘레 길과 보도까지
    e=np.max([hits('w',x+a,y+b) for a,b in((0,0),(.42,0),(-.42,0),(0,.42),(0,-.42))],0)<-50; x,y=x[e],y[e]; h=.45; S=lambda x,y:np.maximum(Hr(x,y),np.where(q(A,x,y)[0]>0,grid(U,x,y),-99)); gx,gy=(S(x+h,y)-S(x-h,y))/(2*h),(S(x,y+h)-S(x,y-h))/(2*h); m=len(x); W.inst('hillturf4',pr,W.mx(x,y,S(x,y)-.012,rs.rand(m)*6.283,np.full(m,1.),rs.uniform(.75,1.35,m),np.clip(gx,-1,1),np.clip(gy,-1,1)),rs.randint(5,size=m),rs.rand(m)); tot+=m
    print('  잔디 조각',tot)
TREE=PX([(120,690),(185,640),(150,560),(60,610),(110,520),(215,470),(245,300),(330,160),(305,232),(390,215),(455,215),(415,60),(540,100),(60,745),(120,800),(480,745),(285,742),(300,775),(300,860),(255,905),(360,905),(738,398),(420,800),(690,460)])      # 드문드문한 어린나무(위성사진의 자리)
BIG=PX([(575,105),(600,70),(625,140),(640,95),(605,175),(655,160),(700,120),(672,60),(690,190),(640,205),(735,60),(800,265),(812,295),(785,300),(722,20)])                # 북동쪽 큰 나무 무리
def people(U,H):
    import life as Lf; G=lambda x,y:float(grid(U,np.array([x]),np.array([y]))[0]); E=lambda x,y:float(H(np.array([x]),np.array([y]))[0])
    def man(key,c,i,x,y,z,face,**k):
        me=Lf.person(key,c,i); o=put(me,x,y,z,math.radians(face),'person'); Lf.dress(o,**{**Lf.LOOK.get(key,{}),**k})
    man('m6','look',4,-262.2,-26.4,ZT+.05,140,c_top='#7f8f9c'); man('f1','talk',9,-261.2,-26.0,ZT+.05,200,c_top='#d8c3a8'); man('f3','look',14,-271.8,-38.2,ZT+.05,150,c_top='#a34f45'); man('m8','sit',6,-265.56,-26.62,ZT+.05,130,c_top='#4d6a80')
    b=Lf.data('m5')['c_walk'].shape[0]; T=_T
    for key,k,at,dr,i,top in(('m5','a',.33,1,3,'#e6e3da'),('f6','a',.342,1,11,'#8a5a6a'),('m4','b',.55,-1,7,'#4b5a72'),('f5','a',.72,1,15,'#d9cbb2')):       # 흙길을 걷는 사람
        p,L,z=T[k]; j=int(at*len(p)); d=(p[min(j+2,len(p)-1)]-p[j-2])*dr; q=p[j]+np.array([-d[1],d[0]])/math.hypot(*d)*.28*(1 if i%2 else -1); man(key,'walk',i%b,*q,G(*q)-.01,math.degrees(math.atan2(d[1],d[0])),c_top=top)
    for key,i,at,dr,o,top in(('f7',4,.30,1,.5,'#b9a78c'),('m1',16,.31,1,-.4,'#33415c'),('m3',9,.62,-1,.6,'#767a80'),('f8',2,.86,1,.3,'#2d3a36')):                         # 둘레 길
        p=smooth(RING,.5,4); j=int(at*len(p)); d=(p[j+2]-p[j-2])*dr; q=p[j]+np.array([-d[1],d[0]])/math.hypot(*d)*o; man(key,'walk',i%b,*q,E(*q)+.07,math.degrees(math.atan2(d[1],d[0])),c_top=top)
def build():
    """물건들은 단지 조경(T_land)과 섞이지 않게 T_hill 에 모은다: land 만 다시 만들어도 정자와 계단이 남는다"""
    import facade as K; c=bpy.data.collections.get('T_hill') or bpy.data.collections.new('T_hill'); sc=bpy.context.scene.collection.children; old=K.CO.get('land')
    if c.name not in sc: sc.link(c)
    K.CO['land']=c
    try: place()
    finally:
        if old is not None: K.CO['land']=old
        else: K.CO.pop('land',None)
        for o in c.objects: o['b']='hill'
def place():
    import time,facade as K,land as Ld,sur_land as SL,sur_wood as W
    t=time.time(); Z=SL.hs(); h0=SL.gblur(Z['near_h0'][int(BOX[1]+820)-12:int(BOX[3]+820)+13,int(BOX[0]+820)-12:int(BOX[2]+820)+13].astype(F4),1.); B1=lambda x,y:grid((h0,BOX[0]-12,BOX[1]-12,1.),x,y); H=lambda x,y:SL.HH(x,y).astype(float); mats(); W.mats(); W.REC=None; _T.clear(); _R.clear(); old=foot(); H=raised(H,old); Hr=onroad(H)
    gx,gy=np.meshgrid(np.arange(BOX[0],BOX[2]+.1,.5),np.arange(BOX[1],BOX[3]+.1,.5)); hb=np.maximum(B1(gx,gy),np.maximum(hits('s',gx,gy),hits('w',gx,gy))); B0=lambda x,y:grid((hb,BOX[0],BOX[1],.5),x,y); foot.p=reach()      # 바닥 = 땅과 찻길 비탈·보도 가운데 높은 쪽
    U,PT,A,Bq,DS=skin(B0,H,Hr); press(U,A,old)
    def G(x,y): x,y=np.asarray(x,float),np.asarray(y,float); return np.where((grid(A,x,y)>.6)&(x>BOX[0])&(x<BOX[2])&(y>BOX[1])&(y<BOX[3]),grid(U,x,y),Hr(x,y))
    stairs(); [put(m,PAV[0],PAV[1],ZT+.05,math.radians(33.5),'rail') for m in palgak()]
    yd=[to_st(*p) for p in YARD]; Ld.pave(yd,lambda S,T_,I,J,r:np.array(list('RRRRRQQQSS'))[r.randint(0,10,len(S))],.1,.2,.5,.35,ZT+.05,4.,False); Ld.curb(yd,.14,.05,'l_gl',True,ZT+.03)
    for x,y,a in((-265.9,-26.4,130),(-267.4,-28.6,130),(-272.9,-37.2,150),(-268.0,-38.9,-52),(-260.4,-28.3,-35)): put(Ld.backbench(),x,y,ZT+.05,math.radians(a+90))
    put(K.cached(('sh_board',),board,False,''),-261.6,-30.7,ZT+.05,math.radians(-120)); put(Ld.pylon(),-220.6,-19.6,float(G([-220.6],[-19.6])[0]),math.radians(120)); put(Ld.bin_(),-223.4,-19.2,float(G([-223.4],[-19.2])[0]),math.radians(150))
    # 길: 둘레 길은 가운데 아스팔트와 양쪽의 밝은 띠
    ring=[(-1.9,-1.12,'sh_side',0.),(1.12,1.9,'sh_side',0.),(-1.12,1.12,'sh_asph',.012)]; rg_=ribbon('HillRing',RING,ring,Hr,.055,.4,.5,'walk',((NE,1.12),(SW,1.12))); gl=tuck(rg_); q=bpy.data.objects.get('HillRingSide'); q and bpy.data.objects.remove(q); bank(rg_,gl); ribbon('HillNE',NE,ring,H,.035); ribbon('HillSW',SW,ring,H,.035); ribbon('HillLink',LINK,[(-1.5,1.5,'t_blk',0.)],meet(rg_,Hr),.03,.6,.3,'walk',gd=Hr); ribbon('HillG1',G1,[(-.95,.95,'sh_cream',0.)],Hr,.03); ribbon('HillG2',G2,[(-.95,.95,'sh_cream',0.)],H,.045)
    rows(H,W); turf(U,PT,A,Bq,DS,W,Hr); garden(H,W)
    L=Ld.lamp(4.6,1); p=smooth(RING,.5,4); l=arcs(p)
    for s in np.arange(9.,l[-1]-6,24.): j=int(np.searchsorted(l,s)); d=p[min(j+2,len(p)-1)]-p[j-2]; n=np.array([-d[1],d[0]])/math.hypot(*d); n=n if np.dot(n,p[j]-np.array((-262,-33)))>0 else -n; q=p[j]+n*2.5; put(L,*q,gl(*q,float(Hr(q[:1],q[1:])[0])),math.atan2(-n[1],-n[0]))
    for x,y,a in((-264.5,-23.95,-60),(-273.0,-34.9,-20)): put(Ld.lamp(3.8,1),x,y,ZT+.05,math.radians(a))
    rs=rng(17); B=W.Bag(); q=np.array(TREE); W.plantby(B,('zelkova','fringe','maple','pine'),(.35,.25,.2,.2),q[:,0],q[:,1],rs,(.42,.66),(.4,.8),(420.,700.),z=G(q[:,0],q[:,1])); q=np.array(BIG); W.plantby(B,('oak','pine','zelkova'),(.4,.3,.3),q[:,0],q[:,1],rs,(.8,1.1),(.4,.8)); B.put('hill')
    q=np.array([(a+rs.normal(0,3.),b+rs.normal(0,3.)) for a,b in TREE[:20] for _ in range(2)]); k=np.array([min(pdist(q[:,0],q[:,1],T_,False)[0][i] for T_ in(RING,NE,SW,LINK,G1,G2,S1,S2))>3.2 and not pip(q[i:i+1,0],q[i:i+1,1],foot())[0] and not pip(q[i:i+1,0],q[i:i+1,1],GARD)[0] for i in range(len(q))]); q=q[k]; B=W.Bag(); W.plantby(B,('shrub',),(1.,),q[:,0],q[:,1],rs,(.28,.5),(.4,.8),(0.,330.),z=G(q[:,0],q[:,1])); B.put('hillshr')
    people(U,Hr); del foot.p; print('sur_hill',round(time.time()-t,1),'초',flush=True)
