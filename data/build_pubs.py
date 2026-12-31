"""연구실별 발간물 → site/pubs.js.  data/pubs/*.json(대조까지 끝난 것) 을 방 순서에 맞춰 모은다. rooms.json 의 조직 이름과 맞지 않으면 멈춘다"""
import json,glob,os,sys
R=os.environ.get('KL') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); rooms=json.load(open(R+'/data/rooms.json')); s=open(R+'/site/scene.js').read(); sc=json.loads(s[s.index('{'):s.rindex('}')+1]); out={}; bad=[]; seen=set()
for f in sorted(glob.glob(R+'/data/pubs/*.json')):
    d=json.load(open(f)); d=d['rooms'] if isinstance(d,dict) else d
    for q in d:
        k,r,u=q['key'],q['room'],q['unit']
        if k not in rooms or r not in rooms[k]: bad.append((f,k,r)); continue
        if not any(n==u or n in u or u in n for n in rooms[k][r]): bad.append((f,k,r,u,rooms[k][r])); continue
        i=list(rooms[k]).index(r); L=out.setdefault(k,{}).setdefault(str(i),[])
        for p in q['pubs']:
            if not p['url'].startswith('http') or p['title'] in seen: continue
            seen.add(p['title']); L.append(dict(t=p['title'],y=p['year'],k=p['kind'],u=p['url'],w=p['what'],o=u if p['level']=='조직' else '',**({'s':1} if '공개 예정' in p['kind'] else {}),**({'ko':p['ko']} if p.get('ko') else {})))
# 방의 동작과 곧바로 이어지는 발간물을 맨 앞에: (기관, 방 번호) → 제목의 첫머리. 나머지는 연도순 그대로
FIRST={('KEI','3'):['글로벌 환경규제 대응을 위한 플라스틱 순환성 및 전주기 환경성 연구'],('KEI','4'):['법정보호식물 이식사업의 타당성 평가 체계 연구','해상풍력 사전입지정보도 지원시스템']}
for k in out:
    if k in('KDI','KRIHS','KIPF','KLRI','EPIS'): continue                       # 방의 소재가 된 발간물부터 골라 둔 순서 그대로
    for i in out[k]: out[k][i]=sorted(out[k][i],key=lambda p:(next((q for q,h in enumerate(FIRST.get((k,i),())) if p['t'].startswith(h)),99),'s' in p,not p['o'],-int(''.join(c for c in p['y'] if c.isdigit())[:4] or 0)))[:6]
if bad: print('맞지 않음:',*bad,sep='\n  '); sys.exit(1)
open(os.environ.get('PUBOUT',R+'/site/pubs.js'),'w').write('window.PUBS='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';\n'); print({k:{i:len(v) for i,v in q.items()} for k,q in out.items()})
