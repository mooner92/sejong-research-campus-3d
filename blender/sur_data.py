"""배경 부품(sur_*.py)이 함께 쓰는 지도 자료. 좌표는 월드 미터(x 동, y 북, 단지 바닥 z=0, 강 수면 z=-20)
  import sur_data as D; D.load()
  D.ROADS  [dict(p=[(x,y)..], w=폭, cls=highway 값, bridge=bool, layer=int, lanes=int, oneway=bool, name=str, id)]   차도와 보행로
  D.BLDS   [dict(p=[(x,y)..] 반시계, H=높이, lv=층수, ty=종류, name=str, area=m2, c=(x,y), d=단지에서 거리, id)]     주변 연구원 네 곳과 단지 건물은 뺐다
  D.WATER  [[(x,y)..]..]      D.SITES  data/sites.json(주변 연구원 부지)
  D.h(x,y) 땅 높이(area.h)     D.mask('road'|'bld'|'water'|'green'|'camp'|'site')[iy,ix] 0..255, 한 칸 2 m, 범위 ±2400 m.  D.at(이름,x,y) 로 읽는다
  D.near(이름,x,y,r) 반지름 r m 안에 있는지"""
from lib import *
import area, exterior as X
from PIL import Image,ImageDraw,ImageFilter
R0=2400.; PX=2.; NM=int(2*R0/PX); ROADS=[]; BLDS=[]; WATER=[]; SITES=area.SITES; _M={}
WID={'motorway':14,'trunk':13,'primary':13,'secondary':12,'tertiary':10.5,'residential':7.5,'unclassified':7,'living_street':6.5,'service':5.5,'busway':7.5,'cycleway':2.6,'footway':2.2,'path':1.8,'pedestrian':5,'steps':2.4,'track':3}
def h(x,y): return area.h(x,y)
# 지도 자료에 층수가 없는 건물의 실제 층수(2026-12-30. 분양 보도의 최고 층수, 공개 3D 지도의 창 줄, 2025년 사진과 그림자로 어림, 동마다 ±2층). 한 동이 두 높이면 높은 쪽이고 낮은 쪽은 sur_apt.TWO 에 있다
FL={**{1162733700+k:v for k,v in{21:15,22:20,23:26,24:15,25:14,27:17,29:13,30:22,31:19,32:26,33:28,34:29,35:21,36:19,37:24,38:13,39:16}.items()},              # 단지 옆 17개 동(강 쪽이 높다)
    **{1162734600+k:v for k,v in{98:16,99:16,100:14,101:14,102:14,103:14,104:11,105:12,106:11,107:13,108:13,109:12,110:4,111:4}.items()},                     # 산 밑 14개 동(뒤로 물린 위 두 층은 빼고)
    1532471540:24,1162680390:14,1162680389:15,1162680384:26,1532471539:27,625200989:29,1162680385:28,1162680387:22,1162680386:13,625204573:29,1532471541:18,1162680382:24,1162680381:28}      # 국토연구원 옆 단지
HT={1162733726:(9.5,2),1162733728:(9.5,2),1162733740:(9.5,2),1206605815:(4.5,1)}                                                                                # 상가 2층, 자갈 주차장 옆 단층
def load():
    if ROADS: return
    if area.Hg is None: area.ground()
    J=area.J; r=random.Random(5); sid={k for s in SITES for k in s['osm']}
    for e in J('wide_ways.json')['elements']:
        T=e.get('tags',{}); hw=T.get('highway')
        if not hw or 'geometry' not in e: continue
        ln=T.get('lanes',''); ln=int(ln) if ln.isdigit() else 0; w=max(WID.get(hw.replace('_link',''),5),ln*3.3+(.8 if ln else 0)); ROADS.append(dict(p=[ll(q['lon'],q['lat']) for q in e['geometry']],w=w,cls=hw,bridge='bridge' in T,layer=int(T.get('layer','0')) if T.get('layer','0').lstrip('-').isdigit() else 0,lanes=ln,oneway=T.get('oneway')=='yes',name=T.get('name',''),id=e['id']))
    for e in J('wide_buildings.json')['elements']:
        if e['id'] in sid or not e.get('geometry'): continue
        p=[tuple(ll(q['lon'],q['lat'])) for q in e['geometry']][:-1]
        if len(p)<3: continue
        a=sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))/2; p=p if a>0 else p[::-1]; ar=abs(a); c=tuple(np.mean(p,0)); s,t=to_st(*c)
        if ar<30 or(-41<s<176 and -10<t<128 and e['id'] not in(608956732,)): continue
        T=e['tags']; ty=T.get('building') or 'yes'; lv=T.get('building:levels',''); lv=int(lv) if lv.isdigit() else 0
        if T.get('amenity')=='parking': ty,H='parking',.3
        elif lv: H=lv*(2.95 if ty=='apartments' else 3.8)
        elif ty=='apartments': H=r.choice([48,57,66,75]) if ar<1100 else 40
        elif ty in('kindergarten','house','detached') or ar<260: H=7.5
        elif ty=='school' or T.get('amenity')=='place_of_worship': H=17
        elif ty in('commercial','retail'): H=30 if ar>900 else 20
        else: H=r.choice([13,18,24])
        if e['id'] in FL: lv=FL[e['id']]; H=lv*2.95                  # 위에서 난수는 그대로 뽑아 다른 건물의 높이가 바뀌지 않는다
        if e['id'] in HT: H,lv=HT[e['id']]
        BLDS.append(dict(p=p,H=float(H),lv=lv,ty=ty,name=T.get('name',''),area=ar,c=c,d=math.hypot(*c),id=e['id']))
    for e in J('water.json')['elements']:
        gs=[e['geometry']] if e.get('geometry') and e['tags'].get('natural')=='water' else [m['geometry'] for m in e.get('members',[]) if m.get('geometry')]
        WATER.extend([[tuple(ll(q['lon'],q['lat'])) for q in g if q] for g in gs])
    print('지도 자료: 길',len(ROADS),'건물',len(BLDS),'물',len(WATER))
def _px(p): return [((x+R0)/PX,(y+R0)/PX) for x,y in p]
def mask(n):
    if n in _M: return _M[n]
    load(); im=Image.new('L',(NM,NM)); d=ImageDraw.Draw(im)
    if n=='road':
        for q in ROADS:
            w=max(1,round(q['w']/PX)); P=_px(q['p']); d.line(P,fill=255,width=w,joint='curve')
    elif n=='bld': [d.polygon(_px(b['p']),fill=255) for b in BLDS]
    elif n=='water': [d.polygon(_px(w),fill=255) for w in WATER if len(w)>2]
    elif n=='camp': d.polygon(_px([st(-46,-48),st(180,-48),st(180,132),st(-46,132)]),fill=255)
    elif n=='site':
        for s in SITES:
            if s['id']!='SNRC': c=np.array(s['center']); [d.polygon(_px([tuple(c+(np.array(p)-c)*(1+2*s['pad_margin']/max(s['size_m']))) for p in pp]),fill=255) for pp in(s['footprint'] or [s['lot']])]
    elif n=='green':      # 위성사진의 녹지 색에서 분포만 읽는다(그림 자체는 쓰지 않는다)
        zz,x0,y0=map(int,open(area.DD+'sat_ref_meta.txt').read().split()); k=2**zz; a=np.asarray(Image.open(area.DD+'sat_ref_z17.png').convert('RGB').filter(ImageFilter.GaussianBlur(3))).astype(float); lum=a.sum(-1)/3; G=(a[...,1]>a[...,2]+6)&(a[...,1]>a[...,0]*.93)&(lum<105)&(lum>18)
        v=np.arange(NM)*PX-R0+PX/2; lo=127.3047+v/(111320*math.cos(math.radians(36.495))); la=np.radians(36.495+v/110950); px=(((lo+180)/360*k-x0)*256).astype(int); py=(((1-np.arcsinh(np.tan(la))/math.pi)/2*k-y0)*256).astype(int); ok=(px>=0)&(px<a.shape[1]); oy=(py>=0)&(py<a.shape[0]); o=np.zeros((NM,NM),'uint8'); o[np.ix_(oy,ok)]=G[np.ix_(py[oy],px[ok])]*255; _M[n]=o; return o
    _M[n]=np.asarray(im); return _M[n]
def at(n,x,y): i,j=int((x+R0)/PX),int((y+R0)/PX); return int(mask(n)[j,i]) if 0<=i<NM and 0<=j<NM else 0
def near(n,x,y,r):
    k=max(0,int(r/PX)); i,j=int((x+R0)/PX),int((y+R0)/PX); m=mask(n)[max(0,j-k):j+k+1,max(0,i-k):i+k+1]; return bool(m.size and m.any())
