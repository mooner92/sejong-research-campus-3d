"""확정된 조직 자료(data/org/*.json) → site/org.js(조직 보기) + data/labs.json(방 이름).
방 이름은 조직 목록에 그대로 있는 이름만 허용한다. 없으면 멈춘다."""
import json,glob,re,sys
R='/srv/campus/'; I={}
for f in sorted(glob.glob(R+'data/org/?.json')):
    d=json.load(open(f)); d=d.get('result',d); I.update({i['key']:i for i in d['institutes']})
HEAD=('원장','부원장','연구부원장','경영부원장','연구기획부원장','대외협력부원장','공식 표기 없음','기획조정실','감사')
SKIP=re.compile('위원회|부원장|최고지도자과정|Academy Council|ESG 경영|정책네트워크|협의회'); org={}; labs={}; bad=[]; SH=json.load(open(R+'data/short.json')); AWAY={'K문샷추진지원단':'K문샷추진지원단(집현동)'}
NOTE={'KIET':'2026년 12월 조직 기준입니다. 2027년 1월 1일에 개편됩니다.'}
for k,i in I.items():
    U=[u for u in i['units'] if (u['kind']!='지원' or k in('NRC','NST')) and not SKIP.search(u['name'])]; by={u['name']:u for u in U}; ch={}
    for u in U: ch.setdefault(u['parent'],[]).append(u)
    def leaves(n): return [x for c in ch.get(n,[]) for x in [c['name'],*leaves(c['name'])]]
    top=[u for u in U if u['parent'] not in by]; off={'KEI':{'국가기후위기적응센터':'단지 밖 별관'},'KIHASA':{'부설육아정책연구소':'서울 소재'},'NST':{'감사단':'세종시 가름로','국가과학AI연구센터':'대전 소재'},'EPIS':{'귀농귀촌종합센터':'서울 aT센터'},'KDI':{'글로벌지식협력단지운영단':'단지는 서울 소재'}}.get(k,{})
    org[k]=dict(ko=i['official'],mission=i['mission'],asof=i['asOf'],url=i['orgUrl'],research=i['research'],addr=i['address'],floors=i['floors'],
      units=[dict(n=u['name'],d=u['duty'],s=[AWAY.get(x,x) for x in leaves(u['name'])],**({'off':off[u['name']]} if u['name'] in off else {})) for u in top],
      reports=sorted([dict(t=r['title'],y=str(r['year'])[:4],u=r['url'],o=r['unit'],**({'soon':'원문 공개 예정'} if '공개 예정' in r['kind'] else {})) for r in i['reports']],key=lambda r:'soon' in r))
    rooms=json.load(open(R+'data/rooms.json')).get(k)
    if not rooms: print('방 연결 없음',k); continue
    L=[]
    for rid,ns in rooms.items():
        for n in ns:
            if n not in by: bad.append((k,rid,n))
        if any(n not in by for n in ns): continue
        us=[by[n] for n in ns]; ps={u['parent'] for u in us if u['parent'] in by}
        L.append(dict(id=rid,names=ns,name=', '.join(ns),parent=ps.pop() if len(ps)==1 else '',desc=us[0]['duty'] if len(us)==1 else '',subs=leaves(ns[0]) if len(us)==1 else [],descs=[u['duty'] for u in us] if len(us)>1 else []))
    labs[k]=dict(tagline=i['mission'],labs=L)
    for n in off: n in by or bad.append((k,'위치 표시',n))
    if k in NOTE: org[k]['note']=NOTE[k]
    if k in('NRC','NST'): org[k]['head']='조직'
if bad: sys.exit('조직 목록에 없는 이름: '+str(bad))
labs['LOBBY']=dict(tagline='',labs=[dict(id='lobby',names=['로비'],name='로비',parent='',desc='A동에 들어서면 만나는 공용 공간입니다. 매달린 고리 조형물은 창작입니다.',subs=[],descs=[]),dict(id='hall',names=['대강당'],name='대강당',parent='',desc='연구지원동 1층에 있는 공용 강당입니다. 기념식과 토론회 같은 큰 행사가 열립니다.',subs=[],descs=[])])      # 공용 공간(공식 자료: 연구지원동 1층 대강당)
for k,q in labs.items():
    for j,l in enumerate(q['labs']): l['short']=SH.get(f'{k}_{j}',''); l['tab']=SH['tab'].get(f'{k}_{j}','')
open(R+'site/org.js','w').write('window.ORG='+json.dumps(org,ensure_ascii=False,separators=(',',':'))+';\n'); json.dump(labs,open(R+'data/labs.json','w'),ensure_ascii=False,indent=1)
for k,o in org.items(): print(k,len(o['units']),'조직',sum(len(u['s']) for u in o['units']),'하위',len(o['reports']),'보고서 |',[(x['id'],x['name'],bool(x['desc'] or x['descs'])) for x in labs.get(k,{}).get('labs',[])])
