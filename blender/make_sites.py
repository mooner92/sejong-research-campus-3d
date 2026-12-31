"""기관 자리(site) 등록 파일 생성: 지도 윤곽에서 실측값을 계산한다."""
import json,math,sys
sys.path.insert(0,'/srv/campus/blender')
D='/srv/campus/data/'
def ll(o,a): return ((o-127.3047)*111320*math.cos(math.radians(36.495)),(a-36.495)*110950)
B={e['id']:e for e in json.load(open(D+'wide_buildings.json'))['elements']}
S=[ # id, 이름, 주소, 상태, OSM, 층수, 층수근거, 비고
('SNRC','세종국책연구단지','시청대로 370','modeled',[587613067,587613066,587613063,587613064],12,'디지털세종시문화대전','A/B/C/D동 11개 기관 입주'),
('SNRC2','세종국책연구단지 제2연구청사','반곡동 756','reserved',[],6,'착공 기사(2026-12-22)','2029년 말 준공 예정. 건축공간연구원·과학기술정책연구원·한국청소년정책연구원. 위치 윤곽은 위성사진 기반 추정'),
('KRIHS','국토연구원','국책연구원로 5','massing',[814866605],7,'추정',''),
('KLRI','한국법제연구원','국책연구원로 15','massing',[588348670],6,'추정',''),
('KIPF','한국조세재정연구원','시청대로 336','massing',[588348671],8,'건축허가 보도',''),
('KDI','한국개발연구원(KDI)·KDI국제정책대학원','남세종로 263','massing',[469040173],6,'추정','단지에서 남쪽 약 1.6km, 괴화산 너머'),
('EPIS','농림수산식품교육문화정보원','','massing',[1032465449],6,'추정','국책연구기관은 아니나 인접 공공기관'),
]
out=[]
for i,n,a,st,ids,fl,src,note in S:
    P=[[[round(v,2) for v in ll(q['lon'],q['lat'])] for q in B[k]['geometry']][:-1] for k in ids]
    if i=='SNRC2': P=[]; lot=[[178,24],[206,14],[195,-66],[143,-172],[100,-148]]
    else: lot=None
    pts=[p for q in P for p in q] or lot; cx=sum(p[0] for p in pts)/len(pts); cy=sum(p[1] for p in pts)/len(pts)
    ar=lambda p:abs(sum(p[j][0]*p[(j+1)%len(p)][1]-p[(j+1)%len(p)][0]*p[j][1] for j in range(len(p)))/2)
    w=max(p[0] for p in pts)-min(p[0] for p in pts); h=max(p[1] for p in pts)-min(p[1] for p in pts)
    out.append(dict(id=i,name=n,address=a,status=st,osm=ids,floors=fl,floors_source=src,center=[round(cx,1),round(cy,1)],size_m=[round(w,1),round(h,1)],footprint_m2=round(sum(map(ar,P))) if P else None,lot_m2=round(ar(lot)) if lot else None,distance_m=round(math.hypot(cx,cy)),footprint=P,lot=lot,pad_margin=14,note=note))
json.dump(out,open(D+'sites.json','w'),ensure_ascii=False,indent=1)
for o in out: print(o['id'],o['name'],o['status'],o['center'],o['size_m'],o['footprint_m2'],o['lot_m2'],o['distance_m'])
