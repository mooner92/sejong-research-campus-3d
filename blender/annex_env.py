"""별관 주변: 한누리대로와 BRT 중앙차로, 도움1로·도움2로, 옥상정원이 이어지는 정부세종청사(원경 덩어리), 호텔, 환승센터, 도심, 산 능선
지도 자료는 data/annex(OpenStreetMap). 건물 높이와 세부는 사진을 보고 단순화했다. 표지판·간판에는 글자가 없다. 청사는 지도에 공개된 윤곽만 쓴다"""
from annex_kit import *
from mathutils import noise
import annex_tower as TW
R_=random.Random
# 한누리대로 중심선(건물 좌표): 버스 전용차로 가운데
BC=[(-900,40),(-620,22),(-506,16),(-408,13),(-332,5),(-245,-6.5),(-141,-20),(-82,-25.5),(11,-26.5),(87,-26.5),(219,-29.5),(356,-29),(460,-28.5),(560,-31),(900,-40)]
cy=lambda x:float(np.interp(x,[p[0] for p in BC],[p[1] for p in BC]))
geo=lambda e:[ll(q['lon'],q['lat']) for q in e['geometry'] if q]
def ways():
    for e in J('ways'):
        if 'geometry' in e and len(e['geometry'])>1: yield e.get('tags',{}),[Lc(p) for p in geo(e)]
def dense(P,d=6.):
    o=[tuple(P[0])]
    for a,b in zip(P,P[1:]): n=max(1,int(math.dist(a,b)/d)); o+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(1,n+1)]
    return o
def gov_polys():
    """청사 동별 바깥 윤곽(월드)과 안뜰"""
    r=next(e for e in J('relations') if e['id']==17938331); o=[(m['ref'],ccw(geo(m))) for m in r['members'] if m.get('geometry') and len(m['geometry'])>4]
    h=next(e for e in J('relations') if e['id']==7286156); return o,[ccw(geo(m)) for m in h['members'] if m['role']=='inner']
# ================================================================== 땅
def fillet(x,y,sx,sy,r):
    return [(x,y),(x+sx*r,y)]+[(x+sx*r-sx*r*math.sin(t),y+sy*r-sy*r*math.cos(t)) for t in np.linspace(0,math.pi/2,9)[1:-1]]+[(x,y+sy*r)]
RD=('road','lot')
LOTS=[(250,352,124,178),(312,452,232,256)]                                             # 북쪽 원경의 공영주차장(창작 배치)
LOWS=[(256,284,190,205,3),(292,316,190,205,4),(324,350,190,205,2),(316,346,264,280,4),(356,382,266,282,5),(392,420,268,284,3),(500,524,236,256,4),(534,566,238,258,3)]      # 그 둘레 낮은 상가(창작)
def ground():
    """겹친 다각형을 삼각분할로 나눠 차도·보도·잔디를 서로 다른 높이의 판으로 만들고, 경계마다 진짜 경계석을 세운다"""
    P=[];cl=[]                                                                            # 다각형, 종류(뒤에 올수록 우선)
    def a(p,c): P.append(p); cl.append(c)
    a([(-1500,-1500),(1500,-1500),(1500,1500),(-1500,1500)],'land')
    st=lambda o0,o1,x0,x1:[(x,cy(x)+o0) for x in np.arange(x0,x1+.1,12)]+[(x,cy(x)+o1) for x in np.arange(x0,x1+.1,12)[::-1]]
    a([(-8.5,-9),(85.,-9),(103,112),(-8.5,112)],'walk'); a([(98,-9),(228,-12),(228,60),(150,90),(113,101)],'walk'); a([(-22,-9),(-90,-6),(-88,115),(-22,115)],'walk'); a(st(-18,-28.5,-420,560),'walk'); a(st(18,24,-420,-95),'walk'); a(st(18,26,244,560),'walk')
    a([(-28,-46),(-34,-46),(-34,-160),(-28,-160)],'walk'); a([(-9,-46),(-3,-46),(-3,-160),(-9,-160)],'walk'); a([(-4,112),(-9,112),(-9,215),(-4,215)],'walk'); a([(-21,112),(-26,112),(-26,215),(-21,215)],'walk')
    for t,g in ways():                                                                    # 공원 산책로
        if t.get('highway') in('footway','path','cycleway') and min(math.hypot(p[0]-30,p[1]) for p in g)<520 and not all(-60<p[1]<112 and -95<p[0]<230 for p in g): a(TW.strip(dense(g,14),1.5),'path')
    W_={'tertiary':7.2,'residential':4.4,'service':2.8,'tertiary_link':3.5}
    for t,g in ways():
        h=t.get('highway')
        if h not in W_ or t.get('name')=='한누리대로' or (h=='service' and min(math.hypot(*p) for p in g)<120): continue
        w=W_[h]*(1.05 if t.get('name') in('도움1로',) else 1); a(TW.strip(dense(g,14),w if t.get('name')!='도움2로' else 6.9),'road')
    a(st(-18.5,18.5,-900,900),'road')
    for f in[(-8.0,-8,1,1,10),(-22.4,-8,-1,1,10),(-11.,-45,1,-1,11),(-25.,-45,-1,-1,11),(87.4,-8,-1,1,8),(96.8,-8,1,1,8),(91,-45,1,-1,7),(82,-45,-1,-1,7),(-91.5,-3,1,1,7),(-100.4,-3,-1,1,7),(229,-11,-1,1,10),(243,-11,1,1,10),(228.5,-48,-1,-1,10),(243,-48,1,-1,10)]: a(fillet(*f),'road')
    for x0,x1 in((12,79),(101,222)): a(st(4.6,7.6,x0,x1),'isle')                          # 중앙분리 화단
    a([(17,cy(40)-4.5),(63,cy(40)-4.5),(63,cy(40)-9.6),(17,cy(40)-9.6)],'isle'); a([(121,cy(140)+4.4),(167,cy(140)+4.4),(167,cy(140)+9.4),(121,cy(140)+9.4)],'isle')
    for x in np.arange(6,84,8.4): a([(x-1.1,-5.6),(x+1.1,-5.6),(x+1.1,-3.4),(x-1.1,-3.4)],'bed')
    for y in np.arange(8,86,7.2): a([(-5.0,y-1.3),(-3.2,y-1.3),(-3.2,y+1.3),(-5.0,y+1.3)],'bed')
    for y in np.arange(4,86,7.2): a([(-27.4,y-1.3),(-25.8,y-1.3),(-25.8,y+1.3),(-27.4,y+1.3)],'bed')
    a([(112,101),(103.,112),(-4,112),(-4,175),(80,190),(150,150)],'grass'); a([(118,-2),(222,-5),(222,2),(118,5)],'grass')
    a(st(-28.5,-31.5,-90,-37),'grass'); a(st(-28.5,-31.5,2,80),'grass')
    for x0,x1,y0,y1 in LOTS: a([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],'lot')
    for x0,x1,y0,y1,_ in LOWS: a([(x0-5,y0-5),(x1+5,y0-5),(x1+5,y1+5),(x0-5,y1+5)],'walk')
    V,F,O=cdt(P); H={'land':.13,'walk':.15,'road':0.,'isle':.17,'bed':.12,'grass':.16,'path':.14,'lot':.02}; m={'land':'an_turf','walk':'an_pave','road':'an_asph','isle':'an_shrub','bed':'an_soil','grass':'an_turf','path':'an_pathm','lot':'an_asph'}; k=K(B0); ed={}
    for t,o in zip(F,O):
        c=cl[max(o)] if o else 'land'; p,q,r=[V[i] for i in t]; t=t if (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])>0 else t[::-1]; k.add([(*V[i],H[c]) for i in t],[(0,1,2)],m[c])
        for i in range(3): ed.setdefault((t[i],t[(i+1)%3]),c)
    for (i,j),c in ed.items():                                                            # 경계석: 높은 쪽 가장자리
        d=ed.get((j,i))
        if d is None or (c in RD)==(d in RD) or c in RD: continue
        p,q=np.array(V[i]),np.array(V[j]); L=np.linalg.norm(q-p)
        if L<.02: continue
        n=np.array([-(q-p)[1],(q-p)[0]])/L*.18; z=H[c]+.012; k.q((*p,0),(*q,0),(*q,z),(*p,z),'curb'); k.q((*p,z),(*q,z),(*(q+n),z),(*(p+n),z),'curb')
    put(k.mesh('ground'),Matrix(),0,'land',0,b='G')
    b=K(); b.q((-40000,-40000,-.6),(40000,-40000,-.6),(40000,40000,-.6),(-40000,40000,-.6),'an_hill'); put(b.mesh('far'),Matrix(),0,'land',0,b='G')
    s=K(B0)                                                                              # 방축천
    for t,g in ways():
        if t.get('waterway')=='stream': g=dense(g,10); p=TW.strip(g,3.4); n=len(g); [s.q((*p[i],.17),(*p[i+1],.17),(*p[2*n-2-i],.17),(*p[2*n-1-i],.17),'water') for i in range(n-1)]
    put(s.mesh('stream'),Matrix(),0,'land',0,b='G')
def marks():
    """차선, 정지선, 횡단보도, 자전거 횡단도, 빗금, 점자블록"""
    k=K(B0); z=.014
    def seg(a,b,w,m,zz=z): a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); n=np.array([-(b-a)[1],(b-a)[0]])/max(L,1e-6)*w/2; k.q((*(a-n),zz),(*(b-n),zz),(*(b+n),zz),(*(a+n),zz),m)
    def along(off,x0,x1,w,m,dash=None):
        x=x0
        while x<x1:
            L=min(dash[0] if dash else 6.,x1-x); seg((x,cy(x)+off),(x+L,cy(x+L)+off),w,m); x+=L+(dash[1] if dash else 0)
    RG=[(-86.4,-37.4),(5.8,78.8),(103.8,222.8),(250,520),(-240,-108)]                                 # 교차로 사이 구간
    for x0,x1 in RG:
        for o in(15.,11.4,-13.2): along(o,x0,min(x1,-52.) if o==15. and x1<-30 and x0>-100 else x1,.14,'line',(3,5))
        for o in(18.1,-18.1): along(o,x0,x1,.14,'an_yel')
        for o in(4.2,-4.2): along(o,x0,x1,.15,'an_bpaint')
        along(0.,x0,x1,.13,'an_yel'); along(.25,x0,x1,.13,'an_yel'); along(7.9,x0,x1,.14,'an_yel'); along(-9.9,x0,x1,.14,'line')
        for x in(x0,x1): o=(8.1,18.3) if x==x0 else(-18.3,-9.9); seg((x,cy(x)+o[0]),(x,cy(x)+o[1]),.5,'line')
        seg((x0,cy(x0)+.4),(x0,cy(x0)+4.2),.5,'line'); seg((x1,cy(x1)-4.2),(x1,cy(x1)-.2),.5,'line')
        for x,d,O_ in[(x0+9,1,(9.8,13.2,16.6)),(x1-9,-1,(-11.6,-15.8))]:                     # 진행 방향 화살표
            for o in O_:
                p=lambda u,v:(x-d*u,cy(x)+o+v,z); k.q(*[p(*q) for q in((-2.2,-.09),(1.2,-.09),(1.2,.09),(-2.2,.09))][::1 if d<0 else -1],'line'); k.add([p(1.2,-.42),p(2.9,0),p(1.2,.42)],[(0,1,2) if d<0 else (2,1,0)],'line')
    def zebra(a,b,w,red=True):
        """a→b 로 건너는 횡단보도. 막대는 차의 진행 방향"""
        a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); t=(b-a)/L; n=np.array([-t[1],t[0]])
        for s in np.arange(.5,L-.4,.95): c=a+t*s; seg(c-n*w/2,c+n*w/2,.48,'line')
        if red: c=n*(w/2+1.7); seg(a+c,b+c,2.6,'an_red',z-.004); [seg(a+n*(w/2+q)+t*s,a+n*(w/2+q)+t*(s+.5),.12,'line') for q in(.35,3.05) for s in np.arange(0,L-.5,1.)]
    zebra((-.6,-8.6),(-.6,-44.6),5.,True); zebra((-30.5,-44.8),(-30.5,-8.2),5.,True); zebra((-22.6,2.5),(-7.8,2.5),4.4,True); zebra((-10.8,-52.),(-25.,-52.),4.4,True); zebra((97.,-8.6),(97.,-45.),5.,True); zebra((82.,-44.8),(82.,-8.4),4.6,False); zebra((98.4,2.),(87.6,2.),3.6,False); zebra((-93.,-6.),(-93.,-40.),4.6,True); zebra((226.,-11.5),(226.,-48.),5.,True)
    for x0,x1 in((-90,-36),(4.5,11.5),(79.5,81)):                                            # 분리대 빗금
        along(4.7,x0,x1,.15,'an_yel'); along(7.5,x0,x1,.15,'an_yel'); [seg((x,cy(x)+4.8),(x+2.2,cy(x)+7.4),.2,'an_yel') for x in np.arange(x0,x1-2.2,3.)]
    for y0,y1 in((-1.5,0.),(6.5,110.)):                                                       # 도움1로
        seg((-15.1,y0),(-15.1,y1),.13,'an_yel'); seg((-14.8,y0),(-14.8,y1),.13,'an_yel')
        if y1>10: [seg((x,y),(x,y+3),.14,'line') for x in(-11.3,-18.7) for y in np.arange(y0+3,y1,8)]
        for x in(-22.,-8.4): seg((x,y0),(x,y1),.14,'an_yel')
    seg((-15.4,8.4),(-22.1,8.4),.5,'line')
    # 남서쪽 합류부의 노란 안전지대: 두 차로 사이를 가르는 뾰족한 빗금 구역
    vz=[(-36.6,13.15),(-51.5,14.35),(-36.6,15.5)]; q_=lambda x,o:(x,cy(x)+o); [seg(q_(*vz[i]),q_(*vz[j]),.2,'an_yel') for i,j in((0,1),(1,2),(2,0))]
    for x in np.arange(-38.4,-48.5,-2.): t=(x+51.5)/14.9; seg(q_(x,14.35-1.12*t),q_(x+1.2*t,14.35+1.05*t),.2,'an_yel')
    for y0,y1 in((-150,-56),): seg((-18.0,y0),(-18.0,y1),.13,'an_yel'); seg((-17.7,y0),(-17.7,y1),.13,'an_yel'); [seg((-14.4,y),(-14.4,y+3),.14,'line') for y in np.arange(y0,y1,8)]
    seg((-17.5,-58.),(-11.3,-58.),.5,'line')
    def arc(c,r0,a0,a1,w,m,dash=None,zz=z-.003):
        n=max(4,int(abs(a1-a0)*r0/1.)); P=[(c[0]+r0*math.cos(a0+(a1-a0)*i/n),c[1]+r0*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]; [seg(u,v,w,m,zz) for i,(u,v) in enumerate(zip(P,P[1:])) if not dash or i%2==0]
    def ell(c,rx,ry,a0,a1,w,m,n=26): P=[(c[0]+rx*math.cos(a0+(a1-a0)*i/n),c[1]+ry*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]; [seg(u,v,w,m,z-.003) for u,v in zip(P,P[1:])]
    ell((-4.6,-7.4),12.2,29.6,math.pi,1.44*math.pi,.40,'an_gpink'); ell((-30.,1.5),9.4,13.,-.55,-.88,.40,'an_ggreen',10)      # 노면 색깔 유도선: 좌회전, 우회전
    for r0 in(25.5,): arc((-3.,-46.),r0,.55*math.pi,.95*math.pi,.14,'line',1)
    for o in(11.4,-13.2): [seg((x,cy(x)+o),(x+.9,cy(x)+o),.13,'line') for x in np.arange(-26,-5,2.2)]
    r=R_(33)
    for _ in range(70):                                                                    # 굴착 복구 자국, 균열 메움, 맨홀
        x=r.uniform(-90,215); y=cy(x)+r.choice([r.uniform(8.6,17.6),r.uniform(-17.6,-10.4),r.uniform(-4,4)]); w,h=r.choice([(.9,.9),(1.2,4.5),(.7,7.),(2.2,3.2)]); seg((x-h/2,y),(x+h/2,y),w,'an_patch',.006)
    for _ in range(60):
        x=r.uniform(-90,215); y=cy(x)+r.uniform(-17.6,17.6); g=r.uniform(-.3,.3)
        for _ in range(r.randrange(4,14)): x1,y1=x+.8*math.cos(g),y+.8*math.sin(g); seg((x,y),(x1,y1),.05,'an_seal',.008); x,y=x1,y1; g+=r.gauss(0,.35)
    for _ in range(34): x=r.uniform(-90,215); y=cy(x)+r.choice([15.,11.6,-11.8,-15.6,1.9]); k.add([(x+.33*math.cos(t),y+.33*math.sin(t),.011) for t in np.arange(0,6.28,.35)],[tuple(range(18))],'an_gun')
    zz=.158                                                                               # 점자블록(노랑)
    for a,b in(((-3.1,-7.3),(1.9,-7.3)),((-6.8,.3),(-6.8,4.7)),((-6.6,2.5),(1.,2.5)),((-.6,-7.),(-.6,2.5)),((1.,2.5),(84,2.5-3.9)),((-23.5,.3),(-23.5,4.7)),((-33,-7.4),(-28,-7.4)),((-3.1,-45.7),(1.9,-45.7)),((-33,-45.7),(-28,-45.7)),((-.6,-46),(-.6,-51)),((-.6,-51),(80,-51.2)),((94.5,-7.3),(99.5,-7.3)),((99,-1.5),(222,-3.5))): seg(a,b,.36 if math.dist(a,b)>5.2 else .62,'an_yel2',zz)
    for a,b in(((6,-47.5),(80,-47.5)),((101,-48.5),(222,-50.5)),((-88,-44),(-36,-46.6))): seg(a,b,.12,'line',zz); seg((a[0],a[1]-2.6),(b[0],b[1]-2.6),.12,'line',zz)
    put(k.mesh('marks'),Matrix(),0,'land',.4,b='G')
# ================================================================== 거리 시설
def furniture(q):
    """가로등, 신호등, 볼라드, 보행자 난간, 분리대 봉, 벤치, 자전거 거치대"""
    r=R_(6); g=.15; add=lambda me,x,y,a=0.,k='land',z=g,lg=None:put(me,B0@Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z'),0,k,.5,lg,b='G')
    lamp=cached(('lamp',),lambda k:(k.cyl((0,0,0),.16,.5,M['an_gun'],14),k.cyl((0,0,.4),.095,9.4,M['an_mull'],14,.06),k.rod((0,0,9.6),(0,-2.6,10.15),.045,M['an_mull'],10),k.rod((0,0,9.0),(0,-.9,9.8),.025,M['an_mull'],8),k.cyl((0,-2.75,10.02),.34,.15,M['an_gun'],24,.22),k.rod((0,0,5.4),(0,.8,5.55),.03,M['an_mull'],8),k.cyl((0,.86,5.42),.2,.1,M['an_gun'],18,.13)),0,True)
    bulb=cached(('bulb',),lambda k:(k.cyl((0,-2.75,10.0),.28,.02,M['an_bulb'],20),k.cyl((0,.86,5.40),.16,.02,M['an_bulb'],16)))
    LP=[(x,cy(x)+19.35,0) for x in(3.6,18.6,43.8,69.,112,142,172,202)]+[(x,-46.3,math.pi) for x in(6,34,62)]+[(x,cy(x)-19.8,math.pi) for x in(108,138,168,198,262,292,330)]+[(x,cy(x)+19.6,0) for x in(-40,-64,-88,-130,-165)]+[(x,cy(x)-19.7,math.pi) for x in(-32,-58,-84,-130,-165,-200)]+[(-6.9,y,-math.pi/2) for y in(26.,54.8,83.6)]+[(-23.6,y,math.pi/2) for y in(14.8,43.6,72.4,96)]+[(-9.3,y,-math.pi/2) for y in(-72,-100)]
    for x,y,a in LP:
        add(lamp,x,y,a); add(bulb,x,y,a,'light',g,'city'); p=B0@Matrix.Translation((x,y,0))@Matrix.Rotation(a,4,'Z')@Vector((0,-2.75,9.9))
        if -110<x<215: l=bpy.data.lights.new('st','SPOT'); l.energy=7000 if abs(abs(a)-1.57)>.1 else 4800; l.spot_size=2.35; l.spot_blend=.7; l.shadow_soft_size=.3; l.color=(1,.76,.48); o=bpy.data.objects.new('stl',l); bpy.context.scene.collection.objects.link(o); o.location=p; o['lg']='city'
    def signal(k,arm=6.5):
        k.cyl((0,0,0),.15,7.4,M['an_mull'],14,.10); k.rod((0,0,6.7),(0,-arm,7.0),.07,M['an_mull'],10); k.b(-.14,.14,-arm-.3,-arm+1.2,6.5,6.92,M['an_gun']); k.b(-.16,.16,-.35,.35,2.6,3.5,M['an_gun'])
        for i,c in enumerate(('an_sigr','an_dark','an_dark','an_dark')): k.cyl((.14,-arm-.1+i*.36,6.71),.13,.02,M[c],16,axis=Vector((1,0,0)))
        k.b(-.03,.03,-arm+1.7,-arm+4.,6.5,7.3,M['an_bluep']); k.b(-.035,.035,-arm+1.8,-arm+3.9,6.88,6.92,M['an_wmet'])
    sg=cached(('sig',),signal,0,True)
    # 기둥은 모서리 보도 안(연석에서 1 m 남짓), 팔은 차도 위, 등은 마주 오는 차를 본다(교차로 건너편 신호)
    for x,y,a in((-26.3,-4.1,0),(-6.9,-49.1,math.pi),(-29.1,-49.1,math.pi/2),(-4.3,-4.3,-math.pi/2),(84.3,-4.9,0),(93.7,-47.7,math.pi),(225.3,-7.3,0)): add(sg,x,y,a)
    bol=cached(('bol',),lambda k:(k.cyl((0,0,0),.075,.88,M['an_gun'],14),k.cyl((0,0,.70),.079,.06,M['an_sus'],14),k.sph((0,0,.88),.075,M['an_gun'],8,.6)),0,True)
    for i in range(7): t=.15+i*.21; add(bol,-8+10-10*math.sin(t)+.9,-8+10-10*math.cos(t)+.9); add(bol,-22.4-10+10*math.sin(t)-.9,-8+10-10*math.cos(t)+.9); add(bol,-11+11-11*math.sin(t)+.9,-45-11+11*math.cos(t)-.9); add(bol,-25-11+11*math.sin(t)-.9,-45-11+11*math.cos(t)-.9)
    post=cached(('post',),lambda k:(k.cyl((0,0,0),.10,.05,M['an_dark'],12),k.cyl((0,0,.05),.045,.72,M['an_org'],12),k.cyl((0,0,.42),.047,.07,M['an_wmet'],12),k.cyl((0,0,.60),.047,.07,M['an_wmet'],12)),0,True)
    for x in np.arange(-88,-36,2.6): add(post,x,cy(x)+4.6,0,'land',0); add(post,x,cy(x)+7.6,0,'land',0)
    for y in np.arange(8,108,2.6): add(post,-14.95,y,0,'land',0)
    for t in np.linspace(.06,1,7): add(post,-51.5+14.9*t,cy(-51.5+14.9*t)+14.35-1.2*t,0,'land',0); add(post,-51.5+14.9*t,cy(-51.5+14.9*t)+14.35+1.15*t,0,'land',0)      # 안전지대 시선유도봉
    def fence(k,L=2.4,h=1.05):
        for x in(-L/2,): k.b(x-.03,x+.03,-.03,.03,0,h+.12,M['an_gun'])
        for z in(.14,h): k.b(-L/2,L/2,-.02,.02,z-.02,z+.02,M['an_gun'])
        [k.b(x-.008,x+.008,-.008,.008,.14,h,M['an_gun']) for x in np.arange(-L/2+.16,L/2,.15)]
    fe=cached(('fence',),fence)
    for y in np.arange(8.5,108,2.4): add(fe,-7.9,y,math.pi/2); add(fe,-22.5,y,math.pi/2)
    for x in np.arange(12,76,2.4): add(fe,x,cy(x)+18.75)
    for x in np.arange(-86,-37,2.4): add(fe,x,cy(x)+18.8,math.atan2(cy(x+1)-cy(x-1),2))
    k=K(B0)
    for o in(5.0,-5.2):
        for x in np.arange(-232,-45,6.): a,b_=np.array((x,cy(x)+o)),np.array((x+5.94,cy(x+5.94)+o)); g_=math.atan2(*(b_-a)[::-1]); k.box((*((a+b_)/2),.62),(5.94,.26,1.24),M['conc'],g_); k.box((*((a+b_)/2),1.30),(5.94,.05,.05),M['an_steel'],g_)
    put(k.mesh('barrier',.02),Matrix(),0,'land',.5,b='G')
    def pick(k):
        for z in(.35,1.75): k.b(-1.5,1.5,-.025,.025,z-.025,z+.025,M['an_gun'])
        [k.b(x-.02,x+.02,-.035,.035,.1,2.1,M['an_mull']) for x in np.arange(-1.45,1.5,.17)]
    pk=cached(('pick',),pick)
    for x0,x1 in((-86,-36),(3,80),(101,222)):
        for x in np.arange(x0,x1,3.): add(pk,x,cy(x)-28.9,math.atan2(cy(x+1)-cy(x-1),2),'rail')
    bn=cached(('bench',),lambda k:([k.b(-.95,.95,y,y+.10,.42,.46,M['an_deck']) for y in(-.22,-.10,.02,.14)],[k.b(x-.04,x+.04,-.2,.22,0,.42,M['an_gun']) for x in(-.7,.7)]))
    for x in(10.2,27,35.4,52.2,60.6,77.4): add(bn,x,-4.3)
    for y in np.arange(11.6,80,14.4): add(bn,-3.6,y,math.pi/2)
    def bike(k,c):
        for x in(-.52,.52):
            for i in range(20): a,b=i*math.pi/10,(i+1)*math.pi/10; k.rod((x+.33*math.cos(a),0,.33+.33*math.sin(a)),(x+.33*math.cos(b),0,.33+.33*math.sin(b)),.018,M['an_dark'],5)
        for a,b in(((-.52,.33),(-.12,.33)),((-.12,.33),(.36,.80)),((-.12,.33),(-.22,.85)),((-.22,.78),(.36,.80)),((-.52,.33),(-.22,.78)),((.52,.33),(.36,.95))): k.rod((a[0],0,a[1]),(b[0],0,b[1]),.02,M[c],6)
        k.b(-.34,-.12,-.06,.06,.85,.90,M['an_dark']); k.rod((.36,-.24,.96),(.36,.24,.96),.014,M['an_dark'],6)
    bk=[cached(('bike',c),lambda k,c=c:bike(k,c)) for c in('an_yel2','an_wmet','an_bpaint','an_gun')]
    for x in[*np.arange(11,17,.55),*np.arange(44,51,.55),*np.arange(64,68,.55)]: add(r.choice(bk),x,-1.3,math.pi/2+r.uniform(-.12,.12))
def station(q):
    """BRT 정류장: 짙은 회색 금속 상자, 앞으로 기운 평행사변형 양끝, 유리 개구부, 지붕 태양광"""
    for x0,x1,yc,sg in((19,61,cy(40)-7.1,1),(123,165,cy(140)+6.9,-1)):
        k=K(B0); w=2.2; e=1.5
        for s in(-1,1):
            y=yc+s*w
            for z0,z1 in((.17,.55),(2.75,3.55)): k.q(*[(x,y,z) for x,z in((x0+e*z0/3.5,z0),(x1-e*(1-z0/3.5)*0+e*z0/3.5*0,z0),(x1+e*(z1-z0)/3.5*0,z1),(x0+e*z1/3.5,z1))][::1 if s<0 else -1],'an_gun')
            n=14
            for i in range(n+1): x=x0+1.6+(x1-x0-2.2)*i/n; k.b(x-.05,x+.05,y-.06,y+.06,.17,3.4,M['an_gun'])
            for i in range(n):
                a,b=x0+1.7+(x1-x0-2.2)*i/n,x0+1.5+(x1-x0-2.2)*(i+1)/n
                if i%3!=1: k.q((a,y,.55),(b,y,.55),(b,y,2.75),(a,y,2.75),'an_shop')
        k.add([(x0,yc-w,.17),(x0,yc+w,.17),(x0+e,yc+w,3.55),(x0+e,yc-w,3.55)],[(3,2,1,0)],'an_gun'); k.b(x1-.12,x1,yc-w,yc+w,.17,3.55,M['an_gun']); k.b(x0+.9,x1+.3,yc-w-.35,yc+w+.35,3.5,3.72,M['an_gun']); k.b(x0+2,x1-1,yc-.8,yc+.8,.17,.62,M['an_deck'])
        for x in np.arange(x0+3,x1-2,3.1): k.box((x,yc,3.86),(2.9,3.6,.05),M['an_pv'],0,(.05,'X'))
        put(k.mesh('station'),Matrix(),0,'land',.5,b='G')
        for x in np.arange(x0+3,x1-2,2.6): q.box(x-.9,x+.9,yc-.06,yc+.06,3.36,3.40,'an_lamp',9.,(1,.92,.80),B0)
        for i,x in enumerate(np.arange(x0+5,x1-3,8.)): q.box(x,x+1.1,yc-.05,yc+.05,.9,2.3,'an_room',1.4,[(.25,.55,.85),(.85,.45,.35),(.3,.65,.55),(.9,.8,.5)][i%4],B0)
def bus(mx,art=True,seed=0):
    """굴절버스: 자홍색과 흰색, 어두운 띠창"""
    def body(k,x0,x1,front=False,back=False,m1='an_bus',m2='an_wmet'):
        pr=[(-1.25,.38),(-1.27,1.0),(-1.24,2.9),(-1.05,3.18),(0,3.24),(1.05,3.18),(1.24,2.9),(1.27,1.0),(1.25,.38)]; n=len(pr); xs=[x0,x0+.5,(x0+x1)/2+.8,x1-.35,x1]; ins=[.06 if back else 0,0,0,0,.10 if front else 0]; vs=[(x-(.10*(z/3.2) if j==4 and front else 0),y*(1-i),z-(z-1.8)*i*.8) for j,(x,i) in enumerate(zip(xs,ins)) for y,z in pr]
        for j in range(len(xs)-1): k.add(vs,[(j*n+i,(j)*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for i in range(n)],m1 if j>=2 else m2)
        k.add(vs,[tuple(range(n-1,-1,-1)),tuple(range((len(xs)-1)*n,len(xs)*n))],m1)
        for s in(-1,1): k.q(*[(x,s*1.272,z) for x,z in((x0+.4,1.25),(x1-.9,1.25),(x1-.9,2.65),(x0+.4,2.65))][::1 if s<0 else -1],'an_busg'); [k.b(x-.03,x+.03,min(s*1.27,s*1.285),max(s*1.27,s*1.285),1.25,2.65,M['an_gun']) for x in np.arange(x0+1.6,x1-1.2,1.35)]
        for x in((x0+1.6),(x1-2.4)) if art else (x0+2.2,x1-2.6): [k.rod((x,s*1.0,.48),(x,s*1.285,.48),.48,M['an_dark'],22) or k.rod((x,s*1.28,.48),(x,s*1.30,.48),.24,M['an_mull'],16) for s in(-1,1)]
        if front: k.q((x1+.01,-1.0,1.05),(x1+.01,1.0,1.05),(x1-.08,1.0,2.75),(x1-.08,-1.0,2.75),'an_busg'); [k.b(x1-.02,x1+.03,s*.85-.18,s*.85+.18,.62,.78,M['an_hl']) for s in(-1,1)]
        if back: [k.b(x0-.02,x0+.03,s*1.0-.10,s*1.0+.10,.8,1.5,M['an_tl']) for s in(-1,1)]
        k.b(x0+1,x0+3.6,-.8,.8,3.2,3.46,M['an_wmet'])
    k=K(); body(k,.3,9.2,True);
    if art: [k.b(-.35+i*.13,-.27+i*.13,-1.12,1.12,.5,3.02,M['an_dark']) for i in range(6)]; body(k,-8.6,-.4,False,True,'an_wmet','an_bus')
    put(k.mesh('bus',0,True),mx,0,'car',.5,b='G')
def life():
    """차와 사람(창작). 형태는 ccb 패키지(MIT), 색은 한국 거리의 흰·검·은·회색 위주"""
    import ccb.assets.vehicles as VH, ccb.assets.people as PP
    r=R_(17); c=bpy.data.collections.new('T_G_car'); bpy.context.scene.collection.children.link(c)
    VH.text=lambda *a,**k:None                                                             # 번호판·차체 글자를 만들지 않는다(이 프로세스 안에서만)
    col=[((.78,.78,.77),0,10),((.018,.018,.02),.2,7),((.42,.43,.44),.8,5),((.17,.175,.18),.7,4),((.62,.62,.60),.8,3),((.03,.06,.14),.5,1.5),((.25,.03,.03),.3,1.),((.55,.50,.42),.7,.8)]; kd=[('sedan',0),('sedan',1),('suv',0),('suv',1),('hatch',0),('minivan',0)]
    def car(x,y,a):
        k,v=r.choices(kd,[4,3,4,3,2,2])[0]; C_,m,_=r.choices(col,[w for *_,w in col])[0]
        for o in VH.put(k,c,np.array(B0@Matrix.Translation((x,y,.0))@Matrix.Rotation(a,4,'Z')),C_,v,m,.25): o['k']='car'; o['b']='G'; o['f']=0; o['u']=r.random()
    SB=[16.75,13.2,9.75]; NB=[-11.6,-15.7]
    for o in SB:                                                                           # 남행: 신호에 걸린 줄과 달리는 차
        x=5.6+r.uniform(0,1)
        for _ in range(r.choice([3,4,5])): car(x+2.6,cy(x)+o+r.uniform(-.15,.15),math.pi); x+=r.uniform(6.2,7.6)
        x+=r.uniform(8,20)
        while x<79: car(x,cy(x)+o,math.pi); x+=r.uniform(12,34)
        for x0,x1 in((104,222),(-100,-38 if o!=13.2 else -56),(-300,-120),(250,520)):
            x=x0+r.uniform(0,14)
            while x<x1: car(x,cy(x)+o+r.uniform(-.2,.2),math.pi+math.atan2(cy(x+1)-cy(x-1),2)); x+=r.uniform(9,40)
    for o in NB:
        for x0,x1,n in((6,78,24),(104,222,30),(-88,-36.5,8.5),(-300,-120,34),(250,520,36)):
            x=x1-3 if n<10 else x0+r.uniform(2,n)
            while x0<x<x1: car(x,cy(x)+o+r.uniform(-.15,.15),math.atan2(cy(x+1)-cy(x-1),2)); x+=(-r.uniform(6.3,8) if n<10 else r.uniform(.5,1.3)*n)
    for x,ys,a in((-20.4,(11.6,18.8,26.2,58,92),-math.pi/2),(-17.,(11.8,33,70),-math.pi/2),(-13.1,(14,47,83),math.pi/2),(-9.9,(28,66,100),math.pi/2),(-14.2,(-61.5,-68.5,-82,-110),math.pi/2),(-21,(-70,-96),-math.pi/2),(94.,(20,52),math.pi/2)):
        for y in ys: car(x,y,a if x!=94. else a-.13)
    for x0,x1,y0,y1 in LOTS:                                                                # 주차장: 줄마다 75% 쯤 찬다
        for j in range(int((y1-y0-6)//8.4)):
            for i in range(int((x1-x0-8)/2.55)):
                if r.random()<.74 and i%13 not in(0,1): car(x0+5+i*2.55,y0+6+j*8.4,math.pi/2*(1 if j%2 else -1)+r.uniform(-.03,.03))
    bus(B0@Matrix.Translation((38,cy(38)-2.3,0)),True); bus(B0@Matrix.Translation((146,cy(146)+2.4,0))@Matrix.Rotation(math.pi,4,'Z'),True); bus(B0@Matrix.Translation((-64,cy(-64)-2.3,0))@Matrix.Rotation(.055,4,'Z'),True); bus(B0@Matrix.Translation((112.,cy(112)+13.4,0))@Matrix.Rotation(math.pi,4,'Z'),False)
    # 사람: 옷 색은 물체마다 다르게
    P=[]
    for _ in range(112):
        z=r.choices([(3,82,-6.8,-1.6),(-3.5,6,-6.,6.),(-6,-2.4,8,84),(-26.5,-24.2,8,84),(-3.,1.8,-44,-9),(-33,-28.4,-44,-9),(5,80,-50.6,-46.4),(-20,-9.5,.8,4.4),(100,220,-7.5,-3.),(24,58,cy(40)-8.4,cy(40)-5.4),(-86,-34,-3.,-1.),(94.8,99.4,-44,-9),(30,56,34,56)],[24,4,14,8,9,6,8,5,9,8,6,4,14])[0]
        x,y=r.uniform(z[0],z[1]),r.uniform(z[2],z[3]); road=-45<y<-8 and not 17<x<63 or -22<x<-8 and y>-8; a=(r.choice([0,math.pi]) if z[3]-z[2]>z[1]-z[0] else r.choice([1.57,-1.57]))+r.uniform(-.2,.2)
        for j in range(r.choice([1,1,1,1,2,2])):
            x+=j*r.uniform(.6,.75); y+=j*r.uniform(-.3,.3)
            if any(abs(x-u[0])<1.2 and math.hypot(x-u[0],y-u[1])<(1.2 if j==0 or i_<len(P)-1 else .5) for i_,u in enumerate(P)): continue
            P.append((x,y,0 if road else .19 if y>30 and x>20 else .16,a,r.random()<(.95 if road else .72)))
    C_=[Lc(p) for p in TW.smooth([PATHS[496302059][0]]+PATHS[496302059]+[PATHS[496302059][-1]],7)[1:-1]]
    for _ in range(16): i=r.randrange(4,len(C_)-6); a,b=C_[i],C_[i+1]; g=math.atan2(b[1]-a[1],b[0]-a[0])+math.pi*(r.random()<.5)-math.pi/2; P.append((a[0]+r.uniform(-.9,.9),a[1]+r.uniform(-.9,.9),GH+.64,g,r.random()<.7)); P.append((a[0]+r.uniform(-.9,.9),a[1]+r.uniform(-.9,.9),GH+.64,g+.1,r.random()<.7)) if r.random()<.6 else None
    cs={k:np.array(v) for k,v in PP.C.items()}; dk=['black','char','navy','grey','char','black','navy','camel','cream','stone','olive']; pop=['white','pale','sky','pale','white','red','cobalt']; mesh={}; pc=bpy.data.collections.new('T_G_ppl'); bpy.context.scene.collection.children.link(pc)
    for x,y,z,a,w in P:
        v=r.choice([0,1,2,3,4,5,6,7,8,9,10,11]); key=(v,'walk' if w else r.choice(['idle','alt']),r.randrange(0,PP.NW,4) if w else 0)
        if key not in mesh: mesh[key]=PP.person(*key)
        o=bpy.data.objects.new('person',mesh[key]); o.matrix_world=B0@Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z'); g=lambda L:[float(q)*r.uniform(.85,1.15) for q in cs[r.choice(L)]]+[1.]
        o['c_out']=g(dk if r.random()<.92 else pop); o['c_in']=g(['white','pale','sky','cream']); o['c_bot']=g(['black','char','navy','denim','indigo','khaki','stone','grey']); o['c_shoe']=g(['white','black','brown','pale']); o['c_hair']=[r.choice([.010,.014,.022]),.010,.008,1.]; o['c_skin']=[s*r.uniform(.92,1.06) for s in(.56,.35,.245)]+[1.]; o['c_acc']=g(dk+['cream','stone']); o['b']='G'; o['f']=0; o['k']='person'; o['u']=r.random(); pc.objects.link(o)
    for m in bpy.data.materials:
        if m.name.startswith('ppl_') and m.node_tree:
            for n in m.node_tree.nodes:
                if n.type=='ATTRIBUTE' and n.attribute_type=='INSTANCER': n.attribute_type='OBJECT'
    print('사람',len(P),'자세',len(mesh),flush=True)
# ================================================================== 나무
def pine(name,h=7.2,seed=0):
    """소나무: 붉은 줄기가 굽어 오르고 솔잎 뭉치가 층층이 납작하다"""
    r=R_(seed); k=K(); P=[Vector((0,0,0))]; d=Vector((r.uniform(-.1,.1),r.uniform(-.1,.1),1))
    for i in range(9): d=(d+Vector((r.gauss(0,.16),r.gauss(0,.16),.25))).normalized(); P.append(P[-1]+d*h/9.6)
    rad=lambda t:.17*(1-t)**.8+.03
    for i,(a,b) in enumerate(zip(P,P[1:])): k.cyl(a,rad(i/9),(b-a).length*1.03,M['an_pinebark'],9,rad((i+1)/9),axis=b-a,cap=False)
    tips=[]
    for i in range(15):
        t=r.uniform(.42,.97); j=min(int(t*9),8); o=P[j]+(P[j+1]-P[j])*(t*9-j); a=i*2.4+r.uniform(-.4,.4); L=(1.15-t*.75)*h*.36*r.uniform(.7,1.1); e=o+Vector((math.cos(a)*L,math.sin(a)*L,L*r.uniform(.02,.28))); m=(o+e)/2+Vector((0,0,-.12*L)); [k.cyl(u,.035,(v-u).length,M['an_pinebark'],5,.02,axis=v-u,cap=False) for u,v in((o,m),(m,e))]
        for _ in range(4): tips.append((e+Vector((r.gauss(0,.26)*L,r.gauss(0,.26)*L,r.gauss(0,.10))),r.uniform(.36,.60)))
        tips.append((m+Vector((r.gauss(0,.2),r.gauss(0,.2),.18)),.42))
    tips+=[(P[-1]+Vector((r.gauss(0,.4),r.gauss(0,.4),r.uniform(-.3,.25))),.5) for _ in range(6)]
    for c,s in tips:                                                                       # 솔잎 뭉치: 가는 바늘 묶음
        for _ in range(95):
            u=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(.35,.55))).normalized(); q=c+Vector((u.x*s*1.35,u.y*s*1.35,u.z*s*.42))*r.uniform(.35,1.); n=(u+Vector((r.gauss(0,.35),r.gauss(0,.35),r.gauss(.35,.3)))).normalized(); w=n.orthogonal().normalized()*.018; e=n*r.uniform(.16,.28); v=n.cross(w); k.add([q-w,q+w,q+e+w*.4,q+e-w*.4],[(0,1,2,3)],'an_needle'); k.add([q-v,q+v,q+e+v*.4,q+e-v*.4],[(0,1,2,3)],'an_needle')
    me=k.mesh(name); me.transform(Matrix.Translation(OC[me.name])); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.location=(0,0,-9000); return o
def urban(name,i,cols,keep=.42,size=1.35,seed=0,season=None):
    """느티나무형 가로수: ccb 패키지(MIT)의 가지와 잎 뭉치를 한 덩어리 메시로 합친다. 잎은 빛이 비친다"""
    import ccb.assets.trees as CT
    rs=np.random.RandomState(seed); wood,Mx=CT._variant(i); Mx=np.array(Mx)[rs.rand(len(Mx))<keep]; ml=f'an_zl_{cols[0][1:]}'
    if ml not in M:
        m=mat(ml,cols[0],.55,spec=.3); N,p=nt(m); c=N.ramp(N.n('ShaderNodeNewGeometry').outputs['Random Per Island'],[(j/(len(cols)-1),q) for j,q in enumerate(cols)]); c=season(N,c) if season else c; N.t.links.new(c,p.inputs['Base Color']); tl=N.n('ShaderNodeBsdfTranslucent',Color=N.n('ShaderNodeHueSaturation',Hue=.485,Saturation=.85,Value=1.0,Color=c).outputs[0]); o=[n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL'][0]; N.t.links.new(N.n('ShaderNodeMixShader',i0=.24,i1=p.outputs[0],i2=tl.outputs[0]).outputs[0],o.inputs[0])
    def arr(me): v=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',v); return v.reshape(-1,3)
    V=[arr(wood)]; F=[tuple(f.vertices) for f in wood.polygons]; mi=[0]*len(F); n=len(V[0]); CL=[]
    for c in CT._clusters('tree'):
        f=[tuple(q.vertices) for q in c.polygons if c.materials[q.material_index].name=='st_leaf']; u=sorted({a for q in f for a in q}); ix={a:b for b,a in enumerate(u)}; CL.append((arr(c)[u],np.array([[ix[a] for a in q] for q in f])))
    pick=rs.randint(0,len(CL),len(Mx)); LF=[]
    for j,(v,f) in enumerate(CL):
        m4=Mx[pick==j]; w=np.einsum('nij,vj->nvi',m4[:,:3,:3]*size,v)+m4[:,None,:3,3]; V.append(w.reshape(-1,3).astype('f4')); LF.append((f[None]+np.arange(len(m4))[:,None,None]*len(v)+n).reshape(-1,3)); n+=len(m4)*len(v)
    L=np.concatenate(LF); F+=list(map(tuple,L.tolist())); mi+=[1]*len(L); me=bpy.data.meshes.new(name); me.from_pydata(np.concatenate(V).tolist(),[],F); me.materials.append(M['an_bark']); me.materials.append(M[ml]); me.polygons.foreach_set('material_index',mi); me.update(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.location=(0,0,-9000); return o
PATHW={'tertiary':9.5,'residential':6.5,'service':4.5,'tertiary_link':5.}
def mask():
    """나무를 심어도 되는 자리(건물 좌표 1 m 격자): 건물·도로·하천·산책로·주차장은 비운다"""
    from PIL import Image,ImageDraw
    O=1300; im=Image.new('L',(2*O,2*O),0); d=ImageDraw.Draw(im); T=lambda p:[(q[0]+O,q[1]+O) for q in p]; fill=lambda p,w=6:(d.polygon(T(p),fill=1),d.line(T(p+p[:1]),fill=1,width=w))
    for _,p in gov_polys()[0]: fill([Lc(q) for q in p])
    for e in J('buildings'):
        if len(e.get('geometry',[]))>3: fill([Lc(q) for q in ccw(geo(e))])
    fill(TW.OUT); [fill([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],8) for x0,x1,y0,y1,*_ in LOTS+LOWS]
    for t,g in ways():
        w=PATHW.get(t.get('highway'),1.8 if t.get('highway') in('footway','path','cycleway') else 5. if t.get('waterway')=='stream' else 0)
        if w and t.get('name')!='한누리대로': d.line(T(g),fill=1,width=int(w*2),joint='curve')
    X=np.arange(-O+5,O-5,10.); d.polygon(T([(x,cy(x)-21) for x in X]+[(x,cy(x)+20.5) for x in X[::-1]]),fill=1); m=np.asarray(im,bool)
    return lambda x,y,_=0:abs(x)<O-2 and abs(y)<O-2 and not m[int(y+O),int(x+O)]
def trees():
    import full as FU
    r=R_(4); m=mat('an_pinebark','#7a4f38',.9); N,p=nt(m); g=N.n('ShaderNodeTexCoord').outputs['Object']; N.t.links.new(N.ramp(N.noise(g,9,6,.7),[(.35,'#43302a'),(.55,'#8a5a40'),(.75,'#a97453')]),p.inputs['Base Color'])
    m=mat('an_needle','#2f4a2a',.6); N,p=nt(m); q=N.n('ShaderNodeNewGeometry').outputs['Random Per Island']; N.t.links.new(N.ramp(q,[(0,'#22391f'),(.6,'#3c5a2f'),(1,'#5f7a3c')]),p.inputs['Base Color'])
    def season(N,c,amber=.36):
        """개체마다 잎 색이 다르다: 대부분 짙은 초록, 일부는 누렇게, 드물게 붉게"""
        u=N.n('ShaderNodeObjectInfo').outputs['Random']; f=N.math('FRACT',N.math('MULTIPLY',u,7.31)); a=clampr(N,f,1-amber,1-amber*.55); h=N.math('SUBTRACT',N.math('ADD',.515,N.math('MULTIPLY',u,.028)),N.math('MULTIPLY',a,N.math('ADD',.100,N.math('MULTIPLY',u,.060))))
        return N.n('ShaderNodeHueSaturation',Hue=h,Saturation=N.math('ADD',1.02,N.math('MULTIPLY',a,.30)),Value=N.math('ADD',N.math('ADD',1.05,N.math('MULTIPLY',u,.25)),N.math('MULTIPLY',a,.28)),Color=c).outputs[0]
    ts=FU.bigtree('tree_small_02','tree_small_02_LOD1',1.55,'an_t0')
    for m in ts.data.materials:
        if not m or not m.node_tree or any(k in m.name for k in('trunk','bark')): continue
        T=NT(m.node_tree)
        for n in list(m.node_tree.nodes):
            k={'BSDF_PRINCIPLED':'Base Color','BSDF_TRANSLUCENT':'Color'}.get(n.type)
            if k and n.inputs[k].links: m.node_tree.links.new(season(T,n.inputs[k].links[0].from_socket),n.inputs[k])
    assets.pbr('an_bark','japanese_zelkova_bark',.8,rough=1.,bump=1.5,val=.9)
    def cp(o): c=o.copy(); bpy.context.scene.collection.objects.link(c); return c
    pi_=[pine(f'an_p{i}',7.4,i+3) for i in range(3)]; u0,u1=[urban(f'an_u{i}',v,['#34481f','#4c6529','#6d7f36'],.5,1.2,v,season) for i,v in enumerate((3,2))]; gz=[ts]; ze=[ts,cp(ts),u0,u1]; big=[ts,cp(ts),cp(ts),u0]
    A=[];B=[];C=[];L=lambda l,x,y,s,z=.13:l.append((*W(x,y),z,s)); free=mask()
    for x in np.arange(6,84,8.4): L(B,x+r.uniform(-.2,.2),-4.5,r.uniform(.88,1.02))
    for y in np.arange(8,86,7.2): L(A,-4.1,y,r.uniform(.80,1.02))
    for y in np.arange(4,86,7.2): L(A,-26.6,y,r.uniform(.80,1.0))
    for x in np.arange(-84,-32,8): L(A,x,-3.6,r.uniform(.8,1.))
    for x in np.arange(104,222,8): L(B if r.random()<.5 else A,x,-4.4+r.uniform(-.3,.3),r.uniform(.85,1.05)); L(A,x+4,3.5,r.uniform(.8,1.1))
    for y in np.arange(-152,-54,9): L(C,-6.4,y,r.uniform(.6,.8)); L(C,-31.4,y,r.uniform(.6,.8))
    for x in np.arange(-240,520,8.5):                                                      # 청사 쪽 완충 녹지: 소나무가 섞인 두세 줄
        if abs(x+18)<16 or abs(x-87)<10 or abs(x-236)<14 or abs(x+104)<10: continue
        for o in(-33,-38.5,-44,-50):
            y=cy(x)+o+r.uniform(-1.8,1.8); x_=x+r.uniform(-2.5,2.5)
            if r.random()<.93 and free(x_,y): (B if r.random()<.5 else C).append((*W(x_,y),.1,r.uniform(.85,1.25) if r.random()<.6 else r.uniform(.6,.8)))
    # 공원·하천 가와 북쪽 원경: 무리 지은 나무. 격자에서 조금씩 어긋나게 심어 겹치지 않는다. 북쪽(멈춤 화면 뒤쪽)은 빽빽하게
    for gx in np.arange(-430,800,6.6):
        for gy in np.arange(-430,640,6.6):
            x,y=gx+r.uniform(-2.9,2.9),gy+r.uniform(-2.9,2.9); north=x>90 and y>95; n=noise.noise(Vector((x/42,y/42,3.1)))+.5*noise.noise(Vector((x/13,y/13,8.)))
            if math.hypot(x-60,y-60)>(640 if north else 460) or n<(-.20 if north else .02) or -56<y<112 and -100<x<232 or not free(x,y): continue
            L(C if r.random()<.80 else B,x,y,r.uniform(.60,1.10),.05)
    for x0,x1,y0,y1 in LOTS:                                                               # 주차장 둘레와 줄 사이
        for x in np.arange(x0+2,x1,9.): L(C,x,y0-2.6,r.uniform(.6,.8)); L(C,x,y1+2.6,r.uniform(.6,.8))
    for gx in np.arange(-1150,1250,8.8):                                                   # 중간 거리의 빈 땅: 먼 숲과 한 덩어리로 합친다
        for gy in np.arange(-1150,1250,8.8):
            x,y=gx+r.uniform(-4,4),gy+r.uniform(-4,4); d=math.hypot(x-60,y-60); north=x>90 and y>95
            if d<(640 if north else 460) or d>1150 or noise.noise(Vector((x/70,y/70,4.4)))+.4*noise.noise(Vector((x/22,y/22,1.4)))<(-.12 if north or y>200 else .08) or not free(x,y): continue
            MIDT.append((*W(x,y),-.4,r.uniform(.6,1.05)))
    scatter('AT',A,ze,3); scatter('AP',B,pi_,4); scatter('AC',[(x,y,z,k*1.2) for x,y,z,k in C],big,5); print('나무',len(A),len(B),len(C),flush=True)
    # 관목: 화단, 울타리 안쪽, 청사 옥상
    sh=[X.treeproto(f'ansh{i}',M[f'an_leaf{[0,1,4,2][i]}'],230,.95,.62,.105,70+i) for i in range(4)]; H=[]
    hd=lambda x0,x1,y0,y1,st,s=(.6,1.),z=.12:[H.append((*W(x0+(x1-x0)*t+r.uniform(-.2,.2),y0+(y1-y0)*t+r.uniform(-.2,.2)),z,r.uniform(*s))) for t in np.arange(0,1,st/math.dist((x0,y0),(x1,y1)))]
    for x0,x1 in((13,78),(102,221)): hd(x0,x1,cy(x0)+5.6,cy(x1)+5.6,.62,(.45,.8)); hd(x0,x1,cy(x0)+6.7,cy(x1)+6.7,.62,(.45,.8))
    for x0,x1 in((-86,-38),(3,79),(101,221)): hd(x0,x1,cy(x0)-30.,cy(x1)-30.,.75,(.9,1.35)); hd(x0,x1,cy(x0)-31.2,cy(x1)-31.2,.8,(.8,1.3))
    for x in np.arange(6,84,8.4): [H.append((*W(x+r.uniform(-.9,.9),-4.5+r.uniform(-.9,.9)),.1,r.uniform(.25,.45))) for _ in range(5)]
    for y in np.arange(8,86,7.2): [H.append((*W(-4.1+r.uniform(-.7,.7),y+r.uniform(-1.1,1.1)),.1,r.uniform(.2,.4))) for _ in range(5)]
    return H,sh,gz,pi_
# ================================================================== 정부세종청사(원경 덩어리)
TUFT=[]; PINK=[]
def tuft(name,seed,mt='an_blade'):
    r=R_(seed); k=K()
    for _ in range(34):
        a=r.random()*6.283; b=r.uniform(.0,.16); h=r.uniform(.22,.5); e=r.uniform(.05,.28); u=Vector((math.cos(a),math.sin(a),0)); w=Vector((-u.y,u.x,0))*.011; p=u*b; m=p+u*e*.35+Vector((0,0,h*.62)); t=p+u*e+Vector((0,0,h)); k.add([p-w,p+w,m+w*.8,m-w*.8,t],[(0,1,2,3),(3,2,4)],mt)
    me=k.mesh(name); me.transform(Matrix.Translation(OC[me.name])); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.location=(0,0,-9000); return o
GH=30.; FL=6; GF=4.6
PATHS={496302059:[(127,-47),(106,-78),(86,-112),(79,-130),(80,-150),(92,-174),(120,-194),(150,-212),(185,-230),(215,-241),(250,-241),(278,-230)],468614174:[(170,-8),(205,15),(245,38),(275,56),(280,72),(272,102),(256,140),(245,175),(215,205),(180,232),(165,245)]}
def insides(P,poly):
    """점 여러 개가 다각형 안에 있는지 한꺼번에"""
    o=np.zeros(len(P),bool); x,y=P[:,0],P[:,1]
    for (ax,ay),(bx,by) in zip(poly,poly[1:]+poly[:1]):
        if ay!=by: o^=((ay>y)!=(by>y))&(x<(bx-ax)*(y-ay)/(by-ay)+ax)
    return o
def gov(q,H,sh,small):
    """옥상정원이 이어지는 긴 곡선 건물: 베이지 가로 띠, 물러난 띠창과 세로 핀, 최상층의 뚫린 트러스 층"""
    P,holes=gov_polys(); r=R_(12); gap=lambda w:abs(Lc(w)[0]+18)<11.5                       # 도움2로가 지나는 아래쪽은 비운다
    ax=lambda p:(p[0]-Lc((0,0))[0])
    for ref,p in P:
        c=np.mean(p,0); D_=math.hypot(*(c-np.array([60,-60]))); near=D_<330 or ref in PATHS; hz=GH if ref in PATHS or ref==468613750 else GH-2-(ref%5); k=Q(); A_=abs(sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))/2); br=A_<900 and len(p)<9; under=ref==496302059
        loops=[(p,1)]+([(h[::-1],1) for h in holes] if under else [])
        for l,_ in loops:                                                                    # 층 띠와 난간: 모서리를 연귀로 이은 고리
            po,pi,pr=offset(l,.35),offset(l,-.5),offset(l,.27); nl=len(l)
            for f in range(FL+1):
                z=hz-GF*(FL-f); top=f==FL; z0,z1=(z-.62,z+.80) if not top else (hz-1.5,hz+1.15); low=under and z<9.
                if z1<(hz-9.6 if br else 0)+.5: continue
                for i in range(nl):
                    j=(i+1)%nl; L=math.dist(po[i],po[j]); m=max(1,round(L/2.)) if low else 1
                    for g in range(m):
                        w=lambda P,u:(P[i][0]+(P[j][0]-P[i][0])*u,P[i][1]+(P[j][1]-P[i][1])*u); u,v=g/m,(g+1)/m
                        if low and gap(w(po,(u+v)/2)): continue
                        k.q([(*w(po,u),z0),(*w(po,v),z0),(*w(po,v),z1),(*w(po,u),z1)],'an_gov'); k.q([(*w(po,u),z1),(*w(po,v),z1),(*w(pi,v),z1),(*w(pi,u),z1)],'an_gov'); k.q([(*w(pi,u),z0),(*w(pi,v),z0),(*w(po,v),z0),(*w(po,u),z0)],'an_gov')
                        if top: k.q([(*w(pi,v),hz),(*w(pi,u),hz),(*w(pi,u),z1),(*w(pi,v),z1)],'an_gov')
        for l,_ in loops:
            for a,b in zip(l,l[1:]+l[:1]):
                a,b=np.array(a),np.array(b); L=np.linalg.norm(b-a)
                if L<.3: continue
                t=(b-a)/L; n=np.array([t[1],-t[0]]); st=1.55 if near else 4.; m=max(1,round(L/st)); V=lambda s,d,z:(*(a+t*s+n*d),z); ex=.18
                sg=[(L*i/m,L*(i+1)/m) for i in range(m)]; lo0=hz-9.6 if br else 0
                for f in range(FL+1):
                    z=hz-GF*(FL-f); top=f==FL; z0,z1=(z-.62,z+.80) if not top else (hz-1.5,hz+1.15)
                    if top or z+GF-.6<lo0+.5: continue
                    z2=z+GF-.62 if f<FL-1 else hz-1.5; topf=f==FL-1
                    for i,(s0,s1) in enumerate(sg):
                        w=a+t*(s0+s1)/2
                        if under and z<4.7 and gap(w): continue
                        if not topf or br: k.q([V(s0,-.28,z1),V(s1,-.28,z1),V(s1,-.28,z2),V(s0,-.28,z2)],'an_ggl')
                        if near:
                            if topf:                                                         # 최상층: 비스듬한 부재가 보이는 뚫린 층
                                if i%3==0: k.box(-.13,.13,-.13,.13,z1,z2,'an_gov',mx=Matrix.Translation(V(s0,.05,0))@Matrix.Rotation(math.atan2(t[1],t[0]),4,'Z'))
                                if i%6==0 and i+3<m: e0,e1=V(s0,.02,z1),V(sg[i+3][0],.02,z2); [k.q([(x[0],x[1],x[2]-.13),(y[0],y[1],y[2]-.13),(y[0],y[1],y[2]+.13),(x[0],x[1],x[2]+.13)],'an_gov') for x,y in(((e0),(e1)),)]
                            else:
                                k.box(-.055,.055,-.26,.20,z1,z2,'an_gov',mx=Matrix.Translation(V(s0,.05,0))@Matrix.Rotation(math.atan2(t[1],t[0]),4,'Z'))
                                k.q([V(s0,-.20,z1+1.0),V(s1,-.20,z1+1.0),V(s1,-.20,z1+1.08),V(s0,-.20,z1+1.08)],'an_mull')
                    g=max(1,round(L/6.4))                                                    # 유리 뒤 방(켜짐이 제각각)
                    for i in range(g):
                        s0,s1=L*i/g,L*(i+1)/g; w=a+t*(s0+s1)/2
                        if under and z<4.7 and gap(w): continue
                        e=r.uniform(.5,1.15) if r.random()<.58 else .03; w_=r.random(); T=(1.,.82+.1*w_,.62+.32*w_); d=-3.2 if not topf else -4.5
                        k.q([V(s0,d,z+.05),V(s1,d,z+.05),V(s1,d,z+GF-.7),V(s0,d,z+GF-.7)],'an_room',(.35*e,.35*e,.95*e,.95*e),tuple(x*.78 for x in T)); k.q([V(s0,d,z+GF-.75),V(s1,d,z+GF-.75),V(s1,-.4,z+GF-.75),V(s0,-.4,z+GF-.75)],'an_room',.6*e,T)
                        if near and not topf: k.q([V(s0+.5,-1.9,z+GF-.78),V(s1-.5,-1.9,z+GF-.78),V(s1-.5,-1.7,z+GF-.78),V(s0+.5,-1.7,z+GF-.78)][::-1],'an_lamp',7.*e,T)
        k.build(f'GOV_{ref}','city')
        # 옥상정원: 흙을 돋운 잔디, 굽은 산책로, 관목, 작은 나무, 등받이 벤치, 파고라
        g=K(); inn=offset(p,-.9); hl=[offset(h,.9) for h in holes] if under else []; pw=[]
        if ref in PATHS: C_=TW.smooth([PATHS[ref][0]]+PATHS[ref]+[PATHS[ref][-1]],7)[1:-1]; pw=[TW.strip(C_,1.9)]; dk=[TW.strip([C_[i],C_[i+1],C_[i+2]],4.4) for i in range(9,len(C_)-4,17)]; pw+=dk
        LO=[inn]+hl+pw; V,F,O=cdt(LO); nh=len(hl)
        for t,o in zip(F,O):
            if 0 not in o or any(0<i<=nh for i in o): continue
            i=max(o); a,b,c_=[V[j] for j in t]; t=t if (b[0]-a[0])*(c_[1]-a[1])-(b[1]-a[1])*(c_[0]-a[0])>0 else t[::-1]; g.add([(*V[j],hz+(.62 if i else .55)) for j in t],[(0,1,2)],'an_lawn' if i==0 else 'an_plaza' if i==nh+1 else 'an_deck')
        g.add([(*q_,hz-.02) for q_ in p],[tuple(range(len(p)))],'an_gov'); me=g.mesh(f'gr{ref}'); put(me,Matrix(),7,'roof',.5,b='V')
        if ref in PATHS:
            e=K(); W0,W1_=np.array(TW.strip(C_,1.98)[:len(C_)]),np.array(TW.strip(C_,1.98)[len(C_):][::-1])
            for s in(W0,W1_): [e.q((*a,hz+.50),(*b,hz+.50),(*b,hz+.70),(*a,hz+.70),'an_sus') or e.q((*b,hz+.50),(*a,hz+.50),(*a,hz+.70),(*b,hz+.70),'an_sus') for a,b in zip(s,s[1:])]
            for i in range(3,len(C_)-3,4): a=np.array(C_[i]); t=np.array(C_[i+1])-a; t/=np.linalg.norm(t); n=np.array([-t[1],t[0]]); b=a+n*2.3; e.cyl((*b,hz+.5),.05,.75,M['an_gun'],8); e.cyl((*b,hz+1.2),.055,.10,M['an_bulb'],8)
            for i in range(9,len(C_)-4,17):                                                  # 파고라와 벤치
                a=np.array(C_[i+1]); t=np.array(C_[i+2])-a; an=math.atan2(t[1],t[0]); f=e.fr; e.fr=Matrix.Translation((*a,hz+.62))@Matrix.Rotation(an,4,'Z'); [e.b(x-.07,x+.07,y-.07,y+.07,0,2.7,M['an_gun']) for x in(-3.2,0,3.2) for y in(-3.4,-1.9)]; [e.b(x-.03,x+.03,-3.7,-1.5,2.7,2.86,M['an_deck']) for x in np.arange(-3.6,3.7,.42)]; [e.b(-2.9+3.2*j,-.4+3.2*j,-3.1,-2.6,.38,.45,M['an_deck']) for j in(0,1)]; e.fr=f
                l=bpy.data.lights.new('pg','AREA'); l.size=3.; l.energy=420; l.color=(1,.74,.46); lo_=bpy.data.objects.new('pg',l); bpy.context.scene.collection.objects.link(lo_); lo_.location=(*a,hz+3.2); lo_['lg']='city'; lo_.visible_camera=False
            for i in range(3,len(C_)-3,4):                                                   # 산책로 볼라드 등 아래 빛
                if math.dist(C_[i],(88,-140))<120: a=np.array(C_[i]); t=np.array(C_[i+1])-a; t/=np.linalg.norm(t); l=bpy.data.lights.new('pb','POINT'); l.energy=75; l.shadow_soft_size=.12; l.color=(1,.72,.42); lo_=bpy.data.objects.new('pb',l); bpy.context.scene.collection.objects.link(lo_); lo_.location=(*(a+np.array([-t[1],t[0]])*2.1),hz+1.35); lo_['lg']='city'
            [e.q((*a,hz+.72),(*b,hz+.72),(*b,hz+.76),(*a,hz+.76),'an_edge') for a,b in zip(W0,W0[1:])]
            put(e.mesh(f'ge{ref}',0,True),Matrix(),7,'roof',.6,b='V')
            E_=np.array(p); E2=np.roll(E_,-1,0); CC=np.array(C_)
            def dist(w): u=np.clip(((w-E_)*(E2-E_)).sum(1)/np.maximum(((E2-E_)**2).sum(1),1e-9),0,1); return float(np.linalg.norm(E_+(E2-E_)*u[:,None]-w,axis=1).min())
            lo,hi=E_.min(0),E_.max(0)
            G=np.random.RandomState(ref%1000).uniform(lo,hi,(260000,2)); G=G[np.hypot(*(G-(88,-140)).T)<150]; G=G[insides(G,p)]      # 억새·풀포기·핑크뮬리
            for h in [*holes,*pw]: G=G[~insides(G,h)]
            for w in G: n=noise.noise(Vector((w[0]/9,w[1]/9,6.1))); m=noise.noise(Vector((w[0]/13,w[1]/13,9.4)))>.10; (PINK if m else TUFT).append((*w,hz+.52,r.uniform(1.,1.9) if n>.06 and r.random()<.45 else r.uniform(.30,.85)))
            for _ in range(16000):
                w=np.array([r.uniform(lo[0],hi[0]),r.uniform(lo[1],hi[1])]); n=noise.noise(Vector((w[0]/7,w[1]/7,1.7)))
                if not inside(w,p) or any(inside(w,h) for h in holes): continue
                d=dist(w); c1=float(np.linalg.norm(CC-w,axis=1).min())
                if d<1.5 or c1<2.7 or any(inside(w,x) for x in dk): continue
                if d<2.7 and r.random()<.8 or n>.10: H.append((*w,hz+.5,r.uniform(.45,1.15)))
                elif d>4 and r.random()<.035: small.append((*w,hz+.45,r.uniform(.42,.62)))
        elif A_>900 and D_<900:
            roofkit(p,hz+.55,9 if D_<330 else 4,ref%97,'V')
    # 도움2로 위: 건물 아랫면과 빗버팀 다리
    k=K(B0); p=[Lc(w) for w in dict(P)[496302059]]; from real import clip
    c=clip(clip(p,0,-29.6,1),0,-6.4,-1); ys=[v[1] for v in c]; y0,y1=min(ys),max(ys); z=hz_=GH-GF*4-.62
    k.add([(*v,z) for v in ccw(c)],[tuple(range(len(c)-1,-1,-1))],'an_gov')
    for x in(-29.4,-6.6):
        for y in np.linspace(y0+2,y1-2,4): k.b(x-.5,x+.5,y-.5,y+.5,0,z,M['an_gov']); k.rod((x+(1 if x<-18 else -1)*0,y,z-4.4),(x+(6 if x<-18 else -6),y,z),.28,M['an_gov'],8)
    put(k.mesh('gunder'),Matrix(),2,'soffit',.5,b='V'); [q.box(x-.1,x+.1,y-.8,y+.8,z-.08,z-.04,'an_lamp',10.,(1,.86,.66),B0) for x in(-24,-12) for y in np.linspace(y0+3,y1-3,4)]
# ================================================================== 이웃 건물
def block(q,p,z0,H,fh,mod,pw=.5,band=.8,d=.35,wall='an_hotel',gl='an_glass',seed=0,on=.5,roofm='cityroof',base=0):
    """격자 외벽: 기둥과 층 띠가 유리보다 튀어나온 실제 두께, 유리 뒤 방"""
    r=R_(seed); p=ccw(p); n=int(round((H-z0)/fh)); fh=(H-z0)/n
    for a,b in zip(p,p[1:]+p[:1]):
        a,b=np.array(a),np.array(b); L=np.linalg.norm(b-a)
        if L<.4: continue
        t=(b-a)/L; no=np.array([t[1],-t[0]]); V=lambda s,e,z:(*(a+t*s+no*e),z); m=max(1,round(L/mod))
        for f in range(n+1):
            z=z0+f*fh; u,v=(z-band/2,z+band/2) if 0<f<n else (z0,z0+band/2) if f==0 else (H-band/2,H+1.1)
            q.q([V(-d*.6,d,u),V(L+d*.6,d,u),V(L+d*.6,d,v),V(-d*.6,d,v)],wall); q.q([V(-d*.6,d,v),V(L+d*.6,d,v),V(L,-.3,v),V(0,-.3,v)],wall); q.q([V(0,-.1,u),V(L,-.1,u),V(L+d*.6,d,u),V(-d*.6,d,u)],wall)
        for j in range(m+1):
            s=L*j/m; w=pw*(1.6 if j in(0,m) else 1)/2; s=min(max(s,w-d*.6),L-w+d*.6)
            q.q([V(s-w,d-.04,z0),V(s+w,d-.04,z0),V(s+w,d-.04,H),V(s-w,d-.04,H)],wall); q.q([V(s-w,-.05,z0),V(s-w,d-.04,z0),V(s-w,d-.04,H),V(s-w,-.05,H)],wall); q.q([V(s+w,d-.04,z0),V(s+w,-.05,z0),V(s+w,-.05,H),V(s+w,d-.04,H)],wall)
        for f in range(n):
            z=z0+f*fh
            for j in range(m):
                s0,s1=L*j/m,L*(j+1)/m; q.q([V(s0,0,z),V(s1,0,z),V(s1,0,z+fh),V(s0,0,z+fh)],gl)
                if mod>2.6: c=(s0+s1)/2; q.q([V(c-.04,.03,z),V(c+.04,.03,z),V(c+.04,.03,z+fh),V(c-.04,.03,z+fh)],'an_mull')
                e=r.uniform(.4,1.1) if r.random()<on else .02; w=r.random(); T=(1.,.80+.1*w,.56+.34*w); q.q([V(s0,-2.2,z),V(s1,-2.2,z),V(s1,-2.2,z+fh-.4),V(s0,-2.2,z+fh-.4)],'an_room',(.3*e,.3*e,.9*e,.9*e),tuple(x*.8 for x in T)); q.q([V(s0,-2.2,z+fh-.42),V(s1,-2.2,z+fh-.42),V(s1,0,z+fh-.42),V(s0,0,z+fh-.42)],'an_room',.6*e,T)
def cap(p,z,m='an_membr',name='cap'):
    k=K(); k.add([(*v,z) for v in ccw(p)],[tuple(range(len(ccw(p))))],m); put(k.mesh(name),Matrix(),8,'roof',.5,b='N')
def roofkit(p,z,n,seed,tag='N'):
    """옥상 설비"""
    import ccb.assets.kit_roof as KR
    r=R_(seed); p=ccw(p); inn=offset(p,-4.); lo,hi=np.min(p,0),np.max(p,0); a=math.atan2(p[1][1]-p[0][1],p[1][0]-p[0][0]); c=bpy.data.collections.get('T_'+tag); got=[]
    for _ in range(n*40):
        w=(r.uniform(lo[0],hi[0]),r.uniform(lo[1],hi[1]))
        if len(got)>=n: break
        if not inside(w,inn) or any(math.dist(w,g)<7 for g in got): continue
        got.append(w); k=r.choice(['rtu','rtu','chiller_bank','condenser','vent_mushroom','elec_box'])
        for o in KR.put(k,c,np.array(Matrix.Translation((*w,z))@Matrix.Rotation(a,4,'Z')),r.randrange(3)): o['b']=tag; o['f']=8; o['k']='roof'; o['u']=.5
def hotel(q,p):
    """두 층씩 묶인 틀 안에 폭이 다른 세로 창이 어긋나게 선 밝은 회색 외벽"""
    r=R_(15); z0,H=9.,33.; nt=4; th=(H-z0)/nt
    for a,b in zip(p,p[1:]+p[:1]):
        a,b=np.array(a),np.array(b); L=np.linalg.norm(b-a)
        if L<.4: continue
        t=(b-a)/L; no=np.array([t[1],-t[0]]); V=lambda s,e,z:(*(a+t*s+no*e),z); box=lambda s0,s1,e0,e1,u,v,m:q.box(s0,s1,e0,e1,u,v,m,mx=Matrix(((t[0],-no[0],0,a[0]),(t[1],-no[1],0,a[1]),(0,0,1,0),(0,0,0,1))))
        for g in range(nt+1): z=z0+g*th; box(-.3,L+.3,-.42,.3,z-.34 if g else z,z+.34 if g<nt else H+1.1,'an_hotel')
        for g in range(nt):
            u,v=z0+g*th+.34,z0+(g+1)*th-.34; fl=z0+(g+.5)*th; s=.0; k=0; box(-.3,.35,-.40,.3,u,v,'an_hotel')
            while s<L-.02:
                w=r.choice([.62,.80,1.02,1.02,1.4,1.7]) if k%2==0 else r.choice([.35,.48,.62,.95]); s1=min(s+w,L)
                if L-s1<.35: s1=L
                if k%2==0:
                    q.q([V(s,-.05,u),V(s1,-.05,u),V(s1,-.05,v),V(s,-.05,v)],'an_glass'); box(s,s1,-.06,.12,fl-.32,fl+.32,'an_mbr' if r.random()<.6 else 'an_gun'); box(s,s+.05,-.10,.06,u,v,'an_frame'); box(s1-.05,s1,-.10,.06,u,v,'an_frame')
                    if w>1.2: box((s+s1)/2-.03,(s+s1)/2+.03,-.09,.05,u,v,'an_frame')
                    for x0,x1 in((u,fl-.32),(fl+.32,v)):
                        e=r.uniform(.4,1.1) if r.random()<.52 else .03; T=(1.,.80+.1*r.random(),.56+.2*r.random()); q.q([V(s,-1.4,x0),V(s1,-1.4,x0),V(s1,-1.4,x1),V(s,-1.4,x1)],'an_room',(.3*e,.3*e,.9*e,.9*e),tuple(x*.8 for x in T))
                        if r.random()<.55: h=r.choice([.3,.5,1.])*(x1-x0); q.q([V(s+.05,-.2,x1-h),V(s1-.05,-.2,x1-h),V(s1-.05,-.2,x1),V(s+.05,-.2,x1)],'an_room',.22*e,(.86,.83,.78))      # 커튼
                else: box(s,s1,-.34 if w<.9 else -.22,.25,u,v,'an_hotel')
                s=s1; k+=1
def mbridge(q):
    """엠브릿지: 렌즈꼴 틈이 촘촘한 흰 물결판 상자 둘이 다리처럼 이어지고, 크게 뚫린 자리에 금색 덩어리가 선다. 평면은 지도 윤곽, 높이와 개구부는 사진을 보고 맞췄다"""
    r=R_(6); w=lambda P:[W(*p) for p in P]; Z0,Z1,ZO=15.,46.,36.5; PI=1.42
    A_=[(34.3,183.5),(90,175.3),(90,211.8),(30.8,211.6)]; B_=[(182,161.7),(188.2,160.8),(210.4,158.5),(212.2,212.),(182,211.9)]; FS=[(90,175.3),(182,161.7),(182,174.),(90,187.5)]; BS=[(90,207.7),(182,200.5),(182,211.9),(90,211.8)]; MS=[(128.6,180.),(148.,177.),(148.,202.),(131.,205.)]
    def lens(a,b,z0,z1,sd,rows=True):
        """a→b 벽(밖이 오른쪽): 줄마다 반 칸씩 엇갈린 렌즈꼴 틈과 그 위로 배가 나온 판"""
        a,b=np.array(W(*a)),np.array(W(*b)); L=np.linalg.norm(b-a); t=(b-a)/L; no=np.array([t[1],-t[0]]); V=lambda s,e,z:(*(a+t*s+no*e),z); n=max(2,round(L/.8)); nr=round((z1-z0)/PI); h=(z1-z0)/nr; S_=np.linspace(0,L,n+1); rr=np.random.RandomState(sd)
        for k in range(nr):
            z=z0+k*h; op=np.full(n+1,.05); c=(k%2)*3.7+rr.uniform(-1.2,1.2)-7.4
            while c<L+4:
                if rr.rand()<.80: hl=rr.uniform(2.3,3.9); op=np.maximum(op,rr.uniform(.42,.92)*np.clip(1-((S_-c)/hl)**2,0,None))
                c+=rr.uniform(6.6,8.2)
            bu=.16+.52*op/.92
            for i in range(n):
                s0,s1,a0,a1,b0,b1=S_[i],S_[i+1],op[i],op[i+1],bu[i],bu[i+1]; m=z+h*.80
                q.q([V(s0,b0*.35,z+a0),V(s1,b1*.35,z+a1),V(s1,b1,m),V(s0,b0,m)],'an_mbr'); q.q([V(s0,b0,m),V(s1,b1,m),V(s1,.02,z+h),V(s0,.02,z+h)],'an_mbr'); q.q([V(s0,-1.05,z+a0),V(s1,-1.05,z+a1),V(s1,b1*.35,z+a1),V(s0,b0*.35,z+a0)],'an_mbr')
        q.q([V(0,-1.0,z0),V(L,-1.0,z0),V(L,-1.0,z1),V(0,-1.0,z1)],'an_teal'); g=max(1,round(L/6.5))
        for i in range(g):
            for f in np.arange(z0,z1-1,3.9): e=r.uniform(.4,1.2) if r.random()<.62 else .02; q.q([V(L*i/g,-2.6,f),V(L*(i+1)/g,-2.6,f),V(L*(i+1)/g,-2.6,min(f+3.6,z1-.3)),V(L*i/g,-2.6,min(f+3.6,z1-.3))],'an_room',e*.9,(1.,.84,.62))
        q.q([V(-.1,.30,z1-.1),V(L+.1,.30,z1-.1),V(L+.1,.30,z1+1.),V(-.1,.30,z1+1.)],'an_mbr'); q.q([V(-.1,.30,z1+1.),V(L+.1,.30,z1+1.),V(L+.1,-.3,z1+1.),V(-.1,-.3,z1+1.)],'an_mbr'); q.q([V(L+.1,-.3,z1-.1),V(-.1,-.3,z1-.1),V(-.1,-.3,z1+1.),V(L+.1,-.3,z1+1.)],'an_mbr')
    for a,b,z0 in((A_[0],A_[1],Z0),(A_[1],A_[2],Z0),(A_[2],A_[3],Z0),(A_[3],A_[0],Z0),(B_[0],B_[1],Z0),(B_[1],B_[2],Z0),(B_[2],B_[3],Z0),(B_[3],B_[4],Z0),(B_[4],B_[0],Z0),(FS[0],FS[1],ZO),(FS[2],FS[3],ZO),(BS[0],BS[1],ZO),(BS[2],BS[3],ZO)): lens(a,b,z0,Z1,int(abs(a[0]*7+a[1]*3+b[0])))
    k=K()
    for P,z in((A_,Z0),(B_,Z0),(FS,ZO),(BS,ZO),(MS,ZO)): p=w(P); k.add([(*v,Z1+.02) for v in p],[tuple(range(len(p)))],'an_membr'); k.add([(*v,z-.02) for v in p],[tuple(range(len(p)-1,-1,-1))],'an_gun')
    put(k.mesh('mb'),Matrix(),8,'slab',.5,b='N'); [roofkit(w(P),Z1+.04,n,7+n) for P,n in((A_,9),(B_,6))]
    # 금색 덩어리: 가운데 큰 것과 양끝의 비스듬한 것. 면마다 살짝 접혀 있다
    k=K()
    def gold(P,z0,zt,lean=0.):
        n=len(P); c=np.mean(P,0); lo=w(P); hi=w([tuple(c+(np.array(p)-c)*(1-lean)) for p in P]); zt=[zt]*n if np.isscalar(zt) else zt
        for i in range(n): j=(i+1)%n; k.q((*lo[i],z0),(*lo[j],z0),(*hi[j],zt[j]),(*hi[i],zt[i]),'an_goldp')
        k.add([(*v,z) for v,z in zip(hi,zt)],[tuple(range(n))],'an_goldp')
    gold([(128.6,166.5),(139.,158.6),(148.2,161.4),(150.,180.),(149.,201.),(129.,204.)],11.,ZO,.05); gold([(187.8,155.1),(202.,146.7),(213.2,146.4),(216.6,151.5),(213.,164.),(188.2,166.)],0.,[13.,22.,24.5,21.,15.,14.],.10); gold([(13.2,183.2),(34.3,180.5),(48.,181.),(44.,205.),(30.6,207.7),(14.,199.)],0.,[15.,23.,17.,15.,14.,13.],.12)
    put(k.mesh('mbgold'),Matrix(),3,'panel',.5,b='N')
    block(q,w([(148.6,188.),(182.5,184.),(182.5,190.),(148.6,194.)]),25.5,30.6,2.55,2.4,.12,.35,.1,'an_gun','an_teal',5,.7); cap(w([(148.6,188.),(182.5,184.),(182.5,190.),(148.6,194.)]),30.7,'an_gun')      # 공중 연결통로
    for x,y,tx,ty,e in((131.,150.,137.,166.,30000),(146.,150.,144.,166.,26000),(112.,172.,129.,186.,16000),(196.,136.,201.,150.,9000),(12.,172.,26.,186.,9000)):      # 금색 면을 아래에서 비추는 등(창작)
        l=bpy.data.lights.new('mbg','SPOT'); l.energy=e; l.spot_size=.78; l.spot_blend=1.; l.shadow_soft_size=.4; l.color=(1,.76,.46); o=bpy.data.objects.new('mbg',l); bpy.context.scene.collection.objects.link(o); p0,p1=Vector((*W(x,y),6. if e<10000 else 14.6)),Vector((*W(tx,ty),13. if e<10000 else 25.)); o.matrix_world=Matrix.Translation(p0)@(p1-p0).to_track_quat('-Z','Y').to_matrix().to_4x4(); o['lg']='city'
    P=[(38.,190.),(120.,179.),(186.,169.),(207.,167.),(208.,209.),(36.,209.)]; block(q,offset(w(P),-.5),0,13.6,4.5,5.6,.28,.7,.25,'an_wmet','an_shop',7,.95); cap(w(P),13.65,'an_membr'); block(q,w([(36.,188.),(62.,184.6),(62.,206.),(36.,207.)]),13.6,15.1,1.5,4.,.2,.2,.1,'an_gun','an_teal',8,.5)
def neighbours(q):
    B={e['id']:ccw(geo(e)) for e in J('buildings') if len(e.get('geometry',[]))>3}
    # 호텔(도움1로 7): 8층, 밝은 회색 격자, 세로로 긴 창, 저층 원기둥
    p=B[923733521]; hotel(q,p); block(q,offset(p,-2.4),0,8.6,4.3,4.2,.3,.5,.12,'an_gun','an_shop',6,.95); cap(p,33.02,'an_plaza'); cap(offset(p,-2.2),33.06,'an_lawn'); k=K(); k.add([(*v,8.98) for v in p],[tuple(range(len(p)-1,-1,-1))],'an_hotel')
    for a,b in zip(p,p[1:]+p[:1]):
        L=math.dist(a,b)
        if L>8: [k.cyl((*(np.array(offset(p,-.9)[p.index(a)])*(1-t)+np.array(offset(p,-.9)[p.index(b)])*t),0),.55,9.,M['an_hotel'],22) for t in np.linspace(0,1,max(2,round(L/8.4))+1)[:-1]]
    put(k.mesh('hcol',0,True),Matrix(),0,'col',.5,b='N'); roofkit(p,33.08,16,3)
    # 도움1로 위 보행교: 흰 강판 옆면, 유리 난간, 흰 원기둥 쌍
    k=K(B0); y=89.; k.b(-29,-.6,y-2.75,y+2.75,8.2,9.0,M['an_wmet']); [k.b(-29,-.6,y+s*2.75-.06,y+s*2.75+.06,7.9,9.45,M['an_wmet']) for s in(-1,1)]; [k.q(*[(x,y+s*2.7,z) for x,z in((-29,9.45),(-.6,9.45),(-.6,10.4),(-29,10.4))][::1 if s<0 else -1],'an_rail') for s in(-1,1)]; [k.rod((-29,y+s*2.7,10.42),(-.6,y+s*2.7,10.42),.03,M['an_sus'],8) for s in(-1,1)]; [k.cyl((x,y+s*1.7,0),.6,8.2,M['an_wmet'],24) for x in(-6.2,-24.4) for s in(-1,1)]
    put(k.mesh('footbridge',0,True),Matrix(),2,'slab',.5,b='N'); [q.box(x-1.2,x+1.2,y-2.62,y-2.58,9.1,9.13,'an_lamp',9.,(1,.85,.62),B0) for x in np.arange(-27,-1,3.6)]
    # BRT환승센터: 흰 마름모 외피
    p=ccw([(-18,85),(33,62),(65,145),(22,162)]); p=[v for i,v in enumerate(p) for v in[tuple(np.array(p[i])+(np.array(p[i-1])-p[i])/np.linalg.norm(np.array(p[i-1])-p[i])*7),tuple(np.array(p[i])+(np.array(p[(i+1)%4])-p[i])/np.linalg.norm(np.array(p[(i+1)%4])-p[i])*7)]]
    r=R_(5); q_=offset(p,-1.6)
    for a,b in zip(p,p[1:]+p[:1]):
        a,b=np.array(a),np.array(b); L=np.linalg.norm(b-a); t=(b-a)/L; no=np.array([t[1],-t[0]]); m=max(1,round(L/3.5)); w=L/m; h=2.3; V=lambda s,e,z:(*(a+t*s+no*(e+(z-4.8)*.09)),z)
        for i in range(-1,2*m+1):
            for j in range(5):
                if (i+j)%2: continue
                c,z=(i+1)*w/2,4.8+j*h/1.;
                if c<-.01 or c>L+.01: continue
                l,g=max(c-w/2+.05,0),min(c+w/2-.05,L); zt,zb=min(z+h-.07,14.2),max(z-h+.07,4.8); o=r.random(); mt='an_white' if o<.66 else 'an_ochre' if o<.75 else None
                if mt: e=.22; q.q([V(l,0,z),V(c,0,zb),V(c,e,z),V(c,e,z)],mt); q.q([V(c,0,zb),V(g,0,z),V(c,e,z),V(c,e,z)],mt); q.q([V(g,0,z),V(c,0,zt),V(c,e,z),V(c,e,z)],mt); q.q([V(c,0,zt),V(l,0,z),V(c,e,z),V(c,e,z)],mt)
                else:
                    for (x0,y0),(x1,y1) in(((l,z),(c,zb)),((c,zb),(g,z)),((g,z),(c,zt)),((c,zt),(l,z))): q.q([V(x0,.05,y0),V(x1,.05,y1),V(x1+(c-x1)*.12,.02,y1+(z-y1)*.12),V(x0+(c-x0)*.12,.02,y0+(z-y0)*.12)],'an_white')
        for z in(4.6,14.3): q.q([V(-.3,.35,z-.3),V(L+.3,.35,z-.3),V(L+.3,.35,z+.35),V(-.3,.35,z+.35)],'an_white')
    block(q,q_,0,14.,3.5,8.4,.6,.5,.1,'conc','an_shop',8,.9); cap(offset(p,.9),14.45,'an_roofm'); roofkit(p,14.45,7,9); lp=[Lc(v) for v in offset(p,.8)]; k=K(B0); e=.0
    for y in np.arange(min(v[1] for v in lp)+.6,max(v[1] for v in lp),1.5):                # 지붕 강판의 이음 솔기
        xs=sorted(a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]) for a,b in zip(lp,lp[1:]+lp[:1]) if (a[1]>y)!=(b[1]>y))
        if len(xs)>1 and xs[-1]-xs[0]>1: k.b(xs[0],xs[-1],y-.035,y+.035,14.44,14.56,M['an_roofm'])
    put(k.mesh('hubrib'),Matrix(),8,'roof',.5,b='N')
    mbridge(q)
    done={923733521,1106597962,1501283776}
    for i,H,w,g in((1184778379,56,'an_hotel','an_glass'),(923733516,56,'an_ivory','an_teal'),(470311756,18,'an_white','an_teal'),(1449546477,24,'an_hotel','an_teal'),(1449546476,22,'an_taupe','an_glass')): p=B[i]; block(q,p,0,H,4.,3.2,.7,.9,.3,w,g,i%97,.55); cap(p,H+.02); roofkit(p,H+.02,5,i%31); done.add(i)
    for i,(x0,x1,y0,y1,n) in enumerate(LOWS): p=[W(*q) for q in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]; H=n*4.1+.4; block(q,p,0,H,4.1,[3.4,2.6,4.2][i%3],[.5,1.1,.3][i%3],[.9,1.5,.6][i%3],.25,['an_brick','an_taupe','an_gun','an_hotel','an_ivory','an_brick','an_hotel','an_taupe'][i],'an_glass' if i%2 else 'an_teal',40+i,.7); cap(p,H+.03); roofkit(offset(p,3.),H+.03,3,60+i)      # 주차장 둘레 상가(창작)
    # 방축천 위 흰 아치교
    k=K(B0); a,b=Vector((113.2,141,0)),Vector((107.6,101.6,0));
    for s in(-1,1):
        o=Vector((s*5.5,0,0)); pt=[a.lerp(b,i/24)+o*(1-.25*math.sin(math.pi*i/24))+Vector((0,0,1+13*math.sin(math.pi*i/24))) for i in range(25)]; [k.rod(u,v,.32,M['an_wmet'],10) for u,v in zip(pt,pt[1:])]; [k.rod(pt[i],a.lerp(b,i/24)+o,.03,M['an_steel'],5) for i in range(2,23,2)]
    put(k.mesh('arch',0,True),Matrix(),0,'land',.5,b='N'); return done
def aptmat():
    """아파트 외벽: 세대마다 발코니 창 세 칸, 층 선, 옆벽의 색 띠와 작은 창. 동마다 바탕색과 띠 색이 다르다"""
    m=mat('an_apt','#e4e2dd',.6); N,p=nt(m); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); at=lambda n:N.n('ShaderNodeAttribute',{'attribute_name':n}).outputs['Fac']; tn,ei,L,H=at('tint'),at('end'),at('el'),at('eh'); u,v=q.outputs[0],q.outputs[1]; F=lambda a:N.math('FRACT',a); lt=lambda a,b:N.math('LESS_THAN',a,b); gt=lambda a,b:N.math('GREATER_THAN',a,b); mu=lambda *a:a[0] if len(a)==1 else N.math('MULTIPLY',a[0],mu(*a[1:]))
    ua,ub=N.math('DIVIDE',u,3.55),N.math('DIVIDE',v,2.95); a,b=F(ua),F(ub); un=F(N.math('DIVIDE',u,10.65)); g=mu(gt(a,.05),lt(a,.95),gt(b,.17),lt(b,.90),gt(un,.03),lt(un,.97),lt(v,N.math('SUBTRACT',H,1.6)),N.math('SUBTRACT',1,ei)); mul=N.math('ADD',lt(N.math('ABSOLUTE',N.math('SUBTRACT',a,.5)),.012),lt(N.math('ABSOLUTE',N.math('SUBTRACT',b,.38)),.018))
    w=mu(g,N.math('SUBTRACT',1,N.math('MINIMUM',mul,1))); c0=N.math('ABSOLUTE',N.math('SUBTRACT',u,N.math('MULTIPLY',L,.5))); we=mu(ei,lt(N.math('ABSOLUTE',N.math('SUBTRACT',c0,2.6)),.62),gt(b,.32),lt(b,.80)); wi=N.math('MAXIMUM',w,we)
    id_=comb(N,N.math('FLOOR',ua),N.math('FLOOR',ub),N.math('MULTIPLY',tn,97.)); h=rnd3(N,id_); gl=N.ramp(h[0],[(0,'#25303a'),(.45,'#35434e'),(.76,'#4b5a65'),(.84,'#83898b'),(1,'#a3a29d')])
    f=F(N.math('MULTIPLY',tn,7.13)); acc=N.ramp(f,[(0,'#8c7258'),(.2,'#66788a'),(.4,'#97907c'),(.6,'#a77f5d'),(.8,'#55636f'),(1,'#7f8a76')]); acc.node.color_ramp.interpolation='CONSTANT'; wall=N.ramp(tn,[(0,'#bdb9b1'),(.25,'#aaa69e'),(.5,'#b8ac9b'),(.75,'#a3a7a9'),(1,'#c4c1ba')])
    st=N.math('MAXIMUM',mu(ei,lt(c0,N.math('ADD',1.1,N.math('MULTIPLY',tn,1.)))),N.math('MAXIMUM',mu(gt(v,N.math('SUBTRACT',H,4.6)),gt(f,.35)),lt(v,6.2))); wall=N.mix(st,wall,acc); wall=N.mix(N.math('MULTIPLY',lt(b,.07),.30),wall,hexc('#77746f')); wall=N.mix(N.math('MULTIPLY',mu(g,N.math('MINIMUM',mul,1)),.5),wall,hexc('#e8e8e6'))
    dk=N.math('SUBTRACT',1,N.math('MULTIPLY',clampr(N,b,.70,.90),.38)); N.t.links.new(N.mix(wi,wall,scale(N,gl,dk)),p.inputs['Base Color']); N.t.links.new(N.math('SUBTRACT',.7,N.math('MULTIPLY',wi,.56)),p.inputs['Roughness'])
    k=N.n('ShaderNodeValue'); k.name='NIGHT'; k.outputs[0].default_value=.42; N.t.links.new(N.ramp(h[1],[(0,'#ffc890'),(.35,'#ffe0bd'),(.7,'#fff3e2'),(1,'#e6eeff')]),p.inputs['Emission Color']); lit_=mu(wi,gt(h[2],.60)); N.t.links.new(mu(lit_,N.math('ADD',.22,N.math('MULTIPLY',N.math('POWER',h[0],1.6),1.25)),k.outputs[0]),p.inputs['Emission Strength'])
def city(done):
    """그 밖의 건물과 먼 아파트 숲. 아파트는 평평한 옥상에 작은 승강기 탑, 세대 사이 벽과 층 난간을 실제 두께로 세운다"""
    r=R_(5); aptmat(); mat('an_aptw','#bfbbb3',.75); b=[];uv=[];f=[];mi=[];AT={k:[] for k in('tint','end','el','eh')}; D2=[]; D2m=[]
    def face(vs,u,m,**k): q=len(b); b.extend(vs); f.append(tuple(range(q,q+len(vs)))); uv.extend(u); mi.append(m); [AT[n].append(k.get(n,0.)) for n in AT]
    def add(p,H,ty,det):
        p=ccw(p); k=len(p); tn=r.random(); ap=ty=='apartments'; c=np.mean(p,0); E=[math.dist(p[i],p[(i+1)%k]) for i in range(k)]; mx_=max(E)
        for i in range(k):
            x,y=p[i],p[(i+1)%k]; l=E[i]; U_=max(1,round(l/10.65))*10.65; en=1. if ap and l<min(15.5,mx_*.62) else 0.; face([(*x,0),(*y,0),(*y,H),(*x,H)],[(0,0),(l,0),(l,H),(0,H)] if en else [(0,0),(U_,0),(U_,H),(0,H)],3 if ap else 0,tint=tn,end=en,el=l,eh=H)
            if ap and not en:                                                              # 세대 사이 벽: 층 전체 높이의 얇은 판이 그늘을 만든다
                x,y=np.array(x),np.array(y); t=(y-x)/l; no=np.array([t[1],-t[0]]); m=max(1,round(l/10.65))
                for g in range(m+1): s0=min(max(l*g/m,.16),l-.16); u0,u1=x+t*(s0-.16),x+t*(s0+.16); D2.append([(*(u0+no*.55),0),(*(u1+no*.55),0),(*(u1+no*.55),H),(*(u0+no*.55),H)]); D2.append([(*u0,0),(*(u0+no*.55),0),(*(u0+no*.55),H),(*u0,H)]); D2.append([(*(u1+no*.55),0),(*u1,0),(*u1,H),(*(u1+no*.55),H)]); D2m.extend([0,0,0])
        face([(*x,H) for x in p],[(0,0)]*k,1,tint=tn); q=offset(p,.12)                      # 옥상과 난간
        for i in range(k): j=(i+1)%k; D2.append([(*q[i],H-.5),(*q[j],H-.5),(*q[j],H+1.1),(*q[i],H+1.1)]); D2.append([(*q[i],H+1.1),(*q[j],H+1.1),(*p[j],H+1.1),(*p[i],H+1.1)]); D2.append([(*p[j],H),(*p[i],H),(*p[i],H+1.1),(*p[j],H+1.1)]); D2m.extend([0,0,0])
        if ap or H>20:                                                                     # 승강기 탑과 설비
            i=int(np.argmax(E)); t=(np.array(p[(i+1)%k])-p[i])/E[i]; n_=np.array([t[1],-t[0]]); m=max(1,round(mx_/24)) if ap else 1
            for g in range(m):
                e=c+t*(mx_*((g+.5)/m-.5)*.86)
                if not inside(e,p): e=c
                for a,d,h,off in((2.9,2.2,4.4,0.),(1.2,1.0,1.8,5.2)):
                    if off and not inside(e+t*off,p): continue
                    w_=[e+t*(off+u*a)+n_*(v*d) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]; w_=w_ if (w_[1]-w_[0])[0]*(w_[2]-w_[1])[1]-(w_[1]-w_[0])[1]*(w_[2]-w_[1])[0]>0 else w_[::-1]; [face([(*w_[z],H),(*w_[(z+1)%4],H),(*w_[(z+1)%4],H+h),(*w_[z],H+h)],[(0,0)]*4,2,tint=tn) for z in range(4)]; face([(*v,H+h) for v in w_],[(0,0)]*4,2,tint=tn)
        if det and not ap:
            for g in range(1,int(H/3.8)+1):
                z=g*3.8; o=offset(p,.32)
                for i in range(k): j=(i+1)%k; D2.append([(*o[i],z-.13),(*o[j],z-.13),(*o[j],z+.13),(*o[i],z+.13)]); D2.append([(*o[i],z+.13),(*o[j],z+.13),(*p[j],z+.13),(*p[i],z+.13)]); D2m.extend([0,0])
        elif det:                                                                          # 발코니 난간 선
            for g in range(1,int(H/2.95)):
                z=g*2.95; o=offset(p,.42)
                for i in range(k):
                    if E[i]<min(15.5,mx_*.62): continue
                    j=(i+1)%k; D2.append([(*o[i],z-.10),(*o[j],z-.10),(*o[j],z+.12),(*o[i],z+.12)]); D2.append([(*o[i],z+.12),(*o[j],z+.12),(*p[j],z+.12),(*p[i],z+.12)]); D2m.extend([0,0])
    for e in J('buildings'):
        if e['id'] in done or len(e.get('geometry',[]))<4 or e['tags'].get('building') in('bridge','office'): continue
        p=ccw(geo(e)); c=np.mean(p,0); ar=abs(sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))/2)
        if ar<40 or inside(c,[W(*q) for q in((-60,-60),(110,-60),(110,120),(-60,120))]): continue
        ty=e['tags']['building']; lv=e['tags'].get('building:levels',''); H=float(lv)*(2.95 if ty=='apartments' else 3.8) if lv.isdigit() else {'apartments':r.choice([54,66,78,84]),'school':17,'kindergarten':8,'hotel':50}.get(ty,r.choice([22,34,46]) if ar>900 else 13)
        add(p,H,ty,math.hypot(*c)<760)
    n0=len(f)                                                                             # 900 m 밖: 아파트 단지 무리(창작 배치). 판상형과 탑상형을 섞는다
    for _ in range(70):
        a=r.uniform(0,6.283); d=r.uniform(1000,2700); c=np.array([math.cos(a),math.sin(a)])*d; g=r.uniform(0,3.14); H0=r.choice([20,23,25,28])
        if hill(*c)>14 or 20<math.degrees(a)%360<62: continue
        for _ in range(r.randrange(5,12)):
            w=c+np.array([r.gauss(0,82),r.gauss(0,82)]); h=g+r.choice([0,0,1.57]); H=2.95*(H0+r.choice([-3,-1,0,0,2]))
            if any(math.dist(w,u)<52 for u in FARP[-12:]) or hill(*w)>16: continue
            FARP.append(tuple(w)); cs,sn=math.cos(h),math.sin(h)
            if r.random()<.62: L_,Wd=r.choice([32.,42.6,53.2]),r.uniform(10.5,12.5); P=[(-L_/2,-Wd/2),(L_/2,-Wd/2),(L_/2,Wd/2),(-L_/2,Wd/2)]      # 판상형
            else: H+=2.95*3; P=[(-14,-6),(-5.5,-6),(-5.5,-13),(5.5,-13),(5.5,-6),(14,-6),(14,5.5),(4.5,5.5),(4.5,9),(-4.5,9),(-4.5,5.5),(-14,5.5)]      # 탑상형
            add([(w[0]+x*cs-y*sn,w[1]+x*sn+y*cs) for x,y in P],H,'apartments',False)
    me=bpy.data.meshes.new('City'); me.from_pydata(b,[],f)
    for m in('apt','cityroof','stone','an_apt'): me.materials.append(M[m])
    me.polygons.foreach_set('material_index',mi); me.uv_layers.new(name='UVMap').data.foreach_set('uv',[c for x in uv for c in x]); [me.attributes.new(k,'FLOAT','FACE').data.foreach_set('value',v) for k,v in AT.items()]; o=bpy.data.objects.new('City',me); bpy.context.scene.collection.objects.link(o); o['lg']='city'
    D.quads('CityBand',D2,[M['an_aptw']],D2m); print('도심',len(f),'먼 동',len(FARP),flush=True)
FARP=[]
def hill(x,y):
    """먼 산 능선 높이. 가까운 곳은 0"""
    d=math.hypot(x,y); a=math.atan2(y,x); v=Vector((x/1500,y/1500,2.2)); n=noise.noise(v)+.5*noise.noise(v*2.1)+.26*noise.noise(v*4.4)+.13*noise.noise(v*9.)+.07*noise.noise(v*19.); k=min(max((d-1250)/2300,0),1); k=k*k*(3-2*k); e=.75+.25*math.sin(a*2+.6)
    rg=max(0,n*.95+.30)*k*(210+min(d,9000)*.045)*e; return rg
MIDT=[]
def far():
    """먼 산: 나무가 빽빽한 숲지붕. 능선은 수관 크기로 울퉁불퉁하고 색은 나무 한 그루씩 다르다(재질 an_hill)"""
    na,nr=1500,120; rad=1100*(13000/1100)**np.linspace(0,1,nr); A=np.arange(na)*2*math.pi/na; rs=np.random.RandomState(4); J_=rs.rand(nr,na); V=[]
    for i,d in enumerate(rad):
        for j,a in enumerate(A): h=hill(d*math.cos(a),d*math.sin(a)); V.append((d*math.cos(a),d*math.sin(a),h-1.2+(J_[i,j]**2*(7.5+d*.0007))*min(h/9,1)))
    F=[(i*na+j,(i+1)*na+j,(i+1)*na+(j+1)%na,i*na+(j+1)%na) for i in range(nr-1) for j in range(na)]
    me=bpy.data.meshes.new('Hills'); me.from_pydata(V,[],F); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.materials.append(M['an_hill']); o=bpy.data.objects.new('Hills',me); bpy.context.scene.collection.objects.link(o)
    import full as FU
    r=R_(8); P=[]; blk=np.array(FARP)
    while len(P)<5200:                                                                    # 산자락과 단지 사이의 나무
        a=r.random()*6.283; d=1020+900*r.random()**1.3; x,y=d*math.cos(a),d*math.sin(a); h=hill(x,y)
        if h>26 or noise.noise(Vector((x/90,y/90,2.2)))<-.10 or np.hypot(*(blk-(x,y)).T).min()<30: continue
        P.append((x,y,h-1.2,r.uniform(.8,1.35)))
    pr=[X.treeproto(f'anf{i}',M[f'an_leaf{[0,1,4,2,0,3][i]}'],30,9,3.9,1.9,20+i) for i in range(6)]; pn=[X.treeproto(f'anm{i}',M[f'an_leaf{[0,1,4,2,1,3][i]}'],74,8.6,3.7,1.25,50+i) for i in range(6)]
    near=[p for p in MIDT if math.hypot(p[0]-20,p[1]+20)<760]; FU.merged('MidForest',near,pn,3); FU.merged('FarForest',P+[p for p in MIDT if math.hypot(p[0]-20,p[1]+20)>=760],pr,2); print('중간 숲',len(near),len(MIDT)-len(near)+len(P),flush=True)
# ================================================================== 조립
def puddle(c=(-19.,-26.)):
    """비 갠 뒤의 웅덩이: 교차로 한가운데 한두 곳에만 고인다"""
    N,p=nt(M['an_asph']); g=N.n('ShaderNodeNewGeometry'); pos=g.outputs['Position']; d=vm(N,'DISTANCE',vm(N,'MULTIPLY',pos,(1,1,0)),(*W(*c),0)); w=N.math('MULTIPLY',clampr(N,N.noise(pos,.085,5,.55),.565,.605),clampr(N,d,19.,31.,1,0)); L=lambda n:p.inputs[n].links[0].from_socket
    N.t.links.new(N.mix(w,L('Base Color'),scale(N,L('Base Color'),.60)),p.inputs['Base Color']); N.t.links.new(N.math('ADD',N.math('MULTIPLY',L('Roughness'),N.math('SUBTRACT',1,w)),N.math('MULTIPLY',w,.035)),p.inputs['Roughness']); b=p.inputs['Normal'].links[0].from_node; N.t.links.new(N.math('MULTIPLY',.5,N.math('SUBTRACT',1,N.math('MULTIPLY',w,.95))),b.inputs['Strength'])
def materials():
    mat('an_asph','#3f4144',.85); D.dress('an_asph','asphalt_02',3.4,val=1.,rough=(.56,.94),bump=.5,rot=False); puddle(); mat('an_pathm','#a89f92',.85); metal('an_roofm','#b3b7b8',.42,.35,.05,.004,.22); mat('an_patch','#2b2d30',.8); mat('an_seal','#141517',.5); mat('an_gpink','#c4748a',.65); mat('an_ggreen','#4f9a6a',.65)
    stone('an_mbr','#c0c6c9',1.42,4.8,jit=.04,dirt=.10); m=mat('an_bulb','#ffd2a0',.5,emit=30.); mat('an_edge','#ffc98c',.5,emit=5.); mat('an_sigr','#ff2a18',.4,emit=14.); mat('an_bluep','#1c4f9c',.4); metal('an_bus','#b5145e',.28,.1,.02,streak=.03); coat('an_busg',.12,(.8,.88,1.),(.10,.12,.13)); mat('an_hl','#fff4e0',.2,emit=6.); mat('an_tl','#d81a12',.3,emit=3.)
    for i,(a,b) in enumerate([('#22351d','#3d5529'),('#2c4422','#4d6430'),('#3d4a25','#6b6a35'),('#4f4426','#8a6a34'),('#31502f','#58763c')]): m=mat(f'an_leaf{i}',a,.75); N,p=nt(m); N.t.links.new(N.mix(N.n('ShaderNodeNewGeometry').outputs['Random Per Island'],hexc(a),hexc(b)),p.inputs['Base Color'])
    m=mat('an_hill','#2c4029',1.); N,p=nt(m); g=N.n('ShaderNodeNewGeometry').outputs['Position']; vo=N.n('ShaderNodeTexVoronoi',Vector=vm(N,'ADD',g,scale(N,N.n('ShaderNodeTexNoise',Vector=g,Scale=.06,Detail=2.).outputs[1],6.)),Scale=.105); cr=N.n('ShaderNodeSeparateColor',i0=vo.outputs['Color']).outputs; ba=N.ramp(N.math('ADD',N.math('MULTIPLY',N.noise(g,.0045,7,.68),.62),N.math('MULTIPLY',cr[0],.38)),[(.30,'#18291a'),(.46,'#263c22'),(.60,'#38502b'),(.74,'#4b5a30')])
    au=N.math('MULTIPLY',N.math('GREATER_THAN',cr[1],.86),clampr(N,N.noise(g,.012,4,.6),.45,.62)); ba=N.mix(N.math('MULTIPLY',au,.75),ba,hexc('#7a5a2c')); N.t.links.new(scale(N,ba,N.math('SUBTRACT',1.12,N.math('MULTIPLY',vo.outputs['Distance'],.62))),p.inputs['Base Color']); p.inputs['Specular IOR Level'].default_value=.15; N.t.links.new(N.n('ShaderNodeBump',Strength=.9,Distance=5.,Height=N.math('SUBTRACT',1,vo.outputs['Distance'])).outputs[0],p.inputs['Normal'])
    m=M['an_shrub']; N,p=nt(m); g=N.n('ShaderNodeNewGeometry').outputs['Position']; N.t.links.new(N.ramp(N.noise(g,2.2,6,.7),[(.3,'#2c4420'),(.5,'#4a6a2f'),(.72,'#7d8a45')]),p.inputs['Base Color'])
def build(q,parts='all'):
    t=time_(); materials(); T=lambda n:print('주변',n,round(time_()-t,1),flush=True)
    ground(); marks(); T('땅'); furniture(q); station(q); T('거리'); H,sh,ze,pi_=trees(); T('나무'); s=[]; gov(q,H,sh,s); scatter('GHedge',H,sh,5); scatter('GTree',s,ze,6); scatter('GTuft',TUFT,[tuft(f'an_tf{i}',i) for i in range(4)],7); scatter('GPink',PINK,[tuft(f'an_tp{i}',i+9,'an_pink') for i in range(3)],8); print('풀포기',len(TUFT),len(PINK)); print('관목',len(H),'옥상 나무',len(s)); T('청사')
    n=Q(); bpy.context.scene.collection.children.link(bpy.data.collections.new('T_N')) if 'T_N' not in bpy.data.collections else None; dn=neighbours(n); o=n.build('N_blocks','city'); T('이웃'); city(dn); far(); T('원경'); life(); T('차·사람')
import time; time_=time.time
